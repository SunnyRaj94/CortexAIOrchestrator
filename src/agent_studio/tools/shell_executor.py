import asyncio
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType


class ShellExecutorTool(Capability):
    id: str = "shell_executor"
    name: str = "Shell Executor"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Execute terminal shell commands safely with timeout"
    input_schema: Dict[str, Any] = {
        "command": "shell command line string to execute (required)",
        "cwd": "working directory path (optional, default '.')",
        "timeout": "timeout in seconds (optional, default 30)"
    }
    requires_hitl: bool = True


    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        command = inputs.get("command")
        cwd = inputs.get("cwd", ".")
        timeout = inputs.get("timeout", 30)

        proc = await asyncio.create_subprocess_shell(
            command,
            cwd=cwd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
            return {
                "status": "success" if proc.returncode == 0 else "error",
                "exit_code": proc.returncode,
                "stdout": stdout.decode("utf-8"),
                "stderr": stderr.decode("utf-8"),
            }
        except asyncio.TimeoutError:
            proc.kill()
            return {
                "status": "error",
                "error": f"Command timed out after {timeout} seconds",
            }
