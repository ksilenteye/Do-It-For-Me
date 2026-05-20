"""Analytics dashboard data."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.task_log import TaskLog
from app.models.user import User
from app.models.workflow import Workflow
from app.schemas.common import APIResponse
from app.services.memory_service import MemoryService

router = APIRouter()


@router.get("/dashboard")
async def dashboard_analytics(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)

    total = await db.scalar(
        select(func.count(Workflow.id)).where(Workflow.user_id == user.id)
    )
    completed = await db.scalar(
        select(func.count(Workflow.id)).where(
            Workflow.user_id == user.id, Workflow.status == "completed"
        )
    )
    recent = await db.scalar(
        select(func.count(Workflow.id)).where(
            Workflow.user_id == user.id, Workflow.created_at >= week_ago
        )
    )
    log_count = await db.scalar(
        select(func.count(TaskLog.id)).join(Workflow).where(Workflow.user_id == user.id)
    )

    memory = MemoryService(db)
    suggestions = await memory.suggest_workflows(user.id)

    return APIResponse(
        data={
            "total_workflows": total or 0,
            "completed_workflows": completed or 0,
            "workflows_this_week": recent or 0,
            "total_logs": log_count or 0,
            "success_rate": round((completed / total * 100) if total else 0, 1),
            "suggestions": suggestions,
        }
    )
