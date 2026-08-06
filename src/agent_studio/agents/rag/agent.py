import os
from pathlib import Path
from typing import Dict, Any, Optional
from agent_studio.models.rag_config import load_rag_config
from agent_studio.tools.rag_mcp_server import RAGMCPServer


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

    def process_query(
        self, user_input: str, user_confirmation: Optional[bool] = None
    ) -> str:
        text = user_input.strip()

        # Handle active HITL confirmation state
        if user_confirmation is not None and "active_op" in self.pending_confirmations:
            op_data = self.pending_confirmations.pop("active_op")
            if user_confirmation:
                if op_data["type"] == "delete":
                    deleted = self.mcp_server.engine.delete_document(
                        op_data["doc_name"], op_data["index_name"]
                    )
                    return f"Successfully deleted document '{op_data['doc_name']}' ({deleted} chunks removed) from index '{op_data['index_name']}'."
                elif op_data["type"] == "update":
                    self.mcp_server.engine.delete_document(
                        op_data["doc_name"], op_data["index_name"]
                    )
                    added = self.mcp_server.engine.store_document(
                        op_data["file_path"], op_data["index_name"]
                    )
                    return f"Successfully updated document '{op_data['doc_name']}' ({added} new chunks added) in index '{op_data['index_name']}'."
            else:
                return "Operation cancelled by user."

        # Handle document count / list indices / summary queries
        if any(w in text.lower() for w in ["list indices", "number of docs", "count", "how many docs", "documents count", "doc count", "summary", "overview"]):
            indices = self.mcp_server.engine.list_indices()
            total_chunks = 0
            details = []
            for idx in indices:
                try:
                    coll = self.mcp_server.engine.chroma_client.get_or_create_collection(idx)
                    cnt = coll.count()
                    details.append(f"- Collection `{idx}`: **{cnt}** indexed chunks")
                    total_chunks += cnt
                except Exception:
                    details.append(f"- Collection `{idx}`: 0 indexed chunks")

            summary_details = "\n".join(details) if details else "No active document collections found."
            return (
                f"### 📚 ChromaDB Document Storage Overview\n\n"
                f"Active Collections ({len(indices)}):\n{summary_details}\n\n"
                f"Total Chunks Indexed across collections: **{total_chunks}**"
            )

        # Handle delete request with HITL
        if "delete" in text.lower():
            parts = text.split()
            doc_name = parts[-1] if len(parts) > 1 else "doc"
            index_name = "financial"  # Default fallback or extracted
            self.pending_confirmations["active_op"] = {
                "type": "delete",
                "doc_name": doc_name,
                "index_name": index_name,
            }
            return f"CONFIRM_REQUIRED: Are you sure you want to delete '{doc_name}' from index '{index_name}'? (Yes/No)"

        # Handle upload / store / add / index
        if any(w in text.lower() for w in ["upload", "store", "add", "index", "include"]):
            file_path = None

            # 1. Direct path check on text tokens
            for token in text.split():
                clean_token = token.strip("\t\n\r '\"[](),:")
                if os.path.exists(clean_token) and os.path.isfile(clean_token):
                    file_path = clean_token
                    break

            # 2. Extract target filename from [Attached: <file>] or extension tokens
            target_filename = None
            if "[Attached:" in text:
                try:
                    target_filename = text.split("[Attached:")[1].split("]")[0].strip()
                except Exception:
                    pass

            if not target_filename:
                for token in text.split():
                    clean_token = token.strip("\t\n\r '\"[](),:")
                    if "." in clean_token and any(clean_token.endswith(ext) for ext in [".txt", ".pdf", ".md", ".csv", ".docx", ".json", ".py"]):
                        target_filename = clean_token
                        break

            # 3. Resolve uploaded session file from data/sessions/ directory
            if not file_path:
                sessions_dir = Path("data/sessions")
                if sessions_dir.exists():
                    all_files = sorted(
                        [f for f in sessions_dir.rglob("*") if f.is_file() and not f.name.startswith(".")],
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

            index_name = "financial"
            words = text.lower().split()
            if "personal" in text.lower():
                index_name = "personal"
            elif "financial" in text.lower():
                index_name = "financial"
            else:
                for kw in ["into", "in", "to"]:
                    if kw in words:
                        kw_idx = words.index(kw)
                        if kw_idx + 1 < len(words):
                            cand = words[kw_idx + 1].strip("\t\n\r '\".,")
                            if cand not in ["the", "a", "an", "index", "collection", "normal"]:
                                index_name = cand
                                break

            if file_path:
                count = self.mcp_server.engine.store_document(
                    file_path=file_path, index_name=index_name
                )
                clean_name = target_filename or os.path.basename(file_path)
                if "_" in clean_name and clean_name.startswith("file_"):
                    clean_name = "_".join(clean_name.split("_")[2:]) or clean_name
                return f"Successfully indexed document '{clean_name}' ({count} chunks) into collection '{index_name}'."

        # Default search fallback across all indices
        results = self.mcp_server.engine.search(query=text, rerank=True)
        if not results:
            return "No matching documents found."

        out = "Top Search Results:\n"
        for r in results:
            out += f"- [{r['index_name']}/{r['metadata'].get('filename')}] {r['content'][:150]}...\n"
        return out
