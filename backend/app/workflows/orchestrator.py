"""Workflow Orchestrator — sequential execution with state tracking."""

import json
from collections.abc import AsyncGenerator
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.agents.base import AgentContext
from app.agents.communication import CommunicationAgent
from app.agents.executor import ExecutorAgent
from app.agents.planner import PlannerAgent
from app.agents.validator import ValidatorAgent
from app.models.task_log import TaskLog
from app.models.workflow import Workflow, WorkflowStep
from app.services.logging_service import get_logger

logger = get_logger()
MAX_RETRIES = 2


class WorkflowOrchestrator:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent(db)
        self.validator = ValidatorAgent()
        self.communicator = CommunicationAgent()

    async def _log(self, workflow_id: int, message: str, level: str = "info", meta: dict | None = None) -> None:
        entry = TaskLog(
            workflow_id=workflow_id,
            level=level,
            message=message,
            metadata_json=json.dumps(meta) if meta else None,
        )
        self.db.add(entry)
        await self.db.flush()
        logger.info(f"[WF-{workflow_id}] {message}")

    async def create_workflow(self, user_id: int, prompt: str) -> Workflow:
        wf = Workflow(user_id=user_id, title=prompt[:80], prompt=prompt, status="pending")
        self.db.add(wf)
        await self.db.flush()
        await self._log(wf.id, "Workflow created")
        return wf

    async def run_workflow(self, workflow_id: int, user_id: int) -> dict[str, Any]:
        wf = await self._load_workflow(workflow_id, user_id)
        if not wf:
            raise ValueError("Workflow not found")

        wf.status = "running"
        await self._log(workflow_id, "Starting workflow execution")

        ctx = AgentContext(user_id=user_id, workflow_id=workflow_id, prompt=wf.prompt)

        # 1. Plan
        plan_result = await self.planner.run(ctx)
        plan = plan_result.output
        wf.plan_json = json.dumps(plan)
        wf.title = plan.get("title", wf.title)
        await self._create_steps(wf, plan)
        await self._log(workflow_id, plan_result.message, meta={"phase": "plan"})

        ctx.plan = plan

        # 2. Execute
        exec_result = await self.executor.run(ctx)
        steps_output = exec_result.output.get("steps", [])
        await self._update_step_results(wf, steps_output)
        ctx.step_results = steps_output
        ctx.metadata["execution_results"] = steps_output
        await self._log(workflow_id, exec_result.message, meta={"phase": "execute"})

        # 3. Validate
        val_result = await self.validator.run(ctx)
        if not val_result.success:
            ctx.metadata["validation_issues"] = val_result.output.get("issues", [])
            wf.status = "failed"
        await self._log(workflow_id, val_result.message, level="warning" if not val_result.success else "info")

        # 4. Communicate
        comm_result = await self.communicator.run(ctx)
        result = {
            "plan": plan,
            "execution": steps_output,
            "validation": val_result.output,
            "summary": comm_result.message,
        }
        wf.result_json = json.dumps(result)

        if wf.status != "failed":
            wf.status = "completed" if exec_result.success else "failed"
        wf.completed_at = datetime.now(timezone.utc)
        await self._log(workflow_id, "Workflow finished", meta={"status": wf.status})
        await self.db.flush()
        return result

    async def run_workflow_stream(
        self, workflow_id: int, user_id: int
    ) -> AsyncGenerator[dict[str, Any], None]:
        wf = await self._load_workflow(workflow_id, user_id)
        if not wf:
            yield {"type": "error", "data": {"message": "Workflow not found"}}
            return

        wf.status = "running"
        yield {"type": "log", "data": {"message": "Workflow started"}}

        ctx = AgentContext(user_id=user_id, workflow_id=workflow_id, prompt=wf.prompt)

        yield {"type": "token", "data": {"content": "Planning your workflow...\n"}}
        plan_result = await self.planner.run(ctx)
        plan = plan_result.output
        wf.plan_json = json.dumps(plan)
        await self._create_steps(wf, plan)
        yield {"type": "plan", "data": plan}

        ctx.plan = plan
        workflow_steps = plan.get("workflow", [])

        all_results: list[dict] = []
        for i, step in enumerate(workflow_steps):
            action = step.get("step") if isinstance(step, dict) else getattr(step, "step", "unknown")
            yield {"type": "step_start", "data": {"index": i, "action": action}}
            await self._log(workflow_id, f"Executing step: {action}")

            from app.tools.registry import get_tool
            from app.tools.reminder_tool import ReminderTool

            params = step.get("params", {}) if isinstance(step, dict) else getattr(step, "params", {})
            tool = get_tool(action)
            if tool and isinstance(tool, ReminderTool):
                tool = tool.with_db(self.db)

            if tool:
                result = await tool.run(params, user_id)
                step_out = {
                    "step": action,
                    "success": result.success,
                    "message": result.message,
                    "data": result.data,
                    "error": result.error,
                }
            else:
                step_out = {"step": action, "success": False, "error": "Unknown action"}

            all_results.append(step_out)
            await self._update_single_step(wf.id, i, step_out)
            yield {"type": "step_done", "data": step_out}
            yield {"type": "log", "data": {"message": step_out.get("message", step_out.get("error", ""))}}

        ctx.step_results = all_results
        val_result = await self.validator.run(ctx)
        comm_result = await self.communicator.run(ctx)

        result = {
            "plan": plan,
            "execution": all_results,
            "validation": val_result.output,
            "summary": comm_result.message,
        }
        wf.result_json = json.dumps(result)
        wf.status = "completed" if val_result.success and all(r.get("success") for r in all_results) else "failed"
        wf.completed_at = datetime.now(timezone.utc)
        await self.db.flush()

        yield {"type": "token", "data": {"content": comm_result.message}}
        yield {"type": "done", "data": {"workflow_id": workflow_id, "status": wf.status, "result": result}}

    async def _load_workflow(self, workflow_id: int, user_id: int) -> Workflow | None:
        result = await self.db.execute(
            select(Workflow)
            .where(Workflow.id == workflow_id, Workflow.user_id == user_id)
            .options(selectinload(Workflow.steps), selectinload(Workflow.logs))
        )
        return result.scalar_one_or_none()

    async def _create_steps(self, wf: Workflow, plan: dict) -> None:
        for i, step in enumerate(plan.get("workflow", [])):
            action = step.get("step") if isinstance(step, dict) else step.step
            params = step.get("params", {}) if isinstance(step, dict) else step.params
            ws = WorkflowStep(
                workflow_id=wf.id,
                step_order=i,
                action=action,
                params_json=json.dumps(params),
                status="pending",
            )
            self.db.add(ws)
        await self.db.flush()

    async def _update_step_results(self, wf: Workflow, results: list[dict]) -> None:
        for i, res in enumerate(results):
            await self._update_single_step(wf.id, i, res)

    async def _update_single_step(self, workflow_id: int, order: int, res: dict) -> None:
        result = await self.db.execute(
            select(WorkflowStep).where(
                WorkflowStep.workflow_id == workflow_id,
                WorkflowStep.step_order == order,
            )
        )
        step = result.scalar_one_or_none()
        if step:
            step.status = "completed" if res.get("success") else "failed"
            step.output_json = json.dumps(res.get("data", {}))
            step.error_message = res.get("error")
            await self.db.flush()
