from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_get_task():
    create_resp = client.post("/api/tasks", json={"instruction": "Open Google"})
    assert create_resp.status_code == 200
    data = create_resp.json()
    assert "task_id" in data
    assert data["instruction"] == "Open Google"
    assert data["status"] == "pending"

    task_id = data["task_id"]
    get_resp = client.get(f"/api/tasks/{task_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["task_id"] == task_id


def test_cancel_task():
    create_resp = client.post("/api/tasks", json={"instruction": "Search for React"})
    task_id = create_resp.json()["task_id"]

    cancel_resp = client.post(f"/api/tasks/{task_id}/cancel")
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()["status"] == "cancelled"
