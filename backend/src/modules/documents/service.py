from io import BytesIO
import zipfile
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from PIL import Image
from pypdf import PdfReader, PdfWriter


def merge_pdfs(pdf_bytes_list: list[bytes]) -> bytes:
    writer = PdfWriter()
    for raw in pdf_bytes_list:
        reader = PdfReader(BytesIO(raw))
        for page in reader.pages:
            writer.add_page(page)
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def split_pdf(pdf_bytes: bytes, start_page: int, end_page: int) -> bytes:
    reader = PdfReader(BytesIO(pdf_bytes))
    total = len(reader.pages)
    if start_page < 1 or end_page > total or start_page > end_page:
        raise ValueError(f"Sahifa oralig'i noto'g'ri (jami sahifalar: {total}).")
    writer = PdfWriter()
    for idx in range(start_page - 1, end_page):
        writer.add_page(reader.pages[idx])
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def images_to_pdf(images_bytes: list[bytes]) -> bytes:
    pil_images: list[Image.Image] = []
    for raw in images_bytes:
        img = Image.open(BytesIO(raw)).convert("RGB")
        pil_images.append(img)
    if not pil_images:
        raise ValueError("Kamida bitta rasm yuklang.")
    out = BytesIO()
    pil_images[0].save(out, format="PDF", save_all=True, append_images=pil_images[1:])
    return out.getvalue()


def build_titul_docx(
    university: str,
    faculty: str,
    work_type: str,
    topic: str,
    student_name: str,
    group_name: str,
    supervisor: str,
    city_year: str = "Toshkent — 2026",
) -> bytes:
    doc = Document()

    def add_centered(text: str, size: int = 14, bold: bool = False, space_after: int = 6) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold

    add_centered("O‘ZBEKISTON RESPUBLIKASI OLIY TA’LIM, FAN VA INNOVATSIYALAR VAZIRLIGI", 12, True, 4)
    add_centered(university.upper(), 14, True, 4)
    add_centered(faculty, 13, False, 36)

    add_centered(work_type.upper(), 18, True, 12)
    add_centered(f"Mavzu: {topic}", 15, True, 48)

    p_info = doc.add_paragraph()
    p_info.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_info.paragraph_format.space_after = Pt(60)
    r1 = p_info.add_run(
        f"Bajardi: {group_name} guruh talabasi\n{student_name}\n\n"
        f"Ilmiy rahbar: {supervisor}"
    )
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(13)

    add_centered(city_year, 13, True, 0)

    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def build_objektivka_docx(
    full_name: str,
    birth_date: str,
    birth_place: str,
    nationality: str,
    education: str,
    specialty: str,
    current_position: str,
    phone: str = "",
) -> bytes:
    doc = Document()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_title = title.add_run("MA’LUMOTNOMA\n(OB’YEKTIVKA)")
    r_title.bold = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(14)

    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_name = name_p.add_run(full_name.upper())
    r_name.bold = True
    r_name.font.name = "Times New Roman"
    r_name.font.size = Pt(13)

    rows = [
        ("Tug‘ilgan yili va sanasi:", birth_date),
        ("Tug‘ilgan joyi:", birth_place),
        ("Millati:", nationality),
        ("Ma’lumoti:", education),
        ("Mutaxassisligi:", specialty),
        ("Hozirgi lavozimi:", current_position),
        ("Telefon:", phone or "Ko‘rsatilmagan"),
    ]
    table = doc.add_table(rows=len(rows), cols=2)
    for idx, (label, val) in enumerate(rows):
        table.cell(idx, 0).text = label
        table.cell(idx, 1).text = val

    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def create_zip_archive(files: list[tuple[str, bytes]]) -> bytes:
    out = BytesIO()
    with zipfile.ZipFile(out, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for filename, data in files:
            zf.writestr(filename, data)
    return out.getvalue()
