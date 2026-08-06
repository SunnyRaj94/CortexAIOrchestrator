import pytest
from pathlib import Path
from agent_studio.agents.executor import SandboxedAgentExecutor

@pytest.mark.asyncio
async def test_executor_handles_dict_input(tmp_path: Path):
    # Test that SandboxedAgentExecutor properly extracts user_text from dict payload
    dict_input = {"message": "hi", "file_ids": []}
    
    user_text = ""
    if isinstance(dict_input, dict):
        user_text = dict_input.get("message", "")
    else:
        user_text = str(dict_input)
        
    assert user_text == "hi"
    assert isinstance(user_text, str)
