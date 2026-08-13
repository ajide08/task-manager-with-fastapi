from httpx import AsyncClient, ASGITransport
from typing import Generator, AsyncGenerator
from managerapi.database import database, task_table
from fastapi.testclient import TestClient
from managerapi.main import app
import pytest

# Enable AnyIO for async test functions in this module
pytestmark = pytest.mark.anyio

@pytest.fixture(autouse=True)
async def db() -> AsyncGenerator:
    await database.connect()
    yield
    await database.disconnect()

@pytest.fixture(autouse=True)
async def clear_tables(db) -> AsyncGenerator:
    await database.execute(task_table.delete())
    yield

@pytest.fixture(scope='session')
def anyio_backend():
    return 'asyncio'

@pytest.fixture
def client():
    client = TestClient(app)
    return client

@pytest.fixture
async def async_client(client) -> AsyncGenerator:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url=client.base_url) as ac:
        yield ac

async def create_task(
    async_client: AsyncClient,
    title: str = "Test Task",
    description: str = "Test description",
    completed: bool = False,
):
    response = await async_client.post(
        "/task",
        json={
            "title": title,
            "description": description,
            "completed": completed,
        },
    )

    return response

@pytest.fixture()
async def created_task(async_client: AsyncClient):
    response = await create_task(
        async_client,
        title="Learn FastAPI",
        description="Build a backend project",
        completed=False,
    )
    return response.json()

async def test_create_task(async_client:AsyncClient):
    response = await async_client.post('/task', 
        json={
            "title": "Learn FastAPI",
            "description": "Build a backend project",
            "completed": False
        })
    assert response.status_code == 201
    data = response.json()
    assert 'id' in data

async def test_get_all_tasks(async_client: AsyncClient):
    await create_task(async_client, title="Task 1")
    await create_task(async_client, title="Task 2")

    response = await async_client.get("/tasks")

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 2
    assert tasks[0]["title"] == "Task 1"
    assert tasks[1]["title"] == "Task 2"

async def test_get_task_not_found(async_client:AsyncClient):
    response = await async_client.get("/tasks/99999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

async def test_update_task(async_client:AsyncClient, created_task):
    task_id = created_task['id']

    updated_response = await async_client.patch(f'/tasks/{task_id}', json={"title": "Updated title",
        "completed": True,}
    )
    assert updated_response.status_code == 200
    data = updated_response.json()
    assert data["id"] == task_id
    assert data["description"] == "Build a backend project"
    assert data["title"] == "Updated title"
    assert data["completed"] is True

async def test_update_task_not_found(async_client:AsyncClient):
    response = await async_client.patch(f'/tasks/99999', json={'completed':False})
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

async def test_delete_task(async_client:AsyncClient, created_task):
    task_id = created_task['id']

    deleted_response = await async_client.delete(f'/tasks/{task_id}')
    assert deleted_response.status_code == 204
    data = await async_client.get(
        f"/tasks/{task_id}"
    )
    assert data.status_code == 404


async def test_delete_task_not_found(async_client: AsyncClient):
    response = await async_client.delete("/tasks/99999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"


async def test_create_task_empty_title(
    async_client: AsyncClient,
):
    response = await async_client.post(
        "/task",
        json={"title": ""},
    )

    assert response.status_code == 422


async def test_create_task_title_too_long(
    async_client: AsyncClient,
):
    response = await async_client.post(
        "/task",
        json={"title": "a" * 201},
    )

    assert response.status_code == 422


async def test_filter_tasks_by_completed(
    async_client: AsyncClient,
):
    await create_task(
        async_client,
        title="Incomplete task",
        completed=False,
    )

    await create_task(
        async_client,
        title="Completed task",
        completed=True,
    )

    response = await async_client.get(
        "/tasks?completed=true"
    )

    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 1
    assert tasks[0]["title"] == "Completed task"
    assert tasks[0]["completed"] is True