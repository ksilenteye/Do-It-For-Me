"""Chat interface with streaming workflow execution."""

import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import APIResponse
from app.schemas.workflow import ChatRequest
from app.workflows.orchestrator import WorkflowOrchestrator

router = APIRouter()


@router.post("")
async def chat(
    body: ChatRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    orchestrator = WorkflowOrchestrator(db)
    wf = await orchestrator.create_workflow(user.id, body.message)

    if body.stream:

        async def event_stream():
            async for event in orchestrator.run_workflow_stream(wf.id, user.id):
                yield f"data: {json.dumps(event)}\n\n"

        return StreamingResponse(event_stream(), media_type="text/event-stream")

    result = await orchestrator.run_workflow(wf.id, user.id)
    return APIResponse(
        data={"workflow_id": wf.id, "result": result},
        message="Workflow completed",
    )
