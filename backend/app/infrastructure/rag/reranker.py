import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

class RerankerService:
    def __init__(self):
        self.local_model = None
        self.use_local = False
        
        try:
            from sentence_transformers import CrossEncoder
            logger.info("Initializing Cross-Encoder reranking model ('cross-encoder/ms-marco-MiniLM-L-6-v2')...")
            self.local_model = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
            self.use_local = True
            logger.info("Cross-Encoder reranking model loaded successfully.")
        except Exception as e:
            logger.warning(f"Could not load local Cross-Encoder reranker: {e}. Falling back to default vector similarity scores.")
            self.use_local = False

    async def rerank(self, query: str, documents: List[Dict[str, Any]], top_k: int = 3) -> List[Dict[str, Any]]:
        
        if not documents:
            return []

        if not self.use_local or not self.local_model:
            sorted_docs = sorted(documents, key=lambda x: x.get("score", 0.0), reverse=True)
            return sorted_docs[:top_k]

        try:
            import asyncio
            pairs = [[query, doc["payload"]["content"]] for doc in documents]
            
            loop = asyncio.get_running_loop()
            scores = await loop.run_in_executor(None, self.local_model.predict, pairs)
            
            for doc, score in zip(documents, scores):
                doc["rerank_score"] = float(score)
                
            sorted_docs = sorted(documents, key=lambda x: x.get("rerank_score", 0.0), reverse=True)
            return sorted_docs[:top_k]
        except Exception as e:
            logger.error(f"Error during reranking process: {e}. Falling back to vector score.")
            sorted_docs = sorted(documents, key=lambda x: x.get("score", 0.0), reverse=True)
            return sorted_docs[:top_k]

reranker_service = RerankerService()