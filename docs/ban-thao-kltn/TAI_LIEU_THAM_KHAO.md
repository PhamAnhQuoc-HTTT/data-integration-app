# Nguồn tham khảo và phạm vi sử dụng

Cập nhật ngày 21/11/2026. Nhóm chốt gọn danh mục tài liệu tham khảo chính thức gồm **10 tài liệu chuẩn IEEE** (`[1]`–`[3]` tiếng Việt và `[4]`–`[10]` tiếng Anh, xếp theo thứ tự bảng chữ cái), xoay quanh **4 bài báo học thuật cốt lõi** gắn trực tiếp 1-1 với RQ1–RQ3 và kiến trúc HITL (`TL1`, `TL9`, `TL11`, `TL12`), **3 đặc tả kỹ thuật ngành sách/sàn TMĐT** (`TL5`, `TL6`, `TL7`) và **3 tài liệu quy định/đề cương nội bộ UIT**. Các mã `[TL]` được ánh xạ tự động sang số IEEE khi kết xuất Word.

| Mã trong bản thảo | Số IEEE khi xuất Word | Nhóm tài liệu | Vai trò gắn với mục tiêu nghiên cứu | Đường dẫn / DOI tra cứu nhanh |
| --- | --- | --- | --- | --- |
| `TL8` | `[1]` | Quy định Khoa HTTT – UIT | Biểu mẫu và quy trình KLTN Khoa HTTT | `https://httt.uit.edu.vn/mau-moi-bieu-mau-khoa-luan-tot-nghiep/` |
| — | `[2]` | Quy định hình thức UIT | Quy cách trình bày khóa luận (`HinhThucTrinhBayKLTN.docx`) | Tệp tại thư mục gốc dự án |
| — | `[3]` | Đề cương & Hợp đồng dữ liệu | Mục tiêu, 3 RQ, đặc tả `sales-contract-v2-2026-10-26` | `docs/Đề cương chi tiết.docx` |
| `TL12` | `[4]` | **Bài báo cốt lõi #4 (Magellan, PVLDB 2016)** | Quy trình EMMS đầu–cuối, HITL & tách tập Dev/Eval (RQ2, RQ3) | `https://www.vldb.org/pvldb/vol9/p1197-konda.pdf` |
| `TL11` | `[5]` | **Bài báo cốt lõi #3 (FEVER, PVLDB 2010)** | Thực nghiệm Entity Resolution sách & TMĐT (RQ2) | `https://vldb.org/pvldb/vol3/E04.pdf` |
| `TL7` | `[6]` | Đặc tả API sàn TMĐT (Lazada) | Tách `OrderId`, `OrderItemId`, giá & phí ship | `https://lazada-sellercenter.readme.io/docs/getorderitems` |
| `TL5` | `[7]` | Đặc tả thư mục sách (Open Library) | Phân biệt `Work` và `Edition` trong ngành sách | `https://openlibrary.org/dev/docs/api/books` |
| `TL1` | `[8]` | **Bài báo cốt lõi #1 (Rahm & Bernstein 2001)** | Phân loại Schema Matching mức schema & instance (RQ1) | `https://dbs.uni-leipzig.de/files/research/publications/2001-1/pdf/2001-5.pdf` |
| `TL6` | `[9]` | Đặc tả xuất đơn (TikTok Shop) | Tách `SKU Subtotal After Discount` và `Order Amount` | `https://seller-vn.tiktok.com/university/essay?default_language=vi-VN&knowledge_id=885076015728386` |
| `TL9` | `[10]` | **Bài báo cốt lõi #2 (Wang & Strong, JMIS 1996)** | Khung 4 nhóm chiều chất lượng dữ liệu hướng người dùng (RQ1, RQ3) | `https://doi.org/10.1080/07421222.1996.11518099` |

---

## Bộ 4 bài báo học thuật cốt lõi được phân tích chuyên sâu ở Chương 2

### TL1 (IEEE `[8]`) – Rahm & Bernstein (2001) [RQ1]

