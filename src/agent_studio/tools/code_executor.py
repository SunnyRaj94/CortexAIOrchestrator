import sys
import io
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType


class CodeExecutorTool(Capability):
    id: str = "code_executor"
    name: str = "Python Code Executor"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Execute Python code snippet in isolated namespace"
    input_schema: Dict[str, Any] = {
        "code": "Python code snippet string to execute (required)"
    }
    requires_hitl: bool = False


    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        code = inputs.get("code", "")
        local_scope = {}
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()

        try:
            exec(code, {}, local_scope)
            sys.stdout = old_stdout
            return {
                "status": "success",
                "stdout": buffer.getvalue(),
                "outputs": local_scope,
            }
        except Exception as e:
            sys.stdout = old_stdout
            return {"status": "error", "error": str(e), "stdout": buffer.getvalue()}
