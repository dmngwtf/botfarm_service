import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.session import get_db
from app.main import app
from app.models import Base

DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/test_botfarm"

ADMIN_EMAIL = "admin@test.com"
ADMIN_PASSWORD = "supersecret123"


@pytest.fixture
async def engine():
    _engine = create_async_engine(DATABASE_URL, echo=False)
    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield _engine
    await _engine.dispose()


@pytest.fixture
async def db_session(engine):
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        yield session
        await session.rollback()


@pytest.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest.fixture
async def auth_headers(client: AsyncClient) -> dict[str, str]:
    await client.post(
        "/api/v1/auth/register",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def locked_user(client: AsyncClient, auth_headers: dict) -> dict:
    import time

    login = f"lock_user_{int(time.time() * 1000)}@test.ru"
    payload = {
        "login": login,
        "password": "pass123",
        "project_id": "123e4567-e89b-12d3-a456-426614174000",
        "env": "stage",
    }
    r = await client.post("/api/v1/users/", json=payload, headers=auth_headers)
    assert r.status_code == 201, f"Failed to create user: {r.text}"
    yield r.json()