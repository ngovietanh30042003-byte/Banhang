import asyncio

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.auth.jwt_handler import create_access_token
from app.auth.security import hash_password
from app.core.database import Base, get_db
from app.main import app
from app.models.user_model import User

# Test database URL - sử dụng in-memory SQLite cho testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for the entire test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_engine():
    """Create test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL, echo=True, connect_args={"check_same_thread": False}
    )

    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Cleanup
    await engine.dispose()


@pytest.fixture(scope="function")
async def test_db(test_engine):
    """Create test database session for each test."""
    TestSessionLocal = sessionmaker(
        bind=test_engine, class_=AsyncSession, expire_on_commit=False
    )

    async with TestSessionLocal() as session:
        yield session


@pytest.fixture(scope="session")
def client():
    """Sử dụng TestClient đồng bộ."""
    with TestClient(app) as client:
        yield client

    # Override dependency
    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(test_db):
    """Create test user in database."""
    hashed_password = hash_password("testpassword123")
    user = User(username="testuser", email="test@example.com", password=hashed_password)
    test_db.add(user)
    await test_db.commit()
    await test_db.refresh(user)
    return user


@pytest.fixture
def test_token(test_user):
    """Create JWT token for test user."""
    return create_access_token({"sub": test_user.email})


@pytest.fixture
def auth_headers(test_token):
    """Create authorization headers with test token."""
    return {"Authorization": f"Bearer {test_token}"}


@pytest.fixture
async def authenticated_client(client, auth_headers):
    """Create authenticated client with headers."""
    client.headers.update(auth_headers)
    return client


@pytest.fixture(scope="session")
async def async_client():
    """
    Fixture để tạo một AsyncClient cho việc kiểm thử API của FastAPI.
    """
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac
