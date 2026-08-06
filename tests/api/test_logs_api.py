import pytest
from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)

def test_append_log():
    payload = {
        "timestamp": "2026-08-06T04:34:10.815Z",
        "level": "info",
        "message": "[CMD: prompt_submit] Executed command",
        "meta": {
            "text": "Hello agent",
            "attachedFilesCount": 1
        }
    }
    response = client.post("/api/v1/logs", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data/logs/frontend_telemetry.log" in data["path"]
