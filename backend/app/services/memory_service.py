"""Memory & context — preferences, contacts, conversation history."""

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.workflow import Workflow


class MemoryService:
    def __init__(self, db: AsyncSession | None = None) -> None:
        self._db = db

    async def get_user_context(self, user_id: int) -> dict[str, Any]:
        if not self._db:
            return {}
        result = await self._db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        prefs = {}
        if user and user.preferences:
            try:
                prefs = json.loads(user.preferences)
            except json.JSONDecodeError:
                pass

        recent = await self._get_recent_workflows(user_id, limit=5)
        return {
            "preferences": prefs,
            "recent_workflows": recent,
            "frequent_contacts": prefs.get("contacts", ["client", "candidate", "team"]),
        }

    async def _get_recent_workflows(self, user_id: int, limit: int = 5) -> list[dict]:
        if not self._db:
            return []
        result = await self._db.execute(
            select(Workflow)
            .where(Workflow.user_id == user_id)
            .order_by(Workflow.created_at.desc())
            .limit(limit)
        )
        workflows = result.scalars().all()
        return [{"title": w.title, "status": w.status} for w in workflows]

    async def save_preferences(self, user_id: int, prefs: dict[str, Any]) -> None:
        if not self._db:
            return
        result = await self._db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if user:
            user.preferences = json.dumps(prefs)
            await self._db.flush()

    async def suggest_workflows(self, user_id: int) -> list[str]:
        context = await self.get_user_context(user_id)
        recent = context.get("recent_workflows", [])
        if not recent:
            return [
                "Schedule a client meeting tomorrow at 4 PM and send an agenda email",
                "Create a project summary from today's meeting notes",
                "Set a reminder to follow up with the team on Friday",
            ]
        return [
            "Repeat your last successful workflow with updated dates",
            "Generate a weekly status report from recent activities",
        ]
