import time
import pytest
from httpx import AsyncClient

from tests.conftest import build_telegram_init_data


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "ai-presentation-backend"}


@pytest.mark.asyncio
async def test_telegram_auth_creates_user_and_wallet(client: AsyncClient) -> None:
    init_data = build_telegram_init_data(user_id=99887766, first_name="Sardor")
    response = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})

    assert response.status_code == 200
    data = response.json()
    assert data["telegram_id"] == 99887766
    assert data["is_new_user"] is True
    assert data["role"] == "user"
    assert "access_token" in data
    assert "refresh_token" in data

    # Verify profile and wallet were created
    me_response = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me_response.status_code == 200
    me_data = me_response.json()
    assert me_data["first_name"] == "Sardor"
    assert me_data["wallet"]["currency"] == "UZS"
    assert float(me_data["wallet"]["balance"]) == 0.0


@pytest.mark.asyncio
async def test_telegram_auth_existing_user_updates_profile(client: AsyncClient) -> None:
    first_init = build_telegram_init_data(user_id=55443322, first_name="Dilshod")
    resp1 = await client.post("/api/v1/auth/telegram", json={"init_data": first_init})
    assert resp1.status_code == 200
    assert resp1.json()["is_new_user"] is True

    second_init = build_telegram_init_data(user_id=55443322, first_name="Dilshodbek")
    resp2 = await client.post("/api/v1/auth/telegram", json={"init_data": second_init})
    assert resp2.status_code == 200
    assert resp2.json()["is_new_user"] is False

    me_response = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {resp2.json()['access_token']}"},
    )
    assert me_response.json()["first_name"] == "Dilshodbek"


@pytest.mark.asyncio
async def test_telegram_auth_rejects_invalid_hash(client: AsyncClient) -> None:
    init_data = build_telegram_init_data(user_id=12345)
    tampered = init_data[:-4] + "0000"
    response = await client.post("/api/v1/auth/telegram", json={"init_data": tampered})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_telegram_auth_rejects_expired_auth_date(client: AsyncClient) -> None:
    old_timestamp = int(time.time()) - 200000
    init_data = build_telegram_init_data(user_id=12345, auth_date=old_timestamp)
    response = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_user_profile_and_refresh_token(client: AsyncClient) -> None:
    init_data = build_telegram_init_data(user_id=77788899, first_name="Madina", language_code="uz")
    auth_resp = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    tokens = auth_resp.json()

    patch_resp = await client.patch(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
        json={"first_name": "Madinabonu", "language_code": "en"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["first_name"] == "Madinabonu"
    assert patch_resp.json()["language_code"] == "en"

    refresh_resp = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refresh_resp.status_code == 200
    assert "access_token" in refresh_resp.json()


@pytest.mark.asyncio
async def test_unauthorized_profile_access(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/users/me")
    assert resp.status_code == 401
