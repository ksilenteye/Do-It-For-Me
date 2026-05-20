"""Reminder creation tool."""

from datetime import datetime
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reminder import Reminder
from app.tools.base import BaseTool, ToolResult


class ReminderTool(BaseTool):
    name = "reminder"
    description = "Set reminders with timezone support"

    _db: AsyncSession | None = None

    def with_db(self, db: AsyncSession) -> "ReminderTool":
        self._db = db
        return self

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        if not params.get("title"):
            return False, "title is required"
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        title = params["title"]
        remind_at_str = params.get("remind_at")
        remind_at = (
            datetime.fromisoformat(remind_at_str.replace("Z", "+00:00"))
            if remind_at_str
            else datetime.utcnow()
        )
        timezone = params.get("timezone", "UTC")

        reminder_id = f"mock_rem_{user_id}_{hash(title) % 10000}"
        if self._db:
            reminder = Reminder(
                user_id=user_id,
                title=title,
                description=params.get("description"),
                remind_at=remind_at,
                timezone=timezone,
                is_recurring=params.get("is_recurring", False),
            )
            self._db.add(reminder)
            await self._db.flush()
            reminder_id = str(reminder.id)

        return ToolResult(
            success=True,
            message=f"Reminder set: {title}",
            data={"reminder_id": reminder_id, "remind_at": remind_at.isoformat()},
        )
