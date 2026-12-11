import os
import zipfile
from xml.sax.saxutils import escape

OUT_PATH = os.path.join("docs", "Kiem_Chung_3_Cau_Hoi_Nghien_Cuu_RQ1_RQ2_RQ3.docx")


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
        f'<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        f'{"".join(r_pr[1:])}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
    )


def answer_box(label, text):
    return (
        '<w:p>'
        '<w:pPr><w:shd w:val="clear" w:color="auto" w:fill="EFF6FF"/>'
        '<w:ind w:left="140" w:right="140"/>'
        '<w:spacing w:before="40" w:after="100" w:line="276" w:lineRule="auto"/></w:pPr>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:b/><w:sz w:val="22"/><w:szCs w:val="22"/><w:color w:val="1E3A8A"/>'
        f'<w:t xml:space="preserve">{escape(label)}</w:t></w:r>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/><w:color w:val="0F172A"/>'
        f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
        '</w:p>'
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


def table(headers, rows, col_widths, right_align_cols=None):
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
        '<w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
        '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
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
                f'{"<w:b/>" if bold else ""}<w:sz w:val="20"/><w:szCs w:val="20"/><w:color w:val="{color}"/>'
                f'<w:t xml:space="preserve">{escape(str(val))}</w:t></w:r></w:p></w:tc>'
            )
        return f"<w:tr>{tr_pr}{''.join(tcs)}</w:tr>"

    tr_xml = [make_row(headers, is_header=True)]
    for r in rows:
        is_hl = isinstance(r, tuple)
        tr_xml.append(make_row(r[0] if is_hl else r, highlight=is_hl))
    return f'<w:tbl>{tbl_pr}<w:tblGrid>{grid}</w:tblGrid>{"".join(tr_xml)}</w:tbl>' + p("", space_after=60)


