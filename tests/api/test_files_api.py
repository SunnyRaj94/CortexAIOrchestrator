import pytest
from fastapi.testclient import TestClient
from agent_studio.main import app

client = TestClient(app)


def test_upload_files():
    response = client.post(
        "/api/v1/files/upload",
        params={"conversation_id": "test_conv_123"},
        files=[
            ("files", ("test1.txt", b"Hello file 1", "text/plain")),
            ("files", ("test2.csv", b"a,b\n1,2", "text/csv")),
        ],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["files"]) == 2
    assert data["files"][0]["filename"] == "test1.txt"
    assert "file_id" in data["files"][0]


def test_upload_files_singular_field():
    response = client.post(
        "/api/v1/files/upload",
        params={"conversation_id": "test_conv_123"},
        files=[
            ("file", ("test_single.png", b"PNG binary content", "image/png")),
        ],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["files"]) == 1
    assert data["files"][0]["filename"] == "test_single.png"


def test_upload_files_without_conversation_id_query():
    response = client.post(
        "/api/v1/files/upload",
        files=[
            ("file", ("test_no_query.png", b"PNG binary content", "image/png")),
        ],
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert len(data["files"]) == 1
    assert data["files"][0]["filename"] == "test_no_query.png"
