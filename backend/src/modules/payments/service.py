import base64
import hashlib
import hmac
import uuid
from decimal import Decimal
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import get_settings
from src.modules.users.models import User
from src.modules.wallet.models import Transaction, Wallet
from src.modules.wallet.service import get_or_create_wallet


def _click_sign(
    click_trans_id: str,
    service_id: str,
    secret_key: str,
    merchant_trans_id: str,
    amount: str,
    action: str,
    sign_time: str,
    merchant_prepare_id: str = "",
) -> str:
    raw = f"{click_trans_id}{service_id}{secret_key}{merchant_trans_id}{merchant_prepare_id}{amount}{action}{sign_time}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


async def create_payment_invoice(
    user: User,
    provider: str,
    amount_uzs: Decimal,
    db: AsyncSession,
) -> dict[str, Any]:
    settings = get_settings()
    wallet = await get_or_create_wallet(user, db)

    tx = Transaction(
        user_id=user.id,
        wallet_id=wallet.id,
        amount=amount_uzs,
        tx_type="deposit",
        status="pending",
        provider=provider,
        description=f"{provider.capitalize()} orqali hisob to'ldirish",
    )
    db.add(tx)
    await db.commit()
    await db.refresh(tx)

    if provider == "click" and settings.CLICK_MERCHANT_ID and settings.CLICK_SERVICE_ID and not settings.PAYMENT_TEST_MODE:
        checkout_url = (
            f"https://my.click.uz/services/pay?service_id={settings.CLICK_SERVICE_ID}"
            f"&merchant_id={settings.CLICK_MERCHANT_ID}&amount={amount_uzs}&transaction_param={tx.id}"
        )
        return {
            "transaction_id": tx.id,
            "provider": provider,
            "amount_uzs": amount_uzs,
            "status": tx.status,
            "test_mode": False,
            "checkout_url": checkout_url,
            "message": "Click to'lov havolasi yaratildi.",
        }

    if provider == "payme" and settings.PAYME_MERCHANT_ID and not settings.PAYMENT_TEST_MODE:
        tiyin = int(amount_uzs * 100)
        raw_params = f"m={settings.PAYME_MERCHANT_ID};ac.order_id={tx.id};a={tiyin}"
        encoded = base64.b64encode(raw_params.encode("utf-8")).decode("utf-8")
        return {
            "transaction_id": tx.id,
            "provider": provider,
            "amount_uzs": amount_uzs,
            "status": tx.status,
            "test_mode": False,
            "checkout_url": f"https://checkout.paycom.uz/{encoded}",
            "message": "Payme to'lov havolasi yaratildi.",
        }

    return {
        "transaction_id": tx.id,
        "provider": provider,
        "amount_uzs": amount_uzs,
        "status": tx.status,
        "test_mode": True,
        "checkout_url": None,
        "message": "Test rejimi: haqiqiy to'lov kalitlari sozlanmagan. Tranzaksiya 'pending' holatda yaratildi.",
    }


async def handle_click_webhook(form_data: dict[str, str], db: AsyncSession) -> dict[str, Any]:
    settings = get_settings()
    click_trans_id = form_data.get("click_trans_id", "")
    service_id = form_data.get("service_id", "")
    merchant_trans_id = form_data.get("merchant_trans_id", "")
    amount_str = form_data.get("amount", "0")
    action = form_data.get("action", "")
    sign_time = form_data.get("sign_time", "")
    sign_string = form_data.get("sign_string", "")
    merchant_prepare_id = form_data.get("merchant_prepare_id", "")
    error_code = form_data.get("error", "0")

    if settings.CLICK_SECRET_KEY:
        expected = _click_sign(
            click_trans_id=click_trans_id,
            service_id=service_id,
            secret_key=settings.CLICK_SECRET_KEY,
            merchant_trans_id=merchant_trans_id,
            amount=amount_str,
            action=action,
            sign_time=sign_time,
            merchant_prepare_id=merchant_prepare_id if action == "1" else "",
        )
        if not hmac.compare_digest(expected, sign_string):
            return {"error": -1, "error_note": "SIGN CHECK FAILED!"}

    try:
        tx_uuid = uuid.UUID(merchant_trans_id)
    except ValueError:
        return {"error": -5, "error_note": "Order does not exist"}

    tx = (await db.execute(select(Transaction).where(Transaction.id == tx_uuid))).scalar_one_or_none()
    if tx is None:
        return {"error": -5, "error_note": "Order does not exist"}

    if Decimal(amount_str) != tx.amount:
        return {"error": -2, "error_note": "Incorrect parameter amount"}

    if action == "0":  # Prepare
        if tx.status == "completed":
            return {"error": -4, "error_note": "Already paid"}
        return {
            "click_trans_id": click_trans_id,
            "merchant_trans_id": merchant_trans_id,
            "merchant_prepare_id": str(tx.id),
            "error": 0,
            "error_note": "Success",
        }

    if action == "1":  # Complete
        if tx.status == "completed":
            # Idempotent response
            return {
                "click_trans_id": click_trans_id,
                "merchant_trans_id": merchant_trans_id,
                "merchant_confirm_id": str(tx.id),
                "error": 0,
                "error_note": "Success",
            }
        if error_code != "0":
            tx.status = "failed"
            await db.commit()
            return {"error": -9, "error_note": "Transaction cancelled"}

        wallet = (await db.execute(select(Wallet).where(Wallet.id == tx.wallet_id))).scalar_one()
        wallet.balance += tx.amount
        tx.status = "completed"
        tx.external_transaction_id = f"click:{click_trans_id}"
        await db.commit()

        return {
            "click_trans_id": click_trans_id,
            "merchant_trans_id": merchant_trans_id,
            "merchant_confirm_id": str(tx.id),
            "error": 0,
            "error_note": "Success",
        }

    return {"error": -3, "error_note": "Action not found"}


