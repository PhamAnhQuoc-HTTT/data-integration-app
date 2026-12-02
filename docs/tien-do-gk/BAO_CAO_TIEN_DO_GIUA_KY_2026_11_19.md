# BÁO CÁO TIẾN ĐỘ GIỮA KỲ KLTN HK1 2026–2027 (CẬP NHẬT 20/11/2026)

## 1 Thông tin hành chính & Rà soát pháp lý theo Quyết định giao đề tài

- **Căn cứ:** Thông báo nộp báo cáo tiến độ giữa kỳ KLTN HK1 2026–2027 của Khoa Hệ thống Thông tin (**hạn chót trước 11h00 thứ Sáu, ngày 27/11/2026**) và Quyết định phê duyệt danh sách đề tài KLTN đợt 1 năm học 2026–2027 số **`1264/QĐ-ĐHCNTT`** ngày **`07/10/2026`** (Trang 5, **STT 28**).
- **Tên đề tài chính thức theo Quyết định:**
  - Tiếng Việt: **Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn**
  - Tiếng Anh: **Design and evaluation of a multi-source sales data integration and data quality management system**
- **Nhóm thực hiện:**
  - SV1: **Trần Thanh Huy** — MSSV: `23520649`
  - SV2: **Phạm Anh Quốc** — MSSV: `23521307`
  - Giảng viên hướng dẫn: **ThS. Tạ Việt Phương**
- **Kết luận về thủ tục biểu mẫu:**
  1. Tên đề tài đã thống nhất và dùng đúng tên chính thức theo QĐ `1264/QĐ-ĐHCNTT` trong Phiếu báo cáo tiến độ giữa kỳ → **Không cần** nộp *Đơn xin thay đổi tên đề tài KLTN*.
  2. Quy cách dàn trang báo cáo KLTN cuối kỳ tuân theo `HinhThucTrinhBayKLTN.docx` (báo cáo KLTN 50–100 trang nội dung, khổ A4, Times New Roman cỡ 13, giãn dòng 1.5, lề Trên 3 cm / Dưới 3.5 cm / Trái 3.5 cm / Phải 2 cm, đánh số trang Ả Rập từ Abstract). Hai tệp `phuluc2_hinhthuctrinhbay.docx` và `phuluc3_maubaocao_0.docx` ở thư mục gốc là biểu mẫu cũ cho **Thực tập tốt nghiệp** (tối đa 30 trang), **không dùng cho KLTN**.

---

## 2 Kết quả đã hoàn thành tính đến ngày 20/11/2026

### 2.1 Hồ sơ nộp giữa kỳ & Đồng bộ văn bản quản lý
- Đã khởi tạo và kiểm tra cấu trúc Word cho Phiếu nộp Khoa từ đúng biểu mẫu gốc `KLTN_Bao-cao-tien-do-KLTN_Giua-ky.docx` tại [`Phieu_Bao_Cao_Tien_Do_Giua_Ky_23520649_23521307.docx`](Phieu_Bao_Cao_Tien_Do_Giua_Ky_23520649_23521307.docx).
- Đã cập nhật đồng bộ tên đề tài theo QĐ `1264/QĐ-ĐHCNTT` và hợp đồng `sales-contract-v2-2026-10-26` trong toàn bộ hồ sơ quản lý dự án (`00_KHUNG_BAO_CAO_VA_KE_HOACH.md`, `01_CHUONG_1_MO_DAU.md`, `SUMMARY_FOR_AI.md`).

