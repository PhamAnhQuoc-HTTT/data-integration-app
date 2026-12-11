# Benchmark Độc lập `book-challenge-v1` — 19/11/2026

> **Trạng thái dữ liệu:** Dữ liệu tổng hợp có kiểm soát (`KNOWN_BY_CONSTRUCTION`), tách tuyệt đối 12 họ `development` (77 dòng) và 24 họ `evaluation` + 6 sách ngoài Catalog (154 dòng, 30 clusters). Không phải giao dịch doanh nghiệp thật.

## 1. RQ1 — Ánh xạ cột & Chuẩn hóa (Evaluation Split: 154 dòng)

| Hạng mục RQ1 | Mẫu số | Chính xác / F1 | Sửa sai ô vốn đúng | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| Ánh xạ lược đồ đầu vào (42 cột nguồn / 3 nguồn, 14 cột/nguồn) | 42 | F1 100.00% (P=100.00%, R=100.00%) | — | Bao gồm `gia_dong`, `kenh`, `sourceSystem`, `shopId`, `sourceOrderLineId`, `sourceCodeType` |
| Chuẩn hóa `orderId` | 154 | 100.00% (154/154) | 0.00% (0) | Trim + loại ký tự ẩn `\u200B` |
| Chuẩn hóa `date` (`canonicalDate`) | 154 | 100.00% (154/154) | 0.00% (0) | Slash DMY, ngày kèm giờ, chữ VN, giữ `null` với ngày `31/02/2026` |
| Chuẩn hóa `channel` | 154 | 100.00% (154/154) | 0.00% (0) | POS, Shopee, Lazada |
| Chuẩn hóa `status` | 154 | 100.00% (154/154) | 0.00% (0) | Gồm alias `Đã giao` và giữ chờ `Trả hàng/Hoàn tiền` |

## 2. RQ2 — So sánh Baseline, Hybrid & Ablation (Pre-HITL, 154 queries)

*Tham số `TFIDF_DEV_TUNED` chọn riêng trên `development` split (77 queries): `fuzzyHighThreshold = 95`, `fuzzyConfirmThreshold = 95` (Dev F1 = 32.50%, Dev FP = 8).*

| Method | TP | FP | FN | TN | Precision % | Recall % | F1 % | Auto-link | Review | Unresolved | Similarity calls | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EXACT_GUARDED | 26 | 0 | 90 | 38 | 100.00 | 22.41 | 36.62 | 26 | 0 | 128 | 0 | 7.89 |
| TOKEN_TITLE_ONLY | 58 | 12 | 58 | 26 | 82.86 | 50.00 | 62.37 | 70 | 26 | 58 | 9240 | 1595.74 |
| TOKEN_GUARDED | 57 | 0 | 59 | 38 | 100.00 | 49.14 | 65.90 | 57 | 7 | 90 | 4670 | 1245.46 |
| TFIDF_TITLE_ONLY | 25 | 16 | 91 | 22 | 60.98 | 21.55 | 31.85 | 41 | 55 | 58 | 9240 | 23.85 |
| HYBRID | 109 | 0 | 7 | 38 | 100.00 | 93.97 | 96.89 | 109 | 7 | 38 | 2556 | 817.54 |
| HYBRID_NO_CROSSWALK | 57 | 0 | 59 | 38 | 100.00 | 49.14 | 65.90 | 57 | 7 | 90 | 4644 | 1201.91 |
| HYBRID_NO_BOOK_GUARDS | 109 | 12 | 7 | 26 | 90.08 | 93.97 | 91.98 | 121 | 27 | 6 | 4560 | 973.60 |
| HYBRID_NO_IDENTITY_REVIEW | 110 | 0 | 6 | 38 | 100.00 | 94.83 | 97.35 | 110 | 6 | 38 | 2556 | 697.85 |
| HYBRID_NO_MARGIN | 111 | 1 | 5 | 38 | 99.11 | 95.69 | 97.37 | 112 | 4 | 38 | 2556 | 682.09 |
| TFIDF_DEV_TUNED | 25 | 16 | 91 | 22 | 60.98 | 21.55 | 31.85 | 41 | 54 | 59 | 9240 | 24.79 |

