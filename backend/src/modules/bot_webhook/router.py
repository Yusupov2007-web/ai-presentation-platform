import logging
from aiogram import Bot, Dispatcher, F, Router as AiogramRouter
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message, Update, WebAppInfo
from fastapi import APIRouter, Request

from src.core.config import get_settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/bot", tags=["Telegram Bot Webhook"])

bot_router = AiogramRouter(name="webhook_bot_router")


def build_main_keyboard(webapp_url: str) -> InlineKeyboardMarkup:
    base = webapp_url.rstrip("/")
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🚀 AI Taqdimot Mini Appni ochish",
                    web_app=WebAppInfo(url=base),
                )
            ],
            [
                InlineKeyboardButton(
                    text="✨ Yangi taqdimot",
                    web_app=WebAppInfo(url=f"{base}/create"),
                ),
                InlineKeyboardButton(
                    text="📂 Loyihalarim",
                    web_app=WebAppInfo(url=f"{base}/projects"),
                ),
            ],
            [
                InlineKeyboardButton(text="💳 Balans", callback_data="menu:balance"),
                InlineKeyboardButton(text="ℹ️ Yordam", callback_data="menu:help"),
            ],
        ]
    )


@bot_router.message(CommandStart())
async def webhook_cmd_start(message: Message) -> None:
    settings = get_settings()
    user_name = message.from_user.first_name if message.from_user else "Foydalanuvchi"
    greeting = (
        f"Assalomu alaykum, <b>{user_name}</b>! 👋\n\n"
        "<b>AI Taqdimot Platformasi</b>ga xush kelibsiz.\n"
        "Bu yerda sun'iy intellekt yordamida:\n"
        "• 5–50 slaydli PowerPoint (.pptx) taqdimotlar\n"
        "• Kurs ishi, diplom ishi va akademik slaydlar\n"
        "• Tayyor dizayn shablonlari va tahrirlash\n\n"
        "Boshlash uchun quyidagi tugma orqali Mini Appni oching:"
    )
    await message.answer(greeting, reply_markup=build_main_keyboard(settings.TELEGRAM_WEBAPP_URL))


@bot_router.message(Command("help"))
async def webhook_cmd_help(message: Message) -> None:
    settings = get_settings()
    await message.answer(
        "<b>Yordam:</b>\n"
        "1. Mini Appni oching va mavzu kiriting.\n"
        "2. Slaydlar soni va dizayn shablonini tanlang.\n"
        "3. Tayyor .pptx faylni yuklab oling yoki Dizayn Studioda tahrirlang.",
        reply_markup=build_main_keyboard(settings.TELEGRAM_WEBAPP_URL),
    )


@bot_router.callback_query(F.data == "menu:help")
async def webhook_cb_help(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            "Savollar va qo‘llab-quvvatlash uchun Mini Appdagi <b>Yordam</b> bo‘limiga kiring."
        )


@bot_router.callback_query(F.data == "menu:balance")
async def webhook_cb_balance(callback: CallbackQuery) -> None:
    await callback.answer()
    settings = get_settings()
    if callback.message:
        await callback.message.answer(
            "Balansingiz va tranzaksiyalar tarixini Mini Appdagi <b>Balans</b> bo‘limida ko‘rishingiz mumkin.",
            reply_markup=build_main_keyboard(settings.TELEGRAM_WEBAPP_URL),
        )


_dp: Dispatcher | None = None
_bot: Bot | None = None


def get_bot_and_dispatcher() -> tuple[Bot, Dispatcher]:
    global _bot, _dp
    settings = get_settings()
    if _bot is None:
        _bot = Bot(
            token=settings.TELEGRAM_BOT_TOKEN,
            default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        )
    if _dp is None:
        _dp = Dispatcher()
        _dp.include_router(bot_router)
    return _bot, _dp


async def register_telegram_webhook_if_configured() -> None:
    """Automatically register Telegram webhook on Render startup."""
    settings = get_settings()
    if (
        not settings.RENDER_EXTERNAL_URL
        or not settings.TELEGRAM_BOT_TOKEN
        or settings.TELEGRAM_BOT_TOKEN.startswith("123456:")
    ):
        return

    webhook_url = f"{settings.RENDER_EXTERNAL_URL.rstrip('/')}{settings.API_V1_PREFIX}/bot/webhook"
    bot, _ = get_bot_and_dispatcher()
    try:
        await bot.set_webhook(url=webhook_url, drop_pending_updates=True)
        logger.info("Telegram webhook registered: %s", webhook_url)
    except Exception as exc:
        logger.warning("Failed to register Telegram webhook: %s", exc)


async def close_bot_session() -> None:
    global _bot
    if _bot is not None:
        await _bot.session.close()
        _bot = None


@router.post("/webhook")
async def telegram_webhook(request: Request) -> dict[str, bool]:
    """Receive incoming Telegram Bot API updates via webhook."""
    data = await request.json()
    bot, dp = get_bot_and_dispatcher()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"ok": True}
