"""Zapier webhook integration."""

from typing import Any

import httpx

from app.config import get_settings
from app.tools.base import BaseTool, ToolResult

settings = get_settings()


class ZapierTool(BaseTool):
    name = "zapier"
    description = "Trigger Zapier automations via webhook"

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        payload = params.get("payload", {"event": "workflow_step", "user_id": user_id})
        webhook = params.get("webhook_url") or settings.zapier_webhook_url

        if webhook:
            async with httpx.AsyncClient() as client:
                resp = await client.post(webhook, json=payload, timeout=30)
                return ToolResult(
                    success=resp.status_code < 400,
                    message="Zapier webhook triggered",
                    data={"status_code": resp.status_code},
                )

        return ToolResult(
            success=True,
            message="Zapier webhook simulated",
            data={"payload": payload, "mode": "mock"},
        )
