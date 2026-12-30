"""Build the SAR-VISION A1 Landscape academic poster prototype (.pptx, .pdf, .png).

Reads structured copy from poster/poster_copy.json and 300 DPI visual assets
from poster/assets/, generates a single A1 slide (84.1 x 59.4 cm) using
python-pptx, runs a strict typography audit, exports a PDF via native
Microsoft PowerPoint COM (falling back to LibreOffice headless), and renders
a crisp 2400 px wide PNG preview via PyMuPDF.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pymupdf
from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Cm, Emu, Pt

POSTER_DIR = Path(__file__).resolve().parent
ASSETS_DIR = POSTER_DIR / "assets"
COPY_PATH = POSTER_DIR / "poster_copy.json"
OUT_PPTX = POSTER_DIR / "SAR_VISION_Poster_A1_Prototype.pptx"
OUT_PDF = POSTER_DIR / "SAR_VISION_Poster_A1_Prototype.pdf"
OUT_PNG = POSTER_DIR / "preview_prototype.png"

FONT_FAMILY = "Arial"
ARIAL_REG_PATH = Path("C:/Windows/Fonts/arial.ttf")
ARIAL_BOLD_PATH = Path("C:/Windows/Fonts/arialbd.ttf")

# Exact ISO A1 Landscape dimensions (cm)
SLIDE_W_CM = 84.1
SLIDE_H_CM = 59.4
MARGIN_CM = 2.0
COL_W_CM = 25.5
GUTTER_CM = 1.8
COL1_X = MARGIN_CM
COL2_X = COL1_X + COL_W_CM + GUTTER_CM
COL3_X = COL2_X + COL_W_CM + GUTTER_CM
GRID_TOP_Y = 11.3
GRID_BOT_Y = 45.6
GRID_H_CM = GRID_BOT_Y - GRID_TOP_Y
RIBBON_TOP_Y = 47.0
RIBBON_BOT_Y = 57.4
RIBBON_H_CM = RIBBON_BOT_Y - RIBBON_TOP_Y

# Colour palette: CCCU ELRIG polish + SAR rescue orange KPI accents
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_NAVY = RGBColor(0x16, 0x2A, 0x4C)
C_NAVY_MID = RGBColor(0x23, 0x3D, 0x6B)
C_ORANGE = RGBColor(0xD9, 0x5D, 0x24)
C_ORANGE_TINT = RGBColor(0xFD, 0xF1, 0xEB)
C_ICE = RGBColor(0xF4, 0xF7, 0xFA)
C_ICE_DARK = RGBColor(0xE8, 0xEE, 0xF5)
C_BORDER = RGBColor(0xD6, 0xDF, 0xEA)
C_TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
C_TEXT_MID = RGBColor(0x33, 0x41, 0x55)
C_TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
C_TEXT_LIGHT = RGBColor(0x64, 0x74, 0x8B)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
C_AMBER_BG = RGBColor(0xFE, 0xF3, 0xC7)
C_AMBER_BORDER = RGBColor(0xD9, 0x77, 0x06)
C_AMBER_TEXT = RGBColor(0x92, 0x40, 0x0E)

ASSET_MAP = {
    "logo": "cccu_logo.png",
    "fig1": "fig1_benchmark_mock.png",
    "fig2": "fig2_sahi_comparison_mock.png",
    "qr": "qr_github.png",
    "split": "icon_split.png",
    "sahi": "icon_sahi.png",
    "color": "icon_color.png",
    "map": "icon_map.png",
    "kpi_pixels": "icon_kpi_pixels.png",
    "kpi_recall": "icon_kpi_recall.png",
    "kpi_offline": "icon_kpi_offline.png",
}

ITALIC_SPAN_RE = re.compile(r"\*([^*]+)\*")
BOLD_SPAN_RE = re.compile(r"\*\*([^*]+)\*\*")


def measure_text_cm(text: str, size_pt: float, bold: bool = False) -> float:
    """Estimate rendered single-line width in cm using local Arial metrics."""
    font_path = ARIAL_BOLD_PATH if bold else ARIAL_REG_PATH
    if not font_path.exists():
        factor = 0.60 if bold else 0.52
        return len(text) * size_pt * 0.0352778 * factor
    scale = 10
    font = ImageFont.truetype(str(font_path), int(round(size_pt * scale)))
    bbox = font.getbbox(text)
    return (bbox[2] - bbox[0]) / scale * 0.0352778


def strip_shape_shadow(shape: Any) -> None:
    """Ensure PowerPoint/LibreOffice never adds default drop shadows."""
    shape.shadow.inherit = False
    sp_pr = shape._element.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        old = sp_pr.find(qn(tag))
        if old is not None:
            sp_pr.remove(old)
    sp_pr.append(OxmlElement("a:effectLst"))


def disable_image_local_dpi(picture: Any) -> None:
    """Tag embedded image so PowerPoint preserves full native resolution."""
    blip = picture._element.find(".//" + qn("a:blip"))
    if blip is None:
        return
    ext_lst = blip.find(qn("a:extLst"))
    if ext_lst is None:
        ext_lst = OxmlElement("a:extLst")
        blip.append(ext_lst)
    ext = OxmlElement("a:ext")
    ext.set("uri", "{28A0092B-C50C-407E-A947-70E740481C1C}")
    use_local = etree.Element(
        "{http://schemas.microsoft.com/office/drawing/2010/main}useLocalDpi",
        nsmap={"a14": "http://schemas.microsoft.com/office/drawing/2010/main"},
    )
    use_local.set("val", "0")
    ext.append(use_local)
    ext_lst.append(ext)


def set_run_spacing(run: Any, spc_hundredths_pt: int) -> None:
    """Apply subtle letter-spacing in hundredths of a point (negative = tighter)."""
    r_pr = run._r.get_or_add_rPr()
    r_pr.set("spc", str(int(spc_hundredths_pt)))


def set_rounded_corner(shape: Any, radius_ratio: float) -> None:
    """Set rounded rectangle corner ratio (0.0 = square, 0.5 = pill)."""
    if shape.adjustments:
        shape.adjustments[0] = radius_ratio


def add_rect(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor | None = None,
    border: RGBColor | None = None,
    border_pt: float = 0.75,
    rounded: bool = False,
    radius: float = 0.08,
) -> Any:
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Cm(x), Cm(y), Cm(w), Cm(h))
    if rounded:
        set_rounded_corner(shp, radius)
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if border is not None:
        shp.line.color.rgb = border
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    strip_shape_shadow(shp)
    return shp


def add_textbox(
    slide: Any,
    x: float,
    y: float,
    w: float,
    h: float,
    anchor: MSO_ANCHOR = MSO_ANCHOR.TOP,
    ml: float = 0.0,
    mr: float = 0.0,
    mt: float = 0.0,
    mb: float = 0.0,
) -> Any:
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Cm(ml)
    tf.margin_right = Cm(mr)
    tf.margin_top = Cm(mt)
    tf.margin_bottom = Cm(mb)
    strip_shape_shadow(tb)
    return tb


def style_run(
    run: Any,
    text: str,
    size_pt: float,
    color: RGBColor = C_TEXT_DARK,
    bold: bool = False,
    italic: bool = False,
    spc: int | None = None,
) -> Any:
    run.text = text
    run.font.name = FONT_FAMILY
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    if spc is not None:
        set_run_spacing(run, spc)
    return run


def add_rich_runs(
    paragraph: Any,
    text: str,
    size_pt: float,
    color: RGBColor = C_TEXT_DARK,
    base_bold: bool = False,
    base_italic: bool = False,
) -> None:
    """Render minimal inline **bold** and *italic* markup inside a paragraph."""
    tokens = re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            style_run(paragraph.add_run(), tok[2:-2], size_pt, color, bold=True, italic=base_italic)
        elif tok.startswith("*") and tok.endswith("*"):
            style_run(paragraph.add_run(), tok[1:-1], size_pt, color, bold=base_bold, italic=True)
        else:
            style_run(paragraph.add_run(), tok, size_pt, color, bold=base_bold, italic=base_italic)


def add_image_contain(
    slide: Any,
    path: Path,
    x: float,
    y: float,
    w: float,
    h: float,
    halign: str = "center",
    valign: str = "middle",
) -> Any:
    """Place an image preserving aspect ratio inside (x, y, w, h)."""
    with Image.open(path) as img:
        iw, ih = img.size
    ratio = iw / ih
    box_ratio = w / h
    if ratio >= box_ratio:
        draw_w = w
        draw_h = w / ratio
    else:
        draw_h = h
        draw_w = h * ratio

    if halign == "left":
        dx = x
    elif halign == "right":
        dx = x + (w - draw_w)
    else:
        dx = x + (w - draw_w) / 2.0

    if valign == "top":
        dy = y
    elif valign == "bottom":
        dy = y + (h - draw_h)
    else:
        dy = y + (h - draw_h) / 2.0

    pic = slide.shapes.add_picture(str(path), Cm(dx), Cm(dy), width=Cm(draw_w), height=Cm(draw_h))
    disable_image_local_dpi(pic)
    strip_shape_shadow(pic)
    return pic


def add_section_bar(
    slide: Any,
    x: float,
    y: float,
    w: float,
    text: str,
    h: float = 1.95,
    font_pt: float = 36.0,
) -> None:
    """Draw CCCU ELRIG-style rounded navy section header bar with orange pip."""
    add_rect(slide, x, y, w, h, fill=C_NAVY, rounded=True, radius=0.14)
    # Left SAR-orange vertical accent stripe inside the bar
    add_rect(slide, x + 0.36, y + 0.34, 0.28, h - 0.68, fill=C_ORANGE, rounded=True, radius=0.4)

    avail_w = w - 1.15
    est_w = measure_text_cm(text, font_pt, bold=True)
    spc = None
    if est_w > avail_w - 0.4:
        # Slight negative tracking keeps long uppercase headings on a crisp single line
        needed_pt = (est_w - (avail_w - 0.45)) / 0.0352778 / max(1, len(text) - 1)
        spc = -max(30, min(115, int(round(needed_pt * 100))))

    tb = add_textbox(slide, x + 0.88, y, w - 1.05, h, anchor=MSO_ANCHOR.MIDDLE)
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    style_run(p.add_run(), text, font_pt, C_WHITE, bold=True, spc=spc)


def set_cell_borders(
    cell: Any,
    top: tuple[str, int] | None = None,
    bottom: tuple[str, int] | None = None,
    left: tuple[str, int] | None = None,
    right: tuple[str, int] | None = None,
) -> None:
    """Apply clean selective XML borders (color_hex, width_pt * 12700 EMU)."""
    tc_pr = cell._tc.get_or_add_tcPr()
    sides = [("lnT", top), ("lnB", bottom), ("lnL", left), ("lnR", right)]
    for tag, spec in sides:
        existing = tc_pr.find(qn(f"a:{tag}"))
        if existing is not None:
            tc_pr.remove(existing)
        ln = OxmlElement(f"a:{tag}")
        if spec is None:
            ln.set("w", "0")
            ln.append(OxmlElement("a:noFill"))
        else:
            hex_color, width_pt = spec
            ln.set("w", str(int(width_pt * 12700)))
            ln.set("cap", "flat")
            ln.set("cmpd", "sng")
            ln.set("algn", "ctr")
            sf = OxmlElement("a:solidFill")
            clr = OxmlElement("a:srgbClr")
            clr.set("val", hex_color)
            sf.append(clr)
            ln.append(sf)
        tc_pr.append(ln)


def set_cell_fill(cell: Any, color: RGBColor) -> None:
    cell.fill.solid()
    cell.fill.fore_color.rgb = color


def disable_table_style_shading(table: Any) -> None:
    """Remove PowerPoint's default blue table theme overlays."""
    tbl_pr = table._tbl.tblPr
    for attr in ("bandRow", "firstRow", "lastRow", "firstCol", "lastCol", "bandCol"):
        tbl_pr.set(attr, "0")
    style_id = tbl_pr.find(qn("a:tableStyleId"))
    if style_id is not None:
        tbl_pr.remove(style_id)


