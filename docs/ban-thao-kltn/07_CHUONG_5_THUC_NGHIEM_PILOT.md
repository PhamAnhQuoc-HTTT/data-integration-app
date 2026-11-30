# Chương 5 Thực nghiệm và đánh giá kết quả

Chương này trình bày thiết kế thực nghiệm, kết quả đánh giá định lượng và phân tích sai số nhằm trả lời ba câu hỏi nghiên cứu `RQ1`, `RQ2` và `RQ3`. Thực nghiệm được triển khai trên hai bộ dữ liệu tổng hợp có kiểm soát (`book-pilot-v1` tại Mục 5.1–5.4 và `book-challenge-v1` tại Mục 5.6) cùng bước đối soát hợp đồng trên bộ 5 tệp dữ liệu mô phỏng đa sàn (266 dòng, Mục 5.5). Do các bộ dữ liệu hiện tại là dữ liệu mô phỏng có đối chứng, các số đo chưa được suy rộng trực tiếp cho toàn bộ doanh nghiệp bán lẻ thực tế.

## 5.1 Dữ liệu và thiết lập (`book-pilot-v1`)

Pilot `book-pilot-v1` gồm 60 sản phẩm giả lập từ 30 họ tên sách (mỗi họ có hai kiểu bìa) trong Danh mục chuẩn cùng 6 sách ngoài Danh mục chuẩn, sinh qua 3 nguồn mô phỏng với tổng cộng 570 dòng. Đáp án thực thể và giá trị sạch xuất phát từ thế giới đã biết trước khi chèn lỗi; nhãn được ghi theo quá trình sinh và chính sách báo cáo, không lấy từ matcher. Mã `SIM...` là mã giả lập, không phải ISBN đã được cấp.

Các họ sản phẩm được tách thành tập phát triển (183 dòng) và tập đánh giá. Tập đánh giá gồm **387 dòng** (`366` dòng có đích trong Danh mục chuẩn và `21` dòng ngoài Danh mục chuẩn, chia trên `26` cụm họ sách/ngoài danh mục). Danh mục chuẩn được cung cấp khi suy luận, nhưng nhãn truy vấn–đáp án không được cung cấp cho matcher. Crosswalk là một phần cấu hình nguồn mô phỏng đã được công bố, không phải bảng được dựng lại từ kết quả matcher.

Hệ thống giữ nguyên ngưỡng mặc định 70/90 và biên điểm ứng viên thứ hai ($\Delta > 5$), chưa tối ưu sau khi xem kết quả này. Môi trường chạy quan sát được: Node.js 24.15.0, Vite 8.2.1 trong workspace Windows. Lệnh tái lập là `npm run evaluate:research` (và `npm run paper:pilot` cho bộ mở rộng 9 cấu hình). Đầu ra gồm dataset hash, phiên bản, cấu hình, chỉ số và lỗi từng dòng trong `outputs/research-2026-10-26/research_evaluation.json` cùng `outputs/paper-pilot-2026-10-28/summary.md`. Nhãn có trạng thái `KNOWN_BY_CONSTRUCTION`, không trình bày như nhãn do hai thành viên đã duyệt độc lập.

## 5.2 RQ1 về mapping và chuẩn hóa trên `book-pilot-v1`

Ba schema mô phỏng có tổng cộng 27 quan hệ cột–trường thuộc phạm vi được chấm. Luật mapping dự đoán đúng 27/27, không có FP/FN trong tập này. Đây là các schema đã biết trong thiết kế pilot; chưa phải bằng chứng khả năng ánh xạ header chưa thấy hoặc schema xuất hiện tự nhiên ngoài thực tế.

Đối chiếu ngày trên 387 dòng cho 387 kết quả đúng theo hợp đồng sinh dữ liệu, gồm trường hợp ngày không tồn tại phải để không có ngày chuẩn. Tỷ lệ sửa sai trong 352 ô ngày vốn đã đúng bằng 0. Các nguồn pilot khai báo DMY, nên kết quả không chứng minh hệ thống suy ra locale từ dữ liệu mơ hồ.

Các nhóm chuẩn hóa khác và sáu nhóm chất lượng cần được đánh giá thêm trên từng trường hợp biên. Số thao tác chuẩn hóa hoặc số cảnh báo trên UI không được dùng thay cho phép đo đúng/sai có nhãn.

