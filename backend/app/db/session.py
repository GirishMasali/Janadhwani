from typing import AsyncGenerator
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import sessionmaker, Session
from backend.app.core.config import settings

# Determine sync URL from async URL if not explicitly set
def get_sync_url(async_url: str) -> str:
    if async_url.startswith("postgresql+asyncpg://"):
        return async_url.replace("postgresql+asyncpg://", "postgresql+psycopg2://")
    elif async_url.startswith("sqlite+aiosqlite://"):
        return async_url.replace("sqlite+aiosqlite://", "sqlite://")
    return async_url

async_database_url = settings.DATABASE_URL
sync_database_url = get_sync_url(async_database_url)

# Engine kwargs based on driver
async_engine_kwargs = {"echo": False}
sync_engine_kwargs = {"echo": False}

if "sqlite" in async_database_url:
    async_engine_kwargs["connect_args"] = {"check_same_thread": False}
    sync_engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    async_engine_kwargs["pool_pre_ping"] = True
    async_engine_kwargs["pool_size"] = 10
    async_engine_kwargs["max_overflow"] = 20
    sync_engine_kwargs["pool_pre_ping"] = True

# Async Engine and Session Factory
async_engine = create_async_engine(async_database_url, **async_engine_kwargs)
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)

# Synchronous Engine and Session Factory (for migrations and scripts)
sync_engine = create_engine(sync_database_url, **sync_engine_kwargs)
SyncSessionLocal = sessionmaker(bind=sync_engine, autoflush=False, autocommit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency that yields an async database session per request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
