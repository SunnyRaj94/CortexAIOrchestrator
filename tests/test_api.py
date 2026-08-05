from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)


def test_chat_stream_queue():
    # POST /chat/stream queues the message into the session queue
    response = client.post(
        "/api/v1/chat/stream",
        json={
            "conversation_id": "conv_test_queue",
            "message": "hello",
            "agent_name": "ResearchAgent",
        },
    )
    assert response.status_code == 200
    assert response.json()["status"] == "queued"


def test_chat_get_stream_agent_found():
    response = client.get(
        "/api/v1/conversations/conv_test_get_stream/stream?message=hello&agent_name=ResearchAgent"
    )
    assert response.status_code == 200
    assert "event: message" in response.text


def test_chat_get_stream_agent_not_found():
    response = client.get(
        "/api/v1/conversations/conv_test_not_found/stream?message=hello&agent_name=NoAgent"
    )
    assert response.status_code == 404
