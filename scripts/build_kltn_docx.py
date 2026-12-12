"""Build UIT-compliant KLTN per-chapter and merged Word documents.

Generates:
  1. High-resolution Vietnamese diagrams & charts under docs/ban-thao-kltn/assets/figures/
  2. Standalone per-chapter .docx files under docs/ban-thao-kltn/tung-chuong/
  3. Merged docs/ban-thao-kltn/Bao_Cao_KLTN_23520649_23521307_Draft.docx
  4. Detailed midterm & advisor briefing docs under docs/tien-do-gk/

Does NOT modify any original templates, sample data, or Ground Truth files.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch

import docx
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parent.parent
DRAFT_DIR = ROOT / "docs" / "ban-thao-kltn"
CHAPTERS_DIR = DRAFT_DIR / "tung-chuong"
GK_DIR = ROOT / "docs" / "tien-do-gk"
FIG_DIR = DRAFT_DIR / "assets" / "figures"

THESIS_DOCX = DRAFT_DIR / "Bao_Cao_KLTN_23520649_23521307_Draft.docx"
MIDTERM_DOCX = GK_DIR / "Bao_Cao_Tien_Do_Giua_Ky_Chi_Tiet_23520649_23521307.docx"
BRIEFING_DOCX = GK_DIR / "Tai_Lieu_Thong_Nhat_Muc_Tieu_Bao_Cao_Thay.docx"

OFFICIAL_VI_TITLE = (
    "Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn"
)
OFFICIAL_EN_TITLE = (
    "Design and evaluation of a multi-source sales data integration and data quality management system"
)

TL_TO_IEEE = {
    "TL8": "[1]",
    "TL18": "[4]",
    "TL12": "[5]",
    "TL11": "[6]",
    "TL13": "[7]",
    "TL7": "[8]",
    "TL14": "[9]",
    "TL15": "[10]",
    "TL16": "[11]",
    "TL5": "[12]",
    "TL17": "[13]",
    "TL1": "[14]",
    "TL6": "[15]",
    "TL9": "[16]",
}

plt.rcParams["font.family"] = ["Times New Roman", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


# ---------------------------------------------------------------------------
# XML & Formatting Helpers for python-docx
# ---------------------------------------------------------------------------

def set_run_font(
    run,
    font_name: str = "Times New Roman",
    size_pt: float = 13,
    bold: bool | None = None,
    italic: bool | None = None,
    color_rgb: RGBColor | None = RGBColor(0, 0, 0),
):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color_rgb is not None:
        run.font.color.rgb = color_rgb
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), font_name)


def configure_style_fonts(style, font_name: str, size_pt: float, bold: bool = False):
    style.font.name = font_name
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    rPr = style._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), font_name)


def enable_update_fields_on_open(doc: docx.Document):
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        el = OxmlElement("w:updateFields")
        el.set(qn("w:val"), "true")
        settings.append(el)


def add_field(paragraph, field_text: str, size_pt: float = 13, italic: bool = False):
    run_begin = paragraph.add_run()
    set_run_font(run_begin, size_pt=size_pt, italic=italic)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    run_begin._r.append(fldChar1)

    run_instr = paragraph.add_run()
    set_run_font(run_instr, size_pt=size_pt, italic=italic)
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> %s </w:instrText>' % (nsdecls("w"), field_text))
    run_instr._r.append(instrText)

    run_sep = paragraph.add_run()
    set_run_font(run_sep, size_pt=size_pt, italic=italic)
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    run_sep._r.append(fldChar2)

    run_val = paragraph.add_run(" ")
    set_run_font(run_val, size_pt=size_pt, italic=italic)

    run_end = paragraph.add_run()
    set_run_font(run_end, size_pt=size_pt, italic=italic)
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run_end._r.append(fldChar3)


def set_section_page_setup(
    section,
    top_cm: float,
    bottom_cm: float,
    left_cm: float,
    right_cm: float,
    page_number_start: int | None = None,
):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(top_cm)
    section.bottom_margin = Cm(bottom_cm)
    section.left_margin = Cm(left_cm)
    section.right_margin = Cm(right_cm)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.5)

    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False

    for p in list(section.footer.paragraphs):
        p.text = ""

    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)

    if page_number_start is not None:
        pgNumType = OxmlElement("w:pgNumType")
        pgNumType.set(qn("w:start"), str(page_number_start))
        pgNumType.set(qn("w:fmt"), "decimal")
        sectPr.append(pgNumType)

        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_field(p, "PAGE", size_pt=12)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color: str = "BFBFBF", sz: int = 4, val: str = "single"):
    tblPr = table._tbl.tblPr
    for existing in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(existing)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:cantSplit")) is None:
        trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    if trPr.find(qn("w:tblHeader")) is None:
        trPr.append(OxmlElement("w:tblHeader"))


def set_row_min_height(row, height_cm: float):
    trPr = row._tr.get_or_add_trPr()
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), str(int(height_cm * 567)))
    trHeight.set(qn("w:hRule"), "atLeast")
    trPr.append(trHeight)


def set_paragraph_callout_border(paragraph, accent_hex: str = "2F5496", fill_hex: str = "F2F6FC"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = parse_xml(
        f'<w:pBdr {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="18" w:space="10" w:color="{accent_hex}"/>'
        f"</w:pBdr>"
    )
    pPr.append(pBdr)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    pPr.append(shd)


# ---------------------------------------------------------------------------
# Clean Math / HTML / Markdown Text Normalization
# ---------------------------------------------------------------------------

def _replace_balanced_cmd(text: str, cmd: str, formatter) -> str:
    pattern = "\\" + cmd + "{"
    out = []
    idx = 0
    while True:
        pos = text.find(pattern, idx)
        if pos == -1:
            out.append(text[idx:])
            break
        out.append(text[idx:pos])
        cursor = pos + len(pattern)
        depth = 1
        while cursor < len(text) and depth > 0:
            if text[cursor] == "{":
                depth += 1
            elif text[cursor] == "}":
                depth -= 1
            cursor += 1
        inner = text[pos + len(pattern) : cursor - 1]
        out.append(formatter(inner))
        idx = cursor
    return "".join(out)


def _replace_frac(text: str) -> str:
    pattern = "\\frac{"
    while pattern in text:
        pos = text.find(pattern)
        c1 = pos + len(pattern)
        d = 1
        while c1 < len(text) and d > 0:
            if text[c1] == "{":
                d += 1
            elif text[c1] == "}":
                d -= 1
            c1 += 1
        num = text[pos + len(pattern) : c1 - 1].strip()
        if c1 < len(text) and text[c1] == "{":
            c2 = c1 + 1
            d = 1
            while c2 < len(text) and d > 0:
                if text[c2] == "{":
                    d += 1
                elif text[c2] == "}":
                    d -= 1
                c2 += 1
            den = text[c1 + 1 : c2 - 1].strip()
            end_pos = c2
        else:
            den = ""
            end_pos = c1
        num_clean = f"({num})" if (" " in num or "+" in num or "-" in num or "−" in num) else num
        den_clean = f"({den})" if (" " in den or "+" in den or "-" in den or "−" in den) else den
        rep = f"{num_clean} / {den_clean}" if den_clean else num_clean
        text = text[:pos] + rep + text[end_pos:]
    return text


def _latex_to_unicode(expr: str) -> str:
    s = expr.strip()
    # 1) \sum_{a}^{b} -> ∑(a … b); \sum_{a} -> ∑(a)
    s = re.sub(r"\\sum_\{([^{}]*)\}\^\{([^{}]*)\}", lambda m: f" ∑({m.group(1)} … {m.group(2)})", s)
    s = re.sub(r"\\sum_\{([^{}]*)\}", lambda m: f" ∑({m.group(1)})", s)
    # 2) Whole-word commands first, while \text{...} is still wrapped, so that e.g. \neg\text{x}
    #    is converted before the wrapper is removed (\le never eats \left, \in never eats \infty).
    word_cmds = [
        ("leftrightarrow", "↔"), ("rightarrow", "→"), ("approx", "≈"), ("times", "×"),
        ("notin", "∉"), ("neq", "≠"), ("cdot", "·"), ("varnothing", "∅"), ("emptyset", "∅"),
        ("land", "∧"), ("neg", "¬ "), ("mid", "|"), ("kappa", "κ"), ("delta", "δ"), ("Delta", "Δ"),
        ("dots", "…"), ("ldots", "…"), ("max", "max"), ("min", "min"), ("sum", "∑"),
        ("ge", "≥"), ("le", "≤"), ("in", "∈"), ("quad", " "), ("qquad", " "),
        ("left", ""), ("right", ""),
    ]
    for name, rep in word_cmds:
        s = re.sub(r"\\" + name + r"(?![A-Za-z])", rep, s)
    # 3) Unwrap font/style wrappers (nested up to 3 levels), keeping their content.
    for cmd in ("text", "mathbb", "mathcal", "mathrm", "operatorname"):
        for _ in range(3):
            s = _replace_balanced_cmd(s, cmd, lambda inner: inner)
    s = _replace_frac(s)
    s = s.replace("\\hat{y}", "ŷ").replace("y^*", "y*")
    for old, new in (("\\_", "_"), ("\\%", "%"), ("\\{", "{"), ("\\}", "}"), ("\\,", " "), ("\\;", " ")):
        s = s.replace(old, new)
    # Remaining sub/superscripts: _{abc} -> _abc ; ^{abc} -> ^abc
    s = re.sub(r"_\{([^{}]+)\}", r"_\1", s)
    s = re.sub(r"\^\{([^{}]+)\}", r"^\1", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def clean_markdown_text(text: str, keep_external_urls: bool = False) -> str:
    s = text.replace("⚠️", "Lưu ý quan trọng:")
    s = s.replace("<br/>", "\n").replace("<br>", "\n")

    # Convert HTML bullet lists inside markdown table cells cleanly
    if "<ul>" in s or "<li>" in s:
        s = s.replace("<ul>", "").replace("</ul>", "")
        s = s.replace("</li><li>", "\n• ").replace("<li>", "\n• ").replace("</li>", "")
        s = re.sub(r"^\n+", "", s)
        s = re.sub(r":\s*\n•", ":\n•", s)

    # Map TL links `[TLx](...)` to IEEE brackets `[N]`
    def _tl_link_sub(match):
        label = match.group(1).strip()
        if label in TL_TO_IEEE:
            return TL_TO_IEEE[label]
        return label

    s = re.sub(r"\[(TL\d+)\]\([^)]+\)", _tl_link_sub, s)
    s = re.sub(r"\[?(TL\d+)\]?", lambda m: TL_TO_IEEE.get(m.group(1), m.group(0)), s)

    # Convert markdown links
    def _md_link_sub(match):
        label, target = match.group(1), match.group(2)
        if keep_external_urls and target.startswith("http"):
            return f"{label} ({target})"
        return label

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", _md_link_sub, s)

    # Convert inline LaTeX `$...$`
    # Convert display LaTeX `$$...$$` first (so no stray `$` is left), then inline `$...$`
    s = re.sub(r"\$\$([^\n]+?)\$\$", lambda m: _latex_to_unicode(m.group(1)), s)
    s = re.sub(r"\$([^$\n]+)\$", lambda m: _latex_to_unicode(m.group(1)), s)

    # Clean leftover `../../` path prefixes if any
    s = re.sub(r"(?:\.\./)+", "", s)
    return s


def add_formatted_runs(
    paragraph,
    text: str,
    size_pt: float = 13,
    base_bold: bool = False,
    base_italic: bool = False,
    keep_external_urls: bool = False,
):
    cleaned = clean_markdown_text(text, keep_external_urls=keep_external_urls)
    token_re = re.compile(r"(\*\*\*[^*\n]+\*\*\*|\*\*[^*\n]+\*\*|\*[^*\n]+\*|`[^`\n]+`)")
    lines = cleaned.split("\n")
    for li, line in enumerate(lines):
        if li > 0:
            paragraph.add_run().add_break()
        pos = 0
        for m in token_re.finditer(line):
            if m.start() > pos:
                r = paragraph.add_run(line[pos : m.start()])
                set_run_font(r, "Times New Roman", size_pt, bold=base_bold, italic=base_italic)
            tok = m.group(0)
            if tok.startswith("***") and tok.endswith("***"):
                r = paragraph.add_run(tok[3:-3])
                set_run_font(r, "Times New Roman", size_pt, bold=True, italic=True)
            elif tok.startswith("**") and tok.endswith("**"):
                inner = tok[2:-2]
                # Allow nested backticks inside bold like **`FR1`**
                inner_clean = inner.replace("`", "")
                r = paragraph.add_run(inner_clean)
                set_run_font(r, "Times New Roman", size_pt, bold=True, italic=base_italic)
            elif tok.startswith("*") and tok.endswith("*"):
                r = paragraph.add_run(tok[1:-1])
                set_run_font(r, "Times New Roman", size_pt, bold=base_bold, italic=True)
            elif tok.startswith("`") and tok.endswith("`"):
                r = paragraph.add_run(tok[1:-1])
                set_run_font(
                    r,
                    "Times New Roman",
                    size_pt,
                    bold=base_bold,
                    italic=base_italic,
                    color_rgb=RGBColor(0, 0, 0),
                )
            pos = m.end()
        if pos < len(line):
            r = paragraph.add_run(line[pos:])
            set_run_font(r, "Times New Roman", size_pt, bold=base_bold, italic=base_italic)


# ---------------------------------------------------------------------------
# High-Resolution Vietnamese Figures (300 DPI)
# ---------------------------------------------------------------------------

def _draw_box(ax, x, y, w, h, title="", body="", fc="#FFFFFF", ec="#2F5496", lw=1.6, title_size=10, body_size=8.8, radius=0.015):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.008,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=2,
    )
    ax.add_patch(box)
    if title and body:
        ax.text(x + w / 2, y + h * 0.70, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color="#1A1A1A", zorder=3)
        ax.text(x + w / 2, y + h * 0.30, body, ha="center", va="center", fontsize=body_size, color="#2C2C2C", zorder=3)
    elif title:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color="#1A1A1A", zorder=3)
    elif body:
        ax.text(x + w / 2, y + h / 2, body, ha="center", va="center", fontsize=body_size, color="#1A1A1A", zorder=3)


def _draw_arrow(ax, x1, y1, x2, y2, label="", lx=None, ly=None, style="->", ls="-", color="#2F5496", lw=1.5, fontsize=8.5):
    arr = FancyArrowPatch(
        (x1, y1),
        (x2, y2),
        arrowstyle=style,
        linestyle=ls,
        linewidth=lw,
        color=color,
        mutation_scale=13,
        zorder=4,
    )
    ax.add_patch(arr)
    if label:
        tx = lx if lx is not None else (x1 + x2) / 2
        ty = ly if ly is not None else (y1 + y2) / 2 + 0.015
        ax.text(
            tx,
            ty,
            label,
            ha="center",
            va="center",
            fontsize=fontsize,
            color="#111111",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.88),
            zorder=5,
        )


def generate_fig_4_1_use_case(out_path: Path):
    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # System boundary
    boundary = FancyBboxPatch(
        (0.28, 0.06),
        0.69,
        0.88,
        boxstyle="round,pad=0.01,rounding_size=0.02",
        facecolor="#F8FAFD",
        edgecolor="#2F5496",
        linewidth=1.8,
        zorder=1,
    )
    ax.add_patch(boundary)
    ax.text(
        0.625,
        0.90,
        "Hệ thống Tích hợp & Kiểm soát Chất lượng Dữ liệu Bán hàng Đa nguồn",
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color="#1F3864",
    )

    # Stick-figure Actor
    ax.add_patch(Circle((0.12, 0.62), 0.036, facecolor="#FFFFFF", edgecolor="#1F3864", linewidth=2, zorder=3))
    ax.plot([0.12, 0.12], [0.584, 0.44], color="#1F3864", lw=2, zorder=3)
    ax.plot([0.075, 0.165], [0.535, 0.535], color="#1F3864", lw=2, zorder=3)
    ax.plot([0.12, 0.082], [0.44, 0.34], color="#1F3864", lw=2, zorder=3)
    ax.plot([0.12, 0.158], [0.44, 0.34], color="#1F3864", lw=2, zorder=3)
    ax.text(0.12, 0.27, "Người dùng /\nChuyên viên đối soát", ha="center", va="center", fontsize=10.5, fontweight="bold", color="#1A1A1A")

    use_cases = [
        (0.63, 0.77, 0.56, 0.115, "FR1: Nạp tối đa 10 tệp đơn hàng, Danh mục và Crosswalk"),
        (0.63, 0.61, 0.56, 0.115, "FR2: Xem/chỉnh ánh xạ cột & chọn gói cấu hình ngưỡng"),
        (0.63, 0.45, 0.56, 0.115, "FR3-FR4: Chạy Pipeline đối chiếu & kiểm soát chất lượng"),
        (0.63, 0.29, 0.56, 0.115, "FR5: Duyệt HITL (Chấp thuận / Từ chối / Đổi quyết định)"),
        (0.63, 0.13, 0.56, 0.115, "FR6-FR8: Xem báo cáo RQ1-RQ3, tồn kho & xuất CSV/Excel"),
    ]
    for cx, cy, ew, eh, label in use_cases:
        ell = Ellipse((cx, cy), ew, eh, facecolor="#FFFFFF", edgecolor="#2F5496", linewidth=1.6, zorder=2)
        ax.add_patch(ell)
        ax.text(cx, cy, label, ha="center", va="center", fontsize=9.8, fontweight="bold", color="#1A1A1A", zorder=3)
        _draw_arrow(ax, 0.175, 0.50, cx - ew / 2 - 0.008, cy, style="-|>", color="#2F5496", lw=1.4)

    fig.tight_layout(pad=0.3)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_fig_4_2_architecture(out_path: Path):
    fig, ax = plt.subplots(figsize=(11.2, 6.8), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Layer 1: UI
    ax.add_patch(FancyBboxPatch((0.03, 0.71), 0.94, 0.26, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor="#EEF4FC", edgecolor="#2F5496", lw=1.6, zorder=1))
    ax.text(0.05, 0.945, "Tầng Trình Bày (src/components/ & src/App.jsx)", ha="left", va="center", fontsize=11, fontweight="bold", color="#1F3864")
    _draw_box(ax, 0.05, 0.735, 0.28, 0.165, "Tải lên & Cấu hình", "OrdersDropzone (≤10) · CatalogDropzone\nCrosswalk · PresetSelector · HelpTip", fc="#FFFFFF")
    _draw_box(ax, 0.36, 0.735, 0.22, 0.165, "Hộp thoại Tùy chọn", "AdvancedConfigModal\nResetConfirmModal", fc="#FFFFFF")
    _draw_box(ax, 0.61, 0.735, 0.34, 0.165, "6 Tab Kết quả (ErrorBoundary)", "Overview · Issues · HitlWorkbench\nScientificReport · Inventory · MasterDataGrid", fc="#FFFFFF")

    # Layer 2: Core Logic
    ax.add_patch(FancyBboxPatch((0.03, 0.29), 0.94, 0.355, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor="#F4F9F2", edgecolor="#38761D", lw=1.6, zorder=1))
    ax.text(0.05, 0.622, "Tầng Lõi Xử Lý Dữ Liệu Thuần JavaScript (src/logic/)", ha="left", va="center", fontsize=11, fontweight="bold", color="#274E13")
    _draw_box(ax, 0.25, 0.50, 0.52, 0.092, "pipeline.js: Điều phối tuần tự & HITL", "runPipeline() · finalize() · applyManualDecisions()", fc="#FFFFFF", ec="#38761D")
    _draw_box(ax, 0.05, 0.31, 0.20, 0.145, "RQ1: Chuẩn hóa & Mapping", "fieldMapping.js\nnormalize.js", fc="#FFFFFF", ec="#38761D", title_size=9.2, body_size=8.2)
    _draw_box(ax, 0.275, 0.31, 0.25, 0.145, "RQ2: Đối chiếu Thực thể", "strategies/* · entityResolution.js\nbookMatching.js · crosswalk.js", fc="#FFFFFF", ec="#38761D", title_size=9.2, body_size=8.2)
    _draw_box(ax, 0.55, 0.31, 0.225, 0.145, "RQ3: Chất lượng & Báo cáo", "qualityRules.js · dataQualityScorecard.js\nbusinessReports.js · inventory.js", fc="#FFFFFF", ec="#38761D", title_size=9.0, body_size=8.0)
    _draw_box(ax, 0.80, 0.31, 0.15, 0.145, "Xuất dữ liệu", "exportData (41c)\nreport & inventory", fc="#FFFFFF", ec="#38761D", title_size=9.2, body_size=8.2)

    # Layer 3: Research
    ax.add_patch(FancyBboxPatch((0.03, 0.04), 0.94, 0.188, boxstyle="round,pad=0.008,rounding_size=0.015", facecolor="#FFF8EB", edgecolor="#B45F06", lw=1.6, zorder=1))
    ax.text(0.05, 0.205, "Tầng Đánh Giá Khoa Học & Thử Nghiệm Node.js (src/research/ & scripts/)", ha="left", va="center", fontsize=11, fontweight="bold", color="#783F04")
    _draw_box(ax, 0.06, 0.058, 0.41, 0.112, "Bộ chấm điểm & Đối chiếu nhãn", "researchEvaluation.js · paperBenchmark.js · reviewPackets.js", fc="#FFFFFF", ec="#B45F06", title_size=9.5, body_size=8.2)
    _draw_box(ax, 0.52, 0.058, 0.42, 0.112, "Công cụ Thực nghiệm CLI", "auditGroundTruth · evaluateResearch · runChallengeBenchmark · adjudicateGroundTruth", fc="#FFFFFF", ec="#B45F06", title_size=9.5, body_size=8.0)

    # Connecting arrows (clear of layer titles)
    _draw_arrow(ax, 0.68, 0.71, 0.68, 0.602, label="Nạp file & Cấu hình", lx=0.59, ly=0.678, style="-|>", color="#2F5496", fontsize=8.4)
    _draw_arrow(ax, 0.875, 0.465, 0.875, 0.728, label="CSV / XLSX", lx=0.92, ly=0.678, style="-|>", color="#38761D", fontsize=8.4)
    _draw_arrow(ax, 0.35, 0.50, 0.15, 0.465, style="-|>", color="#38761D", lw=1.3)
    _draw_arrow(ax, 0.46, 0.50, 0.40, 0.465, style="-|>", color="#38761D", lw=1.3)
    _draw_arrow(ax, 0.60, 0.50, 0.66, 0.465, style="-|>", color="#38761D", lw=1.3)
    _draw_arrow(ax, 0.775, 0.38, 0.798, 0.38, style="-|>", color="#38761D", lw=1.3)
    _draw_arrow(ax, 0.52, 0.114, 0.476, 0.114, label="gọi", lx=0.498, ly=0.142, style="-|>", color="#B45F06", fontsize=8.2)
    _draw_arrow(ax, 0.68, 0.228, 0.68, 0.29, label="dùng chung lõi", lx=0.75, ly=0.258, style="-|>", color="#B45F06", fontsize=8.4)

    fig.tight_layout(pad=0.3)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_fig_4_3_strategy_class(out_path: Path):
    fig, ax = plt.subplots(figsize=(11.0, 5.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    def uml_class(x, y, w, h, name, methods, header_bg="#D9E2F3", ec="#2F5496"):
        outer = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", facecolor="#FFFFFF", edgecolor=ec, lw=1.6, zorder=2)
        ax.add_patch(outer)
        hh = min(0.085, h * 0.36)
        hdr = FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="square,pad=0", facecolor=header_bg, edgecolor=ec, lw=1.4, zorder=2)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - hh / 2, name, ha="center", va="center", fontsize=10, fontweight="bold", color="#111111", zorder=3)
        body_y = y + (h - hh) / 2
        ax.text(x + 0.012, body_y, "\n".join(methods), ha="left", va="center", fontsize=8.4, color="#222222", zorder=3)

    uml_class(
        0.04, 0.62, 0.39, 0.29,
        "PipelineOrchestrator",
        ["+ runPipeline(orderFiles, catalogFile, options)", "+ finalize(base, decisions)", "+ applyManualDecisions(result, decisions)"],
    )
    uml_class(
        0.55, 0.66, 0.41, 0.21,
        "StrategyRegistry (src/logic/strategies/index.js)",
        ["+ RESOLUTION_STRATEGIES", "+ runResolutionStrategy(strategyKey, context)"],
    )
    _draw_arrow(ax, 0.435, 0.765, 0.545, 0.765, label="gọi điều phối", lx=0.49, ly=0.805, style="-|>", color="#2F5496")

    strategies = [
        (0.025, "CatalogStrategy", "+ executeCatalogStrategy(ctx)", "CATALOG\n(Có Master)"),
        (0.265, "MasterSourceStrategy", "+ executeMasterSourceStrategy(ctx)", "MASTER_SOURCE\n(Cơ chế 1)"),
        (0.505, "ClusteringStrategy", "+ executeClusteringStrategy(ctx)", "CLUSTERING\n(Cơ chế 2)"),
        (0.745, "BipartiteStrategy", "+ executeBipartiteStrategy(ctx)", "BIPARTITE\n(Cơ chế 3)"),
    ]
    # Horizontal bus from StrategyRegistry bottom
    ax.plot([0.755, 0.755], [0.66, 0.51], color="#2F5496", lw=1.6, zorder=2)
    ax.plot([0.135, 0.855], [0.51, 0.51], color="#2F5496", lw=1.6, zorder=2)

    for sx, cname, meth, tag in strategies:
        uml_class(sx, 0.14, 0.22, 0.21, cname, [meth], header_bg="#E2EFDA", ec="#38761D")
        cx = sx + 0.11
        _draw_arrow(ax, cx, 0.51, cx, 0.355, label=tag, lx=cx, ly=0.435, style="-|>", color="#2F5496", fontsize=7.9)

    fig.tight_layout(pad=0.3)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_fig_4_4_activity_flow(out_path: Path):
    from matplotlib.patches import Polygon

    fig, ax = plt.subplots(figsize=(11.4, 7.8), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    def _diamond(cx, cy, dw, dh, text, fc="#FFFCEB", ec="#B45F06"):
        pts = [(cx, cy + dh / 2), (cx + dw / 2, cy), (cx, cy - dh / 2), (cx - dw / 2, cy)]
        poly = Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=1.6, zorder=2)
        ax.add_patch(poly)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=8.4, fontweight="bold", color="#1A1A1A", zorder=3)

    # Start node (UML solid circle)
    ax.add_patch(Circle((5.0, 9.65), 0.16, facecolor="#1A1A1A", edgecolor="#1A1A1A", zorder=3))
    _draw_arrow(ax, 5.0, 9.48, 5.0, 9.20, style="-|>", color="#2F5496", lw=1.6)

    # Step 1: Upload
    _draw_box(
        ax, 2.25, 8.45, 5.5, 0.72,
        "1. Nạp nguồn & Nhận diện lược đồ",
        "Đọc tối đa 10 tệp đơn hàng (.xlsx/.xls/.csv), Danh mục chuẩn & Crosswalk",
        fc="#EEF4FC", ec="#2F5496", title_size=9.5, body_size=8.2, radius=0.08,
    )
    _draw_arrow(ax, 5.0, 8.43, 5.0, 8.05, style="-|>", color="#2F5496", lw=1.6)

    # Decision 1: Validation
    _diamond(5.0, 7.45, 2.75, 1.15, "Hợp lệ tệp &\ntham số ngưỡng?")
    _draw_arrow(ax, 3.60, 7.45, 2.88, 7.45, label="Không", lx=3.24, ly=7.67, style="-|>", color="#C00000", lw=1.5, fontsize=8.2)
    _draw_box(
        ax, 0.30, 7.05, 2.55, 0.80,
        "Cảnh báo & Chặn chạy",
        "Báo rõ tệp/ngưỡng lỗi;\ngiữ nguyên kết quả cũ",
        fc="#FFF2F2", ec="#C00000", title_size=9.0, body_size=7.9, radius=0.08,
    )
    # Return loop from Error back to Step 1
    ax.plot([1.55, 1.55, 2.22], [7.88, 8.82, 8.82], color="#C00000", lw=1.3, ls="--", zorder=2)
    ax.add_patch(FancyArrowPatch((2.12, 8.82), (2.25, 8.82), arrowstyle="-|>", color="#C00000", lw=1.3, mutation_scale=12, zorder=4))

    _draw_arrow(ax, 5.0, 6.86, 5.0, 6.48, label="Có", lx=5.25, ly=6.68, style="-|>", color="#38761D", lw=1.6, fontsize=8.2)

    # Step 2: Normalization + Duplicate Check
    _draw_box(
        ax, 2.15, 5.72, 5.7, 0.74,
        "2. Chuẩn hóa 7 nhóm & Kiểm tra trùng lặp",
        "Xoay bảng ngang (nếu có), giữ giá trị gốc, gán cờ ngày & khóa mạnh/yếu",
        fc="#FFFFFF", ec="#2F5496", title_size=9.5, body_size=8.2, radius=0.08,
    )
    _draw_arrow(ax, 5.0, 5.70, 5.0, 5.36, style="-|>", color="#2F5496", lw=1.6)

    # Decision 2: Has Catalog?
    _diamond(5.0, 4.78, 2.65, 1.12, "Có Danh mục\nsản phẩm chuẩn?")
    # Left branch (Yes -> 3-tier Catalog)
    ax.plot([3.66, 2.50, 2.50], [4.78, 4.78, 4.42], color="#38761D", lw=1.5, zorder=2)
    ax.add_patch(FancyArrowPatch((2.50, 4.48), (2.50, 4.34), arrowstyle="-|>", color="#38761D", lw=1.5, mutation_scale=12, zorder=4))
    ax.text(3.10, 4.98, "Có", ha="center", va="center", fontsize=8.3, fontweight="bold", color="#38761D", bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))
    _draw_box(
        ax, 0.40, 3.48, 4.20, 0.84,
        "3a. Đối chiếu 3 tầng (Chính xác -> Crosswalk -> Mờ)",
        "Áp hàng rào ngành sách & biên điểm Δ > 5",
        fc="#F4F9F2", ec="#38761D", title_size=9.0, body_size=8.0, radius=0.08,
    )

    # Right branch (No -> Alternative Strategy)
    ax.plot([6.34, 7.50, 7.50], [4.78, 4.78, 4.42], color="#2F5496", lw=1.5, zorder=2)
    ax.add_patch(FancyArrowPatch((7.50, 4.48), (7.50, 4.34), arrowstyle="-|>", color="#2F5496", lw=1.5, mutation_scale=12, zorder=4))
    ax.text(6.90, 4.98, "Không", ha="center", va="center", fontsize=8.3, fontweight="bold", color="#2F5496", bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))
    _draw_box(
        ax, 5.40, 3.48, 4.20, 0.84,
        "3b. Chiến lược không có Danh mục",
        "Nguồn chuẩn tạm / Ghép hai phía / Gom cụm",
        fc="#EEF4FC", ec="#2F5496", title_size=9.0, body_size=8.0, radius=0.08,
    )

    # Converge to Step 4: Quality & Scoring
    ax.plot([2.50, 2.50, 5.0], [3.46, 3.18, 3.18], color="#2F5496", lw=1.5, zorder=2)
    ax.plot([7.50, 7.50, 5.0], [3.46, 3.18, 3.18], color="#2F5496", lw=1.5, zorder=2)
    _draw_arrow(ax, 5.0, 3.18, 5.0, 2.94, style="-|>", color="#2F5496", lw=1.6)

    _draw_box(
        ax, 1.90, 2.20, 6.20, 0.72,
        "4. Kiểm soát chất lượng & Bảng điểm DQ 5 chiều",
        "Quét 16 luật (6 nhóm, 3 mức), chấm Q_val..Q_ready & phân loại hạch toán",
        fc="#FFFFFF", ec="#2F5496", title_size=9.5, body_size=8.1, radius=0.08,
    )
    _draw_arrow(ax, 5.0, 2.18, 5.0, 1.92, style="-|>", color="#2F5496", lw=1.6)

    # Decision 3: HITL Review
    _diamond(5.0, 1.38, 2.75, 1.04, "Có ca chờ HITL &\ncần duyệt?")
    _draw_arrow(ax, 6.40, 1.38, 7.05, 1.38, label="Có", lx=6.72, ly=1.58, style="-|>", color="#B45F06", lw=1.5, fontsize=8.2)
    _draw_box(
        ax, 7.08, 0.96, 2.62, 0.84,
        "5. Duyệt HITL 2 cột",
        "Chấp thuận / Từ chối\n-> Tái chạy finalize()",
        fc="#FFF8EB", ec="#B45F06", title_size=9.0, body_size=7.9, radius=0.08,
    )
    # Output of HITL merges down into Step 6
    ax.plot([8.39, 8.39, 7.35], [0.94, 0.42, 0.42], color="#B45F06", lw=1.4, zorder=2)
    ax.add_patch(FancyArrowPatch((7.45, 0.42), (7.32, 0.42), arrowstyle="-|>", color="#B45F06", lw=1.4, mutation_scale=12, zorder=4))

    _draw_arrow(ax, 5.0, 0.84, 5.0, 0.74, style="-|>", color="#38761D", lw=1.5)
    ax.text(4.45, 0.80, "Không / Xong", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#38761D", bbox=dict(boxstyle="round,pad=0.1", facecolor="white", edgecolor="none"))

    # Step 6: Exports
    _draw_box(
        ax, 1.40, 0.08, 5.90, 0.64,
        "6. Kết xuất đầu ra & Vòng lặp kỳ sau",
        "CSV 41 cột, Excel 5 trang tính, Tồn kho 3 trang tính, JSON HITL & Crosswalk",
        fc="#F4F9F2", ec="#38761D", title_size=9.3, body_size=8.0, radius=0.08,
    )
    _draw_arrow(ax, 1.38, 0.40, 0.82, 0.40, style="-|>", color="#1A1A1A", lw=1.5)
    # UML End node (bullseye)
    ax.add_patch(Circle((0.60, 0.40), 0.19, facecolor="#FFFFFF", edgecolor="#1A1A1A", linewidth=1.8, zorder=3))
    ax.add_patch(Circle((0.60, 0.40), 0.11, facecolor="#1A1A1A", edgecolor="#1A1A1A", zorder=4))

    fig.tight_layout(pad=0.25)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_fig_4_5_hitl_sequence(out_path: Path):
    fig, ax = plt.subplots(figsize=(11.2, 6.8), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    actors = [
        (1.0, "Người dùng"),
        (3.0, "App.jsx &\nHitlWorkbenchTab"),
        (5.0, "pipeline.js"),
        (7.0, "Strategy &\nEntityResolution"),
        (9.0, "qualityRules &\nbusinessReports"),
    ]
    for x, name in actors:
        _draw_box(ax, x - 0.85, 9.0, 1.7, 0.75, title=name, fc="#D9E2F3", ec="#2F5496", title_size=9.2)
        _draw_box(ax, x - 0.75, 0.2, 1.5, 0.55, title=name.replace("\n", " "), fc="#F2F2F2", ec="#595959", title_size=8.2)
        ax.plot([x, x], [0.75, 9.0], linestyle="--", color="#7F7F7F", lw=1.1, zorder=1)

    steps = [
        (8.35, 1.0, 3.0, "1. Nạp file + bấm 'Bắt đầu'", "-|>", "-", "#1F4E79"),
        (7.65, 3.0, 5.0, "2. runPipeline(orderFiles, catalogFile, options)", "-|>", "-", "#1F4E79"),
        (6.85, 5.0, 5.0, "3. Chuẩn hóa 7 nhóm + annotateDuplicateReview()", "self", "-", "#2F5496"),
        (5.95, 5.0, 7.0, "4. runResolutionStrategy(strategyKey)", "-|>", "-", "#1F4E79"),
        (5.25, 7.0, 5.0, "5. resolved[] + catalog + normStats", "-|>", "--", "#38761D"),
        (4.55, 5.0, 9.0, "6. finalize(base, emptyMap)", "-|>", "-", "#1F4E79"),
        (3.85, 9.0, 3.0, "7. result (_base, integrated [41 cột], issues, báo cáo)", "-|>", "--", "#38761D"),
        (3.10, 1.0, 3.0, "8. Bấm 'Chấp thuận' / 'Từ chối' trên HITL", "-|>", "-", "#B45F06"),
        (2.40, 3.0, 5.0, "9. applyManualDecisions(result, manualConfirmations)", "-|>", "-", "#B45F06"),
        (1.70, 5.0, 9.0, "10. finalize(result._base, manualConfirmations)", "-|>", "-", "#B45F06"),
        (1.05, 9.0, 3.0, "11. result mới (cập nhật KPI, cảnh báo, báo cáo & tồn kho)", "-|>", "--", "#38761D"),
    ]
    for y, x1, x2, text, st, ls, col in steps:
        if st == "self":
            ax.plot([5.0, 5.55, 5.55, 5.05], [y + 0.18, y + 0.18, y - 0.18, y - 0.18], color=col, lw=1.4, zorder=4)
            ax.add_patch(FancyArrowPatch((5.15, y - 0.18), (5.0, y - 0.18), arrowstyle="-|>", color=col, lw=1.4, mutation_scale=12, zorder=4))
            ax.text(5.65, y, text, ha="left", va="center", fontsize=8.5, color="#111111", bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="#D9D9D9"))
        else:
            arr = FancyArrowPatch((x1, y), (x2, y), arrowstyle=st, linestyle=ls, color=col, lw=1.5, mutation_scale=13, zorder=4)
            ax.add_patch(arr)
            ax.text((x1 + x2) / 2, y + 0.22, text, ha="center", va="center", fontsize=8.4, color="#111111", bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.92), zorder=5)

    fig.tight_layout(pad=0.3)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_fig_4_6_logical_data_model(out_path: Path):
    fig, ax = plt.subplots(figsize=(11.6, 7.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")

    def entity_card(x, y, w, h, title, fields, header_bg="#D9E2F3", ec="#2F5496"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0", facecolor="#FFFFFF", edgecolor=ec, lw=1.6, zorder=2))
        hh = 0.42
        ax.add_patch(FancyBboxPatch((x, y + h - hh), w, hh, boxstyle="square,pad=0", facecolor=header_bg, edgecolor=ec, lw=1.4, zorder=2))
        ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center", fontsize=8.8, fontweight="bold", color="#111111", zorder=3)
        body_top = y + h - hh - 0.14
        step_y = (h - hh - 0.22) / max(1, len(fields))
        for idx, line in enumerate(fields):
            ax.text(x + 0.10, body_top - idx * step_y, line, ha="left", va="top", fontsize=7.6, color="#222222", zorder=3)

    # Row 1: 3 Inputs (y=7.25..9.65)
    entity_card(
        0.25, 7.20, 3.00, 2.45,
        "TỆP ĐƠN HÀNG NGUỒN",
        [
            "PK sourceFile, sourceRow",
            "FK sourceSystem, shopId",
            "   sourceOrderId, orderItemId",
            "   sourceProductCode, rawDate",
            "   quantity, unitPrice / lineTotal",
            "   rawStatus, rawReturnStatus",
        ],
        header_bg="#D9E2F3", ec="#2F5496",
    )
    entity_card(
        3.55, 7.20, 2.90, 2.45,
        "DANH MỤC SÁCH CHUẨN",
        [
            "PK canonicalEntityId (ISBN-13)",
            "   barcodeEan13, tenChuan",
            "   nxbCapPhep, maNcc, tenNcc",
            "   giaBia, giaChuan",
            "   tonDauKy (khóa cột SL)",
        ],
        header_bg="#E2EFDA", ec="#38761D",
    )
    entity_card(
        6.75, 7.20, 3.00, 2.45,
        "BẢNG CROSSWALK",
        [
            "PK source + internal_code",
            "FK standard_code",
            "   source (phạm vi cửa hàng)",
            "   nguonGoc (nạp / tích lũy)",
        ],
        header_bg="#FFF2CC", ec="#B45F06",
    )

    # Row 2: Core Hub & Governance (y=3.55..6.30)
    entity_card(
        3.15, 3.55, 3.70, 2.75,
        "BẢN GHI TÍCH HỢP (41 CỘT)",
        [
            "PK recordId (datasetVersion + dòng)",
            "FK sourceFile, sourceRow",
            "FK canonicalEntityId (tùy chọn)",
            "   maDon, ngayISO, dateValidity",
            "   giaBan, giaTriDong, priceBasis",
            "   matchStatus, matchTier, matchScore",
            "   reportDisposition, eligibleAmount",
        ],
        header_bg="#BDD7EE", ec="#1F4E79",
    )
    entity_card(
        0.25, 3.75, 2.55, 2.35,
        "VẤN ĐỀ CHẤT LƯỢNG",
        [
            "PK issueId",
            "FK recordId",
            "   ruleId, nhom (1..6)",
            "   mucXuLy (Tự sửa/Xem/Cờ)",
            "   rawValue, normalizedValue",
        ],
        header_bg="#FCE4D6", ec="#C00000",
    )
    entity_card(
        7.20, 3.75, 2.55, 2.35,
        "BIÊN BẢN PHIÊN HITL",
        [
            "PK decisionId",
            "FK recordId, candidateId",
            "   decision (ACCEPT / REJECT)",
            "   decisionTimeMs, revisions",
            "   crosswalkEligible (1-1)",
        ],
        header_bg="#FFF2CC", ec="#B45F06",
    )

    # Row 3: Output Metrics & Business Reports (y=0.35..2.55)
    entity_card(
        1.10, 0.35, 3.50, 2.25,
        "BẢNG ĐIỂM DQ 5 CHIỀU",
        [
            "PK scorecardId (run + version)",
            "   Q_val, Q_temp, Q_sem",
            "   Q_uniq, Q_ready (0%..100%)",
            "   Q_overall & baselineOverall",
            "   tongHop3Muc (Sửa / Xem / Cờ)",
        ],
        header_bg="#E2EFDA", ec="#38761D",
    )
    entity_card(
        5.40, 0.35, 3.50, 2.25,
        "BÁO CÁO & TỒN KHO ĐỀ XUẤT",
        [
            "PK reportKey (Kênh / SP / Tháng)",
            "FK canonicalEntityId",
            "   doanhThuDuDieuKien, chuaPhanBo",
            "   slGiam, tonSauBanDeXuat",
            "   trangThaiDoiSoatTon",
        ],
        header_bg="#D9E2F3", ec="#2F5496",
    )

    # Relationships & Cardinalities
    _draw_arrow(ax, 1.75, 7.20, 3.80, 6.32, label="sinh 1..*", lx=2.55, ly=6.82, style="-|>", color="#2F5496", fontsize=8.0)
    _draw_arrow(ax, 5.00, 7.20, 5.00, 6.32, label="1 : 0..*", lx=5.38, ly=6.78, style="-|>", color="#38761D", fontsize=8.0)
    _draw_arrow(ax, 8.25, 7.20, 6.20, 6.32, label="tra Tầng 2 (0..*)", lx=7.55, ly=6.82, style="-|>", color="#B45F06", fontsize=8.0)

    _draw_arrow(ax, 3.15, 4.92, 2.82, 4.92, label="1 : 0..*", lx=2.98, ly=5.20, style="-|>", color="#C00000", fontsize=7.9)
    _draw_arrow(ax, 6.85, 4.92, 7.18, 4.92, label="1 : 0..1", lx=7.01, ly=5.20, style="-|>", color="#B45F06", fontsize=7.9)
    _draw_arrow(ax, 8.75, 6.12, 8.75, 7.18, label="tích lũy CSV", lx=9.28, ly=6.66, style="-|>", ls="--", color="#B45F06", fontsize=7.8)

    _draw_arrow(ax, 4.10, 3.55, 2.85, 2.62, label="N : 1 (đo 5D)", lx=3.15, ly=3.10, style="-|>", color="#38761D", fontsize=8.0)
    _draw_arrow(ax, 5.90, 3.55, 7.15, 2.62, label="N : M (hạch toán)", lx=6.92, ly=3.10, style="-|>", color="#2F5496", fontsize=8.0)

    fig.tight_layout(pad=0.25)
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def generate_fig_5_1_rq2_challenge(out_path: Path, rq2_rows: list[tuple[str, float, float, float]]):
    # Reverse order so HYBRID sits cleanly at the top of the horizontal bar chart
    ordered = list(rq2_rows)
    labels = [r[0] for r in ordered]
    precisions = [r[1] for r in ordered]
    recalls = [r[2] for r in ordered]
    f1s = [r[3] for r in ordered]

    y = list(range(len(labels)))
    h = 0.25

    fig, ax = plt.subplots(figsize=(10.2, 5.4), dpi=300)
    b1 = ax.barh([yi + h for yi in y], precisions, height=h, label="Precision (%)", color="#1F4E79")
    b2 = ax.barh(y, recalls, height=h, label="Recall (%)", color="#5B9BD5")
    b3 = ax.barh([yi - h for yi in y], f1s, height=h, label="F1-Score (%)", color="#38761D")

    for bars in (b1, b2, b3):
        for bar in bars:
            w = bar.get_width()
            ax.text(w + 1.0, bar.get_y() + bar.get_height() / 2, f"{w:.2f}%", va="center", ha="left", fontsize=8.2, color="#1A1A1A")

    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=9.8, fontweight="bold")
    ax.set_xlim(0, 114)
    ax.set_xlabel("Tỷ lệ phần trăm (%) trên 154 truy vấn đánh giá (trước duyệt HITL)", fontsize=10.5, fontweight="bold")
    ax.set_title("So sánh Precision, Recall và F1 trên benchmark mô phỏng book-challenge-v1", fontsize=11.5, fontweight="bold", pad=12, color="#1F3864")
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.92, fontsize=9.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def parse_challenge_rq2_for_chart(summary_md_path: Path) -> list[tuple[str, float, float, float]]:
    wanted_order = [
        "TFIDF_DEV_TUNED",
        "EXACT_GUARDED",
        "TOKEN_TITLE_ONLY",
        "TOKEN_GUARDED",
        "HYBRID_NO_CROSSWALK",
        "HYBRID_NO_BOOK_GUARDS",
        "HYBRID",
    ]
    found: dict[str, tuple[str, float, float, float]] = {}
    for line in summary_md_path.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 8 and cells[0] in wanted_order:
            name = "HYBRID (Full)" if cells[0] == "HYBRID" else cells[0]
            found[cells[0]] = (name, float(cells[5]), float(cells[6]), float(cells[7]))
    return [found[k] for k in wanted_order if k in found]


def generate_all_figures() -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    generate_fig_4_1_use_case(FIG_DIR / "fig_4_1_use_case.png")
    generate_fig_4_2_architecture(FIG_DIR / "fig_4_2_architecture.png")
    generate_fig_4_3_strategy_class(FIG_DIR / "fig_4_3_strategy_class.png")
    generate_fig_4_4_activity_flow(FIG_DIR / "fig_4_4_activity_flow.png")
    generate_fig_4_5_hitl_sequence(FIG_DIR / "fig_4_5_hitl_sequence.png")
    generate_fig_4_6_logical_data_model(FIG_DIR / "fig_4_6_logical_data_model.png")
    rq2_rows = parse_challenge_rq2_for_chart(ROOT / "outputs" / "challenge-benchmark-2026-11-19" / "summary.md")
    generate_fig_5_1_rq2_challenge(FIG_DIR / "fig_5_1_rq2_challenge.png", rq2_rows)


# ---------------------------------------------------------------------------
# Markdown -> DOCX Block Renderer
# ---------------------------------------------------------------------------

class DocxRenderState:
    def __init__(self, chapter_prefix: str = ""):
        self.chapter_prefix = chapter_prefix
        self.table_idx = 0
        self.figure_idx = 0
        self.figures_catalog: list[str] = []
        self.tables_catalog: list[str] = []

    def next_table_caption(self, title: str) -> str:
        self.table_idx += 1
        prefix = f"{self.chapter_prefix}." if self.chapter_prefix else ""
        cap = f"Bảng {prefix}{self.table_idx}: {title}"
        self.tables_catalog.append(cap)
        return cap

    def register_figure_caption(self, caption_text: str) -> str:
        self.figure_idx += 1
        self.figures_catalog.append(caption_text)
        return caption_text


def add_body_paragraph(
    doc: docx.Document,
    text: str,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    size_pt: float = 13,
    line_spacing: float = 1.5,
    space_after_pt: float = 6,
    bold: bool = False,
    italic: bool = False,
    page_break_before: bool = False,
):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_after = Pt(space_after_pt)
    pf.page_break_before = page_break_before
    add_formatted_runs(p, text, size_pt=size_pt, base_bold=bold, base_italic=italic)
    return p


def add_heading_paragraph(
    doc: docx.Document,
    text: str,
    level: int,
    line_spacing: float = 1.5,
    page_break_before: bool = False,
):
    # Ensure headings use Times New Roman uniformly without inline Consolas backticks
    text = text.replace("`", "")
    if level in (2, 3):
        text = re.sub(r"^((?:A\.)?\d+(?:\.\d+)*)\.?\s+(.*)$", r"\1. \2", text)
    style_map = {1: "Heading 1", 2: "Heading 2", 3: "Heading 3"}
    size_map = {1: 14, 2: 13, 3: 13}
    p = doc.add_paragraph(style=style_map[level])
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(12 if level == 1 else (8 if level == 2 else 6))
    pf.space_after = Pt(6 if level == 1 else 4)
    pf.keep_with_next = True
    pf.page_break_before = page_break_before
    add_formatted_runs(p, text, size_pt=size_map[level], base_bold=True)
    return p


def add_styled_table(
    doc: docx.Document,
    headers: list[str],
    rows: list[list[str]],
    col_widths_cm: list[float] | None = None,
    font_size_pt: float = 11.0,
    caption: str | None = None,
    line_spacing: float = 1.15,
    alignments: list | None = None,
):
    if caption:
        cap_p = doc.add_paragraph()
        cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_p.paragraph_format.space_before = Pt(6)
        cap_p.paragraph_format.space_after = Pt(3)
        cap_p.paragraph_format.keep_with_next = True
        add_formatted_runs(cap_p, caption, size_pt=12, base_bold=True, base_italic=True)

    ncols = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table, color="BFBFBF", sz=4)

    if col_widths_cm is None:
        total_w = 15.5
        col_widths_cm = [total_w / ncols] * ncols

    def _fill_row(tr_row, cells_data, is_header=False):
        set_row_cant_split(tr_row)
        if is_header:
            set_row_header(tr_row)
        for ci, val in enumerate(cells_data):
            cell = tr_row.cells[ci]
            cell.width = Cm(col_widths_cm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=55, bottom=55, left=75, right=75)
            if is_header:
                set_cell_shading(cell, "D9E2F3")
            p = cell.paragraphs[0]
            p.paragraph_format.line_spacing = line_spacing
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if is_header:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif alignments and ci < len(alignments):
                p.alignment = alignments[ci]
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_formatted_runs(p, val, size_pt=font_size_pt, base_bold=is_header)

    _fill_row(table.rows[0], headers, is_header=True)
    for ri, row_data in enumerate(rows):
        padded = list(row_data) + [""] * max(0, ncols - len(row_data))
        _fill_row(table.rows[ri + 1], padded[:ncols], is_header=False)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(4)
    spacer.paragraph_format.line_spacing = 1.0


def add_figure_block(
    doc: docx.Document,
    img_path: Path,
    caption_text: str,
    width_cm: float = 14.8,
    state: DocxRenderState | None = None,
):
    img_p = doc.add_paragraph()
    img_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_p.paragraph_format.space_before = Pt(6)
    img_p.paragraph_format.space_after = Pt(3)
    img_p.paragraph_format.keep_with_next = True
    run = img_p.add_run()
    run.add_picture(str(img_path), width=Cm(width_cm))

    cap_p = doc.add_paragraph()
    cap_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_p.paragraph_format.space_before = Pt(0)
    cap_p.paragraph_format.space_after = Pt(8)
    add_formatted_runs(cap_p, caption_text, size_pt=12, base_italic=True)

    if state is not None:
        state.register_figure_caption(clean_markdown_text(caption_text.strip("*")))


def add_code_box(doc: docx.Document, code_lines: list[str]):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, color="D0D7DE", sz=4)
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(15.2)
    set_cell_shading(cell, "F5F5F5")
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("\n".join(code_lines))
    set_run_font(r, "Times New Roman", 11.0, color_rgb=RGBColor(0, 0, 0))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0


def _compact_table_config(headers: list[str], rows: list[list[str]], chapter_prefix: str):
    """Adjust compact headers, widths, and font size for wide markdown tables."""
    # 13-column RQ2 challenge benchmark table
    if len(headers) == 13 and headers[0] in ("Method", "Phương pháp"):
        new_headers = ["Phương pháp", "TP", "FP", "FN", "TN", "P%", "R%", "F1%", "Tự khớp", "Duyệt", "Chưa khớp", "Phép đo", "ms"]
        widths = [3.65, 0.72, 0.72, 0.72, 0.72, 1.15, 1.15, 1.15, 0.90, 0.85, 0.95, 0.92, 1.25]
        aligns = [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 12
        return new_headers, rows, widths, 9.0, aligns

    # 11-column pilot table in Chapter 5
    if len(headers) == 11 and headers[0] == "Phương pháp":
        new_headers = ["Phương pháp", "TP", "FP", "FN", "TN", "P%", "R%", "F1", "Duyệt", "Phép đo mờ", "ms"]
        widths = [3.4, 0.78, 0.70, 0.78, 0.70, 1.20, 1.25, 1.25, 1.15, 2.25, 1.54]
        aligns = [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 10
        return new_headers, rows, widths, 9.5, aligns

    # Proportional heuristic widths summing to 15.5 cm (or 16.0 cm for midterm)
    ncols = len(headers)
    if ncols == 2:
        if any("Thuộc tính đặc tả" in h for h in headers):
            widths = [4.0, 11.5]
        else:
            widths = [5.0, 10.5]
    elif ncols == 3:
        widths = [3.8, 5.2, 6.5]
    elif ncols == 4:
        if any("Công trình" in h for h in headers):
            widths = [3.3, 4.0, 4.0, 4.2]
        elif any("Thuộc tính trích xuất" in h for h in headers):
            widths = [2.3, 4.4, 3.6, 5.2]
        elif any("Bộ dữ liệu chốt" in h for h in headers):
            widths = [2.7, 4.3, 4.2, 4.3]
        elif any("Số tests" in h or "Số dòng" in h or "Số nhóm" in h for h in headers):
            widths = [4.0, 4.5, 1.6, 5.4]
        else:
            widths = [3.5, 4.0, 4.0, 4.0]
    elif ncols == 5 and any("Công trình" in h for h in headers):
        widths = [2.8, 2.8, 3.1, 3.3, 3.5]
    elif ncols == 5 and any("Tổng số cột thô" in h for h in headers):
        widths = [2.9, 1.35, 1.35, 4.95, 4.95]
    elif ncols == 5 and any("Giai đoạn" in h for h in headers):
        widths = [2.4, 3.0, 2.3, 2.7, 5.6]
    elif ncols == 6:
        widths = [3.7, 2.36, 2.36, 2.36, 2.36, 2.36]
    elif ncols == 7:
        widths = [3.3, 1.3, 1.9, 2.2, 2.2, 2.3, 2.3]
    elif ncols == 9:
        widths = [3.5] + [1.5] * 8
    else:
        widths = [15.5 / ncols] * ncols
    font_sz = 10.0 if (ncols >= 5 or any("Công trình" in h for h in headers)) else 11.5
    aligns = [WD_ALIGN_PARAGRAPH.LEFT] * ncols
    return headers, rows, widths, font_sz, aligns


def render_markdown_content(
    doc: docx.Document,
    md_text: str,
    state: DocxRenderState,
    table_captions: dict[int, str] | None = None,
    mermaid_replacements: list[tuple[Path, str]] | None = None,
    heading_transform=None,
    skip_top_h1: bool = True,
    line_spacing: float = 1.5,
    font_size_pt: float = 13,
):
    lines = md_text.splitlines()
    i = 0
    mermaid_idx = 0
    raw_table_idx = 0
    table_captions = table_captions or {}
    mermaid_replacements = mermaid_replacements or []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Code block / Mermaid diagram
        if stripped.startswith("```"):
            lang = stripped[3:].strip().lower()
            i += 1
            block_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block_lines.append(lines[i])
                i += 1
            i += 1  # consume closing ```
            if lang == "mermaid" and mermaid_idx < len(mermaid_replacements):
                fig_path, default_cap = mermaid_replacements[mermaid_idx]
                mermaid_idx += 1
                # Check if next non-empty line is already a figure caption `*Hình 4.X: ...*`
                caption_to_use = default_cap
                peek = i
                while peek < len(lines) and not lines[peek].strip():
                    peek += 1
                if peek < len(lines) and re.match(r"^\*?Hình\s+\d+\.\d+:", lines[peek].strip()):
                    caption_to_use = lines[peek].strip().strip("*")
                    i = peek + 1
                add_figure_block(doc, fig_path, caption_to_use, state=state)
            else:
                add_code_box(doc, block_lines)
            continue

        # Standalone Markdown image: `![alt](relative_path)`
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if img_m:
            alt_text, rel_path = img_m.group(1).strip(), img_m.group(2).strip()
            img_file = (DRAFT_DIR / rel_path).resolve()
            if not img_file.exists():
                raise FileNotFoundError(f"Markdown image not found: {img_file}")
            caption_to_use = alt_text
            peek = i + 1
            while peek < len(lines) and not lines[peek].strip():
                peek += 1
            if peek < len(lines) and re.match(r"^\*?Hình\s+[A-Z0-9]+\.\d+:", lines[peek].strip()):
                caption_to_use = lines[peek].strip().strip("*")
                i = peek + 1
            else:
                i += 1
            add_figure_block(doc, img_file, caption_to_use, width_cm=15.0, state=state)
            continue

        # Blockquote -> render as standard academic paragraph (no callout styling)
        if stripped.startswith(">"):
            quote_parts = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                qline = lines[i].strip()[1:].strip()
                if qline:
                    quote_parts.append(qline)
                i += 1
            add_body_paragraph(
                doc,
                " ".join(quote_parts),
                align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                size_pt=font_size_pt,
                line_spacing=line_spacing,
            )
            continue

        # Headings
        if stripped.startswith("#"):
            m = re.match(r"^(#{1,3})\s+(.*)$", stripped)
            if m:
                hashes, htext = m.group(1), m.group(2).strip()
                level = len(hashes)
                if level == 1 and skip_top_h1:
                    i += 1
                    continue
                if heading_transform:
                    htext = heading_transform(htext, level)
                add_heading_paragraph(doc, htext, level=level, line_spacing=line_spacing)
                i += 1
                continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-\|]+\|$", lines[i + 1].strip()):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row_cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(row_cells)
                i += 1
            raw_table_idx += 1
            t_title = table_captions.get(raw_table_idx, f"Bảng tổng hợp dữ liệu {state.chapter_prefix}.{raw_table_idx}")
            full_cap = state.next_table_caption(t_title)
            h_use, r_use, widths, t_font, aligns = _compact_table_config(headers, rows, state.chapter_prefix)
            add_styled_table(
                doc,
                headers=h_use,
                rows=r_use,
                col_widths_cm=widths,
                font_size_pt=t_font,
                caption=full_cap,
                alignments=aligns,
            )
            continue

        # Bullet lists (`- ` or nested `  - `)
        bullet_m = re.match(r"^(\s*)[-\*]\s+(.*)$", line)
        if bullet_m:
            indent_spaces = len(bullet_m.group(1))
            content = bullet_m.group(2).strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = line_spacing
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.left_indent = Cm(0.75 + (0.5 if indent_spaces >= 2 else 0.0))
            p.paragraph_format.first_line_indent = Cm(-0.35)
            prefix = "◦  " if indent_spaces >= 2 else "•  "
            r_pre = p.add_run(prefix)
            set_run_font(r_pre, "Times New Roman", font_size_pt)
            add_formatted_runs(p, content, size_pt=font_size_pt)
            i += 1
            continue

        # Numbered lists (`1. `, `2. `)
        num_m = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if num_m:
            indent_spaces = len(num_m.group(1))
            num_tok, content = num_m.group(2), num_m.group(3).strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.line_spacing = line_spacing
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.left_indent = Cm(0.75 + (0.5 if indent_spaces >= 2 else 0.0))
            p.paragraph_format.first_line_indent = Cm(-0.45)
            r_num = p.add_run(f"{num_tok}. ")
            set_run_font(r_num, "Times New Roman", font_size_pt, bold=False)
            add_formatted_runs(p, content, size_pt=font_size_pt)
            i += 1
            continue

        # Normal paragraph (merge contiguous plain lines if separated only by single line break without list/table/heading)
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt == "---"
                or nxt.startswith("#")
                or nxt.startswith(">")
                or nxt.startswith("```")
                or nxt.startswith("![")
                or nxt.startswith("|")
                or re.match(r"^[-\*]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        add_body_paragraph(
            doc,
            " ".join(para_lines),
            align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            size_pt=font_size_pt,
            line_spacing=line_spacing,
        )


# ---------------------------------------------------------------------------
# Deliverable A: Full Draft KLTN Thesis (`Bao_Cao_KLTN_23520649_23521307_Draft.docx`)
# ---------------------------------------------------------------------------

def _add_cover_frame(doc: docx.Document, is_subcover: bool):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl, color="000000", sz=18, val="double")
    set_row_min_height(tbl.rows[0], 24.0)
    cell = tbl.rows[0].cells[0]
    cell.width = Cm(16.8)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    set_cell_margins(cell, top=200, bottom=180, left=220, right=220)

    def add_line(text: str, size_pt: float, bold: bool = True, italic: bool = False, space_before_pt: float = 0, space_after_pt: float = 4, target_p=None):
        p = target_p if target_p is not None else cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_before = Pt(space_before_pt)
        p.paragraph_format.space_after = Pt(space_after_pt)
        r = p.add_run(text)
        set_run_font(r, "Times New Roman", size_pt, bold=bold, italic=italic)
        return p

    add_line("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", 14, target_p=cell.paragraphs[0])
    add_line("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", 16, space_after_pt=4)
    add_line("KHOA HỆ THỐNG THÔNG TIN", 16, space_after_pt=36)

    if is_subcover:
        add_line("TRẦN THANH HUY - 23520649", 14, space_after_pt=4)
        add_line("PHẠM ANH QUỐC - 23521307", 14, space_after_pt=36)
    else:
        add_line("TRẦN THANH HUY", 14, space_after_pt=4)
        add_line("PHẠM ANH QUỐC", 14, space_after_pt=36)

    add_line("KHÓA LUẬN TỐT NGHIỆP", 16, space_after_pt=20)
    add_line(OFFICIAL_VI_TITLE.upper(), 18, space_after_pt=10)
    add_line(OFFICIAL_EN_TITLE, 15, bold=True, italic=False, space_after_pt=34)

    add_line("CỬ NHÂN", 14, space_after_pt=2)
    add_line("NGÀNH HỆ THỐNG THÔNG TIN", 14, space_after_pt=28 if is_subcover else 78)

    if is_subcover:
        add_line("GIẢNG VIÊN HƯỚNG DẪN", 14, space_after_pt=4)
        add_line("ThS. TẠ VIỆT PHƯƠNG", 14, space_after_pt=28)
        p_cbpb = cell.add_paragraph()
        p_cbpb.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_cbpb.paragraph_format.line_spacing = 1.15
        p_cbpb.paragraph_format.space_before = Pt(0)
        p_cbpb.paragraph_format.space_after = Pt(18)
        r_cbpb = p_cbpb.add_run("Xác nhận đã hiệu chỉnh của Cán bộ phản biện: ………………………………")
        set_run_font(r_cbpb, "Times New Roman", 11.5, bold=False, italic=True)

    add_line("TP. HỒ CHÍ MINH, 2026", 13, space_after_pt=0)


def _init_uit_docx() -> docx.Document:
    doc = docx.Document()
    enable_update_fields_on_open(doc)
    configure_style_fonts(doc.styles["Normal"], "Times New Roman", 13, bold=False)
    configure_style_fonts(doc.styles["Heading 1"], "Times New Roman", 14, bold=True)
    configure_style_fonts(doc.styles["Heading 2"], "Times New Roman", 13, bold=True)
    configure_style_fonts(doc.styles["Heading 3"], "Times New Roman", 13, bold=True)
    return doc


def _parse_front_matter_md() -> dict:
    raw = (DRAFT_DIR / "00_PHAN_MO_DAU_VA_TOM_TAT.md").read_text(encoding="utf-8")
    sections: dict[str, list[str]] = {}
    current = None
    for line in raw.splitlines():
        if line.startswith("# "):
            current = line[2:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)

    def _paras(key: str) -> list[str]:
        out, buf = [], []
        for ln in sections.get(key, []):
            st = ln.strip()
            if not st:
                if buf:
                    out.append(" ".join(buf))
                    buf = []
            elif not st.startswith("|"):
                buf.append(st)
        if buf:
            out.append(" ".join(buf))
        return out

    abbr_headers: list[str] = ["Từ viết tắt", "Thuật ngữ đầy đủ", "Giải nghĩa áp dụng trong khóa luận"]
    abbr_rows: list[list[str]] = []
    tbl_lines = [ln.strip() for ln in sections.get("Danh mục từ viết tắt", []) if ln.strip().startswith("|")]
    if len(tbl_lines) >= 3:
        abbr_headers = [c.strip() for c in tbl_lines[0].strip("|").split("|")]
        for rline in tbl_lines[2:]:
            abbr_rows.append([c.strip() for c in rline.strip("|").split("|")])

    return {
        "thanks_paras": _paras("Lời cảm ơn"),
        "abbr_headers": abbr_headers,
        "abbr_rows": abbr_rows,
        "tom_tat_paras": _paras("Tóm tắt khóa luận"),
        "abstract_paras": _paras("Abstract"),
    }


def _load_thesis_sources():
    c1 = (DRAFT_DIR / "01_CHUONG_1_MO_DAU.md").read_text(encoding="utf-8")
    c2 = (DRAFT_DIR / "02_CHUONG_2_CO_SO_VA_TAI_LIEU.md").read_text(encoding="utf-8")
    c3 = (DRAFT_DIR / "03_CHUONG_3_PHUONG_PHAP_VA_GROUND_TRUTH.md").read_text(encoding="utf-8")
    c4 = (DRAFT_DIR / "04_CHUONG_4_PHAN_TICH_VA_THIET_KE_HE_THONG.md").read_text(encoding="utf-8")
    c5 = (DRAFT_DIR / "07_CHUONG_5_THUC_NGHIEM_PILOT.md").read_text(encoding="utf-8")
    c6 = (DRAFT_DIR / "09_CHUONG_6_KET_LUAN_VA_HUONG_PHAT_TRIEN.md").read_text(encoding="utf-8")
    app_a = (DRAFT_DIR / "08_PROTOCOL_VA_SO_TAY_GROUND_TRUTH_KLTN.md").read_text(encoding="utf-8")
    return c1, c2, c3, c4, c5, c6, app_a


def _transform_c4_heading(htext: str, level: int) -> str:
    if level == 3 and htext.startswith("Bảng phân vai các module"):
        return f"4.2.1 {htext}"
    if level == 3 and htext.startswith("Mẫu thiết kế Strategy Pattern"):
        return f"4.2.2 {htext}"
    return htext


def _transform_appendix_heading(htext: str, level: int) -> str:
    m = re.match(r"^(?:A\.)?(\d+(?:\.\d+)*)\.?\s+(.*)$", htext)
    if m:
        num, title = m.group(1), m.group(2)
        return f"A.{num} {title}"
    if level == 3 and htext.startswith("Quy tắc chốt"):
        return f"A.2.1 {htext}"
    return htext


def _front_title(doc: docx.Document, text: str, page_break_before: bool = False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.page_break_before = page_break_before
    r = p.add_run(text)
    set_run_font(r, "Times New Roman", 14, bold=True)
    return p


def _render_council_info(doc: docx.Document, page_break_before: bool = False):
    _front_title(doc, "THÔNG TIN HỘI ĐỒNG CHẤM KHÓA LUẬN TỐT NGHIỆP", page_break_before=page_break_before)
    add_body_paragraph(doc, f"Đề tài: {OFFICIAL_VI_TITLE}", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True)
    add_body_paragraph(doc, "Sinh viên thực hiện: Trần Thanh Huy (MSSV: 23520649), Phạm Anh Quốc (MSSV: 23521307)", align=WD_ALIGN_PARAGRAPH.LEFT)
    add_styled_table(
        doc,
        headers=["STT", "Vai trò trong Hội đồng", "Họ và tên", "Học hàm / Học vị", "Đơn vị công tác"],
        rows=[
            ["1", "Chủ tịch Hội đồng", "[Cập nhật theo Quyết định Hội đồng]", "...", "Khoa HTTT, UIT"],
            ["2", "Ủy viên, Thư ký", "[Cập nhật theo Quyết định Hội đồng]", "...", "Khoa HTTT, UIT"],
            ["3", "Cán bộ phản biện", "[Cập nhật theo Quyết định Hội đồng]", "...", "Khoa HTTT, UIT"],
            ["4", "Ủy viên", "[Cập nhật theo Quyết định Hội đồng]", "...", "..."],
            ["5", "Giảng viên hướng dẫn", "Tạ Việt Phương", "Thạc sĩ", "Khoa HTTT, UIT"],
        ],
        col_widths_cm=[1.2, 4.0, 4.5, 2.8, 3.0],
        font_size_pt=11.5,
    )


def _render_thanks(doc: docx.Document, front: dict, page_break_before: bool = True):
    _front_title(doc, "LỜI CẢM ƠN", page_break_before=page_break_before)
    for para in front["thanks_paras"]:
        add_body_paragraph(doc, para)


def _render_abbreviations(doc: docx.Document, front: dict, page_break_before: bool = True):
    _front_title(doc, "DANH MỤC TỪ VIẾT TẮT", page_break_before=page_break_before)
    add_styled_table(
        doc,
        headers=front["abbr_headers"],
        rows=front["abbr_rows"],
        col_widths_cm=[2.6, 5.2, 7.7],
        font_size_pt=11.5,
    )


def _render_abstract_section(doc: docx.Document, front: dict, page_break_before: bool = False):
    add_heading_paragraph(doc, "TÓM TẮT KHÓA LUẬN", level=1, page_break_before=page_break_before)
    for para in front["tom_tat_paras"]:
        add_body_paragraph(doc, para)
    for idx, para in enumerate(front["abstract_paras"]):
        prefix = "Abstract: " if idx == 0 else ""
        add_body_paragraph(doc, prefix + para, italic=True)


def _render_chapter_1(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    c1 = (DRAFT_DIR / "01_CHUONG_1_MO_DAU.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "CHƯƠNG 1: MỞ ĐẦU", level=1, page_break_before=page_break_before)
    st1 = DocxRenderState("1")
    render_markdown_content(
        doc,
        c1,
        st1,
        table_captions={
            1: "Tổng hợp ba câu hỏi nghiên cứu, giải pháp kỹ thuật và thước đo đánh giá (Nguồn: Nhóm tác giả).",
        },
    )
    return st1


def _render_chapter_2(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    c2 = (DRAFT_DIR / "02_CHUONG_2_CO_SO_VA_TAI_LIEU.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ NGHIÊN CỨU LIÊN QUAN", level=1, page_break_before=page_break_before)
    st2 = DocxRenderState("2")
    render_markdown_content(
        doc,
        c2,
        st2,
        table_captions={
            1: "Ví dụ thiết kế kiểm tra quan hệ ánh xạ thuộc tính và bằng chứng cần xác minh (Nguồn: Nhóm tác giả).",
            2: "Tổng hợp các hướng đối chiếu thực thể và vấn đề cần kiểm tra trong đề tài (Nguồn: Nhóm tác giả).",
            3: "Đối chiếu chín công trình nghiên cứu tiêu biểu từ năm 1996 đến năm 2025 và định vị của khóa luận (Nguồn: Nhóm tác giả).",
        },
    )
    return st2


def _render_chapter_3(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    c3 = (DRAFT_DIR / "03_CHUONG_3_PHUONG_PHAP_VA_GROUND_TRUTH.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "CHƯƠNG 3: PHƯƠNG PHÁP TÍCH HỢP VÀ XÂY DỰNG GROUND TRUTH", level=1, page_break_before=page_break_before)
    st3 = DocxRenderState("3")
    render_markdown_content(
        doc,
        c3,
        st3,
        table_captions={
            1: "Tổng hợp chốt ba bộ dữ liệu thực nghiệm chính thức của khóa luận (Nguồn: Nhóm tác giả).",
            2: "Thống kê cấu trúc cột thô, số thuộc tính trích xuất và các nhóm cột loại trừ theo từng nguồn dữ liệu (Nguồn: Nhóm tác giả).",
            3: "Đặc tả ngữ nghĩa chi tiết các thuộc tính trích xuất trọng yếu trên từng nguồn bán hàng và dữ liệu chủ (Nguồn: Nhóm tác giả).",
            4: "Đặc tả mô hình dữ liệu chuẩn đích cho bài toán tích hợp đa nguồn (Nguồn: Nhóm tác giả).",
            5: "Ma trận ánh xạ các trường trọng tâm từ 4 kênh bán hàng (Shopee, TikTok Shop, Lazada, POS) và Danh mục chuẩn (Nguồn: Nhóm tác giả).",
            6: "Quy tắc chuẩn hóa bảy nhóm dữ liệu và xử lý các trường hợp biên (Nguồn: Nhóm tác giả).",
            7: "Hệ thống 15 quy tắc nghiệp vụ cốt lõi cho đối chiếu sách, kiểm soát chất lượng và hạch toán báo cáo (Nguồn: Nhóm tác giả).",
            8: "Mô hình định lượng Bảng điểm chất lượng dữ liệu đầu ra 5 chiều kế thừa chuẩn Wang và Strong cùng ISO/IEC 25012 (Nguồn: Nhóm tác giả).",
            9: "Phân tầng ba lớp nhãn Ground Truth phục vụ đánh giá RQ1, RQ2 và RQ3 (Nguồn: Nhóm tác giả).",
        },
    )
    return st3


def _render_chapter_4(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    c4 = (DRAFT_DIR / "04_CHUONG_4_PHAN_TICH_VA_THIET_KE_HE_THONG.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "CHƯƠNG 4: PHÂN TÍCH, THIẾT KẾ VÀ TRIỂN KHAI HỆ THỐNG", level=1, page_break_before=page_break_before)
    st4 = DocxRenderState("4")
    render_markdown_content(
        doc,
        c4,
        st4,
        heading_transform=_transform_c4_heading,
        mermaid_replacements=[
            (FIG_DIR / "fig_4_1_use_case.png", "Hình 4.1: Biểu đồ Use Case tổng quát mô tả các chức năng tương tác chính của hệ thống (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_2_architecture.png", "Hình 4.2: Kiến trúc phân tầng và quan hệ phụ thuộc giữa giao diện, lõi xử lý và hạ tầng đánh giá (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_3_strategy_class.png", "Hình 4.3: Sơ đồ lớp minh họa mẫu thiết kế chiến lược cho 4 cơ chế đối chiếu thực thể (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_4_activity_flow.png", "Hình 4.4: Biểu đồ hoạt động mô tả luồng xử lý dữ liệu và các nhánh rẽ quyết định đầu cuối của hệ thống (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_5_hitl_sequence.png", "Hình 4.5: Biểu đồ tuần tự mô tả luồng chạy Pipeline và cơ chế tái tính toán nhất quán sau mỗi quyết định HITL (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_6_logical_data_model.png", "Hình 4.6: Mô hình dữ liệu logic thể hiện các thực thể trung tâm và quan hệ khóa trong hệ thống tích hợp (Nguồn: Nhóm tác giả)."),
        ],
        table_captions={
            1: "Tổng quan năm Use Case chính (UC-01 đến UC-05) của hệ thống tích hợp (Nguồn: Nhóm tác giả).",
            2: "Đặc tả chi tiết Use Case UC-01 (Nạp tệp đa nguồn và nhận diện ánh xạ cột) (Nguồn: Nhóm tác giả).",
            3: "Đặc tả chi tiết Use Case UC-02 (Cấu hình gói ngưỡng nghiệp vụ và chiến lược đối chiếu) (Nguồn: Nhóm tác giả).",
            4: "Đặc tả chi tiết Use Case UC-03 (Thực thi quy trình tích hợp và kiểm soát chất lượng) (Nguồn: Nhóm tác giả).",
            5: "Đặc tả chi tiết Use Case UC-04 (Duyệt đối chiếu thực thể HITL và tích lũy Crosswalk) (Nguồn: Nhóm tác giả).",
            6: "Đặc tả chi tiết Use Case UC-05 (Đối soát tồn kho đề xuất và kết xuất báo cáo) (Nguồn: Nhóm tác giả).",
            7: "Phân vai các module xử lý cốt lõi trong thư mục src/logic/ (Nguồn: Nhóm tác giả).",
            8: "Phân nhóm 41 cột dữ liệu đầu ra trong hợp đồng getExportData (Nguồn: Nhóm tác giả).",
            9: "Thống kê phạm vi xác minh của 250 test cases trên 20 tệp kiểm thử tự động (Nguồn: Nhóm tác giả).",
        },
    )
    return st4


def _render_chapter_5(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    c5 = (DRAFT_DIR / "07_CHUONG_5_THUC_NGHIEM_PILOT.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "CHƯƠNG 5: THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ", level=1, page_break_before=page_break_before)
    st5 = DocxRenderState("5")
    c5_before_565, sep_565, c5_from_565 = c5.partition("### 5.6.5")
    render_markdown_content(
        doc,
        c5_before_565,
        st5,
        table_captions={
            1: "Kết quả đối chiếu thực thể trên bộ dữ liệu thử nghiệm book-pilot-v1 (387 dòng đánh giá, Nguồn: Nhóm tác giả).",
            2: "Sai lệch MAE báo cáo doanh thu trước và sau xử lý trên bộ book-pilot-v1 (Nguồn: Nhóm tác giả).",
            3: "Kết quả ánh xạ lược đồ đầu vào và chuẩn hóa cho RQ1 trên tập đánh giá book-challenge-v1 (154 dòng, Nguồn: Nhóm tác giả).",
            4: "So sánh hiệu năng 10 cấu hình đối chiếu thực thể cho RQ2 trên tập đánh giá book-challenge-v1 trước duyệt HITL (Nguồn: Nhóm tác giả).",
            5: "Kết quả kiểm định Bootstrap phân tầng theo cụm (1.000 lần lặp, 30 cụm) so sánh cấu hình kết hợp nhiều tầng với các phương pháp đối chứng và cắt bỏ thành phần (Nguồn: Nhóm tác giả).",
            6: "Phân tích kết quả theo 12 kịch bản thử thách trên book-challenge-v1 (Nguồn: Nhóm tác giả).",
        },
    )
    add_figure_block(
        doc,
        FIG_DIR / "fig_5_1_rq2_challenge.png",
        "Hình 5.3: So sánh Precision, Recall và F1 giữa các phương pháp đối chiếu trên tập đánh giá book-challenge-v1 (154 truy vấn, trước duyệt HITL) (Nguồn: Nhóm tác giả).",
        state=st5,
    )
    if sep_565:
        render_markdown_content(
            doc,
            sep_565 + c5_from_565,
            st5,
            skip_top_h1=False,
            table_captions={
                1: "Sai lệch MAE báo cáo trước và sau xử lý trên tập đánh giá book-challenge-v1 (Nguồn: Nhóm tác giả).",
                2: "So sánh hiệu năng đối chiếu thực thể (RQ2) và sai số phân bổ sản phẩm (RQ3) trước và sau phiên duyệt HITL người thật trên tập đánh giá book-challenge-v1 (Nguồn: Nhóm tác giả).",
                3: "Đối chiếu Bảng điểm chất lượng dữ liệu đầu ra 5 chiều và 3 nhóm mức xử lý trên bộ 266 dòng đa sàn và tập đánh giá book-challenge-v1 (Nguồn: Nhóm tác giả).",
            },
        )
    return st5


def _render_chapter_6(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    c6 = (DRAFT_DIR / "09_CHUONG_6_KET_LUAN_VA_HUONG_PHAT_TRIEN.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "CHƯƠNG 6: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", level=1, page_break_before=page_break_before)
    st6 = DocxRenderState("6")
    render_markdown_content(doc, c6, st6)
    return st6


def _render_references(doc: docx.Document, page_break_before: bool = True):
    add_heading_paragraph(doc, "TÀI LIỆU THAM KHẢO", level=1, page_break_before=page_break_before)
    add_body_paragraph(doc, "Tài liệu tiếng Việt", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, space_after_pt=6)
    vi_refs = [
        "[1] Khoa Hệ thống Thông tin, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM, “Mẫu mới biểu mẫu khóa luận tốt nghiệp,” ngày 06/04/2020. [Trực tuyến]. Địa chỉ: https://httt.uit.edu.vn/mau-moi-bieu-mau-khoa-luan-tot-nghiep/ [Truy cập: 20/11/2026].",
        "[2] Khoa Hệ thống Thông tin, Trường Đại học Công nghệ Thông tin, ĐHQG-HCM, Phụ lục 2: Hình thức trình bày Khóa luận tốt nghiệp (tài liệu hướng dẫn HinhThucTrinhBayKLTN.docx), TP. Hồ Chí Minh, 2020.",
        "[3] Trần Thanh Huy và Phạm Anh Quốc, Đề cương chi tiết KLTN và đặc tả hợp đồng dữ liệu bán hàng đa nguồn (sales-contract-v2-2026-10-26), Trường Đại học Công nghệ Thông tin, ĐHQG-HCM, tài liệu nội bộ, 2026.",
    ]
    for ref in vi_refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(0.85)
        p.paragraph_format.first_line_indent = Cm(-0.85)
        add_formatted_runs(p, ref, size_pt=13, keep_external_urls=True)

    add_body_paragraph(doc, "Tài liệu tiếng Anh", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, space_after_pt=6)
    en_refs = [
        "[4] ISO/IEC, “ISO/IEC 25012:2008 Software engineering - Software product Quality Requirements and Evaluation (SQuaRE) - Data quality model,” International Organization for Standardization, Geneva, Switzerland, 2008.",
        "[5] Konda, P., Das, S., Suganthan G. C., P., Doan, A., Ardalan, A., Ballard, J. R., Li, H., Panahi, F., Zhang, H., Naughton, J. F., Prasad, S., Krishnan, G., Deep, R., and Raghavendra, V., “Magellan: Toward Building Entity Matching Management Systems,” Proceedings of the VLDB Endowment, vol. 9, no. 12, pp. 1197-1208, 2016, doi: 10.14778/2994509.2994535. [Online]. Available: https://www.vldb.org/pvldb/vol9/p1197-konda.pdf",
        "[6] Köpcke, H., Thor, A., and Rahm, E., “Evaluation of Entity Resolution Approaches on Real-World Match Problems,” Proceedings of the VLDB Endowment, vol. 3, no. 1-2, pp. 484-493, 2010, doi: 10.14778/1920841.1920904. [Online]. Available: https://vldb.org/pvldb/vol3/E04.pdf",
        "[7] Koutras, C., Siachamis, G., Ionescu, A., Psarakis, K., Brons, J., Fragkoulis, M., Lofi, C., Bonifati, A., and Katsifodimos, A., “Valentine: Evaluating Matching Techniques for Dataset Discovery,” in Proceedings of the IEEE 37th International Conference on Data Engineering (ICDE), 2021, pp. 468-479, doi: 10.1109/ICDE51399.2021.00047.",
        "[8] Lazada Seller Center, “GetOrderItems,” API v1.0 Documentation. [Online]. Available: https://lazada-sellercenter.readme.io/docs/getorderitems [Accessed: Nov. 20, 2026].",
        "[9] Li, P., Rao, X., Blase, J., Zhang, Y., Chu, X., and Zhang, C., “CleanML: A Study for Evaluating the Impact of Data Cleaning on ML Classification Tasks,” in Proceedings of the IEEE 37th International Conference on Data Engineering (ICDE), 2021, pp. 13-24, doi: 10.1109/ICDE51399.2021.00009.",
        "[10] Li, Y., Li, J., Suhara, Y., Doan, A., and Tan, W.-C., “Deep Entity Matching with Pre-Trained Language Models,” Proceedings of the VLDB Endowment, vol. 14, no. 1, pp. 50-60, 2020, doi: 10.14778/3421424.3421431.",
        "[11] Mudgal, S., Li, H., Rekatsinas, T., Doan, A., Park, Y., Krishnan, G., Deep, R., Arcaute, E., and Raghavendra, V., “Deep Learning for Entity Matching: A Design Space Exploration,” in Proceedings of the 2018 International Conference on Management of Data (SIGMOD), 2018, pp. 19-34, doi: 10.1145/3183713.3196926.",
        "[12] Open Library, “Developer Center / APIs / Books API.” [Online]. Available: https://openlibrary.org/dev/docs/api/books [Accessed: Nov. 20, 2026].",
        "[13] Peeters, R., Steiner, A., and Bizer, C., “Entity Matching using Large Language Models,” in Proceedings of the 28th International Conference on Extending Database Technology (EDBT), 2025, pp. 529-541, doi: 10.48786/edbt.2025.42. [Online]. Available: https://openproceedings.org/2025/conf/edbt/paper-81.pdf",
        "[14] Rahm, E. and Bernstein, P. A., “A Survey of Approaches to Automatic Schema Matching,” The VLDB Journal, vol. 10, no. 4, pp. 334-350, 2001, doi: 10.1007/s007780100057.",
        "[15] TikTok Shop Academy, “Exporting Orders,” Seller Center Vietnam. [Online]. Available: https://seller-vn.tiktok.com/university/essay?default_language=vi-VN&knowledge_id=885076015728386 [Accessed: Nov. 20, 2026].",
        "[16] Wang, R. Y. and Strong, D. M., “Beyond Accuracy: What Data Quality Means to Data Consumers,” Journal of Management Information Systems, vol. 12, no. 4, pp. 5-33, 1996, doi: 10.1080/07421222.1996.11518099.",
    ]
    for ref in en_refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(0.85)
        p.paragraph_format.first_line_indent = Cm(-0.85)
        add_formatted_runs(p, ref, size_pt=13, keep_external_urls=True)


def _render_appendix_a(doc: docx.Document, page_break_before: bool = True) -> DocxRenderState:
    app_a = (DRAFT_DIR / "08_PROTOCOL_VA_SO_TAY_GROUND_TRUTH_KLTN.md").read_text(encoding="utf-8")
    add_heading_paragraph(doc, "PHỤ LỤC A: GIAO THỨC VÀ SỔ TAY GÁN NHÃN GROUND TRUTH", level=1, page_break_before=page_break_before)
    st_a = DocxRenderState("A")
    render_markdown_content(
        doc,
        app_a,
        st_a,
        heading_transform=_transform_appendix_heading,
        table_captions={
            1: "Định nghĩa ba lớp nhãn đối chiếu (MATCH, NO_MATCH, UNDETERMINED) và yêu cầu bằng chứng (Nguồn: Nhóm tác giả).",
            2: "Quy tắc phân xử năm trường hợp đặc thù của ngành sách (Nguồn: Nhóm tác giả).",
        },
    )
    return st_a


def _render_thesis_body_sections(doc: docx.Document, front: dict | None = None) -> tuple[list[str], list[str]]:
    if front is None:
        front = _parse_front_matter_md()
    _render_abstract_section(doc, front, page_break_before=False)
    states = [
        _render_chapter_1(doc, page_break_before=True),
        _render_chapter_2(doc, page_break_before=True),
        _render_chapter_3(doc, page_break_before=True),
        _render_chapter_4(doc, page_break_before=True),
        _render_chapter_5(doc, page_break_before=True),
        _render_chapter_6(doc, page_break_before=True),
    ]
    _render_references(doc, page_break_before=True)
    states.append(_render_appendix_a(doc, page_break_before=True))

    all_figures: list[str] = []
    all_tables: list[str] = []
    for st in states:
        all_figures.extend(st.figures_catalog)
        all_tables.extend(st.tables_catalog)
    return all_figures, all_tables


def build_individual_chapter_docx_files() -> list[dict]:
    """Generate 8 standalone chapter .docx files for sequential team review prior to merging."""
    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)
    front = _parse_front_matter_md()
    outputs: list[dict] = []

    # 00: Covers + Council Info + Thanks + Abbreviations + Abstract
    doc0 = _init_uit_docx()
    sec0 = doc0.sections[0]
    set_section_page_setup(sec0, top_cm=2.0, bottom_cm=2.0, left_cm=2.0, right_cm=2.0, page_number_start=None)
    _add_cover_frame(doc0, is_subcover=False)
    doc0.add_page_break()
    _add_cover_frame(doc0, is_subcover=True)
    sec1 = doc0.add_section(WD_SECTION.NEW_PAGE)
    set_section_page_setup(sec1, top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=None)
    _render_council_info(doc0, page_break_before=False)
    _render_thanks(doc0, front, page_break_before=True)
    _render_abbreviations(doc0, front, page_break_before=True)
    sec2 = doc0.add_section(WD_SECTION.NEW_PAGE)
    set_section_page_setup(sec2, top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=1)
    _render_abstract_section(doc0, front, page_break_before=False)
    p0 = CHAPTERS_DIR / "00_Phan_Mo_Dau_Va_Tom_Tat.docx"
    doc0.save(p0)
    outputs.append({"path": str(p0), "figures": 0, "tables": 2, "paragraphs": len(doc0.paragraphs)})

    # 01..06: Standalone chapters
    chapter_specs = [
        ("01_Chuong_1_Mo_Dau.docx", lambda d: _render_chapter_1(d, page_break_before=False)),
        ("02_Chuong_2_Co_So_Ly_Thuyet.docx", lambda d: _render_chapter_2(d, page_break_before=False)),
        ("03_Chuong_3_Phuong_Phap_Nghien_Cuu.docx", lambda d: _render_chapter_3(d, page_break_before=False)),
        ("04_Chuong_4_Phan_Tich_Va_Thiet_Ke_He_Thong.docx", lambda d: _render_chapter_4(d, page_break_before=False)),
        ("05_Chuong_5_Thuc_Nghiem_Va_Danh_Gia.docx", lambda d: _render_chapter_5(d, page_break_before=False)),
        ("06_Chuong_6_Ket_Luan_Va_Huong_Phat_Trien.docx", lambda d: _render_chapter_6(d, page_break_before=False)),
    ]
    for fname, renderer in chapter_specs:
        cdoc = _init_uit_docx()
        set_section_page_setup(cdoc.sections[0], top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=1)
        st = renderer(cdoc)
        out_path = CHAPTERS_DIR / fname
        cdoc.save(out_path)
        outputs.append({"path": str(out_path), "figures": st.figure_idx, "tables": st.table_idx, "paragraphs": len(cdoc.paragraphs)})

    # 07: References + Appendix A
    doc7 = _init_uit_docx()
    set_section_page_setup(doc7.sections[0], top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=1)
    _render_references(doc7, page_break_before=False)
    st_a = _render_appendix_a(doc7, page_break_before=True)
    p7 = CHAPTERS_DIR / "07_Tai_Lieu_Tham_Khao_Va_Phu_Luc_A.docx"
    doc7.save(p7)
    outputs.append({"path": str(p7), "figures": st_a.figure_idx, "tables": st_a.table_idx, "paragraphs": len(doc7.paragraphs)})

    return outputs


def build_thesis_docx():
    front = _parse_front_matter_md()
    # Pass 1 on an in-memory doc to harvest exact Hình X.Y & Bảng X.Y captions
    probe_doc = _init_uit_docx()
    figures_list, tables_list = _render_thesis_body_sections(probe_doc, front=front)

    # Pass 2: Build merged Word document with Section 0 (Covers), Section 1 (Front matter), Section 2 (Main body)
    doc = _init_uit_docx()

    # Section 0: Cover & Sub-cover (NO page numbers)
    sec0 = doc.sections[0]
    set_section_page_setup(sec0, top_cm=2.0, bottom_cm=2.0, left_cm=2.0, right_cm=2.0, page_number_start=None)
    _add_cover_frame(doc, is_subcover=False)
    doc.add_page_break()
    _add_cover_frame(doc, is_subcover=True)

    # Section 1: Front matter (3.0 / 3.5 / 3.5 / 2.0 cm, NO page numbers)
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_page_setup(sec1, top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=None)

    _render_council_info(doc, page_break_before=False)
    _render_thanks(doc, front, page_break_before=True)

    _front_title(doc, "MỤC LỤC", page_break_before=True)
    toc_p = doc.add_paragraph()
    toc_p.paragraph_format.line_spacing = 1.5
    add_field(toc_p, r'TOC \o "1-3" \h \z \u', size_pt=13)

    _front_title(doc, "DANH MỤC HÌNH", page_break_before=True)
    for fig_cap in figures_list:
        add_body_paragraph(doc, fig_cap, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=12.5, space_after_pt=5)

    _front_title(doc, "DANH MỤC BẢNG", page_break_before=True)
    for tbl_cap in tables_list:
        add_body_paragraph(doc, tbl_cap, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=12.5, space_after_pt=5)

    _render_abbreviations(doc, front, page_break_before=True)

    # Section 2: Main Thesis Content (Page numbering starts at 1, Arabic centered; margins 3.0/3.5/3.5/2.0)
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_page_setup(sec2, top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=1)
    _render_thesis_body_sections(doc, front=front)

    THESIS_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(THESIS_DOCX)
    return {"path": str(THESIS_DOCX), "figures": len(figures_list), "tables": len(tables_list), "paragraphs": len(doc.paragraphs)}


# ---------------------------------------------------------------------------
# Deliverable B: Detailed Midterm Report Word File
# ---------------------------------------------------------------------------

def build_midterm_docx():
    md_text = (GK_DIR / "BAO_CAO_TIEN_DO_GIUA_KY_2026_11_19.md").read_text(encoding="utf-8")
    doc = docx.Document()
    enable_update_fields_on_open(doc)
    configure_style_fonts(doc.styles["Normal"], "Times New Roman", 13, bold=False)
    configure_style_fonts(doc.styles["Heading 1"], "Times New Roman", 14, bold=True)
    configure_style_fonts(doc.styles["Heading 2"], "Times New Roman", 13, bold=True)
    configure_style_fonts(doc.styles["Heading 3"], "Times New Roman", 13, bold=True)

    sec = doc.sections[0]
    set_section_page_setup(sec, top_cm=2.5, bottom_cm=2.5, left_cm=3.0, right_cm=2.0, page_number_start=1)

    # Formal UIT Header block
    for text, sz, bld, sa in (
        ("ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH", 13, True, 2),
        ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", 14, True, 2),
        ("KHOA HỆ THỐNG THÔNG TIN", 14, True, 14),
        ("BÁO CÁO TIẾN ĐỘ GIỮA KỲ KHÓA LUẬN TỐT NGHIỆP (CHI TIẾT)", 15, True, 4),
        ("(Tài liệu trình bày chi tiết kèm Phiếu báo cáo tiến độ nộp Văn phòng Khoa)", 12, False, 12),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(text)
        set_run_font(r, "Times New Roman", sz, bold=bld, italic=(sz == 12))

    # Administrative summary table
    add_styled_table(
        doc,
        headers=["Hạng mục hành chính", "Thông tin chính thức"],
        rows=[
            ["Quyết định giao đề tài", "Số 1264/QĐ-ĐHCNTT ngày 07/10/2026 (Hệ Chính quy, Đợt 1 năm học 2026–2027, trang 5, STT 28)"],
            ["Tên đề tài (Tiếng Việt)", OFFICIAL_VI_TITLE],
            ["Tên đề tài (Tiếng Anh)", OFFICIAL_EN_TITLE],
            ["Sinh viên thực hiện", "1) Trần Thanh Huy (MSSV: 23520649)\n2) Phạm Anh Quốc (MSSV: 23521307)"],
            ["Giảng viên hướng dẫn", "ThS. Tạ Việt Phương"],
            ["Ngày cập nhật báo cáo", "20/11/2026 (hạn nộp Văn phòng Khoa trước 11h00 thứ Sáu, ngày 27/11/2026)"],
            ["Tài liệu nộp kèm", "Phiếu báo cáo tiến độ giữa kỳ theo mẫu Khoa HTTT (Phieu_Bao_Cao_Tien_Do_Giua_Ky_23520649_23521307.docx)"],
        ],
        col_widths_cm=[5.2, 10.8],
        font_size_pt=11.5,
        caption="Bảng 1: Thông tin hành chính đề tài đối chiếu theo Quyết định 1264/QĐ-ĐHCNTT.",
    )

    state = DocxRenderState("")
    state.table_idx = 1
    render_markdown_content(
        doc,
        md_text,
        state,
        skip_top_h1=True,
        line_spacing=1.4,
        font_size_pt=13,
        table_captions={
            1: "Đối chiếu tiến độ thực tế theo 5 giai đoạn của Đề cương chi tiết (Phân công Huy – Quốc).",
        },
    )

    add_styled_table(
        doc,
        headers=["Lệnh / Kiểm tra", "Phạm vi", "Kết quả xác minh (20/11/2026)"],
        rows=[
            ["npm test", "19 tệp kiểm thử (Vitest)", "19/19 tệp pass, 247/247 test cases đạt (gồm reviewPackets.test.js, challengeDataset.test.js và hitlFlow.test.jsx)"],
            ["npm run lint", "89 tệp nguồn (oxlint)", "0 errors, 0 warnings"],
            ["npm run build", "Đóng gói Vite production", "Thành công xuất dist/"],
            ["npm run audit:gt", "5 workbook mô phỏng (266 dòng)", "combinedMatchesSeparate: true; completeApprovedLabels: 0 (giữ nguyên file gốc)"],
            ["npm run gt:compare", "2 gói gán nhãn độc lập", "PENDING_ANNOTATOR_INPUT (completedA: 0, completedB: 0, sẵn sàng tính Cohen's kappa)"],
            ["npm run evaluate:challenge", "book-challenge-v1 (77 Dev / 154 Eval)", "RQ1 100%; RQ2 HYBRID F1 = 96,89% (P=100%, R=93,97%); Bootstrap +60,27 pp so với Exact"],
        ],
        col_widths_cm=[4.2, 4.3, 7.5],
        font_size_pt=11.0,
        caption=state.next_table_caption("Tổng hợp kết quả kiểm thử phần mềm và chạy thực nghiệm benchmark."),
    )

    add_figure_block(
        doc,
        FIG_DIR / "fig_5_1_rq2_challenge.png",
        "Hình 1: So sánh Precision, Recall và F1 trên tập Eval của benchmark mô phỏng book-challenge-v1 (154 truy vấn, trước HITL).",
        width_cm=15.0,
        state=state,
    )

    MIDTERM_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(MIDTERM_DOCX)
    return {"path": str(MIDTERM_DOCX), "figures": state.figure_idx, "tables": state.table_idx, "paragraphs": len(doc.paragraphs)}


def build_advisor_briefing_docx():
    md_text = (GK_DIR / "DINH_HUONG_MUC_TIEU_VA_THONG_NHAT_BAO_CAO_THAY.md").read_text(encoding="utf-8")
    doc = docx.Document()
    enable_update_fields_on_open(doc)
    configure_style_fonts(doc.styles["Normal"], "Times New Roman", 13, bold=False)
    configure_style_fonts(doc.styles["Heading 1"], "Times New Roman", 14, bold=True)
    configure_style_fonts(doc.styles["Heading 2"], "Times New Roman", 13, bold=True)
    configure_style_fonts(doc.styles["Heading 3"], "Times New Roman", 13, bold=True)

    sec = doc.sections[0]
    set_section_page_setup(sec, top_cm=2.5, bottom_cm=2.5, left_cm=3.0, right_cm=2.0, page_number_start=1)

    for text, sz, bld, sa in (
        ("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN – ĐHQG TP.HCM", 13, True, 2),
        ("KHOA HỆ THỐNG THÔNG TIN", 13, True, 12),
        ("BẢN THỐNG NHẤT MỤC TIÊU NGHIÊN CỨU & ĐỊNH HƯỚNG BÁO CÁO GVHD", 14, True, 4),
        ("(Phạm Anh Quốc – 23521307 & Trần Thanh Huy – 23520649 | GVHD: ThS. Tạ Việt Phương)", 12, False, 12),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.25
        p.paragraph_format.space_after = Pt(sa)
        r = p.add_run(text)
        set_run_font(r, "Times New Roman", sz, bold=bld, italic=(sz == 12))

    state = DocxRenderState("")
    render_markdown_content(
        doc,
        md_text,
        state,
        skip_top_h1=True,
        line_spacing=1.4,
        font_size_pt=13,
        table_captions={
            1: "Khung 3 câu hỏi nghiên cứu (RQ1–RQ3), giải pháp thực thi và chỉ số đo lường.",
            2: "Bảng thống nhất thông số giữa đặc tả nghiệp vụ với mã nguồn thực tế.",
        },
    )

    BRIEFING_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(BRIEFING_DOCX)
    return {"path": str(BRIEFING_DOCX), "tables": state.table_idx, "paragraphs": len(doc.paragraphs)}


def main():
    parser = argparse.ArgumentParser(description="Build UIT KLTN per-chapter and merged Word documents.")
    parser.add_argument("--chapters-only", action="store_true", help="Only build per-chapter .docx files.")
    parser.add_argument("--merged-only", action="store_true", help="Only build merged thesis .docx.")
    parser.add_argument("--skip-support-docs", action="store_true", help="Skip midterm and advisor briefing .docx files.")
    args = parser.parse_args()

    generate_all_figures()
    payload: dict = {"status": "DOCX_BUILD_COMPLETED"}
    if not args.merged_only:
        payload["chapters"] = build_individual_chapter_docx_files()
    if not args.chapters_only:
        payload["thesis"] = build_thesis_docx()
    if not args.chapters_only and not args.merged_only and not args.skip_support_docs:
        payload["midterm"] = build_midterm_docx()
        payload["briefing"] = build_advisor_briefing_docx()
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()