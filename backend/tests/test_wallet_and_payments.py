from decimal import Decimal
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.wallet.models import PromoCode
from tests.conftest import build_telegram_init_data


async def _auth_headers(client: AsyncClient, user_id: int) -> dict[str, str]:
    init_data = build_telegram_init_data(user_id=user_id, first_name="Otabek")
    resp = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.mark.asyncio
async def test_tariffs_and_referral_stats(client: AsyncClient) -> None:
    headers = await _auth_headers(client, user_id=500100)

    tariffs_resp = await client.get("/api/v1/tariffs")
    assert tariffs_resp.status_code == 200
    assert len(tariffs_resp.json()) == 3

    ref_resp = await client.get("/api/v1/referrals/stats", headers=headers)
    assert ref_resp.status_code == 200
    assert ref_resp.json()["referral_code"] == "ref_500100"
    assert ref_resp.json()["referred_users_count"] == 0


@pytest.mark.asyncio
async def test_promo_code_redeem_and_prevent_duplicate(
    client: AsyncClient,
    async_db_session: AsyncSession,
) -> None:
    promo = PromoCode(code="START2026", bonus_amount=Decimal("10000.00"), max_uses=50)
    async_db_session.add(promo)
    await async_db_session.commit()

    headers = await _auth_headers(client, user_id=500200)

    resp1 = await client.post("/api/v1/wallet/promo-code", json={"code": "start2026"}, headers=headers)
    assert resp1.status_code == 200
    assert Decimal(resp1.json()["bonus_added"]) == Decimal("10000.00")

    resp2 = await client.post("/api/v1/wallet/promo-code", json={"code": "START2026"}, headers=headers)
    assert resp2.status_code == 400


@pytest.mark.asyncio
async def test_click_prepare_complete_and_idempotency(client: AsyncClient) -> None:
    headers = await _auth_headers(client, user_id=500300)

    inv_resp = await client.post(
        "/api/v1/payments/create-invoice",
        json={"provider": "click", "amount_uzs": 50000},
        headers=headers,
    )
    assert inv_resp.status_code == 200
    assert inv_resp.json()["test_mode"] is True
    tx_id = inv_resp.json()["transaction_id"]

    # Click Prepare (action=0)
    prep = await client.post(
        "/api/v1/payments/click/webhook",
        data={
            "click_trans_id": "clk_1001",
            "service_id": "1",
            "merchant_trans_id": tx_id,
            "amount": "50000.00",
            "action": "0",
            "sign_time": "2026-11-27 00:00:00",
            "error": "0",
        },
    )
    assert prep.status_code == 200
    assert prep.json()["error"] == 0

    # Click Complete (action=1)
    comp1 = await client.post(
        "/api/v1/payments/click/webhook",
        data={
            "click_trans_id": "clk_1001",
            "service_id": "1",
            "merchant_trans_id": tx_id,
            "merchant_prepare_id": tx_id,
            "amount": "50000.00",
            "action": "1",
            "sign_time": "2026-11-27 00:00:01",
            "error": "0",
        },
    )
    assert comp1.status_code == 200
    assert comp1.json()["error"] == 0

    # Duplicate Complete (idempotency check)
    comp2 = await client.post(
        "/api/v1/payments/click/webhook",
        data={
            "click_trans_id": "clk_1001",
            "service_id": "1",
            "merchant_trans_id": tx_id,
            "merchant_prepare_id": tx_id,
            "amount": "50000.00",
            "action": "1",
            "sign_time": "2026-11-27 00:00:02",
            "error": "0",
        },
    )
    assert comp2.status_code == 200
    assert comp2.json()["error"] == 0

    wallet_resp = await client.get("/api/v1/wallet", headers=headers)
    assert Decimal(wallet_resp.json()["balance"]) == Decimal("50000.00")


@pytest.mark.asyncio
async def test_payme_json_rpc_flow_and_idempotency(client: AsyncClient) -> None:
    headers = await _auth_headers(client, user_id=500400)

    inv_resp = await client.post(
        "/api/v1/payments/create-invoice",
        json={"provider": "payme", "amount_uzs": 30000},
        headers=headers,
    )
    tx_id = inv_resp.json()["transaction_id"]

    check_resp = await client.post(
        "/api/v1/payments/payme/webhook",
        json={
            "method": "CheckPerformTransaction",
            "params": {"amount": 3000000, "account": {"order_id": tx_id}},
            "id": 1,
        },
    )
    assert check_resp.json()["result"]["allow"] is True

    create_resp = await client.post(
        "/api/v1/payments/payme/webhook",
        json={
            "method": "CreateTransaction",
            "params": {"id": "payme_tx_99", "time": 1700000000000, "amount": 3000000, "account": {"order_id": tx_id}},
            "id": 2,
        },
    )
    assert create_resp.json()["result"]["state"] == 1

    perf1 = await client.post(
        "/api/v1/payments/payme/webhook",
        json={"method": "PerformTransaction", "params": {"id": "payme_tx_99"}, "id": 3},
    )
    assert perf1.json()["result"]["state"] == 2

    # Idempotent PerformTransaction
    perf2 = await client.post(
        "/api/v1/payments/payme/webhook",
        json={"method": "PerformTransaction", "params": {"id": "payme_tx_99"}, "id": 4},
    )
    assert perf2.json()["result"]["state"] == 2

    wallet_resp = await client.get("/api/v1/wallet", headers=headers)
    assert Decimal(wallet_resp.json()["balance"]) == Decimal("30000.00")
