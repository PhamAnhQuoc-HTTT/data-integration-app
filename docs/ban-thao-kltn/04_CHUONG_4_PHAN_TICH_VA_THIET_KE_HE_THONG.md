# Chương 4 Phân tích, thiết kế và triển khai hệ thống

Hệ thống phần mềm của khóa luận được phân tích, thiết kế và hiện thực hóa theo hợp đồng quy tắc phiên bản `sales-contract-v2-2026-10-26` phục vụ đề tài **Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn** (QĐ giao đề tài số `1264/QĐ-ĐHCNTT`, ngày 07/10/2026). Chương này trình bày hồ sơ phân tích yêu cầu, kiến trúc phần mềm, mô hình UML (Use Case, Class Diagram theo Strategy Pattern, Sequence Diagram), cấu trúc dữ liệu đầu ra 41 cột cùng 5 sheet báo cáo Excel, kết quả kiểm thử triển khai và các giới hạn kỹ thuật của bản hiện hành. Các số liệu kiểm thử phần mềm ở Mục 4.6 xác minh tính nhất quán cài đặt, không thay thế đánh giá độ chính xác trên Ground Truth ở Chương 5.

## 4.1 Phân tích yêu cầu hệ thống

### 4.1.1 Yêu cầu chức năng (Functional Requirements)

Dựa trên mục tiêu đề cương và đặc tả nghiệp vụ ở Chương 3, hệ thống được phân rã thành tám nhóm chức năng cốt lõi (từ `FR1` đến `FR8`):

- **`FR1` — Tiếp nhận đa tệp nguồn, danh mục và bảng Crosswalk:** Hỗ trợ tải lên đồng thời tối đa **10 tệp đơn hàng** (`.xlsx`, `.xls`, `.csv` UTF-8) thông qua `OrdersDropzone`, một tệp danh mục chuẩn (`CatalogDropzone`) và tùy chọn một tệp `Crosswalk` (`internal_code`, `standard_code`, `source`). Từ chối trùng tên tệp trong cùng lần nạp và kiểm tra tính nhất quán giữa cột dữ liệu với tham số cấu hình (`validateUiConfig` trong `src/logic/uiConfig.js`).
- **`FR2` — Nhận diện cột tự động và chuẩn hóa bảy nhóm giá trị:** Chạy `detectFields` (`src/logic/fieldMapping.js`) cho từng bảng, ưu tiên các từ khóa ngữ nghĩa tường minh trước bộ quy tắc chung để ánh xạ sang lược đồ đích, đồng thời nhận diện cột phân phối chi nhánh bảng ngang. Chuẩn hóa văn bản NFC, mã sản phẩm/mã đơn, số học, ngày tháng theo căn cứ locale (`dateEvidence` trong `src/logic/normalize.js`), kênh bán, trạng thái giao dịch và thương hiệu/NXB.
- **`FR3` — Đối chiếu thực thể đa chiến lược theo cấu trúc ngành sách:** Khi có Danh mục chuẩn, chạy đối chiếu ba tầng (`resolveEntities` trong `src/logic/entityResolution.js`): Tầng 1 (Exact ID có xét `sourceCodeType`), Tầng 2 (`Crosswalk` theo phạm vi nguồn) và Tầng 3 (Fuzzy Token-Sort kèm `bookMatching.js` và biên điểm so với ứng viên thứ hai $\Delta = \text{bestScore} - \text{runnerUpScore} > 5$ với ngưỡng biên $\delta = 5$ điểm nguyên). Khi không có Danh mục, hỗ trợ ba cơ chế lựa chọn trong `AdvancedConfigModal`: Nguồn chuẩn chỉ định (`MASTER_SOURCE`), Gom cụm đại diện (`CLUSTERING`) và Ghép cặp tham lam theo điểm (`BIPARTITE`).
- **`FR4` — Kiểm soát chất lượng 6 nhóm xung đột và đối soát trùng lặp:** Thực thi 16 hàm quy tắc kiểm tra trong `qualityRules.js` kết hợp với 6 kiểm tra hợp đồng nội tuyến trong `finalize()` của `pipeline.js` (checksum ISBN-13, bảng ngang unpivot, thiếu mã đơn, ngày mơ hồ `AMBIGUOUS_LOCALE`, ngày nguồn `MM/DD` không mơ hồ nhưng khác quy ước `DD/MM` mặc định, và đối chiếu trạng thái trả hàng/hoàn tiền với trạng thái giao hàng gốc), phân bổ theo 6 nhóm (`schema`, `entity`, `value`, `temporal`, `semantic`, `technical`) và 3 mức an toàn (`AUTO_FIXED`, `NEEDS_CONFIRMATION`, `FLAGGED_ONLY`), kết hợp `annotateDuplicateReview` (`src/logic/transactionIdentity.js`) để phân tách lặp khóa mạnh (`REVIEW_REQUIRED`) và nghi trùng khóa yếu (`POSSIBLE_DUPLICATE`).
- **`FR5` — Xác nhận có con người trong vòng lặp (HITL Workbench):** Hiển thị tách biệt nhóm có ứng viên chờ duyệt (`NEEDS_CONFIRMATION`, kèm lý do như `INCOMPLETE_IDENTITY`, `AMBIGUOUS_CANDIDATES`, `FUZZY_REVIEW`) với nhóm chưa liên kết (`UNRESOLVED`, gồm `VARIANT_CONFLICT`). Cho phép chấp thuận, từ chối hoặc đổi quyết định, đồng thời gọi `applyManualDecisions` để cập nhật tức thời KPI, biểu đồ, cảnh báo và dữ liệu xuất, và ghi nhận dấu thời gian duyệt cùng bộ đếm chỉnh sửa qua `reconciliation.js`.
- **`FR6` — Tổng hợp báo cáo quản trị đủ điều kiện:** Phân loại từng dòng theo `revenueDisposition` (`INCLUDED`, `CANCELLED`, `UNCONFIRMED_STATUS`, `DUPLICATE_REVIEW`, `INVALID_VALUE`, `UNKNOWN_DATA_TYPE`), xây dựng báo cáo đầy đủ theo Kênh, Sản phẩm (`canonicalEntityId`) và Tháng (`VALID_CONFIRMED`), tách riêng phần tiền chưa phân bổ (`buildBusinessReports` trong `src/logic/businessReports.js`).
- **`FR7` — Đề xuất đối soát tồn kho sau bán từ tồn đầu kỳ:** Khi dùng Danh mục riêng có cột tồn đầu kỳ được người dùng xác nhận (`InventoryTab.jsx`), đối chiếu số lượng giảm chỉ trên đơn `Hoàn thành` đã liên kết hợp lệ và giữ chờ các dòng chưa đủ căn cứ (`buildInventoryProposal` trong `src/logic/inventory.js`).
- **`FR8` — Xuất dữ liệu truy vết đầy đủ:** Xuất CSV 41 cột (mã hóa UTF-8 có BOM `\uFEFF`, chống lỗi công thức CSV qua `csvCell`), xuất Excel `.xlsx` gồm 5 sheet (`Ket_Qua_Tich_Hop` và 4 sheet báo cáo/đối soát), file Excel tồn kho 3 sheet (`inventoryExport.js`), và xuất biên bản phiên HITL dạng JSON (`bien-ban-phien-hitl.json`, schema `hitl-session-audit-v1`).

