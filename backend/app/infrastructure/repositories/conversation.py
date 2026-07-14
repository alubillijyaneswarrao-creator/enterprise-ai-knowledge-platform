from typing import Optional, List
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.repositories.conversation import IConversationRepository
from app.infrastructure.database.models import Conversation, Message

class ConversationRepository(IConversationRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, conversation_id: str) -> Optional[Conversation]:
        result = await self.db.execute(select(Conversation).where(Conversation.id == conversation_id))
        return result.scalars().first()

    async def create(self, conversation: Conversation) -> Conversation:
        self.db.add(conversation)
        await self.db.flush()
        return conversation

    async def get_user_conversations(self, user_id: str, skip: int = 0, limit: int = 100) -> List[Conversation]:
        result = await self.db.execute(
            select(Conversation)
            .where(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def add_message(self, message: Message) -> Message:
        self.db.add(message)
        conv = await self.get_by_id(message.conversation_id)
        if conv:
            from datetime import datetime
            conv.updated_at = datetime.utcnow()
            self.db.add(conv)
        await self.db.flush()
        return message

    async def get_messages(self, conversation_id: str) -> List[Message]:
        result = await self.db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        return list(result.scalars().all())

    async def delete(self, conversation_id: str) -> bool:
        conv = await self.get_by_id(conversation_id)
        if conv:
            await self.db.delete(conv)
            await self.db.flush()
            return True
        return False