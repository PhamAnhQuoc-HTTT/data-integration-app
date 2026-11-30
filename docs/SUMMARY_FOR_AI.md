# TÓM TẮT DỰ ÁN KLTN (CHO AI AGENT & THÀNH VIÊN NHÓM)

> **Tài liệu đã được đồng bộ ngày 21/11/2026** theo mã nguồn mô-đun hóa (`sales-contract-v2-2026-10-26`) và Quyết định giao đề tài KLTN đợt 1 năm học 2026–2027 số `1264/QĐ-ĐHCNTT` (`07/10/2026`, STT 28).

---

## 1. Thông tin hành chính & Mục tiêu đề tài

- **Tên đề tài chính thức (Tiếng Việt, QĐ 1264/QĐ-ĐHCNTT):** Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn
- **Tên đề tài chính thức (Tiếng Anh, QĐ 1264/QĐ-ĐHCNTT):** Design and evaluation of a multi-source sales data integration and data quality management system
- **Sinh viên thực hiện:** Trần Thanh Huy (MSSV: `23520649`), Phạm Anh Quốc (MSSV: `23521307`)
- **Giảng viên hướng dẫn:** ThS. Tạ Việt Phương — Khoa Hệ thống Thông tin, ĐH CNTT (UIT)
- **Định hướng miền thực nghiệm:** Dữ liệu đơn hàng bán sách đa nguồn (Shopee, Lazada, TikTok Shop, POS) và Master Catalog, vẫn giữ kiến trúc tổng quát cho tích hợp dữ liệu bán hàng đa kênh.

### 3 Câu hỏi nghiên cứu (RQ)
- **RQ1:** Pipeline chuẩn hóa dữ liệu đa nguồn xử lý khác biệt lược đồ (schema), kiểu dữ liệu và giá trị như thế nào?
- **RQ2:** Đối chiếu thực thể nhiều tầng (Exact → Crosswalk → Fuzzy có ràng buộc miền sách → HITL) có cải thiện độ chính xác/độ phủ so với Exact matching và Fuzzy matching đơn lẻ không?
- **RQ3:** Kiểm soát chất lượng dữ liệu và quy tắc nghiệp vụ ảnh hưởng thế nào đến độ tin cậy của báo cáo doanh thu và tồn kho?

---

## 2. Công nghệ & Quy cách hợp đồng đầu ra (`sales-contract-v2-2026-10-26`)

- **Nền tảng ứng dụng:** React 19 + Vite SPA chạy hoàn toàn phía trình duyệt (client-side), `SheetJS (xlsx)`, `lucide-react`, `recharts`.
- **Kiểm thử & Công cụ chất lượng:** `Vitest` (Node.js + `jsdom`), `oxlint`, Vite production build (`npm run build`).
- **Quy mô tệp đầu vào UI:** Tối đa **10 tệp đơn hàng** (`MAX_ORDER_FILES = 10` trong `src/App.jsx`), hỗ trợ thêm **1 tệp Master Catalog** (không bắt buộc — có thể chọn chiến lược Master Source / Bipartite / Clustering khi thiếu Catalog) và **Crosswalk** (cột hoặc tệp ánh xạ mã tương đương).
- **Hợp đồng xuất dữ liệu:**
  - **CSV tích hợp (`exportData.js`):** Chuẩn **41 cột**, mã hóa UTF-8 kèm BOM (`\uFEFF`), có mặt đầy đủ thông tin chuẩn hóa, truy vết định danh giao dịch, trạng thái đối chiếu, điểm tương đồng, trạng thái hạch toán và lý do loại trừ/giữ chờ.
  - **Excel báo cáo kinh doanh (`reportExport.js`):** **5 sheet** (`Ket_Qua_Tich_Hop`, `Bao_Cao_Kenh`, `Bao_Cao_San_Pham`, `Bao_Cao_Thang`, `Doi_Soat_Bao_Cao`).
  - **Excel tồn kho (`inventoryExport.js`):** **3 sheet** (`Master_Sau_Ban`, `Doi_Soat_Ton`, `Pham_Vi`).

---

## 3. Cấu trúc mã nguồn hiện tại (`data-integration-app/`)