```mermaid
flowchart LR
    User(["Người dùng / Chuyên viên đối soát"])
    UC1(["FR1: Nạp tối đa 10 file đơn hàng, Catalog và Crosswalk"])
    UC2(["FR2: Xem/chỉnh ánh xạ cột & gói cấu hình ngưỡng"])
    UC3(["FR3–FR4: Chạy Pipeline tích hợp & kiểm soát chất lượng"])
    UC4(["FR5: Duyệt HITL (Accept / Reject / Đổi quyết định)"])
    UC5(["FR6–FR8: Xem báo cáo RQ1–RQ3, đối soát tồn kho & xuất CSV/Excel"])

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
```

*Hình 4.1: Biểu đồ Use Case tổng quát mô tả các chức năng tương tác chính của hệ thống (Nguồn: Nhóm tác giả).*

### 4.1.2 Yêu cầu phi chức năng (Non-Functional Requirements)

1. **Bảo mật dữ liệu bán hàng trên trình duyệt (Client-side Privacy):** Toàn bộ thao tác đọc tệp Excel/CSV (thư viện SheetJS `xlsx`), đối chiếu thực thể, kiểm toán chất lượng và tạo tệp xuất đều diễn ra trực tiếp trong trình duyệt (`React 19 + Vite`). Không gửi dữ liệu giao dịch thô lên máy chủ hay API bên ngoài.
2. **Bảo toàn dữ liệu gốc và truy vết nguồn (Traceability):** Hệ thống không tự ý xóa dòng hủy, dòng lỗi hay ghi đè tên/mã gốc. Mỗi bản ghi đầu ra giữ nguyên tên file, số dòng Excel gốc (`__sourceRow`), các giá trị nguồn trước chuẩn hóa và lý do trạng thái.
3. **Ổn định giao diện và cô lập lỗi (Fault Tolerance):** Toàn bộ khu vực hiển thị 6 Tab kết quả được bọc trong `ErrorBoundary` (`src/components/common/ErrorBoundary.jsx`); các thao tác thất bại khi cấu hình lại hoặc xuất file đều giữ nguyên kết quả lần chạy hợp lệ trước đó.
4. **Tính tất định và khả năng tái lập thực nghiệm (Reproducibility):** Cùng một bộ tệp nguồn, cấu hình và thứ tự nạp luôn cho kết quả định danh, tổng tiền và cảnh báo chất lượng giống hệt nhau, lưu kèm `policyVersion` (`sales-contract-v2-2026-10-26`) và cấu hình trong dữ liệu đầu ra.

---

## 4.2 Kiến trúc tổng thể và phân rã module

Hệ thống áp dụng kiến trúc phân tầng tách biệt rõ giữa **Tầng trình bày (Presentation Layer)**, **Tầng nghiệp vụ & điều phối lõi (Core Integration Logic Layer)** và **Tầng công cụ thực nghiệm nghiên cứu (Research Evaluation Layer)**. Tầng lõi được viết hoàn toàn bằng JavaScript thuần (không phụ thuộc DOM hay React), cho phép dùng chung thống nhất giữa ứng dụng web trên trình duyệt và các script đánh giá thực nghiệm trên Node.js (`scripts/evaluateResearch.mjs`, `scripts/runChallengeBenchmark.mjs`).

```mermaid
flowchart TB
    subgraph UI["Tầng Trình Bày (src/components/ & src/App.jsx)"]
        Upload["OrdersDropzone / CatalogDropzone / Crosswalk / PresetSelector"]
        Config["AdvancedConfigModal / ResetConfirmModal"]
        Tabs["6 Tabs: Overview · Issues · HitlWorkbench · ScientificReport · Inventory · MasterDataGrid"]
    end

    subgraph Core["Tầng Lõi Xử Lý Dữ Liệu (src/logic/)"]
        Orchestrator["pipeline.js (runPipeline, finalize, applyManualDecisions)"]
        RQ1["RQ1: fieldMapping.js · normalize.js"]
        RQ2["RQ2: strategies/* · entityResolution.js · bookMatching.js · bipartiteMatching.js · catalogValidation.js · crosswalk.js"]
        RQ3["RQ3: transactionIdentity.js · qualityRules.js · businessReports.js · inventory.js"]
        Export["exportData.js · reportExport.js · inventoryExport.js"]
    end

    subgraph Research["Tầng Đánh Giá Khoa Học (src/research/ & scripts/)"]
        Eval["researchEvaluation.js · paperBenchmark.js · reviewPackets.js"]
        CLI["auditGroundTruth.mjs · evaluateResearch.mjs · runChallengeBenchmark.mjs · adjudicateGroundTruth.mjs"]
    end

    UI --> Orchestrator
    Orchestrator --> RQ1
    Orchestrator --> RQ2
    Orchestrator --> RQ3
    UI --> Export
    Export --> RQ3
    CLI --> Eval
    Eval --> Core
```

*Hình 4.2: Kiến trúc phân tầng và quan hệ phụ thuộc giữa giao diện, lõi xử lý và hạ tầng đánh giá (Nguồn: Nhóm tác giả).*

### 4.2.1 Bảng phân vai các module trong `src/logic/`

