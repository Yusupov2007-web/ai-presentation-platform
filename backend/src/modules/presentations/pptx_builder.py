from io import BytesIO
from typing import Any

from pptx import Presentation as PptxPresentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


def _hex_to_rgb(hex_color: str, fallback: str = "#1E40AF") -> RGBColor:
    raw = (hex_color or fallback).lstrip("#")
    if len(raw) != 6:
        raw = fallback.lstrip("#")
    return RGBColor(int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16))


def _set_slide_bg(slide: Any, rgb: RGBColor) -> None:
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = rgb


def build_pptx_bytes(
    title: str,
    slides_data: list[dict[str, Any]],
    palette: dict[str, str],
    fonts: dict[str, str],
    aspect_ratio: str = "16:9",
) -> bytes:
    """Render structured slides and template styling into a PPTX binary."""
    prs = PptxPresentation()
    if aspect_ratio == "4:3":
        prs.slide_width = Inches(10.0)
        prs.slide_height = Inches(7.5)
    else:
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]
    slide_w = prs.slide_width
    slide_h = prs.slide_height

    bg_color = _hex_to_rgb(palette.get("background", "#F8FAFC"))
    surface_color = _hex_to_rgb(palette.get("surface", "#FFFFFF"))
    primary_color = _hex_to_rgb(palette.get("primary", "#1E40AF"))
    accent_color = _hex_to_rgb(palette.get("accent", "#0EA5E9"))
    text_primary = _hex_to_rgb(palette.get("text_primary", "#0F172A"))
    text_secondary = _hex_to_rgb(palette.get("text_secondary", "#475569"))
    title_bg = _hex_to_rgb(palette.get("title_bg", "#0F172A"))
    title_text = _hex_to_rgb(palette.get("title_text", "#FFFFFF"))

    heading_font = fonts.get("heading", "Calibri")
    body_font = fonts.get("body", "Calibri")

    total_slides = len(slides_data)

    for idx, sdata in enumerate(slides_data, start=1):
        slide = prs.slides.add_slide(blank_layout)
        layout_type = sdata.get("layout_type", "content")
        slide_title = sdata.get("title", title)
        content_text = sdata.get("content", "")
        bullets = sdata.get("bullet_points") or []
        notes_text = sdata.get("speaker_notes", "")

        if layout_type == "title" or idx == 1:
            _set_slide_bg(slide, title_bg)

            # Left accent bar
            bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0.8),
                Inches(2.1),
                Inches(0.14),
                Inches(3.0),
            )
            bar.fill.solid()
            bar.fill.fore_color.rgb = accent_color
            bar.line.fill.background()

            # Main Title
            title_box = slide.shapes.add_textbox(
                Inches(1.2),
                Inches(2.1),
                slide_w - Inches(2.0),
                Inches(2.0),
            )
            tf = title_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = slide_title
            p.font.name = heading_font
            p.font.size = Pt(40)
            p.font.bold = True
            p.font.color.rgb = title_text

            # Subtitle
            if content_text:
                sub_box = slide.shapes.add_textbox(
                    Inches(1.2),
                    Inches(4.3),
                    slide_w - Inches(2.0),
                    Inches(1.0),
                )
                stf = sub_box.text_frame
                stf.word_wrap = True
                sp = stf.paragraphs[0]
                sp.text = content_text
                sp.font.name = body_font
                sp.font.size = Pt(20)
                sp.font.color.rgb = accent_color
        else:
            _set_slide_bg(slide, bg_color)

            # Top header bar
            top_bar = slide.shapes.add_shape(
                MSO_SHAPE.RECTANGLE,
                Inches(0),
                Inches(0),
                slide_w,
                Inches(0.12),
            )
            top_bar.fill.solid()
            top_bar.fill.fore_color.rgb = primary_color
            top_bar.line.fill.background()

            # Slide title
            t_box = slide.shapes.add_textbox(
                Inches(0.75),
                Inches(0.4),
                slide_w - Inches(1.5),
                Inches(0.9),
            )
            ttf = t_box.text_frame
            ttf.word_wrap = True
            tp = ttf.paragraphs[0]
            tp.text = slide_title
            tp.font.name = heading_font
            tp.font.size = Pt(28)
            tp.font.bold = True
            tp.font.color.rgb = primary_color

            # Subtitle / intro line
            content_top = Inches(1.35)
            if content_text:
                c_box = slide.shapes.add_textbox(
                    Inches(0.75),
                    content_top,
                    slide_w - Inches(1.5),
                    Inches(0.65),
                )
                ctf = c_box.text_frame
                ctf.word_wrap = True
                cp = ctf.paragraphs[0]
                cp.text = content_text
                cp.font.name = body_font
                cp.font.size = Pt(16)
                cp.font.color.rgb = text_secondary
                content_top = Inches(2.1)

            card_h = slide_h - content_top - Inches(0.85)

            if layout_type == "two_column" and len(bullets) >= 2:
                mid = (len(bullets) + 1) // 2
                col_groups = [bullets[:mid], bullets[mid:]]
                col_w = (slide_w - Inches(1.8)) / 2
                for col_idx, group in enumerate(col_groups):
                    left_pos = Inches(0.75) + col_idx * (col_w + Inches(0.3))
                    card = slide.shapes.add_shape(
                        MSO_SHAPE.ROUNDED_RECTANGLE,
                        left_pos,
                        content_top,
                        col_w,
                        card_h,
                    )
                    card.fill.solid()
                    card.fill.fore_color.rgb = surface_color
                    card.line.color.rgb = accent_color
                    card.line.width = Pt(1)

                    btf = card.text_frame
                    btf.word_wrap = True
                    btf.margin_left = Inches(0.25)
                    btf.margin_right = Inches(0.25)
                    btf.margin_top = Inches(0.25)
                    for b_idx, item in enumerate(group):
                        bp = btf.paragraphs[0] if b_idx == 0 else btf.add_paragraph()
                        bp.text = f"• {item}"
                        bp.font.name = body_font
                        bp.font.size = Pt(16)
                        bp.font.color.rgb = text_primary
                        bp.space_after = Pt(12)
            else:
                card = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE,
                    Inches(0.75),
                    content_top,
                    slide_w - Inches(1.5),
                    card_h,
                )
                card.fill.solid()
                card.fill.fore_color.rgb = surface_color
                card.line.color.rgb = primary_color
                card.line.width = Pt(0.75)

                btf = card.text_frame
                btf.word_wrap = True
                btf.margin_left = Inches(0.35)
                btf.margin_right = Inches(0.35)
                btf.margin_top = Inches(0.3)
                for b_idx, item in enumerate(bullets):
                    bp = btf.paragraphs[0] if b_idx == 0 else btf.add_paragraph()
                    bp.text = f"▪  {item}"
                    bp.font.name = body_font
                    bp.font.size = Pt(18)
                    bp.font.color.rgb = text_primary
                    bp.space_after = Pt(14)

            # Footer with slide number
            footer = slide.shapes.add_textbox(
                Inches(0.75),
                slide_h - Inches(0.55),
                slide_w - Inches(1.5),
                Inches(0.35),
            )
            ftf = footer.text_frame
            fp = ftf.paragraphs[0]
            fp.text = f"{title}   |   {idx} / {total_slides}"
            fp.alignment = PP_ALIGN.RIGHT
            fp.font.name = body_font
            fp.font.size = Pt(11)
            fp.font.color.rgb = text_secondary

        if notes_text:
            notes_slide = slide.notes_slide
            notes_slide.notes_text_frame.text = notes_text

    buffer = BytesIO()
    prs.save(buffer)
    return buffer.getvalue()