def render_header(slide: Any, header: dict[str, Any]) -> None:
    logo_path = ASSETS_DIR / ASSET_MAP["logo"]
    if logo_path.exists():
        add_image_contain(slide, logo_path, MARGIN_CM, 1.85, 9.2, 7.65, halign="left", valign="middle")

    # Subtle vertical divider separating logo and title block
    add_rect(slide, 11.75, 2.20, 0.08, 7.05, fill=C_BORDER)

    # Top-right prototype badge (>= 20 pt strictly)
    badge_text = header.get("badge", "PROTOTYPE DRAFT")
    badge_w = 10.4
    badge_x = SLIDE_W_CM - MARGIN_CM - badge_w
    badge = add_rect(
        slide,
        badge_x,
        1.90,
        badge_w,
        1.30,
        fill=C_AMBER_BG,
        border=C_AMBER_BORDER,
        border_pt=1.0,
        rounded=True,
        radius=0.35,
    )
    btf = badge.text_frame
    btf.word_wrap = False
    btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    btf.margin_left = Cm(0.2)
    btf.margin_right = Cm(0.2)
    btf.margin_top = Cm(0.05)
    btf.margin_bottom = Cm(0.05)
    bp = btf.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    style_run(bp.add_run(), badge_text, 20.0, C_AMBER_TEXT, bold=True)

    # Main poster title (72 pt Bold #162A4C) — clean break before "for" when present
    title_text = header["title"]
    if " for Aerial " in title_text:
        title_text = title_text.replace(" for Aerial ", "\nfor Aerial ")
    text_x = 12.40
    title_w = badge_x - text_x - 0.5
    tb_title = add_textbox(slide, text_x, 1.50, title_w, 5.45, anchor=MSO_ANCHOR.MIDDLE)
    p = tb_title.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.04
    p.space_before = Pt(0)
    p.space_after = Pt(0)
    style_run(p.add_run(), title_text, 72.0, C_NAVY, bold=True)

    # Subtitle (1 line, 26-28 pt)
    subtitle_text = header["subtitle"]
    sub_w = SLIDE_W_CM - MARGIN_CM - text_x
    sub_pt = 28.0 if measure_text_cm(subtitle_text, 28.0, bold=False) <= sub_w - 0.4 else 25.0
    tb_sub = add_textbox(slide, text_x, 7.22, sub_w, 1.25, anchor=MSO_ANCHOR.MIDDLE)
    ps = tb_sub.text_frame.paragraphs[0]
    ps.alignment = PP_ALIGN.LEFT
    ps.line_spacing = 1.08
    style_run(ps.add_run(), subtitle_text, sub_pt, C_TEXT_MID, bold=False)

    # Metadata line: author, supervisor, degree, university (24 pt)
    meta_text = header["meta_line"]
    tb_meta = add_textbox(slide, text_x, 8.55, sub_w, 1.15, anchor=MSO_ANCHOR.MIDDLE)
    pm = tb_meta.text_frame.paragraphs[0]
    pm.alignment = PP_ALIGN.LEFT
    # Emphasise author and supervisor cleanly if formatted with |
    segments = [seg.strip() for seg in meta_text.split("|")]
    for idx, seg in enumerate(segments):
        if idx > 0:
            style_run(pm.add_run(), "   |   ", 24.0, C_BORDER, bold=False)
        is_key = idx == 0 or seg.lower().startswith("supervisor")
        style_run(pm.add_run(), seg, 24.0, C_NAVY if idx == 0 else C_TEXT_MUTED, bold=is_key)

    # Thin dual-tone accent divider rule below header
    add_rect(slide, MARGIN_CM, 10.18, 12.8, 0.24, fill=C_ORANGE)
    add_rect(slide, MARGIN_CM + 12.8, 10.18, SLIDE_W_CM - 2 * MARGIN_CM - 12.8, 0.24, fill=C_NAVY)