| Module | Vai trò chính | Hàm / Cấu trúc trọng tâm |
| :--- | :--- | :--- |
| [`fieldMapping.js`](../../src/logic/fieldMapping.js) | Ánh xạ cột nguồn về lược đồ chuẩn & Unpivot bảng ngang | `EXPLICIT_FIELDS`, `FIELD_PATTERNS`, `detectFields`, `buildRows`, `buildCatalog` |
| [`normalize.js`](../../src/logic/normalize.js) | Chuẩn hóa 7 nhóm đối tượng & kiểm chứng căn cứ ngày | `normalizeText`, `normalizeNumber`, `normalizeDate`, `dateEvidence`, `normalizeTransactionStatus`, `validateISBN13` |
| [`catalogValidation.js`](../../src/logic/catalogValidation.js) & [`crosswalk.js`](../../src/logic/crosswalk.js) | Kiểm tra tính nhất quán danh mục và bảng mã nội bộ theo phạm vi nguồn | `validateCatalog`, `parseCrosswalk`, `validateCrosswalk` |
| [`bookMatching.js`](../../src/logic/bookMatching.js) | Trích xuất đặc trưng sách và áp dụng ràng buộc ấn bản/tập/bìa/Combo | `bookFeatures`, `bookConflict`, `bookNeedsReview`, `canMatchIdentifier`, `bookEntityKey` |
| [`entityResolution.js`](../../src/logic/entityResolution.js) | Động cơ đối chiếu 3 tầng & tính điểm Token-Sort | `tokenSortRatio`, `resolveEntities` (hỗ trợ `EXACT_ONLY`, `FUZZY_ONLY`, `MULTI_TIER`) |
| [`bipartiteMatching.js`](../../src/logic/bipartiteMatching.js) & `strategies/` | Bốn chiến lược đối chiếu thực thể theo Strategy Pattern | `runResolutionStrategy`, `matchBipartiteEntities`, `synthesizeCanonicalCatalog` |
| [`transactionIdentity.js`](../../src/logic/transactionIdentity.js) | Khử trùng lặp theo khóa dòng mạnh và chữ ký nghi trùng yếu | `annotateDuplicateReview` (`REVIEW_REQUIRED`, `POSSIBLE_DUPLICATE`) |
| [`qualityRules.js`](../../src/logic/qualityRules.js) | Phát hiện và phân loại 16 hàm kiểm soát chất lượng thuộc 6 nhóm (kết hợp 6 kiểm tra hợp đồng tại `pipeline.js`) | `runAllChecks`, `summarizeIssues`, `GROUP_LABELS`, `SEVERITY_LABELS` |
| [`reconciliation.js`](../../src/logic/reconciliation.js) | Phân loại ứng viên chờ duyệt HITL, thống kê tiến độ và xuất biên bản phiên duyệt | `getReviewCandidate`, `reconciliationCounts`, `buildHitlSessionAudit` (`hitl-session-audit-v1`) |
| [`pipeline.js`](../../src/logic/pipeline.js) | Điều phối đầu cuối, hạch toán trạng thái và cập nhật sau HITL | `revenueDisposition`, `finalize`, `applyManualDecisions`, `runPipeline` |
| [`businessReports.js`](../../src/logic/businessReports.js) & [`inventory.js`](../../src/logic/inventory.js) | Tổng hợp 3 chiều báo cáo đủ điều kiện & đề xuất trừ tồn kho | `buildBusinessReports`, `suggestedStockColumn`, `buildInventoryProposal` |
| [`exportData.js`](../../src/logic/exportData.js), [`reportExport.js`](../../src/logic/reportExport.js), [`inventoryExport.js`](../../src/logic/inventoryExport.js) | Sinh cấu trúc bảng CSV 41 cột và các workbook Excel nhiều sheet | `getExportData`, `csvCell`, `getReportTables`, `inventoryWorkbook` |

### 4.2.2 Mẫu thiết kế Strategy Pattern cho bài toán Đối chiếu Thực thể

Để tách biệt luồng xử lý chính của `pipeline.js` khỏi các kịch bản có hoặc không có Danh mục sản phẩm chuẩn, hệ thống cài đặt mẫu thiết kế **Strategy Pattern** qua `RESOLUTION_STRATEGIES` và hàm điều phối `runResolutionStrategy` trong [`src/logic/strategies/index.js`](../../src/logic/strategies/index.js):

```mermaid
classDiagram
    class PipelineOrchestrator {
        +runPipeline(orderFiles, catalogFile, options)
        +finalize(base, decisions)
        +applyManualDecisions(result, decisions)
    }
    class StrategyRegistry {
        +runResolutionStrategy(strategyKey, context)
    }
    class CatalogStrategy {
        +executeCatalogStrategy(context)
    }
    class MasterSourceStrategy {
        +executeMasterSourceStrategy(context)
    }
    class ClusteringStrategy {
        +executeClusteringStrategy(context)
    }
    class BipartiteStrategy {
        +executeBipartiteStrategy(context)
    }

    PipelineOrchestrator --> StrategyRegistry : gọi điều phối
    StrategyRegistry --> CatalogStrategy : CATALOG (có Master)
    StrategyRegistry --> MasterSourceStrategy : MASTER_SOURCE (Cơ chế 1)
    StrategyRegistry --> ClusteringStrategy : CLUSTERING (Cơ chế 2)
    StrategyRegistry --> BipartiteStrategy : BIPARTITE (Cơ chế 3)
```

*Hình 4.3: Sơ đồ lớp minh họa mẫu Strategy Pattern cho 4 chiến lược đối chiếu thực thể (Nguồn: Nhóm tác giả).*

