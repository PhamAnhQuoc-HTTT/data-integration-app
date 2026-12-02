"""Build UIT-compliant KLTN draft and midterm detailed progress Word documents.

Generates:
  1. High-resolution Vietnamese diagrams & charts under docs/ban-thao-kltn/assets/figures/
  2. docs/ban-thao-kltn/Bao_Cao_KLTN_23520649_23521307_Draft.docx
  3. docs/tien-do-gk/Bao_Cao_Tien_Do_Giua_Ky_Chi_Tiet_23520649_23521307.docx

Does NOT modify any original templates, sample data, or Ground Truth files.
"""

from __future__ import annotations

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
    "TL12": "[4]",
    "TL11": "[5]",
    "TL13": "[6]",
    "TL7": "[7]",
    "TL14": "[8]",
    "TL15": "[9]",
    "TL16": "[10]",
    "TL5": "[11]",
    "TL17": "[12]",
    "TL1": "[13]",
    "TL6": "[14]",
    "TL9": "[15]",
    "TL18": "[16]",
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
                    "Consolas",
                    max(9.0, size_pt - 1.5),
                    bold=base_bold,
                    italic=base_italic,
                    color_rgb=RGBColor(35, 35, 35),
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
        (0.63, 0.77, 0.56, 0.115, "FR1: Nạp tối đa 10 tệp đơn hàng, Catalog và Crosswalk"),
        (0.63, 0.61, 0.56, 0.115, "FR2: Xem/chỉnh ánh xạ cột & chọn gói cấu hình ngưỡng"),
        (0.63, 0.45, 0.56, 0.115, "FR3–FR4: Chạy Pipeline đối chiếu & kiểm soát chất lượng"),
        (0.63, 0.29, 0.56, 0.115, "FR5: Duyệt HITL (Chấp thuận / Từ chối / Đổi quyết định)"),
        (0.63, 0.13, 0.56, 0.115, "FR6–FR8: Xem báo cáo RQ1–RQ3, tồn kho & xuất CSV/Excel"),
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
    _draw_box(ax, 0.25, 0.50, 0.52, 0.092, "pipeline.js — Điều phối tuần tự & HITL", "runPipeline() · finalize() · applyManualDecisions()", fc="#FFFFFF", ec="#38761D")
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


def generate_fig_4_4_hitl_sequence(out_path: Path):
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
    ax.set_xlabel("Tỷ lệ phần trăm (%) trên 154 truy vấn tập Eval (trước HITL)", fontsize=10.5, fontweight="bold")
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
    generate_fig_4_4_hitl_sequence(FIG_DIR / "fig_4_4_hitl_sequence.png")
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
    set_run_font(r, "Consolas", 9.5, color_rgb=RGBColor(25, 25, 25))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 1.0


def _compact_table_config(headers: list[str], rows: list[list[str]], chapter_prefix: str):
    """Adjust compact headers, widths, and font size for wide markdown tables."""
    # 13-column RQ2 challenge benchmark table
    if len(headers) == 13 and headers[0] == "Method":
        new_headers = ["Phương pháp", "TP", "FP", "FN", "TN", "P%", "R%", "F1%", "Tự khớp", "Duyệt", "Chưa khớp", "Phép đo", "ms"]
        widths = [3.65, 0.72, 0.72, 0.72, 0.72, 1.15, 1.15, 1.15, 0.90, 0.85, 0.95, 0.92, 1.25]
        aligns = [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 12
        return new_headers, rows, widths, 9.0, aligns

    # 11-column pilot table in Chapter 5
    if len(headers) == 11 and headers[0] == "Phương pháp":
        new_headers = ["Phương pháp", "TP", "FP", "FN", "TN", "P%", "R%", "F1", "Duyệt", "Phép đo Fuzzy", "ms"]
        widths = [3.4, 0.78, 0.70, 0.78, 0.70, 1.20, 1.25, 1.25, 1.15, 2.25, 1.54]
        aligns = [WD_ALIGN_PARAGRAPH.LEFT] + [WD_ALIGN_PARAGRAPH.RIGHT] * 10
        return new_headers, rows, widths, 9.5, aligns

    # Proportional heuristic widths summing to 15.5 cm (or 16.0 cm for midterm)
    ncols = len(headers)
    if ncols == 2:
        widths = [5.0, 10.5]
    elif ncols == 3:
        widths = [3.8, 5.2, 6.5]
    elif ncols == 4:
        if any("Công trình" in h for h in headers):
            widths = [3.3, 4.0, 4.0, 4.2]
        elif any("Số tests" in h or "Số dòng" in h or "Số nhóm" in h for h in headers):
            widths = [4.0, 4.5, 1.6, 5.4]
        else:
            widths = [3.5, 4.0, 4.0, 4.0]
    elif ncols == 5 and any("Công trình" in h for h in headers):
        widths = [2.8, 2.8, 3.1, 3.3, 3.5]
    elif ncols == 5 and any("Giai đoạn" in h for h in headers):
        widths = [2.4, 3.0, 2.3, 2.7, 5.6]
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

        # Blockquote callout
        if stripped.startswith(">"):
            quote_parts = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                qline = lines[i].strip()[1:].strip()
                if qline:
                    quote_parts.append(qline)
                i += 1
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(0.4)
            p.paragraph_format.right_indent = Cm(0.2)
            p.paragraph_format.line_spacing = 1.35
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            set_paragraph_callout_border(p)
            add_formatted_runs(p, " ".join(quote_parts), size_pt=12.0)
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
        add_line("TRẦN THANH HUY – 23520649", 14, space_after_pt=4)
        add_line("PHẠM ANH QUỐC – 23521307", 14, space_after_pt=36)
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


def _load_thesis_sources():
    c1 = (DRAFT_DIR / "01_CHUONG_1_MO_DAU.md").read_text(encoding="utf-8")
    c2 = (DRAFT_DIR / "02_CHUONG_2_CO_SO_VA_TAI_LIEU.md").read_text(encoding="utf-8")
    c3 = (DRAFT_DIR / "03_CHUONG_3_PHUONG_PHAP_VA_GROUND_TRUTH.md").read_text(encoding="utf-8")
    c4 = (DRAFT_DIR / "04_CHUONG_4_PHAN_TICH_VA_THIET_KE_HE_THONG.md").read_text(encoding="utf-8")
    c5 = (DRAFT_DIR / "07_CHUONG_5_THUC_NGHIEM_PILOT.md").read_text(encoding="utf-8")
    app_a = (DRAFT_DIR / "08_PROTOCOL_VA_SO_TAY_GROUND_TRUTH_KLTN.md").read_text(encoding="utf-8")
    return c1, c2, c3, c4, c5, app_a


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


def _render_thesis_body_sections(doc: docx.Document, is_final_pass: bool = True) -> tuple[list[str], list[str]]:
    c1, c2, c3, c4, c5, app_a = _load_thesis_sources()
    all_figures: list[str] = []
    all_tables: list[str] = []

    # ------------------------------------------------------------------
    # TÓM TẮT KHÓA LUẬN (ABSTRACT) — page numbering starts at 1 here
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "TÓM TẮT KHÓA LUẬN (ABSTRACT)", level=1, page_break_before=False)
    add_body_paragraph(
        doc,
        "Hoạt động bán sách đa kênh (cửa hàng POS và các sàn thương mại điện tử Shopee, Lazada, TikTok Shop) tạo ra nhiều tệp đơn hàng có tên cột, định dạng ngày tháng, quy ước tiền tệ, trạng thái giao – hoàn và hệ thống mã sản phẩm không đồng nhất. Khi tổng hợp thủ công bằng bảng tính, việc nhầm lẫn cột tổng thanh toán đơn (có phí vận chuyển) với tiền hàng của dòng sản phẩm, gộp nhầm các ấn bản sách có tên gần giống (khác tập, bìa mềm/cứng, tái bản hoặc Combo), hoặc hạch toán cả đơn đã hoàn tiền và dòng nhập lặp gây sai lệch trực tiếp cho báo cáo doanh thu và tồn kho.",
    )
    add_body_paragraph(
        doc,
        "Khóa luận thiết kế, xây dựng và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn chạy hoàn toàn trên trình duyệt (React + Vite). Hệ thống thực hiện sáu bước xử lý khép kín gồm: nhận diện và ánh xạ cột đa kênh kết hợp chuẩn hóa bảy nhóm giá trị kèm bằng chứng độ tin cậy ngày tháng; kiểm soát chất lượng bằng 16 quy tắc thuộc 6 nhóm lỗi, tách rạch ròi 3 mức xử lý an toàn và chấm Mô hình Bảng điểm chất lượng dữ liệu đầu ra 5 chiều (DQ Scorecard: Hợp lệ, Thời gian, Ngữ nghĩa, Duy nhất, Sẵn sàng phân bổ sản phẩm trên thang 0–100%); đối chiếu thực thể theo bốn chiến lược (Strategy Pattern) với quy trình ba tầng (khớp mã định danh theo phạm vi nguồn, tra bảng quy đổi Crosswalk và so khớp tên mờ Token-Sort có hàng rào ràng buộc ngành sách); giao diện duyệt HITL hỗ trợ xuất biên bản JSON và xuất Crosswalk tích lũy CSV cho kỳ tiếp theo; cùng báo cáo doanh thu đủ điều kiện và đề xuất tồn sau bán.",
    )
    add_body_paragraph(
        doc,
        "Về kiểm chứng kỹ thuật, bộ kiểm thử tự động đạt 250/250 test cases trên 20 tệp kiểm thử với 0 lỗi và 0 cảnh báo phân tích tĩnh (oxlint trên 92 tệp nguồn). Trên benchmark mô phỏng có đối chứng book-challenge-v1 (KNOWN_BY_CONSTRUCTION, 154 truy vấn đánh giá thuộc 24 họ sách và 6 sách ngoài danh mục, tách hoàn toàn khỏi 12 họ sách phát triển), cấu hình Hybrid đạt F1 = 96,89% (Precision = 100,00%, Recall = 93,97%, FP = 0) trước HITL, vượt trội có ý nghĩa so với Exact-only (+60,27 điểm phần trăm, Bootstrap 95% [58,00; 62,32] pp) và chứng minh rõ đóng góp của Crosswalk (+30,99 pp) cùng ràng buộc miền sách (+4,91 pp). Khi thực hiện phiên duyệt HITL người thật trên 7 đề xuất chờ xác nhận trong 47,33 giây (6,76 giây/ca), F1 tăng lên 99,14%, sai số MAE phân bổ sản phẩm giảm thêm 61,2% (61.363,64 ₫ xuống 23.787,88 ₫) và Điểm chất lượng đầu ra 5 chiều tăng từ mức cơ sở 58,8% lên 90,7% (tương tự tăng từ 57,9% lên 96,4% trên bộ 266 dòng mô phỏng 4 sàn). Khóa luận nêu rõ phạm vi thực nghiệm hiện tại vẫn sử dụng dữ liệu mô phỏng và tổng hợp có kiểm soát do chưa thu thập được log giao dịch doanh nghiệp thật.",
    )
    add_body_paragraph(
        doc,
        "Abstract (English): Multi-channel retail operations generate heterogeneous sales exports whose schemas, date/numeric representations, order statuses, and product identifiers vary across POS and marketplaces. To address header mis-mapping, variant conflation in book retail, and revenue distortion from cancellations or duplicate imports, this thesis designs and evaluates a client-side multi-source sales data integration and quality management system. The pipeline combines six quality-rule groups, a 5-dimension output Data Quality Scorecard (0–100% across validity, timeliness, semantic consistency, uniqueness, and entity-allocation readiness grounded in Wang & Strong and ISO/IEC 25012), a Strategy-Pattern three-tier entity resolution engine with book-domain guards, Human-in-the-Loop (HITL) verification with closed-loop learned Crosswalk export, and contract-audited revenue/inventory reporting. Verification achieves 250/250 passing tests across 20 test suites with zero lint issues. On the held-out challenge benchmark book-challenge-v1 (154 evaluation queries from 24 held-out families plus 6 out-of-catalog titles), Hybrid reaches 100.00% precision and 96.89% F1 pre-HITL. In an operational HITL session resolving all 7 pending proposals in 47.33 s (6.76 s/decision), post-HITL F1 increases to 99.14%, product-level MAE drops by 61.2% (61,363.64 to 23,787.88 VND), and the 5-dimension Data Quality Scorecard improves from 58.8% raw baseline to 90.7% (and from 57.9% to 96.4% on the 266-row 4-channel audit dataset). Because real enterprise transaction logs remain unavailable, findings are explicitly scoped to controlled synthetic and simulated multi-channel datasets.",
        italic=True,
    )

    # ------------------------------------------------------------------
    # CHƯƠNG 1
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "CHƯƠNG 1: MỞ ĐẦU", level=1, page_break_before=True)
    st1 = DocxRenderState("1")
    render_markdown_content(
        doc,
        c1,
        st1,
        table_captions={
            1: "Tổng hợp ba câu hỏi nghiên cứu, giải pháp kỹ thuật và thước đo đánh giá (Nguồn: Nhóm tác giả).",
        },
    )

    # ------------------------------------------------------------------
    # CHƯƠNG 2
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "CHƯƠNG 2: CƠ SỞ LÝ THUYẾT VÀ NGHIÊN CỨU LIÊN QUAN", level=1, page_break_before=True)
    st2 = DocxRenderState("2")
    render_markdown_content(
        doc,
        c2,
        st2,
        table_captions={
            1: "Ví dụ thiết kế kiểm tra quan hệ ánh xạ thuộc tính và bằng chứng cần xác minh (Nguồn: Nhóm tác giả).",
            2: "Tổng hợp các hướng đối chiếu thực thể và vấn đề cần kiểm tra trong đề tài (Nguồn: Nhóm tác giả).",
            3: "Đối chiếu chín công trình nghiên cứu tiêu biểu (1996–2025) và định vị của khóa luận (Nguồn: Nhóm tác giả).",
        },
    )

    # ------------------------------------------------------------------
    # CHƯƠNG 3
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "CHƯƠNG 3: PHƯƠNG PHÁP TÍCH HỢP VÀ XÂY DỰNG GROUND TRUTH", level=1, page_break_before=True)
    st3 = DocxRenderState("3")
    render_markdown_content(
        doc,
        c3,
        st3,
        table_captions={
            1: "Đặc tả mô hình dữ liệu chuẩn đích cho bài toán tích hợp đa nguồn (Nguồn: Nhóm tác giả).",
            2: "Ma trận ánh xạ các trường trọng tâm từ 4 kênh bán hàng (Shopee, TikTok Shop, Lazada, POS) và Danh mục chuẩn (Nguồn: Nhóm tác giả).",
            3: "Quy tắc chuẩn hóa bảy nhóm dữ liệu và xử lý các trường hợp biên (Nguồn: Nhóm tác giả).",
            4: "Hệ thống 15 quy tắc nghiệp vụ cốt lõi cho đối chiếu sách, kiểm soát chất lượng và hạch toán báo cáo (Nguồn: Nhóm tác giả).",
            5: "Mô hình định lượng Bảng điểm chất lượng dữ liệu đầu ra 5 chiều (DQ Scorecard) kế thừa chuẩn Wang & Strong và ISO/IEC 25012 (Nguồn: Nhóm tác giả).",
            6: "Phân tầng ba lớp nhãn Ground Truth phục vụ đánh giá RQ1, RQ2 và RQ3 (Nguồn: Nhóm tác giả).",
        },
    )

    # ------------------------------------------------------------------
    # CHƯƠNG 4
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "CHƯƠNG 4: PHÂN TÍCH, THIẾT KẾ VÀ TRIỂN KHAI HỆ THỐNG", level=1, page_break_before=True)
    st4 = DocxRenderState("4")
    render_markdown_content(
        doc,
        c4,
        st4,
        heading_transform=_transform_c4_heading,
        mermaid_replacements=[
            (FIG_DIR / "fig_4_1_use_case.png", "Hình 4.1: Biểu đồ Use Case tổng quát mô tả các chức năng tương tác chính của hệ thống (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_2_architecture.png", "Hình 4.2: Kiến trúc phân tầng và quan hệ phụ thuộc giữa giao diện, lõi xử lý và hạ tầng đánh giá (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_3_strategy_class.png", "Hình 4.3: Sơ đồ lớp minh họa mẫu Strategy Pattern cho 4 chiến lược đối chiếu thực thể (Nguồn: Nhóm tác giả)."),
            (FIG_DIR / "fig_4_4_hitl_sequence.png", "Hình 4.4: Biểu đồ tuần tự mô tả luồng chạy Pipeline và cơ chế tái tính toán nhất quán sau mỗi quyết định HITL (Nguồn: Nhóm tác giả)."),
        ],
        table_captions={
            1: "Đặc tả năm Use Case chính (UC-01 đến UC-05) của hệ thống tích hợp (Nguồn: Nhóm tác giả).",
            2: "Phân vai các module xử lý cốt lõi trong thư mục src/logic/ (Nguồn: Nhóm tác giả).",
            3: "Phân nhóm 41 cột dữ liệu đầu ra trong hợp đồng getExportData (Nguồn: Nhóm tác giả).",
            4: "Thống kê phạm vi xác minh của 250 test cases trên 20 tệp kiểm thử tự động (Nguồn: Nhóm tác giả).",
        },
    )

    # ------------------------------------------------------------------
    # CHƯƠNG 5
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "CHƯƠNG 5: THỰC NGHIỆM VÀ ĐÁNH GIÁ KẾT QUẢ", level=1, page_break_before=True)
    st5 = DocxRenderState("5")
    c5_before_565, sep_565, c5_from_565 = c5.partition("### 5.6.5")
    render_markdown_content(
        doc,
        c5_before_565,
        st5,
        table_captions={
            1: "Kết quả đối chiếu thực thể trên bộ mô phỏng pilot book-pilot-v1 (387 dòng đánh giá, Nguồn: Nhóm tác giả).",
            2: "Sai lệch MAE báo cáo doanh thu trước và sau xử lý trên bộ pilot book-pilot-v1 (Nguồn: Nhóm tác giả).",
            3: "Kết quả ánh xạ lược đồ đầu vào và chuẩn hóa (RQ1) trên tập đánh giá book-challenge-v1 (154 dòng, Nguồn: Nhóm tác giả).",
            4: "So sánh hiệu năng 10 cấu hình đối chiếu thực thể (RQ2) trên tập đánh giá book-challenge-v1 trước HITL (Nguồn: Nhóm tác giả).",
            5: "Kết quả Paired Cluster Bootstrap (1.000 lần lặp, 30 cụm) so sánh Hybrid với các baseline và ablation (Nguồn: Nhóm tác giả).",
            6: "Phân tích kết quả (TP / FP / FN / Review) theo 12 kịch bản thử thách trên book-challenge-v1 (Nguồn: Nhóm tác giả).",
        },
    )
    add_figure_block(
        doc,
        FIG_DIR / "fig_5_1_rq2_challenge.png",
        "Hình 5.3: So sánh Precision, Recall và F1 giữa các phương pháp đối chiếu trên tập đánh giá book-challenge-v1 (154 truy vấn, trước HITL) (Nguồn: Nhóm tác giả).",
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
                3: "Đối chiếu Bảng điểm chất lượng dữ liệu đầu ra 5 chiều (DQ Scorecard) và 3 rổ hành động trên bộ 266 dòng đa sàn và tập đánh giá book-challenge-v1 (Nguồn: Nhóm tác giả).",
            },
        )

    p_honest = doc.add_paragraph()
    p_honest.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_honest.paragraph_format.left_indent = Cm(0.4)
    p_honest.paragraph_format.right_indent = Cm(0.2)
    p_honest.paragraph_format.line_spacing = 1.35
    p_honest.paragraph_format.space_before = Pt(4)
    p_honest.paragraph_format.space_after = Pt(6)
    set_paragraph_callout_border(p_honest, accent_hex="B45F06", fill_hex="FFF8EB")
    add_formatted_runs(
        p_honest,
        "**Ghi nhận trung thực về phạm vi thực nghiệm:** Các chỉ số F1, MAE và Bảng điểm chất lượng dữ liệu 5 chiều tại Mục 5.1–5.6 được đo trên hai tập dữ liệu tổng hợp có đối chứng (KNOWN_BY_CONSTRUCTION: book-pilot-v1 và book-challenge-v1), kết hợp kiểm toán cài lỗi biết trước trên bộ 266 dòng 4 sàn (auditHuyData.test.jsx) và hai phiên thao tác HITL người thật trên giao diện web (hitl-session-2026-12-01.json và hitl-session-2026-12-02-rerun.json). Do nhóm chưa tiếp cận được log giao dịch thực tế từ doanh nghiệp bên ngoài, chưa suy rộng các con số này cho dữ liệu thị trường ngoài phạm vi thí nghiệm.",
        size_pt=12.0,
    )

    # ------------------------------------------------------------------
    # CHƯƠNG 6
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "CHƯƠNG 6: KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN", level=1, page_break_before=True)
    add_heading_paragraph(doc, "6.1 Kết luận theo câu hỏi nghiên cứu", level=2)
    add_body_paragraph(
        doc,
        "Khóa luận đã hoàn thành phân tích bài toán bán sách đa kênh, thiết kế kiến trúc sáu bước chạy hoàn toàn trên trình duyệt, xây dựng mô hình Bảng điểm chất lượng dữ liệu đầu ra 5 chiều kết hợp cơ chế tích lũy Crosswalk từ vòng lặp HITL và vượt qua toàn bộ 250/250 test cases trên 20 tệp kiểm thử với 0 lỗi và 0 cảnh báo phân tích tĩnh (92 tệp nguồn). Các kết quả định lượng dưới đây được đo trên hai bộ dữ liệu tổng hợp có đối chứng (book-pilot-v1 và book-challenge-v1), bộ kiểm toán 266 dòng đa sàn và phiên duyệt HITL người thật trên giao diện web:",
    )
    add_body_paragraph(
        doc,
        "• Đối với RQ1 (ánh xạ lược đồ và chuẩn hóa): Trên bộ kiểm chứng chuẩn hóa và bộ thử thách book-challenge-v1 (42 quan hệ cột trên 3 nguồn đầu vào, 154 dòng đánh giá), cơ chế từ điển ưu tiên từ khóa tường minh kết hợp chuẩn hóa theo căn cứ ngày tháng đạt F1 ánh xạ 100,00% và tỷ lệ sửa sai giá trị vốn đúng bằng 0,00%. Tuy nhiên, thuật toán hiện dựa vào tên tiêu đề cột nên chưa tự suy luận được khi tiêu đề cột nguồn hoàn toàn xa lạ.",
    )
    add_body_paragraph(
        doc,
        "• Đối với RQ2 (đối chiếu thực thể nhiều tầng, HITL và vòng lặp Crosswalk): Kết quả từ book-challenge-v1 cho thấy kiến trúc Hybrid ba tầng đạt Precision = 100,00%, Recall = 93,97% và F1 = 96,89% trước HITL (FP = 0), cải thiện có ý nghĩa so với Exact-only (+60,27 pp) và Token-only (+34,52 pp). Phép cắt bỏ thành phần khẳng định Crosswalk giúp khắc phục khác biệt mã nội bộ kèm tên rút gọn (+30,99 pp), bộ ràng buộc ngành sách triệt tiêu toàn bộ 12 ca ghép sai về tập/bìa/ngôn ngữ (+4,91 pp), còn hai chốt chặn an toàn bảo toàn ngưỡng FP = 0 trước duyệt. Khi thực hiện phiên duyệt HITL người thật qua giao diện 2 cột trên 7 ca giữ chờ (47,33 giây, trung bình 6,76 giây/quyết định), Recall tăng lên 99,14% (+5,17 pp) và F1 đạt 99,14% (chỉ phát sinh 1 ca chọn nhầm ở CHL-POS-0109 do chưa hiển thị ứng viên cạnh tranh thứ hai và đơn giá nguồn). Cơ chế xuất Crosswalk tích lũy được kiểm chứng khép kín cho phép các cặp mã nội bộ đã duyệt ở Tầng 3 tự động nâng lên khớp Tầng 2 ở kỳ đối soát tiếp theo.",
    )
    add_body_paragraph(
        doc,
        "• Đối với RQ3 (mô hình kiểm soát chất lượng đầu ra 5 chiều và độ tin cậy báo cáo): Việc kết hợp 16 quy tắc kiểm soát 6 nhóm lỗi với Mô hình Bảng điểm chất lượng đầu ra 5 chiều (Q_val, Q_temp, Q_sem, Q_uniq, Q_ready) và phân rã 3 rổ hành động (Đã tự sửa / Cần bạn xem / Đã gắn cờ) đã nâng Điểm chất lượng tổng hợp từ mức cơ sở 57,9% lên 96,4% trên bộ 266 dòng đa sàn (tách đúng 221 lượt tự sửa và chỉ còn 1 cảnh báo cần xem) và từ 58,8% lên 90,7% trên tập Eval book-challenge-v1. Đồng thời, MAE phân bổ theo sản phẩm giảm từ 626.911,76 ₫ xuống 61.363,64 ₫ trước HITL và tiếp tục giảm thêm 61,2% xuống còn 23.787,88 ₫ sau HITL (tổng giảm 26,4 lần so với cộng gộp thô). Khoản chênh lệch còn lại trên kênh POS (175.000 ₫), Lazada (420.000 ₫) và báo cáo tháng (477.500 ₫) phản ánh đúng các bản ghi đang chờ chọn snapshot trùng hoặc bị khuyết giá, số lượng và ngày bất hợp lệ mà hệ thống không tự suy đoán thay con người.",
    )
    add_heading_paragraph(doc, "6.2 Hạn chế còn tồn tại và hướng phát triển", level=2)
    add_body_paragraph(
        doc,
        "Về phạm vi thực nghiệm và vận hành trước khi triển khai rộng ngoài doanh nghiệp: (1) Cần thu thập thêm log đơn hàng đa kênh thực tế đã ẩn danh tại một nhà sách đối tác và áp dụng sổ tay GT-PROTOCOL-BOOK-V2 (Phụ lục A) để đánh giá mức độ khái quát hóa ngoài tập dữ liệu mô phỏng; (2) Thực hiện thêm phiên đánh giá HITL với người dùng ngoài nhóm trên bộ dữ liệu có cả ca phải từ chối để đo mức độ ổn định quyết định.",
    )
    add_body_paragraph(
        doc,
        "Về mặt kỹ thuật dài hạn, hệ thống có thể phát triển thêm: nâng cấp giao diện HITL để hiển thị song song Top-2/Top-3 ứng viên cạnh tranh kèm đơn giá bán của dòng đơn hàng (nhằm phòng ngừa sai sót automation bias như ở ca CHL-POS-0109); hỗ trợ bảng định mức thành phần Combo (BOM) kèm quy tắc phân bổ giá cho từng đầu sách con; nâng cấp cơ chế suy luận schema dựa trên mẫu giá trị cột; bổ sung thuật toán Hungarian tối ưu toàn cục cho trường hợp thiếu Catalog; và áp dụng kỹ thuật Blocking hoặc Web Worker khi quy mô danh mục vượt ngưỡng hàng chục nghìn mã.",
    )

    # ------------------------------------------------------------------
    # TÀI LIỆU THAM KHẢO (Chuẩn IEEE, tách Tiếng Việt / Tiếng Anh, alphabet)
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "TÀI LIỆU THAM KHẢO", level=1, page_break_before=True)
    add_body_paragraph(doc, "Tài liệu tiếng Việt", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, space_after_pt=6)
    vi_refs = [
        "[1] Khoa Hệ thống Thông tin, Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM, “Mẫu mới biểu mẫu khóa luận tốt nghiệp,” ngày 06/04/2020. [Trực tuyến]. Địa chỉ: https://httt.uit.edu.vn/mau-moi-bieu-mau-khoa-luan-tot-nghiep/ [Truy cập: 20/11/2026].",
        "[2] Khoa Hệ thống Thông tin, Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM, Phụ lục 2: Hình thức trình bày Khóa luận tốt nghiệp (tài liệu hướng dẫn HinhThucTrinhBayKLTN.docx), TP. Hồ Chí Minh, 2020.",
        "[3] Trần Thanh Huy và Phạm Anh Quốc, Đề cương chi tiết KLTN và đặc tả hợp đồng dữ liệu bán hàng đa nguồn (sales-contract-v2-2026-10-26), Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM, tài liệu nội bộ, 2026.",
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
        "[4] Konda, P., Das, S., Suganthan G. C., P., Doan, A., Ardalan, A., Ballard, J. R., Li, H., Panahi, F., Zhang, H., Naughton, J. F., Prasad, S., Krishnan, G., Deep, R., and Raghavendra, V., “Magellan: Toward Building Entity Matching Management Systems,” Proceedings of the VLDB Endowment, vol. 9, no. 12, pp. 1197–1208, 2016, doi: 10.14778/2994509.2994535. [Online]. Available: https://www.vldb.org/pvldb/vol9/p1197-konda.pdf",
        "[5] Köpcke, H., Thor, A., and Rahm, E., “Evaluation of Entity Resolution Approaches on Real-World Match Problems,” Proceedings of the VLDB Endowment, vol. 3, no. 1–2, pp. 484–493, 2010, doi: 10.14778/1920841.1920904. [Online]. Available: https://vldb.org/pvldb/vol3/E04.pdf",
        "[6] Koutras, C., Siachamis, G., Ionescu, A., Psarakis, K., Brons, J., Fragkoulis, M., Lofi, C., Bonifati, A., and Katsifodimos, A., “Valentine: Evaluating Matching Techniques for Dataset Discovery,” in Proceedings of the IEEE 37th International Conference on Data Engineering (ICDE), 2021, pp. 468–479, doi: 10.1109/ICDE51399.2021.00047.",
        "[7] Lazada Seller Center, “GetOrderItems,” API v1.0 Documentation. [Online]. Available: https://lazada-sellercenter.readme.io/docs/getorderitems [Accessed: Nov. 20, 2026].",
        "[8] Li, P., Rao, X., Blase, J., Zhang, Y., Chu, X., and Zhang, C., “CleanML: A Study for Evaluating the Impact of Data Cleaning on ML Classification Tasks,” in Proceedings of the IEEE 37th International Conference on Data Engineering (ICDE), 2021, pp. 13–24, doi: 10.1109/ICDE51399.2021.00009.",
        "[9] Li, Y., Li, J., Suhara, Y., Doan, A., and Tan, W.-C., “Deep Entity Matching with Pre-Trained Language Models,” Proceedings of the VLDB Endowment, vol. 14, no. 1, pp. 50–60, 2020, doi: 10.14778/3421424.3421431.",
        "[10] Mudgal, S., Li, H., Rekatsinas, T., Doan, A., Park, Y., Krishnan, G., Deep, R., Arcaute, E., and Raghavendra, V., “Deep Learning for Entity Matching: A Design Space Exploration,” in Proceedings of the 2018 International Conference on Management of Data (SIGMOD), 2018, pp. 19–34, doi: 10.1145/3183713.3196926.",
        "[11] Open Library, “Developer Center / APIs / Books API.” [Online]. Available: https://openlibrary.org/dev/docs/api/books [Accessed: Nov. 20, 2026].",
        "[12] Peeters, R., Steiner, A., and Bizer, C., “Entity Matching using Large Language Models,” in Proceedings of the 28th International Conference on Extending Database Technology (EDBT), 2025, pp. 529–541, doi: 10.48786/edbt.2025.42. [Online]. Available: https://openproceedings.org/2025/conf/edbt/paper-81.pdf",
        "[13] Rahm, E. and Bernstein, P. A., “A Survey of Approaches to Automatic Schema Matching,” The VLDB Journal, vol. 10, no. 4, pp. 334–350, 2001, doi: 10.1007/s007780100057.",
        "[14] TikTok Shop Academy, “Exporting Orders,” Seller Center Vietnam. [Online]. Available: https://seller-vn.tiktok.com/university/essay?default_language=vi-VN&knowledge_id=885076015728386 [Accessed: Nov. 20, 2026].",
        "[15] Wang, R. Y. and Strong, D. M., “Beyond Accuracy: What Data Quality Means to Data Consumers,” Journal of Management Information Systems, vol. 12, no. 4, pp. 5–33, 1996, doi: 10.1080/07421222.1996.11518099.",
        "[16] ISO/IEC, “ISO/IEC 25012:2008 Software engineering — Software product Quality Requirements and Evaluation (SQuaRE) — Data quality model,” International Organization for Standardization, Geneva, Switzerland, 2008.",
    ]
    for ref in en_refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Cm(0.85)
        p.paragraph_format.first_line_indent = Cm(-0.85)
        add_formatted_runs(p, ref, size_pt=13, keep_external_urls=True)

    # ------------------------------------------------------------------
    # PHỤ LỤC A
    # ------------------------------------------------------------------
    add_heading_paragraph(doc, "PHỤ LỤC A: GIAO THỨC VÀ SỔ TAY GÁN NHÃN GROUND TRUTH (GT-PROTOCOL-BOOK-V2)", level=1, page_break_before=True)
    st_a = DocxRenderState("A")
    render_markdown_content(
        doc,
        app_a,
        st_a,
        heading_transform=_transform_appendix_heading,
        table_captions={
            1: "Định nghĩa ba lớp nhãn RQ2 (MATCH, NO_MATCH, UNDETERMINED) và yêu cầu bằng chứng (Nguồn: Nhóm tác giả).",
            2: "Quy tắc phân xử năm trường hợp đặc thù của ngành sách (Nguồn: Nhóm tác giả).",
        },
    )

    for st in (st1, st2, st3, st4, st5, st_a):
        all_figures.extend(st.figures_catalog)
        all_tables.extend(st.tables_catalog)
    return all_figures, all_tables


