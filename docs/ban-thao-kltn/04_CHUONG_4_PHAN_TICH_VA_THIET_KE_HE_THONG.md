# Chương 4 Phân tích, thiết kế và triển khai hệ thống

Chương này trình bày hồ sơ phân tích yêu cầu (8 nhóm yêu cầu chức năng `FR1`–`FR8`, 5 đặc tả Use Case `UC-01`–`UC-05` và 4 yêu cầu phi chức năng), kiến trúc phần mềm phân tầng, các sơ đồ thiết kế UML, cấu trúc dữ liệu xuất 41 cột kèm các bảng báo cáo/tồn kho, giao diện người dùng thực tế và kết quả kiểm thử phần mềm tự động. Lưu ý rằng các số liệu kiểm thử đơn vị tại Mục 4.6 xác minh tính đúng đắn của cài đặt phần mềm, không thay thế cho kết quả đánh giá độ chính xác trên Ground Truth tại Chương 5.

## 4.1 Phân tích yêu cầu hệ thống

### 4.1.1 Yêu cầu chức năng (Functional Requirements)

Dựa trên mục tiêu đề cương và bộ quy tắc nghiệp vụ ở Chương 3, hệ thống được phân rã thành tám nhóm chức năng cốt lõi (từ `FR1` đến `FR8`):

- **`FR1` — Tiếp nhận đa tệp nguồn, danh mục và bảng Crosswalk:** Hỗ trợ tải lên đồng thời tối đa **10 tệp đơn hàng** (`.xlsx`, `.xls`, `.csv` UTF-8) thông qua `OrdersDropzone`, một tệp danh mục chuẩn (`CatalogDropzone`) và tùy chọn một tệp `Crosswalk` (`internal_code`, `standard_code`, `source`). Từ chối trùng tên tệp trong cùng lần nạp và kiểm tra tính nhất quán giữa cột dữ liệu với tham số cấu hình (`validateUiConfig` trong `src/logic/uiConfig.js`).
- **`FR2` — Nhận diện cột tự động và chuẩn hóa bảy nhóm giá trị:** Chạy `detectFields` (`src/logic/fieldMapping.js`) cho từng bảng, ưu tiên các từ khóa ngữ nghĩa tường minh trước bộ quy tắc chung để ánh xạ sang lược đồ đích, đồng thời nhận diện cột phân phối chi nhánh bảng ngang. Chuẩn hóa văn bản NFC, mã sản phẩm/mã đơn, số học, ngày tháng theo căn cứ locale (`dateEvidence` trong `src/logic/normalize.js`), kênh bán, trạng thái giao dịch và thương hiệu/NXB.
- **`FR3` — Đối chiếu thực thể đa chiến lược theo cấu trúc ngành sách:** Khi có Danh mục chuẩn, chạy đối chiếu ba tầng (`resolveEntities` trong `src/logic/entityResolution.js`): Tầng 1 (Exact ID có xét `sourceCodeType`), Tầng 2 (`Crosswalk` theo phạm vi nguồn) và Tầng 3 (Fuzzy Token-Sort kèm `bookMatching.js` và biên điểm so với ứng viên thứ hai $\Delta = \text{bestScore} - \text{runnerUpScore} > 5$ với ngưỡng biên $\delta = 5$ điểm nguyên). Khi không có Danh mục, hỗ trợ ba cơ chế lựa chọn trong `AdvancedConfigModal`: Nguồn chuẩn chỉ định (`MASTER_SOURCE`), Gom cụm đại diện (`CLUSTERING`) và Ghép cặp tham lam theo điểm (`BIPARTITE`).
- **`FR4` — Kiểm soát chất lượng 6 nhóm xung đột, Bảng điểm 5 chiều và đối soát trùng lặp:** Thực thi 16 hàm quy tắc kiểm tra trong `qualityRules.js` kết hợp với 6 kiểm tra hợp đồng nội tuyến trong `finalize()` của `pipeline.js`, phân bổ theo 6 nhóm (`schema`, `entity`, `value`, `temporal`, `semantic`, `technical`) và 3 mức an toàn (`AUTO_FIXED`, `NEEDS_CONFIRMATION`, `FLAGGED_ONLY`), kết hợp `annotateDuplicateReview` (`src/logic/transactionIdentity.js`) và **mô hình Bảng điểm chất lượng đầu ra 5 chiều** (`src/logic/dataQualityScorecard.js`) đo lường $Q_{\text{val}}, Q_{\text{temp}}, Q_{\text{sem}}, Q_{\text{uniq}}, Q_{\text{ready}}$ trên thang `0–100%`.
- **`FR5` — Xác nhận có con người trong vòng lặp (HITL Workbench) và tích lũy Crosswalk:** Hiển thị tách biệt nhóm có ứng viên chờ duyệt (`NEEDS_CONFIRMATION`) với nhóm chưa liên kết (`UNRESOLVED`, gồm `VARIANT_CONFLICT`). Cho phép chấp thuận, từ chối hoặc đổi quyết định, đồng thời gọi `applyManualDecisions` để cập nhật tức thời KPI, biểu đồ, cảnh báo, **Bảng điểm chất lượng 5 chiều** và dữ liệu xuất; hỗ trợ xuất biên bản phiên duyệt JSON và xuất các cặp mã nội bộ đã chấp thuận hợp lệ thành tệp **Crosswalk tích lũy** (`buildLearnedCrosswalkEntries`) để tái sử dụng cho kỳ sau.
- **`FR6` — Tổng hợp báo cáo quản trị đủ điều kiện:** Phân loại từng dòng theo `revenueDisposition` (`INCLUDED`, `CANCELLED`, `UNCONFIRMED_STATUS`, `DUPLICATE_REVIEW`, `INVALID_VALUE`, `UNKNOWN_DATA_TYPE`), xây dựng báo cáo đầy đủ theo Kênh, Sản phẩm (`canonicalEntityId`) và Tháng (`VALID_CONFIRMED`), tách riêng phần tiền chưa phân bổ (`buildBusinessReports` trong `src/logic/businessReports.js`).
- **`FR7` — Đề xuất đối soát tồn kho sau bán từ tồn đầu kỳ:** Khi dùng Danh mục riêng có cột tồn đầu kỳ được người dùng xác nhận (`InventoryTab.jsx`), đối chiếu số lượng giảm chỉ trên đơn `Hoàn thành` đã liên kết hợp lệ và giữ chờ các dòng chưa đủ căn cứ (`buildInventoryProposal` trong `src/logic/inventory.js`).
- **`FR8` — Xuất dữ liệu truy vết và hồ sơ chất lượng đầy đủ:** Xuất CSV 41 cột (UTF-8 BOM `\uFEFF`, chống lỗi công thức CSV qua `csvCell`), xuất Excel `.xlsx` gồm 5 sheet (`Ket_Qua_Tich_Hop` và 4 sheet báo cáo/đối soát kèm **7 dòng chỉ số DQ 5 chiều** trong `Doi_Soat_Bao_Cao`), file Excel tồn kho 3 sheet (`inventoryExport.js`), xuất biên bản phiên HITL dạng JSON (`bien-ban-phien-hitl.json`, schema `hitl-session-audit-v1`) và xuất tệp **Crosswalk tích lũy** (`crosswalk-tich-luy-hitl.csv`).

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