---

## 4.3 Thiết kế luồng xử lý dữ liệu và vòng lặp HITL

Mỗi lần người dùng nhấn chạy hoặc thay đổi một quyết định ở màn hình duyệt thủ công (HITL), hệ thống đảm bảo tính nhất quán theo hai pha tách biệt trong [`pipeline.js`](../../src/logic/pipeline.js):

1. **Pha chạy nền (`runPipeline`):**
   - Kiểm tra xung đột giữa tham số cấu hình (`sourceProfiles`) và cột dữ liệu nguồn (`shopId`, `sourceCodeType`).
   - Chuẩn hóa 7 nhóm thuộc tính và sinh bằng chứng ngày (`canonicalDate`, `dateValidity`), gắn trạng thái giao dịch kết hợp trả/hoàn (`normalizeTransactionStatus`).
   - Đánh dấu nghi trùng lặp (`annotateDuplicateReview`) dựa trên bộ 4 khóa mạnh (`sourceSystem + shopId + orderId + sourceOrderLineId`) hoặc tổ hợp khóa yếu.
   - Thực thi chiến lược đối chiếu để tạo bản ghi nền `base = { resolved, catalog, normStats, qualityOptions, metadata }`.
2. **Pha kết xuất và tái tính toán sau HITL (`finalize` / `applyManualDecisions`):**
   - Áp dụng bản đồ quyết định `decisions` của người dùng lên các dòng có `matchStatus === 'NEEDS_CONFIRMATION'` (trong `entityResolution.js`, lý do duyệt được gán theo thứ tự ưu tiên tất định: `AMBIGUOUS_CANDIDATES` khi $\Delta \le 5 \rightarrow$ `INCOMPLETE_IDENTITY` khi `bookNeedsReview` phát hiện thiếu thuộc tính $\rightarrow$ `FUZZY_REVIEW`). Chấp thuận chuyển thành `MATCHED_CONFIRMED_USER`; từ chối chuyển thành `REJECTED_USER` và xóa ứng viên `matched`.
   - Chỉ làm giàu metadata danh mục (`ten_sp`, `ma_dinh_danh`, `thuong_hieu`, `gia_bia`, `gia_tham_chieu`, `ma_ncc`, `ten_ncc`, `tac_gia`, `canonicalEntityId`) khi liên kết đã được xác lập (`MATCHED_EXACT`, `MATCHED_FUZZY_HIGH`, `MATCHED_CONFIRMED_USER`). Các dòng đang chờ duyệt hoặc bị từ chối luôn giữ nguyên thông tin nguồn.
   - Chạy lại toàn bộ 16 hàm kiểm soát chất lượng (`runAllChecks` trong `qualityRules.js`) cùng 6 kiểm tra hợp đồng nội tuyến tại `finalize()`, tính `revenueDisposition` và gọi `buildBusinessReports`. Do việc tổng hợp tiền chỉ phụ thuộc vào trạng thái giao dịch và tính hợp lệ của số liệu nguồn, thao tác `Accept`/`Reject` trên Tab HITL **chỉ thay đổi phân bổ giữa sản phẩm chuẩn với nhóm `CHUA_PHAN_BO`**, không làm sai lệch tổng giá trị bán đủ điều kiện của toàn hệ thống.

```mermaid
sequenceDiagram
    actor User as Người dùng
    participant UI as App.jsx & HitlWorkbenchTab
    participant Pipe as pipeline.js
    participant ER as Strategy & EntityResolution
    participant QA as qualityRules.js & businessReports.js

    User->>UI: Nạp file + bấm "Khởi Chạy Pipeline"
    UI->>Pipe: runPipeline(orderFiles, catalogFile, options)
    Pipe->>Pipe: Chuẩn hóa 7 nhóm + annotateDuplicateReview()
    Pipe->>ER: runResolutionStrategy(strategyKey)
    ER-->>Pipe: resolved[] + catalog + stats
    Pipe->>QA: finalize(base, emptyMap)
    QA-->>UI: result (_base, integrated[41 cols], issues, businessReports)
    User->>UI: Bấm "Chấp thuận ghép" / "Từ chối ghép" trên HITL
    UI->>Pipe: applyManualDecisions(result, manualConfirmations)
    Pipe->>QA: finalize(result._base, manualConfirmations)
    QA-->>UI: result mới (cập nhật KPI, cảnh báo, báo cáo & tồn kho)
```

*Hình 4.4: Biểu đồ tuần tự mô tả luồng chạy Pipeline và cơ chế tái tính toán nhất quán sau mỗi quyết định HITL (Nguồn: Nhóm tác giả).*