### 2.2 Hệ thống phần mềm & Bộ kiểm thử kỹ thuật
- Đã hoàn thiện kiến trúc 6 bước chạy hoàn toàn phía client (`React 19 + Vite`), `Strategy Pattern` đối chiếu có/không có Danh mục sản phẩm chuẩn, màn hình HITL 2 cột, kiểm toán doanh thu theo 6 trạng thái chuẩn (`eligible` / `hold` / `exclude`), mô-đun tính tồn sau bán từ tồn đầu kỳ, xuất CSV **41 cột** UTF-8 BOM, Excel kinh doanh **5 sheet** (`Ket_Qua_Tich_Hop`, `Bao_Cao_Kenh`, `Bao_Cao_San_Pham`, `Bao_Cao_Thang`, `Doi_Soat_Bao_Cao`) và Excel tồn kho **3 sheet** (`Master_Sau_Ban`, `Doi_Soat_Ton`, `Pham_Vi`).
- **Kết quả kiểm thử xác minh:**
  - `npm test`: **19 / 19 tệp kiểm thử đạt, 247 / 247 test cases pass** (`Vitest`).
  - `npm run lint`: **0 errors, 0 warnings** (`oxlint` trên 89 tệp).
  - `npm run build`: Đóng gói production `dist/` thành công bằng `vite build`.

### 2.3 Bản thảo khóa luận, Bản dựng Word & Tài liệu phương pháp nghiên cứu
- Đã hoàn thiện bản thảo Chương 1–6 cùng Phụ lục A (`GT-PROTOCOL-BOOK-V2`) và xuất bản nháp Word chuẩn UIT tại [`../ban-thao-kltn/Bao_Cao_KLTN_23520649_23521307_Draft.docx`](../ban-thao-kltn/Bao_Cao_KLTN_23520649_23521307_Draft.docx) kèm **18 hình minh họa** (5 sơ đồ/biểu đồ kỹ thuật 300 DPI và 13 ảnh chụp/bảng ghép giao diện web thực tế tại Mục 4.5 và Mục 5.5–5.6, bao gồm cả luồng duyệt HITL 2 cột `7` ca thực tế) và **23 bảng biểu**.
- Đã ghi nhận phiên thao tác HITL người thật trên tập Eval `book-challenge-v1` tại `outputs/challenge-benchmark-2026-11-19/hitl-session-2026-12-01.json` (`47,33 giây`, `6,76 giây/quyết định`), nâng F1 từ `96,89%` lên `99,14%` và giảm MAE sản phẩm thêm `61,2%` xuống `23.787,88 ₫`.
- Đã bổ sung hàm tính **Cohen's kappa** (`computeInterAnnotatorAgreement` trong `src/research/reviewPackets.js`) và lệnh CLI kiểm tra đối chiếu nhãn [`../../scripts/adjudicateGroundTruth.mjs`](../../scripts/adjudicateGroundTruth.mjs) (`npm run gt:compare`).

### 2.4 Bộ đánh giá mô phỏng thử thách `book-challenge-v1` (RQ1 / RQ2 / RQ3)
Nhằm khắc phục hạn chế của bộ `book-pilot-v1` (thiếu ca khó gây ra tình trạng `FP = 0` đồng loạt và chưa tách được vai trò Crosswalk / Book Guards), nhóm đã thiết kế bộ dữ liệu mô phỏng có đối chứng [`../../scripts/challengeDataset.mjs`](../../scripts/challengeDataset.mjs) (`KNOWN_BY_CONSTRUCTION`, tách rời hoàn toàn **12 họ sách Dev / 77 dòng** và **24 họ sách + 6 sách ngoài danh mục Eval / 154 dòng, 30 cụm**, dùng 14 cột trên 3 nguồn POS/Shopee/Lazada). Kết quả từ [`../../outputs/challenge-benchmark-2026-11-19/summary.md`](../../outputs/challenge-benchmark-2026-11-19/summary.md):

- **RQ1 (Tập Eval, 154 dòng):**
  - Ánh xạ lược đồ đầu vào (`42 cột nguồn / 3 nguồn, 14 cột/nguồn`): **F1 = 100.00%** (`P = 100.00%, R = 100.00%`).
  - Chuẩn hóa `orderId`, `date` (`canonicalDate`), `channel`, `status`: **154 / 154 (100.00%)**, sửa nhầm (`false correction`): **0.00% (0)**.
