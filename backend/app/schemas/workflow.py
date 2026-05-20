"""Workflow-related Pydantic schemas."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class WorkflowStepPlan(BaseModel):
    step: str = Field(description="Action type e.g. schedule_meeting, send_email")
    params: dict[str, Any] = Field(default_factory=dict)


class WorkflowPlan(BaseModel):
    title: str
    workflow: list[WorkflowStepPlan]
    entities: dict[str, Any] = Field(default_factory=dict)
    intent_summary: str = ""


class WorkflowCreate(BaseModel):
    prompt: str = Field(min_length=3)


class WorkflowStepOut(BaseModel):
    id: int
    step_order: int
    action: str
    status: str
    params_json: str | None
    output_json: str | None
    error_message: str | None

    model_config = {"from_attributes": True}


class TaskLogOut(BaseModel):
    id: int
    level: str
    message: str
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkflowOut(BaseModel):
    id: int
    title: str
    prompt: str
    status: str
    plan_json: str | None
    result_json: str | None
    created_at: datetime
    updated_at: datetime
    steps: list[WorkflowStepOut] = []
    logs: list[TaskLogOut] = []

    model_config = {"from_attributes": True}


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    message: str
    stream: bool = True


class ChatStreamEvent(BaseModel):
    type: Literal["token", "plan", "step_start", "step_done", "log", "done", "error"]
    data: dict[str, Any] = Field(default_factory=dict)
