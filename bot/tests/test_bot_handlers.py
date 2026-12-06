from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.handlers.start import cmd_start, extract_referral_code
from src.keyboards.main_kb import get_main_inline_keyboard


def test_extract_referral_code() -> None:
    assert extract_referral_code("/start ref_123456") == "123456"
    assert extract_referral_code("/start") is None
    assert extract_referral_code(None) is None


def test_main_inline_keyboard_contains_webapp_buttons() -> None:
    kb = get_main_inline_keyboard("https://example.uz")
    assert len(kb.inline_keyboard) == 3
    first_btn = kb.inline_keyboard[0][0]
    assert first_btn.web_app is not None
    assert first_btn.web_app.url == "https://example.uz"
    assert kb.inline_keyboard[1][0].web_app.url == "https://example.uz/create"
    assert kb.inline_keyboard[1][1].web_app.url == "https://example.uz/projects"


@pytest.mark.asyncio
async def test_cmd_start_sends_greeting_and_referral() -> None:
    mock_message = SimpleNamespace(
        text="/start ref_777999",
        from_user=SimpleNamespace(first_name="Jasur"),
        answer=AsyncMock(),
    )
    await cmd_start(mock_message)  # type: ignore[arg-type]
    mock_message.answer.assert_awaited_once()
    sent_text = mock_message.answer.call_args.args[0]
    assert "Jasur" in sent_text
    assert "777999" in sent_text