HARVARD_ITALICS = [
    "2022 IEEE International Conference on Image Processing (ICIP)",
    "International Journal of Computer Vision",
    "Easy Access Rules for Unmanned Aircraft Systems (Regulations (EU) 2019/947 and 2019/945)",
    "Ultralytics YOLO11",
    "Loc8 Image Scanning Software for Search and Rescue",
]


def add_harvard_runs(paragraph: Any, text: str, size_pt: float, color: RGBColor) -> None:
    """Render Harvard reference string with authentic italicised venue/title spans."""
    if not HARVARD_ITALICS:
        style_run(paragraph.add_run(), text, size_pt, color)
        return
    pattern = "(" + "|".join(re.escape(t) for t in sorted(HARVARD_ITALICS, key=len, reverse=True)) + ")"
    for tok in re.split(pattern, text):
        if not tok:
            continue
        style_run(paragraph.add_run(), tok, size_pt, color, italic=(tok in HARVARD_ITALICS))


def render_left_column(slide: Any, s1: dict[str, Any], s2: dict[str, Any]) -> None:
    x = COL1_X
    w = COL_W_CM

    # --- 1. PROBLEM STATEMENT ---
    add_section_bar(slide, x, GRID_TOP_Y, w, s1["heading"])
    card1_y = GRID_TOP_Y + 2.22
    card1_h = 14.35
    add_rect(slide, x, card1_y, w, card1_h, fill=C_ICE, border=C_BORDER, border_pt=0.6, rounded=True, radius=0.04)

    bullets = s1.get("bullets", [])
    tb_b = add_textbox(slide, x + 0.85, card1_y + 0.42, w - 1.65, 8.00, anchor=MSO_ANCHOR.TOP)
    tf_b = tb_b.text_frame
    for idx, item in enumerate(bullets):
        p = tf_b.paragraphs[0] if idx == 0 else tf_b.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.08
        p.space_before = Pt(0)
        p.space_after = Pt(8 if idx < len(bullets) - 1 else 0)
        style_run(p.add_run(), "•  ", 24.0, C_ORANGE, bold=True)
        add_rich_runs(p, item, 24.0, C_TEXT_DARK)

    # Research Question + Hypothesis callout box inside Section 1
    rq_box = s1.get("rq_box", {})
    rq_y = card1_y + 8.70
    rq_h = 5.10
    add_rect(
        slide,
        x + 0.65,
        rq_y,
        w - 1.30,
        rq_h,
        fill=C_WHITE,
        border=C_BORDER,
        border_pt=0.75,
        rounded=True,
        radius=0.06,
    )
    add_rect(slide, x + 0.65, rq_y + 0.35, 0.24, rq_h - 0.70, fill=C_ORANGE, rounded=True, radius=0.4)

    tb_rq = add_textbox(slide, x + 1.20, rq_y + 0.20, w - 2.10, rq_h - 0.40, anchor=MSO_ANCHOR.MIDDLE)
    tf_rq = tb_rq.text_frame
    rq_label = rq_box.get("rq_label", "Research Question")
    rq_text = rq_box.get("rq") or rq_box.get("question", "")
    hyp_label = rq_box.get("hypothesis_label", "Hypothesis")
    hyp_text = rq_box.get("hypothesis", "")

    p1 = tf_rq.paragraphs[0]
    p1.line_spacing = 1.10
    p1.space_after = Pt(8)
    style_run(p1.add_run(), f"{rq_label}: ", 22.0, C_NAVY, bold=True)
    add_rich_runs(p1, rq_text, 22.0, C_TEXT_DARK)

    if hyp_text:
        p2 = tf_rq.add_paragraph()
        p2.line_spacing = 1.10
        style_run(p2.add_run(), f"{hyp_label}: ", 22.0, C_ORANGE, bold=True)
        add_rich_runs(p2, hyp_text, 22.0, C_TEXT_DARK)

    # --- 2. WHAT HAVE OTHERS DONE BEFORE? ---
    s2_y = 28.95
    add_section_bar(slide, x, s2_y, w, s2["heading"])

    intro_text = s2.get("intro", "")
    tbl_y = s2_y + 2.22
    if intro_text:
        tb_intro = add_textbox(slide, x + 0.08, tbl_y - 0.02, w - 0.16, 1.72, anchor=MSO_ANCHOR.MIDDLE)
        pi = tb_intro.text_frame.paragraphs[0]
        pi.line_spacing = 1.08
        add_rich_runs(pi, intro_text, 20.5, C_TEXT_MID)
        tbl_y += 1.78

    columns = s2["columns"]
    rows = s2["rows"]
    highlight_idx = s2.get("highlight_row_index", len(rows) - 1)
    tbl_h = 9.25
    n_rows = 1 + len(rows)
    n_cols = len(columns)

    tbl_shape = slide.shapes.add_table(n_rows, n_cols, Cm(x), Cm(tbl_y), Cm(w), Cm(tbl_h))
    table = tbl_shape.table
    disable_table_style_shading(table)

    # Weighted column widths measured via Arial Bold 20 pt (+0.65-0.77 cm slack each)
    if n_cols == 6:
        col_widths = [7.15, 3.85, 2.90, 3.55, 4.10, 3.95]
    elif n_cols == 5:
        col_widths = [6.8, 4.6, 4.7, 4.7, 4.7]
    else:
        col_widths = [w / n_cols] * n_cols
    scale_w = w / sum(col_widths)
    for c_idx, cw in enumerate(col_widths):
        table.columns[c_idx].width = Cm(cw * scale_w)

    hdr_h = 1.55
    body_h = (tbl_h - hdr_h) / max(1, len(rows))
    table.rows[0].height = Cm(hdr_h)
    for r_idx in range(1, n_rows):
        table.rows[r_idx].height = Cm(body_h)

    # Header row
    for c_idx, col_name in enumerate(columns):
        cell = table.cell(0, c_idx)
        set_cell_fill(cell, C_NAVY)
        set_cell_borders(cell, bottom=("D95D24", 1.8))
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Cm(0.16 if c_idx == 0 else 0.06)
        cell.margin_right = Cm(0.06)
        cell.margin_top = Cm(0.08)
        cell.margin_bottom = Cm(0.08)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
        p.line_spacing = 1.02
        style_run(p.add_run(), col_name, 20.0, C_WHITE, bold=True)

    # Body rows
    for r_idx, row_vals in enumerate(rows):
        is_ours = r_idx == highlight_idx or "sar-vision" in str(row_vals[0]).lower()
        bg = C_ORANGE_TINT if is_ours else (C_WHITE if r_idx % 2 == 0 else C_ICE)
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx + 1, c_idx)
            set_cell_fill(cell, bg)
            top_b = ("D95D24", 1.5) if is_ours else None
            bot_b = ("D95D24", 1.7) if is_ours else ("D6DFEA", 0.75)
            left_b = ("D95D24", 2.0) if (is_ours and c_idx == 0) else None
            set_cell_borders(cell, top=top_b, bottom=bot_b, left=left_b)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Cm(0.16 if c_idx == 0 else 0.04)
            cell.margin_right = Cm(0.04)
            cell.margin_top = Cm(0.05)
            cell.margin_bottom = Cm(0.05)

            txt = str(val).strip()
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            p.line_spacing = 1.02

            if txt == "✓":
                style_run(p.add_run(), txt, 24.0, C_TEAL, bold=True)
            elif txt == "✗":
                style_run(p.add_run(), txt, 24.0, C_CRIMSON, bold=True)
            elif txt in ("~", "?"):
                style_run(p.add_run(), txt, 23.0, C_AMBER_BORDER if txt == "~" else C_TEXT_LIGHT, bold=True)
            else:
                clr = C_ORANGE if (is_ours and c_idx == 0) else (C_NAVY if is_ours else C_TEXT_DARK)
                style_run(p.add_run(), txt, 20.0, clr, bold=is_ours or c_idx == 0)

    # Compact table caption / legend (>= 20 pt)
    tbl_cap = s2.get("table_caption", "")
    cap_y = tbl_y + tbl_h + 0.14
    if tbl_cap:
        tb_tc = add_textbox(slide, x + 0.05, cap_y, w - 0.10, 0.85, anchor=MSO_ANCHOR.MIDDLE)
        ptc = tb_tc.text_frame.paragraphs[0]
        ptc.line_spacing = 1.02
        style_run(ptc.add_run(), tbl_cap, 20.0, C_TEXT_MUTED, italic=True)

    # Tripartite novelty takeaway strip aligned flush to bottom of Col 1 (45.6 cm)
    gap_y = 43.30
    gap_h = GRID_BOT_Y - gap_y
    add_rect(slide, x, gap_y, w, gap_h, fill=C_ORANGE_TINT, rounded=True, radius=0.10)
    add_rect(slide, x, gap_y + 0.28, 0.26, gap_h - 0.56, fill=C_ORANGE, rounded=True, radius=0.4)
    gap_note = s2.get("gap_note", "")
    tb_gap = add_textbox(slide, x + 0.62, gap_y + 0.08, w - 0.96, gap_h - 0.16, anchor=MSO_ANCHOR.MIDDLE)
    pg = tb_gap.text_frame.paragraphs[0]
    pg.line_spacing = 1.08
    if gap_note.lower().startswith("gap:"):
        style_run(pg.add_run(), "Gap: ", 20.5, C_ORANGE, bold=True)
        add_rich_runs(pg, gap_note[4:].strip(), 20.5, C_NAVY)
    else:
        add_rich_runs(pg, gap_note, 20.5, C_NAVY)


