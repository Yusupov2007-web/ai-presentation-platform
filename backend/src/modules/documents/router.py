from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, Field

from src.modules.auth.dependencies import get_current_user
from src.modules.documents.service import (
    build_objektivka_docx,
    build_titul_docx,
    create_zip_archive,
    images_to_pdf,
    merge_pdfs,
    split_pdf,
)
from src.modules.users.models import User

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


async def _read_checked(file: UploadFile) -> bytes:
    data = await file.read()
    if len(data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Fayl hajmi 20 MB dan oshmasligi kerak ({file.filename}).",
        )
    return data


class TitulRequest(BaseModel):
    university: str = Field(..., min_length=2, max_length=256)
    faculty: str = Field(..., min_length=2, max_length=256)
    work_type: str = Field(default="KURS ISHI", max_length=64)
    topic: str = Field(..., min_length=3, max_length=512)
    student_name: str = Field(..., min_length=2, max_length=128)
    group_name: str = Field(..., min_length=1, max_length=64)
    supervisor: str = Field(..., min_length=2, max_length=128)
    city_year: str = Field(default="Toshkent — 2026", max_length=64)


class ObjektivkaRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=128)
    birth_date: str = Field(..., min_length=4, max_length=64)
    birth_place: str = Field(..., min_length=2, max_length=128)
    nationality: str = Field(default="O‘zbek", max_length=64)
    education: str = Field(default="Oliy", max_length=128)
    specialty: str = Field(..., min_length=2, max_length=128)
    current_position: str = Field(..., min_length=2, max_length=256)
    phone: str = Field(default="", max_length=64)


@router.post("/pdf-merge")
async def pdf_merge_endpoint(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
) -> Response:
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Kamida 2 ta PDF fayl yuklang.")
    raw_list = [await _read_checked(f) for f in files]
    merged = merge_pdfs(raw_list)
    return Response(
        content=merged,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="merged.pdf"'},
    )


@router.post("/pdf-split")
async def pdf_split_endpoint(
    file: UploadFile = File(...),
    start_page: int = Form(..., ge=1),
    end_page: int = Form(..., ge=1),
    current_user: User = Depends(get_current_user),
) -> Response:
    raw = await _read_checked(file)
    try:
        split_bytes = split_pdf(raw, start_page, end_page)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return Response(
        content=split_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="split.pdf"'},
    )


@router.post("/images-to-pdf")
async def images_to_pdf_endpoint(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
) -> Response:
    raw_list = [await _read_checked(f) for f in files]
    pdf_bytes = images_to_pdf(raw_list)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="images.pdf"'},
    )


@router.post("/titul")
async def titul_docx_endpoint(
    payload: TitulRequest,
    current_user: User = Depends(get_current_user),
) -> Response:
    docx_bytes = build_titul_docx(**payload.model_dump())
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": 'attachment; filename="titul_varagi.docx"'},
    )


@router.post("/objektivka")
async def objektivka_docx_endpoint(
    payload: ObjektivkaRequest,
    current_user: User = Depends(get_current_user),
) -> Response:
    docx_bytes = build_objektivka_docx(**payload.model_dump())
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": 'attachment; filename="objektivka.docx"'},
    )


@router.post("/zip-create")
async def zip_create_endpoint(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
) -> Response:
    items = [(f.filename or f"file_{i}", await _read_checked(f)) for i, f in enumerate(files)]
    zip_bytes = create_zip_archive(items)
    return Response(
        content=zip_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="archive.zip"'},
    )
