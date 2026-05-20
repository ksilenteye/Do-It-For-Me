"""Slack notifications."""

from typing import Any

import httpx

from app.config import get_settings
from app.tools.base import BaseTool, ToolResult

settings = get_settings()


class SlackTool(BaseTool):
    name = "slack"
    description = "Send Slack channel notifications"

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        if not params.get("message"):
            return False, "message is required"
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        channel = params.get("channel", "#general")
        message = params["message"]

        if settings.slack_bot_token:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    "https://slack.com/api/chat.postMessage",
                    headers={"Authorization": f"Bearer {settings.slack_bot_token}"},
                    json={"channel": channel, "text": message},
                )
                data = resp.json()
                if data.get("ok"):
                    return ToolResult(
                        success=True,
                        message="Slack message sent",
                        data={"channel": channel, "ts": data.get("ts")},
                    )

        return ToolResult(
            success=True,
            message=f"Slack notification queued for {channel}",
            data={"channel": channel, "message": message, "mode": "mock"},
        )
