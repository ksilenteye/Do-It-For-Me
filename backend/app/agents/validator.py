"""Validator Agent — checks workflow outputs."""

from app.agents.base import AgentContext, AgentResult, BaseAgent


class ValidatorAgent(BaseAgent):
    name = "validator"

    async def run(self, context: AgentContext) -> AgentResult:
        steps = context.step_results or context.metadata.get("execution_results", [])
        if not steps:
            steps = context.metadata.get("steps", [])

        issues: list[str] = []
        for s in steps:
            if not s.get("success"):
                issues.append(f"Step '{s.get('step')}' failed: {s.get('error', 'unknown')}")

        valid = len(issues) == 0
        return AgentResult(
            success=valid,
            output={"valid": valid, "issues": issues, "checked": len(steps)},
            message="All steps validated" if valid else f"{len(issues)} issue(s) found",
        )
