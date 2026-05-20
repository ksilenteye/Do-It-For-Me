"""Base agent interface."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class AgentContext(BaseModel):
    user_id: int
    workflow_id: int | None = None
    prompt: str = ""
    plan: dict[str, Any] = {}
    step_results: list[dict[str, Any]] = []
    metadata: dict[str, Any] = {}


class AgentResult(BaseModel):
    success: bool
    output: dict[str, Any] = {}
    message: str = ""


class BaseAgent(ABC):
    name: str = "base"

    @abstractmethod
    async def run(self, context: AgentContext) -> AgentResult:
        pass
