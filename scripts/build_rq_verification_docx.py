import os
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

OUT_PATH = os.path.join("docs", "Kiểm chứng 3 câu hỏi nghiên cứu.docx")


def set_run(run, size_pt=12, bold=False, italic=False, color=RGBColor(0, 0, 0)):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        r_fonts.set(qn(f"w:{attr}"), "Times New Roman")


def add_para(doc, text="", size_pt=12, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=4):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.2
    if text:
        r = p.add_run(text)
        set_run(r, size_pt=size_pt, bold=bold, italic=italic)
    return p


def add_bullet(doc, lead, body, size_pt=11.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6)
    pf.first_line_indent = Cm(-0.35)
    pf.space_before = Pt(0)
    pf.space_after = Pt(3.5)
    pf.line_spacing = 1.18
    set_run(p.add_run("- "), size_pt=size_pt)
    set_run(p.add_run(lead), size_pt=size_pt, bold=True)
    set_run(p.add_run(body), size_pt=size_pt)
    return p


def style_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="334155"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="94A3B8"/>'
        '</w:tblBorders>'
    )
    tbl_pr.append(borders)


def shade_cell(cell, hex_fill):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_fill}"/>')
    )


def set_cell_margins(cell, top=55, bottom=55, left=90, right=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_pr.append(
        parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="{top}" w:type="dxa"/>'
            f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
            f'<w:left w:w="{left}" w:type="dxa"/>'
            f'<w:right w:w="{right}" w:type="dxa"/>'
            '</w:tcMar>'
        )
    )


def add_table(doc, headers, rows, col_widths_cm, right_align_cols=None, font_size=10):
    right_align_cols = set(right_align_cols or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    style_table_borders(tbl)

    def fill_row(row_obj, cells, is_header=False, highlight=False):
        tr_pr = row_obj._tr.get_or_add_trPr()
        tr_pr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_header:
            tr_pr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        for idx, val in enumerate(cells):
            c = row_obj.cells[idx]
            c.width = Cm(col_widths_cm[idx])
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(c)
            if is_header:
                shade_cell(c, "E2E8F0")
            elif highlight:
                shade_cell(c, "F1F5F9")
            p = c.paragraphs[0]
            p.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER if is_header else (
                    WD_ALIGN_PARAGRAPH.RIGHT if idx in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
                )
            )
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.1
            r = p.add_run(str(val))
            set_run(r, size_pt=font_size, bold=is_header or (highlight and idx == 0))

    fill_row(tbl.rows[0], headers, is_header=True)
    for r_idx, r_data in enumerate(rows):
        is_hl = isinstance(r_data, tuple)
        fill_row(tbl.rows[r_idx + 1], r_data[0] if is_hl else r_data, highlight=is_hl)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(3)


