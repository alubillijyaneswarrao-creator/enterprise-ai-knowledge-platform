import logging
from typing import Dict, Any
from app.application.agents.base_agent import BaseAgent
from app.application.interfaces.llm import ILLMService
from app.application.interfaces.embeddings import IEmbeddingService
from app.application.interfaces.vector_db import IVectorDBService
from app.infrastructure.rag.reranker import reranker_service

logger = logging.getLogger(__name__)

class RAGAgent(BaseAgent):
    def __init__(
        self,
        llm_service: ILLMService,
        embedding_service: IEmbeddingService,
        vector_db_service: IVectorDBService
    ):
        super().__init__(
            name="RAG Agent",
            description="Retrieves company knowledge and document contents to answer questions.",
            llm_service=llm_service
        )
        self.embedding_service = embedding_service
        self.vector_db_service = vector_db_service
        self.reranker = reranker_service

    async def run(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        logger.info("RAG Agent executing retrieval...")
        
        try:
            query_vector = await self.embedding_service.embed_query(query)
            
            hits = await self.vector_db_service.search_vectors(
                collection_name="enterprise_documents",
                query_vector=query_vector,
                limit=10
            )
            
            if not hits:
                return {
                    "agent_name": self.name,
                    "status": "success",
                    "output": "No document references were found matching this query in the knowledge base.",
                    "citations": []
                }
                
            reranked_hits = await self.reranker.rerank(query, hits, top_k=4)
            
            context_texts = []
            citations = []
            
            for idx, hit in enumerate(reranked_hits):
                payload = hit["payload"]
                content = payload.get("content", "")
                doc_id = payload.get("document_id", "unknown")
                chunk_idx = payload.get("chunk_index", 0)
                
                context_texts.append(f"Source [{idx+1}] (Doc ID: {doc_id}):\n{content}")
                citations.append({
                    "source_index": idx + 1,
                    "document_id": doc_id,
                    "chunk_index": chunk_idx,
                    "content": content[:150] + "..."
                })
                
            context_block = "\n\n".join(context_texts)
            
            system_prompt = (
                "You are an expert Enterprise Document Assistant.\n"
                "Your objective is to answer the user query based ONLY on the provided document contexts.\n"
                "Always cite your sources using the Source Index (e.g., [1], [2]) when making claims.\n"
                "If the context does not contain the answer, say that you cannot find the details in the knowledge base.\n\n"
                f"Document Context:\n{context_block}"
            )
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ]
            
            response = await self.llm_service.generate_response(messages)
            
            return {
                "agent_name": self.name,
                "status": "success",
                "output": response,
                "citations": citations
            }
            
        except Exception as e:
            logger.error(f"RAG Agent execution failed: {e}", exc_info=True)
            return {
                "agent_name": self.name,
                "status": "failed",
                "output": f"RAG search error: {str(e)}",
                "citations": []
            }