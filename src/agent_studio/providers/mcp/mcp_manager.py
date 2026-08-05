import asyncio
import os
import sys
from typing import Dict, Any, List


class MCPServerManager:
    def __init__(self):
        # Maps server_name -> { "process": Process, "command": str, "args": list, "status": str }
        self.active_servers: Dict[str, Dict[str, Any]] = {}

    async def start_server(
        self,
        server_name: str,
        command: str,
        args: List[str],
        env: Dict[str, str] = None,
    ) -> Dict[str, Any]:
        if server_name in self.active_servers:
            # Already running
            return self.active_servers[server_name]

        # Merge system env with specific custom env configs
        merged_env = os.environ.copy()
        if env:
            merged_env.update(env)

        try:
            # Spawn process asynchronously
            process = await asyncio.create_subprocess_exec(
                command,
                *args,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.DEVNULL,
                env=merged_env,
            )
            self.active_servers[server_name] = {
                "process": process,
                "command": command,
                "args": args,
                "status": "connected",
            }
            return {
                "server_name": server_name,
                "status": "initializing",
                "message": "Subprocess spawned successfully",
            }
        except Exception as e:
            return {
                "server_name": server_name,
                "status": "failed",
                "message": f"Failed to start subprocess: {str(e)}",
            }

    async def stop_server(self, server_name: str):
        if server_name in self.active_servers:
            p_info = self.active_servers[server_name]
            process = p_info["process"]
            try:
                process.terminate()
                await process.wait()
            except Exception:
                pass
            del self.active_servers[server_name]

    async def list_servers(self) -> List[Dict[str, Any]]:
        result = []
        for name, info in self.active_servers.items():
            result.append(
                {
                    "server_name": name,
                    "status": info["status"],
                    "command": info["command"],
                    "args": info["args"],
                }
            )
        return result

    async def shutdown_all(self):
        for name in list(self.active_servers.keys()):
            await self.stop_server(name)


mcp_manager = MCPServerManager()
