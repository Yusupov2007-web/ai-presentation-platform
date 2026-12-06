import json
from pathlib import Path
import pytest
from httpx import AsyncClient

from src.core.config import get_settings
from tests.conftest import build_telegram_init_data


@pytest.mark.asyncio
async def test_task_sse_stream_returns_progress(
    client: AsyncClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    get_settings.cache_clear()

    init_data = build_telegram_init_data(user_id=303030, first_name="Kamol")
    auth_resp = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    headers = {"Authorization": f"Bearer {auth_resp.json()['access_token']}"}

    gen_resp = await client.post(
        "/api/v1/presentations/generate",
        json={"topic": "SSE test taqdimoti", "slide_count": 5},
        headers=headers,
    )
    task_id = gen_resp.json()["task"]["id"]

    stream_resp = await client.get(f"/api/v1/tasks/{task_id}/stream", headers=headers)
    assert stream_resp.status_code == 200
    assert "text/event-stream" in stream_resp.headers["content-type"]

    lines = [line for line in stream_resp.text.splitlines() if line.startswith("data: ")]
    assert len(lines) >= 1
    event_data = json.loads(lines[0].removeprefix("data: "))
    assert event_data["id"] == task_id
    assert event_data["status"] == "completed"
    assert event_data["progress_percent"] == 100
