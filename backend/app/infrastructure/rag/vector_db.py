import uuid
import logging
from typing import List, Dict, Any, Optional
from qdrant_client.http.models import PointStruct, Filter, FieldCondition, MatchValue
from app.application.interfaces.vector_db import IVectorDBService
from app.infrastructure.vector_db.qdrant_setup import qdrant_manager

logger = logging.getLogger(__name__)

class VectorDBService(IVectorDBService):
    def __init__(self):
        self.manager = qdrant_manager
        self.client = qdrant_manager.client

    async def upsert_vectors(self, collection_name: str, points: List[Dict[str, Any]]) -> bool:
        
        try:
            qdrant_points = []
            for p in points:
                pt_id = p.get("id") or str(uuid.uuid4())
                qdrant_points.append(
                    PointStruct(
                        id=pt_id,
                        vector=p["vector"],
                        payload=p["payload"]
                    )
                )
            
            self.client.upsert(
                collection_name=collection_name,
                points=qdrant_points
            )
            return True
        except Exception as e:
            logger.error(f"Error upserting vectors to collection {collection_name}: {e}")
            return False

    async def search_vectors(
        self,
        collection_name: str,
        query_vector: List[float],
        limit: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        
        try:
            qdrant_filter = None
            if filter_metadata:
                conditions = []
                for key, val in filter_metadata.items():
                    conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=val)
                        )
                    )
                qdrant_filter = Filter(must=conditions)

            search_result = self.client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                query_filter=qdrant_filter,
                limit=limit
            )

            return [
                {
                    "id": hit.id,
                    "score": hit.score,
                    "payload": hit.payload
                }
                for hit in search_result
            ]
        except Exception as e:
            logger.error(f"Error searching vectors in collection {collection_name}: {e}")
            return []

    async def delete_vectors_by_document(self, collection_name: str, document_id: str) -> bool:
        
        try:
            self.client.delete(
                collection_name=collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="document_id",
                            match=MatchValue(value=document_id)
                        )
                    ]
                )
            )
            return True
        except Exception as e:
            logger.error(f"Error deleting vectors for document {document_id}: {e}")
            return False