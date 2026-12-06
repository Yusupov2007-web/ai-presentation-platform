from pathlib import Path
import httpx

from src.core.config import get_settings


async def send_pptx_to_telegram(
    telegram_id: int,
    file_path: Path,
    caption: str,
    bot_token: str | None = None,
) -> bool:
    """Send a generated PPTX file directly to a user's Telegram chat."""
    settings = get_settings()
    token = bot_token or settings.TELEGRAM_BOT_TOKEN
    if not token or token.startswith("123456:"):
        return False

    url = f"https://api.telegram.org/bot{token}/sendDocument"
    async with httpx.AsyncClient(timeout=30.0) as client:
        with file_path.open("rb") as f:
            files = {"document": (file_path.name, f, "application/vnd.openxmlformats-officedocument.presentationml.presentation")}
            data = {"chat_id": str(telegram_id), "caption": caption}
            resp = await client.post(url, data=data, files=files)
            return resp.status_code == 200
