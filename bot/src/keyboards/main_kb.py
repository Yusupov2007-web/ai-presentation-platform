from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo


def get_main_inline_keyboard(webapp_url: str) -> InlineKeyboardMarkup:
    """Build main inline keyboard with Telegram Mini App launcher."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🚀 AI Taqdimot Mini Appni ochish",
                    web_app=WebAppInfo(url=webapp_url),
                )
            ],
            [
                InlineKeyboardButton(
                    text="✨ Yangi taqdimot",
                    web_app=WebAppInfo(url=f"{webapp_url.rstrip('/')}/create"),
                ),
                InlineKeyboardButton(
                    text="📂 Loyihalarim",
                    web_app=WebAppInfo(url=f"{webapp_url.rstrip('/')}/projects"),
                ),
            ],
            [
                InlineKeyboardButton(text="💳 Balans", callback_data="menu:balance"),
                InlineKeyboardButton(text="ℹ️ Yordam", callback_data="menu:help"),
            ],
        ]
    )
