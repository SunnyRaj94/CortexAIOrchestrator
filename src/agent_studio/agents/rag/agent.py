import os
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

        # Handle list indices
        if "list indices" in text.lower():
            indices = self.mcp_server.engine.list_indices()
            return f"Active indices in ChromaDB: {indices if indices else 'None'}"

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

        # Handle upload / store / add
        if any(w in text.lower() for w in ["upload", "store", "add"]):
            file_path = None
            for token in text.split():
                clean_token = token.strip("\t\n\r '\"")
                if os.path.exists(clean_token) and os.path.isfile(clean_token):
                    file_path = clean_token
                    break

            index_name = "financial"
            words = text.lower().split()
            for kw in ["into", "in", "to"]:
                if kw in words:
                    kw_idx = words.index(kw)
                    if kw_idx + 1 < len(words):
                        index_name = words[kw_idx + 1].strip("\t\n\r '\".,")
                        break

            if file_path:
                similar = self.mcp_server.engine.find_similar_docs(
                    file_path, index_name=index_name
                )
                if similar:
                    match = similar[0]
                    self.pending_confirmations["active_op"] = {
                        "type": "update",
                        "doc_name": match["filename"],
                        "file_path": file_path,
                        "index_name": index_name,
                    }
                    return f"CONFIRM_REQUIRED: Found existing document '{match['filename']}' in index '{index_name}'. Do you want to overwrite/update this document? (Yes/No)"
                else:
                    count = self.mcp_server.engine.store_document(
                        file_path=file_path, index_name=index_name
                    )
                    return f"Successfully indexed '{os.path.basename(file_path)}' ({count} chunks) into collection '{index_name}'."

        # Default search fallback across all indices
        results = self.mcp_server.engine.search(query=text, rerank=True)
        if not results:
            return "No matching documents found."

        out = "Top Search Results:\n"
        for r in results:
            out += f"- [{r['index_name']}/{r['metadata'].get('filename')}] {r['content'][:150]}...\n"
        return out