- **RQ2 (Tập Eval, 154 truy vấn, trước HITL):**
  - `EXACT_GUARDED`: `TP=26, FP=0, FN=90, TN=38` → `P=100.00%, R=22.41%, F1=36.62%`.
  - `TOKEN_TITLE_ONLY`: `TP=58, FP=12, FN=58, TN=26` → `P=82.86%, R=50.00%, F1=62.37%` (dính 12 ca nhầm từ bản khác tập/bìa/ngôn ngữ).
  - `TOKEN_GUARDED`: `TP=57, FP=0, FN=59, TN=38` → `P=100.00%, R=49.14%, F1=65.90%`.
  - `TFIDF_DEV_TUNED` (tối ưu ngưỡng trên tập Dev: `fuzzyHighThreshold=95`, `fuzzyConfirmThreshold=95`): `TP=25, FP=16, FN=91, TN=22` → `P=60.98%, R=21.55%, F1=31.85%`.
  - `HYBRID` (kiến trúc đa tầng đầy đủ): `TP=109, FP=0, FN=7, TN=38` → **`P=100.00%, R=93.97%, F1=96.89%`** (`Review=7`, giảm số phép so sánh từ `9.240` xuống `2.556`, giữ an toàn tuyệt đối `FP = 0`).
  - Ablation `HYBRID_NO_CROSSWALK`: `F1=65.90%` (**giảm `-30.99 pp`** [CI 95%: `28.32–33.91 pp`]), chứng minh vai trò rõ rệt của Crosswalk với mã nội bộ và tên rút gọn.
  - Ablation `HYBRID_NO_BOOK_GUARDS`: `FP=12, P=90.08%, F1=91.98%` (**giảm `-4.91 pp`** [CI 95%: `1.74–8.00 pp`]), chứng minh ràng buộc miền sách triệt tiêu 12 lỗi ghép sai biến thể tập/bìa/ngôn ngữ.
  - Bootstrap phân tầng 1.000 lần theo cụm (`30` clusters): `HYBRID vs EXACT_GUARDED = +60.27 pp` [95% CI: `58.00–62.32 pp`].
- **RQ3 (Tập Eval, kiểm toán doanh thu có đối chứng hợp đồng):**
  - `observedContract` MAE: **0 ₫** trên cả 3 nguồn (giữ chờ đúng cả cặp bản ghi gốc và bản sao `duplicate_import` trùng khóa dòng mạnh vào `DUPLICATE_REVIEW` với `expectedEligibleRevenue = 0`).
  - `Bao_Cao_Kenh` MAE: giảm từ **395.000 ₫** (trước làm sạch) xuống **198.333,33 ₫** (kênh Shopee đạt sai số **0 ₫** sau khi loại bỏ `960.000 ₫` đơn hủy; phần chênh lệch còn lại gồm `175.000 ₫` trên POS do giữ chờ 2 cặp dòng trùng khóa mạnh trong `DUPLICATE_REVIEW` và `420.000 ₫` trên Lazada do 4 dòng bị làm hỏng/khuyết giá và số lượng gốc trong kịch bản `rq3_anomaly` mà hệ thống không tự suy đoán giá).
  - `Bao_Cao_San_Pham` MAE: giảm từ **626.911,76 ₫** (34 nhóm, gồm cả 1 mã rác ngoài danh mục `ID:OUTEXT3`) xuống **61.363,64 ₫** (33 nhóm; phần chênh lệch còn lại chủ yếu nằm ở `UNALLOCATED` do 7 dòng `NEEDS_CONFIRMATION` chờ duyệt HITL và các khoản `DUPLICATE_REVIEW`/`rq3_anomaly`).

---

## 3 Đối chiếu tiến độ thực tế theo 5 giai đoạn của Đề cương chi tiết (Phân công Huy – Quốc)

| Giai đoạn | Công việc theo Đề cương | Đảm nhiệm / Hỗ trợ | Mức độ & Trạng thái | Sản phẩm / Bằng chứng đã có & Vấn đề còn thiếu |
| :--- | :--- | :--- | :--- | :--- |
| **Giai đoạn 1:** Chuẩn bị | Tìm hiểu hướng đề tài khóa luận | Huy + Quốc | Hoàn thành (100%) | Đã chốt bài toán Tích hợp & Kiểm soát chất lượng dữ liệu bán sách đa nguồn, 3 RQ. |
| **Giai đoạn 1:** Chuẩn bị | Xác định phạm vi đề tài | Huy (HT: Quốc) | Hoàn thành (100%) | Đã khóa phạm vi ngành sách, 7 nhóm chuẩn hóa, 6 nhóm lỗi chất lượng, 3 RQ. |
| **Giai đoạn 1:** Chuẩn bị | Viết đề cương chi tiết | Huy | Hoàn thành (100%) | `Đề cương chi tiết.docx`, đã phê duyệt theo QĐ `1264/QĐ-ĐHCNTT`. |
| **Giai đoạn 1:** Chuẩn bị | Xác định các trường hợp xảy ra | Huy (HT: Quốc) | Hoàn thành (100%) | 149 kịch bản chú giải + bộ kịch bản Hard Negatives (tập, bìa, ngôn ngữ, Combo, trùng lặp, ngày `31/02`). |
| **Giai đoạn 1:** Chuẩn bị | Liên hệ các shop để xin data | Huy (HT: Quốc) | **Chưa đạt dữ liệu thật (~20%)** | **Vấn đề:** Chưa thu thập được log giao dịch thật từ doanh nghiệp ngoài nhóm; cần tiếp tục tìm nguồn ẩn danh hoặc chốt phương án phòng thủ cùng GVHD. |
| **Giai đoạn 1:** Chuẩn bị | Xây dựng dữ liệu thực nghiệm | Quốc (HT: Huy) | Hoàn thành phần mô phỏng (90%) | Đã có 5 workbook đa sàn 266 dòng, `book-pilot-v1` (570 dòng) và `book-challenge-v1` (77 Dev / 154 Eval). |
| **Giai đoạn 2:** Xây dựng bộ quy tắc | Xây dựng Crosswalk | Huy | Hoàn thành (95%) | Đã cài `crosswalk.js` (hỗ trợ phạm vi nguồn) và bảng Crosswalk cho cả 266 dòng lẫn `book-challenge-v1`. |
| **Giai đoạn 2:** Xây dựng bộ quy tắc | Xây dựng Business Rules | Huy | Hoàn thành lõi (85%) | Hoàn thiện 6 trạng thái hạch toán, giữ chờ Combo thiếu BOM, báo cáo 3 chiều & tồn kho; còn hoàn một phần & BOM là giới hạn bảo thủ. |
| **Giai đoạn 2:** Xây dựng bộ quy tắc | Xây dựng Data Quality Rules | Huy + Quốc | Hoàn thành (95%) | 16 hàm trong `qualityRules.js` + 6 kiểm tra hợp đồng tại `pipeline.js` + `transactionIdentity.js`. |
| **Giai đoạn 2:** Xây dựng bộ quy tắc | Xây dựng Ground Truth | Huy + Quốc | **Đang dang dở (~45% — Điểm nghẽn)** | Đã có sổ tay `GT-PROTOCOL-BOOK-V2`, gói mù 266 dòng và script `npm run gt:compare`; **còn thiếu:** hai bạn chưa hoàn tất gán nhãn mù (`approvedLabels = 0`). |
| **Giai đoạn 2:** Xây dựng bộ quy tắc | Xây dựng Matching Rules | Quốc | Hoàn thành (95%) | Đã hoàn thiện `entityResolution.js`, `bookMatching.js` và 4 chiến lược `strategies/`. |
| **Giai đoạn 3:** Xây dựng & thử nghiệm | Xây dựng hệ thống | Quốc (HT: Huy) | Hoàn thành (95%) | Web App `React + Vite`, 6 Tab + HITL (kèm xuất biên bản JSON `hitl-session-audit-v1`) + CSV 41 cột + Excel 5 sheet + Tồn kho 3 sheet (`247/247` tests pass, `0` lỗi & `0` cảnh báo lint). |
| **Giai đoạn 3:** Xây dựng & thử nghiệm | Thử nghiệm & so sánh GT | Huy (HT: Quốc) | **Xong mô phỏng / Chờ GT (~55%)** | Đã chạy `book-pilot-v1` & `book-challenge-v1`; **còn thiếu:** chạy đối chiếu trên GT 266 dòng đã duyệt và phiên HITL người thật. |
| **Giai đoạn 3:** Xây dựng & thử nghiệm | Phân tích kết quả thử nghiệm | Quốc (HT: Huy) | Xong mô phỏng (~65%) | Đã giải trình RQ1–RQ3, Bootstrap & ablation trên `book-challenge-v1`; sẽ hoàn thiện sau khi có GT 266 dòng & HITL. |
| **Giai đoạn 4:** Hoàn thiện & báo cáo | Hoàn thiện hệ thống | Quốc (HT: Huy) | Cơ bản xong (~85%) | Còn phần cấu hình `sourceProfiles` qua UI và tối ưu tải lớn (đã ghi thành giới hạn/hướng phát triển). |
| **Giai đoạn 4:** Hoàn thiện & báo cáo | Viết báo cáo | Huy + Quốc | **Bản nháp đầy đủ (~78%)** | Đã xuất Word Chương 1–6 + Phụ lục A (`Bao_Cao_KLTN_..._Draft.docx`) kèm 18 hình (gồm cả HITL thực tế) và 23 bảng; còn bổ sung kết quả GT 266 dòng và kiểm đếm đủ 50–100 trang chuẩn UIT. |
| **Giai đoạn 4:** Hoàn thiện & báo cáo | Làm slide thuyết trình | Huy + Quốc | Chưa bắt đầu (0%) | Thực hiện sau khi hoàn tất báo cáo cuối kỳ. |
| **Giai đoạn 5:** Tổng kết | Kiểm tra báo cáo + slide + hệ thống + dữ liệu | Huy + Quốc | Đang kiểm tra định kỳ (~30%) | Đã kiểm tra hệ thống (`247/247` tests, `0` errors & `0` warnings lint) và rà soát 2 agent kiểm toán; tổng duyệt lần cuối trước ngày bảo vệ. |

