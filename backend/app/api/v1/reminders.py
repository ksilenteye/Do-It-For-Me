"""Reminders API."""

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.reminder import Reminder
from app.models.user import User
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("")
async def list_reminders(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Reminder)
        .where(Reminder.user_id == user.id, Reminder.status == "active")
        .order_by(Reminder.remind_at.asc())
        .limit(50)
    )
    reminders = result.scalars().all()
    return APIResponse(
        data=[
            {
                "id": r.id,
                "title": r.title,
                "remind_at": r.remind_at.isoformat(),
                "timezone": r.timezone,
            }
            for r in reminders
        ]
    )
