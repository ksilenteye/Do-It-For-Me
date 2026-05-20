"""Communication Agent — user-facing status updates."""

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.llm_service import llm_service


class CommunicationAgent(BaseAgent):
    name = "communication"

    async def run(self, context: AgentContext) -> AgentResult:
        steps = context.step_results
        summary_lines = []
        for s in steps:
            icon = "✓" if s.get("success") else "✗"
            summary_lines.append(f"{icon} **{s.get('step')}**: {s.get('message', s.get('error', ''))}")

        if context.metadata.get("validation_issues"):
            summary_lines.append(
                f"\n⚠ Validation notes: {', '.join(context.metadata['validation_issues'])}"
            )

        body = "\n".join(summary_lines) if summary_lines else "Workflow completed."

        narrative = await llm_service.complete(
            "You are a professional AI assistant. Summarize workflow results briefly for the user.",
            f"User asked: {context.prompt}\n\nResults:\n{body}",
        )

        return AgentResult(
            success=True,
            output={"summary": narrative, "steps": steps},
            message=narrative,
        )
