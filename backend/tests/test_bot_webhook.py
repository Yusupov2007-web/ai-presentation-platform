from unittest.mock import AsyncMock, patch
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_bot_webhook_accepts_start_update(client: AsyncClient) -> None:
    update_payload = {
        "update_id": 100001,
        "message": {
            "message_id": 1,
            "date": 1700000000,
            "chat": {"id": 999111, "type": "private", "first_name": "TestUser"},
            "from": {"id": 999111, "is_bot": False, "first_name": "TestUser"},
            "text": "/start",
        },
    }

    with patch("src.modules.bot_webhook.router.Dispatcher.feed_update", new_callable=AsyncMock) as mock_feed:
        resp = await client.post("/api/v1/bot/webhook", json=update_payload)
        assert resp.status_code == 200
        assert resp.json() == {"ok": True}
        mock_feed.assert_awaited_once()