```text
data-integration-app/
├── package.json
├── README.md
├── src/
│   ├── App.jsx                          # Điều phối 3 màn hình (upload -> processing -> results 6 tabs), MAX_ORDER_FILES = 10
│   ├── logic/
│   │   ├── pipeline.js                  # Điều phối pipeline 6 bước + hợp nhất kết quả HITL
│   │   ├── fieldMapping.js              # Ánh xạ lược đồ đa nguồn (bảo vệ alias tiền, tách biến thể camelCase/tiếng Việt)
│   │   ├── normalize.js                 # Chuẩn hóa số, tiền VNĐ, ngày (theo locale/channel), mã SKU/ISBN-13, trạng thái
│   │   ├── crosswalk.js                 # Ánh xạ mã tương đương nội bộ (hỗ trợ phạm vi sourceId/channel)
│   │   ├── bookMatching.js              # Ràng buộc miền sách (ISBN, tập/số La Mã, bìa cứng/mềm, tái bản/năm, combo/bộ)
│   │   ├── catalogValidation.js         # Kiểm tra hợp lệ và phát hiện trùng lặp / xung đột trên Master Catalog
│   │   ├── entityResolution.js          # Matching nhiều tầng (Exact -> Crosswalk -> Guarded Fuzzy -> HITL Review Queue)
│   │   ├── transactionIdentity.js       # Sinh khóa giao dịch định danh & phân loại trùng dòng/trùng import
│   │   ├── qualityRules.js              # Bộ luật kiểm soát chất lượng dữ liệu đa tầng + phân nhóm 6 nhóm lỗi
│   │   ├── reconciliation.js            # Phân loại ứng viên HITL, thống kê tiến độ & xuất biên bản phiên duyệt (hitl-session-audit-v1)
│   │   ├── businessReports.js           # Tổng hợp báo cáo theo Kênh, Sản phẩm, Tháng & kiểm toán loại trừ
│   │   ├── exportData.js                # Xuất CSV 41 cột UTF-8 BOM
│   │   ├── reportExport.js              # Xuất Excel báo cáo kinh doanh 5 sheet
│   │   ├── inventory.js                 # Tính tồn sau bán từ tồn đầu kỳ, xử lý hoàn kho an toàn, chống tồn âm
│   │   ├── inventoryExport.js           # Xuất Excel tồn kho 3 sheet
│   │   ├── bipartiteMatching.js         # Ghép đối chiếu khi không có Catalog
│   │   ├── researchEvaluation.js        # Tính metrics RQ1/RQ2/RQ3 (TF-IDF, Precision/Recall/F1, Bootstrap phân tầng)
│   │   ├── uiConfig.js / uiPresentation.js
│   │   ├── strategies/                  # Strategy Pattern cho Entity Resolution
│   │   │   ├── index.js
│   │   │   ├── catalogStrategy.js
│   │   │   ├── masterSourceStrategy.js
│   │   │   ├── bipartiteStrategy.js
│   │   │   └── clusteringStrategy.js
│   │   └── __tests__/                   # 13 tệp kiểm thử lõi (logic, marketplace, regression, identity, masterSource, ...)
│   ├── components/
│   │   ├── common/                      # Badge.jsx, ErrorBoundary.jsx
│   │   ├── dashboard/                   # MetricStatCards.jsx
│   │   ├── layout/                      # Header.jsx, PipelineProgress.jsx
│   │   ├── modals/                      # AdvancedConfigModal.jsx, ResetConfirmModal.jsx, useDialogFocus.js
│   │   ├── tabs/                        # OverviewTab, IssuesTab, HitlWorkbenchTab, ScientificReportTab, InventoryTab, MasterDataGridTab
│   │   ├── upload/                      # OrdersDropzone, CatalogDropzone, MappingDetails, PresetSelector
│   │   └── __tests__/                   # presentation.test.jsx, uiFlow.test.jsx
│   └── research/
│       ├── paperBenchmark.js            # Chuẩn bị ablation baselines + chấm điểm RQ1/RQ2/RQ3 trên benchmark
│       ├── reviewPackets.js             # Sinh blind annotation packets (ẩn đáp án) & computeInterAnnotatorAgreement (Cohen's kappa)
│       └── __tests__/                   # paperBenchmark.test.js, reviewPackets.test.js, challengeDataset.test.js
├── scripts/
│   ├── auditHuyData.test.jsx            # Kiểm thử luồng UI & dữ liệu 5 workbook Huy (266 dòng đơn hàng / 57 sách)
│   ├── bookDataset.mjs                  # Bộ mô phỏng pilot `book-pilot-v1` (KNOWN_BY_CONSTRUCTION)
│   ├── challengeDataset.mjs             # Bộ mô phỏng thử thách `book-challenge-v1` (hard negatives, tách dev/eval theo họ sách)
│   ├── evaluateResearch.mjs             # Chạy đánh giá theo `bookDataset.mjs`
│   ├── runPaperPilot.mjs                # Sinh `outputs/paper-pilot-2026-10-28/`
│   ├── runChallengeBenchmark.mjs        # Sinh `outputs/challenge-benchmark-2026-11-19/`
│   ├── createPaperReviewPackets.mjs     # Sinh `outputs/paper-gt-2026-10-28/` (blind packets cho 2 người gán nhãn)
│   ├── gtExcelHelper.mjs                # Xuất/nhập 2 tệp Excel hỗ trợ Quốc & Huy điền nhãn GT 266 dòng (`gt:export-excel` / `gt:import-excel`)
│   ├── adjudicateGroundTruth.mjs        # Kiểm tra hoàn tất gán nhãn & tính Cohen's kappa (`npm run gt:compare`)
│   └── build_kltn_docx.py               # Kết xuất tự động bản Word KLTN & Báo cáo giữa kỳ chuẩn UIT (`npm run docs:word`)
├── Ground Truth/                        # Workbook & nhãn tham chiếu gốc của Huy (KHÔNG ĐƯỢC GHI ĐÈ)
├── outputs/
│   ├── hitl-demo-2026-10-09/verify.test.js
│   ├── paper-pilot-2026-10-28/
│   ├── paper-gt-2026-10-28/             # manifest.json hiện có approvedLabels = 0; kèm 2 tệp Excel GT cho Quốc & Huy
│   └── challenge-benchmark-2026-11-19/
└── docs/
    ├── SUMMARY_FOR_AI.md                # Tài liệu này
    ├── IMPLEMENTATION_NOTES.md
    ├── DAC_TA_DAU_RA_VA_GROUND_TRUTH.md
    ├── KIEM_TOAN_DATA_HUY_2026_10_10.md
    ├── Đề cương chi tiết.docx
    ├── tien-do-gk/                      # Hồ sơ báo cáo tiến độ giữa kỳ HK1 2026–2027 (QĐ 1264/QĐ-ĐHCNTT)
    └── ban-thao-kltn/                   # Chương 1–6 + Phụ lục A (`Bao_Cao_KLTN_..._Draft.docx`), Chương 2 tập trung 4 bài báo trụ cột (10 tài liệu IEEE)
```

