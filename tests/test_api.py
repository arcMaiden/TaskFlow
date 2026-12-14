import pytest
from fastapi.testclient import TestClient

from src.app import jobs, main, security

TASKS = "/api/v1/tasks"
OTHER = {"X-API-Key": "second"}


@pytest.fixture
def client(monkeypatch):
    events = []
    monkeypatch.setattr(security, "keys", {"first": 1, "second": 2})
    monkeypatch.setattr(main, "notify", lambda event, task_id: events.append(event))
    main.TASKS.clear()
    jobs.jobs.clear()
    jobs.batches.clear()
    security.writes.clear()
    with TestClient(main.app, headers={"X-API-Key": "first"}) as api:
        api.events = events
        yield api


@pytest.fixture
def task(client):
    response = client.post(TASKS, json={"description": "Сверить план"})
    assert response.status_code == 201
    return response.json()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create(client, task):
    assert task["id"] > 0
    assert task["status"] == "new"
    assert task["description"] == "Сверить план"
    assert client.get(f"{TASKS}/{task['id']}").json() == task


def test_repeat_delete(client, task):
    path = f"{TASKS}/{task['id']}"
    for _ in range(2):
        response = client.delete(path)
        assert response.status_code == 200
        assert response.json() == {"id": task["id"], "status": "deleted"}
    assert client.events == ["task.created", "task.deleted"]


def test_edit_deleted(client, task):
    path = f"{TASKS}/{task['id']}"
    client.delete(path)
    response = client.patch(path, json={"description": "Новый план"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "TASK_DELETED"


def test_other_owner(client, task):
    response = client.get(f"{TASKS}/{task['id']}", headers=OTHER)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"
    assert client.get(TASKS, headers=OTHER).json() == []


def test_missing_description(client):
    response = client.post(TASKS, json={})
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_duplicate_id(client):
    response = client.post("/api/v1/checks", json={"filename": "duplicate.csv"})
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "DUPLICATE_ID"


def test_job(client):
    path = "/api/v1/jobs"
    batch = {"batch_id": "A", "filename": "tasks.csv"}
    first = client.post(path, json=batch)
    assert first.status_code == 202
    job_id = first.json()["id"]
    repeat = client.post(path, json=batch)
    assert repeat.status_code == 200
    assert repeat.json()["id"] == job_id
    assert repeat.json()["status"] == "succeeded"
    assert client.get(f"{path}/{job_id}/log").json()["accepted"] == 8
    assert client.get(f"{path}/{job_id}/log", headers=OTHER).status_code == 403
