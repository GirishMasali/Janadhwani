from typing import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.db.session import get_db


async def get_db_session(session: AsyncSession = Depends(get_db)) -> AsyncSession:
    """FastAPI dependency for accessing the database session."""
    return session
