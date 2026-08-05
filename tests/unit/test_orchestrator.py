import pytest
from agent_studio.core.orchestrator import run_orchestrator


@pytest.mark.asyncio
async def test_run_orchestrator_slash_command():
    res = await run_orchestrator("/jira create --summary 'Fix login bug'")
    assert "Executed direct slash command" in res["merged_response"]


@pytest.mark.asyncio
async def test_run_orchestrator_natural_language():
    res = await run_orchestrator("Search the web for latest Python updates")
    assert res["is_slash_command"] is False
    assert len(res["merged_response"]) > 0
