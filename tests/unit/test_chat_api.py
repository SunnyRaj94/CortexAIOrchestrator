import pytest
from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)


def test_chat_completion_endpoint_slash_command():
    response = client.post(
        "/api/v1/chat/completions",
        json={
            "messages": [{"role": "user", "content": "/jira create --summary 'bug'"}]
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert "choices" in data
    assert "Executed direct slash command" in data["choices"][0]["message"]["content"]
