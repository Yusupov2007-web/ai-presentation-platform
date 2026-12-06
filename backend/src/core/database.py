from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from src.core.config import get_settings, normalize_async_database_url

settings = get_settings()

engine = create_async_engine(
    normalize_async_database_url(settings.DATABASE_URL),
    echo=settings.DEBUG and settings.APP_ENV == "development",
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Base SQLAlchemy declarative class for all models."""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session and ensure cleanup."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
