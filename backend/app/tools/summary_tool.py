"""AI summary generation."""

from typing import Any

from app.services.llm_service import llm_service
from app.tools.base import BaseTool, ToolResult


class SummaryTool(BaseTool):
    name = "summary"
    description = "Generate summaries from text"

    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        if not params.get("text"):
            return False, "text is required"
        return True, None

    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        text = params["text"]
        summary = await llm_service.complete(
            "Summarize the following text concisely with bullet points.",
            text,
        )
        return ToolResult(
            success=True,
            message="Summary generated",
            data={"summary": summary},
        )