E. Rahm and P. A. Bernstein, “On Matching Schemas Automatically,” University of Leipzig, Technical Report 1 (MSR-TR-2001-17), 2001.

- [Bản PDF toàn văn Open Access từ University of Leipzig](https://dbs.uni-leipzig.de/files/research/publications/2001-1/pdf/2001-5.pdf).
- Dùng để phân biệt đối chiếu mức lược đồ (*schema-level*) với mức dữ liệu mẫu (*instance-level*), cùng mô hình kết hợp *hybrid/composite matchers* cho thiết kế `detectFields` và quy tắc bảo vệ grain trong **RQ1**.

### TL9 (IEEE `[10]`) – Wang & Strong (1996) [RQ1 & RQ3]

R. Y. Wang and D. M. Strong, “Beyond Accuracy: What Data Quality Means to Data Consumers,” *Journal of Management Information Systems*, vol. 12, no. 4, pp. 5–33, 1996, doi: `10.1080/07421222.1996.11518099`.

- [Trang bài báo trên Taylor & Francis / JMIS](https://www.tandfonline.com/doi/abs/10.1080/07421222.1996.11518099) (DOI: `10.1080/07421222.1996.11518099`).
- Dùng làm nền tảng 4 nhóm chiều chất lượng dữ liệu (*Intrinsic*, *Contextual*, *Representational*, *Accessibility*) cho bảy nhóm chuẩn hóa, sáu nhóm kiểm soát chất lượng và phân tách dòng đủ điều kiện hạch toán trong **RQ1** và **RQ3**.

### TL11 (IEEE `[5]`) – Köpcke, Thor & Rahm (2010, FEVER) [RQ2]

H. Köpcke, A. Thor, and E. Rahm, “Evaluation of Entity Resolution Approaches on Real-World Match Problems,” *Proceedings of the VLDB Endowment (PVLDB)*, vol. 3, no. 1–2, pp. 484–493, 2010, doi: `10.14778/1920841.1920904`.

- [Bản PDF toàn văn Open Access trên VLDB](https://vldb.org/pvldb/vol3/E04.pdf).
- Dùng cho cơ sở thực nghiệm đối chiếu thực thể trên hai miền sát đề tài nhất (thư mục sách và sản phẩm TMĐT), làm rõ giới hạn của so khớp tên đơn lẻ và cơ sở thiết kế bộ Hybrid 3 tầng + *ablation study* trong **RQ2**.

### TL12 (IEEE `[4]`) – Konda, Doan et al. (2016, Magellan) [RQ2, Kiến trúc HITL & Anti-leakage]

P. Konda, S. Das, P. Suganthan G. C., A. Doan, A. Ardalan, J. R. Ballard, H. Li, F. Panahi, H. Zhang, J. F. Naughton, S. Prasad, G. Krishnan, R. Deep, and V. Raghavendra, “Magellan: Toward Building Entity Matching Management Systems,” *Proceedings of the VLDB Endowment (PVLDB)*, vol. 9, no. 12, pp. 1197–1208, 2016, doi: `10.14778/2994509.2994535`.

- [Bản PDF toàn văn Open Access trên VLDB](https://www.vldb.org/pvldb/vol9/p1197-konda.pdf).
- Dùng để định vị kiến trúc hệ thống quản trị Entity Matching đầu–cuối, tích hợp giao diện HITL 2 cột có giải thích lý do giữ chờ và kỷ luật tách tập *Dev/Eval* (bao gồm thực thể chưa thấy) nhằm chống rò rỉ dữ liệu.

---

## Bộ 3 tài liệu đặc tả ngành sách và sàn TMĐT

### TL5 (IEEE `[7]`) – Open Library Books API

Open Library, “Developer Center / APIs / Books API.” [Tài liệu chính thức](https://openlibrary.org/dev/docs/api/books).

Dùng cho phân biệt thư mục học giữa `Work` và `Edition` nhằm xác lập đơn vị thực thể bán lẻ ở cấp ấn bản/biến thể; không coi Open Library là Ground Truth mặc định cho toàn bộ ấn bản tiếng Việt.

### TL6 (IEEE `[9]`) – TikTok Shop Academy

TikTok Shop Academy, “Exporting Orders,” Seller Center Vietnam. [Tài liệu xuất đơn hàng](https://seller-vn.tiktok.com/university/essay?default_language=vi-VN&knowledge_id=885076015728386).

Dùng cho phân biệt `SKU Subtotal After Discount` (tiền dòng sản phẩm) với `Order Amount` (tổng thanh toán cấp đơn hàng gồm cả phí vận chuyển).

### TL7 (IEEE `[6]`) – Lazada Seller Center

Lazada Seller Center, “GetOrderItems,” tài liệu API v1.0. [Tài liệu trên cổng Seller Center](https://lazada-sellercenter.readme.io/docs/getorderitems).

Dùng làm ví dụ đặc tả API tách bạch `OrderId`, `OrderItemId`, giá sản phẩm và phí vận chuyển; không dùng để khẳng định cấu trúc header tệp xuất Excel thực tế hiện hành tại Việt Nam.

---

## Bộ 3 tài liệu quy định UIT và đặc tả nội bộ (tiếng Việt `[1]`–`[3]`)

### TL8 (IEEE `[1]`) – Thông báo biểu mẫu KLTN Khoa HTTT

Khoa Hệ thống Thông tin, Trường ĐH CNTT – ĐHQG TP.HCM, “Mẫu mới biểu mẫu khóa luận tốt nghiệp,” ngày 06/04/2020. [Thông báo của khoa](https://httt.uit.edu.vn/mau-moi-bieu-mau-khoa-luan-tot-nghiep/).

### IEEE `[2]` – Hướng dẫn hình thức trình bày KLTN (`HinhThucTrinhBayKLTN.docx`)

Khoa Hệ thống Thông tin, Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM, *Phụ lục 2: Hình thức trình bày Khóa luận tốt nghiệp* (`HinhThucTrinhBayKLTN.docx`), TP. Hồ Chí Minh.

### IEEE `[3]` – Đề cương chi tiết & Hợp đồng dữ liệu nội bộ

Trần Thanh Huy và Phạm Anh Quốc, *Đề cương chi tiết Khóa luận tốt nghiệp và đặc tả hợp đồng dữ liệu bán hàng đa nguồn (`sales-contract-v2-2026-10-26`)*, Trường Đại học Công nghệ Thông tin – ĐHQG TP.HCM, tài liệu nội bộ, 2026.

## Tài liệu nội bộ của nhóm

- `HinhThucTrinhBayKLTN.docx`: hướng dẫn KLTN người dùng bổ sung; chuẩn tham chiếu chính cho trang bìa, trang phụ bìa, lề, font và đánh số mục có dấu chấm cuối (`3.1.`, `3.1.1.`).
- `docs/Đề cương chi tiết.docx`: nguồn mục tiêu, nguyên văn ba RQ, phạm vi và phân công 5 giai đoạn.
- `docs/DAC_TA_DAU_RA_VA_GROUND_TRUTH.md`: đặc tả làm việc ngày 10/10; chứa các quyết định còn cần xác nhận.
- `docs/BAO_CAO_TIEN_DO_2026_10_10.md`: ảnh chụp tiến độ tại thời điểm viết, không phải kết quả đo mới.
- Mã nguồn `src/logic/fieldMapping.js`, `entityResolution.js`, `bookMatching.js`, `normalize.js`, `pipeline.js`, `qualityRules.js`: căn cứ mô tả triển khai.

## Phần tài liệu còn phải bổ sung sau giai đoạn giữa kỳ

1. Bổ sung tệp xuất Excel thực tế đã ẩn danh từ một đơn vị bán sách hoặc ảnh chụp header hợp đồng xuất đơn Shopee/Lazada/TikTok Shop Việt Nam hiện hành (nếu xin được).
2. Hoàn tất gán nhãn độc lập 266 dòng (`reviewer-A.json`, `reviewer-B.json`) qua hai tệp Excel và cập nhật chỉ số đồng thuận Cohen's kappa cùng kết quả phiên HITL vào Chương 5 và Chương 6.
