import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from agent_studio.models.rag_config import load_rag_config
from agent_studio.tools.rag_mcp_server import RAGMCPServer
from agent_studio.providers.llm.openai_provider import OpenAIProvider


class RagAgent:
    def __init__(
        self,
        config_path: str = "configs/local/agents/rag_agent.yaml",
        chroma_dir: Optional[str] = None,
    ):
        self.config = load_rag_config(config_path)
        db_path = chroma_dir or self.config.agent.rag.chroma_db_path
        self.mcp_server = RAGMCPServer(chroma_db_path=db_path)
        self.pending_confirmations: Dict[str, Any] = {}
        try:
            self.llm = OpenAIProvider().get_model(
                model_id="gpt-4o-mini", temperature=0.0
            )
        except Exception:
            self.llm = None

    def _decide_intent(self, text: str) -> Dict[str, Any]:
        """Use LLM to dynamically classify user intent."""
        if not self.llm:
            return self._heuristic_intent(text)

        prompt = f"""You are an intent classifier for RagAgent.
Analyze the user request and determine the target RAG action.

Available actions:
1. "INDEX_DOCUMENT": The user wants to add, upload, store, or index a document/file into vector database (e.g., "add this doc to index", "store rec.txt", "[Attached: rec.txt]").
2. "LIST_DOCUMENTS": The user wants to see what documents are available, list collections, or count documents in indexes (e.g., "what documents are available in indexes", "how many docs do we have", "list indices").
3. "DELETE_DOCUMENT": The user wants to delete a document (e.g., "delete report.pdf from index").
4. "SEARCH": The user is asking a question or searching knowledge base content (e.g., "what is the recipe for chicken pakora?").

User Request: {text}

Respond strictly with a JSON object:
{{
  "action": "INDEX_DOCUMENT" | "LIST_DOCUMENTS" | "DELETE_DOCUMENT" | "SEARCH",
  "index_name": "financial",
  "doc_name": null
}}"""
        try:
            resp = self.llm.invoke(prompt)
            content = resp.content if hasattr(resp, "content") else str(resp)
            clean_json = content.strip()
            if clean_json.startswith("```json"):
                clean_json = clean_json.split("```json")[1].split("```")[0].strip()
            elif clean_json.startswith("```"):
                clean_json = clean_json.split("```")[1].split("```")[0].strip()
            parsed = json.loads(clean_json)
            if isinstance(parsed, dict) and "action" in parsed:
                return parsed
        except Exception:
            pass

        return self._heuristic_intent(text)

    def _heuristic_intent(self, text: str) -> Dict[str, Any]:
        t_low = text.lower()
        if any(
            w in t_low
            for w in [
                "available",
                "list doc",
                "show doc",
                "all doc",
                "documents in",
                "docs in",
                "what doc",
                "list indices",
                "number of docs",
                "count",
                "how many docs",
            ]
        ):
            return {
                "action": "LIST_DOCUMENTS",
                "index_name": "financial",
                "doc_name": None,
            }
        if "delete" in t_low:
            return {
                "action": "DELETE_DOCUMENT",
                "index_name": "financial",
                "doc_name": None,
            }
        if any(
            w in t_low
            for w in [
                "upload",
                "store",
                "add doc",
                "add file",
                "index doc",
                "include doc",
                "[attached:",
            ]
        ):
            return {
                "action": "INDEX_DOCUMENT",
                "index_name": "financial",
                "doc_name": None,
            }
        return {"action": "SEARCH", "index_name": "financial", "doc_name": None}

    def process_query(
        self, user_input: str, user_confirmation: Optional[bool] = None
    ) -> str:
        text = user_input.strip()

        # Handle active HITL confirmation state
        if user_confirmation is not None and "active_op" in self.pending_confirmations:
            op_data = self.pending_confirmations.pop("active_op")
            idx_name = op_data.get("index_name") or "financial"
            if user_confirmation:
                if op_data["type"] == "delete":
                    deleted = self.mcp_server.engine.delete_document(
                        op_data["doc_name"], idx_name
                    )
                    return f"Successfully deleted document '{op_data['doc_name']}' ({deleted} chunks removed) from index '{idx_name}'."
                elif op_data["type"] == "update":
                    self.mcp_server.engine.delete_document(
                        op_data["doc_name"], idx_name
                    )
                    added = self.mcp_server.engine.store_document(
                        op_data["file_path"], idx_name
                    )
                    return f"Successfully updated document '{op_data['doc_name']}' ({added} new chunks added) in index '{idx_name}'."
            else:
                return "Operation cancelled by user."

        intent_res = self._decide_intent(text)
        action = intent_res.get("action", "SEARCH")

        # 1. LIST_DOCUMENTS
        if action == "LIST_DOCUMENTS":
            indices = self.mcp_server.engine.list_indices()
            if not indices:
                return "No document collections found in ChromaDB."

            coll_details = []
            all_doc_names = set()
            for idx in indices:
                try:
                    coll = self.mcp_server.engine._get_collection(idx)
                    get_res = coll.get(include=["metadatas"])
                    metadatas = get_res.get("metadatas") or []
                    files_in_idx = set()
                    for m in metadatas:
                        if m and isinstance(m, dict):
                            fname = (
                                m.get("filename")
                                or m.get("source")
                                or m.get("file_path")
                            )
                            if fname:
                                clean_fn = os.path.basename(str(fname))
                                files_in_idx.add(clean_fn)
                                all_doc_names.add(clean_fn)

                    file_list_str = (
                        ", ".join([f"`{f}`" for f in sorted(files_in_idx)])
                        if files_in_idx
                        else "No documents indexed"
                    )
                    coll_details.append(
                        f"- **Collection `{idx}`** ({len(files_in_idx)} documents): {file_list_str}"
                    )
                except Exception as e:
                    coll_details.append(
                        f"- **Collection `{idx}`**: Error retrieving documents ({e})"
                    )

            lines_str = "\n".join(coll_details)
            return f"### 📂 Available Documents in Indexes\n\n{lines_str}\n\nTotal unique documents across all collections: **{len(all_doc_names)}**"

        # 2. DELETE_DOCUMENT
        if action == "DELETE_DOCUMENT":
            parts = text.split()
            doc_name = intent_res.get("doc_name") or (
                parts[-1] if len(parts) > 1 else "doc"
            )
            index_name = intent_res.get("index_name") or "financial"
            if user_confirmation is True:
                deleted = self.mcp_server.engine.delete_document(
                    doc_name, index_name
                )
                return f"Successfully deleted document '{doc_name}' ({deleted} chunks removed) from index '{index_name}'."
            elif user_confirmation is False:
                return "Operation cancelled by user."

            self.pending_confirmations["active_op"] = {
                "type": "delete",
                "doc_name": doc_name,
                "index_name": index_name,
            }
            return f"CONFIRM_REQUIRED: Are you sure you want to delete '{doc_name}' from index '{index_name}'? (Yes/No)"

        # 3. INDEX_DOCUMENT
        if action == "INDEX_DOCUMENT":
            file_path = None

            # Direct path check on text tokens
            for token in text.split():
                clean_token = token.strip("\t\n\r '\"[](),:")
                if os.path.exists(clean_token) and os.path.isfile(clean_token):
                    file_path = clean_token
                    break

            # Extract target filename from [Attached: <file>] or extension tokens
            target_filename = None
            if "[Attached:" in text:
                try:
                    target_filename = text.split("[Attached:")[1].split("]")[0].strip()
                except Exception:
                    pass

            if not target_filename:
                for token in text.split():
                    clean_token = token.strip("\t\n\r '\"[](),:")
                    if "." in clean_token and any(
                        clean_token.endswith(ext)
                        for ext in [
                            ".txt",
                            ".pdf",
                            ".md",
                            ".csv",
                            ".docx",
                            ".json",
                            ".py",
                        ]
                    ):
                        target_filename = clean_token
                        break

            # Resolve uploaded session file from data/sessions/ directory
            if not file_path:
                sessions_dir = Path("data/sessions")
                if sessions_dir.exists():
                    all_files = sorted(
                        [
                            f
                            for f in sessions_dir.rglob("*")
                            if f.is_file() and not f.name.startswith(".")
                        ],
                        key=lambda p: p.stat().st_mtime,
                        reverse=True,
                    )
                    if target_filename:
                        for f in all_files:
                            if target_filename.lower() in f.name.lower():
                                file_path = str(f)
                                break
                    if not file_path and all_files:
                        file_path = str(all_files[0])

            index_name = intent_res.get("index_name") or "financial"
            if "personal" in text.lower():
                index_name = "personal"
            elif "financial" in text.lower():
                index_name = "financial"

            if file_path:
                count = self.mcp_server.engine.store_document(
                    file_path=file_path, index_name=index_name
                )
                clean_name = target_filename or os.path.basename(file_path)
                if "_" in clean_name and clean_name.startswith("file_"):
                    clean_name = "_".join(clean_name.split("_")[2:]) or clean_name
                return f"Successfully indexed document '{clean_name}' ({count} chunks) into collection '{index_name}'."

        # 4. DEFAULT SEARCH
        results = self.mcp_server.engine.search(query=text, rerank=True)
        if not results:
            return "No matching documents found in knowledge base."

        out = "Top Search Results:\n"
        for r in results:
            out += f"- [{r['index_name']}/{r['metadata'].get('filename')}] {r['content'][:150]}...\n"
        return out
