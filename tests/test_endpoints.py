import pytest
from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)


def test_health_check_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "environment" in data


def test_list_agents_endpoint():
    response = client.get("/api/v1/agents")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # ResearchAgent and BillingAgent should be listed
    names = [agent["name"] for agent in data]
    assert "ResearchAgent" in names
    assert "BillingAgent" in names


def test_list_tools_endpoint():
    response = client.get("/api/v1/tools")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    tool_names = [tool["name"] for tool in data]
    assert "web_search" in tool_names


def test_mcp_lifecycle_endpoints():
    # Verify current MCP server list (should be empty initially in tests)
    response = client.get("/api/v1/mcp/servers")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

    # Dynamic registration with invalid/mock binary should fail gracefully or spawn
    # Let's test registering a mock echo server using standard shell
    payload = {
        "server_name": "test_mock_server",
        "command": "python",
        "args": ["-c", "import sys; sys.exit(0)"],
    }
    response = client.post("/api/v1/mcp/servers", json=payload)
    # If python command exists on system, it should return 201
    assert response.status_code in [201, 400]


def test_delete_conversation():
    # 1. Create a session first
    create_res = client.post(
        "/api/v1/conversations",
        json={"conversation_id": "test_del_123", "agent_name": "ResearchAgent"},
    )
    assert create_res.status_code == 201

    # 2. Check it exists in list
    list_res = client.get("/api/v1/conversations")
    ids = [item["id"] for item in list_res.json()]
    assert "test_del_123" in ids

    # 3. Delete it
    del_res = client.delete("/api/v1/conversations/test_del_123")
    assert del_res.status_code == 200

    # 4. Confirm deleted from list
    list_res2 = client.get("/api/v1/conversations")
    ids2 = [item["id"] for item in list_res2.json()]
    assert "test_del_123" not in ids2