### 4.1.2 Đặc tả các Use Case cốt lõi

Từ sơ đồ Hình 4.1, năm luồng tương tác chính của người vận hành được đặc tả chi tiết trong Bảng 4.1.

| Mã UC | Tên Use Case | Tiền điều kiện & Tác nhân | Luồng sự kiện chính | Kết quả sau thực hiện & Ngoại lệ |
| :--- | :--- | :--- | :--- | :--- |
| `UC-01` | Nạp tệp đa nguồn (`Upload Data`) | Người dùng mở màn hình Upload. | Kéo thả/chọn tối đa 10 tệp đơn hàng (`.xlsx`, `.xls`, `.csv`), 1 tệp Danh mục chuẩn và `Crosswalk` (tùy chọn); gọi `detectFields` ánh xạ cột và xoay bảng ngang nếu có. | Lưu cấu trúc bảng kèm bảng xem trước ánh xạ; từ chối nếu tệp sai định dạng hoặc trùng tên tệp. |
| `UC-02` | Cấu hình tham số (`Configure Settings`) | Đã nạp ít nhất 1 tệp đơn hàng. | Chọn gói cấu hình (`Tiêu chuẩn` `70%–90%`, `Nghiêm ngặt` `85%–95%`, `Tự động hóa cao` `55%–80%`), ngưỡng lệch giá và chiến lược khi thiếu Danh mục (`MASTER_SOURCE`, `BIPARTITE`, `CLUSTERING`). | Lưu cấu hình mới vào trạng thái chạy; báo lỗi nếu ngưỡng ngoài miền hợp lệ (`40%–90%` cho ngưỡng duyệt, `75%–99%` cho ngưỡng tự ghép, `10%–60%` cho lệch giá) hoặc ngưỡng duyệt vượt ngưỡng tự động. |
| `UC-03` | Thực thi Pipeline (`Execute Pipeline`) | Hợp lệ cấu hình và tệp dữ liệu khác rỗng. | Chạy tuần tự chuẩn hóa 7 nhóm, đối chiếu 3 tầng/chiến lược, quét 16 luật chất lượng + 6 kiểm tra hợp đồng, và tính doanh thu đủ điều kiện. | Chuyển sang màn hình 6 Tab kết quả; giữ nguyên kết quả cũ trong `ErrorBoundary` nếu gặp lỗi xử lý. |
| `UC-04` | Duyệt thực thể thủ công (`HITL Review`) | Có dòng `NEEDS_CONFIRMATION` kèm ứng viên. | Xem so sánh 2 cột (Dữ liệu nguồn vs. Ứng viên đề xuất + lý do giữ chờ), bấm `Chấp thuận ghép` hoặc `Từ chối ghép`; bấm xuất log JSON hoặc xuất **Crosswalk tích lũy (CSV)** cho các ca có đủ mã nội bộ. | Cập nhật tức thời trạng thái khớp, KPI, **Bảng điểm DQ 5 chiều**, báo cáo phân bổ sản phẩm và tồn kho mà không đổi tổng doanh thu kênh; chỉ xuất cặp Crosswalk hợp lệ, không mâu thuẫn. |
| `UC-05` | Xuất dữ liệu & Báo cáo (`Export Data`) | Đã thực thi `UC-03` thành công. | Chọn xuất CSV 41 cột (UTF-8 BOM), Excel 5 sheet kinh doanh (gồm 7 dòng điểm chất lượng DQ 5 chiều) hoặc chọn cột tồn đầu kỳ ở `InventoryTab` để xuất Excel tồn kho 3 sheet. | Trình duyệt tải tệp trực tiếp về máy cá nhân, không gửi dữ liệu ra máy chủ ngoài. |

### 4.1.3 Yêu cầu phi chức năng (Non-Functional Requirements)

1. **Bảo mật dữ liệu bán hàng trên trình duyệt (Client-side Privacy):** Toàn bộ thao tác đọc tệp Excel/CSV (thư viện SheetJS `xlsx`), đối chiếu thực thể, kiểm toán chất lượng và tạo tệp xuất đều diễn ra trực tiếp trong trình duyệt (`React 19 + Vite`). Không gửi dữ liệu giao dịch thô lên máy chủ hay API bên ngoài.
2. **Bảo toàn dữ liệu gốc và truy vết nguồn (Traceability):** Hệ thống không tự ý xóa dòng hủy, dòng lỗi hay ghi đè tên/mã gốc. Mỗi bản ghi đầu ra giữ nguyên tên file, số dòng Excel gốc (`__sourceRow`), các giá trị nguồn trước chuẩn hóa và lý do trạng thái.
3. **Ổn định giao diện và cô lập lỗi (Fault Tolerance):** Toàn bộ khu vực hiển thị 6 Tab kết quả được bọc trong `ErrorBoundary` (`src/components/common/ErrorBoundary.jsx`); các thao tác thất bại khi cấu hình lại hoặc xuất file đều giữ nguyên kết quả lần chạy hợp lệ trước đó.
4. **Tính tất định và khả năng tái lập thực nghiệm (Reproducibility):** Cùng một bộ tệp nguồn, cấu hình và thứ tự nạp luôn cho kết quả định danh, tổng tiền và cảnh báo chất lượng giống hệt nhau, lưu kèm `policyVersion` (`sales-contract-v2-2026-10-26`) và cấu hình trong dữ liệu đầu ra.

