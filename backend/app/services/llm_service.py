"""LLM provider abstraction (Groq, Gemini, mock)."""

import json
from typing import Any, TypeVar

from pydantic import BaseModel

from app.config import get_settings
from app.services.logging_service import get_logger

logger = get_logger()
settings = get_settings()
T = TypeVar("T", bound=BaseModel)


class LLMService:
    async def complete(self, system: str, user: str) -> str:
        provider = settings.llm_provider
        if provider == "mock" or (
            not settings.groq_api_key and not settings.gemini_api_key
        ):
            return await self._mock_complete(system, user)
        if provider == "gemini" and settings.gemini_api_key:
            return await self._gemini_complete(system, user)
        if settings.groq_api_key:
            return await self._groq_complete(system, user)
        return await self._mock_complete(system, user)

    async def structured_output(
        self, system: str, user: str, schema: type[T]
    ) -> T:
        prompt = (
            f"{system}\n\nRespond with valid JSON matching this schema:\n"
            f"{schema.model_json_schema()}\n\nUser request:\n{user}"
        )
        raw = await self.complete(system, prompt)
        try:
            # Extract JSON from markdown fences if present
            text = raw.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            data = json.loads(text)
            return schema.model_validate(data)
        except Exception as e:
            logger.warning(f"Structured parse failed, using mock: {e}")
            return await self._mock_structured(user, schema)

    async def _groq_complete(self, system: str, user: str) -> str:
        from langchain_groq import ChatGroq
        from langchain_core.messages import HumanMessage, SystemMessage

        llm = ChatGroq(
            api_key=settings.groq_api_key,
            model=settings.llm_model,
            temperature=0.2,
        )
        messages = [SystemMessage(content=system), HumanMessage(content=user)]
        response = await llm.ainvoke(messages)
        return str(response.content)

    async def _gemini_complete(self, system: str, user: str) -> str:
        import google.generativeai as genai

        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = await model.generate_content_async(f"{system}\n\n{user}")
        return response.text or ""

    async def _mock_complete(self, system: str, user: str) -> str:
        return (
            "I'll help you complete that workflow. "
            "Parsing your request and preparing automated steps."
        )

    async def _mock_structured(self, user: str, schema: type[T]) -> T:
        from app.services.task_engine import TaskUnderstandingEngine

        engine = TaskUnderstandingEngine()
        plan = engine.rule_based_parse(user)
        return schema.model_validate(plan.model_dump())


llm_service = LLMService()
