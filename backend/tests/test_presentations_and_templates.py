from io import BytesIO
from pathlib import Path
import pytest
from httpx import AsyncClient
from pptx import Presentation as PptxReader

from src.core.config import get_settings
from tests.conftest import build_telegram_init_data


async def _auth_headers(client: AsyncClient, user_id: int = 202601) -> dict[str, str]:
    init_data = build_telegram_init_data(user_id=user_id, first_name="Javohir")
    resp = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_list_and_filter_10_templates(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/templates")
    assert resp.status_code == 200
    templates = resp.json()
    assert len(templates) == 10

    academic_resp = await client.get("/api/v1/templates?category=academic")
    assert academic_resp.status_code == 200
    academic_items = academic_resp.json()
    assert len(academic_items) >= 2
    assert all(t["category"] == "academic" for t in academic_items)


@pytest.mark.asyncio
async def test_generate_presentation_and_download_valid_pptx(
    client: AsyncClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    get_settings.cache_clear()

    headers = await _auth_headers(client, user_id=202602)
    payload = {
        "topic": "Sun'iy intellekt va ta'lim kelajagi",
        "presentation_type": "coursework",
        "language": "uz",
        "slide_count": 7,
        "template_code": "uzbek_heritage",
        "slide_aspect_ratio": "16:9",
        "audience_type": "talabalar",
        "text_complexity": "academic",
        "include_images": True,
        "include_charts": True,
        "include_references": True,
    }

    gen_resp = await client.post("/api/v1/presentations/generate", json=payload, headers=headers)
    assert gen_resp.status_code == 200
    body = gen_resp.json()

    pres = body["presentation"]
    task = body["task"]
    assert pres["status"] == "completed"
    assert pres["slide_count"] == 7
    assert len(pres["slides"]) == 7
    assert task["status"] == "completed"
    assert task["progress_percent"] == 100

    # Check task status endpoint
    task_resp = await client.get(f"/api/v1/tasks/{task['id']}", headers=headers)
    assert task_resp.status_code == 200
    assert task_resp.json()["progress_percent"] == 100

    # Download PPTX and parse with python-pptx to verify binary integrity
    dl_resp = await client.get(f"/api/v1/presentations/{pres['id']}/download/pptx", headers=headers)
    assert dl_resp.status_code == 200
    assert "presentationml" in dl_resp.headers["content-type"]

    prs = PptxReader(BytesIO(dl_resp.content))
    assert len(prs.slides) == 7


@pytest.mark.asyncio
async def test_slide_crud_and_export_rebuild(
    client: AsyncClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    get_settings.cache_clear()

    headers = await _auth_headers(client, user_id=202603)
    gen_resp = await client.post(
        "/api/v1/presentations/generate",
        json={"topic": "Raqamli iqtisodiyot", "slide_count": 5},
        headers=headers,
    )
    pres = gen_resp.json()["presentation"]
    pres_id = pres["id"]
    first_slide_id = pres["slides"][1]["id"]

    # Edit slide 2
    edit_resp = await client.patch(
        f"/api/v1/presentations/{pres_id}/slides/{first_slide_id}",
        json={"title": "Yangilangan Reja Slaydi"},
        headers=headers,
    )
    assert edit_resp.status_code == 200
    assert edit_resp.json()["title"] == "Yangilangan Reja Slaydi"

    # Add a 6th slide
    add_resp = await client.post(
        f"/api/v1/presentations/{pres_id}/slides",
        json={"title": "Qo'shimcha tahlil", "bullet_points": ["Punkt A", "Punkt B"]},
        headers=headers,
    )
    assert add_resp.status_code == 200

    # Export updated PPTX
    exp_resp = await client.post(f"/api/v1/presentations/{pres_id}/export/pptx", headers=headers)
    assert exp_resp.status_code == 200
    assert exp_resp.json()["slide_count"] == 6

    dl_resp = await client.get(f"/api/v1/presentations/{pres_id}/download/pptx", headers=headers)
    prs = PptxReader(BytesIO(dl_resp.content))
    assert len(prs.slides) == 6


@pytest.mark.asyncio
async def test_presentation_ownership_isolation(
    client: AsyncClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("STORAGE_DIR", str(tmp_path))
    get_settings.cache_clear()

    owner_headers = await _auth_headers(client, user_id=202604)
    other_headers = await _auth_headers(client, user_id=202605)

    gen_resp = await client.post(
        "/api/v1/presentations/generate",
        json={"topic": "Maxfiy loyiha", "slide_count": 5},
        headers=owner_headers,
    )
    pres_id = gen_resp.json()["presentation"]["id"]

    other_get = await client.get(f"/api/v1/presentations/{pres_id}", headers=other_headers)
    assert other_get.status_code == 404