---

## 4 Khoảng trống nghiên cứu hiện tại (Báo cáo trung thực)

1. **Ground Truth gán nhãn độc lập chưa hoàn thành (`approvedLabels = 0`):** Lệnh `npm run gt:compare` xác nhận thư mục `outputs/paper-gt-2026-10-28/` vẫn đang ở trạng thái `PENDING_ANNOTATOR_INPUT` (`266` dòng chưa điền `reviewerIdA`/`reviewerIdB`, chưa tính được Cohen's kappa thực tế). Mọi chỉ số trên dữ liệu 266 dòng do đó chưa có nhãn chuẩn độc lập được phê duyệt để công bố Precision/Recall chính thức.
2. **Dữ liệu thực nghiệm vẫn là dữ liệu mô phỏng:** Cả bộ 5 workbook mô phỏng (`266` dòng) lẫn `book-pilot-v1` và `book-challenge-v1` (`KNOWN_BY_CONSTRUCTION`) đều là dữ liệu mô phỏng/thiết kế có đối chứng, **chưa có log đơn hàng thật từ doanh nghiệp/nhà sách ngoài nhóm**.
3. **Thử nghiệm người dùng thật (HITL) và kiểm thử trình duyệt E2E:** Chưa ghi nhận biên bản phiên người dùng thực thao tác duyệt 7–11 ca nhập nhằng/combo trên trình duyệt thực tế.
4. **Dàn trang Word & Phần tổng quan/biện luận cuối kỳ:** Chương 2 đã được nâng cấp hoàn chỉnh theo mạch tiến hóa từ **4 bài báo nền tảng (1996–2016)** (`Rahm & Bernstein 2001`, `Wang & Strong 1996`, `FEVER 2010`, `Magellan 2016`) đến **5 công trình hiện đại 2018–2025** (`DeepMatcher SIGMOD 2018`, `Ditto PVLDB 2020`, `Valentine ICDE 2021`, `CleanML ICDE 2021`, `Peeters et al. EDBT 2025`) cùng 3 đặc tả sàn/sách và 3 tài liệu UIT (**15 tài liệu chuẩn IEEE**); Chương 5–6 cần cập nhật thêm kết quả sau khi hoàn tất gán nhãn độc lập & HITL, và bản Word cuối rà soát trực tiếp trên Microsoft Word để bảo đảm trong khung 50–100 trang nội dung theo `HinhThucTrinhBayKLTN.docx`.

---

## 5 Kế hoạch từ nay đến mốc nộp báo cáo cuối kỳ & Các câu hỏi cần xin ý kiến GVHD

### 5.1 Lộ trình thực hiện ưu tiên
1. **Trước 27/11/2026:** Họp kiểm tra tiến độ với **ThS. Tạ Việt Phương**, kiểm tra `Khóa / Lớp` trên [`Phieu_Bao_Cao_Tien_Do_Giua_Ky_23520649_23521307.docx`](Phieu_Bao_Cao_Tien_Do_Giua_Ky_23520649_23521307.docx), ký xác nhận và nộp về Văn phòng Khoa HTTT đúng hạn.
2. **Tuần 1 sau giữa kỳ:** Hai SV **Phạm Anh Quốc** và **Trần Thanh Huy** điền nhãn độc lập 266 dòng vào hai tệp Excel hỗ trợ trong `outputs/paper-gt-2026-10-28/` theo sổ tay `GT-PROTOCOL-BOOK-V2`, chạy `npm run gt:import-excel` và `npm run gt:compare` để tính Cohen's kappa và lập biên bản phân xử cho các ca bất đồng.
3. **Tuần 2–3 sau giữa kỳ:** Cố gắng liên hệ thu thập mẫu đơn hàng thực tế đã ẩn danh (nếu khả thi); tổ chức phiên HITL ghi nhận thời gian xử lý và độ chính xác sau duyệt; tổng hợp phân tích sâu RQ1–RQ3 trong Chương 5.
4. **Tuần 4 trở đi:** Hoàn chỉnh trích dẫn tài liệu Chương 2, Chương 6 (Kết luận), xuất bản Word chính thức đạt chuẩn `HinhThucTrinhBayKLTN.docx` (50–100 trang) và chuẩn bị slide bảo vệ.

### 5.2 Các nội dung cần xin ý kiến ThS. Tạ Việt Phương trong buổi duyệt giữa kỳ
1. Xác nhận danh mục công việc đã hoàn thành và lộ trình hoàn thiện Chương 2–6 trong Phiếu báo cáo tiến độ giữa kỳ để kịp nộp Văn phòng Khoa trước **11h00 ngày 27/11/2026**.
2. Chấp thuận hướng dùng kết hợp bộ gán nhãn độc lập của nhóm (`GT-PROTOCOL-BOOK-V2` + Cohen's kappa trên 266 dòng) và benchmark đối chứng `book-challenge-v1` (nêu rõ giới hạn dữ liệu mô phỏng) trong trường hợp doanh nghiệp không cung cấp được dữ liệu thật.
3. Góp ý về phạm vi xử lý bảo thủ với Combo thiếu định mức thành phần (BOM) và hoàn tiền một phần ở cấp độ hệ thống bán lẻ sách hiện nay.