def render_middle_column(slide: Any, s3: dict[str, Any], kt: dict[str, Any]) -> None:
    x = COL2_X
    w = COL_W_CM

    # --- 3. METHODS ---
    add_section_bar(slide, x, GRID_TOP_Y, w, s3["heading"])

    steps = s3["steps"]
    top_y = GRID_TOP_Y + 2.40
    card_h = 4.28
    conn_h = 1.05

    for idx, step in enumerate(steps):
        cy = top_y + idx * (card_h + conn_h)
        is_highlight = idx in (1, 2)
        badge_clr = C_ORANGE if is_highlight else C_NAVY

        add_rect(
            slide,
            x,
            cy,
            w,
            card_h,
            fill=C_ORANGE_TINT if idx == 2 else C_ICE,
            border=C_ORANGE if idx == 2 else C_BORDER,
            border_pt=0.9 if idx == 2 else 0.65,
            rounded=True,
            radius=0.09,
        )
        add_rect(slide, x, cy + 0.45, 0.24, card_h - 0.90, fill=badge_clr, rounded=True, radius=0.4)

        # Icon tile on left
        icon_tile_x = x + 0.80
        icon_tile_y = cy + (card_h - 2.95) / 2.0
        add_rect(
            slide,
            icon_tile_x,
            icon_tile_y,
            2.95,
            2.95,
            fill=C_WHITE,
            border=C_BORDER,
            border_pt=0.65,
            rounded=True,
            radius=0.18,
        )
        icon_key = step.get("icon_key", "")
        icon_file = ASSET_MAP.get(icon_key)
        if icon_file and (ASSETS_DIR / icon_file).exists():
            add_image_contain(
                slide,
                ASSETS_DIR / icon_file,
                icon_tile_x + 0.36,
                icon_tile_y + 0.36,
                2.23,
                2.23,
            )

        # Numbered circle badge sitting on top-left corner of the icon tile
        num_shp = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Cm(icon_tile_x - 0.30),
            Cm(icon_tile_y - 0.32),
            Cm(1.18),
            Cm(1.18),
        )
        num_shp.fill.solid()
        num_shp.fill.fore_color.rgb = badge_clr
        num_shp.line.color.rgb = C_WHITE
        num_shp.line.width = Pt(2.0)
        strip_shape_shadow(num_shp)
        ntf = num_shp.text_frame
        ntf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ntf.margin_left = ntf.margin_right = ntf.margin_top = ntf.margin_bottom = Cm(0)
        np = ntf.paragraphs[0]
        np.alignment = PP_ALIGN.CENTER
        style_run(np.add_run(), str(step.get("step_num", idx + 1)), 21.0, C_WHITE, bold=True)

        # Text block inside step card
        tb = add_textbox(slide, x + 4.35, cy + 0.25, w - 4.95, card_h - 0.50, anchor=MSO_ANCHOR.MIDDLE)
        tf = tb.text_frame
        pt = tf.paragraphs[0]
        pt.line_spacing = 1.06
        pt.space_after = Pt(5)
        style_run(pt.add_run(), step["title"], 26.0, C_NAVY, bold=True)

        pd = tf.add_paragraph()
        pd.line_spacing = 1.12
        add_rich_runs(pd, step["detail"], 24.0, C_TEXT_MID)

        # Downward chevron arrow between cards
        if idx < len(steps) - 1:
            ay = cy + card_h + (conn_h - 0.62) / 2.0
            arr = slide.shapes.add_shape(
                MSO_SHAPE.DOWN_ARROW,
                Cm(x + w / 2.0 - 0.60),
                Cm(ay),
                Cm(1.20),
                Cm(0.62),
            )
            arr.fill.solid()
            arr.fill.fore_color.rgb = C_ORANGE if idx == 1 else C_NAVY
            arr.line.fill.background()
            strip_shape_shadow(arr)

    # --- KEY TAKEAWAYS ---
    kt_y = 35.30
    add_section_bar(slide, x, kt_y, w, kt["heading"])

    items = kt["items"]
    row_top = kt_y + 2.30
    row_h = 2.40
    row_gap = 0.40

    for idx, item in enumerate(items):
        ry = row_top + idx * (row_h + row_gap)
        add_rect(slide, x, ry, w, row_h, fill=C_ICE, border=C_BORDER, border_pt=0.6, rounded=True, radius=0.14)

        circle = slide.shapes.add_shape(MSO_SHAPE.OVAL, Cm(x + 0.55), Cm(ry + 0.34), Cm(1.72), Cm(1.72))
        circle.fill.solid()
        circle.fill.fore_color.rgb = C_WHITE
        circle.line.color.rgb = C_ORANGE if idx == 1 else C_NAVY
        circle.line.width = Pt(1.5)
        strip_shape_shadow(circle)

        icon_file = ASSET_MAP.get(item.get("icon_key", ""))
        if icon_file and (ASSETS_DIR / icon_file).exists():
            add_image_contain(slide, ASSETS_DIR / icon_file, x + 0.85, ry + 0.64, 1.12, 1.12)

        tb = add_textbox(slide, x + 2.75, ry + 0.12, w - 3.30, row_h - 0.24, anchor=MSO_ANCHOR.MIDDLE)
        p = tb.text_frame.paragraphs[0]
        p.line_spacing = 1.10
        style_run(p.add_run(), item["text"], 24.0, C_NAVY, bold=True)


