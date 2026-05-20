"""Tests for task understanding engine."""

import pytest

from app.services.task_engine import TaskUnderstandingEngine


@pytest.mark.asyncio
async def test_rule_based_meeting_and_email():
    engine = TaskUnderstandingEngine()
    plan = engine.rule_based_parse(
        "Schedule a client meeting tomorrow at 4 PM and send an agenda email"
    )
    actions = [s.step for s in plan.workflow]
    assert "schedule_meeting" in actions
    assert "send_email" in actions


@pytest.mark.asyncio
async def test_rule_based_document():
    engine = TaskUnderstandingEngine()
    plan = engine.rule_based_parse("Create a project report from meeting notes")
    actions = [s.step for s in plan.workflow]
    assert "create_document" in actions
