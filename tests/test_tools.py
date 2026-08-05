import os
import pytest
from agent_studio.tools.file_system import FileSystemTool
from agent_studio.tools.code_executor import CodeExecutorTool


@pytest.mark.asyncio
async def test_file_system_tool(tmp_path):
    fs_tool = FileSystemTool()
    test_file = tmp_path / "sample.txt"

    # Write
    write_res = await fs_tool.execute(
        {"action": "write", "path": str(test_file), "content": "hello world"}, {}
    )
    assert write_res["status"] == "success"

    # Read
    read_res = await fs_tool.execute({"action": "read", "path": str(test_file)}, {})
    assert read_res["content"] == "hello world"


@pytest.mark.asyncio
async def test_code_executor_tool():
    code_tool = CodeExecutorTool()
    res = await code_tool.execute({"code": "result = 5 + 10"}, {})
    assert res["status"] == "success"
    assert res["outputs"].get("result") == 15
