import os
import zipfile
from xml.sax.saxutils import escape

OUT_PATH = os.path.join("docs", "Phan_Bo_Sung_Hoc_Thuat_Chuyen_Sau_RQ1_RQ2_RQ3.docx")


def p(text, bold=False, italic=False, size=22, color="0F172A", space_after=100, space_before=0, align=None):
    p_pr = []
    if align:
        p_pr.append(f'<w:jc w:val="{align}"/>')
    p_pr.append(f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="276" w:lineRule="auto"/>')

    r_pr = ['<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>']
    if bold:
        r_pr.append("<w:b/>")
    if italic:
        r_pr.append("<w:i/>")
    r_pr.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    if color:
        r_pr.append(f'<w:color w:val="{color}"/>')

    return (
        f'<w:p><w:pPr>{"".join(p_pr)}</w:pPr>'
        f'<w:r>{"".join(r_pr)}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    )


def bullet(lead, body):
    return (
        '<w:p>'
        '<w:pPr><w:ind w:left="360" w:hanging="180"/>'
        '<w:spacing w:before="0" w:after="70" w:line="276" w:lineRule="auto"/></w:pPr>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/><w:t xml:space="preserve">• </w:t></w:r>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:b/><w:sz w:val="22"/><w:szCs w:val="22"/>'
        f'<w:t xml:space="preserve">{escape(lead)}</w:t></w:r>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/>'
        f'<w:t xml:space="preserve">{escape(body)}</w:t></w:r>'
        '</w:p>'
    )


def table(headers, rows, col_widths, right_align_cols=None, font_size=18):
    right_align_cols = set(right_align_cols or [])
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths)
    tbl_pr = (
        '<w:tblPr><w:tblW w:w="9360" w:type="dxa"/>'
        '<w:tblBorders>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="60" w:type="dxa"/><w:left w:w="80" w:type="dxa"/>'
        '<w:bottom w:w="60" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr>'
    )

    def make_row(cells, is_header=False, highlight=False):
        tr_pr = "<w:trPr><w:tblHeader/></w:trPr>" if is_header else ""
        tcs = []
        for idx, val in enumerate(cells):
            shd = '<w:shd w:val="clear" w:color="auto" w:fill="1E3A8A"/>' if is_header else (
                '<w:shd w:val="clear" w:color="auto" w:fill="EFF6FF"/>' if highlight else ""
            )
            jc = "center" if is_header else ("right" if idx in right_align_cols else "left")
            color = "FFFFFF" if is_header else "0F172A"
            bold = is_header or highlight
            tcs.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{col_widths[idx]}" w:type="dxa"/>{shd}<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:jc w:val="{jc}"/><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
                f'<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
                f'{"<w:b/>" if bold else ""}<w:sz w:val="{font_size}"/><w:szCs w:val="{font_size}"/><w:color w:val="{color}"/>'
                f'<w:t xml:space="preserve">{escape(str(val))}</w:t></w:r></w:p></w:tc>'
            )
        return f"<w:tr>{tr_pr}{''.join(tcs)}</w:tr>"

    tr_xml = [make_row(headers, is_header=True)]
    for r in rows:
        is_hl = isinstance(r, tuple)
        tr_xml.append(make_row(r[0] if is_hl else r, highlight=is_hl))
    return f'<w:tbl>{tbl_pr}<w:tblGrid>{grid}</w:tblGrid>{"".join(tr_xml)}</w:tbl>' + p("", space_after=80)