def main():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc = Document()

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(1.8)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    add_para(doc, "ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", size_pt=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=1)
    add_para(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN - KHOA HỆ THỐNG THÔNG TIN", size_pt=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    add_para(doc, "TÓM TẮT KIỂM CHỨNG 3 CÂU HỎI NGHIÊN CỨU KHÓA LUẬN TỐT NGHIỆP", size_pt=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=3)
    add_para(doc, "Đề tài (QĐ 1264/QĐ-ĐHCNTT): Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn", size_pt=11.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_para(doc, "SVTH: Trần Thanh Huy (23520649), Phạm Anh Quốc (23521307) | GVHD: ThS. Tạ Việt Phương", size_pt=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

    add_para(doc, "1. Phạm vi và bộ dữ liệu kiểm chứng", size_pt=12.5, bold=True, space_before=4, space_after=3)
    add_bullet(
        doc,
        "Bộ thử thách book-challenge-v1 (dữ liệu tổng hợp có đáp án gốc trước khi chèn nhiễu): ",
        "Tách rời tuyệt đối theo họ sách giữa 12 họ tập phát triển (77 dòng) và 24 họ cùng 6 sách ngoài danh mục thuộc tập đánh giá (154 dòng, 30 cụm), kèm 2 biên bản duyệt HITL người thật trên giao diện web (hitl-session-2026-12-01.json và hitl-session-2026-12-02-rerun.json)."
    )
    add_bullet(
        doc,
        "Bộ 5 tệp mô phỏng đa sàn (sample-data/): ",
        "Gồm 266 dòng đơn hàng từ Don_Hang_Shopee.xlsx (100 dòng, 44 cột), Don_Hang_TikTok_Shop.xlsx (33 dòng, 38 cột), Don_Hang_Lazada.xlsx (33 dòng, 34 cột), Hoa_Don_Cua_Hang.xlsx (100 dòng, 10 cột) và Danh_Muc_Sach_Chuan.xlsx (57 đầu sách, 9 cột). Các kịch bản lỗi trong Ground Truth/ (405 kịch bản) được rút trích độc lập từ ô Excel thô và quy tắc hợp đồng BR-01..BR-15, không dùng đầu ra của hệ thống để tự chấm chính mình."
    )
    add_bullet(
        doc,
        "Bộ dữ liệu thử nghiệm bước đầu book-pilot-v1: ",
        "Gồm 570 dòng dùng để kiểm chứng khả năng vận hành đầu cuối và tính toàn vẹn hợp đồng hạch toán trước khi thiết kế book-challenge-v1."
    )

    add_para(doc, "2. RQ1: Hiệu quả ánh xạ lược đồ và chuẩn hóa dữ liệu không đồng nhất", size_pt=12.5, bold=True, space_before=6, space_after=3)
    add_bullet(
        doc,
        "Kết luận tổng hợp RQ1: ",
        "Hệ thống ánh xạ đạt F1 = 100,00% trên toàn bộ cấu trúc cột khai báo (42/42 cột trên book-challenge-v1; 40/40 trường đơn hàng và 8/8 trường Danh mục chuẩn từ các tệp 9 đến 44 cột về cùng lược đồ đích 41 cột sales-contract-v2-2026-10-26) và chuẩn hóa đạt 100,00% với tỷ lệ sửa nhầm giá trị vốn đúng bằng 0,00%."
    )
    add_table(
        doc,
        ["Hạng mục kiểm chứng RQ1", "Tập dữ liệu", "Kết quả đo được", "Ghi chú kỹ thuật"],
        [
            ["Nhận diện và ánh xạ cột đa nguồn", "book-challenge-v1 (3 nguồn)", "F1 = 100,00% (42/42 cột)", "Precision = 100,00%, Recall = 100,00%"],
            ["Gom cấu trúc về lược đồ đích chuẩn", "5 tệp mẫu (9 đến 44 cột)", "41 cột đích (khớp 100%)", "Ánh xạ 12 trường Shopee, 11 TikTok, 10 Lazada, 7 POS, 8 Danh mục"],
            ["Chuẩn hóa Mã đơn, Ngày ISO, Kênh, Trạng thái", "book-challenge-v1 (154 dòng)", "100,00% (154/154 dòng)", "Tỷ lệ sửa nhầm ô vốn đúng = 0,00% (0 ca); giữ rỗng ngày sai lịch 31/02/2026"],
            ["Bảo toàn định danh dài và phát hiện ngày mơ hồ", "5 tệp mẫu (266 dòng)", "17/266 ngày mơ hồ; 0 mất số", "Giữ nguyên chuỗi 18 chữ số TikTok vượt 53-bit; gắn cờ DD/MM so với MM/DD"],
        ],
        [4.5, 3.5, 3.6, 5.4],
    )

    add_para(doc, "3. RQ2: Hiệu quả đối chiếu thực thể nhiều tầng, ràng buộc sách và HITL", size_pt=12.5, bold=True, space_before=6, space_after=3)
    add_bullet(
        doc,
        "Giải thích cơ chế 3 phương pháp đối sánh trong Bảng 3A: ",
        "(a) Exact Matching (EXACT_GUARDED): chỉ so khớp chính xác theo trường mã định danh sản phẩm (ISBN-13, Barcode EAN-13 hoặc Seller SKU đã bỏ dấu gạch ngang/khoảng trắng và kiểm tra loại mã nguồn sourceCodeType để không ghép nhầm SKU nội bộ sàn vào ISBN, kèm kiểm tra xung đột biến thể sách), hoàn toàn không so tên sách và không tra Crosswalk. "
        "(b) Fuzzy Matching theo tên sách (TOKEN_TITLE_ONLY, tức cột So tên sách bằng thuật toán mờ): chỉ so sánh trên trường tên sách (không dùng mã, không dùng Crosswalk, tắt quy tắc bảo vệ sách) bằng thuật toán Token-Sort Levenshtein Ratio: chuẩn hóa tiếng Việt về chữ thường bỏ dấu, tách từ, sắp xếp từ theo bảng chữ cái và tính điểm tương đồng round((1 - d_Levenshtein / maxLen) * 100); tự động ghép khi điểm >= 90% (vượt ứng viên đứng nhì > 5 điểm) và đẩy chờ duyệt trong khoảng 70% đến dưới 90%. Ngoài ra, nghiên cứu còn đối chứng thêm thuật toán mờ Word TF-IDF kết hợp độ tương đồng Cosine (TFIDF_DEV_TUNED). "
        "(c) HYBRID nhiều tầng (Đề xuất): kết hợp tuần tự 3 tầng (Tầng 1 khớp mã định danh chuẩn -> Tầng 2 tra bảng Crosswalk theo phạm vi từng nguồn -> Tầng 3 so khớp mờ tên sách bằng Token-Sort Levenshtein Ratio) kèm 3 lớp bảo vệ (ràng buộc ngành sách về số tập, kiểu bìa, ngôn ngữ, tái bản, Combo; biên cách biệt ứng viên thứ nhì > 5 điểm; kiểm tra đủ thông tin nhận diện) và chuyển ca nghi ngờ sang duyệt HITL."
    )
    add_bullet(
        doc,
        "Kết luận tổng hợp RQ2: ",
        "Cấu hình HYBRID đạt F1-score = 96,89% (Precision = 100,00%, Recall = 93,97%, FP = 0) trước duyệt HITL và tăng lên F1-score = 99,14% sau khi duyệt 7 ca HITL, vượt trội so với đối chiếu mã chính xác (+60,27 điểm phần trăm, khoảng tin cậy Bootstrap 95% [58,00; 62,32]) và so khớp mờ theo tên sách (+34,52 điểm phần trăm, 95% CI [29,98; 39,20])."
    )
    add_para(
        doc,
        "Bảng 3A. Phân rã đầy đủ 154 dòng tập đánh giá book-challenge-v1 (116 dòng có sản phẩm thuộc danh mục + 38 dòng không thuộc danh mục / khác ấn bản)",
        size_pt=10.5,
        bold=True,
        space_before=3,
        space_after=2,
    )
    add_table(
        doc,
        ["Trạng thái đối chiếu trên 154 dòng kiểm thử", "Exact Matching (mã ISBN/SKU)", "Fuzzy (Token-Sort tên sách)", "HYBRID (trước duyệt HITL)", "HYBRID (sau duyệt HITL)"],
        [
            ["Nhóm A: Dòng thực tế CÓ sản phẩm tương ứng trong Danh mục chuẩn", "116", "116", "116", "116"],
            ["  (1) Có SP trong danh mục, ghép đúng sản phẩm (TP)", "26", "58", "109", "115"],
            ["  (2) Có SP trong danh mục, ghép nhầm sang SP khác (*)", "0", "0", "0", "1"],
            ["  (3) Có SP trong danh mục, không ghép được: chờ duyệt / bỏ sót (FN)", "90 (0 duyệt, 90 sót)", "58 (6 duyệt, 52 sót)", "7 (7 duyệt, 0 sót)", "0"],
            ["Nhóm B: Dòng KHÔNG có SP tương ứng (32 khác tập/bìa/Combo + 6 ngoài DM)", "38", "38", "38", "38"],
            ["  (4) Không có SP tương ứng, nhưng ghép nhầm vào danh mục (FP)", "0", "12", "0", "0"],
            ["  (5) Không có SP tương ứng, từ chối ghép đúng (TN: chờ duyệt / giữ riêng)", "38 (0 duyệt, 38 giữ)", "26 (20 duyệt, 6 giữ)", "38 (0 duyệt, 38 giữ)", "38 (0 duyệt, 38 giữ)"],
            (["Tổng số dòng kiểm thử = (1) + (2) + (3) + (4) + (5)", "154", "154", "154", "154"], True),
            ["Precision = TP / (TP + FP)", "100,00%", "82,86%", "100,00%", "99,14%"],
            ["Recall = TP / (TP + FN)", "22,41%", "50,00%", "93,97%", "99,14%"],
            (["F1-score = 2 * Precision * Recall / (Precision + Recall)", "36,62%", "62,37%", "96,89%", "99,14%"], True),
        ],
        [7.4, 2.4, 2.4, 2.4, 2.4],
        right_align_cols=[1, 2, 3, 4],
        font_size=9.2,
    )
    add_para(
        doc,
        "(*) Ghi chú công thức: Trong 5 nhóm loại trừ lẫn nhau cộng đúng bằng 154 dòng, TP = (1), FP = (2) + (4), FN = (2) + (3), TN = (5). Ca CHL-POS-0109 ở nhóm (2) sau HITL là ghép nhầm giữa bản thường và bản nâng cao của cùng đầu sách nên vừa tính 1 FP vừa tính 1 FN khi tính Precision và Recall.",
        size_pt=9.5,
        italic=True,
        space_after=4,
    )
    add_para(
        doc,
        "Bảng 3B. So sánh mở rộng với phương pháp mờ TF-IDF và các thí nghiệm cắt bỏ thành phần (Ablation Study trên 154 dòng)",
        size_pt=10.5,
        bold=True,
        space_before=2,
        space_after=2,
    )
    add_table(
        doc,
        ["Cấu hình trên evaluation (154 dòng)", "TP", "FP", "FN", "TN", "Precision", "Recall", "F1-score", "Hàng đợi duyệt"],
        [
            ["EXACT_GUARDED (chỉ khớp mã chuẩn)", "26", "0", "90", "38", "100,00%", "22,41%", "36,62%", "0"],
            ["TFIDF_DEV_TUNED (Word TF-IDF + Cosine, chỉnh trên dev)", "25", "16", "91", "22", "60,98%", "21,55%", "31,85%", "54"],
            ["TOKEN_TITLE_ONLY (Token-Sort Ratio, không guard)", "58", "12", "58", "26", "82,86%", "50,00%", "62,37%", "26"],
            ["TOKEN_GUARDED (Token-Sort Ratio có Book Guards)", "57", "0", "59", "38", "100,00%", "49,14%", "65,90%", "7"],
            ["HYBRID_NO_CROSSWALK (bỏ tầng Crosswalk)", "57", "0", "59", "38", "100,00%", "49,14%", "65,90%", "7"],
            ["HYBRID_NO_BOOK_GUARDS (bỏ luật sách)", "109", "12", "7", "26", "90,08%", "93,97%", "91,98%", "27"],
            ["HYBRID_NO_MARGIN (bỏ ngưỡng cách biệt > 5 điểm)", "111", "1", "5", "38", "99,11%", "95,69%", "97,37%", "4"],
            (["HYBRID đề xuất (trước duyệt HITL)", "109", "0", "7", "38", "100,00%", "93,97%", "96,89%", "7"], True),
            (["HYBRID đề xuất (sau duyệt HITL)", "115", "1", "1", "38", "99,14%", "99,14%", "99,14%", "0"], True),
        ],
        [5.3, 0.85, 0.85, 0.85, 0.85, 1.8, 1.7, 1.7, 3.1],
        right_align_cols=[1, 2, 3, 4, 5, 6, 7, 8],
        font_size=9.2,
    )
    add_bullet(
        doc,
        "Đóng góp từng thành phần và kiểm định Bootstrap (30 cụm, 1.000 lần lặp): ",
        "Bỏ bảng quy đổi Crosswalk làm F1 giảm 30,99 điểm phần trăm; bỏ bộ ràng buộc ngành sách (tập, kiểu bìa, ngôn ngữ, Combo) phát sinh 12 lỗi ghép sai (Precision giảm còn 90,08%); bỏ ngưỡng cách biệt giữa 2 ứng viên đứng đầu phát sinh 1 lỗi ghép sai."
    )
    add_bullet(
        doc,
        "Vận hành hậu kiểm HITL và kiểm chứng trên 266 dòng mẫu: ",
        "Phiên duyệt 7 đề xuất hoàn tất trong 47,33 giây (trung bình 6,76 giây/ca) ở phiên đầu và 20,75 giây (2,96 giây/ca) ở phiên lặp lại, giữ nguyên 38 dòng ngoài danh mục không ép ghép. Trên bộ 5 tệp mẫu 266 dòng, hệ thống liên kết chính xác 255/266 dòng (95,86%) ở Tầng 1 và giữ an toàn 11 dòng Combo ở trạng thái UNRESOLVED vì danh mục chuẩn chỉ quản lý sách lẻ."
    )

    add_para(doc, "4. RQ3: Tác động kiểm soát chất lượng đa chiều đến báo cáo quản trị và tồn kho", size_pt=12.5, bold=True, space_before=6, space_after=3)
    add_bullet(
        doc,
        "Kết luận tổng hợp RQ3: ",
        "Trên book-challenge-v1, sai số tuyệt đối trung bình (MAE) giảm 49,8% ở báo cáo theo kênh và giảm 90,2% ở báo cáo theo sản phẩm trước HITL, tiếp tục giảm xuống còn 23.787,88 đồng sau HITL (tổng giảm 96,2%). Trên 266 dòng mẫu đa sàn, Bảng điểm chất lượng đầu ra 5 chiều tăng từ 59,0% lên 97,7% (+38,7 điểm phần trăm), kiểm toán chặt giá trị bán đủ điều kiện và đối soát giảm 288 cuốn tồn kho."
    )
    add_table(
        doc,
        ["Phép kiểm chứng báo cáo quản trị (book-challenge-v1)", "MAE trước xử lý", "MAE sau xử lý (trước HITL)", "Sau duyệt HITL"],
        [
            ["Báo cáo theo Kênh (Bao_Cao_Kenh, 3 kênh)", "395.000,00 đồng", "198.333,33 đồng (-49,8%)", "198.333,33 đồng (-49,8%)"],
            (["Báo cáo theo Sản phẩm (Bao_Cao_San_Pham, 33 nhóm)", "626.911,76 đồng", "61.363,64 đồng (-90,2%)", "23.787,88 đồng (-96,2%)"], True),
            ["Báo cáo theo Tháng (tách bảo thủ ngày lỗi 31/02/2026)", "Không xác định", "477.500,00 đồng (bảo thủ)", "477.500,00 đồng (bảo thủ)"],
            ["Sai lệch đối soát hợp đồng trên dữ liệu quan sát", "Không áp dụng", "0 đồng (khớp 100%)", "0 đồng (khớp 100%)"],
        ],
        [6.1, 3.2, 3.9, 3.8],
        right_align_cols=[1, 2, 3],
        font_size=9.5,
    )
    add_table(
        doc,
        ["Chỉ tiêu kiểm toán trên bộ 5 tệp mẫu (266 dòng)", "Cơ sở thô", "Sau xử lý hệ thống", "Giải trình cân đối và kiểm soát"],
        [
            (["Bảng điểm chất lượng đầu ra 5 chiều (DQ Scorecard)", "59,0%", "97,7% (+38,7 điểm %)", "Q_val 100%, Q_temp 93,6%, Q_sem 100%, Q_uniq 100%, Q_ready 94,8%"], True),
            ["Phân rã cảnh báo chất lượng (3 nhóm xử lý)", "Không áp dụng", "608 lượt trên 260 dòng", "233 Đã tự sửa, 1 Cần bạn xem (nghi trùng khóa yếu POS), 374 Đã gắn cờ"],
            ["Giá trị bán đủ điều kiện (khớp 3 chiều báo cáo)", "37.485.412 đồng", "29.240.860 đồng", "Loại 8.244.552 đồng (21,99% giá trị thô; tránh báo cáo vống +28,19%), gồm 6.139.112 đồng hủy/hoàn (35 dòng) và 2.105.440 đồng chờ trạng thái (14 dòng)"],
            ["Tách khoản chưa phân bổ sản phẩm và kỳ tháng", "Trộn lẫn", "1.509.400 đồng SP; 2.114.756 đồng kỳ", "Tách riêng 11 dòng Combo và 17 dòng ngày mơ hồ; tổng 3 báo cáo cùng bằng 29.240.860 đồng"],
            ["Đối soát đề xuất tồn kho (từ mốc tồn đầu kỳ)", "Chưa đối soát", "Giảm 288 cuốn; 0 âm kho", "Chỉ trừ đơn Hoàn thành đủ căn cứ ngày; giữ chờ đối soát 58 dòng thiếu chứng từ hoặc ngày mơ hồ"],
        ],
        [4.5, 2.5, 3.5, 6.5],
        right_align_cols=[1, 2],
        font_size=9.5,
    )

    add_para(doc, "5. Lệnh tái lập và xác minh toàn bộ kết quả", size_pt=12.5, bold=True, space_before=4, space_after=3)
    add_bullet(doc, "Kiểm thử tự động và phân tích tĩnh: ", "npx vitest run (20/20 tệp, 250/250 ca kiểm thử đạt) và npm run lint (0 cảnh báo, 0 lỗi trên 93 tệp nguồn).")
    add_bullet(doc, "Thực nghiệm chuẩn book-challenge-v1 (RQ1, RQ2, RQ3): ", "npm run evaluate:challenge (tạo outputs/challenge-benchmark-2026-11-19/summary.md).")
    add_bullet(doc, "Kiểm toán bộ 5 tệp mẫu và Ground Truth độc lập: ", "node scripts/verifyHuyPipeline.mjs và npm run audit:gt (405 kịch bản độc lập trên 266 dòng, 0 tự chấm).")

    doc.save(OUT_PATH)
    print(f"Updated {OUT_PATH} ({os.path.getsize(OUT_PATH)} bytes)")


if __name__ == "__main__":
    main()
