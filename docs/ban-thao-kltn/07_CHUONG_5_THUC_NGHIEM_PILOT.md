# Chương 5 Thực nghiệm và đánh giá kết quả

Chương này trình bày thiết kế thực nghiệm, kết quả đánh giá định lượng và phân tích sai số nhằm trả lời ba câu hỏi nghiên cứu `RQ1`, `RQ2` và `RQ3`. Thực nghiệm được triển khai trên hai bộ dữ liệu tổng hợp có kiểm soát (`book-pilot-v1` tại Mục 5.1–5.4 và `book-challenge-v1` tại Mục 5.6) cùng bước kiểm toán đối soát trên bộ 5 tệp mô phỏng đa sàn (266 dòng, Mục 5.5). Vì các bộ dữ liệu hiện tại là dữ liệu mô phỏng có đối chứng, các kết quả chưa được suy rộng trực tiếp cho toàn bộ doanh nghiệp bán lẻ ngoài thị trường.

## 5.1. Dữ liệu và thiết lập thử nghiệm đầu tiên (`book-pilot-v1`)

Bộ dữ liệu pilot `book-pilot-v1` gồm 60 sản phẩm giả lập từ 30 họ tên sách (mỗi họ có hai kiểu bìa) trong Danh mục chuẩn cùng 6 sách ngoài danh mục, sinh qua 3 nguồn POS, Shopee và Lazada với tổng cộng 570 dòng. Đáp án thực thể và giá trị chuẩn được ghi nhận trước khi chèn lỗi, hoàn toàn độc lập với thuật toán đối chiếu. Các mã `SIM...` là mã giả lập phục vụ kiểm chứng, không phải mã ISBN thực tế ngoài thị trường.

Các họ sản phẩm được tách thành tập phát triển (`183` dòng) và tập đánh giá (`387` dòng, gồm `366` dòng có đích trong Danh mục chuẩn và `21` dòng ngoài danh mục, thuộc `26` cụm). Danh mục chuẩn và bảng Crosswalk được cung cấp như cấu hình đầu vào hợp lệ, còn đáp án kiểm thử không được lộ cho bộ đối chiếu.

Hệ thống giữ nguyên ngưỡng mặc định `70%–90%` và biên cạnh tranh ($\Delta > 5$), không tinh chỉnh lại theo tập đánh giá này. Lệnh tái lập thực nghiệm là `npm run evaluate:research` và `npm run paper:pilot`; kết quả được lưu tại `outputs/research-2026-10-26/research_evaluation.json` và `outputs/paper-pilot-2026-10-28/summary.md`. Toàn bộ nhãn của tập này ở trạng thái `KNOWN_BY_CONSTRUCTION` (đáp án xác định lúc sinh dữ liệu), không phải bộ nhãn do người gán nhãn độc lập duyệt.

## 5.2. Kết quả RQ1 trên `book-pilot-v1`

Ba bảng nguồn trong bộ pilot có tổng cộng 27 quan hệ cột–trường thuộc phạm vi chấm điểm; bộ ánh xạ xác định đúng 27/27 cột và không phát sinh sai sót. Tuy nhiên, đây là các tiêu đề cột đã nằm trong phạm vi thiết kế của pilot nên chưa chứng minh được khả năng nhận diện các tên cột hoàn toàn lạ ngoài thực tế.

Đối chiếu chuẩn hóa ngày trên toàn bộ 387 dòng cho 387 kết quả chính xác theo quy tắc (bao gồm việc giữ rỗng `Null` với các ngày không tồn tại như `31/02/2026`). Tỷ lệ làm hỏng trong 352 ô ngày vốn đúng ngay từ đầu bằng `0%`.

## 5.3. Kết quả RQ2 trên `book-pilot-v1`

Các cấu hình đối chiếu được chạy độc lập trên cùng 387 truy vấn của tập đánh giá. Ở phép đo trước khi người dùng duyệt (Pre-HITL), chỉ các liên kết hệ thống tự chốt mới tính vào `TP`; các dòng đưa ra hàng đợi `NEEDS_CONFIRMATION` được xem như chưa liên kết tự động. Cấu hình `Fuzzy-only` (`TOKEN_GUARDED`) tắt tầng Exact và Crosswalk nhưng vẫn giữ hàng rào kiểm tra đặc thù ngành sách để so sánh công bằng với kiến trúc nhiều tầng (`HYBRID`), đồng thời chạy bổ sung 9 cấu hình qua `npm run paper:pilot` để đo cả số phép so sánh chuỗi.

