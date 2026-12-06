from decimal import Decimal
import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.users.models import User
from tests.conftest import build_telegram_init_data


async def _register_user(client: AsyncClient, tg_id: int, first_name: str) -> tuple[str, str]:
    init_data = build_telegram_init_data(user_id=tg_id, first_name=first_name)
    resp = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    assert resp.status_code == 200
    data = resp.json()
    return data["access_token"], data["user_id"]


@pytest.mark.asyncio
async def test_non_admin_cannot_access_admin_panel(client: AsyncClient) -> None:
    token, _ = await _register_user(client, 700100, "OddiyUser")
    resp = await client.get(
        "/api/v1/admin/dashboard",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_admin_dashboard_user_block_balance_and_promo(
    client: AsyncClient,
    async_db_session: AsyncSession,
) -> None:
    _, target_user_id = await _register_user(client, 700200, "TargetTalaba")
    _, admin_user_id = await _register_user(client, 700300, "SuperAdmin")

    # Promote admin in DB and re-issue token
    admin_user = (
        await async_db_session.execute(select(User).where(User.telegram_id == 700300))
    ).scalar_one()
    admin_user.role = "admin"
    await async_db_session.commit()

    admin_token, _ = await _register_user(client, 700300, "SuperAdmin")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Adjust balance
    adj_resp = await client.post(
        f"/api/v1/admin/users/{target_user_id}/adjust-balance",
        json={"amount_uzs": 25000, "reason": "Test bonus"},
        headers=admin_headers,
    )
    assert adj_resp.status_code == 200
    assert Decimal(adj_resp.json()["new_balance"]) == Decimal("25000.00")

    # Create promo code
    promo_resp = await client.post(
        "/api/v1/admin/promo-codes",
        json={"code": "ADMIN2026", "bonus_amount": 15000, "max_uses": 10},
        headers=admin_headers,
    )
    assert promo_resp.status_code == 200
    assert promo_resp.json()["code"] == "ADMIN2026"

    # Block user
    block_resp = await client.patch(
        f"/api/v1/admin/users/{target_user_id}/block",
        json={"is_blocked": True},
        headers=admin_headers,
    )
    assert block_resp.status_code == 200
    assert block_resp.json()["is_blocked"] is True

    # Dashboard stats
    dash_resp = await client.get("/api/v1/admin/dashboard", headers=admin_headers)
    assert dash_resp.status_code == 200
    stats = dash_resp.json()
    assert stats["total_users"] == 2
    assert stats["blocked_users"] == 1
    assert Decimal(stats["completed_revenue_uzs"]) == Decimal("25000.00")
