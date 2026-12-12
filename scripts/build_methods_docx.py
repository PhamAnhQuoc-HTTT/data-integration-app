import os
import zipfile
from xml.sax.saxutils import escape

OUT_PATH = os.path.join("docs", "Giai_Thich_Cac_Phuong_Phap_Doi_Chieu.docx")


def p(text, bold=False, italic=False, size=22, color="0F172A", space_after=90, space_before=0, align=None):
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


def bullet(title, desc):
    return (
        '<w:p>'
        '<w:pPr><w:ind w:left="360" w:hanging="180"/>'
        '<w:spacing w:before="0" w:after="90" w:line="276" w:lineRule="auto"/></w:pPr>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/><w:t xml:space="preserve">• </w:t></w:r>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:b/><w:sz w:val="22"/><w:szCs w:val="22"/><w:color w:val="1E3A8A"/>'
        f'<w:t xml:space="preserve">{escape(title)}</w:t></w:r>'
        '<w:r><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>'
        '<w:sz w:val="22"/><w:szCs w:val="22"/><w:color w:val="0F172A"/>'
        f'<w:t xml:space="preserve">{escape(desc)}</w:t></w:r>'
        '</w:p>'
    )


def build_body():
    parts = [
        p("GIẢI THÍCH CÁC PHƯƠNG PHÁP ĐỐI CHIẾU THỰC THỂ (RQ2)", bold=True, size=28, color="1E3A8A", align="center", space_after=60),
        p("Tóm tắt ngắn gọn 10 phương pháp trong benchmark book-challenge-v1 (154 queries, trước HITL) và kết quả sau HITL", italic=True, size=22, color="475569", align="center", space_after=160),

        p("1. Nhóm phương pháp đối sánh (Baseline & Đề xuất)", bold=True, size=24, color="1E3A8A", space_after=80),
        bullet("EXACT_GUARDED (F1 = 36.62%, P = 100%, FP = 0): ",
               "Chỉ khớp mã định danh chuẩn (ISBN/EAN/SKU) có kiểm tra tương thích biến thể sách; bỏ sót hoàn toàn các dòng khác mã hoặc thiếu mã."),
        bullet("TOKEN_TITLE_ONLY (F1 = 62.37%, P = 82.86%, FP = 12): ",
               "Chỉ so sánh tên sách bằng Token-Sort Ratio, không dùng mã, không Crosswalk và tắt các quy tắc bảo vệ sách nên dễ ghép nhầm tập/bìa/ngôn ngữ."),
        bullet("TOKEN_GUARDED (F1 = 65.90%, P = 100%, FP = 0): ",
               "Chỉ so sánh tên sách bằng Token-Sort Ratio nhưng bật đầy đủ Book Guards và kiểm tra nhận diện, giúp chặn toàn bộ lỗi ghép nhầm (FP = 0)."),
        bullet("TFIDF_TITLE_ONLY (F1 = 31.85%, P = 60.98%, FP = 16): ",
               "So sánh tên sách bằng độ tương đồng Cosine trên vector TF-IDF với ngưỡng mặc định (70/90), không dùng mã hay guard nên bị nhiều ghép nhầm."),
        bullet("TFIDF_DEV_TUNED (F1 = 31.85%, P = 60.98%, FP = 16): ",
               "Giống TFIDF_TITLE_ONLY nhưng ngưỡng (95/95) được tinh chỉnh khách quan trên tập development trước khi chấm trên tập evaluation."),
        bullet("HYBRID (Phương pháp đề xuất): ",
               "Trước HITL đạt F1 = 96.89%, P = 100%, FP = 0; kết hợp 3 tầng tuần tự (Khớp mã chuẩn, Crosswalk, Fuzzy Token-Sort) cùng 3 lớp bảo vệ (Book Guards, Margin Guard > 5 điểm, Identity Review). Sau khi duyệt 7 ca HITL, F1 đạt 99.14% (P = 99.14%, R = 99.14%)."),

        p("2. Nhóm thí nghiệm bóc tách (Ablation Study: tắt từng thành phần của HYBRID)", bold=True, size=24, color="1E3A8A", space_before=120, space_after=80),
        bullet("HYBRID_NO_CROSSWALK (F1 = 65.90%, P = 100%, FP = 0): ",
               "Giữ nguyên HYBRID nhưng tắt tầng Crosswalk; chứng minh thiếu bảng ánh xạ mã nội bộ khiến F1 giảm 30.99 điểm %."),
        bullet("HYBRID_NO_BOOK_GUARDS (F1 = 91.98%, P = 90.08%, FP = 12): ",
               "Giữ nguyên HYBRID nhưng tắt Book Guards; chứng minh thiếu luật sách (tập, bìa, ngôn ngữ, combo) gây ra 12 lỗi ghép nhầm."),
        bullet("HYBRID_NO_IDENTITY_REVIEW (F1 = 97.35%, P = 100%, FP = 0): ",
               "Giữ nguyên HYBRID nhưng tắt cờ kiểm tra thiếu thông tin biến thể (INCOMPLETE_IDENTITY), cho phép tự động ghép khi điểm >= 90%."),
        bullet("HYBRID_NO_MARGIN (F1 = 97.37%, P = 99.11%, FP = 1): ",
               "Giữ nguyên HYBRID nhưng bỏ kiểm tra khoảng cách điểm với ứng viên đứng nhì (runner-up <= 5 điểm), dẫn đến phát sinh 1 lỗi ghép nhầm."),
    ]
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