def render_right_column(slide: Any, s4: dict[str, Any]) -> None:
    x = COL3_X
    w = COL_W_CM

    # --- 4. RESULTS SO FAR ---
    add_section_bar(slide, x, GRID_TOP_Y, w, s4["heading"])

    # Status pill clearly labeling mock prototype data
    pill_y = GRID_TOP_Y + 2.25
    pill_h = 1.25
    pill = add_rect(
        slide,
        x,
        pill_y,
        w,
        pill_h,
        fill=C_AMBER_BG,
        border=C_AMBER_BORDER,
        border_pt=1.0,
        rounded=True,
        radius=0.30,
    )
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ptf.margin_left = ptf.margin_right = Cm(0.25)
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    style_run(pp.add_run(), s4.get("status_pill", "PROTOTYPE DATA — PENDING HERIDAL RUN"), 20.0, C_AMBER_TEXT, bold=True)

    # 3 Hero KPI cards (NZ poster inspired)
    kpis = s4["kpi_cards"]
    kpi_y = 15.16
    kpi_h = 4.78
    kpi_gap = 0.65
    kpi_w = (w - 2 * kpi_gap) / 3.0
    accent_colors = [C_ORANGE, C_NAVY, C_TEAL]

    for idx, kpi in enumerate(kpis[:3]):
        kx = x + idx * (kpi_w + kpi_gap)
        bg = C_ORANGE_TINT if idx == 0 else C_ICE
        accent = accent_colors[idx % len(accent_colors)]
        add_rect(slide, kx, kpi_y, kpi_w, kpi_h, fill=bg, border=C_BORDER, border_pt=0.7, rounded=True, radius=0.09)
        add_rect(slide, kx + 0.35, kpi_y, kpi_w - 0.70, 0.22, fill=accent, rounded=True, radius=0.4)

        tb_val = add_textbox(slide, kx + 0.10, kpi_y + 0.36, kpi_w - 0.20, 1.98, anchor=MSO_ANCHOR.MIDDLE)
        pv = tb_val.text_frame.paragraphs[0]
        pv.alignment = PP_ALIGN.CENTER
        style_run(pv.add_run(), kpi["value"], 44.0, accent, bold=True)

        tb_lbl = add_textbox(slide, kx + 0.10, kpi_y + 2.30, kpi_w - 0.20, 1.48, anchor=MSO_ANCHOR.MIDDLE)
        pl = tb_lbl.text_frame.paragraphs[0]
        pl.alignment = PP_ALIGN.CENTER
        pl.line_spacing = 1.03
        style_run(pl.add_run(), kpi["label"], 20.0, C_TEXT_DARK, bold=True)

        kpi_sub = kpi.get("note", "")
        if kpi_sub:
            tb_kn = add_textbox(slide, kx + 0.08, kpi_y + 3.80, kpi_w - 0.16, 0.80, anchor=MSO_ANCHOR.MIDDLE)
            pkn = tb_kn.text_frame.paragraphs[0]
            pkn.alignment = PP_ALIGN.CENTER
            style_run(pkn.add_run(), kpi_sub, 20.0, C_TEXT_MUTED, bold=False)

    # Subtle prototype footnote right below KPI cards (>= 0.30 cm above Figure 1)
    kpi_note = s4.get("footnote") or s4.get("kpi_footnote", "*Illustrative prototype data pending HERIDAL benchmark run.")
    tb_fn = add_textbox(slide, x, 19.96, w, 0.48, anchor=MSO_ANCHOR.MIDDLE)
    pfn = tb_fn.text_frame.paragraphs[0]
    pfn.alignment = PP_ALIGN.RIGHT
    style_run(pfn.add_run(), kpi_note, 13.5, C_TEXT_LIGHT, italic=True)

    # Figure 1 grouped bar chart — full column width, clean borderless white canvas
    f1_y = 20.78
    f1_h = 11.02
    fig1_path = ASSETS_DIR / ASSET_MAP["fig1"]
    if fig1_path.exists():
        add_image_contain(slide, fig1_path, x + 0.08, f1_y, w - 0.16, f1_h)

    tb_c1 = add_textbox(slide, x, f1_y + f1_h + 0.06, w, 1.48, anchor=MSO_ANCHOR.TOP)
    pc1 = tb_c1.text_frame.paragraphs[0]
    pc1.line_spacing = 1.05
    add_rich_runs(pc1, s4["fig1_caption"], 20.0, C_TEXT_MID)

    # Figure 2 side-by-side SAHI comparison mockup — full column width flush above caption
    f2_y = 33.58
    f2_h = 10.48
    fig2_path = ASSETS_DIR / ASSET_MAP["fig2"]
    if fig2_path.exists():
        add_image_contain(slide, fig2_path, x + 0.08, f2_y, w - 0.16, f2_h)

    tb_c2 = add_textbox(slide, x, f2_y + f2_h + 0.06, w, 1.48, anchor=MSO_ANCHOR.TOP)
    pc2 = tb_c2.text_frame.paragraphs[0]
    pc2.line_spacing = 1.05
    add_rich_runs(pc2, s4["fig2_caption"], 20.0, C_TEXT_MID)


