from abc import ABC, abstractmethod
from typing import List
from app.infrastructure.database.models import AuditLog

class IAuditLogRepository(ABC):
    @abstractmethod
    async def log(self, audit_log: AuditLog) -> AuditLog:
        pass

    @abstractmethod
    async def list_logs(self, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        pass

    @abstractmethod
    async def get_by_user(self, user_id: str, limit: int = 50) -> List[AuditLog]:
        pass