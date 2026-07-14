import io
import uuid
import logging
from typing import BinaryIO, List
from fastapi import BackgroundTasks
from app.infrastructure.database.models import Document, DocumentChunk
from app.domain.repositories.document import IDocumentRepository
from app.application.interfaces.storage import IStorageService
from app.application.interfaces.embeddings import IEmbeddingService
from app.application.interfaces.vector_db import IVectorDBService
from app.infrastructure.rag.document_parser import extract_text_from_stream
from app.infrastructure.rag.chunker import RecursiveCharacterChunker

logger = logging.getLogger(__name__)

class DocumentUsecase:
    def __init__(
        self,
        document_repo: IDocumentRepository,
        storage_service: IStorageService,
        embedding_service: IEmbeddingService,
        vector_db_service: IVectorDBService
    ):
        self.document_repo = document_repo
        self.storage_service = storage_service
        self.embedding_service = embedding_service
        self.vector_db_service = vector_db_service
        self.chunker = RecursiveCharacterChunker(chunk_size=1000, chunk_overlap=150)

    async def ingest_document(
        self,
        file_bytes: bytes,
        file_name: str,
        mime_type: str,
        file_size: int,
        uploaded_by_id: str,
        background_tasks: BackgroundTasks
    ) -> Document:
        
        new_doc = Document(
            id=str(uuid.uuid4()),
            title=file_name,
            file_path="",
            file_size=file_size,
            mime_type=mime_type,
            status="processing",
            uploaded_by_id=uploaded_by_id
        )
        await self.document_repo.create(new_doc)
        
        file_stream = io.BytesIO(file_bytes)
        file_path = await self.storage_service.upload_file(file_stream, file_name, folder="documents")
        new_doc.file_path = file_path
        
        background_tasks.add_task(
            self._process_document_background,
            new_doc.id,
            file_bytes,
            mime_type
        )
        
        return new_doc

    async def _process_document_background(self, doc_id: str, file_bytes: bytes, mime_type: str):
        
        logger.info(f"Background parsing started for document: {doc_id}")
        try:
            file_stream = io.BytesIO(file_bytes)
            extracted_text = extract_text_from_stream(file_stream, mime_type)
            
            if not extracted_text.strip():
                raise ValueError("No text extracted from document.")
                
            chunks = self.chunker.chunk_text(extracted_text)
            logger.info(f"Split document {doc_id} into {len(chunks)} chunks.")
            
            if not chunks:
                raise ValueError("Text chunking resulted in empty chunks.")
                
            embeddings = await self.embedding_service.embed_documents(chunks)
            
            db_chunks = []
            qdrant_points = []
            
            for idx, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
                vector_uuid = str(uuid.uuid4())
                
                db_chunk = DocumentChunk(
                    id=str(uuid.uuid4()),
                    document_id=doc_id,
                    chunk_index=idx,
                    content=chunk_text,
                    vector_id=vector_uuid,
                    metadata_json={"doc_id": doc_id, "chunk_index": idx}
                )
                db_chunks.append(db_chunk)
                
                qdrant_points.append({
                    "id": vector_uuid,
                    "vector": embedding,
                    "payload": {
                        "document_id": doc_id,
                        "chunk_index": idx,
                        "content": chunk_text
                    }
                })
                
            await self.document_repo.add_chunks(db_chunks)
            await self.vector_db_service.upsert_vectors("enterprise_documents", qdrant_points)
            
            await self.document_repo.update_status(doc_id, "completed")
            logger.info(f"Ingestion pipeline completed for document: {doc_id}")
            
            from app.infrastructure.cache.redis_publisher import publish_notification
            doc_record = await self.document_repo.get_by_id(doc_id)
            if doc_record:
                await publish_notification(
                    user_id=doc_record.uploaded_by_id,
                    event="document_status",
                    data={"doc_id": doc_id, "title": doc_record.title, "status": "completed"}
                )
            
        except Exception as e:
            logger.error(f"Failed background parsing for document {doc_id}: {e}", exc_info=True)
            try:
                await self.document_repo.update_status(doc_id, "failed", str(e))
                from app.infrastructure.cache.redis_publisher import publish_notification
                doc_record = await self.document_repo.get_by_id(doc_id)
                if doc_record:
                    await publish_notification(
                        user_id=doc_record.uploaded_by_id,
                        event="document_status",
                        data={"doc_id": doc_id, "title": doc_record.title, "status": "failed", "error": str(e)}
                    )
            except Exception as sql_err:
                logger.error(f"Could not write failure status to DB: {sql_err}")

    async def list_documents(self) -> List[Document]:
        return await self.document_repo.list_documents()

    async def delete_document(self, doc_id: str) -> bool:
        doc = await self.document_repo.get_by_id(doc_id)
        if not doc:
            return False
            
        if doc.file_path:
            await self.storage_service.delete_file(doc.file_path)
            
        await self.vector_db_service.delete_vectors_by_document("enterprise_documents", doc_id)
        
        return await self.document_repo.delete(doc_id)