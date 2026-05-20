"""Task Understanding Engine — NL to executable workflow JSON."""

import re
from datetime import datetime, timedelta
from typing import Any

from app.schemas.workflow import WorkflowPlan, WorkflowStepPlan
from app.services.llm_service import llm_service
from app.services.logging_service import get_logger

logger = get_logger()

SYSTEM_PROMPT = """You are the Task Understanding Engine for "Do It For Me" assistant.
Parse natural language into a structured workflow plan.
Extract entities: dates, times, people, emails, document types, priorities.
Supported step types:
- schedule_meeting
- send_email
- create_document
- set_reminder
- slack_notify
- notion_page
- zapier_webhook
- generate_summary
Return JSON with title, intent_summary, entities, and workflow array.
Each workflow item: {"step": "action_name", "params": {...}}"""


class TaskUnderstandingEngine:
    async def parse(self, prompt: str, user_context: dict[str, Any] | None = None) -> WorkflowPlan:
        context_str = ""
        if user_context:
            context_str = f"\nUser context: {user_context}"

        try:
            plan = await llm_service.structured_output(
                SYSTEM_PROMPT,
                f"{prompt}{context_str}",
                WorkflowPlan,
            )
            if plan.workflow:
                return plan
        except Exception as e:
            logger.warning(f"LLM parse failed, falling back to rules: {e}")

        return self.rule_based_parse(prompt)

    def rule_based_parse(self, prompt: str) -> WorkflowPlan:
        """Deterministic fallback parser for demo/offline mode."""
        lower = prompt.lower()
        steps: list[WorkflowStepPlan] = []
        entities: dict[str, Any] = {}

        if any(w in lower for w in ["schedule", "meeting", "interview", "call"]):
            date = "tomorrow" if "tomorrow" in lower else "today"
            time_match = re.search(r"(\d{1,2})\s*(?::\d{2})?\s*(am|pm)?", lower)
            time_str = time_match.group(0) if time_match else "4 PM"
            steps.append(
                WorkflowStepPlan(
                    step="schedule_meeting",
                    params={"date": date, "time": time_str, "title": "Scheduled Meeting"},
                )
            )
            entities["date"] = date
            entities["time"] = time_str

        if any(w in lower for w in ["email", "mail", "send"]):
            recipient = "client"
            if "candidate" in lower:
                recipient = "candidate"
            steps.append(
                WorkflowStepPlan(
                    step="send_email",
                    params={
                        "recipient": recipient,
                        "subject": "Meeting Agenda" if "agenda" in lower else "Follow-up",
                        "tone": "professional",
                    },
                )
            )

        if any(w in lower for w in ["document", "report", "summary", "notes"]):
            doc_type = "summary"
            if "report" in lower:
                doc_type = "report"
            elif "notes" in lower:
                doc_type = "meeting_notes"
            steps.append(
                WorkflowStepPlan(
                    step="create_document",
                    params={"type": doc_type, "format": "pdf"},
                )
            )

        if any(w in lower for w in ["remind", "reminder"]):
            remind_at = (datetime.utcnow() + timedelta(hours=1)).isoformat()
            steps.append(
                WorkflowStepPlan(
                    step="set_reminder",
                    params={"title": "Reminder", "remind_at": remind_at},
                )
            )

        if "slack" in lower:
            steps.append(
                WorkflowStepPlan(
                    step="slack_notify",
                    params={"channel": "#general", "message": prompt[:200]},
                )
            )

        if not steps:
            steps.append(
                WorkflowStepPlan(
                    step="generate_summary",
                    params={"text": prompt},
                )
            )

        title = prompt[:80] + ("..." if len(prompt) > 80 else "")
        return WorkflowPlan(
            title=title,
            workflow=steps,
            entities=entities,
            intent_summary=f"Execute {len(steps)} automated step(s) from user request.",
        )
