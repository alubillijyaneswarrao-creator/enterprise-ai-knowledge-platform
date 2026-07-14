from typing import List
from fastapi import APIRouter, Depends
from app.core.auth_deps import admin_required, manager_required
from app.core.dependencies import get_analytics_usecase
from app.application.usecases.analytics_usecase import AnalyticsUsecase
from app.infrastructure.database.models import User

router = APIRouter()

@router.get("/metrics", response_model=dict)
async def get_metrics(
    current_user: User = Depends(manager_required),
    usecase: AnalyticsUsecase = Depends(get_analytics_usecase)
):
    
    metrics = await usecase.get_system_metrics()
    return metrics

@router.get("/audit-logs", response_model=List[dict])
async def get_audit_logs(
    current_user: User = Depends(admin_required),
    usecase: AnalyticsUsecase = Depends(get_analytics_usecase)
):
    
    logs = await usecase.get_audit_logs()
    return [
        {
            "id": log["id"],
            "action": log["action"],
            "resource": log["resource"],
            "details": log["details"],
            "created_at": log["created_at"],
            "user_name": log["user_name"]
        }
        for log in logs
    ]