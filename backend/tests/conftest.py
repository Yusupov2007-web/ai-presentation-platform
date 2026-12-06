import hashlib
import hmac
import json
import time
from collections.abc import AsyncGenerator
from typing import Any
from urllib.parse import urlencode

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from src.core.config import get_settings
from src.core.database import Base, get_db
from src.main import app


class SyncToAsyncSession:
    """Lightweight async-compatible wrapper over a synchronous SQLite Session for Python 3.14 tests."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, instance: Any) -> None:
        self._session.add(instance)

    def add_all(self, instances: list[Any]) -> None:
        self._session.add_all(instances)

    async def execute(self, statement: Any, *args: Any, **kwargs: Any) -> Any:
        return self._session.execute(statement, *args, **kwargs)

    async def scalar(self, statement: Any, *args: Any, **kwargs: Any) -> Any:
        return self._session.scalar(statement, *args, **kwargs)

    async def flush(self) -> None:
        self._session.flush()

    async def commit(self) -> None:
        self._session.commit()

    async def rollback(self) -> None:
        self._session.rollback()

    async def refresh(self, instance: Any) -> None:
        self._session.refresh(instance)

    async def delete(self, instance: Any) -> None:
        self._session.delete(instance)

    async def close(self) -> None:
        self._session.close()


def build_telegram_init_data(
    user_id: int = 100100100,
    first_name: str = "Azizbek",
    last_name: str = "Karimov",
    username: str = "azizbek_dev",
    language_code: str = "uz",
    auth_date: int | None = None,
    bot_token: str | None = None,
) -> str:
    """Create a cryptographically valid Telegram WebApp initData string for testing."""
    settings = get_settings()
    token = bot_token or settings.TELEGRAM_BOT_TOKEN
    ts = auth_date if auth_date is not None else int(time.time())

    user_payload = json.dumps(
        {
            "id": user_id,
            "first_name": first_name,
            "last_name": last_name,
            "username": username,
            "language_code": language_code,
        },
        separators=(",", ":"),
    )

    fields = {
        "auth_date": str(ts),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": user_payload,
    }
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret_key = hmac.new(b"WebAppData", token.encode("utf-8"), hashlib.sha256).digest()
    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    fields["hash"] = calculated_hash
    return urlencode(fields)


@pytest_asyncio.fixture
async def async_db_session() -> AsyncGenerator[SyncToAsyncSession, None]:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    Base.metadata.create_all(bind=engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)
    sync_session = session_factory()
    wrapper = SyncToAsyncSession(sync_session)
    try:
        yield wrapper
    finally:
        sync_session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest_asyncio.fixture
async def client(async_db_session: SyncToAsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db() -> AsyncGenerator[SyncToAsyncSession, None]:
        yield async_db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as ac:
        yield ac
    app.dependency_overrides.clear()
