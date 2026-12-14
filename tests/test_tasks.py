# ФАЙЛ: ./tests/test_tasks.py
import pytest
from httpx import AsyncClient

async def test_create_task(authorized_client: AsyncClient):
    task_data = {"title": "Buy groceries", "description": "Milk", "is_done": False}
    response = await authorized_client.post("/api/v1/tasks/", json=task_data)
    assert response.status_code == 200
    assert response.json()["title"] == "Buy groceries"
    assert response.json()["owner_id"] is not None 

async def test_get_tasks_empty(authorized_client: AsyncClient):
    response = await authorized_client.get("/api/v1/tasks/")
    assert response.status_code == 200
    assert response.json() == []

async def test_get_tasks_cache_and_db(authorized_client: AsyncClient):
    await authorized_client.post("/api/v1/tasks/", json={"title": "Task 1", "description": "D1", "is_done": False})
    await authorized_client.post("/api/v1/tasks/", json={"title": "Task 2", "description": "D2", "is_done": False})
    
    response_1 = await authorized_client.get("/api/v1/tasks/")
    assert response_1.status_code == 200
    assert len(response_1.json()) == 2
    
    response_2 = await authorized_client.get("/api/v1/tasks/")
    assert response_2.status_code == 200
    assert len(response_2.json()) == 2

async def test_create_task_unauthorized(client: AsyncClient):
    response = await client.post("/api/v1/tasks/", json={"title": "Hacker task", "description": "Attempt", "is_done": False})
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


async def test_tasks_keep_working_during_cache_connection_failure(authorized_client, monkeypatch):
    from redis.exceptions import ConnectionError

    from app.infrastructure.cache import redis_service

    class UnavailableCache:
        async def get(self, key):
            raise ConnectionError("Cache unavailable")

        async def set(self, *args, **kwargs):
            raise ConnectionError("Cache unavailable")

        def scan_iter(self, **kwargs):
            raise ConnectionError("Cache unavailable")

    monkeypatch.setattr(redis_service, "redis_client", UnavailableCache())

    response = await authorized_client.post(
        "/api/v1/tasks/",
        json={"title": "Saved during outage", "description": "Check the database fallback"},
    )
    assert response.status_code == 200
    tasks = await authorized_client.get("/api/v1/tasks/")
    assert tasks.status_code == 200
    assert [task["title"] for task in tasks.json()] == ["Saved during outage"]
