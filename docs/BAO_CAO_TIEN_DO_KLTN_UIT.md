# BÁO CÁO TIẾN ĐỘ THỰC HIỆN KHÓA LUẬN TỐT NGHIỆP
## Đề tài: Hệ Thống Tích Hợp & Quản Trị Chất Lượng Dữ Liệu Bán Hàng Đa Kênh
### Multi-source Sales Data Integration and Data Quality Management System

- **Khoa:** Hệ thống Thông tin — Trường ĐH Công nghệ Thông tin (UIT — ĐHQG-HCM)
- **Sinh viên thực hiện:** Phạm Anh Quốc & Trần Thanh Huy
- **Thời gian báo cáo dự kiến:** 10/10/2026 – 11/10/2026

---

## MỤC LỤC
1. [Tổng Quan Tiến Độ & Định Vị 3 Câu Hỏi Nghiên Cứu](#1-tổng-quan-tiến-độ--định-vị-3-câu-hỏi-nghiên-cứu)
2. [Cấu Trúc Hệ Thống & Ý Nghĩa Từng Tệp Tin (File Map)](#2-cấu-trúc-hệ-thống--ý-nghĩa-từng-tệp-tin-file-map)
3. [Phân Tích 4 Khối Logic Cốt Lõi (Core Technical Logics)](#3-phân-tích-4-khối-logic-cốt-lõi-core-technical-logics)
4. [Kịch Bản Thuyết Trình & Live Demo 10 Phút](#4-kịch-bản-thuyết-trình--live-demo-10-phút)
5. [Bộ Câu Hỏi Chất Vấn Dự Báo & Câu Trả Lời Chuẩn Học Thuật](#5-bộ-câu-hỏi-chất-vấn-dự-báo--câu-trả-lời-chuẩn-học-thuật)

---

## 1. TỔNG QUAN TIẾN ĐỘ & ĐỊNH VỊ 3 CÂU HỎI NGHIÊN CỨU

### 1.1. Tình trạng hoàn thành kỹ thuật (Technical Status)
- **Core Processing Engine (Logic):** Hoàn thành **100%**. Bộ test tự động (Vitest) đạt **62/62 test cases PASS (100%)**.
- **Frontend Architecture:** Hoàn thành **100%**. Đã chuyển đổi hoàn toàn sang kiến trúc Modular Component (14 components chuyên biệt), thiết kế theo phong cách Enterprise Data Platform (Tone màu Slate/Indigo/Emerald, 100% vector SVG Lucide, font `Inter` + `JetBrains Mono`).
- **Khả năng triển khai:** Đã kiểm thử Production Build thành công, hỗ trợ xuất file kép: Excel (`.xlsx` tự động căn chỉnh độ rộng cột) và CSV (`.csv` chuẩn UTF-8 BOM).

### 1.2. Mối liên hệ chặt chẽ với 3 Câu hỏi Nghiên cứu (Research Questions)

| Mã RQ | Mục tiêu Khoa học | Module Hiện thực hóa | Đóng góp & Kết quả kỹ thuật |
| :--- | :--- | :--- | :--- |
| **RQ1** | **Chuẩn hóa Đa nguồn & Tiền xử lý** *(Data Preprocessing & Normalization)* | `fieldMapping.js`<br>`normalize.js` | - **Specificity Scoring Schema Matching**: Tránh va chạm chuỗi con (VD: cột "Tác giả" không bị cướp nhầm vào "Giá bán").<br>- **Unpivot đa chi nhánh**: Tự động chuyển đổi bảng ngang phân phối (báo cáo FAHASA) thành bảng quan hệ phẳng.<br>- **8 nhóm chuẩn hóa**: Mã SKU, Text Unicode NFC, Ngày tháng (ISO Date & Excel date serial), Kênh bán, Trạng thái đơn, Số học tiền tệ, Encoding, ISBN-13 checksum. |
| **RQ2** | **Đối chiếu Thực thể** *(Multi-tier Entity Resolution & Strategy Pattern)* | `entityResolution.js`<br>`bipartiteMatching.js`<br>`strategies/*` | - **Multi-tier ER (3 tầng)**: Tầng 1 (Exact SKU) $\rightarrow$ Tầng 2 (Bảng Crosswalk) $\rightarrow$ Tầng 3 (Fuzzy Token-Sort).<br>- **Strategy Pattern (Chế độ không có Catalog)**: Hỗ trợ Bipartite Matching (kèm Progressive Bipartite cho $\ge 3$ nguồn), Clustering, Master Source.<br>- **HITL Active Learning**: Phân hệ đối soát có giám sát cho vùng nghi ngờ (70% - 90%). |
| **RQ3** | **Kiểm soát Chất lượng & Đảm bảo Doanh thu** *(Data Governance & Revenue Assurance)* | `qualityRules.js`<br>`pipeline.js` | - **6 chiều xung đột**: Schema, Entity, Value, Temporal, Semantic, Technical.<br>- **3 mức xử lý an toàn**: `AUTO_FIXED`, `NEEDS_CONFIRMATION`, `FLAGGED_ONLY`.<br>- **Revenue Assurance Audit**: Bóc tách 100% doanh thu ảo từ đơn hủy/hoàn; đo lường độ giảm phân mảnh tên sản phẩm; phòng ngừa thất thoát lệch giá. |

---

## 2. CẤU TRÚC HỆ THỐNG & Ý NGHĨA TỪNG TỆP TIN (FILE MAP)

### 2.1. Phân hệ Thuật toán Xử lý Lõi (`src/logic/`)

1. **`fieldMapping.js` (Schema Detection & Unpivot Engine):**
   - *Nhiệm vụ:* Tự động nhận diện tên cột từ tệp thô bằng thuật toán chấm điểm độ đặc thù (Specificity Scoring) kết hợp regex ranh giới từ `(^|\s)${pattern}(\s|$)`.
   - *Điểm nhấn:* Nhận diện cấu trúc bảng phân phối đa chi nhánh (báo cáo FAHASA) và tự động Unpivot các cột chi nhánh thành từng dòng dữ liệu bán lẻ.
2. **`normalize.js` (8-Group Normalization Suite):**
   - *Nhiệm vụ:* Làm sạch và chuẩn hóa dữ liệu theo 8 nhóm thuộc tính nghiệp vụ.
   - *Hàm tiêu biểu:* `normalizeDate` (hỗ trợ cả chuỗi ngày/giờ tiếng Việt và số serial ngày 5 chữ số của Excel), `normalizeOrderStatus` (nhận diện chính xác đơn hủy/trả tiếng Việt có dấu), `normalizeNumber`, `validateISBN13`.
3. **`entityResolution.js` (Multi-tier Matching Engine - RQ2):**
   - *Nhiệm vụ:* Đối chiếu thực thể 3 tầng khi có Danh mục chuẩn (Master Catalog).
   - *Tầng 1:* Khớp mã định danh chính xác (Exact SKU/Barcode).
   - *Tầng 2:* Tra cứu qua bảng ánh xạ bí danh / mã tương đương (Crosswalk Lookup).
   - *Tầng 3:* So sánh độ tương đồng xấp xỉ qua thuật toán Fuzzy Token-Sort (loại bỏ thứ tự từ, dấu câu, chuẩn hóa khoảng trắng).
4. **`bipartiteMatching.js` & `strategies/bipartiteStrategy.js` (Cơ chế Ghép Cặp Tối Ưu Bipartite):**
   - *Nhiệm vụ:* Giải quyết triệt để tranh chấp thực thể giữa các nguồn đơn hàng khi **không có Master Catalog**.
   - *Điểm nhấn:* Triển khai **Progressive Bipartite Matching** khi có từ 3 nguồn trở lên: Ghép nguồn 1 với nguồn 2 thành Catalog đại diện tích lũy, sau đó ghép tiếp nguồn 3, nguồn 4 vào Catalog này mà không làm sót bản ghi `UNRESOLVED`.
5. **`strategies/` (Strategy Pattern Registry):**
   - Gồm `catalogStrategy.js`, `bipartiteStrategy.js`, `clusteringStrategy.js`, `masterSourceStrategy.js`, `index.js`.
   - Tuân thủ nguyên lý Đóng/Mở (Open/Closed Principle - OCP), cho phép mở rộng thuật toán ghép nối mà không sửa code pipeline chính.
6. **`qualityRules.js` (6-Dimensional Data Quality Framework - RQ3):**
   - *Nhiệm vụ:* Kiểm tra 6 chiều xung đột dữ liệu:
     1. *Xung đột cấu trúc (Schema Conflict)*: Thiếu trường bắt buộc, sai kiểu dữ liệu.
     2. *Xung đột thực thể (Entity Conflict)*: Không khớp danh mục, nghi ngờ thực thể.
     3. *Xung đột giá trị (Value Conflict)*: Số lượng $\le 0$, giá bán âm, lệch giá niêm yết quá ngưỡng `priceDeviationThreshold`, sai checksum ISBN-13.
     4. *Xung đột thời gian (Temporal Conflict)*: Ngày đặt tương lai, ngày đặt trước 2000, định dạng ngày thô có lẫn giờ.
     5. *Xung đột ngữ nghĩa (Semantic Conflict)*: Kênh bán hoặc trạng thái viết sai quy chuẩn từ điển.
     6. *Xung đột kỹ thuật (Technical Conflict)*: Trùng lặp mã đơn hàng (Duplicate Order ID).
   - *Cơ chế 3 mức an toàn:* `AUTO_FIXED` (ghi nhận đã tự sửa), `NEEDS_CONFIRMATION` (đẩy sang tab duyệt tay), `FLAGGED_ONLY` (cảnh báo kiểm toán).
7. **`pipeline.js` (Pipeline Orchestrator & Governance Auditor):**
   - *Nhiệm vụ:* Điều phối toàn bộ luồng dữ liệu từ lúc nạp tệp thô đến khi xuất dataset sạch.
   - *Tính năng quan trọng:* Đo lường chỉ số quản trị thô ban đầu (Pre-integration Baseline), thực thi pipeline, lọc bỏ hoàn toàn doanh thu từ đơn hủy/hoàn để tạo ra chỉ số **Doanh Thu Sạch (Clean Net Revenue)**.

---

### 2.2. Phân hệ Giao diện Người Dùng (`src/components/` & `App.jsx`)

1. **`layout/Header.jsx` & `PipelineProgress.jsx`:**
   - Header chuẩn học thuật UIT, thanh công cụ xuất dữ liệu kép (Excel/CSV), nút đổi cấu hình.
   - Thanh tiến trình trực quan hóa quy trình DAG 4 giai đoạn chuẩn Big Data Pipeline.
2. **`upload/OrdersDropzone.jsx` & `CatalogDropzone.jsx`:**
   - Hỗ trợ kéo thả tối đa 4 tệp đơn hàng và 1 tệp Master Catalog.
   - Nhận diện tự động kênh bán từ tên tệp (Shopee, TikTok, POS,...), hiển thị chip số cột đã mapping thành công.
3. **`upload/PresetSelector.jsx` & `modals/AdvancedConfigModal.jsx`:**
   - Cung cấp 3 gói cấu hình nghiệp vụ sẵn có: **Tiêu chuẩn (70%-90%, lệch giá 30%)**, **Nghiêm ngặt (85%-95%, lệch giá 15%)**, **Tự động hóa cao (55%-80%, lệch giá 50%)**.
   - Cho phép chuyên viên tinh chỉnh thanh trượt siêu tham số và lựa chọn Strategy Pattern.
4. **`dashboard/MetricStatCards.jsx`:**
   - 4 thẻ KPI đồng bộ tỷ lệ đối xứng, padding chuẩn 24px thoáng đãng: Tổng đơn, Tỷ lệ định danh (kèm nhãn RQ2), Số xung đột chất lượng, Doanh thu thực tế sạch (ghi chú rõ số tiền đơn hủy đã trừ).
5. **`tabs/OverviewTab.jsx`:**
   - Biểu đồ phân bổ doanh thu theo kênh và Top sản phẩm bán chạy nhất (đã loại trừ đơn hủy).
6. **`tabs/IssuesTab.jsx`:**
   - Bảng phân tích 6 chiều xung đột dữ liệu với bộ lọc theo loại lỗi tức thì.
7. **`tabs/HitlWorkbenchTab.jsx` (Human-in-the-Loop Studio):**
   - Thiết kế dạng Diff View 2 cột đối chiếu: Bản ghi thô từ đơn hàng ⇄ Đề xuất chuẩn từ Catalog kèm điểm % tương đồng và 2 nút hành động: `✅ Chấp thuận ghép` / `❌ Từ chối ghép`.
8. **`tabs/ScientificReportTab.jsx` (Báo Cáo Đối Chứng Học Thuật RQ1-RQ2-RQ3):**
   - Bảng so sánh khoa học: **Exact Matching vs Multi-tier Matching** kèm mức độ cải thiện (Improvement Delta).
   - Báo cáo kiểm toán thất thoát doanh thu ảo và độ hội tụ thực thể duy nhất.
9. **`tabs/MasterDataGridTab.jsx`:**
   - Bảng tra cứu dữ liệu tích hợp toàn diện, tìm kiếm tức thì theo từ khóa, sao chép mã đơn 1-click, hỗ trợ xuất Excel (`.xlsx`) và CSV (`.csv`).

---

## 3. PHÂN TÍCH 4 KHỐI LOGIC CỐT LÕI (CORE TECHNICAL LOGICS)

### 3.1. Logic 1: Schema Matching Specificity Scoring & Unpivot Đa Chi Nhánh (RQ1)
- **Vấn đề thực tế:** Tiêu đề cột trong Excel bán lẻ rất hỗn loạn. Ví dụ: cột "Tác giả" (`tac gia`) chứa từ khóa `"gia"`, nếu dùng `.includes("gia")` thông thường thì cột tác giả sẽ cướp nhầm vị trí của cột "Giá bán"!
- **Giải pháp:** Áp dụng **Specificity Scoring** (chấm điểm độ đặc thù) kết hợp ranh giới từ Regex `(^|\s)${pattern}(\s|$)` và danh sách từ loại trừ âm (`!tac gia`, `!don gia`). Cột nào có điểm khớp chính xác cao nhất mới được gán, loại bỏ 100% xung đột cột.
- **Unpivot bảng ngang:** Nhận diện các cột chi nhánh FAHASA (dạng `GDNSBT - Long Bình Tân`, `GDNSTD - Thủ Đức`), tự động unpivot đưa số lượng tồn/bán về từng dòng giao dịch chuẩn quan hệ.

### 3.2. Logic 2: Multi-tier Entity Resolution & Bipartite Graph Matching (RQ2)
- **Thuật toán 3 Tầng:**
  1. *Tầng 1 (Exact ID):* Độ phức tạp $O(1)$ qua Hash Map SKU/Barcode chuẩn hóa.
  2. *Tầng 2 (Crosswalk Lookup):* Ánh xạ mã nội bộ tương đương giữa các hệ thống ERP.
  3. *Tầng 3 (Fuzzy Token-Sort):* Xử lý tên sản phẩm bị đảo từ, viết tắt, dư khoảng trắng hoặc thiếu dấu tiếng Việt.
- **Progressive Bipartite Matching (Khi không có Catalog):**
  - Ghép cặp tối ưu $G = (U, V, E)$ giữa 2 nguồn đầu tiên bằng thuật toán Greedy Bipartite dựa trên trọng số tương đồng.
  - Tổng hợp thành Catalog đại diện (Canonical Catalog).
  - Với nguồn thứ 3, thứ 4: Ghép lũy tiến vào Catalog đại diện này, giải quyết triệt để vấn đề thuật toán đồ thị 2 phía gốc chỉ hỗ trợ 2 tập hợp.

### 3.3. Logic 3: Quản Trị Chất Lượng Dữ Liệu 6 Chiều & 3 Mức Xử Lý An Toàn (RQ3)
- Thay vì chỉ xóa dòng lỗi như các hệ sinh thái ETL đơn giản, hệ thống áp dụng triết lý Quản trị Dữ liệu (Data Governance):
  - **`AUTO_FIXED`**: Lỗi định dạng có thể suy diễn an toàn (VD: ngày có giờ $\rightarrow$ cắt lấy ngày ISO, tên kênh viết thường $\rightarrow$ chuẩn hóa từ điển, số âm $\rightarrow$ abs). Ghi nhận nhật ký để kiểm toán.
  - **`NEEDS_CONFIRMATION`**: Xung đột có tính chất nghi ngờ (Fuzzy Score nằm trong khoảng 70% – 90%). Đẩy về phân hệ Human-in-the-Loop để con người ra quyết định.
  - **`FLAGGED_ONLY`**: Dị thường nghiêm trọng cần bảo lưu phục vụ kế toán/kiểm toán (lệch giá $> 30\%$, mã ISBN-13 sai số kiểm tra, đơn hàng trùng lặp).

### 3.4. Logic 4: Đảm Bảo Doanh Thu Thực (Revenue Assurance) & Loại Bỏ Doanh Thu Ảo
- Trong thương mại điện tử, các đơn hàng có trạng thái "Đã hủy", "Trả hàng", "Hoàn tiền" chiếm tỷ trọng lớn.
- Báo cáo quản trị thô nếu cộng dồn trường `thanh_tien` sẽ dẫn đến **doanh thu ảo (Phantom Revenue)**, làm sai lệch quyết định kinh doanh.
- Hệ thống áp dụng hàm `normalizeOrderStatus` nhận diện chính xác tiếng Việt có dấu, trừ bỏ hoàn toàn doanh thu từ các đơn hủy/hoàn khỏi chỉ số `Doanh Thu Sạch (Clean Net Revenue)` và xuất báo cáo `cancelledRevenuePrevented` cho kế toán.

---

## 4. KỊCH BẢN THUYẾT TRÌNH & LIVE DEMO 10 PHÚT

```
[Thời gian: 10 - 15 phút họp Online với Thầy]
```

### Bước 1: Mở đầu & Báo cáo Tiến độ (2 phút)
> *"Thưa Thầy, hôm nay nhóm em xin phép báo cáo tiến độ Khóa luận tốt nghiệp với đề tài 'Hệ Thống Tích Hợp & Quản Trị Chất Lượng Dữ Liệu Bán Hàng Đa Kênh'. Hiện tại nhóm em đã hoàn thiện 100% phân hệ xử lý dữ liệu lõi với 62/62 unit test cases tự động đạt chuẩn. Giao diện người dùng đã được tái thiết kế theo chuẩn Enterprise Data Platform, gắn liền trực tiếp với 3 câu hỏi nghiên cứu RQ1, RQ2 và RQ3."*

### Bước 2: Demo Kịch bản 1 — Tích hợp Đa kênh với Master Catalog (4 phút)
1. Mở trang chủ ứng dụng tại `http://localhost:5173/` (hoặc Live Demo Vercel).
2. Kéo thả 2 tệp đơn hàng: `Don_Hang_Shopee.xlsx` và `Don_Hang_TikTok_Shop.xlsx` vào ô **"Tệp Đơn Hàng Đa Nguồn"**. Chỉ cho Thầy thấy hệ thống tự động nhận diện tên kênh bán và số cột mapping.
3. Kéo tệp `Danh_Muc_Sach_Master.xlsx` vào ô **"Danh Mục Sản Phẩm Gốc"**.
4. Nhấn **"Khởi Chạy Pipeline Tích Hợp & Kiểm Toán"**.
5. Thuyết minh tiến trình DAG 4 bước mô phỏng luồng xử lý.
6. Khi ra kết quả:
   - **Thẻ KPI:** Chỉ ra tổng đơn hàng, tỷ lệ định danh đạt trên 90%, số lỗi phát hiện và doanh thu thực tế đã bóc tách đơn hủy.
   - **Tab HITL ("👆 Đối Soát Thực Thể HITL"):** Trình diễn cho Thầy thấy các sản phẩm có độ tương đồng nghi ngờ (80%-85%), giải thích cơ chế con người tham gia phê duyệt (Human-in-the-Loop). Nhấn `Chấp thuận ghép` và chỉ cho Thầy thấy tỷ lệ định danh trên Dashboard tăng lên theo thời gian thực!
   - **Tab Báo Cáo Học Thuật:** Mở tab `[RQ1-RQ2-RQ3]` chỉ cho Thầy thấy bảng so sánh thực nghiệm: Exact Matching chỉ đạt ~45%, trong khi Multi-tier Matching đạt trên 90% (Cải thiện rõ rệt +45%).

### Bước 3: Demo Kịch bản 2 — Chế độ không có Master Catalog (Strategy Pattern) (3 phút)
1. Nhấn nút **"Đổi file"**.
2. Chỉ nạp 2 tệp đơn hàng Shopee và TikTok, **bỏ trống ô Master Catalog**.
3. Mở nút **"Gói cấu hình"** $\rightarrow$ chọn **Strategy Pattern** $\rightarrow$ chọn **"Cơ chế 3: Bipartite Graph Matching"**.
4. Nhấn chạy: Hệ thống tự động ghép cặp 1-1 tối ưu giữa Shopee và TikTok, tự động tổng hợp ra Master Catalog đại diện (Canonical Catalog) mà không làm phát sinh chu trình tranh chấp.

### Bước 4: Demo Tính năng Xuất File & Tổng kết (1 phút)
1. Nhấn nút **`Xuất Excel (.xlsx)`** trên Header.
2. Mở file Excel vừa tải về chứng minh cho Thầy thấy các cột được căn chỉnh độ rộng chuẩn xác, tiếng Việt hiển thị sắc nét không lỗi font, ghi nhận đầy đủ trạng thái đối soát và vấn đề chất lượng.

---

## 5. BỘ CÂU HỎI CHẤT VẤN DỰ BÁO & CÂU TRẢ LỜI CHUẨN HỌC THUẬT

#### ❓ Câu hỏi 1: "Tại sao nhóm lại dùng Fuzzy Token-Sort ở Tầng 3 thay vì khoảng cách Levenshtein đơn thuần?"
> **Trả lời:**  
> *"Dạ thưa Thầy, trong thương mại điện tử, người bán thường chèn thêm từ ngữ khuyến mãi hoặc đảo trật tự từ (ví dụ: 'Đắc Nhân Tâm - Dale Carnegie' so với 'Dale Carnegie - Sách Đắc Nhân Tâm bìa mềm'). Thuật toán Levenshtein so sánh khoảng cách ký tự theo thứ tự tuyến tính nên khi đảo từ sẽ cho điểm tương đồng rất thấp (< 40%). Trong khi đó, Fuzzy Token-Sort tiến hành tách từ (tokenize), loại bỏ dấu câu, sắp xếp lại các từ theo thứ tự bảng chữ cái rồi mới tính điểm tương đồng. Nhờ vậy, Fuzzy Token-Sort đạt độ tin cậy vượt trội đối với dữ liệu sản phẩm đa kênh."*

#### ❓ Câu hỏi 2: "Tại sao nhóm chọn kiến trúc Rule-based kết hợp Heuristic mà không dùng Machine Learning / LLM cho việc đối chiếu thực thể?"
> **Trả lời:**  
> *"Dạ thưa Thầy, nhóm chọn Multi-tier Rule-based kết hợp Heuristic vì 3 lý do khoa học và thực tiễn trong ngành HTTT:*  
> *1. **Tính giải thích được (Explainability):** Trong kiểm toán kế toán và quản trị dữ liệu, mọi quyết định gán mã SKU hay gán cờ lệch giá đều phải có căn cứ rõ ràng (do mã exact, do crosswalk hay do fuzzy score vượt ngưỡng), điều mà mô hình hộp đen khó đáp ứng.*  
> *2. **Hiệu năng & Chi phí:** Thuật toán 3 tầng xử lý hàng nghìn dòng dữ liệu ngay trên trình duyệt Client-side trong chưa đầy 1 giây mà không tốn chi phí gọi API hay GPU.*  
> *3. **Bảo mật dữ liệu:** Doanh nghiệp không phải gửi dữ liệu giá và doanh thu nhạy cảm lên máy chủ bên ngoài."*

#### ❓ Câu hỏi 3: "Khi không có Master Catalog, làm sao thuật toán Bipartite xử lý được nếu người dùng nạp từ 3 đến 4 file đơn hàng?"
> **Trả lời:**  
> *"Dạ thưa Thầy, thuật toán Bipartite Matching gốc chỉ áp dụng cho đồ thị 2 phía $G = (U, V, E)$. Nhóm em đã giải quyết bài toán $N \ge 3$ nguồn bằng kỹ thuật **Progressive Bipartite Matching (Ghép cặp lũy tiến)**:*  
> *- Bước 1: Ghép tối ưu Nguồn 1 và Nguồn 2 $\rightarrow$ Tổng hợp thành một Canonical Catalog tích lũy.*  
> *- Bước 2: Chuyển Canonical Catalog thành tập đỉnh nguồn, ghép tối ưu tiếp với Nguồn 3.*  
> *- Bước 3: Lặp lại quá trình với Nguồn 4. Nhờ vậy, các sản phẩm không bị bỏ sót thành UNRESOLVED và luôn đảm bảo quan hệ ánh xạ nhất quán."*

#### ❓ Câu hỏi 4: "Tại sao đơn hàng Đã hủy vẫn xuất hiện trong bảng dữ liệu kết quả mà lại bị trừ ra khỏi Doanh thu sạch?"
> **Trả lời:**  
> *"Dạ thưa Thầy, đây là nguyên lý cốt lõi của Data Governance (Quản trị Dữ liệu):*  
> *- **Tính toàn vẹn dữ liệu (Data Lineage & Traceability):** Hệ thống không được phép tự tiện xóa bản ghi của người dùng, vì đơn hủy vẫn có giá trị kiểm toán vận hành (đo lường tỷ lệ hủy đơn của kênh).*  
> *- **Đảm bảo độ tin cậy báo cáo (Revenue Assurance):** Để tránh 'doanh thu ảo', hệ thống gắn nhãn trạng thái và trừ bỏ phần tiền của đơn hủy khỏi chỉ số Doanh Thu Sạch (Clean Net Revenue), đồng thời báo cáo rõ số tiền đã loại trừ (`cancelledRevenuePrevented`) để đối soát với kế toán."*
