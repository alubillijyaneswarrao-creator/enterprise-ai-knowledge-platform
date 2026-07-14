from typing import Optional, List
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.repositories.document import IDocumentRepository
from app.infrastructure.database.models import Document, DocumentChunk

class DocumentRepository(IDocumentRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, doc_id: str) -> Optional[Document]:
        result = await self.db.execute(select(Document).where(Document.id == doc_id))
        return result.scalars().first()

    async def create(self, document: Document) -> Document:
        self.db.add(document)
        await self.db.flush()
        return document

    async def list_documents(self, skip: int = 0, limit: int = 100) -> List[Document]:
        result = await self.db.execute(
            select(Document).order_by(Document.created_at.desc()).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def update_status(self, doc_id: str, status: str, error_message: Optional[str] = None) -> Document:
        doc = await self.get_by_id(doc_id)
        if not doc:
            raise ValueError(f"Document with ID {doc_id} not found.")
        doc.status = status
        doc.error_message = error_message
        self.db.add(doc)
        await self.db.flush()
        return doc

    async def add_chunks(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        self.db.add_all(chunks)
        await self.db.flush()
        return chunks

    async def get_chunks_by_document(self, doc_id: str) -> List[DocumentChunk]:
        result = await self.db.execute(
            select(DocumentChunk).where(DocumentChunk.document_id == doc_id).order_by(DocumentChunk.chunk_index)
        )
        return list(result.scalars().all())

    async def delete(self, doc_id: str) -> bool:
        doc = await self.get_by_id(doc_id)
        if doc:
            await self.db.delete(doc)
            await self.db.flush()
            return True
        return False