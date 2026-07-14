from abc import ABC, abstractmethod
from typing import Optional, List
from app.infrastructure.database.models import Document, DocumentChunk

class IDocumentRepository(ABC):
    @abstractmethod
    async def get_by_id(self, doc_id: str) -> Optional[Document]:
        pass

    @abstractmethod
    async def create(self, document: Document) -> Document:
        pass

    @abstractmethod
    async def list_documents(self, skip: int = 0, limit: int = 100) -> List[Document]:
        pass

    @abstractmethod
    async def update_status(self, doc_id: str, status: str, error_message: Optional[str] = None) -> Document:
        pass

    @abstractmethod
    async def add_chunks(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        pass

    @abstractmethod
    async def get_chunks_by_document(self, doc_id: str) -> List[DocumentChunk]:
        pass

    @abstractmethod
    async def delete(self, doc_id: str) -> bool:
        pass