---

## 4.2 Kiến trúc tổng thể và phân rã module

Hệ thống áp dụng kiến trúc phân tầng tách biệt rõ giữa Tầng trình bày, Tầng nghiệp vụ và điều phối lõi, cùng Tầng công cụ thực nghiệm nghiên cứu như minh họa tại Hình 4.2. Tầng lõi được viết hoàn toàn bằng JavaScript thuần (không phụ thuộc DOM hay React), cho phép dùng chung thống nhất giữa ứng dụng web trên trình duyệt và các script đánh giá thực nghiệm trên Node.js (`evaluateResearch.mjs`, `runChallengeBenchmark.mjs`).

```mermaid
flowchart TB
    subgraph UI["Tầng Trình Bày (src/components/ & src/App.jsx)"]
        Upload["OrdersDropzone / CatalogDropzone / Crosswalk / PresetSelector / HelpTip"]
        Config["AdvancedConfigModal / ResetConfirmModal"]
        Tabs["6 Tabs: Overview · Issues · HitlWorkbench · ScientificReport · Inventory · MasterDataGrid"]
    end

    subgraph Core["Tầng Lõi Xử Lý Dữ Liệu (src/logic/)"]
        Orchestrator["pipeline.js (runPipeline, finalize, applyManualDecisions)"]
        RQ1["RQ1: fieldMapping.js · normalize.js"]
        RQ2["RQ2: strategies/* · entityResolution.js · bookMatching.js · bipartiteMatching.js · catalogValidation.js · crosswalk.js"]
        RQ3["RQ3: transactionIdentity.js · qualityRules.js · dataQualityScorecard.js · businessReports.js · inventory.js"]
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

Bảng 4.2 tổng hợp chức năng và các hàm xử lý trọng tâm của từng module trong tầng lõi `src/logic/`.

| Module | Vai trò chính | Hàm / Cấu trúc trọng tâm |
| :--- | :--- | :--- |
| [`fieldMapping.js`](../../src/logic/fieldMapping.js) | Ánh xạ cột nguồn về lược đồ chuẩn & Unpivot bảng ngang | `EXPLICIT_FIELDS`, `FIELD_PATTERNS`, `detectFields`, `buildRows`, `buildCatalog` |
| [`normalize.js`](../../src/logic/normalize.js) | Chuẩn hóa 7 nhóm đối tượng & kiểm chứng căn cứ ngày | `normalizeText`, `normalizeNumber`, `normalizeDate`, `dateEvidence`, `normalizeTransactionStatus`, `validateISBN13` |
| [`catalogValidation.js`](../../src/logic/catalogValidation.js) & [`crosswalk.js`](../../src/logic/crosswalk.js) | Kiểm tra tính nhất quán danh mục và bảng mã nội bộ theo phạm vi nguồn | `validateCatalog`, `parseCrosswalk`, `validateCrosswalk` |
| [`bookMatching.js`](../../src/logic/bookMatching.js) | Trích xuất đặc trưng sách và áp dụng ràng buộc ấn bản/tập/bìa/Combo | `bookFeatures`, `bookConflict`, `bookNeedsReview`, `canMatchIdentifier`, `bookEntityKey` |
| [`entityResolution.js`](../../src/logic/entityResolution.js) | Động cơ đối chiếu 3 tầng & tính điểm Token-Sort | `tokenSortRatio`, `resolveEntities` (hỗ trợ `EXACT_ONLY`, `FUZZY_ONLY`, `MULTI_TIER`) |
| [`bipartiteMatching.js`](../../src/logic/bipartiteMatching.js) & `strategies/` | Bốn chiến lược đối chiếu thực thể theo Strategy Pattern | `runResolutionStrategy`, `matchBipartiteEntities`, `synthesizeCanonicalCatalog` |
| [`transactionIdentity.js`](../../src/logic/transactionIdentity.js) | Khử trùng lặp theo khóa dòng mạnh và chữ ký nghi trùng yếu | `annotateDuplicateReview` (`REVIEW_REQUIRED`, `POSSIBLE_DUPLICATE`) |
| [`qualityRules.js`](../../src/logic/qualityRules.js) & [`dataQualityScorecard.js`](../../src/logic/dataQualityScorecard.js) | Phát hiện 6 nhóm lỗi, phân 3 rổ hành động và chấm **Bảng điểm chất lượng đầu ra 5 chiều (0–100%)** | `runAllChecks`, `summarizeIssues`, `buildDataQualityScorecard` |
| [`reconciliation.js`](../../src/logic/reconciliation.js) | Phân loại ứng viên HITL, xuất biên bản phiên duyệt và xuất **Crosswalk tích lũy** vòng lặp sau | `getReviewCandidate`, `reconciliationCounts`, `buildHitlSessionAudit`, `buildLearnedCrosswalkEntries` |
| [`pipeline.js`](../../src/logic/pipeline.js) | Điều phối đầu cuối, hạch toán trạng thái và cập nhật sau HITL | `revenueDisposition`, `finalize`, `applyManualDecisions`, `runPipeline` |
| [`businessReports.js`](../../src/logic/businessReports.js) & [`inventory.js`](../../src/logic/inventory.js) | Tổng hợp 3 chiều báo cáo đủ điều kiện & đề xuất trừ tồn kho | `buildBusinessReports`, `suggestedStockColumn`, `buildInventoryProposal` |
| [`exportData.js`](../../src/logic/exportData.js), [`reportExport.js`](../../src/logic/reportExport.js), [`inventoryExport.js`](../../src/logic/inventoryExport.js) | Sinh cấu trúc bảng CSV 41 cột và các workbook Excel nhiều sheet | `getExportData`, `csvCell`, `getReportTables`, `inventoryWorkbook` |

### 4.2.2 Mẫu thiết kế Strategy Pattern cho bài toán Đối chiếu Thực thể

Để tách biệt luồng xử lý chính của `pipeline.js` khỏi các kịch bản có hoặc không có Danh mục sản phẩm chuẩn, hệ thống cài đặt mẫu thiết kế **Strategy Pattern** qua `RESOLUTION_STRATEGIES` và hàm điều phối `runResolutionStrategy` trong [`src/logic/strategies/index.js`](../../src/logic/strategies/index.js) như thể hiện ở Hình 4.3:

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

Mỗi lần người dùng nhấn chạy hoặc thay đổi một quyết định ở màn hình duyệt thủ công (HITL), hệ thống đảm bảo tính nhất quán theo hai pha tách biệt trong [`pipeline.js`](../../src/logic/pipeline.js) như mô tả trên biểu đồ tuần tự ở Hình 4.4:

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

    User->>UI: Nạp file + bấm "Bắt đầu"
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

Thay vì cắt bỏ các dòng lỗi hay hủy, tệp xuất CSV (`du-lieu-tich-hop-ban-hang.csv`, UTF-8 BOM) và sheet đầu tiên `Ket_Qua_Tich_Hop` của tệp Excel (`du-lieu-tich-hop-ban-hang.xlsx`) lưu đầy đủ toàn bộ bản ghi đầu vào theo **41 cột** được phân nhóm trong Bảng 4.3 và định nghĩa tại [`src/logic/exportData.js`](../../src/logic/exportData.js):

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
4. **`Doi_Soat_Bao_Cao`**: Bảng cân đối kiểm toán minh bạch giữa `Giá trị bán đủ điều kiện`, `Giá trị giao dịch tính được`, `Không cộng hủy/hoàn`, `Chờ trạng thái`, `Giữ chờ lặp khóa dòng`, `Nghi trùng chưa tự trừ`, `Chưa phân bổ sản phẩm`, `Chưa phân bổ kỳ`, cùng ghi chú `Phiên bản quy tắc`, `Phạm vi chỉ số chất lượng` và **7 dòng chỉ số Bảng điểm DQ 5 chiều** (`[DQ] Hợp lệ miền giá trị`, `[DQ] Xác thực thời gian`, `[DQ] Nhất quán ngữ nghĩa`, `[DQ] Duy nhất giao dịch`, `[DQ] Sẵn sàng phân bổ SP`, `[DQ] Điểm chất lượng đầu ra tổng hợp (5 chiều)` kèm mức cơ sở trước xử lý, và `[DQ] Phân loại cảnh báo (Tự sửa / Cần duyệt / Gắn cờ)`).

Trong khi đó, chức năng đối soát tồn kho (`inventoryExport.js`) xuất riêng tệp `master-ton-sau-ban-de-xuat.xlsx` gồm 3 sheet: **`Master_Sau_Ban`** (giữ nguyên toàn bộ cột gốc của Danh mục kèm 4 cột `SL giảm theo đơn hoàn thành`, `Tồn sau bán đề xuất`, `Dòng chờ đối soát`, `Ghi chú tồn kho`), **`Doi_Soat_Ton`** (lịch sử xử lý `DEDUCTED`, `NO_DEDUCTION`, `PENDING` cho từng dòng giao dịch) và **`Pham_Vi`** (ghi rõ điều kiện và giả định).

---

## 4.5 Thiết kế giao diện người dùng (UI/UX)

Giao diện React (`src/App.jsx` và 16 tệp thành phần trong `src/components/`, bao gồm thành phần chú thích ngữ cảnh `HelpTip`) được tổ chức theo ba trạng thái tuần tự: màn hình tải dữ liệu và cấu hình (`upload`), màn hình theo dõi tiến trình (`processing`, hiển thị 4 bước pipeline qua `PipelineProgress`), và màn hình kết quả 6 Tab (`results`). Các hình minh họa từ Hình 4.5 đến Hình 4.14 dưới đây được chụp trực tiếp từ phiên chạy thực tế trên hai bộ dữ liệu thử nghiệm của nhóm (`266` dòng đa kênh đối chiếu với `57` đầu sách Danh mục gốc và tập đánh giá `book-challenge-v1` `154` dòng có đề xuất HITL).

### 4.5.1 Giao diện tải tệp, nhận diện ánh xạ cột và cấu hình tham số

Màn hình khởi tạo (Hình 4.5) tách biệt rõ ba đầu vào nhằm tránh nhầm lẫn vai trò giữa giao dịch bán hàng, dữ liệu chủ và bảng ánh xạ mã nội bộ: vùng `Tệp Đơn Hàng Đa Nguồn` nhận tối đa `10` tệp `.xlsx`/`.xls`/`.csv`; vùng `Danh Mục Sản Phẩm Gốc` được gắn nhãn *Tùy chọn* (nếu bỏ trống sẽ tự chuyển sang chiến lược đối chiếu không có Danh mục chuẩn theo cấu hình đã chọn); và vùng `Crosswalk mã sách (tùy chọn)` kèm hai biểu tượng chú thích ngữ cảnh `?` giải thích quy tắc ánh xạ một-một trong phạm vi từng nguồn (`internal_code`, `standard_code`, `source`) cùng cơ sở tính giá theo từng kênh để giữ màn hình gọn gàng. Nút `Gói cấu hình: Tiêu Chuẩn` ở góc trên bên phải cho phép mở hộp thoại cấu hình ngưỡng nghiệp vụ. Khi chưa có ít nhất một tệp đơn hàng hợp lệ, nút `Bắt đầu` được giữ ở trạng thái khóa để ngăn thao tác chạy rỗng.

![Giao diện khởi tạo tải dữ liệu](assets/figures/ui_4_5_upload_empty.png)

*Hình 4.5: Giao diện khởi tạo màn hình tải dữ liệu đa nguồn, danh mục sản phẩm gốc, bảng quy đổi Crosswalk và gói cấu hình nghiệp vụ (Nguồn: Nhóm tác giả).*

Khi người dùng nạp đủ 4 tệp đơn hàng và 1 tệp Danh mục chuẩn như ở Hình 4.6, hệ thống tự động đọc trang tính, suy đoán tên kênh bán mặc định theo tên tệp (`Lazada`, `POS`, `Shopee`, `TikTok Shop`), đếm số dòng và thống kê số cột đã ánh xạ được cho từng nguồn (`Don_Hang_Lazada.xlsx`: 33 dòng / 10 trường; `Don_Hang_POS.xlsx`: 100 dòng / 7 trường; `Don_Hang_Shopee.xlsx`: 100 dòng / 12 trường; `Don_Hang_TikTok_Shop.xlsx`: 33 dòng / 11 trường). Bên khung phải, `Danh_Muc_Sach_Master.xlsx` hiển thị badge `57 sản phẩm gốc` cùng `8` trường chuẩn đã nhận diện (`Mã định danh`, `Tên sản phẩm`, `Giá chuẩn`, `Mã NCC`, `Nhà cung cấp`, `NXB/Thương hiệu`, `Số lượng`, `Giá bìa`), khung xác nhận xanh hiển thị `Sẵn sàng đối chiếu theo danh mục gốc` (kèm chú thích thứ tự 3 tầng `Mã định danh → Crosswalk → Tên sản phẩm` trong biểu tượng `?`), đồng thời nút `Bắt đầu` chuyển sang trạng thái kích hoạt cùng dòng thông báo `Sẵn sàng xử lý: 4 tệp đơn hàng & danh mục gốc 57 sản phẩm.`

![Giao diện sau khi nạp 5 tệp mẫu](assets/figures/ui_4_6_upload_loaded.png)

*Hình 4.6: Trạng thái màn hình sau khi nạp 4 tệp đơn hàng đa kênh (266 dòng) và Danh mục sách chuẩn (57 sản phẩm gốc) (Nguồn: Nhóm tác giả).*

Khi mở rộng mục `Xem ánh xạ cột` trên từng thẻ tệp (Hình 4.7), người dùng đối soát được trực tiếp từng cặp ánh xạ giữa trường hệ thống đích với tên cột gốc và vị trí cột Excel thực tế, kèm biểu tượng `?` cạnh tiêu đề để giải thích ngắn gọn cơ sở tính giá (`không nhân tổng tiền dòng với số lượng lần nữa` hay `đơn vị × số lượng`): trên Lazada (Hình 4.7a), `Tổng tiền sản phẩm sau giảm giá` khớp vào `itemSubtotal` (cột 12) tách biệt với `Danh mục chuẩn` lấy `Mã định danh ← ISBN-13` (cột 3), `Số lượng ← SL` (cột 9) và `Giá chuẩn / Giá bìa ← Giá bìa` (cột 8); trên POS (Hình 4.7b), `Giá bán ← Unit Price` (cột 6) ghép cùng `Quantity` (cột 5); trên Shopee (Hình 4.7c), `Giá bán ← Giá ưu đãi` (cột 23) được tách khỏi `Giá gốc nguồn ← Giá gốc` (cột 20) và có thêm `Trạng thái trả hàng/hoàn tiền` (cột 5); còn trên TikTok Shop (Hình 4.7d), `SKU Subtotal After Discount` (cột 22) và `Cancelation/Return Status` (cột 5) được nhận diện chính xác để phục vụ kiểm soát hoàn tiền và grain tiền hàng ở bước sau.

![Chi tiết bảng ánh xạ cột 5 nguồn](assets/figures/ui_4_7_mapping_all_channels.png)

*Hình 4.7: Chi tiết bảng ánh xạ cột tự động (`Xem ánh xạ cột`) cho toàn bộ 4 tệp đơn hàng và tệp Danh mục sách chuẩn (`UC-01`, Nguồn: Nhóm tác giả).*

Hình 4.8 minh họa hộp thoại `Gói cấu hình` (`UC-02`) cho phép chọn nhanh một trong ba gói nghiệp vụ đi kèm vùng `Tùy chỉnh chi tiết` chứa ba thanh trượt tham số (mỗi nhãn đều kèm biểu tượng `?` giải thích điều kiện ấn bản và biên điểm): (a) **Gói Tiêu Chuẩn** (`Khuyên dùng`: `70%–90%`, mức lệch giá cần báo `30%`), (b) **Gói Nghiêm Ngặt** (`Chặt chẽ`: `85%–95%`, lệch giá `15%`) và (c) **Gói Tự Động Hóa Cao** (`Nhanh`: `55%–80%`, lệch giá `50%`). Phía dưới, vùng `Cách ghép khi chưa có danh mục gốc` tự động làm mờ ba nút chọn (`Ghép cặp tự động giữa các tệp`, `Gom nhóm sản phẩm giống nhau`, `Chọn một tệp đơn hàng làm chuẩn`) vì đã nạp Danh mục chuẩn; khi người dùng mở lại hộp thoại này từ màn hình Kết quả, hộp thông báo vàng xuất hiện kèm nút `Áp dụng và chạy lại` để tái tính toán tức thời theo tham số mới.

![Ba gói cấu hình tham số nghiệp vụ](assets/figures/ui_4_8_config_presets.png)

*Hình 4.8: Hộp thoại `Gói cấu hình` với ba gói tham số nghiệp vụ Tiêu Chuẩn, Nghiêm Ngặt và Tự Động Hóa Cao cùng thanh trượt `Tùy chỉnh chi tiết` (`UC-02`, Nguồn: Nhóm tác giả).*

### 4.5.2 Giao diện tổng quan phân tích, kiểm soát chất lượng 6 chiều và đối soát HITL

Sau khi pipeline hoàn tất, màn hình kết quả (Hình 4.9) hiển thị thanh tóm tắt phiên chạy ở phía trên (`Tích Hợp Hoàn Tất: 266 dòng dữ liệu`, chế độ `Đối chiếu Danh mục chuẩn`, gói `Tiêu Chuẩn`), thanh nút thao tác nhanh ở góc phải (`Cấu hình`, `Xuất CSV`, `Xuất Excel (.xlsx)`, `Đổi file`) và bốn thẻ KPI cố định xuyên suốt các tab: `Tổng bản ghi nạp` (`266` dòng từ `4` tệp), `Tỷ lệ định danh` (`96%` tương ứng `255/266` dòng khớp), `Vấn đề chất lượng` (`645` lượt cảnh báo qua 6 chiều kiểm soát), và `Giá trị bán đủ điều kiện` (`26.644.760 ₫`, kèm chú thích đỏ `Không cộng 5.711.312 ₫ từ dòng hủy/hoàn`). Bên dưới là 6 tab điều hướng; tại Tab 1 (`Tổng Quan Phân Tích`), thư viện `Recharts` vẽ biểu đồ cột giá trị bán đủ điều kiện theo từng kênh bán và biểu đồ thanh ngang `Sản phẩm bán nhiều — giao dịch đủ điều kiện` (kèm biểu tượng `?` giải thích quy tắc giữ riêng các dòng chưa liên kết theo nguồn để tránh cộng gộp nhầm tên gần giống).

![Tab Tổng quan phân tích](assets/figures/ui_4_7_tab_overview.png)

*Hình 4.9: Màn hình kết quả sau tích hợp với thanh trạng thái, 4 thẻ chỉ số tổng hợp (KPI) và Tab Tổng Quan Phân Tích (Nguồn: Nhóm tác giả).*

Tab 2 (`Kiểm Soát Chất Lượng (645)`, Hình 4.10) tích hợp **hai tầng kiểm soát bổ trợ**: ngay phía trên là khối **Bảng điểm chất lượng dữ liệu đầu ra (5 chiều)** hiển thị tức thời **Điểm tổng hợp `96,4%`** (so với mức cơ sở trước chuẩn hóa/đối chiếu `57,9%`), 5 thanh đo chiều chất lượng ($Q_{\text{val}} = 97,4\%$, $Q_{\text{temp}} = 89,5\%$, $Q_{\text{sem}} = 100,0\%$, $Q_{\text{uniq}} = 100,0\%$, $Q_{\text{ready}} = 95,2\%$) và 3 thẻ phân tách rạch ròi **`Đã tự sửa: 221` · `Cần bạn xem: 1` · `Đã gắn cờ: 423`** (tổng cộng đúng `645` lượt trên `259` dòng bị ảnh hưởng); phía dưới là thanh lọc 6 chiều xung đột đếm **số dòng duy nhất** có ít nhất một lỗi thuộc chiều đó trên giao diện (`Cấu Trúc & Ánh Xạ`: `213` dòng, `Giá Trị & Tiền Tệ`: `218` dòng, `Ngày Tháng & Giờ`: `54` dòng, `Ngữ Nghĩa Kênh/Đơn`: `27` dòng, `Thực Thể & Danh Mục`: `11` dòng và `Kỹ Thuật & Khóa`: `1` dòng). Ngay tại dòng đầu tiên minh họa (đơn `400000000000000` sản phẩm *Cà Phê Cùng Tony (Bản thường)* từ Lazada), cột `CHI TIẾT KIỂM TOÁN & XỬ LÝ` phân tách minh bạch giữa huy hiệu xanh `Đã tự sửa` — những thao tác chuẩn hóa có căn cứ như tách phần giờ khỏi trường ngày hay quy chuẩn trạng thái `Đã giao → Hoàn thành` — với huy hiệu đỏ `Đã gắn cờ` cho các bất thường không tự ý suy đoán như thiếu cột `thuong_hieu`, giá bán `= 0` (lệch `-100%` so với giá chuẩn `88.000 ₫`, phát sinh tới 3 cảnh báo trong cùng chiều `Giá Trị & Tiền Tệ`), mã ISBN-13 `9786041200186` sai checksum và ngày `MM/DD` khác quy ước `DD/MM` mặc định.

![Tab Kiểm soát chất lượng](assets/figures/ui_4_8_tab_issues.png)

*Hình 4.10: Tab Kiểm Soát Chất Lượng hiển thị Bảng điểm chất lượng đầu ra 5 chiều (`96,4%`), 3 nhóm mức xử lý (`221 / 1 / 423`), bộ lọc 6 chiều xung đột và nhật ký chi tiết từng bản ghi (Nguồn: Nhóm tác giả).*

Tab 3 (`HITL`, Hình 4.11) phục vụ khâu rà soát có con người trong vòng lặp (`Human-in-the-Loop`). Khối đầu `Đối soát liên kết sách` tích hợp biểu tượng `?` giải thích quy tắc xử lý biên điểm (`≤ 5` điểm) và nguyên tắc điểm tương đồng văn bản không đồng nghĩa với độ chính xác liên kết, đi kèm dòng tóm tắt `Có 0 dòng cần duyệt, 0 dòng đã duyệt và 11 dòng chưa có liên kết (tính theo dòng dữ liệu · ngưỡng lần chạy: 70% – 90%)` cùng cặp nút xuất **`Xuất biên bản phiên HITL (JSON)`** (lưu thời gian thao tác `elapsedSeconds`, `avgSecondsPerDecision`, khóa `recordId`, `sourceRow`, `revisionCount`, `methodologyNote`) và **`Xuất Crosswalk tích lũy (0)`** (khép kín vòng lặp cải tiến cho kỳ sau khi có các ca chấp thuận mang mã nội bộ hợp lệ). Phía dưới chia làm hai vùng tách biệt: `Đề xuất ghép cần xác nhận` (`0 dòng` trên bộ 5 tệp mẫu này vì các đơn sách lẻ đều mang mã khớp ở Tầng 1) và `Chưa có liên kết — giữ nguyên dữ liệu` (`11 dòng`). Hình 4.11 cho thấy điển hình ở dòng đầu tiên: đơn `580220600000000900` từ `Don_Hang_TikTok_Shop.xlsx` (*Spy x Family - Tập 1 (Bản thường)*, mã nguồn `9786042005269`) mang `Biến thể nguồn: Combo`; hệ thống chủ động không hiển thị nút chấp thuận ép ghép vào sách lẻ trong Danh mục mà giữ nguyên trạng thái chưa liên kết kèm chú thích ngữ cảnh (`?`) nêu rõ chỉ nên tách Combo khi có đủ danh sách thành phần và quy tắc phân bổ giá.

![Tab đối soát HITL](assets/figures/ui_4_9_tab_hitl.png)

*Hình 4.11: Tab đối soát có con người giám sát (HITL) trên bộ 266 dòng tách riêng đề xuất chờ xác nhận (0 dòng) với các dòng Combo chưa đủ căn cứ liên kết và cặp nút xuất biên bản JSON / Crosswalk tích lũy (Nguồn: Nhóm tác giả).*

Để minh họa trọn vẹn trạng thái vận hành khi có ứng viên chờ duyệt thực tế (`NEEDS_CONFIRMATION > 0`), Hình 4.12 ghi nhận quy trình thao tác hai cột trên tập đánh giá `book-challenge-v1` (`154` dòng, chi tiết kết quả trình bày ở Mục 5.6.6). Ở trạng thái trước duyệt (Hình 4.12a), nút `Xuất biên bản phiên HITL (JSON)` đang ở trạng thái khóa khi `0 dòng đã duyệt`; mỗi thẻ đề xuất đặt song song khối thông tin dòng đơn hàng nguồn (bên trái) với bản ghi Danh mục gợi ý kèm mã định danh và giá tham chiếu (bên phải), hiển thị huy hiệu mức độ tương đồng văn bản (`90%–95%`) và cặp nút `Chấp thuận ghép` / `Từ chối ghép`. Với các ca thiếu siêu dữ liệu kiểu bìa hoặc sát điểm ứng viên thứ hai, hệ thống in dòng cảnh báo màu cam nhắc người duyệt đối chiếu trước khi xác nhận. Sau khi hoàn tất thao tác duyệt cả `7` đề xuất (`7 dòng đã duyệt`, Hình 4.12b), nhãn chuyển tức thời sang màu xanh `Đã duyệt khớp` kèm xác nhận `Đã chấp thuận`, nút `Xuất biên bản phiên HITL (JSON)` được kích hoạt, thanh tab cập nhật về `HITL (0 cần duyệt · 38 chưa liên kết)`, tổng số cảnh báo chất lượng tự động giảm tương ứng từ `124` xuống `117`, trong khi `38` bản ghi xung đột ấn bản/ngoài danh mục ở vùng dưới vẫn được giữ nguyên trạng thái chưa liên kết.

![Giao diện HITL 2 cột trước và sau khi duyệt 7 đề xuất](assets/figures/ui_4_12_hitl_active_workflow.png)

*Hình 4.12: Trạng thái hoạt động thực tế của Tab HITL trước duyệt (`7` thẻ đối chiếu 2 cột với nút `Chấp thuận ghép` / `Từ chối ghép`, nút xuất JSON khóa) và sau khi duyệt hết sang huy hiệu xanh `Đã duyệt khớp` (`7 dòng đã duyệt`, mở khóa nút xuất JSON) (Nguồn: Nhóm tác giả).*

### 4.5.3 Giao diện đối soát tồn kho sau bán và bảng dữ liệu tích hợp

Tab 5 (`Tồn kho master`, Hình 4.13) cung cấp chức năng tính tồn sau bán đề xuất với cơ chế hai chốt khóa an toàn: người vận hành phải chọn đúng cột tồn đầu kỳ (`SL — cột 9` trên `Danh_Muc_Sach_Master.xlsx`) và đánh dấu xác nhận đây là tồn đầu kỳ chưa trừ các đơn tải lên, không dùng tệp tồn sau bán để trừ lặp lại cùng một bộ đơn. Ngay trên giao diện xem trước, hệ thống tổng hợp tức thời `SL giảm: 271 · Chờ đối soát: 72 dòng · Tồn âm: 0 dòng`, hiển thị bảng đối soát từng mã sách (như mã `978-604-2-00069-1` tồn đầu `175`, giảm `1`, tồn đề xuất `174` ghi nhận *Đã đối soát theo phạm vi đơn tải lên*; trong khi các mã `978-604-9-50014-1` hay `978-604-1-27395-5` giữ nguyên phần giao dịch chưa đủ căn cứ ngày hoặc đang *Trả hàng/hoàn tiền* để không suy đoán xuất kho trước khi có chứng từ), đồng thời kích hoạt nút xanh `Xuất master & đối soát tồn (.xlsx)` (`UC-05`).

![Tab Tồn kho master](assets/figures/ui_4_10_tab_inventory.png)

*Hình 4.13: Tab Tồn kho master sau khi chọn cột tồn đầu kỳ (`SL — cột 9`) và xác nhận an toàn, hiển thị bảng đối soát chi tiết và mở khóa nút xuất báo cáo tồn (.xlsx) (Nguồn: Nhóm tác giả).*

Tab 6 (`Bảng Dữ Liệu Tích Hợp (266)`, Hình 4.14) đóng vai trò bảng tra cứu vận hành cho toàn bộ `266` bản ghi sau chuẩn hóa, hiển thị trực quan nguồn tệp, mã đơn ở dạng chuỗi (riêng các mã dài trên 15 chữ số vốn đã bị Excel nguồn lưu dạng số thực làm tròn thành `400000000000000` được giữ nguyên hiện trạng để đối soát theo nguyên tắc `ID_TRUNCATED_IN_SOURCE` thay vì tự điền thêm chữ số), ngày chuẩn hóa `YYYY-MM-DD`, tên sản phẩm đã chuẩn hóa, mã định danh SKU/ISBN, kênh bán và trạng thái chuẩn, kèm ô tìm kiếm tức thời theo từ khóa và cặp nút kết xuất `CSV` (`41` cột) / `Excel (.xlsx)` (`5` sheet). Riêng Tab 4 (`Báo Cáo Học Thuật [RQ1-RQ2-RQ3]`) tổng hợp số liệu kiểm toán theo ba câu hỏi nghiên cứu của khóa luận nên được trình bày và phân tích chi tiết cùng kết quả thực nghiệm tại Mục 5.5 của Chương 5.

![Tab Bảng dữ liệu tích hợp](assets/figures/ui_4_11_tab_master_grid.png)

*Hình 4.14: Tab Bảng Dữ Liệu Tích Hợp cho phép tìm kiếm tức thời trên 266 bản ghi chuẩn hóa và kết xuất tệp CSV / Excel (Nguồn: Nhóm tác giả).*

---

## 4.6 Kiểm thử và xác minh phần mềm

Hệ thống đã được kiểm thử tự động bằng `Vitest` (môi trường Node.js và `jsdom` cho thành phần React) kết hợp kiểm tra tĩnh `oxlint` (`0 errors, 0 warnings` trên 92 tệp nguồn) và đóng gói production `vite build`. Tổng cộng có **250 test cases đạt 100% trên 20 tệp kiểm thử**, được tổng hợp theo 5 nhóm trong Bảng 4.4:

| Nhóm kiểm thử | Tệp test tiêu biểu | Số tests | Phạm vi xác minh |
| :--- | :--- | :---: | :--- |
| Chuẩn hóa, ánh xạ, luật chất lượng & pipeline nền | `logic.test.js` (62), `marketplace.test.js` (17), `regression.test.js` (31) | **110** | Parse số/ngày/mã, Unpivot bảng ngang, camelCase, bảo vệ alias tiền, checksum ISBN-13, hồi quy 41 cột. |
| Đối chiếu sách, nguồn chuẩn & đồng nhất đầu ra v2 | `identity.test.js` (13), `masterSource.test.js` (6), `auditCorrections.test.js` (14), `researchCorrections.test.js` (16) | **49** | Bìa cứng/mềm, tập số & La Mã, Crosswalk phạm vi nguồn, biến thể Master Source, 6 trạng thái hạch toán. |
| Kiểm toán bộ 266 dòng, GT audit, tồn kho & Bảng điểm DQ 5 chiều | `dataset.test.js` (3), `groundTruthAudit.test.js` (2), `inventory.test.js` (16), `auditHuyData.test.jsx` (10), `dataQualityScorecard.test.js` (2) | **33** | Oracle kiểm tra hợp đồng trên bộ 266 dòng, bảo toàn workbook GT, không tồn âm/hoàn kho, tính điểm DQ 5 chiều & xuất `[DQ]` Excel. |
| Giao diện React, luồng HITL, vòng lặp Crosswalk & upload 10 tệp | `uiFlow.test.jsx` (28), `presentation.test.jsx` (9), `hitlFlow.test.jsx` (7), `verify.test.js` (1) | **45** | Render HITL, Accept/Reject đổi quyết định cập nhật KPI & Excel, xuất biên bản JSON, vòng lặp Crosswalk CSV Tầng 3→Tầng 2, giới hạn 10 tệp. |
| Bộ chấm điểm thực nghiệm, hạ tầng đối chiếu nhãn & challenge | `researchEvaluation.test.js` (4), `paperBenchmark.test.js` (4), `reviewPackets.test.js` (3), `challengeDataset.test.js` (2) | **13** | Công thức TF-IDF, Bootstrap phân tầng, công cụ đối chiếu hai bộ nhãn (`reviewPackets`, hạ tầng cho hướng mở rộng), bộ thử thách phân tầng không rò rỉ họ sách (`challengeDataset`). |

**Giới hạn của kiểm thử phần mềm:** Các kiểm thử JSDOM/Unit xác minh tính nhất quán cài đặt và hành vi tương tác chuẩn; chúng **không thay thế kiểm chứng bố cục trực quan trên trình duyệt thật** và **không phải là chỉ số Precision/Recall trên Ground Truth độc lập**.

---

## 4.7 Giới hạn kỹ thuật của bản triển khai hiện tại

1. **Chiến lược không có Catalog còn giới hạn ở Greedy và thứ tự nguồn:** `bipartiteStrategy.js` ghép theo thứ tự điểm giảm dần (Best-First Greedy), chưa cài đặt thuật toán Hungarian tối ưu tổng trọng số toàn cục, và kết quả ghép lũy tiến từ 3 nguồn trở lên có thể phụ thuộc thứ tự tệp nạp.
2. **Nhận diện cột dựa trên tên tiêu đề (`detectFields`):** Chưa thực hiện kiểm tra phân bố kiểu dữ liệu mẫu ở các hàng dữ liệu để phát hiện sai tên cột.
3. **Cấu hình `sourceProfiles` và duyệt trùng chưa có giao diện riêng:** Các thông số `shopId`, `sourceCodeType`, `dateLocale`, `noReturnMarkers` hiện mới khai báo qua API của `runPipeline` hoặc qua cột trong tệp; giao diện HITL hiện mới duyệt liên kết sản phẩm, chưa có luồng thao tác riêng để chọn bản ghi thắng trong nhóm `DUPLICATE_REVIEW`.
4. **Chưa hỗ trợ bảng thành phần Combo (BOM) và hoàn tiền một phần:** 11 dòng Combo thiếu bảng định mức được giữ nguyên trạng thái chưa liên kết; trạng thái hoàn tiền một phần giữ chờ đối soát thay vì suy đoán tiền hoàn.
5. **Chưa đo tải quy mô lớn hàng chục nghìn dòng:** Thuật toán so khớp chuỗi $O(|Q| \times |C|)$ trên trình duyệt phù hợp với quy mô cửa hàng vừa và nhỏ, cần thêm cơ chế chặn lọc ứng viên (Blocking / LSH / Web Worker) nếu mở rộng quy mô danh mục lên hàng chục nghìn mã.
