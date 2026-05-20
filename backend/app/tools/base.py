"""Base tool adapter interface."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class ToolResult(BaseModel):
    success: bool
    data: dict[str, Any] = {}
    message: str = ""
    error: str | None = None


class BaseTool(ABC):
    name: str = "base"
    description: str = ""

    @abstractmethod
    async def validate(self, params: dict[str, Any]) -> tuple[bool, str | None]:
        pass

    @abstractmethod
    async def execute(self, params: dict[str, Any], user_id: int) -> ToolResult:
        pass

    async def run(self, params: dict[str, Any], user_id: int) -> ToolResult:
        valid, err = await self.validate(params)
        if not valid:
            return ToolResult(success=False, error=err or "Validation failed")
        try:
            return await self.execute(params, user_id)
        except Exception as e:
            return ToolResult(success=False, error=str(e), message="Tool execution failed")