### Paired Cluster Bootstrap (1.000 iterations, phân tầng trong/ngoài Catalog)

| Cặp so sánh | Chênh lệch điểm F1 | Khoảng tin cậy 95% | Số clusters |
| --- | ---: | ---: | ---: |
| HYBRID vs EXACT_GUARDED | 60.27 pp | [58.00, 62.32] pp | 30 |
| HYBRID vs TOKEN_TITLE_ONLY | 34.52 pp | [29.98, 39.20] pp | 30 |
| HYBRID vs TOKEN_GUARDED | 30.99 pp | [28.32, 33.91] pp | 30 |
| HYBRID vs TFIDF_DEV_TUNED | 65.04 pp | [52.39, 80.86] pp | 30 |
| HYBRID vs HYBRID_NO_CROSSWALK | 30.99 pp | [28.32, 33.91] pp | 30 |
| HYBRID vs HYBRID_NO_BOOK_GUARDS | 4.91 pp | [1.74, 8.00] pp | 30 |
| HYBRID vs HYBRID_NO_IDENTITY_REVIEW | -0.46 pp | [-1.39, 0.00] pp | 30 |
| HYBRID vs HYBRID_NO_MARGIN | -0.48 pp | [-1.96, 0.90] pp | 30 |

### Phân tích chi tiết theo kịch bản khó (TP / FP / FN / Review)

| Kịch bản | Số dòng | Exact | Token-Only | No-Crosswalk | No-BookGuards | Hybrid (Full) |
| --- | ---: | :---: | :---: | :---: | :---: | :---: |
| exact_clean | 13 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 |
| exact_formatted_id | 13 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 |
| crosswalk_short_title | 48 | 0/0/48/0 | 0/0/48/0 | 0/0/48/0 | 48/0/0/0 | 48/0/0/0 |
| crosswalk_source_scoped | 4 | 0/0/4/0 | 0/0/4/0 | 0/0/4/0 | 4/0/0/0 | 4/0/0/0 |
| fuzzy_noisy_title | 24 | 0/0/24/0 | 24/0/0/0 | 24/0/0/0 | 24/0/0/0 | 24/0/0/0 |
| binding_omitted | 4 | 0/0/4/0 | 1/0/3/3 | 0/0/4/4 | 0/0/4/4 | 0/0/4/4 |
| ambiguous_sibling_margin | 4 | 0/0/4/0 | 1/0/3/3 | 1/0/3/3 | 1/0/3/3 | 1/0/3/3 |
| hard_negative_volume | 8 | 0/0/0/0 | 0/8/0/0 | 0/0/0/0 | 0/8/0/0 | 0/0/0/0 |
| hard_negative_binding | 12 | 0/0/0/0 | 0/2/0/10 | 0/0/0/0 | 0/2/0/10 | 0/0/0/0 |
| hard_negative_language | 6 | 0/0/0/0 | 0/2/0/4 | 0/0/0/0 | 0/2/0/4 | 0/0/0/0 |
| hard_negative_combo | 6 | 0/0/0/0 | 0/0/0/6 | 0/0/0/0 | 0/0/0/6 | 0/0/0/0 |
| outside_catalog | 6 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 |

## 3. RQ3 — Sai lệch báo cáo quản trị (Evaluation Split)

| Phép đối chiếu (so với thế giới sạch duy nhất trước lỗi) | MAE trước xử lý | MAE sau xử lý | Số nhóm |
| --- | ---: | ---: | ---: |
| Tổng hợp theo Kênh (`Bao_Cao_Kenh`) | 395.000 ₫ | 198.333,33 ₫ | 3 |
| Phân bổ theo Sản phẩm (`Bao_Cao_San_Pham`) | 626.911,76 ₫ | 61.363,64 ₫ | 33 |
| Đối soát hợp đồng trên dữ liệu quan sát (`observedContract`) | — | 0 ₫ | 3 |
| Phân bổ theo Tháng (`Bao_Cao_Thang`, tính phần chưa phân bổ) | — | 477.500 ₫ | 2 |