def build_body():
    parts = []
    parts.append(p("TÓM TẮT KIỂM CHỨNG 3 CÂU HỎI NGHIÊN CỨU", bold=True, size=30, color="1E3A8A", align="center", space_after=60))
    parts.append(p("Hệ thống Tích hợp & Kiểm soát Chất lượng Dữ liệu Bán hàng Đa kênh (Ngành Sách)", italic=True, size=22, color="475569", align="center", space_after=160))

    parts.append(p("Nguồn dữ liệu kiểm chứng:", bold=True, size=23, color="1E3A8A", space_after=60))
    parts.append(bullet("Bộ chuẩn kiểm soát (book-challenge-v1): ", "154 dòng kiểm thử độc lập (biết trước đáp án đúng) để đo chính xác độ khớp và sai số."))
    parts.append(bullet("Bộ 5 file mẫu mới (sample-data/): ", "266 dòng đơn hàng từ POS, Shopee, Lazada, TikTok Shop + 57 sách chuẩn (đã đối khớp 100% với Ground Truth)."))

    # RQ1
    parts.append(p("1. RQ1: Hệ thống ánh xạ và chuẩn hóa dữ liệu không đồng nhất hiệu quả ra sao?", bold=True, size=25, color="1E3A8A", space_before=140, space_after=60))
    parts.append(answer_box("Kết luận nhanh: ", "Đạt 100% ánh xạ cột và chuẩn hóa trên bộ chuẩn (0% sửa sai dữ liệu đúng); nâng điểm chất lượng dữ liệu mẫu từ 59% lên 97.7%."))
    parts.append(table(
        ["Tiêu chí đánh giá", "Kết quả", "Giải thích ngắn gọn"],
        [
            ["Nhận diện cột từ nhiều file khác cấu trúc", "100% (42/42 cột)", "Tự động gom các file 10–44 cột về cùng 1 bảng chuẩn 38 cột."],
            ["Chuẩn hóa Mã đơn, Ngày, Kênh, Trạng thái", "100% (154/154)", "Xử lý ngày lệch định dạng, giữ nguyên mã TikTok 18 số, không sửa nhầm (0%)."],
            ["Phát hiện ngày mơ hồ trên dữ liệu mẫu", "17/266 dòng", "Gắn cờ ngày nhập nhằng (DD/MM vs MM/DD) để tránh ép sai tháng."],
            (["Điểm chất lượng dữ liệu tổng hợp (5 chiều)", "59% → 97.7%", "Tăng +38.7 điểm % sau khi chuẩn hóa và kiểm tra hợp lệ."], True),
        ],
        col_widths=[3200, 1700, 4460],
        right_align_cols=[1],
    ))

    # RQ2
    parts.append(p("2. RQ2: Đối chiếu nhiều tầng (HYBRID) có tốt hơn Exact Matching không?", bold=True, size=25, color="1E3A8A", space_before=120, space_after=60))
    parts.append(answer_box("Kết luận nhanh: ", "Tốt hơn vượt trội: F1 tăng từ 36.62% lên 96.89% (+60.27 điểm %), không ghép nhầm ca nào (0 lỗi sai)."))
    parts.append(table(
        ["Phương pháp", "Khớp đúng (TP)", "Ghép nhầm (FP)", "Bỏ sót (FN)", "Độ chính xác (F1)"],
        [
            ["Exact Matching (Chỉ khớp mã)", "26", "0", "90", "36.62%"],
            ["So tên sách thông thường", "58", "12", "58", "62.37%"],
            (["HYBRID nhiều tầng (Đề xuất)", "109", "0", "7", "96.89%"], True),
        ],
        col_widths=[3160, 1500, 1500, 1400, 1800],
        right_align_cols=[1, 2, 3, 4],
    ))
    parts.append(bullet("Chặn ghép nhầm hoàn toàn: ", "Các quy tắc ngành sách (tập, bìa, ngôn ngữ) loại bỏ toàn bộ 12 lỗi ghép nhầm của so tên thông thường."))
    parts.append(bullet("Kiểm duyệt HITL & dữ liệu mẫu: ", "7 ca nghi ngờ được người dùng duyệt xong trong 20,75 giây; trên 266 dòng mẫu khớp đúng 255/266 (95.86%) và giữ an toàn 11 dòng Combo không ghép bừa vào sách lẻ."))

    # RQ3
    parts.append(p("3. RQ3: Kiểm soát chất lượng có giảm sai lệch báo cáo quản trị không?", bold=True, size=25, color="1E3A8A", space_before=120, space_after=60))
    parts.append(answer_box("Kết luận nhanh: ", "Có: giảm 49.8% sai số báo cáo theo Kênh, giảm 90.2% theo Sản phẩm, và ngăn chặn báo cáo vống +28.19% doanh thu từ đơn hủy/chờ xử lý."))
    parts.append(table(
        ["Hạng mục báo cáo", "Trước xử lý", "Sau xử lý", "Hiệu quả đạt được"],
        [
            ["Sai số trung bình theo Kênh (MAE)", "395.000 đ", "198.333 đ", "Giảm 49.8% sai lệch"],
            (["Sai số trung bình theo Sản phẩm (MAE)", "626.912 đ", "61.364 đ", "Giảm 90.2% sai lệch"], True),
            ["Tổng doanh thu bộ mẫu (266 dòng)", "37.485.412 đ (cộng thô)", "29.240.860 đ (chuẩn)", "Loại 8.244.552 đ đơn hủy/chờ (tránh vống +28.19%)"],
            ["Đối soát tồn kho & báo cáo", "Không đồng bộ", "Khớp 100%", "Giảm 288 cuốn từ đơn hoàn thành, không âm kho"],
        ],
        col_widths=[2900, 1900, 1900, 2660],
        right_align_cols=[1, 2],
    ))

    # Verification commands
    parts.append(p("4. Tái lập kết quả kiểm chứng", bold=True, size=24, color="1E3A8A", space_before=120, space_after=60))
    parts.append(bullet("Benchmark RQ1–RQ3: ", "node scripts/runChallengeBenchmark.mjs  →  outputs/challenge-benchmark-2026-11-19/summary.md"))
    parts.append(bullet("Kiểm thử tự động RQ2: ", "npm.cmd test -- --run src/research/__tests__/challengeDataset.test.js  (2/2 passed)"))
    parts.append(bullet("Đối soát bộ mẫu mới: ", "node scripts/generateGroundTruth.mjs  →  Ground Truth/Ground_Truth_Master_All_Channels.xlsx"))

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
        '<w:pgMar w:top="1000" w:right="1000" w:bottom="1000" w:left="1200" w:header="708" w:footer="708" w:gutter="0"/>'
        '</w:sectPr></w:body></w:document>'
    )
    with zipfile.ZipFile(OUT_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", RELS_XML)
        zf.writestr("word/document.xml", doc_xml.encode("utf-8"))
    print(f"Updated {OUT_PATH} ({os.path.getsize(OUT_PATH)} bytes)")


if __name__ == "__main__":
    main()
