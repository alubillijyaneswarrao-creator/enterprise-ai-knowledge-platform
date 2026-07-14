from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List
from app.infrastructure.database.models import User, Document, Message, AuditLog

class AnalyticsUsecase:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_system_metrics(self) -> Dict[str, Any]:
        
        
        storage_result = await self.db.execute(select(func.sum(Document.file_size)))
        total_storage_bytes = storage_result.scalar() or 0
        
        doc_count_result = await self.db.execute(select(func.count(Document.id)))
        total_documents = doc_count_result.scalar() or 0

        msg_count_result = await self.db.execute(
            select(func.count(Message.id)).where(Message.sender == "user")
        )
        total_queries = msg_count_result.scalar() or 0

        tokens_cost_result = await self.db.execute(
            select(func.sum(Message.token_count), func.sum(Message.cost))
        )
        tokens_cost_row = tokens_cost_result.first()
        total_tokens = tokens_cost_row[0] if tokens_cost_row and tokens_cost_row[0] else 0
        total_cost = tokens_cost_row[1] if tokens_cost_row and tokens_cost_row[1] else 0.0

        latency_result = await self.db.execute(
            select(func.avg(Message.latency_ms)).where(Message.sender == "assistant")
        )
        avg_latency = latency_result.scalar() or 0.0

        users_query = (
            select(User.full_name, User.email, func.count(Message.id).label("query_count"))
            .join(Message, func.coalesce(None) == None)
        )
        user_activity_query = (
            select(User.full_name, User.email, func.count(Message.id).label("query_count"))
            .join(Conversation, User.id == Conversation.user_id)
            .join(Message, Conversation.id == Message.conversation_id)
            .where(Message.sender == "user")
            .group_by(User.id)
            .order_by(func.count(Message.id).desc())
            .limit(5)
        )
        user_activity_result = await self.db.execute(user_activity_query)
        top_users = [
            {"name": row[0], "email": row[1], "queries": row[2]}
            for row in user_activity_result.all()
        ]

        daily_query = (
            select(func.date_trunc('day', Message.created_at).label("day"), func.count(Message.id))
            .where(Message.sender == "user")
            .group_by(func.date_trunc('day', Message.created_at))
            .order_by(func.date_trunc('day', Message.created_at).desc())
            .limit(7)
        )
        daily_result = await self.db.execute(daily_query)
        chart_data = [
            {"date": str(row[0].date()) if row[0] else "unknown", "queries": row[1]}
            for row in daily_result.all()
        ]
        chart_data.reverse()

        return {
            "total_storage_mb": round(total_storage_bytes / (1024 * 1024), 2),
            "total_documents": total_documents,
            "total_queries": total_queries,
            "total_tokens": total_tokens,
            "total_cost_usd": round(total_cost, 4),
            "average_latency_ms": int(avg_latency),
            "top_users": top_users,
            "queries_over_time": chart_data
        }

    async def get_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        
        query = (
            select(AuditLog.id, AuditLog.action, AuditLog.resource, AuditLog.details, AuditLog.created_at, User.full_name)
            .outerjoin(User, AuditLog.user_id == User.id)
            .order_by(AuditLog.created_at.desc())
            .limit(limit)
        )
        result = await self.db.execute(query)
        logs = []
        for row in result.all():
            logs.append({
                "id": row[0],
                "action": row[1],
                "resource": row[2],
                "details": row[3],
                "created_at": row[4],
                "user_name": row[5] or "System/Anonymous"
            })
        return logs