def build_body():
    parts = []
    parts.append(p("PHẦN BỔ SUNG HỌC THUẬT CHUYÊN SÂU (RQ1, RQ2, RQ3)", bold=True, size=28, color="1E3A8A", align="center", space_after=60))
    parts.append(p("Phục vụ viết Chương 5 KLTN & Giải trình Hội đồng (Trích xuất từ benchmark book-challenge-v1)", italic=True, size=22, color="475569", align="center", space_after=160))

    # Section 1
    parts.append(p("1. Thiết lập thực nghiệm & Chống rò rỉ dữ liệu (Data Leakage Control)", bold=True, size=25, color="1E3A8A", space_after=80))
    parts.append(bullet("Tách tập dữ liệu tuyệt đối: ", "Benchmark book-challenge-v1 tách riêng 12 họ sách tập phát triển (development: 77 dòng) và 24 họ sách + 6 sách ngoài Catalog tập đánh giá (evaluation: 154 dòng, 30 clusters)."))
    parts.append(bullet("Tinh chỉnh tham số khách quan cho Baseline: ", "Tham số của TFIDF_DEV_TUNED (fuzzyHighThreshold = 95, fuzzyConfirmThreshold = 95) được chọn riêng trên tập development (Dev F1 = 32.50%, Dev FP = 8) trước khi đánh giá trên tập evaluation."))

    # Section 2: Ablation
    parts.append(p("2. Thí nghiệm bóc tách thành phần (Ablation Study - RQ2)", bold=True, size=25, color="000000", space_before=140, space_after=80))
    parts.append(p("Bảng 1. Đánh giá đầy đủ 10 phương pháp (Baseline, HYBRID và các biến thể Ablation) trên 154 queries (trước HITL)", bold=True, size=20, space_after=60))
    parts.append(table(
        ["Phương pháp", "TP", "FP", "FN", "TN", "Prec %", "Rec %", "F1 %", "Auto", "Rev", "Unres", "Calls", "ms"],
        [
            ["EXACT_GUARDED", "26", "0", "90", "38", "100.00", "22.41", "36.62", "26", "0", "128", "0", "7.89"],
            ["TOKEN_TITLE_ONLY", "58", "12", "58", "26", "82.86", "50.00", "62.37", "70", "26", "58", "9240", "1595.74"],
            ["TOKEN_GUARDED", "57", "0", "59", "38", "100.00", "49.14", "65.90", "57", "7", "90", "4670", "1245.46"],
            ["TFIDF_TITLE_ONLY", "25", "16", "91", "22", "60.98", "21.55", "31.85", "41", "55", "58", "9240", "23.85"],
            ["TFIDF_DEV_TUNED", "25", "16", "91", "22", "60.98", "21.55", "31.85", "41", "54", "59", "9240", "24.79"],
            (["HYBRID (Đề xuất)", "109", "0", "7", "38", "100.00", "93.97", "96.89", "109", "7", "38", "2556", "817.54"], True),
            ["HYBRID_NO_CROSSWALK", "57", "0", "59", "38", "100.00", "49.14", "65.90", "57", "7", "90", "4644", "1201.91"],
            ["HYBRID_NO_BOOK_GUARDS", "109", "12", "7", "26", "90.08", "93.97", "91.98", "121", "27", "6", "4560", "973.60"],
            ["HYBRID_NO_IDENTITY_REVIEW", "110", "0", "6", "38", "100.00", "94.83", "97.35", "110", "6", "38", "2556", "697.85"],
            ["HYBRID_NO_MARGIN", "111", "1", "5", "38", "99.11", "95.69", "97.37", "112", "4", "38", "2556", "682.09"],
        ],
        col_widths=[2260, 420, 420, 420, 420, 740, 700, 700, 520, 500, 580, 680, 1000],
        right_align_cols=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
        font_size=16,
    ))
    parts.append(bullet("Vai trò tầng Crosswalk: ", "Bỏ Crosswalk (HYBRID_NO_CROSSWALK) làm F1 giảm từ 96.89% xuống 65.90% (-30.99 pp) và tăng số lượt so khớp chuỗi từ 2.556 lên 4.644."))
    parts.append(bullet("Vai trò Book Guards: ", "Bỏ quy tắc bảo vệ sách (HYBRID_NO_BOOK_GUARDS) làm phát sinh 12 lỗi ghép nhầm (FP = 12), kéo Precision từ 100.00% xuống 90.08% và đẩy hàng đợi Review từ 7 lên 27."))
    parts.append(bullet("Vai trò Margin Guard: ", "Bỏ ngưỡng chênh lệch giữa 2 ứng viên đứng đầu (HYBRID_NO_MARGIN) làm phát sinh 1 lỗi ghép nhầm (FP = 1)."))

    # Section 3: Bootstrap
    parts.append(p("3. Kiểm định ý nghĩa thống kê — Paired Cluster Bootstrap (RQ2)", bold=True, size=25, color="1E3A8A", space_before=140, space_after=80))
    parts.append(p("Bảng 2. Kết quả Paired Cluster Bootstrap (1.000 lần lặp, phân tầng trong/ngoài Catalog trên 30 clusters)", bold=True, size=20, space_after=60))
    parts.append(table(
        ["Cặp so sánh", "Chênh lệch điểm F1", "Khoảng tin cậy 95% (CI)", "Số clusters"],
        [
            (["HYBRID vs EXACT_GUARDED", "+60.27 pp", "[58.00, 62.32] pp", "30"], True),
            ["HYBRID vs TOKEN_TITLE_ONLY", "+34.52 pp", "[29.98, 39.20] pp", "30"],
            ["HYBRID vs TOKEN_GUARDED", "+30.99 pp", "[28.32, 33.91] pp", "30"],
            ["HYBRID vs TFIDF_DEV_TUNED", "+65.04 pp", "[52.39, 80.86] pp", "30"],
            ["HYBRID vs HYBRID_NO_CROSSWALK", "+30.99 pp", "[28.32, 33.91] pp", "30"],
            ["HYBRID vs HYBRID_NO_BOOK_GUARDS", "+4.91 pp", "[1.74, 8.00] pp", "30"],
            ["HYBRID vs HYBRID_NO_IDENTITY_REVIEW", "-0.46 pp", "[-1.39, 0.00] pp", "30"],
            ["HYBRID vs HYBRID_NO_MARGIN", "-0.48 pp", "[-1.96, 0.90] pp", "30"],
        ],
        col_widths=[3600, 1800, 2460, 1500],
        right_align_cols=[1, 3],
        font_size=18,
    ))

    # Section 4: Hard Scenarios
    parts.append(p("4. Phân tích lỗi chi tiết theo 12 kịch bản khó (TP / FP / FN / Review)", bold=True, size=25, color="1E3A8A", space_before=140, space_after=80))
    parts.append(p("Bảng 3. Phân rã kết quả theo từng kịch bản thách thức trong tập evaluation (154 dòng)", bold=True, size=20, space_after=60))
    parts.append(table(
        ["Kịch bản", "Số dòng", "Exact", "Token-Only", "No-Crosswalk", "No-Guards", "HYBRID (Full)"],
        [
            ["exact_clean", "13", "13/0/0/0", "13/0/0/0", "13/0/0/0", "13/0/0/0", "13/0/0/0"],
            ["exact_formatted_id", "13", "13/0/0/0", "13/0/0/0", "13/0/0/0", "13/0/0/0", "13/0/0/0"],
            ["crosswalk_short_title", "48", "0/0/48/0", "0/0/48/0", "0/0/48/0", "48/0/0/0", "48/0/0/0"],
            ["crosswalk_source_scoped", "4", "0/0/4/0", "0/0/4/0", "0/0/4/0", "4/0/0/0", "4/0/0/0"],
            ["fuzzy_noisy_title", "24", "0/0/24/0", "24/0/0/0", "24/0/0/0", "24/0/0/0", "24/0/0/0"],
            ["binding_omitted", "4", "0/0/4/0", "1/0/3/3", "0/0/4/4", "0/0/4/4", "0/0/4/4"],
            ["ambiguous_sibling_margin", "4", "0/0/4/0", "1/0/3/3", "1/0/3/3", "1/0/3/3", "1/0/3/3"],
            ["hard_negative_volume", "8", "0/0/0/0", "0/8/0/0", "0/0/0/0", "0/8/0/0", "0/0/0/0"],
            ["hard_negative_binding", "12", "0/0/0/0", "0/2/0/10", "0/0/0/0", "0/2/0/10", "0/0/0/0"],
            ["hard_negative_language", "6", "0/0/0/0", "0/2/0/4", "0/0/0/0", "0/2/0/4", "0/0/0/0"],
            ["hard_negative_combo", "6", "0/0/0/0", "0/0/0/6", "0/0/0/0", "0/0/0/6", "0/0/0/0"],
            ["outside_catalog", "6", "0/0/0/0", "0/0/0/0", "0/0/0/0", "0/0/0/0", "0/0/0/0"],
        ],
        col_widths=[2360, 800, 1240, 1240, 1240, 1240, 1240],
        right_align_cols=[1],
        font_size=16,
    ))

    # Section 5: HITL & RQ3 detail
    parts.append(p("5. Nhật ký hậu kiểm HITL và Đối soát hợp đồng RQ3", bold=True, size=25, color="000000", space_before=140, space_after=80))
    parts.append(bullet("Phiên HITL trên book-challenge-v1 (hitl-session-2026-12-01.json và bản lặp 12-02-rerun): ", "7/7 đề xuất NEEDS_CONFIRMATION được xử lý hoàn tất trong 47,33 giây (phiên đầu, 6,76 giây/ca) và 20,75 giây (phiên lặp lại, 2,96 giây/ca), nâng F1 từ 96,89% lên 99,14% (TP = 115, FP = 1, FN = 1, TN = 38) và giữ nguyên 38 dòng ngoài Catalog không ép ghép."))
    parts.append(bullet("Chi tiết MAE trên book-challenge-v1 (RQ3): ", "Bao_Cao_Kenh giảm từ 395.000 đ xuống 198.333,33 đ (3 kênh); Bao_Cao_San_Pham giảm từ 626.911,76 đ xuống 61.363,64 đ trước HITL (-90,2%) và tiếp tục giảm xuống 23.787,88 đ sau HITL (-96,2%); sai lệch đối soát hợp đồng quan sát (observedContract) = 0 đ; phần chưa phân bổ tháng (Bao_Cao_Thang) = 477.500 đ (2 nhóm)."))

    # Section 6: Limitations
    parts.append(p("6. Giới hạn phạm vi & Đe dọa tính hợp lệ (Threats to Validity)", bold=True, size=25, color="1E3A8A", space_before=140, space_after=80))
    parts.append(bullet("Dữ liệu tổng hợp có kiểm soát: ", "Bộ book-challenge-v1 là dữ liệu tổng hợp (KNOWN_BY_CONSTRUCTION) và bộ sample-data/ là dữ liệu mô phỏng kiểm thử, không phải dữ liệu giao dịch thật do doanh nghiệp cung cấp."))
    parts.append(bullet("Tính đặc thù miền (Domain Specificity): ", "Các bộ guard (tập, bìa cứng/mềm, ngôn ngữ, tái bản, combo) được thiết kế chuyên biệt cho ngành sách; khi mở rộng sang ngành khác cần bổ sung tập thuộc tính tương ứng."))
    parts.append(bullet("Phụ thuộc Crosswalk & Từ điển cột khi sang tập mới: ", "Nếu tập dữ liệu mới có tên cột lạ hoặc nhiều SKU riêng chưa có Crosswalk, hệ thống cần cập nhật ánh xạ/từ điển và chạy 1 vòng HITL để tích lũy Crosswalk."))

    return "".join(parts)


CONTENT_TYPES_XML = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>'''

RELS_XML = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:body>{build_body()}'
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="1000" w:right="1000" w:bottom="1000" w:left="1100" w:header="708" w:footer="708" w:gutter="0"/>'
        '</w:sectPr></w:body></w:document>'
    )
    with zipfile.ZipFile(OUT_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", RELS_XML)
        zf.writestr("word/document.xml", doc_xml.encode("utf-8"))
    print(f"Created {OUT_PATH} ({os.path.getsize(OUT_PATH)} bytes)")


if __name__ == "__main__":
    main()
