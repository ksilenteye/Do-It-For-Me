"""Executor Agent — runs tool actions for each step."""

import json

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.tools.registry import get_tool
from app.tools.reminder_tool import ReminderTool


class ExecutorAgent(BaseAgent):
    name = "executor"

    def __init__(self, db=None) -> None:
        self._db = db

    async def run(self, context: AgentContext) -> AgentResult:
        workflow = context.plan.get("workflow", [])
        results: list[dict] = []

        for i, step in enumerate(workflow):
            action = step.get("step") if isinstance(step, dict) else step.step
            params = step.get("params", {}) if isinstance(step, dict) else step.params

            tool = get_tool(action)
            if not tool:
                results.append(
                    {"step": action, "success": False, "error": f"Unknown action: {action}"}
                )
                continue

            if isinstance(tool, ReminderTool) and self._db:
                tool = tool.with_db(self._db)

            result = await tool.run(params, context.user_id)
            results.append(
                {
                    "step": action,
                    "success": result.success,
                    "message": result.message,
                    "data": result.data,
                    "error": result.error,
                }
            )

        all_ok = all(r.get("success") for r in results)
        return AgentResult(
            success=all_ok,
            output={"steps": results},
            message=f"Executed {len(results)} step(s)",
        )
