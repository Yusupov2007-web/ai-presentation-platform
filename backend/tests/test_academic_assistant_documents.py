from io import BytesIO
import zipfile

import pytest
from docx import Document
from httpx import AsyncClient
from PIL import Image
from pypdf import PdfReader

from tests.conftest import build_telegram_init_data


async def _auth_headers(client: AsyncClient, user_id: int) -> dict[str, str]:
    init_data = build_telegram_init_data(user_id=user_id, first_name="Malika")
    resp = await client.post("/api/v1/auth/telegram", json={"init_data": init_data})
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def _make_png_bytes(color: tuple[int, int, int] = (30, 64, 175)) -> bytes:
    img = Image.new("RGB", (100, 100), color=color)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.mark.asyncio
async def test_academic_endpoints_and_assistant(client: AsyncClient) -> None:
    headers = await _auth_headers(client, user_id=600100)

    speech = await client.post(
        "/api/v1/academic/defense-speech",
        json={"topic": "Sun'iy intellekt asoslari", "work_type": "diplom ishi", "language": "uz"},
        headers=headers,
    )
    assert speech.status_code == 200
    assert "Sun'iy intellekt asoslari" in speech.json()["speech_text"]

    qa = await client.post(
        "/api/v1/academic/defense-qa",
        json={"topic": "Sun'iy intellekt asoslari"},
        headers=headers,
    )
    assert qa.status_code == 200
    assert len(qa.json()["questions_and_answers"]) >= 1

    lit = await client.post(
        "/api/v1/academic/literature-list",
        json={"topic": "Sun'iy intellekt asoslari"},
        headers=headers,
    )
    assert lit.status_code == 200
    assert len(lit.json()["references"]) >= 3

    rewrite = await client.post(
        "/api/v1/assistant/rewrite",
        json={"text": "Bu matn ilmiy uslubga o'tkaziladi.", "mode": "academic", "language": "uz"},
        headers=headers,
    )
    assert rewrite.status_code == 200
    assert "academic" in rewrite.json()["result_text"]


@pytest.mark.asyncio
async def test_docx_titul_and_objektivka(client: AsyncClient) -> None:
    headers = await _auth_headers(client, user_id=600200)

    titul_resp = await client.post(
        "/api/v1/documents/titul",
        json={
            "university": "TATU",
            "faculty": "Dasturiy injiniring",
            "work_type": "KURS ISHI",
            "topic": "FastAPI arxitekturasi",
            "student_name": "Aliyev Vali",
            "group_name": "210-22",
            "supervisor": "dots. Karimov B.",
        },
        headers=headers,
    )
    assert titul_resp.status_code == 200
    doc1 = Document(BytesIO(titul_resp.content))
    full_text = "\n".join(p.text for p in doc1.paragraphs)
    assert "FastAPI arxitekturasi" in full_text

    obj_resp = await client.post(
        "/api/v1/documents/objektivka",
        json={
            "full_name": "Aliyev Vali Akramovich",
            "birth_date": "15.05.2002",
            "birth_place": "Toshkent shahri",
            "specialty": "Dasturiy injiniring",
            "current_position": "Talaba",
        },
        headers=headers,
    )
    assert obj_resp.status_code == 200
    doc2 = Document(BytesIO(obj_resp.content))
    assert len(doc2.tables) == 1


@pytest.mark.asyncio
async def test_pdf_and_zip_operations(client: AsyncClient) -> None:
    headers = await _auth_headers(client, user_id=600300)
    png1 = _make_png_bytes((255, 0, 0))
    png2 = _make_png_bytes((0, 255, 0))

    # Images -> 2-page PDF
    pdf_resp = await client.post(
        "/api/v1/documents/images-to-pdf",
        files=[("files", ("a.png", png1, "image/png")), ("files", ("b.png", png2, "image/png"))],
        headers=headers,
    )
    assert pdf_resp.status_code == 200
    pdf_bytes = pdf_resp.content
    assert len(PdfReader(BytesIO(pdf_bytes)).pages) == 2

    # Merge 2 PDFs -> 4-page PDF
    merge_resp = await client.post(
        "/api/v1/documents/pdf-merge",
        files=[
            ("files", ("1.pdf", pdf_bytes, "application/pdf")),
            ("files", ("2.pdf", pdf_bytes, "application/pdf")),
        ],
        headers=headers,
    )
    assert merge_resp.status_code == 200
    merged_bytes = merge_resp.content
    assert len(PdfReader(BytesIO(merged_bytes)).pages) == 4

    # Split pages 2..3 -> 2-page PDF
    split_resp = await client.post(
        "/api/v1/documents/pdf-split",
        files={"file": ("merged.pdf", merged_bytes, "application/pdf")},
        data={"start_page": "2", "end_page": "3"},
        headers=headers,
    )
    assert split_resp.status_code == 200
    assert len(PdfReader(BytesIO(split_resp.content)).pages) == 2

    # ZIP archive
    zip_resp = await client.post(
        "/api/v1/documents/zip-create",
        files=[("files", ("img.png", png1, "image/png")), ("files", ("doc.pdf", pdf_bytes, "application/pdf"))],
        headers=headers,
    )
    assert zip_resp.status_code == 200
    with zipfile.ZipFile(BytesIO(zip_resp.content)) as zf:
        assert set(zf.namelist()) == {"img.png", "doc.pdf"}
