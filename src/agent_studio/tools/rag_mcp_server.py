import asyncio
from typing import List, Dict, Any, Optional
from pydantic import Field
from agent_studio.capabilities.base import Capability, CapabilityType
from agent_studio.tools.rag_engine import RAGEngine


class RAGToolCapability(Capability):
    type: CapabilityType = CapabilityType.TOOL
    func: Any = Field(default=None, exclude=True)

    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        if not self.func:
            return {
                "status": "error",
                "error": f"No execution func bound for {self.id}",
            }

        kwargs = {}
        if self.id == "rag_store_doc":
            file_p = (
                inputs.get("file_path")
                or inputs.get("doc_path")
                or inputs.get("path")
                or inputs.get("file")
            )
            if not file_p:
                # Search inputs values for a valid file path
                for v in inputs.values():
                    if isinstance(v, str) and (os.path.exists(v) or "/" in v):
                        file_p = v
                        break
            kwargs["file_path"] = file_p or ""
            kwargs["index_name"] = (
                inputs.get("index_name") or inputs.get("index") or "financial"
            )
        elif self.id == "rag_search":
            kwargs["query"] = inputs.get("query") or inputs.get("text") or ""
            kwargs["index_name"] = inputs.get("index_name") or inputs.get("index")
        elif self.id == "rag_delete_doc":
            kwargs["doc_name"] = (
                inputs.get("doc_name")
                or inputs.get("doc")
                or inputs.get("filename")
                or ""
            )
            kwargs["index_name"] = (
                inputs.get("index_name") or inputs.get("index") or "financial"
            )
        elif self.id == "rag_similar_docs":
            kwargs["doc_name_or_content"] = (
                inputs.get("doc_name_or_content")
                or inputs.get("query")
                or inputs.get("doc_name")
                or ""
            )
            kwargs["index_name"] = inputs.get("index_name") or inputs.get("index")
        else:
            kwargs = inputs

        try:
            if asyncio.iscoroutinefunction(self.func):
                res = await self.func(**kwargs)
            else:
                res = self.func(**kwargs)
            return {"status": "success", "result": res}
        except Exception as err:
            return {"status": "error", "error": str(err)}


class RAGMCPServer:
    def __init__(self, chroma_db_path: str = "data/chroma"):
        self.engine = RAGEngine(chroma_db_path=chroma_db_path)

    def get_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": "rag_store_doc",
                "description": "Store and vector index a document file into a specified collection.",
                "input_schema": {
                    "file_path": "Absolute or relative path to document file (required)",
                    "index_name": "Target collection name (e.g. 'financial', 'personal'). Default is 'financial'.",
                },
                "func": self.engine.store_document,
            },
            {
                "name": "rag_search",
                "description": "Search document vector database across single or all indices with re-ranking.",
                "input_schema": {
                    "query": "Search query string (required)",
                    "index_name": "Target collection name (optional, searches all indices if omitted)",
                },
                "func": self.engine.search,
            },
            {
                "name": "rag_similar_docs",
                "description": "Find existing similar documents in vector storage before updating or adding.",
                "input_schema": {
                    "doc_name_or_content": "Document filename or content query (required)",
                    "index_name": "Target collection name (optional)",
                },
                "func": self.engine.find_similar_docs,
            },
            {
                "name": "rag_delete_doc",
                "description": "Delete all vector chunks of a document from a target index.",
                "input_schema": {
                    "doc_name": "Filename of document to delete (required)",
                    "index_name": "Target collection name (required)",
                },
                "func": self.engine.delete_document,
            },
            {
                "name": "rag_list_indices",
                "description": "List all active collections/indices currently in ChromaDB vector storage.",
                "input_schema": {},
                "func": self.engine.list_indices,
            },
        ]