async def handle_payme_rpc(
    method: str,
    params: dict[str, Any],
    rpc_id: Any,
    auth_header: str | None,
    db: AsyncSession,
) -> dict[str, Any]:
    settings = get_settings()
    if settings.PAYME_SECRET_KEY:
        expected_raw = f"Paycom:{settings.PAYME_SECRET_KEY}".encode("utf-8")
        expected_b64 = base64.b64encode(expected_raw).decode("utf-8")
        if auth_header != f"Basic {expected_b64}":
            return {"id": rpc_id, "error": {"code": -32504, "message": "Unauthorized"}}

    if method == "CheckPerformTransaction":
        order_id = params.get("account", {}).get("order_id", "")
        try:
            tx_uuid = uuid.UUID(order_id)
        except ValueError:
            return {"id": rpc_id, "error": {"code": -31050, "message": "Buyurtma topilmadi"}}

        tx = (await db.execute(select(Transaction).where(Transaction.id == tx_uuid))).scalar_one_or_none()
        if tx is None:
            return {"id": rpc_id, "error": {"code": -31050, "message": "Buyurtma topilmadi"}}
        if int(tx.amount * 100) != int(params.get("amount", 0)):
            return {"id": rpc_id, "error": {"code": -31001, "message": "Noto'g'ri summa"}}
        return {"id": rpc_id, "result": {"allow": True}}

    if method == "CreateTransaction":
        payme_id = params.get("id", "")
        order_id = params.get("account", {}).get("order_id", "")
        try:
            tx_uuid = uuid.UUID(order_id)
        except ValueError:
            return {"id": rpc_id, "error": {"code": -31050, "message": "Buyurtma topilmadi"}}

        tx = (await db.execute(select(Transaction).where(Transaction.id == tx_uuid))).scalar_one_or_none()
        if tx is None:
            return {"id": rpc_id, "error": {"code": -31050, "message": "Buyurtma topilmadi"}}
        if not tx.external_transaction_id:
            tx.external_transaction_id = f"payme:{payme_id}"
            await db.commit()
        return {
            "id": rpc_id,
            "result": {"create_time": params.get("time", 0), "transaction": str(tx.id), "state": 1},
        }

    if method == "PerformTransaction":
        payme_id = params.get("id", "")
        tx = (
            await db.execute(
                select(Transaction).where(Transaction.external_transaction_id == f"payme:{payme_id}")
            )
        ).scalar_one_or_none()
        if tx is None:
            return {"id": rpc_id, "error": {"code": -31003, "message": "Tranzaksiya topilmadi"}}

        if tx.status != "completed":
            wallet = (await db.execute(select(Wallet).where(Wallet.id == tx.wallet_id))).scalar_one()
            wallet.balance += tx.amount
            tx.status = "completed"
            await db.commit()

        return {
            "id": rpc_id,
            "result": {"transaction": str(tx.id), "perform_time": 0, "state": 2},
        }

    return {"id": rpc_id, "error": {"code": -32601, "message": "Method not found"}}