---

## 4.4 Thiết kế cấu trúc dữ liệu đầu ra và báo cáo

### 4.4.1 Tập giao dịch tích hợp 41 cột (`getExportData`)

Thay vì cắt bỏ các dòng lỗi hay hủy, tệp xuất CSV (`du-lieu-tich-hop-ban-hang.csv`, UTF-8 BOM) và sheet đầu tiên `Ket_Qua_Tich_Hop` của tệp Excel (`du-lieu-tich-hop-ban-hang.xlsx`) lưu đầy đủ toàn bộ bản ghi đầu vào theo **41 cột** được định nghĩa trong [`src/logic/exportData.js`](../../src/logic/exportData.js):

| Nhóm cột | Số lượng | Danh sách cột trong đầu ra | Vai trò thiết kế |
| :--- | :---: | :--- | :--- |
| **1. Dữ liệu chuẩn hóa & kết quả** | 13 | `Nguồn`, `Mã đơn`, `Ngày (ISO)`, `Tên sách`, `Mã định danh`, `NXB/Thương hiệu`, `Kênh`, `Trạng thái`, `Số lượng`, `Giá bán`, `Giá trị dòng`, `Trạng thái khớp`, `Vấn đề chất lượng` | Dùng cho tra cứu vận hành và hiển thị bảng tích hợp chính. |
| **2. Truy vết nguồn & làm giàu Master** | 8 | `Dòng nguồn`, `Tên gốc`, `Mã gốc`, `Giá bìa`, `Mã NCC`, `Tên NCC`, `Tác giả`, `Điều kiện tính giá trị bán` | Giữ bằng chứng dòng gốc và thông tin làm giàu chỉ khi liên kết được xác lập. |
| **3. Ngữ nghĩa sàn & biến thể** | 5 | `Biến thể sách`, `Trạng thái trả hàng/hoàn tiền gốc`, `Trạng thái giao hàng gốc`, `Cơ sở giá bán`, `Tổng tiền sản phẩm nguồn` | Phân biệt nguồn tính theo đơn giá (`UNIT_PRICE`) hay tổng dòng sau giảm (`PRODUCT_LINE_AFTER_DISCOUNT`). |
| **4. Phân tách giá trị & nguồn gốc** | 7 | `Giá gốc nguồn`, `Giá tham chiếu danh mục`, `NXB/Thương hiệu nguồn`, `Mã NCC nguồn`, `Tên NCC nguồn`, `Ngày nguồn`, `Nguyên nhân liên kết` | Ngăn nhầm lẫn giữa giá gốc sàn với giá bìa Master và giải trình lý do `VARIANT_CONFLICT`, `ID_NOT_FOUND`, `INCOMPLETE_IDENTITY`. |
| **5. Định danh & hợp đồng v2** | 8 | `ID thực thể danh mục`, `Ngày có căn cứ`, `Tình trạng ngày`, `Hệ thống nguồn`, `Mã shop`, `Mã dòng đơn nguồn`, `Đối soát trùng`, `Loại mã nguồn` | Phục vụ kiểm toán theo `canonicalEntityId`, lọc kỳ an toàn (`VALID_CONFIRMED`) và khóa trùng mạnh. |

### 4.4.2 Năm sheet báo cáo Excel (`reportExport.js`) và Workbook tồn kho (`inventoryExport.js`)

Ngoài sheet chi tiết `Ket_Qua_Tich_Hop`, tệp Excel tổng hợp bổ sung 4 sheet báo cáo từ [`src/logic/reportExport.js`](../../src/logic/reportExport.js):
1. **`Bao_Cao_Kenh`**: Tổng hợp giá trị bán đủ điều kiện (`revenueDisposition === 'INCLUDED'`) theo từng kênh.
2. **`Bao_Cao_San_Pham`**: Tổng hợp số lượng và giá trị đủ điều kiện cho toàn bộ các sản phẩm chuẩn đã xác lập (`canonicalEntityId`), kèm dòng cuối `CHUA_PHAN_BO` giữ phần tiền chưa liên kết sản phẩm.
3. **`Bao_Cao_Thang`**: Tổng hợp theo tháng `YYYY-MM` chỉ từ những dòng có `dateValidity === 'VALID_CONFIRMED'`, kèm dòng `CHUA_PHAN_BO` cho các dòng thiếu ngày, ngày không tồn tại hoặc ngày mơ hồ `AMBIGUOUS_LOCALE`.
4. **`Doi_Soat_Bao_Cao`**: Bảng cân đối kiểm toán minh bạch giữa `Giá trị bán đủ điều kiện`, `Giá trị giao dịch tính được`, `Không cộng hủy/hoàn`, `Chờ trạng thái`, `Giữ chờ lặp khóa dòng`, `Nghi trùng chưa tự trừ`, `Chưa phân bổ sản phẩm`, `Chưa phân bổ kỳ`, cùng ghi chú `Phiên bản quy tắc` và trạng thái `Đánh giá GT`.