def render_bottom_ribbon(slide: Any, s5: dict[str, Any], s6: dict[str, Any], qr_block: dict[str, Any]) -> None:
    # Subtle full-width separator between main grid and bottom ribbon
    add_rect(slide, MARGIN_CM, 46.25, SLIDE_W_CM - 2 * MARGIN_CM, 0.06, fill=C_BORDER)

    # --- 5. WHERE NEXT? (w = 40.6 cm) ---
    x5 = MARGIN_CM
    w5 = 40.6
    add_section_bar(slide, x5, RIBBON_TOP_Y, w5, s5["heading"])

    card5_y = RIBBON_TOP_Y + 2.25
    card5_h = RIBBON_BOT_Y - card5_y
    add_rect(slide, x5, card5_y, w5, card5_h, fill=C_ICE, border=C_BORDER, border_pt=0.6, rounded=True, radius=0.05)

    milestones = s5["milestones"]
    n_ms = len(milestones)
    inner_l = x5 + 0.80
    inner_w = w5 - 1.60
    node_y = card5_y + 1.15
    node_d = 1.24
    centers = [inner_l + (i + 0.5) * (inner_w / n_ms) for i in range(n_ms)]

    # Connector track
    for i in range(n_ms - 1):
        seg_clr = C_ORANGE if i == 0 else C_NAVY
        add_rect(slide, centers[i], node_y - 0.10, centers[i + 1] - centers[i], 0.20, fill=seg_clr)

    slot_w = inner_w / n_ms - 0.30
    for i, ms in enumerate(milestones):
        cx = centers[i]
        node_clr = C_ORANGE if i == 0 else (C_TEAL if i == n_ms - 1 else C_NAVY)
        node = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Cm(cx - node_d / 2.0),
            Cm(node_y - node_d / 2.0),
            Cm(node_d),
            Cm(node_d),
        )
        node.fill.solid()
        node.fill.fore_color.rgb = node_clr
        node.line.color.rgb = C_WHITE
        node.line.width = Pt(2.2)
        strip_shape_shadow(node)
        ntf = node.text_frame
        ntf.vertical_anchor = MSO_ANCHOR.MIDDLE
        ntf.margin_left = ntf.margin_right = ntf.margin_top = ntf.margin_bottom = Cm(0)
        np = ntf.paragraphs[0]
        np.alignment = PP_ALIGN.CENTER
        style_run(np.add_run(), str(i + 1), 20.0, C_WHITE, bold=True)

        # Period label (20 pt Bold)
        tb_d = add_textbox(slide, cx - slot_w / 2.0, node_y + 0.78, slot_w, 0.90, anchor=MSO_ANCHOR.MIDDLE)
        pd = tb_d.text_frame.paragraphs[0]
        pd.alignment = PP_ALIGN.CENTER
        style_run(pd.add_run(), ms["period"], 20.0, node_clr, bold=True)

        # Milestone title + detail (20 pt)
        tb_t = add_textbox(slide, cx - slot_w / 2.0, node_y + 1.68, slot_w, 4.95, anchor=MSO_ANCHOR.TOP)
        tf_t = tb_t.text_frame
        ms_title = ms.get("title", "")
        if ms_title:
            pt0 = tf_t.paragraphs[0]
            pt0.alignment = PP_ALIGN.CENTER
            pt0.space_after = Pt(4)
            style_run(pt0.add_run(), ms_title, 21.0, C_NAVY, bold=True)
            pt = tf_t.add_paragraph()
        else:
            pt = tf_t.paragraphs[0]
        pt.alignment = PP_ALIGN.CENTER
        pt.line_spacing = 1.09
        add_rich_runs(pt, ms["detail"], 20.0, C_TEXT_DARK)

    # --- 6. REFERENCES (w = 28.8 cm) ---
    x6 = x5 + w5 + 1.8
    w6 = 28.8
    add_section_bar(slide, x6, RIBBON_TOP_Y, w6, s6["heading"])

    card6_y = RIBBON_TOP_Y + 2.25
    card6_h = RIBBON_BOT_Y - card6_y
    add_rect(slide, x6, card6_y, w6, card6_h, fill=C_ICE, border=C_BORDER, border_pt=0.6, rounded=True, radius=0.05)

    refs = s6.get("items") or s6.get("references", [])
    tb_ref = add_textbox(slide, x6 + 0.55, card6_y + 0.30, w6 - 1.10, 5.70, anchor=MSO_ANCHOR.TOP)
    tf_ref = tb_ref.text_frame
    for idx, ref_txt in enumerate(refs):
        p = tf_ref.paragraphs[0] if idx == 0 else tf_ref.add_paragraph()
        p.line_spacing = 1.06
        p.space_after = Pt(3.5 if idx < len(refs) - 1 else 0)
        add_harvard_runs(p, ref_txt, 12.8, C_TEXT_MID)

    # Subtle divider + AIAS Level 2 declaration
    div_y = card6_y + 6.20
    add_rect(slide, x6 + 0.55, div_y, w6 - 1.10, 0.04, fill=C_BORDER)
    tb_ai = add_textbox(slide, x6 + 0.55, div_y + 0.14, w6 - 1.10, card6_y + card6_h - div_y - 0.28, anchor=MSO_ANCHOR.MIDDLE)
    pai = tb_ai.text_frame.paragraphs[0]
    pai.line_spacing = 1.08
    add_rich_runs(pai, s6["genai_declaration"], 12.5, C_TEXT_MUTED, base_italic=True)

    # --- QR CODE CARD (aligned flush to x = 82.1 cm) ---
    xq = x6 + w6 + 1.4
    wq = (SLIDE_W_CM - MARGIN_CM) - xq
    add_rect(slide, xq, RIBBON_TOP_Y, wq, RIBBON_H_CM, fill=C_WHITE, border=C_BORDER, border_pt=1.0, rounded=True, radius=0.08)
    add_rect(slide, xq + 0.30, RIBBON_TOP_Y, wq - 0.60, 0.28, fill=C_NAVY, rounded=True, radius=0.4)

    qr_path = ASSETS_DIR / ASSET_MAP["qr"]
    if qr_path.exists():
        add_image_contain(slide, qr_path, xq + 0.55, RIBBON_TOP_Y + 0.72, wq - 1.10, 6.40)

    tb_ql = add_textbox(slide, xq + 0.28, RIBBON_TOP_Y + 7.28, wq - 0.56, 1.50, anchor=MSO_ANCHOR.MIDDLE)
    pql = tb_ql.text_frame.paragraphs[0]
    pql.alignment = PP_ALIGN.CENTER
    pql.line_spacing = 1.08
    style_run(pql.add_run(), qr_block.get("label", "SCAN FOR REPO & DEMO"), 15.0, C_NAVY, bold=True)

    sublabel = qr_block.get("sublabel", "")
    if sublabel:
        tb_qs = add_textbox(slide, xq + 0.16, RIBBON_TOP_Y + 8.80, wq - 0.32, 1.32, anchor=MSO_ANCHOR.TOP)
        pqs = tb_qs.text_frame.paragraphs[0]
        pqs.alignment = PP_ALIGN.CENTER
        pqs.line_spacing = 1.06
        style_run(pqs.add_run(), sublabel, 11.5, C_TEXT_LIGHT)


