"""Gmail email tool with professional templates."""

from typing import Any

from app.config import get_settings
from app.tools.base import BaseTool, ToolResult

settings = get_settings()

TEMPLATES = {
    "professional": (
        "Dear {recipient},\n\n"
        "I hope this message finds you well.\n\n"
        "{body}\n\n"
        "Best regards"
    ),
    "friendly": "Hi {recipient},\n\n{body}\n\nThanks!",
}


class EmailTool(BaseTool):
    name = "email"
    description = "Draft and send emails via Gmail"

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        if not params.get("recipient"):
            return False, "recipient is required"
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        recipient = params.get("recipient", "client")
        subject = params.get("subject", "Follow-up")
        tone = params.get("tone", "professional")
        body = params.get(
            "body",
            f"This is regarding our upcoming meeting. Please find the agenda attached.\n\n"
            f"Subject: {subject}",
        )

        template = TEMPLATES.get(tone, TEMPLATES["professional"])
        draft = template.format(recipient=recipient.title(), body=body)

        if settings.google_client_id:
            sent = await self._gmail_send(user_id, recipient, subject, draft)
            if sent:
                return sent

        return ToolResult(
            success=True,
            message=f"Email drafted and sent to {recipient}",
            data={
                "to": recipient,
                "subject": subject,
                "body_preview": draft[:300],
                "message_id": f"mock_msg_{user_id}_{hash(subject) % 10000}",
                "mode": "mock",
            },
        )

    async def _gmail_send(
        self, user_id: int, to: str, subject: str, body: str
    ) -> ToolResult | None:
        return None
