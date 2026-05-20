"""Planner Agent — breaks tasks into workflow steps."""

from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.memory_service import MemoryService
from app.services.task_engine import TaskUnderstandingEngine


class PlannerAgent(BaseAgent):
    name = "planner"

    def __init__(self) -> None:
        self.engine = TaskUnderstandingEngine()
        self.memory = MemoryService()

    async def run(self, context: AgentContext) -> AgentResult:
        user_context = await self.memory.get_user_context(context.user_id)
        plan = await self.engine.parse(context.prompt, user_context)
        return AgentResult(
            success=True,
            output=plan.model_dump(),
            message=f"Planned {len(plan.workflow)} step(s): {plan.intent_summary}",
        )