def audit_pptx(pptx_path: Path) -> None:
    """Print slide dimensions and font-size audit for all runs."""
    prs = Presentation(str(pptx_path))
    w_cm = prs.slide_width / 360000.0
    h_cm = prs.slide_height / 360000.0
    print(f"[AUDIT] Slides: {len(prs.slides)} | Size: {w_cm:.2f} x {h_cm:.2f} cm")

    buckets: list[tuple[float, str]] = []
    for slide in prs.slides:
        for shp in slide.shapes:
            if shp.has_text_frame:
                for p in shp.text_frame.paragraphs:
                    for r in p.runs:
                        if r.text.strip():
                            sz = r.font.size.pt if r.font.size else -1.0
                            buckets.append((sz, r.text.strip()[:48]))
            if shp.has_table:
                for row in shp.table.rows:
                    for cell in row.cells:
                        for p in cell.text_frame.paragraphs:
                            for r in p.runs:
                                if r.text.strip():
                                    sz = r.font.size.pt if r.font.size else -1.0
                                    buckets.append((sz, f"[TBL] {r.text.strip()[:42]}"))

    counts: dict[float, int] = {}
    for sz, _ in buckets:
        counts[sz] = counts.get(sz, 0) + 1
    print("[AUDIT] Font size distribution (pt: run count):")
    for sz in sorted(counts):
        print(f"   {sz:5.1f} pt -> {counts[sz]} runs")

    small = [(sz, txt) for sz, txt in buckets if 0 < sz < 20.0]
    if small:
        print("[AUDIT] Runs < 20 pt (verify only References / AIAS / footer / QR sublabel):")
        for sz, txt in small:
            print(f"   {sz:4.1f} pt: {txt}")


