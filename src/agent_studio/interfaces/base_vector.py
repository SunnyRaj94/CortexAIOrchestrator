from abc import ABC, abstractmethod
from typing import List, Dict, Any


class VectorDBProviderInterface(ABC):
    @abstractmethod
    async def add_documents(
        self, texts: List[str], metadatas: List[Dict[str, Any]]
    ) -> None:
        """Ingest text chunks with metadata into the vector database."""
        pass

    @abstractmethod
    async def similarity_search(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        """Retrieve similarity match objects matching the query content."""
        pass
