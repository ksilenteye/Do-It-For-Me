"""Tool registry — maps step actions to tool instances."""

from app.tools.base import BaseTool
from app.tools.calendar_tool import CalendarTool
from app.tools.document_tool import DocumentTool
from app.tools.email_tool import EmailTool
from app.tools.notion_tool import NotionTool
from app.tools.reminder_tool import ReminderTool
from app.tools.slack_tool import SlackTool
from app.tools.summary_tool import SummaryTool
from app.tools.zapier_tool import ZapierTool

_TOOLS: dict[str, BaseTool] = {
    "schedule_meeting": CalendarTool(),
    "send_email": EmailTool(),
    "create_document": DocumentTool(),
    "set_reminder": ReminderTool(),
    "slack_notify": SlackTool(),
    "notion_page": NotionTool(),
    "zapier_webhook": ZapierTool(),
    "generate_summary": SummaryTool(),
}


def get_tool(action: str) -> BaseTool | None:
    return _TOOLS.get(action)


def list_tools() -> list[dict[str, str]]:
    return [{"name": k, "description": v.description} for k, v in _TOOLS.items()]
