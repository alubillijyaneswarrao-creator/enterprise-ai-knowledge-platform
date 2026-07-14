from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

class IVectorDBService(ABC):
    @abstractmethod
    async def upsert_vectors(self, collection_name: str, points: List[Dict[str, Any]]) -> bool:
        
        pass

    @abstractmethod
    async def search_vectors(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        
        pass

    @abstractmethod
    async def delete_vectors_by_document(self, collection_name: str, document_id: str) -> bool:
        
        pass