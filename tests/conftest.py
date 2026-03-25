import os
import pytest
from httpx import ASGITransport, AsyncClient

os.environ["DATABASE_URL"]
os.environ["JWT_SECRET"]

from app.db import engine
from app.main import app
from app.models import Base


@pytest.fixture(autouse=True)
async def prepare_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def admin_token(client: AsyncClient) -> str:
    resp = await client.post("/dummyLogin", json={"role": "admin"})
    return resp.json()["token"]


@pytest.fixture
async def user_token(client: AsyncClient) -> str:
    resp = await client.post("/dummyLogin", json={"role": "user"})
    return resp.json()["token"]