def build_thesis_docx():
    # Pass 1 on an in-memory doc to harvest exact Hình X.Y & Bảng X.Y captions
    probe_doc = docx.Document()
    figures_list, tables_list = _render_thesis_body_sections(probe_doc)

    # Pass 2: Build clean formatted Word document with Section 0 (Covers), Section 1 (Front matter), Section 2 (Main body)
    doc = docx.Document()
    enable_update_fields_on_open(doc)
    configure_style_fonts(doc.styles["Normal"], "Times New Roman", 13, bold=False)
    configure_style_fonts(doc.styles["Heading 1"], "Times New Roman", 14, bold=True)
    configure_style_fonts(doc.styles["Heading 2"], "Times New Roman", 13, bold=True)
    configure_style_fonts(doc.styles["Heading 3"], "Times New Roman", 13, bold=True)

    # Section 0: Cover & Sub-cover (NO page numbers)
    sec0 = doc.sections[0]
    set_section_page_setup(sec0, top_cm=2.0, bottom_cm=2.0, left_cm=2.0, right_cm=2.0, page_number_start=None)
    _add_cover_frame(doc, is_subcover=False)
    doc.add_page_break()
    _add_cover_frame(doc, is_subcover=True)

    # Section 1: Front matter (3.0 / 3.5 / 3.5 / 2.0 cm, NO page numbers)
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_page_setup(sec1, top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=None)

    def _front_title(text: str, page_break_before: bool = False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.page_break_before = page_break_before
        r = p.add_run(text)
        set_run_font(r, "Times New Roman", 14, bold=True)
        return p

    # 1.1 Thông tin Hội đồng
    _front_title("THÔNG TIN HỘI ĐỒNG CHẤM KHÓA LUẬN TỐT NGHIỆP", page_break_before=False)
    add_body_paragraph(doc, f"Đề tài: {OFFICIAL_VI_TITLE}", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True)
    add_body_paragraph(doc, "Sinh viên thực hiện: Trần Thanh Huy (MSSV: 23520649) – Phạm Anh Quốc (MSSV: 23521307)", align=WD_ALIGN_PARAGRAPH.LEFT)
    add_styled_table(
        doc,
        headers=["STT", "Vai trò trong Hội đồng", "Họ và tên", "Học hàm / Học vị", "Đơn vị công tác"],
        rows=[
            ["1", "Chủ tịch Hội đồng", "[Cập nhật theo Quyết định Hội đồng]", "...", "Khoa HTTT – UIT"],
            ["2", "Ủy viên – Thư ký", "[Cập nhật theo Quyết định Hội đồng]", "...", "Khoa HTTT – UIT"],
            ["3", "Cán bộ phản biện", "[Cập nhật theo Quyết định Hội đồng]", "...", "Khoa HTTT – UIT"],
            ["4", "Ủy viên", "[Cập nhật theo Quyết định Hội đồng]", "...", "..."],
            ["5", "Giảng viên hướng dẫn", "Tạ Việt Phương", "Thạc sĩ", "Khoa HTTT – UIT"],
        ],
        col_widths_cm=[1.2, 4.0, 4.5, 2.8, 3.0],
        font_size_pt=11.5,
    )

    # 1.2 Lời cảm ơn
    _front_title("LỜI CẢM ƠN", page_break_before=True)
    add_body_paragraph(
        doc,
        "Nhóm thực hiện đề tài xin gửi lời cảm ơn chân thành đến Ban Giám hiệu Trường Đại học Công nghệ Thông tin – Đại học Quốc gia TP. Hồ Chí Minh và quý Thầy, Cô Khoa Hệ thống Thông tin đã tận tình giảng dạy, truyền đạt kiến thức chuyên môn và tạo điều kiện thuận lợi cho nhóm trong suốt thời gian học tập và nghiên cứu.",
    )
    add_body_paragraph(
        doc,
        "Đặc biệt, nhóm xin bày tỏ lòng biết ơn sâu sắc đến ThS. Tạ Việt Phương – giảng viên hướng dẫn trực tiếp đề tài – đã luôn theo sát, góp ý thẳng thắn về phương pháp thực nghiệm, thiết kế Ground Truth và cấu trúc khoa học của khóa luận.",
    )

    # 1.3 Mục lục
    _front_title("MỤC LỤC", page_break_before=True)
    toc_p = doc.add_paragraph()
    toc_p.paragraph_format.line_spacing = 1.5
    add_field(toc_p, r'TOC \o "1-3" \h \z \u', size_pt=13)

    # 1.4 Danh mục hình
    _front_title("DANH MỤC HÌNH", page_break_before=True)
    for fig_cap in figures_list:
        add_body_paragraph(doc, fig_cap, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=12.5, space_after_pt=5)

    # 1.5 Danh mục bảng
    _front_title("DANH MỤC BẢNG", page_break_before=True)
    for tbl_cap in tables_list:
        add_body_paragraph(doc, tbl_cap, align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=12.5, space_after_pt=5)

    # 1.6 Danh mục từ viết tắt (alphabet A-Z per HinhThucTrinhBayKLTN.docx; loại bỏ từ xuất hiện 0-2 lần)
    _front_title("DANH MỤC TỪ VIẾT TẮT", page_break_before=True)
    abbr_rows = [
        ["API", "Application Programming Interface", "Giao diện lập trình ứng dụng"],
        ["BOM", "Bill of Materials", "Bảng định mức thành phần cấu tạo Combo/Bộ sách"],
        ["CSV", "Comma-Separated Values", "Định dạng tệp văn bản phân tách trường bằng dấu phẩy"],
        ["DMY", "Day–Month–Year", "Định dạng ngày–tháng–năm"],
        ["DQ", "Data Quality", "Chất lượng dữ liệu"],
        ["FN", "False Negative", "Âm tính giả (bỏ sót liên kết đúng trong Catalog)"],
        ["FP", "False Positive", "Dương tính giả (liên kết sai sản phẩm hoặc nhận nhầm sách ngoài danh mục)"],
        ["FR1–FR8", "Functional Requirements 1–8", "Tám nhóm yêu cầu chức năng của hệ thống"],
        ["GT", "Ground Truth", "Tập nhãn chuẩn độc lập dùng để đối chiếu và chấm điểm"],
        ["HITL", "Human-in-the-Loop", "Cơ chế có con người xác nhận và phản hồi trong vòng lặp xử lý"],
        ["ID", "Identifier", "Mã định danh"],
        ["ISBN", "International Standard Book Number", "Mã số sách tiêu chuẩn quốc tế"],
        ["ISO", "International Organization for Standardization", "Tổ chức Tiêu chuẩn hóa Quốc tế (chuẩn ngày giờ ISO 8601)"],
        ["JSON", "JavaScript Object Notation", "Định dạng trao đổi dữ liệu có cấu trúc khóa–giá trị"],
        ["KPI", "Key Performance Indicator", "Chỉ số đo lường hiệu quả hoạt động"],
        ["MAE", "Mean Absolute Error", "Sai số tuyệt đối trung bình dùng đánh giá chênh lệch báo cáo (RQ3)"],
        ["MDY", "Month–Day–Year", "Định dạng tháng–ngày–năm"],
        ["NCC", "Nhà cung cấp", "Mã hoặc tên đơn vị cung cấp hàng hóa"],
        ["NFC", "Normalization Form Canonical Composition", "Dạng chuẩn hóa dựng sẵn tổ hợp ký tự Unicode cho tiếng Việt"],
        ["NXB", "Nhà xuất bản", "Đơn vị xuất bản ấn phẩm sách"],
        ["POS", "Point of Sale", "Hệ thống quản lý bán hàng tại quầy / cửa hàng trực tiếp"],
        ["RQ1–RQ3", "Research Questions 1–3", "Ba câu hỏi nghiên cứu trọng tâm của khóa luận"],
        ["SKU", "Stock Keeping Unit", "Mã đơn vị quản lý tồn kho / mã hàng hóa nội bộ"],
        ["TF-IDF", "Term Frequency – Inverse Document Frequency", "Phương pháp biểu diễn trọng số từ ngữ theo tần suất nghịch đảo tài liệu"],
        ["TN", "True Negative", "Âm tính đúng (giữ đúng trạng thái không liên kết với sách ngoài danh mục)"],
        ["TP", "True Positive", "Dương tính đúng (liên kết chính xác mã thực thể mục tiêu)"],
        ["UTF-8", "8-bit Unicode Transformation Format", "Bảng mã hóa ký tự Unicode phổ biến hỗ trợ đầy đủ tiếng Việt"],
    ]
    add_styled_table(
        doc,
        headers=["Từ viết tắt", "Thuật ngữ đầy đủ", "Giải nghĩa áp dụng trong khóa luận"],
        rows=abbr_rows,
        col_widths_cm=[2.6, 5.2, 7.7],
        font_size_pt=11.5,
    )

    # Section 2: Main Thesis Content (Page numbering starts at 1, Arabic centered; margins 3.0/3.5/3.5/2.0)
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    set_section_page_setup(sec2, top_cm=3.0, bottom_cm=3.5, left_cm=3.5, right_cm=2.0, page_number_start=1)
    _render_thesis_body_sections(doc, is_final_pass=True)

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
    generate_all_figures()
    thesis_meta = build_thesis_docx()
    midterm_meta = build_midterm_docx()
    briefing_meta = build_advisor_briefing_docx()
    print(json.dumps({"status": "DOCX_BUILD_COMPLETED", "thesis": thesis_meta, "midterm": midterm_meta, "briefing": briefing_meta}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()