from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database.connection import get_db
from app.infrastructure.repositories.user import UserRepository
from app.infrastructure.repositories.document import DocumentRepository
from app.infrastructure.repositories.conversation import ConversationRepository
from app.infrastructure.repositories.audit_log import AuditLogRepository

from app.infrastructure.storage.s3_storage import S3StorageService
from app.infrastructure.rag.embeddings import EmbeddingService
from app.infrastructure.rag.vector_db import VectorDBService
from app.infrastructure.llm.llm_service import LLMService

_storage_service = S3StorageService()
_embedding_service = EmbeddingService()
_vector_db_service = VectorDBService()
_llm_service = LLMService()

def get_storage_service() -> S3StorageService:
    return _storage_service

def get_embedding_service() -> EmbeddingService:
    return _embedding_service

def get_vector_db_service() -> VectorDBService:
    return _vector_db_service

def get_llm_service() -> LLMService:
    return _llm_service

def get_user_repository(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)

def get_document_repository(db: AsyncSession = Depends(get_db)) -> DocumentRepository:
    return DocumentRepository(db)

def get_conversation_repository(db: AsyncSession = Depends(get_db)) -> ConversationRepository:
    return ConversationRepository(db)

def get_audit_log_repository(db: AsyncSession = Depends(get_db)) -> AuditLogRepository:
    return AuditLogRepository(db)

from app.application.usecases.document_usecase import DocumentUsecase

def get_document_usecase(
    document_repo = Depends(get_document_repository),
    storage_service = Depends(get_storage_service),
    embedding_service = Depends(get_embedding_service),
    vector_db_service = Depends(get_vector_db_service)
) -> DocumentUsecase:
    return DocumentUsecase(document_repo, storage_service, embedding_service, vector_db_service)

from app.application.usecases.analytics_usecase import AnalyticsUsecase

def get_analytics_usecase(db: AsyncSession = Depends(get_db)) -> AnalyticsUsecase:
    return AnalyticsUsecase(db)

from app.application.agents.planner_agent import PlannerAgent
from app.application.agents.rag_agent import RAGAgent
from app.application.agents.sql_agent import SQLAgent
from app.application.agents.python_agent import PythonAgent
from app.application.agents.code_agent import CodeAgent
from app.application.agents.manager_agent import ManagerAgent

def get_planner_agent(llm_service = Depends(get_llm_service)) -> PlannerAgent:
    return PlannerAgent(llm_service)

def get_rag_agent(
    llm_service = Depends(get_llm_service),
    embedding_service = Depends(get_embedding_service),
    vector_db_service = Depends(get_vector_db_service)
) -> RAGAgent:
    return RAGAgent(llm_service, embedding_service, vector_db_service)

def get_sql_agent(
    llm_service = Depends(get_llm_service),
    db: AsyncSession = Depends(get_db)
) -> SQLAgent:
    return SQLAgent(llm_service, db)

def get_python_agent(llm_service = Depends(get_llm_service)) -> PythonAgent:
    return PythonAgent(llm_service)

def get_code_agent(llm_service = Depends(get_llm_service)) -> CodeAgent:
    return CodeAgent(llm_service)

def get_manager_agent(
    llm_service = Depends(get_llm_service),
    planner = Depends(get_planner_agent),
    rag = Depends(get_rag_agent),
    sql = Depends(get_sql_agent),
    python = Depends(get_python_agent),
    code = Depends(get_code_agent)
) -> ManagerAgent:
    return ManagerAgent(llm_service, planner, rag, sql, python, code)