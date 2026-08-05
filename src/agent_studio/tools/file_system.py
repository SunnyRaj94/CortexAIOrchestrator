import os
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType


class FileSystemTool(Capability):
    id: str = "file_system"
    name: str = "File System Tool"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Perform file operations: read, write, list, delete"
    input_schema: Dict[str, Any] = {
        "action": "write | read | list | delete (required)",
        "path": "absolute or relative file path (required)",
        "content": "string content (required for write action)"
    }
    requires_hitl: bool = False


    async def execute(
        self, inputs: Dict[str, Any], context: Dict[str, Any]
    ) -> Dict[str, Any]:
        action = inputs.get("action")
        path = inputs.get("path")

        if action == "write":
            content = inputs.get("content", "")
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"status": "success", "message": f"Wrote to {path}"}
        elif action == "read":
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            return {"status": "success", "content": content}
        elif action == "list":
            files = os.listdir(path) if os.path.exists(path) else []
            return {"status": "success", "files": files}
        elif action == "delete":
            if os.path.exists(path):
                os.remove(path)
            return {"status": "success", "message": f"Deleted {path}"}
        else:
            return {"status": "error", "error": f"Unknown action: {action}"}
