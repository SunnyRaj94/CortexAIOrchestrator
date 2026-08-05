import httpx
import asyncio
from agent_studio.core.config import settings


async def run_diagnostics():
    print(
        f"Connecting to auxiliary endpoints on http://localhost:{settings.PORT}/api/v1 ..."
    )
    client = httpx.AsyncClient()

    # 1. Health Endpoint
    print("\n1. GET /health")
    res = await client.get(f"http://localhost:{settings.PORT}/api/v1/health")
    print(f"Status: {res.status_code}, Body: {res.json()}")

    # 2. List Configured Agents
    print("\n2. GET /agents")
    res = await client.get(f"http://localhost:{settings.PORT}/api/v1/agents")
    print(f"Status: {res.status_code}, Body: {res.json()}")

    # 3. List Registered Tools
    print("\n3. GET /tools")
    res = await client.get(f"http://localhost:{settings.PORT}/api/v1/tools")
    print(f"Status: {res.status_code}, Body: {res.json()}")

    # 4. List Active Conversations
    print("\n4. GET /conversations")
    res = await client.get(f"http://localhost:{settings.PORT}/api/v1/conversations")
    print(f"Status: {res.status_code}, Body: {res.json()}")

    # 5. List MCP Servers
    print("\n5. GET /mcp/servers")
    res = await client.get(f"http://localhost:{settings.PORT}/api/v1/mcp/servers")
    print(f"Status: {res.status_code}, Body: {res.json()}")

    # 6. Dynamically register a new MCP subprocess server
    print("\n6. POST /mcp/servers (Registering mock Echo server)")
    mcp_payload = {
        "server_name": "mock_test_mcp",
        "command": "python",
        "args": [
            "-c",
            "import sys; import json; print(json.dumps({'status': 'running'})); sys.exit(0)",
        ],
    }
    res = await client.post(
        f"http://localhost:{settings.PORT}/api/v1/mcp/servers", json=mcp_payload
    )
    print(f"Status: {res.status_code}, Body: {res.json()}")

    # 7. List MCP Servers after registration
    print("\n7. GET /mcp/servers (After dynamic registration)")
    res = await client.get(f"http://localhost:{settings.PORT}/api/v1/mcp/servers")
    print(f"Status: {res.status_code}, Body: {res.json()}")


if __name__ == "__main__":
    asyncio.run(run_diagnostics())
