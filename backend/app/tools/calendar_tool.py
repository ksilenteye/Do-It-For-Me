"""Google Calendar integration with mock fallback."""

from datetime import datetime, timedelta
from typing import Any

from app.config import get_settings
from app.tools.base import BaseTool, ToolResult

settings = get_settings()


class CalendarTool(BaseTool):
    name = "calendar"
    description = "Schedule meetings and manage calendar events"

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        if not params.get("date"):
            return False, "date is required"
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        title = params.get("title", "Meeting")
        date_str = params.get("date", "tomorrow")
        time_str = params.get("time", "4 PM")
        duration = int(params.get("duration_minutes", 60))
        timezone = params.get("timezone", "UTC")

        start = self._parse_datetime(date_str, time_str)

        if settings.google_client_id:
            result = await self._google_create_event(user_id, title, start, duration, timezone)
            if result:
                return result

        event_id = f"mock_evt_{user_id}_{int(start.timestamp())}"
        return ToolResult(
            success=True,
            message=f"Meeting '{title}' scheduled for {start.isoformat()}",
            data={
                "event_id": event_id,
                "title": title,
                "start": start.isoformat(),
                "end": (start + timedelta(minutes=duration)).isoformat(),
                "timezone": timezone,
                "mode": "mock",
            },
        )

    def _parse_datetime(self, date_str: str, time_str: str) -> datetime:
        base = datetime.utcnow()
        if "tomorrow" in date_str.lower():
            base += timedelta(days=1)
        hour = 16
        if "pm" in time_str.lower():
            import re

            m = re.search(r"(\d{1,2})", time_str)
            if m:
                hour = int(m.group(1))
                if hour < 12:
                    hour += 12
        return base.replace(hour=hour, minute=0, second=0, microsecond=0)

    async def _google_create_event(
        self, user_id: int, title: str, start: datetime, duration: int, tz: str
    ) -> ToolResult | None:
        # Real Google API would use stored OAuth tokens per user
        return None