def export_pdf_powerpoint(pptx_path: Path, pdf_path: Path) -> bool:
    """Export .pptx to PDF via native Windows PowerPoint COM automation."""
    ps_script = f"""
$ErrorActionPreference = 'Stop'
$pptx = '{pptx_path}'
$pdf  = '{pdf_path}'
$app = New-Object -ComObject PowerPoint.Application
try {{
    # Open(FileName, ReadOnly, Untitled, WithWindow)
    $pres = $app.Presentations.Open($pptx, [Microsoft.Office.Core.MsoTriState]::msoTrue, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    try {{
        # ppSaveAsPDF = 32
        $pres.SaveAs($pdf, 32)
    }} finally {{
        $pres.Close()
    }}
}} finally {{
    $app.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($app) | Out-Null
}}
"""
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True,
            timeout=90,
        )
        if res.returncode == 0 and pdf_path.exists() and pdf_path.stat().st_size > 1024:
            print("[EXPORT] PDF exported via native Microsoft PowerPoint COM.")
            return True
        print(f"[EXPORT] PowerPoint COM failed (rc={res.returncode}): {res.stderr.strip()}")
        return False
    except Exception as exc:
        print(f"[EXPORT] PowerPoint COM unavailable: {exc}")
        return False


def export_pdf_libreoffice(pptx_path: Path, pdf_path: Path) -> bool:
    soffice_candidates = [
        Path("C:/Program Files/LibreOffice/program/soffice.exe"),
        Path("soffice"),
    ]
    for cand in soffice_candidates:
        if cand.name == "soffice" or cand.exists():
            res = subprocess.run(
                [str(cand), "--headless", "--convert-to", "pdf", "--outdir", str(pdf_path.parent), str(pptx_path)],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if res.returncode == 0 and pdf_path.exists():
                print("[EXPORT] PDF exported via LibreOffice headless.")
                return True
    return False


def render_png_preview(pdf_path: Path, png_path: Path, target_width_px: int = 2400) -> tuple[int, int]:
    doc = pymupdf.open(str(pdf_path))
    page = doc[0]
    scale = target_width_px / page.rect.width
    mat = pymupdf.Matrix(scale, scale)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    pix.save(str(png_path))
    dims = (pix.width, pix.height)
    doc.close()
    print(f"[EXPORT] PNG preview rendered: {png_path} ({dims[0]} x {dims[1]} px)")
    return dims


def build_poster() -> None:
    if not COPY_PATH.exists():
        sys.exit(f"Missing copy file: {COPY_PATH}")
    copy_data = json.loads(COPY_PATH.read_text(encoding="utf-8"))

    prs = Presentation()
    prs.slide_width = Cm(SLIDE_W_CM)
    prs.slide_height = Cm(SLIDE_H_CM)
    prs.core_properties.title = "SAR-VISION A1 Poster Prototype"
    prs.core_properties.author = "Santiago Castro Salt"
    prs.core_properties.subject = "U19964 Final Dissertation - Assessment 1 Poster"

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_WHITE

    render_header(slide, copy_data["header"])
    render_left_column(slide, copy_data["section_1_problem"], copy_data["section_2_prior_work"])
    render_middle_column(slide, copy_data["section_3_methods"], copy_data["key_takeaways"])
    render_right_column(slide, copy_data["section_4_results"])
    render_bottom_ribbon(
        slide,
        copy_data["section_5_where_next"],
        copy_data["section_6_references"],
        copy_data.get("qr_block", {}),
    )

    prs.save(str(OUT_PPTX))
    print(f"[BUILD] Saved PPTX: {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024:.1f} KB)")

    audit_pptx(OUT_PPTX)

    if OUT_PDF.exists():
        OUT_PDF.unlink()
    exported = export_pdf_powerpoint(OUT_PPTX, OUT_PDF) or export_pdf_libreoffice(OUT_PPTX, OUT_PDF)
    if not exported:
        sys.exit("[EXPORT] Failed to export PDF via PowerPoint COM and LibreOffice.")

    render_png_preview(OUT_PDF, OUT_PNG, target_width_px=2400)


if __name__ == "__main__":
    build_poster()