## 5.3 RQ2 về đối chiếu thực thể trên `book-pilot-v1`

Các phương pháp chạy độc lập trên cùng 387 dòng đánh giá và Danh mục chuẩn. Cấu hình Fuzzy-only không được tính từ riêng những dòng còn lại sau Exact/Crosswalk. Cả ba cấu hình cơ bản trong Bảng 5.1 dùng cùng chính sách ràng buộc thực thể; chỉ liên kết tự động đã chấp nhận mới được tính vào TP, còn ứng viên HITL giữ như chưa liên kết ở phép đo trước duyệt.

Tên Fuzzy-only trong Bảng 5.1 có nghĩa tắt tầng Exact/Crosswalk nhưng vẫn dùng guard nghiệp vụ chung (`TOKEN_GUARDED`), không tương đương một thư viện so tên thuần túy bỏ mọi ràng buộc. Để quan sát cả chi phí tính toán và vai trò từng thành phần trên cùng 387 truy vấn của `book-pilot-v1`, nhóm chạy bổ sung 9 cấu hình qua `npm run paper:pilot` (`outputs/paper-pilot-2026-10-28/summary.md`).

| Phương pháp | TP | FP | FN | TN | Precision | Recall | F1 | Cần duyệt | Phép so sánh Fuzzy | Trung vị (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact-only (`EXACT_GUARDED`) | 126 | 0 | 240 | 21 | 100% | 34,43% | 51,22% | 0 | 0 | 7,18 |
| Fuzzy-only (`TOKEN_GUARDED`) | 327 | 0 | 39 | 21 | 100% | 89,34% | 94,37% | 36 | 13.410 | 489,67 |
| Multi-tier (`HYBRID`) | 327 | 0 | 39 | 21 | 100% | 89,34% | 94,37% | 36 | 6.030 | 188,44 |

Như thể hiện trong Bảng 5.1, `Multi-tier` (`HYBRID`) cải thiện rõ rệt Recall và F1 so với `Exact-only` (`+43,15 pp`). So với `Fuzzy-only` (`TOKEN_GUARDED`), tuy cùng đạt `F1 = 94,37%` về độ chính xác trên tập pilot, nhưng `Multi-tier` nhờ giải quyết trước các dòng có mã chuẩn/mã nội bộ ở Tầng 1 và Tầng 2 đã **cắt giảm 55,0% số phép tính tương đồng chuỗi** (từ **13.410** xuống **6.030** lần gọi hàm so khớp, và giảm **74,0%** so với **23.220** lần gọi của cấu hình không có guard `TOKEN_TITLE_ONLY`), qua đó giảm thời gian chạy trung vị từ `489,67 ms` xuống `188,44 ms`.

Tuy nhiên, phép chạy chẩn đoán 9 cấu hình trên `book-pilot-v1` (`outputs/paper-pilot-2026-10-28/summary.md`) cũng phơi bày **hai hạn chế thiết kế của bộ dữ liệu pilot**:
1. Trong `book-pilot-v1`, các dòng sử dụng mã nội bộ qua Crosswalk vẫn giữ tên sách đầy đủ trùng khớp cao, nên khi tắt Crosswalk (`HYBRID_NO_CROSSWALK`), tầng Fuzzy vẫn đạt `F1 = 94,37%` (`9.630` phép so sánh).
2. Bộ pilot thiếu các cặp đối nghịch gần tên nhưng khác tập/bìa/ngôn ngữ/Combo (Hard Negatives), dẫn đến cấu hình tắt ràng buộc sách (`HYBRID_NO_BOOK_GUARDS` và `TOKEN_TITLE_ONLY`) vẫn có `FP = 0` (thậm chí `HYBRID_NO_IDENTITY_REVIEW` tăng điểm lên `95,73%` do thứ tự bản Bìa mềm đứng trước trong Danh mục chuẩn).

Phát hiện chẩn đoán này là động lực trực tiếp để nhóm thiết kế bộ benchmark thử thách `book-challenge-v1` (Mục 5.6) có đầy đủ kịch bản tên rút gọn kèm mã nội bộ và các cặp Hard Negatives nhằm phân lập trung thực đóng góp của từng tầng mà không chỉnh sửa dữ liệu cũ để ép phương pháp đề xuất thắng.

Chưa có kết quả thực nghiệm người dùng sau HITL. Không giả lập thao tác Accept bằng cách nhìn GT rồi gọi đó là hiệu quả người dùng; giao diện đã tích hợp sẵn chức năng xuất biên bản phiên HITL (`bien-ban-phien-hitl.json`, schema `hitl-session-audit-v1`) để thu thập quyết định cùng thời gian thao tác đo thực tế từ người duyệt độc lập, và biên bản vận hành này phải được chấm chéo lại với bộ nhãn Ground Truth mù chứ không tự thay thế GT.

## 5.4 RQ3 về sai lệch báo cáo trên `book-pilot-v1`

Pilot phân biệt ba đối tượng tham chiếu. Hợp đồng trên dữ liệu quan sát kiểm tra chương trình có tính đúng quy tắc với các giá trị đang có hay không. Thế giới sạch trước lỗi cho biết dữ liệu đã bị làm sai như thế nào. Phiên bản sạch duy nhất còn loại các bản sao nhập được bộ sinh dữ liệu xác định bằng lineage. Các đáp án này không được trộn thành một tổng “đúng” không giải thích.

Baseline dưới đây (Bảng 5.2) đọc cùng tiền dòng trong dữ liệu quan sát và cộng các dòng tính được trước bộ lọc trạng thái. Baseline đã biết grain và vai trò tiền theo schema pilot, không phải một phép nối file bất kỳ hoặc một baseline thiếu tri thức nguồn.

| Phép đối chiếu theo ba nguồn | MAE trước xử lý | MAE sau xử lý | Ý nghĩa |
| --- | ---: | ---: | --- |
| Hợp đồng trên dữ liệu quan sát | Không dùng làm phép giảm lỗi | 0 đồng | Kiểm tra nhất quán triển khai, chưa đo phục hồi dữ liệu bị thiếu/sai |
| Thế giới sạch, còn tính các dòng nhập lặp | 13.620.833,33 đồng | 2.307.333,33 đồng | Đo tác động tổng hợp với trạng thái/giá/số lượng đã bị làm sai |
| Thế giới sạch, chỉ giao dịch duy nhất | 13.884.166,67 đồng | 2.044.000 đồng | Đo cả sai lệch do nhập lặp, dùng lineage chỉ ở phía evaluator |

Từ Bảng 5.2, so với thế giới sạch duy nhất, MAE phân bổ theo sản phẩm sau xử lý là 424.439,02 đồng trên các nhóm được giao thức xác định (có tính nhóm chưa phân bổ), và MAE theo tháng là 4.846.000 đồng (tính cả nhóm tháng thiếu và phần chưa phân bổ). Các MAE trên có mẫu số/nhóm khác nhau nên không so trực tiếp để kết luận chiều báo cáo nào “tốt hơn”.

Sai số sau xử lý chưa bằng 0 vì pipeline không tự phục hồi giá, số lượng, ngày hoặc trạng thái thiếu từ đáp án sạch; các dòng nghi trùng thiếu khóa mạnh cũng chưa bị tự trừ. Đây là giới hạn phù hợp với chính sách đối soát, cần thể hiện cả độ bao phủ báo cáo thay vì chỉ nêu phần tiền bị loại.

Entity Resolution chủ yếu tác động phân bổ theo sản phẩm, vì thế thay đổi quyết định HITL không làm thay đổi tổng doanh thu theo kênh; cần đánh giá đúng chỉ tiêu chịu tác động. Các bảng đầy đủ theo kênh, sản phẩm, kỳ và phần chưa phân bổ được kiểm tra bảo toàn tổng ở lớp báo cáo.

## 5.5 Đối soát bộ dữ liệu mô phỏng đa sàn 266 dòng và điều kiện mở rộng

Bộ dữ liệu mô phỏng đa sàn 5 tệp của nhóm gồm 57 bản ghi Danh mục chuẩn và 266 dòng giao dịch. Lần kiểm tra chức năng hiện tại liên kết 255 dòng theo mã, giữ 11 dòng Combo riêng chưa liên kết và ghi nhận tổng giá trị bán đủ điều kiện `26.644.760 đồng`. Đây là kiểm tra tính nhất quán theo hợp đồng xử lý, chưa phải chỉ số độ chính xác thực thể, vì các workbook chú giải ban đầu chủ yếu mô tả kịch bản lỗi.

Đợt kiểm toán đọc được 149 chú giải, trong đó 16 mục trỏ tới đơn có nhiều dòng và 19 mục dùng ID số vượt giới hạn an toàn. Cần hoàn thành gán nhãn độc lập hai người theo khóa dòng ổn định `recordId`, xác nhận mức ấn bản/biến thể và biên bản phân xử (`approvedLabels > 0`) trước khi đưa bộ 266 dòng này vào bảng Precision/Recall chính thức.

Các bước tiếp theo để hoàn thiện phần đánh giá cuối kỳ của khóa luận gồm: hoàn thành gán nhãn mù 266 dòng trên `outputs/paper-gt-2026-10-28/`, kiểm tra hệ số Cohen's kappa qua `npm run gt:compare`, ghi nhận phiên thao tác HITL trên người dùng thực qua `bien-ban-phien-hitl.json` (`hitl-session-audit-v1`) để đo thời gian xử lý và hiệu quả sau duyệt đối chiếu với GT độc lập, và thu thập dữ liệu thực tế đã ẩn danh (nếu tiếp cận được đơn vị bán lẻ).

## 5.6 Thực nghiệm đối chứng trên bộ dữ liệu thử thách (`book-challenge-v1`)

Nhằm khắc phục hai hạn chế chẩn đoán từ `book-pilot-v1`, nhóm thiết kế bộ benchmark đối chứng có kiểm soát `book-challenge-v1` (`scripts/challengeDataset.mjs`, lệnh tái lập: `npm run evaluate:challenge`), bảo đảm tách rời tuyệt đối theo họ sách giữa **12 họ tập phát triển (`77` dòng)** và **24 họ + 6 sách ngoài danh mục tập đánh giá (`154` dòng, `30` cụm)**, đồng thời mỗi nguồn có 14 cột thực tế bao gồm `Channel`/`Kênh bán`/`Platform`, `shopId`, `sourceOrderLineId` và `sourceCodeType`. Toàn bộ kết quả tại mục này ghi trạng thái nhãn `KNOWN_BY_CONSTRUCTION`.

### 5.6.1 Kết quả RQ1 — Ánh xạ cột và chuẩn hóa trên tập Eval (`154` dòng)

Bảng 5.3 trình bày hiệu quả ánh xạ lược đồ đầu vào và chuẩn hóa dữ liệu trên tập đánh giá `book-challenge-v1`.

| Hạng mục RQ1 | Mẫu số | Chính xác / F1 | Sửa sai ô vốn đúng | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| Ánh xạ lược đồ đầu vào (42 cột nguồn / 3 nguồn, 14 cột/nguồn) | 42 | F1 100.00% (P=100.00%, R=100.00%) | — | Bao gồm `gia_dong`, `kenh`, `sourceSystem`, `shopId`, `sourceOrderLineId`, `sourceCodeType` |
| Chuẩn hóa `orderId` | 154 | 100.00% (154/154) | 0.00% (0) | Trim + loại ký tự ẩn `\u200B` |
| Chuẩn hóa `date` (`canonicalDate`) | 154 | 100.00% (154/154) | 0.00% (0) | Slash DMY, ngày kèm giờ, chữ VN, giữ `null` với ngày `31/02/2026` |
| Chuẩn hóa `channel` | 154 | 100.00% (154/154) | 0.00% (0) | POS, Shopee, Lazada |
| Chuẩn hóa `status` | 154 | 100.00% (154/154) | 0.00% (0) | Gồm alias `Đã giao` và giữ chờ `Trả hàng/Hoàn tiền` |

### 5.6.2 Kết quả RQ2 — So sánh Baseline, Hybrid và Ablation (trước HITL)

Để bảo đảm so sánh công bằng với hướng biểu diễn vector văn bản, cấu hình `TFIDF_DEV_TUNED` được tìm kiếm lưới `110` tổ hợp ngưỡng trên riêng tập phát triển (`77` truy vấn), chọn ra cặp ngưỡng tối ưu trên tập Dev là `fuzzyHighThreshold = 95`, `fuzzyConfirmThreshold = 95` (`Dev F1 = 32,50%`, `Dev FP = 8`), sau đó khóa cứng tham số trước khi chấm điểm trên tập đánh giá (`154` truy vấn).

| Method | TP | FP | FN | TN | Precision % | Recall % | F1 % | Auto-link | Review | Unresolved | Similarity calls | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EXACT_GUARDED | 26 | 0 | 90 | 38 | 100.00 | 22.41 | 36.62 | 26 | 0 | 128 | 0 | 1.86 |
| TOKEN_TITLE_ONLY | 58 | 12 | 58 | 26 | 82.86 | 50.00 | 62.37 | 70 | 26 | 58 | 9240 | 1258.48 |
| TOKEN_GUARDED | 57 | 0 | 59 | 38 | 100.00 | 49.14 | 65.90 | 57 | 7 | 90 | 4670 | 916.02 |
| TFIDF_TITLE_ONLY | 25 | 16 | 91 | 22 | 60.98 | 21.55 | 31.85 | 41 | 55 | 58 | 9240 | 28.18 |
| HYBRID | 109 | 0 | 7 | 38 | 100.00 | 93.97 | 96.89 | 109 | 7 | 38 | 2556 | 576.72 |
| HYBRID_NO_CROSSWALK | 57 | 0 | 59 | 38 | 100.00 | 49.14 | 65.90 | 57 | 7 | 90 | 4644 | 845.84 |
| HYBRID_NO_BOOK_GUARDS | 109 | 12 | 7 | 26 | 90.08 | 93.97 | 91.98 | 121 | 27 | 6 | 4560 | 650.90 |
| HYBRID_NO_IDENTITY_REVIEW | 110 | 0 | 6 | 38 | 100.00 | 94.83 | 97.35 | 110 | 6 | 38 | 2556 | 498.39 |
| HYBRID_NO_MARGIN | 111 | 1 | 5 | 38 | 99.11 | 95.69 | 97.37 | 112 | 4 | 38 | 2556 | 521.70 |
| TFIDF_DEV_TUNED | 25 | 16 | 91 | 22 | 60.98 | 21.55 | 31.85 | 41 | 54 | 59 | 9240 | 17.62 |

### 5.6.3 Kiểm định Bootstrap phân tầng theo cụm (`1.000` lần lặp, `30` clusters)

Bảng 5.5 ước lượng khoảng tin cậy `95%` bằng phương pháp Paired Cluster Bootstrap phân tầng theo hai nhóm trong và ngoài Danh mục chuẩn.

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

### 5.6.4 Phân tích theo 12 kịch bản khó và đánh đổi an toàn Precision–Recall

Bảng 5.6 phân rã bộ chỉ số `(TP / FP / FN / Review)` trên 12 kịch bản thử thách để làm rõ từng cơ chế thành phần.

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

Từ Bảng 5.4, Bảng 5.5 và Bảng 5.6 rút ra bốn kết luận kỹ thuật cốt lõi:
1. **Vai trò tất yếu của Crosswalk theo phạm vi nguồn:** Trong 52 dòng có mã nội bộ kèm tên viết tắt trên sàn (`48` dòng `crosswalk_short_title` và `4` dòng `crosswalk_source_scoped`), mọi cấu hình thiếu Crosswalk (`EXACT_GUARDED`, `TOKEN_TITLE_ONLY`, `HYBRID_NO_CROSSWALK`) đều bỏ sót hoàn toàn 52/52 dòng. Tắt Crosswalk làm F1 sụt **-30,99 pp** (`96,89%` xuống `65,90%`, 95% CI `[28,32; 33,91] pp`).
2. **Vai trò chặn sai ấn bản của Book Guards:** Khi tắt ràng buộc đặc thù ngành sách (`HYBRID_NO_BOOK_GUARDS`), hệ thống phát sinh **12 dương tính giả (`FP = 12`)** ở các cặp Hard Negatives (`8 FP` khác số tập, `2 FP` khác kiểu bìa, `2 FP` khác ngôn ngữ) và đẩy thêm 20 dòng khác sang hàng đợi duyệt, kéo Precision xuống `90,08%` và giảm F1 `-4,91 pp` (95% CI `[1,74; 8,00] pp`). Ngược lại, `HYBRID` triệt tiêu toàn bộ 12 FP này (`FP = 0`) đồng thời cắt giảm **72,3%** số phép gọi hàm tương đồng so với baseline thuần tên (từ `9.240` xuống `2.556` lần gọi).
3. **Lý do baseline `TFIDF_DEV_TUNED` đạt hiệu năng thấp (`F1 = 31,85%`, `FP = 16`):** Thứ nhất, cấu hình này không dùng Crosswalk nên bỏ sót nhóm 52 dòng tên viết tắt. Thứ hai, các từ khóa phân biệt ấn bản như `"tập"`, `"bìa"`, `"mềm"` xuất hiện lặp lại ở hầu hết danh mục nên nhận **trọng số IDF rất thấp** so với các từ hiếm trong tên tác phẩm; hệ quả là điểm Cosine TF-IDF giữa hai tập khác nhau hoặc hai kiểu bìa khác nhau dễ dàng vượt `95%` và vượt cả biên ứng viên thứ hai, gây ra `16 FP` dù đã tối ưu ngưỡng ở mức cao nhất trên tập Dev. Điều này khẳng định rằng so khớp văn bản theo tần suất từ đơn thuần không thể thay thế cơ chế trích xuất đặc trưng cấu trúc ấn bản.
4. **Giải thích chênh lệch nhỏ giữa `HYBRID` (`F1 = 96,89%`) với `HYBRID_NO_MARGIN` (`F1 = 97,37%`) và `HYBRID_NO_IDENTITY_REVIEW` (`F1 = 97,35%`):** Theo công thức chấm điểm trước duyệt HITL, mọi dòng được giữ lại ở `NEEDS_CONFIRMATION` (`Review = 7`) đều bị tính là chưa tự động liên kết (`FN`), nên đẩy ca không chắc chắn sang con người tất yếu làm giảm nhẹ `Pre-HITL Recall`. Khi tắt kiểm tra biên $\Delta > 5$ (`HYBRID_NO_MARGIN`), hệ thống đoán tự động cả 3 ca nhập nhằng trong `ambiguous_sibling_margin`: dù tình cờ trúng 2 ca (`+2 TP`), thuật toán lập tức **ghép sai 1 ca (`FP = 1`, làm Precision giảm xuống `99,11%`)** mà không cảnh báo người dùng trên HITL (`Review = 0` với nhóm này). Tương tự, chênh lệch `-0,46 pp` của `HYBRID_NO_IDENTITY_REVIEW` (khoảng tin cậy 95% `[-1,39; 0,00] pp`) và `-0,48 pp` (`[-1,96; +0,90] pp`) đều chứa 0 và không có ý nghĩa thống kê, trong khi giữ cả hai chốt chặn giúp `HYBRID` bảo toàn nguyên tắc **không phát sinh liên kết sai tự động (`FP = 0`)** và đưa đúng 7 ca thiếu thông tin/nhập nhằng ra giao diện HITL.

### 5.6.5 Kết quả RQ3 — Sai lệch báo cáo quản trị trên tập Eval (`book-challenge-v1`)

Bảng 5.7 tổng hợp sai số trung bình tuyệt đối (MAE) trên các báo cáo quản trị trước và sau khi qua pipeline làm sạch, chuẩn hóa và kiểm soát chất lượng.

| Phép đối chiếu (so với thế giới sạch duy nhất trước lỗi) | MAE trước xử lý | MAE sau xử lý | Số nhóm |
| --- | ---: | ---: | ---: |
| Tổng hợp theo Kênh (`Bao_Cao_Kenh`) | 395.000 ₫ | 198.333,33 ₫ | 3 |
| Phân bổ theo Sản phẩm (`Bao_Cao_San_Pham`) | 626.911,76 ₫ | 61.363,64 ₫ | 33 |
| Đối soát hợp đồng trên dữ liệu quan sát (`observedContract`) | — | 0 ₫ | 3 |
| Phân bổ theo Tháng (`Bao_Cao_Thang`, tính phần chưa phân bổ) | — | 477.500 ₫ | 2 |

Giải trình toán học nguồn gốc từng khoản chênh lệch trong Bảng 5.7 cho thấy tính minh bạch kiểm toán của hệ thống:
1. **`observedContract` đạt `0 ₫` trên cả 3 nguồn:** Xác nhận toàn bộ quy tắc hợp đồng `sales-contract-v2-2026-10-26` (gồm giữ chờ cả cặp bản ghi gốc và bản sao `duplicate_import` trùng khóa dòng mạnh vào `DUPLICATE_REVIEW` với `expectedEligibleRevenue = 0`) được thực thi nhất quán 100%.
2. **Chi tiết `MAE = 198.333,33 ₫` của `Bao_Cao_Kenh`:**
   - Trên **`Shopee_challenge.xlsx`**, hệ thống loại trừ chính xác 100% các đơn `Đã hủy` (`960.000 ₫`), đưa sai số so với thế giới sạch (`6.410.000 ₫`) về **`0 ₫`**.
   - Trên **`POS_challenge.xlsx`**, chênh lệch còn **`175.000 ₫`** (`7.895.000 ₫` so với `8.070.000 ₫`) do có 2 cặp bản ghi `duplicate_import` (`85.000 ₫` và `90.000 ₫`) trùng khóa dòng mạnh nên hệ thống giữ chờ cả cặp trong `DUPLICATE_REVIEW` thay vì tự ý chọn snapshot thắng.
   - Trên **`Lazada_challenge.xlsx`**, hệ thống loại bỏ đúng `360.000 ₫` từ 4 đơn `refund_pending`. Khoản hụt **`420.000 ₫`** (`5.890.000 ₫` so với `6.310.000 ₫`) bắt nguồn từ 4 dòng bị làm hỏng dữ liệu nguồn trong kịch bản `rq3_anomaly` (2 dòng giá bằng `0 ₫` tổng `220.000 ₫`, 1 dòng số lượng thập phân `'1.5'` tổng `110.000 ₫` và 1 dòng khuyết giá `90.000 ₫`) mà hệ thống giữ nguyên trạng thái loại trừ thay vì tự bịa lại giá bán. *(Lưu ý: sai số trước xử lý của Lazada là `+50.000 ₫` do tổng `+470.000 ₫` đơn đang hoàn/lẻ số lượng tình cờ bù trừ giả tạo với `-420.000 ₫` dòng khuyết giá).* Trung bình 3 kênh: `(0 + 175.000 + 420.000) / 3 = 198.333,33 ₫`.
3. **Chi tiết `Bao_Cao_San_Pham` và `Bao_Cao_Thang`:**
   - Trên `Bao_Cao_San_Pham`, baseline trước xử lý tính trên **34 nhóm** (vì chưa chặn mã ngoài danh mục nên tạo thêm 1 nhóm sản phẩm rác `ID:OUTEXT3`, khiến MAE đạt `626.911,76 ₫`); sau xử lý, hệ thống lọc sạch mã rác (còn **33 nhóm**: `32` sách Catalog + `UNALLOCATED`) và giảm MAE gần `10,2 lần` xuống **`61.363,64 ₫`** (phần chênh lệch còn lại chủ yếu nằm ở `UNALLOCATED` từ `7` dòng chờ HITL chưa duyệt và các khoản `DUPLICATE_REVIEW` / `rq3_anomaly`).
   - Trên `Bao_Cao_Thang`, do dữ liệu nguồn thô trộn nhiều định dạng ngày không thể cắt chuỗi lập nhóm trước khi chạy RQ1 nên không đặt baseline trước chuẩn hóa ngày. Sau xử lý, có 2 dòng giao dịch hợp lệ về tiền (`90.000 ₫ × 2 = 180.000 ₫`) mang ngày bất hợp lệ `"31/02/2026"` nên được chuyển an toàn vào `CHUA_PHAN_BO` (`UNALLOCATED`) thay vì ép sang tháng 2 hay tháng 8, tạo ra `MAE = (775.000 + 180.000) / 2 = 477.500 ₫` trên 2 nhóm (`2026-08` và `UNALLOCATED`).