| Phương pháp | TP | FP | FN | TN | Precision | Recall | F1 | Cần duyệt | Phép so sánh Fuzzy | Trung vị (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact-only (`EXACT_GUARDED`) | 126 | 0 | 240 | 21 | 100% | 34,43% | 51,22% | 0 | 0 | 7,18 |
| Fuzzy-only (`TOKEN_GUARDED`) | 327 | 0 | 39 | 21 | 100% | 89,34% | 94,37% | 36 | 13.410 | 489,67 |
| Multi-tier (`HYBRID`) | 327 | 0 | 39 | 21 | 100% | 89,34% | 94,37% | 36 | 6.030 | 188,44 |

Như thể hiện trong Bảng 5.1, `Multi-tier` (`HYBRID`) cải thiện rõ rệt so với `Exact-only` (**+43,15 pp F1** từ `51,22%` lên `94,37%` và **+54,91 pp Recall** từ `34,43%` lên `89,34%`). So với `Fuzzy-only` (`TOKEN_GUARDED`), tuy cùng đạt `F1 = 94,37%` về độ chính xác trên tập pilot, nhưng `Multi-tier` nhờ giải quyết trước các dòng có mã chuẩn/mã nội bộ ở Tầng 1 và Tầng 2 đã **cắt giảm 55,0% số phép tính tương đồng chuỗi** (từ **13.410** xuống **6.030** lần gọi hàm so khớp, và giảm **74,0%** so với **23.220** lần gọi của cấu hình bỏ ràng buộc `TOKEN_TITLE_ONLY`), qua đó giảm thời gian chạy trung vị từ `489,67 ms` xuống `188,44 ms`.

Tuy nhiên, phép chạy chẩn đoán 9 cấu hình trên `book-pilot-v1` (`outputs/paper-pilot-2026-10-28/summary.md`) cũng phơi bày **hai hạn chế của bộ dữ liệu pilot**:
1. Trong `book-pilot-v1`, các dòng sử dụng mã nội bộ qua Crosswalk vẫn giữ tên sách đầy đủ trùng khớp cao, nên khi tắt Crosswalk (`HYBRID_NO_CROSSWALK`), tầng Fuzzy vẫn đạt `F1 = 94,37%` (`9.630` phép so sánh).
2. Bộ pilot thiếu các cặp bẫy gần tên nhưng khác tập/bìa/ngôn ngữ/Combo (Hard Negatives), khiến cấu hình tắt ràng buộc sách (`HYBRID_NO_BOOK_GUARDS` và `TOKEN_TITLE_ONLY`) vẫn có `FP = 0`.

Phát hiện này là cơ sở để nhóm thiết kế bộ thử thách `book-challenge-v1` ở Mục 5.6 có đầy đủ kịch bản tên rút gọn kèm mã nội bộ và các cặp Hard Negatives nhằm phân lập trung thực đóng góp của từng tầng mà không chỉnh sửa bộ dữ liệu cũ.

Trên bộ pilot `book-pilot-v1` chỉ đánh giá ở mức tự động trước HITL (`Pre-HITL`) nhằm tách biệt hiệu quả thuật toán nền. Việc thử nghiệm thực tế thao tác con người trên giao diện web và xuất biên bản phiên HITL (`bien-ban-phien-hitl.json`, schema `hitl-session-audit-v1`) được triển khai trực tiếp trên tập đánh giá đối chứng `book-challenge-v1` tại Mục 5.6.6.

## 5.4. Kết quả RQ3 về sai lệch báo cáo trên `book-pilot-v1`

Để đo mức độ giảm sai lệch báo cáo doanh thu một cách minh bạch, Bảng 5.2 đối chiếu đầu ra của hệ thống với ba mốc chuẩn: (1) kiểm tra tính nhất quán quy tắc trên dữ liệu đầu vào (`observedContract`); (2) dữ liệu chuẩn gốc trước khi chèn lỗi khi chưa loại dòng nhập lặp; và (3) dữ liệu chuẩn gốc sau khi đã loại bỏ các bản sao nhập trùng. Phương pháp đối chứng trước xử lý đã đọc đúng cột tiền dòng và nhân số lượng hợp lệ theo schema pilot, nhưng chưa chạy các bước lọc đơn hủy, hoàn trả hay lỗi dữ liệu.

| Phép đối chiếu theo ba nguồn | MAE trước xử lý | MAE sau xử lý | Ý nghĩa |
| --- | ---: | ---: | --- |
| Kiểm tra nhất quán quy tắc trên dữ liệu đầu vào (`observedContract`) | — | 0 ₫ | Xác minh hệ thống tính đúng 100% quy tắc hạch toán đã công bố trên dữ liệu đầu vào |
| So với dữ liệu chuẩn gốc (chưa loại dòng nhập lặp) | 13.620.833,33 ₫ | 2.307.333,33 ₫ | Đo tác động tổng hợp của bước lọc đơn hủy, trạng thái chờ và lỗi giá/số lượng |
| So với dữ liệu chuẩn gốc (đã loại dòng nhập lặp) | 13.884.166,67 ₫ | 2.044.000 ₫ | Đo thêm sai lệch do các bản ghi nhập lặp qua nhiều lần kết xuất |

Từ Bảng 5.2, sau khi xử lý, MAE phân bổ theo sản phẩm còn `424.439,02 ₫` và MAE theo tháng còn `4.846.000 ₫` (bao gồm phần chưa phân bổ do thiếu ngày hoặc ngày lỗi). Sai số sau xử lý chưa giảm về `0` là kết quả tất yếu của nguyên tắc bảo thủ: khi dữ liệu nguồn bị mất giá bán, sai số lượng (`1,5`), lỗi ngày (`31/02/2026`) hoặc nghi trùng thiếu khóa mạnh, hệ thống giữ chờ để người dùng kiểm tra chứ không tự khôi phục số liệu từ đáp án sạch. Ngoài ra, quyết định duyệt HITL chủ yếu cải thiện phân bổ theo từng đầu sách chứ không làm đổi tổng doanh thu theo kênh vì mọi đơn hoàn thành hợp lệ đều đã được ghi nhận vào kênh tương ứng.

## 5.5. Đối soát bộ dữ liệu mô phỏng đa sàn 266 dòng và điều kiện mở rộng

Bộ dữ liệu mô phỏng 5 tệp đa sàn của nhóm (`sample-data/new/`) gồm **57 đầu sách** thật trên thị trường xuất bản Việt Nam và **266 dòng giao dịch** từ Shopee (`100` dòng), Lazada (`33` dòng), TikTok Shop (`33` dòng) và POS (`100` dòng). Kết quả chạy thực tế trên giao diện web ở Tab 4 (`Báo Cáo Học Thuật [RQ1-RQ2-RQ3]`, Hình 5.1 và Hình 5.2) cung cấp bức tranh định lượng ban đầu theo đúng ba câu hỏi nghiên cứu:

![Tab Báo cáo học thuật - RQ1 và RQ2](assets/figures/ui_5_1_scientific_rq1_rq2.png)

*Hình 5.1: Số liệu thống kê thực thi RQ1 (7 nhóm chuẩn hóa) và RQ2 (so sánh Multi-tier với Exact Matching) trên bộ 5 tệp mô phỏng đa sàn 266 dòng (Nguồn: Nhóm tác giả).*

![Tab Báo cáo học thuật - RQ3 Kiểm toán doanh thu](assets/figures/ui_5_2_scientific_rq3.png)

*Hình 5.2: Khối kiểm toán quản trị và đảm bảo doanh thu thực (RQ3) giải trình chênh lệch từ 34.266.412 ₫ về 26.644.760 ₫ trên bộ dữ liệu 266 dòng (Nguồn: Nhóm tác giả).*

1. **Quan sát cho RQ1 (Khối `01` trên Hình 5.1):** Pipeline đã làm sạch `8` mã đơn hàng và `0` mã sản phẩm, chuẩn hóa Unicode NFC và khoảng trắng cho `86` chuỗi tên sách và thương hiệu, đồng bộ `255` giá trị ngày có định dạng nguồn khác với chuỗi `ISO 8601` (gồm `238` dòng `VALID_CONFIRMED` và `17` dòng `AMBIGUOUS_LOCALE`, còn lại `11` dòng ngày rỗng hoặc không tồn tại `INVALID` được giữ nguyên `null`), đồng thời quy chuẩn `173` giá trị kênh bán và trạng thái giao dịch về tập từ vựng thống nhất. Trên màn hình báo cáo học thuật, hệ thống ghi chú rõ đây là thống kê số lượng thao tác xử lý, chưa thay thế cho chỉ số độ chính xác đối chiếu trên Ground Truth độc lập.
2. **Quan sát cho RQ2 và lý do cần bộ thử thách mở rộng (Khối `02` trên Hình 5.1):** Hệ thống liên kết tự động được **`255/266` dòng (`96%`)** hoàn toàn ở **Tầng 1 (`Exact ID`)**, đưa `0` dòng qua Crosswalk hoặc Fuzzy và giữ nguyên `11` dòng Combo thiếu bảng định mức (`BOM`) ở trạng thái chưa liên kết. Vì toàn bộ `255` dòng sách lẻ trong bộ 5 tệp mẫu này đều đã mang sẵn mã định danh khớp trực tiếp với `Danh_Muc_Sach_Master.xlsx`, tỷ lệ liên kết của `Exact Matching đơn thuần` và `Multi-tier tự động trước duyệt` cùng bằng `96%` (`Delta = 0 điểm %`). Kết quả này phản ánh đúng thực tế trên dữ liệu còn giữ mã chuẩn, đồng thời cho thấy bộ 5 tệp mẫu chưa tách biệt được đóng góp của Tầng 2 (`Crosswalk`) và Tầng 3 (`Fuzzy Token-Sort + Book Guards`). Đó chính là cơ sở thực nghiệm để nhóm thiết kế bộ thử thách `book-challenge-v1` ở Mục 5.6, nơi các mã chuẩn bị ẩn hoặc thay bằng mã nội bộ sàn kết hợp các cặp sách dễ nhầm lẫn.
3. **Quan sát cho RQ3 — Phương trình cân đối kiểm toán doanh thu (Hình 5.2):** Nếu cộng gộp toàn bộ giá trị giao dịch tính được trên các dòng hợp lệ về kiểu số và số lượng (sau khi đã tách riêng các dòng `INVALID_VALUE`), tổng giá trị biểu kiến lên tới **`34.266.412 ₫`**. Sau khi áp dụng 6 chiều kiểm soát chất lượng, hệ thống giữ lại đúng **`26.644.760 ₫`** giá trị bán đủ điều kiện và giải trình tường minh toàn bộ **`7.621.652 ₫`** chưa đưa vào báo cáo: gồm **`5.711.312 ₫`** từ các đơn `Đã hủy`/`Trả hàng` đã bị loại bỏ và **`1.910.340 ₫`** thuần túy thuộc các dòng chờ xác định trạng thái cuối (`UNCONFIRMED_STATUS`: `34.266.412 - 7.621.652 = 26.644.760 ₫`; tổng cộng có `55` dòng không được cộng vào báo cáo). Do 5 tệp mẫu chưa cung cấp cặp khóa `shopId + sourceOrderLineId`, mục giữ chờ do lặp khóa dòng mạnh ghi nhận `0 ₫`, còn khoản **`245.640 ₫`** ở nhóm nghi trùng khóa yếu (`POSSIBLE_DUPLICATE`) hiện vẫn nằm trong `26.644.760 ₫` và chỉ được gắn cờ để kế toán kiểm tra thủ công. Về mặt định danh sản phẩm, `55` biến thể tên thô tương ứng **`64` thực thể** trên kết quả tích hợp (`productKey`: gồm `53` đầu sách thuộc Danh mục chuẩn có phát sinh đơn hàng trong kỳ và `11` dòng Combo chưa liên kết được giữ riêng theo từng bản ghi nguồn để không gộp nhầm). Các con số này kiểm chứng tính nhất quán nội bộ của quy tắc phần mềm, chưa phải chỉ số đo sai lệch so với Ground Truth độc lập.
4. **Đo lường Bảng điểm chất lượng dữ liệu đầu ra 5 chiều (DQ Scorecard) và phân rã 3 rổ hành động:** Áp dụng mô hình tại Mục 3.5.2 trên 266 dòng đa kênh, **Điểm chất lượng dữ liệu đầu ra tổng hợp tăng từ `57,9%` (trạng thái cơ sở thô trước chuẩn hóa) lên `96,4%`**: `Hợp lệ miền giá trị` đạt **`97,4%`** (`259/266` dòng; so với `94,4%` trước xử lý), `Xác thực thời gian` tăng từ `0,0%` lên **`89,5%`** (`238/266` dòng đạt `VALID_CONFIRMED`, 28 dòng còn lại giữ tách khỏi kỳ tháng), `Nhất quán ngữ nghĩa` đạt **`100,0%`** (`266/266` dòng), `Duy nhất giao dịch` đạt **`100,0%`** (`0` dòng kẹt lặp khóa mạnh, `1` cảnh báo nghi trùng khóa yếu) và `Sẵn sàng phân bổ SP` đạt **`95,2%`** (`25.363.060 / 26.644.760 ₫` đã gắn đúng mã sách; chỉ còn `1.281.700 ₫` của 11 dòng Combo nằm ở nhóm chưa phân bổ). Đồng thời, `645` lượt cảnh báo được phân tách gọn thành **`221` lượt Đã tự sửa**, chỉ còn **`1` lượt Cần bạn xem** (cảnh báo nghi trùng khóa yếu trên POS) và **`423` lượt Đã gắn cờ** tham khảo/chờ đối soát — giúp người vận hành SME biết ngay điểm cần tập trung kiểm tra thay vì phải đọc toàn bộ `259` dòng.

Nhờ kịch bản kiểm toán cài lỗi 4 sàn (`auditHuyData.test.jsx`, đạt `10/10` bài kiểm tra hợp đồng dữ liệu đầu–cuối) kết hợp với bộ đối chứng có kiểm soát `book-challenge-v1` (Mục 5.6), khóa luận trả lời trọn vẹn cả ba câu hỏi nghiên cứu `RQ1–RQ3`. Riêng sổ tay gán nhãn chuẩn `GT-PROTOCOL-BOOK-V2` (Phụ lục A) và bộ phiếu 266 dòng trong `outputs/paper-gt-2026-10-28/` được giữ làm hạ tầng mở rộng để đo độ đồng thuận khi nhóm thu thập được log giao dịch thực tế từ doanh nghiệp.

## 5.6 Thực nghiệm đối chứng trên bộ dữ liệu thử thách (`book-challenge-v1`)

Nhằm khắc phục hai hạn chế chẩn đoán từ `book-pilot-v1`, nhóm thiết kế bộ benchmark đối chứng có kiểm soát `book-challenge-v1` (`scripts/challengeDataset.mjs`, lệnh tái lập: `npm run evaluate:challenge`), bảo đảm tách rời tuyệt đối theo họ sách giữa **12 họ tập phát triển (`77` dòng)** và **24 họ + 6 sách ngoài danh mục tập đánh giá (`154` dòng, `30` cụm)**, đồng thời mỗi nguồn có 14 cột thực tế bao gồm `Channel`/`Kênh bán`/`Platform`, `shopId`, `sourceOrderLineId` và `sourceCodeType`. Toàn bộ kết quả tại mục này ghi trạng thái nhãn `KNOWN_BY_CONSTRUCTION`.

### 5.6.1 Kết quả RQ1 — Ánh xạ cột và chuẩn hóa trên tập Eval (`154` dòng)

Bảng 5.3 trình bày hiệu quả ánh xạ lược đồ đầu vào và chuẩn hóa dữ liệu trên tập đánh giá `book-challenge-v1`.

| Hạng mục RQ1 | Mẫu số | Chính xác / F1 | Sửa sai ô vốn đúng | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| Ánh xạ lược đồ đầu vào (42 cột nguồn / 3 nguồn, 14 cột/nguồn) | 42 | F1 100,00% (P = 100,00%, R = 100,00%) | — | Bao gồm `gia_dong`, `kenh`, `sourceSystem`, `shopId`, `sourceOrderLineId`, `sourceCodeType` |
| Chuẩn hóa `orderId` | 154 | 100,00% (154/154) | 0,00% (0) | Trim + loại ký tự ẩn `\u200B` |
| Chuẩn hóa `date` (`canonicalDate`) | 154 | 100,00% (154/154) | 0,00% (0) | Slash DMY, ngày kèm giờ, chữ VN, giữ `null` với ngày `31/02/2026` |
| Chuẩn hóa `channel` | 154 | 100,00% (154/154) | 0,00% (0) | POS, Shopee, Lazada |
| Chuẩn hóa `status` | 154 | 100,00% (154/154) | 0,00% (0) | Gồm alias `Đã giao` và giữ chờ `Trả hàng/Hoàn tiền` |

### 5.6.2 Kết quả RQ2 — So sánh Baseline, Hybrid và Ablation (trước HITL)

Để bảo đảm so sánh công bằng với hướng biểu diễn vector văn bản, cấu hình `TFIDF_DEV_TUNED` được tìm kiếm lưới `110` tổ hợp ngưỡng trên riêng tập phát triển (`77` truy vấn), chọn ra cặp ngưỡng tối ưu trên tập Dev là `fuzzyHighThreshold = 95`, `fuzzyConfirmThreshold = 95` (`Dev F1 = 32,50%`, `Dev FP = 8`), sau đó khóa cứng tham số trước khi chấm điểm trên tập đánh giá (`154` truy vấn, tổng hợp tại Bảng 5.4 và trực quan hóa ở Hình 5.3).

| Method | TP | FP | FN | TN | Precision % | Recall % | F1 % | Auto-link | Review | Unresolved | Similarity calls | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EXACT_GUARDED | 26 | 0 | 90 | 38 | 100,00 | 22,41 | 36,62 | 26 | 0 | 128 | 0 | 1,86 |
| TOKEN_TITLE_ONLY | 58 | 12 | 58 | 26 | 82,86 | 50,00 | 62,37 | 70 | 26 | 58 | 9.240 | 1.258,48 |
| TOKEN_GUARDED | 57 | 0 | 59 | 38 | 100,00 | 49,14 | 65,90 | 57 | 7 | 90 | 4.670 | 916,02 |
| TFIDF_TITLE_ONLY | 25 | 16 | 91 | 22 | 60,98 | 21,55 | 31,85 | 41 | 55 | 58 | 9.240 | 28,18 |
| HYBRID | 109 | 0 | 7 | 38 | 100,00 | 93,97 | 96,89 | 109 | 7 | 38 | 2.556 | 576,72 |
| HYBRID_NO_CROSSWALK | 57 | 0 | 59 | 38 | 100,00 | 49,14 | 65,90 | 57 | 7 | 90 | 4.644 | 845,84 |
| HYBRID_NO_BOOK_GUARDS | 109 | 12 | 7 | 26 | 90,08 | 93,97 | 91,98 | 121 | 27 | 6 | 4.560 | 650,90 |
| HYBRID_NO_IDENTITY_REVIEW | 110 | 0 | 6 | 38 | 100,00 | 94,83 | 97,35 | 110 | 6 | 38 | 2.556 | 498,39 |
| HYBRID_NO_MARGIN | 111 | 1 | 5 | 38 | 99,11 | 95,69 | 97,37 | 112 | 4 | 38 | 2.556 | 521,70 |
| TFIDF_DEV_TUNED | 25 | 16 | 91 | 22 | 60,98 | 21,55 | 31,85 | 41 | 54 | 59 | 9.240 | 17,62 |

### 5.6.3 Kiểm định Bootstrap phân tầng theo cụm (`1.000` lần lặp, `30` cụm)

Bảng 5.5 ước lượng khoảng tin cậy `95%` bằng phương pháp Paired Cluster Bootstrap phân tầng theo hai nhóm trong và ngoài Danh mục chuẩn.

| Cặp so sánh | Chênh lệch điểm F1 | Khoảng tin cậy 95% | Số cụm |
| --- | ---: | ---: | ---: |
| HYBRID vs EXACT_GUARDED | 60,27 pp | [58,00; 62,32] pp | 30 |
| HYBRID vs TOKEN_TITLE_ONLY | 34,52 pp | [29,98; 39,20] pp | 30 |
| HYBRID vs TOKEN_GUARDED | 30,99 pp | [28,32; 33,91] pp | 30 |
| HYBRID vs TFIDF_DEV_TUNED | 65,04 pp | [52,39; 80,86] pp | 30 |
| HYBRID vs HYBRID_NO_CROSSWALK | 30,99 pp | [28,32; 33,91] pp | 30 |
| HYBRID vs HYBRID_NO_BOOK_GUARDS | 4,91 pp | [1,74; 8,00] pp | 30 |
| HYBRID vs HYBRID_NO_IDENTITY_REVIEW | -0,46 pp | [-1,39; 0,00] pp | 30 |
| HYBRID vs HYBRID_NO_MARGIN | -0,48 pp | [-1,96; 0,90] pp | 30 |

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

Từ Bảng 5.4, Bảng 5.5, Bảng 5.6 và biểu đồ so sánh tại Hình 5.3 rút ra bốn kết luận kỹ thuật cốt lõi:
1. **Vai trò tất yếu của Crosswalk theo phạm vi nguồn:** Trong 52 dòng có mã nội bộ kèm tên viết tắt trên sàn (`48` dòng `crosswalk_short_title` và `4` dòng `crosswalk_source_scoped`), mọi cấu hình thiếu Crosswalk (`EXACT_GUARDED`, `TOKEN_TITLE_ONLY`, `HYBRID_NO_CROSSWALK`) đều bỏ sót hoàn toàn 52/52 dòng. Tắt Crosswalk làm F1 sụt **-30,99 pp** (`96,89%` xuống `65,90%`, 95% CI `[28,32; 33,91] pp`).
2. **Vai trò chặn sai ấn bản của Book Guards:** Khi tắt ràng buộc đặc thù ngành sách (`HYBRID_NO_BOOK_GUARDS`), hệ thống phát sinh **12 dương tính giả (`FP = 12`)** ở các cặp Hard Negatives (`8 FP` khác số tập, `2 FP` khác kiểu bìa, `2 FP` khác ngôn ngữ) và đẩy thêm 20 dòng khác sang hàng đợi duyệt, kéo Precision xuống `90,08%` và giảm F1 `-4,91 pp` (95% CI `[1,74; 8,00] pp`). Ngược lại, `HYBRID` triệt tiêu toàn bộ 12 FP này (`FP = 0`) đồng thời cắt giảm **72,3%** số phép gọi hàm tương đồng so với baseline thuần tên (từ `9.240` xuống `2.556` lần gọi).
3. **Lý do baseline `TFIDF_DEV_TUNED` đạt hiệu năng thấp (`F1 = 31,85%`, `FP = 16`):** Thứ nhất, cấu hình này không dùng Crosswalk nên bỏ sót nhóm 52 dòng tên viết tắt. Thứ hai, các từ khóa phân biệt ấn bản như `"tập"`, `"bìa"`, `"mềm"` xuất hiện lặp lại ở hầu hết danh mục nên nhận **trọng số IDF rất thấp** so với các từ hiếm trong tên tác phẩm; hệ quả là điểm Cosine TF-IDF giữa hai tập khác nhau hoặc hai kiểu bìa khác nhau dễ dàng vượt `95%` và vượt cả biên ứng viên thứ hai, gây ra `16 FP` dù đã tối ưu ngưỡng ở mức cao nhất trên tập Dev. Điều này khẳng định rằng so khớp văn bản theo tần suất từ đơn thuần không thể thay thế cơ chế trích xuất đặc trưng cấu trúc ấn bản.
4. **Giải thích chênh lệch nhỏ giữa `HYBRID` (`F1 = 96,89%`) với `HYBRID_NO_MARGIN` (`F1 = 97,37%`) và `HYBRID_NO_IDENTITY_REVIEW` (`F1 = 97,35%`):** Theo công thức chấm điểm trước duyệt HITL, mọi dòng được giữ lại ở `NEEDS_CONFIRMATION` (`Review = 7`) đều bị tính là chưa tự động liên kết (`FN`), nên đẩy ca không chắc chắn sang con người tất yếu làm giảm nhẹ `Pre-HITL Recall`. Khi tắt kiểm tra biên $\Delta > 5$ (`HYBRID_NO_MARGIN`), hệ thống đoán tự động cả 3 ca nhập nhằng trong `ambiguous_sibling_margin`: dù tình cờ trúng 2 ca (`+2 TP`), thuật toán lập tức **ghép sai 1 ca (`FP = 1`, làm Precision giảm xuống `99,11%`)** mà không cảnh báo người dùng trên HITL (`Review = 0` với nhóm này). Tương tự, chênh lệch `-0,46 pp` của `HYBRID_NO_IDENTITY_REVIEW` (khoảng tin cậy 95% `[-1,39; 0,00] pp`) và `-0,48 pp` (`[-1,96; +0,90] pp`) đều chứa 0 và không có ý nghĩa thống kê, trong khi giữ cả hai chốt chặn giúp `HYBRID` bảo toàn nguyên tắc **không phát sinh liên kết sai tự động (`FP = 0`)** và đưa đúng 7 ca thiếu thông tin/nhập nhằng ra giao diện HITL.

### 5.6.5 Kết quả RQ3 — Sai lệch báo cáo quản trị trên tập Eval (`book-challenge-v1`)

Bảng 5.7 tổng hợp sai số trung bình tuyệt đối (MAE) trên các báo cáo quản trị trước và sau khi qua quy trình làm sạch, chuẩn hóa và kiểm soát chất lượng.

| Phép đối chiếu (so với dữ liệu chuẩn gốc trước lỗi, đã loại bản sao nhập trùng) | MAE trước xử lý | MAE sau xử lý | Số nhóm |
| --- | ---: | ---: | ---: |
| Tổng hợp theo Kênh (`Bao_Cao_Kenh`) | 395.000 ₫ | 198.333,33 ₫ | 3 |
| Phân bổ theo Sản phẩm (`Bao_Cao_San_Pham`) | 626.911,76 ₫ | 61.363,64 ₫ | 33 |
| Kiểm tra nhất quán quy tắc trên dữ liệu đầu vào (`observedContract`) | — | 0 ₫ | 3 |
| Phân bổ theo Tháng (`Bao_Cao_Thang`, tính cả phần chưa phân bổ) | — | 477.500 ₫ | 2 |

Phân tích nguồn gốc từng khoản chênh lệch trong Bảng 5.7 cho thấy tính minh bạch kiểm toán của hệ thống:
1. **`observedContract` đạt `0 ₫` trên cả 3 nguồn:** Xác nhận toàn bộ quy tắc hạch toán (bao gồm việc giữ chờ cả cặp bản ghi gốc và bản sao `duplicate_import` trùng khóa dòng mạnh vào `DUPLICATE_REVIEW` với giá trị đủ điều kiện bằng `0`) được thực thi nhất quán `100%`.
2. **Chi tiết `MAE = 198.333,33 ₫` của `Bao_Cao_Kenh`:**
   - Trên **`Shopee_challenge.xlsx`**, hệ thống loại trừ chính xác `100%` các đơn `Đã hủy` (`960.000 ₫`), đưa sai số so với dữ liệu chuẩn gốc (`6.410.000 ₫`) về **`0 ₫`**.
   - Trên **`POS_challenge.xlsx`**, chênh lệch còn **`175.000 ₫`** (`7.895.000 ₫` so với `8.070.000 ₫`) do có 2 cặp bản ghi `duplicate_import` (`85.000 ₫` và `90.000 ₫`) trùng khóa dòng mạnh nên hệ thống giữ chờ cả cặp trong `DUPLICATE_REVIEW` thay vì tự ý chọn bản ghi thắng.
   - Trên **`Lazada_challenge.xlsx`**, hệ thống loại bỏ đúng `360.000 ₫` từ 4 đơn `refund_pending`. Khoản chênh lệch **`420.000 ₫`** (`5.890.000 ₫` so với `6.310.000 ₫`) bắt nguồn từ 4 dòng bị làm hỏng dữ liệu nguồn trong kịch bản `rq3_anomaly` (2 dòng giá bằng `0 ₫` tổng `220.000 ₫`, 1 dòng số lượng thập phân `'1.5'` tổng `110.000 ₫` và 1 dòng khuyết giá `90.000 ₫`) mà hệ thống giữ nguyên trạng thái loại trừ thay vì tự điền lại giá bán. *(Lưu ý: sai số trước xử lý của Lazada là `+50.000 ₫` do tổng `+470.000 ₫` đơn đang hoàn/lẻ số lượng tình cờ bù trừ giả tạo với `-420.000 ₫` dòng khuyết giá).* Trung bình 3 kênh: `(0 + 175.000 + 420.000) / 3 = 198.333,33 ₫`.
3. **Chi tiết `Bao_Cao_San_Pham` và `Bao_Cao_Thang`:**
   - Trên `Bao_Cao_San_Pham`, phương pháp cộng gộp trước xử lý tính trên **34 nhóm** (vì chưa chặn mã ngoài danh mục nên tạo thêm 1 nhóm sản phẩm rác `ID:OUTEXT3`, khiến MAE đạt `626.911,76 ₫`); sau xử lý, hệ thống lọc sạch mã rác (còn **33 nhóm**: `32` sách Catalog + `UNALLOCATED`) và giảm MAE gần `10,2 lần` xuống **`61.363,64 ₫`** (phần chênh lệch còn lại chủ yếu nằm ở `UNALLOCATED` từ `7` dòng chờ HITL chưa duyệt và các khoản `DUPLICATE_REVIEW` / `rq3_anomaly`).
   - Trên `Bao_Cao_Thang`, do dữ liệu nguồn thô trộn nhiều định dạng ngày không thể cắt chuỗi lập nhóm trước khi chạy RQ1 nên không đặt baseline trước chuẩn hóa ngày. Sau xử lý, có 2 dòng giao dịch hợp lệ về tiền (`90.000 ₫ × 2 = 180.000 ₫`) mang ngày bất hợp lệ `"31/02/2026"` nên được chuyển an toàn vào `CHUA_PHAN_BO` (`UNALLOCATED`) thay vì ép sang tháng 2 hay tháng 8, tạo ra `MAE = (775.000 + 180.000) / 2 = 477.500 ₫` trên 2 nhóm (`2026-08` và `UNALLOCATED`).

### 5.6.6 Kết quả thực nghiệm phiên duyệt HITL người thật (Post-HITL)

Để đo tác động thực tế của vòng lặp con người trong hệ thống (`RQ2` và `RQ3` sau duyệt), bộ dữ liệu tập đánh giá `book-challenge-v1` (`154` dòng từ `POS_challenge.xlsx`, `Shopee_challenge.xlsx`, `Lazada_challenge.xlsx`, cùng `Catalog_challenge.xlsx` 60 sản phẩm và `Crosswalk_challenge.xlsx` 78 ánh xạ) được nạp trực tiếp qua giao diện web ở chế độ gói `Tiêu Chuẩn` (`70%–90%`) và thực thi bằng nút `Bắt đầu` như thể hiện ở Hình 5.4. Ở bước nạp tệp (Hình 5.4a) và kết quả chạy tự động (Hình 5.4b), hệ thống tái lập chính xác số liệu dòng `HYBRID` trong Bảng 5.4: khớp tự động `109/154` dòng (`71%`), phát hiện `124` vấn đề chất lượng, ghi nhận `20.195.000 ₫` giá trị bán đủ điều kiện (loại trừ `960.000 ₫` đơn hủy), giữ riêng `38` dòng không liên kết và đưa đúng **`7` đề xuất** sang hàng đợi HITL (gồm 3 ca `AMBIGUOUS_CANDIDATES` ở POS và 4 ca `INCOMPLETE_IDENTITY` khuyết kiểu bìa ở Shopee).

![Thực nghiệm bộ thử thách trên giao diện web](assets/figures/ui_5_4_challenge_upload_and_kpi.png)

*Hình 5.4: Chạy thực nghiệm tập đánh giá `book-challenge-v1` (`154` dòng) trực tiếp trên giao diện web ở trạng thái nạp tệp và kết quả tự động trước duyệt HITL (Nguồn: Nhóm tác giả).*

Người duyệt trực tiếp thực hiện rà soát 2 cột trên Tab HITL và xuất biên bản phiên thao tác tại `outputs/challenge-benchmark-2026-11-19/hitl-session-2026-12-01.json` (schema `hitl-session-audit-v1`). Toàn bộ phiên duyệt `7` đề xuất hoàn thành trong **`47,33 giây`** (trung bình **`6,76 giây/quyết định`**, gồm 7 thao tác chấp thuận `ACCEPT` và tổng cảnh báo chất lượng giảm từ `124` xuống `117`; phiên kiểm chứng lặp lại trên giao diện thu gọn tại `outputs/challenge-benchmark-2026-11-19/hitl-session-2026-12-02-rerun.json` hoàn tất trong `20,75 giây` và tái lập nguyên vẹn cùng `7` quyết định `ACCEPT` cùng bộ chỉ số Post-HITL). Bảng 5.8 tổng hợp chuyển biến các chỉ số RQ2 và RQ3 trước và sau phiên HITL.

| Chỉ số đánh giá (trên 154 truy vấn Eval) | Trước HITL (`Pre-HITL`) | Sau HITL (`Post-HITL`) | Chênh lệch / Tác động |
| --- | ---: | ---: | --- |
| Liên kết đúng (`TP`) / Liên kết sai (`FP`) | `109` / `0` | `115` / `1` | `+6 TP`, `+1 FP` |
| Bỏ sót (`FN`) / Âm tính đúng (`TN`) | `7` / `38` | `1` / `38` | `-6 FN` |
| `Precision` (RQ2) | `100,00%` | `99,14%` | `-0,86 pp` |
| `Recall` (RQ2) | `93,97%` | `99,14%` | `+5,17 pp` |
| `F1-Score` (RQ2) | `96,89%` | `99,14%` | `+2,25 pp` |
| Sai lệch nhóm `UNALLOCATED` (`Bao_Cao_San_Pham`) | `715.000 ₫` | `0 ₫` | Giảm `100,0%` (`-715.000 ₫`) |
| **MAE `Bao_Cao_San_Pham` (RQ3, 33 nhóm)** | **`61.363,64 ₫`** | **`23.787,88 ₫`** | **Giảm `61,2%`** (tổng giảm `26,4×` so với thô) |

Phân tích kết quả trong Bảng 5.8 và nhật ký phiên HITL cho thấy hai phát hiện thực nghiệm quan trọng:
1. **Hiệu quả phân bổ sản phẩm với chi phí thao tác thấp:** Chỉ với `47,33 giây` rà soát thủ công trên giao diện 2 cột (`4,55%` số dòng phải duyệt), `Recall` tăng **`+5,17 pp`** và `F1` đạt **`99,14%`**. Về mặt kế toán sản phẩm (`RQ3`), phần tiền chưa phân bổ (`UNALLOCATED`) giảm từ `715.000 ₫` xuống **`0 ₫`**, kéo MAE của `Bao_Cao_San_Pham` giảm mạnh **`61,2%`** (từ `61.363,64 ₫` xuống **`23.787,88 ₫`**; phần sai lệch còn lại nằm ở các ca `DUPLICATE_REVIEW` và `rq3_anomaly` mà quy tắc bảo thủ không tự điền giá).
2. **Phân tích ca duyệt nhầm duy nhất (`CHL-POS-0109`, `FP = 1`) và bài học thiết kế giao diện:** Trong 3 ca `AMBIGUOUS_CANDIDATES` ở POS, đơn `CHL-POS-0109` là bản *nâng cao* bị nhiễu hậu tố `"cap nhat"` (giá gốc `95.000 ₫`) nên `tokenSortRatio` xếp bản thường `9786049001284` (`80.000 ₫`, đạt `90%`) lên ứng viên đầu tiên sát điểm với bản nâng cao `9786049001291`. Do màn hình HITL hiện tại mới hiển thị **một ứng viên đứng đầu (`Top-1`)** kèm giá tham chiếu của Catalog (`80.000 ₫`) mà chưa hiển thị song song **ứng viên cạnh tranh thứ hai (`Runner-up`)** và **đơn giá thực tế trên dòng đơn hàng (`95.000 ₫`)**, người duyệt khi thao tác nhanh (`~6,8 giây/ca`) đã chấp thuận gợi ý Top-1 (*automation bias*), tạo ra sai lệch cục bộ `95.000 ₫` giữa hai mã sách anh em. Đây là bằng chứng thực nghiệm rõ nét dẫn tới đề xuất nâng cấp giao diện HITL hiển thị đa ứng viên cạnh tranh và đối chiếu đơn giá nguồn tại Chương 6.

### 5.6.7 Đánh giá cải thiện Bảng điểm chất lượng dữ liệu 5 chiều (DQ Scorecard) trên cả hai tập thực nghiệm

Bảng 5.9 tổng hợp chuyển biến điểm chất lượng dữ liệu đầu ra theo mô hình 5 chiều (Mục 3.5.2) từ trạng thái cơ sở thô trước chuẩn hóa/đối chiếu sang sau khi chạy Pipeline tự động và sau vòng lặp HITL trên hai tập dữ liệu chính của khóa luận.

| Chiều chất lượng dữ liệu (`0–100%`) | 266 dòng đa sàn (Cơ sở thô) | 266 dòng đa sàn (Đầu ra chuẩn) | Challenge Eval (Cơ sở thô) | Challenge Eval (Pre-HITL) | Challenge Eval (Post-HITL) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `Q_val` — Hợp lệ miền giá trị | 94,4% | **97,4%** | 87,7% | **98,7%** | **98,7%** |
| `Q_temp` — Xác thực thời gian (`VALID_CONFIRMED`) | 0,0% | **89,5%** | 59,1% | **87,7%** | **87,7%** |
| `Q_sem` — Nhất quán ngữ nghĩa | 0,0% | **100,0%** | 28,6% | **100,0%** | **100,0%** |
| `Q_uniq` — Duy nhất giao dịch | 100,0% | **100,0%** | 97,4% | **97,4%** | **97,4%** |
| `Q_ready` — Sẵn sàng phân bổ SP (theo ₫) | 95,2% | **95,2%** | 21,1% | **66,2%** | **69,7%** |
| **Điểm tổng hợp 5 chiều (`Q_overall`)** | **57,9%** | **96,4%** | **58,8%** | **90,0%** | **90,7%** |
| **3 rổ cảnh báo (`Tự sửa / Cần xem / Gắn cờ`)** | — | **`221 / 1 / 423`** *(645)* | — | **`32 / 11 / 81`** *(124)* | **`32 / 4 / 81`** *(117)* |

Kết quả trong Bảng 5.9 khẳng định ba đóng góp kiểm soát chất lượng đo được một cách khách quan:
1. **Nâng rõ rệt độ tin cậy dữ liệu đầu ra:** Điểm tổng hợp 5 chiều tăng **`+38,5 điểm %`** trên bộ 266 dòng đa sàn (`57,9% → 96,4%`) và **`+31,9 điểm %`** trên tập đánh giá `book-challenge-v1` (`58,8% → 90,7%`).
2. **Bảo tồn trung thực các ngoại lệ không được phép tự sửa:** Trên `book-challenge-v1`, $Q_{\text{ready}}$ đạt tối đa `69,7%` sau HITL (không đạt `100%`) và rổ `Cần bạn xem` giữ lại đúng `4` cảnh báo (`4` dòng thuộc 2 cặp lặp khóa `duplicate_import`) là biểu hiện trực tiếp của nguyên tắc bảo thủ: hệ thống không tự ý ghép `38` dòng sách ngoài danh mục/xung đột ấn bản (`6.110.000 ₫` trong `hard_negative_*` & `outside_catalog`) và không tự xóa một bản ghi trùng khóa mạnh khi thiếu quyết định chọn snapshot của kế toán.
3. **An toàn cho nút `Xuất Crosswalk tích lũy`:** Trong phiên duyệt 7 ca trên `book-challenge-v1`, vì cả 7 dòng `POS_challenge.xlsx` và `Shopee_challenge.xlsx` đều là kịch bản khuyết hoàn toàn mã nguồn (`sourceCode = null`), nút `Xuất Crosswalk tích lũy (0)` chủ động khóa lại thay vì tự sinh ánh xạ rỗng hoặc ánh xạ bằng tên, chứng minh chốt kiểm soát toàn vẹn của vòng lặp học lại (`hitlFlow.test.jsx` kiểm chứng riêng kịch bản có `internal_code` khép kín từ Tầng 3 sang Tầng 2).
