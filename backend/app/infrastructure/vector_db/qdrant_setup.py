import logging
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams, PointStruct
from app.core.config import settings

logger = logging.getLogger(__name__)

class QdrantManager:
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            api_key=settings.QDRANT_API_KEY if settings.QDRANT_API_KEY != "qdrant_api_key_secure_change_me" else None,
            timeout=10.0
        )

    def initialize_collection(self, collection_name: str, vector_size: int = 1536):
        
        try:
            collections = self.client.get_collections().collections
            exists = any(c.name == collection_name for c in collections)
            
            if not exists:
                logger.info(f"Creating Qdrant collection: {collection_name} with size {vector_size}")
                self.client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(
                        size=vector_size,
                        distance=Distance.COSINE
                    )
                )
                
                self.client.create_payload_index(
                    collection_name=collection_name,
                    field_name="document_id",
                    field_schema="keyword"
                )
                self.client.create_payload_index(
                    collection_name=collection_name,
                    field_name="uploaded_by_id",
                    field_schema="keyword"
                )
                self.client.create_payload_index(
                    collection_name=collection_name,
                    field_name="role_access",
                    field_schema="keyword"
                )
                logger.info(f"Collection {collection_name} and payload indexes created successfully.")
            else:
                logger.info(f"Qdrant collection {collection_name} already exists.")
        except Exception as e:
            logger.error(f"Error initializing Qdrant collection {collection_name}: {e}")
            raise

qdrant_manager = QdrantManager()