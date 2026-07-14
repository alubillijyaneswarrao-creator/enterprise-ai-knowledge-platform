import logging
from typing import List
from openai import AsyncOpenAI
from sentence_transformers import SentenceTransformer
from app.application.interfaces.embeddings import IEmbeddingService
from app.core.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService(IEmbeddingService):
    def __init__(self):
        self.use_openai = False
        self.openai_client = None
        self.local_model = None

        if settings.OPENAI_API_KEY and not settings.OPENAI_API_KEY.startswith("sk-proj-mock"):
            try:
                self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
                self.use_openai = True
                logger.info("OpenAI Embedding service initialized.")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI Embeddings: {e}. Falling back to SentenceTransformers.")
                
        if not self.use_openai:
            try:
                logger.info("Initializing SentenceTransformers local embedding model ('all-MiniLM-L6-v2')...")
                self.local_model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("Local SentenceTransformers embedding model loaded.")
            except Exception as e:
                logger.error(f"Failed to load local SentenceTransformer: {e}")
                self.local_model = None

    async def embed_query(self, text: str) -> List[float]:
        
        if self.use_openai and self.openai_client:
            try:
                response = await self.openai_client.embeddings.create(
                    model="text-embedding-3-small",
                    input=text
                )
                return response.data[0].embedding
            except Exception as e:
                logger.error(f"OpenAI embedding error: {e}. Trying local fallback.")
                
        if self.local_model:
            import asyncio
            loop = asyncio.get_running_loop()
            embedding = await loop.run_in_executor(None, self.local_model.encode, text)
            return embedding.tolist()
            
        return [0.1] * 1536

    async def embed_documents(self, texts: List[str]) -> List[List[float]]:
        
        if not texts:
            return []

        if self.use_openai and self.openai_client:
            try:
                response = await self.openai_client.embeddings.create(
                    model="text-embedding-3-small",
                    input=texts
                )
                return [item.embedding for item in response.data]
            except Exception as e:
                logger.error(f"OpenAI batch embedding error: {e}. Trying local fallback.")

        if self.local_model:
            import asyncio
            loop = asyncio.get_running_loop()
            embeddings = await loop.run_in_executor(None, self.local_model.encode, texts)
            return embeddings.tolist()

        return [[0.1] * 1536 for _ in texts]