Trong khi đó, chức năng đối soát tồn kho (`inventoryExport.js`) xuất riêng tệp `master-ton-sau-ban-de-xuat.xlsx` gồm 3 sheet: **`Master_Sau_Ban`** (giữ nguyên toàn bộ cột gốc của Danh mục kèm 4 cột `SL giảm theo đơn hoàn thành`, `Tồn sau bán đề xuất`, `Dòng chờ đối soát`, `Ghi chú tồn kho`), **`Doi_Soat_Ton`** (lịch sử xử lý `DEDUCTED`, `NO_DEDUCTION`, `PENDING` cho từng dòng giao dịch) và **`Pham_Vi`** (ghi rõ điều kiện và giả định).

---

## 4.5 Thiết kế giao diện người dùng (UI/UX)

Giao diện React (`App.jsx` và 15 tệp component trong `src/components/`) được tổ chức thành 3 màn hình tuần tự:
1. **Màn hình Tải lên & Cấu hình (`upload`):** Hai vùng kéo thả riêng (`OrdersDropzone` tối đa 10 tệp và `CatalogDropzone`), vùng nạp `Crosswalk`, bảng xem trước ánh xạ cột `MappingDetails` và bộ chọn 3 gói cấu hình nghiệp vụ (`PresetSelector`: *Tiêu Chuẩn* `70%–90% / lệch giá 30%`, *Nghiêm Ngặt* `85%–95% / lệch giá 15%`, *Tự Động Hóa Cao* `55%–80% / lệch giá 50%`) cùng `AdvancedConfigModal` cho phép chọn chiến lược khi thiếu Catalog.
2. **Màn hình Tiến trình (`processing`):** Hiển thị 4 bước xử lý pipeline (`PipelineProgress`).
3. **Màn hình Kết quả 6 Tab (`results`):** Bao gồm 4 thẻ KPI tổng quan (`MetricStatCards`) và 6 Tab chuyên biệt:
   - `OverviewTab`: Biểu đồ doanh thu theo kênh và Top 8 sản phẩm bán chạy nhất bằng `Recharts`.
   - `IssuesTab`: Bảng liệt kê cảnh báo chất lượng có bộ lọc chip theo 6 nhóm lỗi.
   - `HitlWorkbenchTab`: Màn hình đối soát 2 cột so sánh dữ liệu nguồn với ứng viên đề xuất, hiển thị điểm Fuzzy, nhãn `INCOMPLETE_IDENTITY` / `VARIANT_CONFLICT`, tách riêng các dòng không có ứng viên để không ép người dùng bấm duyệt giả, và cung cấp nút **"Xuất biên bản phiên HITL (JSON)"** tải về tệp `bien-ban-phien-hitl.json` chứa tổng thời gian từ khi mở Tab HITL đến quyết định cuối (`elapsedSeconds`), thời gian trung bình/quyết định (`avgSecondsPerDecision`), khóa `recordId`, `sourceRow`, số lần chỉnh (`revisionCount`) cùng ghi chú phương pháp (`methodologyNote`).
   - `ScientificReportTab`: Báo cáo tổng hợp theo đúng 3 hướng nghiên cứu RQ1 (bộ đếm chuẩn hóa theo 7 nhóm), RQ2 (so sánh trước/sau duyệt với baseline Exact), và RQ3 (kiểm toán doanh thu đủ điều kiện và các khoản loại trừ/giữ chờ).
   - `InventoryTab`: Chọn và xác nhận cột tồn đầu kỳ trong Danh mục trước khi kích hoạt nút xuất file đề xuất tồn sau bán.
   - `MasterDataGridTab`: Bảng tra cứu dữ liệu tích hợp có tìm kiếm tức thời và nút xuất CSV/Excel.

---

## 4.6 Kiểm thử và xác minh phần mềm

Hệ thống đã được kiểm thử tự động bằng `Vitest` (môi trường Node.js và `jsdom` cho thành phần React) kết hợp kiểm tra tĩnh `oxlint` (`0 errors, 0 warnings` trên 89 tệp nguồn) và đóng gói production `vite build`. Tổng cộng đến thời điểm 21/11/2026 có **247 test cases đạt 100% trên 19 tệp kiểm thử**:

