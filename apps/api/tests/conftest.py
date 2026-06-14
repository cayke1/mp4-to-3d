import os
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# Garante diretórios necessários antes de importar a app
os.makedirs("/tmp/poc3d/uploads", exist_ok=True)
os.makedirs("/tmp/poc3d/artifacts", exist_ok=True)

# Sobrescreve settings ANTES de importar qualquer módulo da app
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("UPLOAD_DIR", "/tmp/poc3d/uploads")
os.environ.setdefault("ARTIFACTS_DIR", "/tmp/poc3d/artifacts")
os.environ.setdefault("USE_REAL_FFMPEG", "false")
os.environ.setdefault("USE_REAL_COLMAP", "false")
os.environ.setdefault("USE_REAL_NERF", "false")

from app.main import app  # noqa: E402
from app.database import Base  # noqa: E402
from app.dependencies import get_db  # noqa: E402

TEST_DB_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(TEST_DB_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncSession:
    session_factory = async_sessionmaker(test_engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest_asyncio.fixture
async def client(test_engine):
    session_factory = async_sessionmaker(test_engine, expire_on_commit=False)

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac
    app.dependency_overrides.clear()
