"""Workflow CRUD and execution."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.workflow import Workflow
from app.schemas.common import APIResponse
from app.schemas.workflow import WorkflowCreate, WorkflowOut
from app.workflows.orchestrator import WorkflowOrchestrator

router = APIRouter()


@router.get("", response_model=APIResponse[list[WorkflowOut]])
async def list_workflows(
    page: int = 1,
    page_size: int = 20,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size
    result = await db.execute(
        select(Workflow)
        .where(Workflow.user_id == user.id)
        .options(selectinload(Workflow.steps), selectinload(Workflow.logs))
        .order_by(Workflow.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    workflows = result.scalars().all()
    return APIResponse(data=[WorkflowOut.model_validate(w) for w in workflows])


@router.get("/{workflow_id}", response_model=APIResponse[WorkflowOut])
async def get_workflow(
    workflow_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Workflow)
        .where(Workflow.id == workflow_id, Workflow.user_id == user.id)
        .options(selectinload(Workflow.steps), selectinload(Workflow.logs))
    )
    wf = result.scalar_one_or_none()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return APIResponse(data=WorkflowOut.model_validate(wf))


@router.post("", response_model=APIResponse[dict])
async def create_and_run(
    body: WorkflowCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    orchestrator = WorkflowOrchestrator(db)
    wf = await orchestrator.create_workflow(user.id, body.prompt)
    result = await orchestrator.run_workflow(wf.id, user.id)
    return APIResponse(
        data={"workflow_id": wf.id, "result": result},
        message="Workflow executed",
    )


@router.get("/stats/summary")
async def workflow_stats(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Workflow.status, func.count(Workflow.id))
        .where(Workflow.user_id == user.id)
        .group_by(Workflow.status)
    )
    stats = {row[0]: row[1] for row in result.all()}
    total = sum(stats.values())
    return APIResponse(
        data={
            "total": total,
            "by_status": stats,
            "success_rate": round((stats.get("completed", 0) / total * 100) if total else 0, 1),
        }
    )