| Nhóm kiểm thử | Tệp test tiêu biểu | Số tests | Phạm vi xác minh |
| :--- | :--- | :---: | :--- |
| Chuẩn hóa, ánh xạ, luật chất lượng & pipeline nền | `logic.test.js` (62), `marketplace.test.js` (17), `regression.test.js` (31) | **110** | Parse số/ngày/mã, Unpivot bảng ngang, camelCase, bảo vệ alias tiền, checksum ISBN-13, hồi quy 41 cột. |
| Đối chiếu sách, nguồn chuẩn & đồng nhất đầu ra v2 | `identity.test.js` (13), `masterSource.test.js` (6), `auditCorrections.test.js` (14), `researchCorrections.test.js` (16) | **49** | Bìa cứng/mềm, tập số & La Mã, Crosswalk phạm vi nguồn, biến thể Master Source, 6 trạng thái hạch toán. |
| Đối soát bộ 5 tệp mô phỏng đa sàn (266 dòng), GT audit & tồn kho | `dataset.test.js` (3), `groundTruthAudit.test.js` (2), `inventory.test.js` (16), `auditHuyData.test.jsx` (10) | **31** | Oracle kiểm tra hợp đồng trên 5 tệp đơn hàng mô phỏng, bảo toàn workbook GT không ghi đè, kiểm tra không tồn âm/hoàn kho. |
| Giao diện React, luồng HITL & upload 10 tệp | `uiFlow.test.jsx` (28), `presentation.test.jsx` (9), `hitlFlow.test.jsx` (6), `verify.test.js` (1) | **44** | Render HITL, Accept/Reject đổi quyết định cập nhật KPI & Excel, xuất biên bản phiên HITL JSON, giới hạn 10 tệp và chia 10 nguồn. |
| Bộ chấm điểm thực nghiệm, kappa & challenge | `researchEvaluation.test.js` (4), `paperBenchmark.test.js` (4), `reviewPackets.test.js` (3), `challengeDataset.test.js` (2) | **13** | Công thức TF-IDF, Bootstrap phân tầng, Cohen's kappa (`reviewPackets`), bộ thử thách phân tầng không rò rỉ họ sách (`challengeDataset`). |

**Giới hạn của kiểm thử phần mềm:** Các kiểm thử JSDOM/Unit xác minh tính nhất quán cài đặt và hành vi tương tác chuẩn; chúng **không thay thế kiểm chứng bố cục trực quan trên trình duyệt thật** và **không phải là chỉ số Precision/Recall trên Ground Truth độc lập**.

---

## 4.7 Giới hạn kỹ thuật của bản triển khai hiện tại

1. **Chiến lược không có Catalog còn giới hạn ở Greedy và thứ tự nguồn:** `bipartiteStrategy.js` ghép theo thứ tự điểm giảm dần (Best-First Greedy), chưa cài đặt thuật toán Hungarian tối ưu tổng trọng số toàn cục, và kết quả ghép lũy tiến từ 3 nguồn trở lên có thể phụ thuộc thứ tự tệp nạp.
2. **Nhận diện cột dựa trên tên tiêu đề (`detectFields`):** Chưa thực hiện kiểm tra phân bố kiểu dữ liệu mẫu ở các hàng dữ liệu để phát hiện sai tên cột.
3. **Cấu hình `sourceProfiles` và duyệt trùng chưa có giao diện riêng:** Các thông số `shopId`, `sourceCodeType`, `dateLocale`, `noReturnMarkers` hiện mới khai báo qua API của `runPipeline` hoặc qua cột trong tệp; giao diện HITL hiện mới duyệt liên kết sản phẩm, chưa có luồng thao tác riêng để chọn bản ghi thắng trong nhóm `DUPLICATE_REVIEW`.
4. **Chưa hỗ trợ bảng thành phần Combo (BOM) và hoàn tiền một phần:** 11 dòng Combo thiếu bảng định mức được giữ nguyên trạng thái chưa liên kết; trạng thái hoàn tiền một phần giữ chờ đối soát thay vì suy đoán tiền hoàn.
5. **Chưa đo tải quy mô lớn hàng chục nghìn dòng:** Thuật toán so khớp chuỗi $O(|Q| \times |C|)$ trên trình duyệt phù hợp với quy mô cửa hàng vừa và nhỏ, cần thêm cơ chế chặn lọc ứng viên (Blocking / LSH / Web Worker) nếu mở rộng quy mô danh mục lên hàng chục nghìn mã.