---

## 4. Lệnh kiểm tra & Thực nghiệm chuẩn

| Lệnh | Mục đích |
| :--- | :--- |
| `npm test` | Chạy toàn bộ **19 tệp kiểm thử / 247 test cases** bằng Vitest |
| `npm run lint` | Chạy kiểm tra tĩnh `oxlint` (**0 errors, 0 warnings**) |
| `npm run build` | Đóng gói production bằng Vite (`dist/`) |
| `npm run audit:gt` | Kiểm toán bảo toàn Ground Truth và dữ liệu Huy |
| `npm run paper:pilot` | Chạy benchmark mô phỏng pilot `book-pilot-v1` |
| `npm run evaluate:challenge` | Chạy benchmark mô phỏng thử thách `book-challenge-v1` (có bootstrapping 1.000 lần theo cụm) |
| `npm run paper:review-packets` | Sinh gói blind annotation cho 2 người gán nhãn độc lập |
| `npm run gt:export-excel` / `npm run gt:import-excel` | Xuất/nhập 2 tệp Excel điền nhãn 266 dòng vào `reviewer-A.json` / `reviewer-B.json` |
| `npm run gt:compare` | Tính Cohen's kappa giữa hai gói nhãn và xuất hàng đợi phân xử khi đủ nhãn |
| `npm run docs:word` | Xuất bản Word KLTN (`Bao_Cao_KLTN_23520649_23521307_Draft.docx`) & Giữa kỳ (`Bao_Cao_Tien_Do_Giua_Ky_Chi_Tiet_...docx`) |

---

## 5. Ràng buộc khoa học & Trạng thái trung thực hiện tại

1. **Nguyên tắc bảo toàn dữ liệu gốc:** Tuyệt đối không chỉnh sửa hoặc ghi đè `sample-data/`, `Ground Truth/`, các tệp mẫu Word gốc trong `docs/tien-do-gk/`, hay `outputs/paper-gt-2026-10-28/reviewer-*.json` khi chưa có thao tác gán nhãn thật từ người dùng.
2. **Phân biệt 3 lớp dữ liệu thực nghiệm:**
   - **Dữ liệu mô phỏng pilot & challenge (`book-pilot-v1`, `book-challenge-v1`):** Gán nhãn `KNOWN_BY_CONSTRUCTION` dùng để kiểm chứng hành vi kiến trúc và phân tách ablation trong điều kiện có đối chứng, **không thay thế dữ liệu doanh nghiệp thật**.
   - **Bộ 5 workbook mô phỏng của nhóm (`Ground Truth/`, 266 dòng đơn hàng / 57 sách catalog):** Gói nhãn blind độc lập trong `outputs/paper-gt-2026-10-28/manifest.json` hiện vẫn ở `approvedLabels = 0` (`PENDING_ANNOTATOR_INPUT`) vì SV1 và SV2 chưa hoàn thành gán nhãn mù và phân xử.
   - **Dữ liệu doanh nghiệp thật:** Chưa thu thập được.
3. **Không suy diễn nghiệp vụ:** Không tự tách combo nếu thiếu bảng định mức thành phần (BOM); không tự coi mã trùng là khớp sản phẩm khi xung đột ISBN, tập, bìa, tái bản hoặc ngôn ngữ; không ghi nhận doanh thu đối với bản ghi trùng import (`duplicate_import` -> `expectedEligibleRevenue = 0`).
