from abc import ABC, abstractmethod
from typing import Optional, List
from app.infrastructure.database.models import Conversation, Message

class IConversationRepository(ABC):
    @abstractmethod
    async def get_by_id(self, conversation_id: str) -> Optional[Conversation]:
        pass

    @abstractmethod
    async def create(self, conversation: Conversation) -> Conversation:
        pass

    @abstractmethod
    async def get_user_conversations(self, user_id: str, skip: int = 0, limit: int = 100) -> List[Conversation]:
        pass

    @abstractmethod
    async def add_message(self, message: Message) -> Message:
        pass

    @abstractmethod
    async def get_messages(self, conversation_id: str) -> List[Message]:
        pass

    @abstractmethod
    async def delete(self, conversation_id: str) -> bool:
        pass