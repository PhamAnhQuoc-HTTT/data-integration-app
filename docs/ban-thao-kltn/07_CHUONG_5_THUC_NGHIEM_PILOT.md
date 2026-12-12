# Chương 5 Thực nghiệm và đánh giá kết quả

Chương này trình bày thiết kế thực nghiệm, kết quả đánh giá định lượng và phân tích sai số nhằm trả lời ba câu hỏi nghiên cứu RQ1, RQ2 và RQ3. Thực nghiệm được triển khai trên hai bộ dữ liệu tổng hợp có đáp án xác định trước khi tạo lỗi (tập pilot book-pilot-v1 từ Mục 5.1 đến Mục 5.4 và tập thử thách book-challenge-v1 tại Mục 5.6), kết hợp với bước kiểm toán đối soát trên bộ 5 tệp mô phỏng đa sàn gồm 266 dòng giao dịch tại Mục 5.5. Vì các bộ dữ liệu hiện tại vẫn là dữ liệu mô phỏng và tổng hợp có kiểm soát, các kết quả thực nghiệm cần được diễn giải đúng trong phạm vi thí nghiệm như phân tích ở Mục 5.7.

## 5.1. Dữ liệu và thiết lập thử nghiệm đầu tiên (book-pilot-v1)

Bộ dữ liệu pilot book-pilot-v1 gồm 60 sản phẩm giả lập từ 30 họ tên sách (mỗi họ gồm hai kiểu bìa) thuộc Danh mục chuẩn cùng 6 đầu sách ngoài danh mục, được sinh qua 3 nguồn POS, Shopee và Lazada với tổng cộng 570 dòng giao dịch. Đáp án thực thể và giá trị chuẩn được ghi nhận trước khi chèn nhiễu, hoàn toàn độc lập với thuật toán đối chiếu. Các mã bắt đầu bằng tiền tố SIM là mã giả lập phục vụ kiểm chứng, không phải mã ISBN thực tế ngoài thị trường.

Các họ sản phẩm được tách rời thành tập phát triển (183 dòng) và tập đánh giá (387 dòng, gồm 366 dòng có đích trong Danh mục chuẩn và 21 dòng ngoài danh mục, phân bố trên 26 cụm họ sách). Danh mục chuẩn và bảng quy đổi Crosswalk được cung cấp như cấu hình đầu vào hợp lệ, trong khi đáp án kiểm thử hoàn toàn không được lộ cho bộ đối chiếu.

Hệ thống giữ nguyên ngưỡng mặc định từ 70% đến 90% và biên cạnh tranh ($\Delta > 5$), không tinh chỉnh lại theo tập đánh giá này. Thực nghiệm được chạy tự động qua kịch bản đánh giá nghiên cứu của hệ thống và lưu kết quả đối chứng tại outputs/research-2026-10-26/research_evaluation.json cùng outputs/paper-pilot-2026-10-28/summary.md. Toàn bộ nhãn của tập này thuộc dạng bộ dữ liệu tổng hợp có đáp án xác định trước khi tạo lỗi, không phải bộ nhãn do người gán nhãn độc lập duyệt.

## 5.2. Kết quả RQ1 trên book-pilot-v1

Ba bảng nguồn trong bộ pilot có tổng cộng 27 quan hệ giữa cột nguồn và trường đích thuộc phạm vi chấm điểm; bộ ánh xạ xác định đúng 27/27 cột và không phát sinh sai sót. Tuy nhiên, đây đều là các tiêu đề cột đã nằm trong phạm vi thiết kế của pilot nên chưa chứng minh được khả năng nhận diện các tên cột hoàn toàn xa lạ ngoài thực tế.

Đối chiếu chuẩn hóa ngày trên toàn bộ 387 dòng cho 387 kết quả chính xác theo quy tắc, bao gồm việc giữ giá trị rỗng đối với các ngày không tồn tại như 31/02/2026. Tỷ lệ sửa sai trong 352 ô ngày vốn đúng ngay từ đầu bằng 0%.

## 5.3. Kết quả RQ2 trên book-pilot-v1

Các cấu hình đối chiếu được chạy độc lập trên cùng 387 truy vấn của tập đánh giá. Ở phép đo trước duyệt HITL, chỉ các liên kết do hệ thống tự động chốt mới được tính vào TP; các dòng chuyển sang hàng đợi chờ xác nhận thủ công được xem như chưa liên kết tự động. Cấu hình chỉ so khớp tên mờ có ràng buộc ngành sách (TOKEN_GUARDED) tắt hai tầng khớp mã và Crosswalk nhưng vẫn giữ hàng rào kiểm tra đặc thù ngành sách để so sánh công bằng với kiến trúc nhiều tầng kết hợp (HYBRID). Nhóm đồng thời chạy đối chiếu mở rộng gồm 9 biến thể cấu hình để đo thêm số phép so sánh chuỗi.

| Phương pháp | TP | FP | FN | TN | Precision | Recall | F1 | Cần duyệt | Phép so sánh mờ | Trung vị (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Khớp mã (EXACT_GUARDED) | 126 | 0 | 240 | 21 | 100% | 34,43% | 51,22% | 0 | 0 | 7,18 |
| Tên mờ (TOKEN_GUARDED) | 327 | 0 | 39 | 21 | 100% | 89,34% | 94,37% | 36 | 13.410 | 489,67 |
| Đa tầng (HYBRID) | 327 | 0 | 39 | 21 | 100% | 89,34% | 94,37% | 36 | 6.030 | 188,44 |

Như thể hiện trong Bảng 5.1, kiến trúc đa tầng (HYBRID) cải thiện rõ rệt so với phương pháp chỉ khớp mã chính xác (EXACT_GUARDED), tăng 43,15 điểm phần trăm F1 (từ 51,22% lên 94,37%) và tăng 54,91 điểm phần trăm Recall (từ 34,43% lên 89,34%). So với cấu hình chỉ so khớp tên mờ (TOKEN_GUARDED), tuy cùng đạt F1 = 94,37% trên tập pilot, kiến trúc đa tầng nhờ giải quyết trước các dòng có mã chuẩn hoặc mã nội bộ ở Tầng 1 và Tầng 2 đã cắt giảm 55,0% số phép tính tương đồng chuỗi (từ 13.410 xuống 6.030 lần gọi hàm so khớp, và giảm 74,0% so với 23.220 lần gọi của cấu hình bỏ ràng buộc ngành sách TOKEN_TITLE_ONLY), qua đó rút ngắn thời gian chạy trung vị từ 489,67 ms xuống còn 188,44 ms.

Tuy nhiên, phép chạy chẩn đoán 9 cấu hình trên book-pilot-v1 (lưu tại outputs/paper-pilot-2026-10-28/summary.md) cũng bộc lộ hai hạn chế của tập dữ liệu pilot:
1. Trong book-pilot-v1, các dòng sử dụng mã nội bộ qua Crosswalk vẫn giữ tên sách đầy đủ trùng khớp cao, nên khi tắt bảng quy đổi Crosswalk (HYBRID_NO_CROSSWALK), tầng so khớp mờ vẫn đạt F1 = 94,37% với 9.630 phép so sánh.
2. Bộ dữ liệu pilot thiếu các cặp sách dễ nhầm lẫn có tên gần giống nhưng khác số tập, kiểu bìa, ngôn ngữ hoặc quy cách Combo, khiến các cấu hình tắt ràng buộc đặc thù ngành sách (HYBRID_NO_BOOK_GUARDS và TOKEN_TITLE_ONLY) vẫn ghi nhận FP = 0.

Phát hiện này là cơ sở trực tiếp để nhóm thiết kế bộ thử thách book-challenge-v1 tại Mục 5.6, bổ sung đầy đủ kịch bản tên sách rút gọn kèm mã nội bộ và các cặp sách dễ nhầm lẫn nhằm phân lập chính xác đóng góp của từng tầng mà không chỉnh sửa bộ dữ liệu cũ.

Trên bộ pilot book-pilot-v1, hệ thống chỉ đánh giá ở mức tự động trước duyệt HITL nhằm tách biệt hiệu quả của thuật toán nền. Việc thử nghiệm thực tế thao tác duyệt của con người trên giao diện web và xuất biên bản phiên làm việc dạng JSON được triển khai trực tiếp trên tập đánh giá của bộ dữ liệu thử thách book-challenge-v1 tại Mục 5.6.6.

## 5.4. Kết quả RQ3 về sai lệch báo cáo trên book-pilot-v1

Để đánh giá khách quan mức độ giảm sai lệch báo cáo doanh thu, Bảng 5.2 đối chiếu đầu ra của hệ thống với ba mốc chuẩn: kiểm tra tính nhất quán thực thi quy tắc ngay trên dữ liệu đầu vào; dữ liệu chuẩn gốc trước khi chèn lỗi khi chưa loại các dòng nhập lặp; và dữ liệu chuẩn gốc sau khi đã loại bỏ các bản sao nhập trùng. Phương pháp đối chứng trước xử lý đã đọc đúng cột tiền dòng sản phẩm và nhân số lượng hợp lệ theo lược đồ pilot, nhưng chưa thực hiện các bước lọc đơn hủy, đơn hoàn trả hay dữ liệu bị lỗi.

| Phép đối chiếu theo ba nguồn | MAE trước xử lý | MAE sau xử lý | Ý nghĩa |
| --- | ---: | ---: | --- |
| Kiểm tra nhất quán quy tắc trên dữ liệu đầu vào | Không áp dụng | 0 ₫ | Xác minh hệ thống tính đúng 100% quy tắc hạch toán đã công bố trên dữ liệu đầu vào |
| So với dữ liệu chuẩn gốc (chưa loại dòng nhập lặp) | 13.620.833,33 ₫ | 2.307.333,33 ₫ | Đo tác động tổng hợp của bước lọc đơn hủy, trạng thái chờ và lỗi giá hoặc số lượng |
| So với dữ liệu chuẩn gốc (đã loại dòng nhập lặp) | 13.884.166,67 ₫ | 2.044.000 ₫ | Đo thêm sai lệch do các bản ghi nhập lặp qua nhiều lần kết xuất |

Từ Bảng 5.2, sau khi xử lý, MAE phân bổ theo sản phẩm còn 424.439,02 ₫ và MAE theo tháng còn 4.846.000 ₫ (bao gồm phần chưa phân bổ do thiếu ngày hoặc ngày lỗi). Sai số sau xử lý chưa giảm về 0 là hệ quả trực tiếp của nguyên tắc bảo thủ: khi dữ liệu nguồn bị mất giá bán, sai số lượng (1,5), lỗi ngày (31/02/2026) hoặc nghi trùng thiếu khóa mạnh, hệ thống giữ trạng thái chờ để người dùng kiểm tra thay vì tự khôi phục số liệu từ đáp án sạch. Ngoài ra, quyết định duyệt HITL chủ yếu cải thiện phân bổ doanh thu theo từng đầu sách chứ không làm đổi tổng doanh thu theo kênh vì mọi đơn hoàn thành hợp lệ đều đã được ghi nhận vào kênh tương ứng.

## 5.5. Đối soát bộ dữ liệu mô phỏng đa sàn 266 dòng và điều kiện mở rộng

Bộ dữ liệu mô phỏng 5 tệp đa sàn của nhóm gồm 57 đầu sách phổ biến trên thị trường xuất bản Việt Nam và 266 dòng giao dịch từ Shopee (100 dòng), Lazada (33 dòng), TikTok Shop (33 dòng) và POS (100 dòng). Kết quả chạy thực tế trên giao diện web ở tab Báo Cáo Học Thuật (Hình 5.1 và Hình 5.2) cung cấp các số liệu định lượng ban đầu theo đúng ba câu hỏi nghiên cứu:

![Tab Báo cáo học thuật - RQ1 và RQ2](assets/figures/ui_5_1_scientific_rq1_rq2.png)

*Hình 5.1: Số liệu thống kê thực thi RQ1 (7 nhóm chuẩn hóa) và RQ2 (so sánh đối chiếu đa tầng với khớp mã chính xác) trên bộ 5 tệp mô phỏng đa sàn 266 dòng (Nguồn: Nhóm tác giả).*

![Tab Báo cáo học thuật - RQ3 Kiểm toán doanh thu](assets/figures/ui_5_2_scientific_rq3.png)

*Hình 5.2: Khối kiểm toán quản trị và đảm bảo doanh thu thực (RQ3) giải trình chênh lệch từ 37.485.412 ₫ về 29.240.860 ₫ trên bộ dữ liệu 266 dòng (Nguồn: Nhóm tác giả).*

1. Quan sát cho RQ1 (Khối 01 trên Hình 5.1): Quy trình xử lý đã chuẩn hóa Unicode NFC và khoảng trắng cho 86 chuỗi tên sách và thương hiệu, đồng bộ 266 giá trị ngày có định dạng nguồn về chuẩn ISO 8601 (gồm 249 dòng hợp lệ xác nhận và 17 dòng mơ hồ quy ước ngày và tháng DD/MM so với MM/DD được giữ tách khỏi kỳ tháng), đồng thời quy chuẩn 84 giá trị trạng thái giao dịch về tập từ vựng thống nhất. Trên màn hình báo cáo học thuật, hệ thống ghi chú rõ đây là thống kê số lượng thao tác xử lý, chưa thay thế cho chỉ số độ chính xác đối chiếu trên tập nhãn chuẩn độc lập.
2. Quan sát cho RQ2 và lý do cần bộ thử thách mở rộng (Khối 02 trên Hình 5.1): Hệ thống liên kết tự động được 255/266 dòng (96%) hoàn toàn ở Tầng 1 khớp mã chính xác, đưa 0 dòng qua Crosswalk hoặc so khớp mờ và giữ nguyên 11 dòng Combo thiếu bảng định mức thành phần ở trạng thái chưa liên kết. Vì toàn bộ 255 dòng sách lẻ trong bộ 5 tệp mẫu này đều đã mang sẵn mã định danh khớp trực tiếp với Danh mục chuẩn, tỷ lệ liên kết của khớp mã chính xác đơn thuần và đối chiếu nhiều tầng tự động trước duyệt cùng bằng 96% (chênh lệch bằng 0 điểm phần trăm). Kết quả này phản ánh đúng thực tế trên dữ liệu còn giữ đầy đủ mã chuẩn, đồng thời cho thấy bộ 5 tệp mẫu chưa tách biệt được đóng góp của Tầng 2 (Crosswalk) và Tầng 3 (so khớp tên mờ kèm ràng buộc ngành sách). Đó chính là cơ sở thực nghiệm để nhóm thiết kế bộ thử thách book-challenge-v1 ở Mục 5.6, nơi các mã chuẩn bị ẩn hoặc thay bằng mã nội bộ sàn kết hợp các cặp sách dễ nhầm lẫn.
3. Quan sát cho RQ3 và phương trình cân đối kiểm toán doanh thu (Hình 5.2): Nếu cộng gộp toàn bộ giá trị giao dịch tính được trên các dòng hợp lệ về kiểu số và số lượng, tổng giá trị biểu kiến lên tới 37.485.412 ₫. Sau khi áp dụng 6 chiều kiểm soát chất lượng, hệ thống giữ lại đúng 29.240.860 ₫ giá trị bán đủ điều kiện và giải trình tường minh toàn bộ 8.244.552 ₫ chưa đưa vào báo cáo: gồm 6.139.112 ₫ từ 35 dòng Đã hủy hoặc Trả hàng đã bị loại bỏ và 2.105.440 ₫ từ 14 dòng chờ xác định trạng thái cuối (37.485.412 ₫ trừ 8.244.552 ₫ bằng 29.240.860 ₫; tổng cộng có 49 dòng không được cộng vào báo cáo). Do 5 tệp mẫu chưa cung cấp cặp khóa mã cửa hàng và mã dòng đơn hàng đồng bộ cho quầy POS, mục giữ chờ do lặp khóa dòng mạnh ghi nhận 0 ₫, còn khoản 245.640 ₫ ở nhóm nghi trùng khóa yếu hiện vẫn nằm trong 29.240.860 ₫ và chỉ được gắn cờ để kế toán kiểm tra thủ công. Về mặt định danh sản phẩm, 55 biến thể tên thô tương ứng với 64 thực thể trên kết quả tích hợp (gồm 53 đầu sách thuộc Danh mục chuẩn có phát sinh đơn hàng trong kỳ và 11 dòng Combo chưa liên kết được giữ riêng theo từng bản ghi nguồn để không gộp nhầm). Các con số này kiểm chứng tính nhất quán nội bộ của quy tắc phần mềm, chưa phải chỉ số đo sai lệch so với tập nhãn chuẩn độc lập.
4. Đo lường Bảng điểm chất lượng dữ liệu đầu ra 5 chiều và phân rã 3 nhóm mức xử lý: Áp dụng mô hình tại Mục 3.5.2 trên 266 dòng đa kênh, điểm chất lượng dữ liệu đầu ra tổng hợp tăng từ 59,0% (trạng thái cơ sở thô trước chuẩn hóa) lên 97,7%. Cụ thể, chiều hợp lệ miền giá trị đạt 100,0% (266/266 dòng), xác thực thời gian tăng từ 0,0% lên 93,6% (249/266 dòng hợp lệ xác nhận, 17 dòng ngày mơ hồ giữ tách khỏi kỳ tháng), nhất quán ngữ nghĩa đạt 100,0% (266/266 dòng), duy nhất giao dịch đạt 100,0% (0 dòng kẹt lặp khóa mạnh và 1 cảnh báo nghi trùng khóa yếu), và sẵn sàng phân bổ sản phẩm đạt 94,8% (27.731.460 / 29.240.860 ₫ đã gắn đúng mã sách, chỉ còn 1.509.400 ₫ của 11 dòng Combo nằm ở nhóm chưa phân bổ). Đồng thời, 608 lượt cảnh báo được phân tách gọn thành 233 lượt đã tự sửa, chỉ còn 1 lượt cần người dùng xem xét (cảnh báo nghi trùng khóa yếu trên POS) và 374 lượt đã gắn cờ tham khảo hoặc chờ đối soát. Cách phân rã này giúp người vận hành cửa hàng nhận biết ngay điểm cần tập trung kiểm tra thay vì phải đọc toàn bộ 260 dòng bị ảnh hưởng.

Nhờ kịch bản kiểm toán cài lỗi 4 sàn gồm 10/10 bài kiểm tra hợp đồng dữ liệu từ đầu đến cuối đạt yêu cầu, kết hợp với bộ đối chứng có kiểm soát book-challenge-v1 (Mục 5.6), khóa luận trả lời trọn vẹn cả ba câu hỏi nghiên cứu RQ1, RQ2 và RQ3. Riêng sổ tay gán nhãn chuẩn GT-PROTOCOL-BOOK-V2 (Phụ lục A) và bộ phiếu 266 dòng được lưu làm hạ tầng mở rộng để đo độ đồng thuận khi nhóm thu thập được nhật ký giao dịch thực tế từ doanh nghiệp.

## 5.6. Thực nghiệm đối chứng trên bộ dữ liệu thử thách (book-challenge-v1)

Nhằm khắc phục hai hạn chế chẩn đoán từ book-pilot-v1, nhóm thiết kế bộ dữ liệu đối chứng có kiểm soát book-challenge-v1, bảo đảm tách rời tuyệt đối theo họ sách giữa 12 họ tập phát triển (77 dòng) và 24 họ cùng 6 sách ngoài danh mục thuộc tập đánh giá (154 dòng, 30 cụm). Mỗi nguồn đầu vào có 14 cột thực tế bao gồm thông tin kênh bán, hệ thống nguồn, mã cửa hàng, mã dòng đơn hàng và loại mã sản phẩm. Toàn bộ đáp án của bộ dữ liệu này được xác định ngay từ khi tạo dữ liệu trước bước chèn lỗi.

### 5.6.1. Kết quả RQ1: Ánh xạ cột và chuẩn hóa trên tập đánh giá (154 dòng)

Bảng 5.3 trình bày hiệu quả ánh xạ lược đồ đầu vào và chuẩn hóa dữ liệu trên tập đánh giá của bộ dữ liệu thử thách book-challenge-v1.

| Hạng mục RQ1 | Mẫu số | Chính xác / F1 | Sửa sai ô vốn đúng | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| Ánh xạ lược đồ đầu vào (42 cột từ 3 nguồn, 14 cột mỗi nguồn) | 42 | F1 100,00% (Precision = 100,00%, Recall = 100,00%) | Không áp dụng | Bao gồm tiền dòng sản phẩm, kênh bán, hệ thống nguồn, mã cửa hàng, mã dòng đơn và loại mã sản phẩm |
| Chuẩn hóa mã đơn hàng | 154 | 100,00% (154/154) | 0,00% (0) | Cắt khoảng trắng dư và loại bỏ ký tự điều khiển ẩn |
| Chuẩn hóa ngày tháng | 154 | 100,00% (154/154) | 0,00% (0) | Định dạng ngày/tháng/năm, ngày kèm giờ, chuỗi chữ tiếng Việt; giữ rỗng với ngày 31/02/2026 |
| Chuẩn hóa tên kênh bán hàng | 154 | 100,00% (154/154) | 0,00% (0) | Thống nhất ba kênh POS, Shopee và Lazada |
| Chuẩn hóa trạng thái đơn hàng | 154 | 100,00% (154/154) | 0,00% (0) | Gồm biến thể Đã giao và tách riêng trạng thái chờ Trả hàng hoặc Hoàn tiền |

### 5.6.2. Kết quả RQ2: So sánh các cấu hình đối chứng, mô hình kết hợp và phép cắt bỏ (trước duyệt HITL)

Để bảo đảm so sánh công bằng với hướng biểu diễn vector văn bản, cấu hình TF-IDF tối ưu trên tập phát triển (TFIDF_DEV_TUNED) được tìm kiếm lưới qua 110 tổ hợp ngưỡng trên riêng 77 truy vấn của tập phát triển, chọn ra cặp ngưỡng tự ghép và ngưỡng duyệt tối ưu cùng bằng 95% (đạt F1 = 32,50% và 8 dương tính giả trên tập phát triển), sau đó khóa cứng tham số trước khi chấm điểm trên 154 truy vấn của tập đánh giá (tổng hợp tại Bảng 5.4 và trực quan hóa ở Hình 5.3).

Trong Bảng 5.4 và Hình 5.3, các cấu hình cơ sở gồm EXACT_GUARDED (chỉ khớp mã định danh chính xác có ràng buộc ngành sách), TOKEN_TITLE_ONLY (chỉ so khớp tên theo tập từ ở ngưỡng từ 70% đến 90% và tắt ràng buộc sách) và TOKEN_GUARDED (chỉ so khớp tên theo tập từ nhưng bật đầy đủ ràng buộc sách). Hai cấu hình biểu diễn vector văn bản TF-IDF gồm TFIDF_TITLE_ONLY dùng ngưỡng mặc định từ 70% đến 90% và TFIDF_DEV_TUNED khóa cặp ngưỡng duyệt 95% cùng ngưỡng tự ghép 95% từ tập phát triển. Cấu hình kết hợp ba tầng đầy đủ HYBRID (khớp mã, bảng quy đổi Crosswalk, so khớp mờ có ràng buộc sách và hai chốt chặn an toàn) được đối chiếu với bốn biến thể cắt bỏ thành phần gồm tắt Crosswalk (HYBRID_NO_CROSSWALK), tắt ràng buộc sách (HYBRID_NO_BOOK_GUARDS), bỏ kiểm tra thiếu thông tin ấn bản (HYBRID_NO_IDENTITY_REVIEW) và bỏ kiểm tra biên cạnh tranh $\Delta > 5$ (HYBRID_NO_MARGIN).

| Phương pháp | TP | FP | FN | TN | Precision (%) | Recall (%) | F1 (%) | Tự khớp | Cần duyệt | Chưa khớp | Phép so sánh | Trung vị (ms) |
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

### 5.6.3. Kiểm định Bootstrap phân tầng theo cụm (1.000 lần lặp, 30 cụm)

Bảng 5.5 ước lượng khoảng tin cậy 95% bằng phương pháp kiểm định Bootstrap ghép cặp phân tầng theo cụm trên hai nhóm trong và ngoài Danh mục chuẩn.

| Cặp so sánh | Chênh lệch F1 (điểm phần trăm) | Khoảng tin cậy 95% (điểm phần trăm) | Số cụm |
| --- | ---: | ---: | ---: |
| HYBRID so với EXACT_GUARDED | 60,27 | [58,00; 62,32] | 30 |
| HYBRID so với TOKEN_TITLE_ONLY | 34,52 | [29,98; 39,20] | 30 |
| HYBRID so với TOKEN_GUARDED | 30,99 | [28,32; 33,91] | 30 |
| HYBRID so với TFIDF_DEV_TUNED | 65,04 | [52,39; 80,86] | 30 |
| HYBRID so với HYBRID_NO_CROSSWALK | 30,99 | [28,32; 33,91] | 30 |
| HYBRID so với HYBRID_NO_BOOK_GUARDS | 4,91 | [1,74; 8,00] | 30 |
| HYBRID so với HYBRID_NO_IDENTITY_REVIEW | -0,46 | [-1,39; 0,00] | 30 |
| HYBRID so với HYBRID_NO_MARGIN | -0,48 | [-1,96; 0,90] | 30 |

### 5.6.4. Phân tích theo 12 kịch bản khó và đánh đổi an toàn giữa Precision và Recall

Bảng 5.6 phân rã bộ chỉ số (TP / FP / FN / Cần duyệt) trên 12 kịch bản thử thách để làm rõ tác động của từng cơ chế thành phần.

| Kịch bản thử thách | Số dòng | Chỉ khớp mã | Tên thuần túy | Tắt Crosswalk | Tắt ràng buộc sách | Đa tầng đầy đủ |
| --- | ---: | :---: | :---: | :---: | :---: | :---: |
| Khớp mã chuẩn sạch | 13 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 |
| Khớp mã sau chuẩn hóa định dạng | 13 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 | 13/0/0/0 |
| Mã nội bộ Crosswalk kèm tên rút gọn | 48 | 0/0/48/0 | 0/0/48/0 | 0/0/48/0 | 48/0/0/0 | 48/0/0/0 |
| Mã nội bộ Crosswalk giới hạn theo nguồn | 4 | 0/0/4/0 | 0/0/4/0 | 0/0/4/0 | 4/0/0/0 | 4/0/0/0 |
| Khớp tên mờ bị nhiễu | 24 | 0/0/24/0 | 24/0/0/0 | 24/0/0/0 | 24/0/0/0 | 24/0/0/0 |
| Khuyết thông tin kiểu bìa | 4 | 0/0/4/0 | 1/0/3/3 | 0/0/4/4 | 0/0/4/4 | 0/0/4/4 |
| Cạnh tranh sát biên ứng viên | 4 | 0/0/4/0 | 1/0/3/3 | 1/0/3/3 | 1/0/3/3 | 1/0/3/3 |
| Âm tính khó khác số tập | 8 | 0/0/0/0 | 0/8/0/0 | 0/0/0/0 | 0/8/0/0 | 0/0/0/0 |
| Âm tính khó khác kiểu bìa | 12 | 0/0/0/0 | 0/2/0/10 | 0/0/0/0 | 0/2/0/10 | 0/0/0/0 |
| Âm tính khó khác ngôn ngữ | 6 | 0/0/0/0 | 0/2/0/4 | 0/0/0/0 | 0/2/0/4 | 0/0/0/0 |
| Âm tính khó quy cách Combo | 6 | 0/0/0/0 | 0/0/0/6 | 0/0/0/0 | 0/0/0/6 | 0/0/0/0 |
| Sách ngoài danh mục | 6 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 |

Từ Bảng 5.4, Bảng 5.5, Bảng 5.6 và biểu đồ so sánh tại Hình 5.3 có thể rút ra bốn nhận xét kỹ thuật chính:
1. Vai trò thiết yếu của bảng quy đổi Crosswalk theo phạm vi nguồn: Trong 52 dòng sử dụng mã nội bộ kèm tên viết tắt trên sàn (gồm 48 dòng ở kịch bản mã nội bộ Crosswalk kèm tên rút gọn và 4 dòng ở kịch bản mã nội bộ Crosswalk giới hạn theo nguồn), mọi cấu hình thiếu bảng quy đổi (EXACT_GUARDED, TOKEN_TITLE_ONLY và HYBRID_NO_CROSSWALK) đều bỏ sót hoàn toàn 52/52 dòng. Việc tắt bảng quy đổi làm điểm F1 giảm 30,99 điểm phần trăm (từ 96,89% xuống 65,90%, khoảng tin cậy 95% từ 28,32 đến 33,91 điểm phần trăm).
2. Vai trò chặn sai ấn bản của bộ ràng buộc đặc thù ngành sách: Khi tắt ràng buộc đặc thù ngành sách (HYBRID_NO_BOOK_GUARDS), hệ thống phát sinh 12 dương tính giả (FP = 12) ở các cặp sách dễ nhầm lẫn (8 trường hợp khác số tập, 2 trường hợp khác kiểu bìa và 2 trường hợp khác ngôn ngữ) đồng thời đẩy thêm 20 dòng khác sang hàng đợi duyệt, kéo Precision xuống 90,08% và làm F1 giảm 4,91 điểm phần trăm (khoảng tin cậy 95% từ 1,74 đến 8,00 điểm phần trăm). Ngược lại, cấu hình HYBRID triệt tiêu toàn bộ 12 dương tính giả này (FP = 0) đồng thời cắt giảm 72,3% số phép gọi hàm tương đồng so với cấu hình so khớp tên thuần túy (từ 9.240 xuống còn 2.556 lần gọi).
3. Lý do cấu hình TFIDF_DEV_TUNED đạt hiệu năng thấp (F1 = 31,85%, FP = 16): Thứ nhất, cấu hình này không dùng bảng quy đổi Crosswalk nên bỏ sót nhóm 52 dòng tên viết tắt. Thứ hai, các từ khóa phân biệt ấn bản như "tập", "bìa", "mềm" xuất hiện lặp lại ở hầu hết danh mục nên nhận trọng số nghịch đảo tần suất văn bản rất thấp so với các từ hiếm trong tên tác phẩm. Hệ quả là độ tương đồng Cosine TF-IDF giữa hai tập khác nhau hoặc hai kiểu bìa khác nhau dễ dàng vượt mốc 95% và vượt cả biên ứng viên thứ hai, gây ra 16 dương tính giả ngay cả khi đã tối ưu ngưỡng ở mức cao nhất trên tập phát triển. Điều này khẳng định so khớp văn bản theo tần suất từ đơn thuần không thể thay thế cơ chế trích xuất đặc trưng cấu trúc ấn bản.
4. Giải thích chênh lệch nhỏ giữa HYBRID (F1 = 96,89%) với cấu hình bỏ kiểm tra thiếu thông tin ấn bản (HYBRID_NO_IDENTITY_REVIEW, F1 = 97,35%) và cấu hình bỏ kiểm tra biên cạnh tranh (HYBRID_NO_MARGIN, F1 = 97,37%): Theo quy ước chấm điểm trước duyệt HITL, mọi dòng được giữ lại ở hàng đợi chờ xác nhận (7 dòng) đều bị tính là chưa tự động liên kết (FN), nên việc chuyển các ca chưa chắc chắn sang con người sẽ làm giảm nhẹ Recall trước duyệt HITL. Khi tắt bước kiểm tra biên cạnh tranh ($\Delta > 5$), hệ thống đoán tự động cả 3 ca nhập nhằng trong kịch bản cạnh tranh sát biên ứng viên: dù tình cờ khớp đúng 2 ca (+2 TP), thuật toán lập tức ghép sai 1 ca (FP = 1, làm Precision giảm xuống 99,11%) mà không cảnh báo người dùng trên giao diện duyệt. Tương tự, chênh lệch -0,46 điểm phần trăm của cấu hình bỏ kiểm tra thiếu thông tin ấn bản (khoảng tin cậy 95% từ -1,39 đến 0,00 điểm phần trăm) và -0,48 điểm phần trăm của cấu hình bỏ biên cạnh tranh (từ -1,96 đến +0,90 điểm phần trăm) đều chứa giá trị 0 và không có ý nghĩa thống kê, trong khi giữ cả hai chốt chặn giúp HYBRID bảo toàn nguyên tắc không phát sinh liên kết sai tự động (FP = 0) và đưa đúng 7 ca thiếu thông tin hoặc nhập nhằng ra giao diện HITL.

### 5.6.5. Kết quả RQ3: Sai lệch báo cáo quản trị trên tập đánh giá (book-challenge-v1)

Bảng 5.7 tổng hợp sai số tuyệt đối trung bình (MAE) trên các báo cáo quản trị trước và sau khi đi qua quy trình làm sạch, chuẩn hóa và kiểm soát chất lượng.

| Phép đối chiếu (so với dữ liệu chuẩn gốc trước lỗi, đã loại bản sao nhập trùng) | MAE trước xử lý | MAE sau xử lý | Số nhóm |
| --- | ---: | ---: | ---: |
| Tổng hợp theo Kênh (Báo cáo Kênh) | 395.000 ₫ | 198.333,33 ₫ | 3 |
| Phân bổ theo Sản phẩm (Báo cáo Sản phẩm) | 626.911,76 ₫ | 61.363,64 ₫ | 33 |
| Kiểm tra nhất quán quy tắc trên dữ liệu đầu vào | Không áp dụng | 0 ₫ | 3 |
| Phân bổ theo Tháng (tính cả phần chưa phân bổ) | Không áp dụng | 477.500 ₫ | 2 |

Phân tích nguồn gốc từng khoản chênh lệch trong Bảng 5.7 cho thấy rõ cách hệ thống giải trình số liệu kiểm toán:
1. Kiểm tra nhất quán quy tắc trên dữ liệu đầu vào đạt 0 ₫ trên cả 3 nguồn: Kết quả này xác nhận toàn bộ quy tắc hạch toán (bao gồm việc giữ chờ cả cặp bản ghi gốc và bản sao nhập trùng khóa dòng mạnh vào trạng thái chờ đối soát trùng lặp với giá trị đủ điều kiện bằng 0) được thực thi nhất quán 100%.
2. Chi tiết mức MAE bằng 198.333,33 ₫ của Báo cáo theo Kênh:
   - Trên nguồn Shopee của tập thử thách, hệ thống loại trừ chính xác 100% các đơn Đã hủy (960.000 ₫), đưa sai số so với dữ liệu chuẩn gốc (6.410.000 ₫) về 0 ₫.
   - Trên nguồn POS của tập thử thách, chênh lệch còn 175.000 ₫ (7.895.000 ₫ so với 8.070.000 ₫) do có 2 cặp bản ghi nhập trùng khóa dòng mạnh (85.000 ₫ và 90.000 ₫) nên hệ thống giữ chờ cả cặp để kiểm tra thay vì tự ý chọn một bản ghi.
   - Trên nguồn Lazada của tập thử thách, hệ thống loại bỏ đúng 360.000 ₫ từ 4 đơn đang xử lý hoàn trả. Khoản chênh lệch 420.000 ₫ (5.890.000 ₫ so với 6.310.000 ₫) bắt nguồn từ 4 dòng bị làm hỏng dữ liệu nguồn trong kịch bản kiểm soát chất lượng (2 dòng giá bán bằng 0 ₫ có tổng gốc 220.000 ₫, 1 dòng số lượng thập phân 1,5 có tổng gốc 110.000 ₫ và 1 dòng khuyết giá bán 90.000 ₫) mà hệ thống giữ nguyên trạng thái loại trừ thay vì tự điền lại giá bán. *(Lưu ý: sai số trước xử lý của Lazada là +50.000 ₫ do tổng +470.000 ₫ từ đơn đang hoàn và dòng lẻ số lượng tình cờ bù trừ giả tạo với -420.000 ₫ của các dòng bị khuyết giá hoặc có giá bán bằng 0 ₫).* Trung bình trên ba kênh là (0 + 175.000 + 420.000) / 3 = 198.333,33 ₫.
3. Chi tiết Báo cáo theo Sản phẩm và Báo cáo theo Tháng:
   - Trên Báo cáo theo Sản phẩm, phương pháp cộng gộp trước xử lý tính trên 34 nhóm (vì chưa chặn mã ngoài danh mục nên tạo thêm một nhóm mã sản phẩm ngoài danh mục, khiến MAE đạt 626.911,76 ₫). Sau xử lý, hệ thống lọc sạch mã ngoài danh mục (còn 33 nhóm gồm 32 sách trong Danh mục chuẩn và nhóm chưa phân bổ), giúp giảm MAE gần 10,2 lần xuống còn 61.363,64 ₫; phần chênh lệch còn lại chủ yếu nằm ở nhóm chưa phân bổ từ 7 dòng chờ HITL chưa duyệt cùng các khoản chờ đối soát trùng lặp và lỗi giá nguồn.
   - Trên Báo cáo theo Tháng, do dữ liệu nguồn thô trộn nhiều định dạng ngày không thể cắt chuỗi lập nhóm trước khi chạy chuẩn hóa RQ1 nên không đặt mốc trước xử lý. Sau xử lý, có 2 dòng giao dịch hợp lệ về tiền (90.000 ₫ × 2 = 180.000 ₫) mang ngày bất hợp lệ 31/02/2026 nên được chuyển an toàn vào nhóm chưa phân bổ thay vì ép sang tháng 2 hay tháng 8, tạo ra MAE = (775.000 + 180.000) / 2 = 477.500 ₫ trên 2 nhóm (tháng 2026-08 và nhóm chưa phân bổ).

### 5.6.6. Kết quả thực nghiệm phiên duyệt HITL người thật (sau duyệt HITL)

Để đo tác động thực tế của vòng lặp con người trong hệ thống cho RQ2 và RQ3 sau duyệt, bộ dữ liệu tập đánh giá book-challenge-v1 (154 dòng giao dịch từ các tệp đơn hàng POS, Shopee, Lazada, cùng tệp Danh mục chuẩn 60 sản phẩm và tệp Crosswalk 78 ánh xạ) được nạp trực tiếp qua giao diện web ở gói cấu hình Tiêu Chuẩn (từ 70% đến 90%) và thực thi bằng nút Bắt đầu như thể hiện ở Hình 5.4. Ở bước nạp tệp (Hình 5.4a) và kết quả chạy tự động (Hình 5.4b), hệ thống tái lập chính xác số liệu dòng HYBRID trong Bảng 5.4: khớp tự động 109/154 dòng (71%), phát hiện 124 vấn đề chất lượng, ghi nhận 20.195.000 ₫ giá trị bán đủ điều kiện (loại trừ 960.000 ₫ đơn hủy), giữ riêng 38 dòng không liên kết và đưa đúng 7 đề xuất sang hàng đợi HITL (gồm 3 ca hai ứng viên cạnh tranh sát điểm ở POS và 4 ca khuyết thông tin kiểu bìa ở Shopee).

![Thực nghiệm bộ thử thách trên giao diện web](assets/figures/ui_5_4_challenge_upload_and_kpi.png)

*Hình 5.4: Chạy thực nghiệm tập đánh giá book-challenge-v1 (154 dòng) trực tiếp trên giao diện web ở trạng thái nạp tệp và kết quả tự động trước duyệt HITL (Nguồn: Nhóm tác giả).*

Người duyệt trực tiếp thực hiện rà soát đối chiếu 2 cột trên tab HITL và xuất biên bản phiên thao tác tại outputs/challenge-benchmark-2026-11-19/hitl-session-2026-12-01.json. Toàn bộ phiên duyệt 7 đề xuất hoàn thành trong 47,33 giây (trung bình 6,76 giây mỗi quyết định, gồm 7 thao tác chấp thuận ghép và tổng lượt cảnh báo chất lượng giảm từ 124 xuống 117). Phiên kiểm chứng lặp lại trên giao diện thu gọn lưu tại outputs/challenge-benchmark-2026-11-19/hitl-session-2026-12-02-rerun.json hoàn tất trong 20,75 giây và tái lập nguyên vẹn cả 7 quyết định chấp thuận lẫn toàn bộ chỉ số sau duyệt HITL. Bảng 5.8 tổng hợp chuyển biến các chỉ số RQ2 và RQ3 trước và sau phiên duyệt HITL.

| Chỉ số đánh giá (trên 154 truy vấn đánh giá) | Trước duyệt HITL | Sau duyệt HITL | Chênh lệch và tác động |
| --- | ---: | ---: | --- |
| Liên kết đúng (TP) / Liên kết sai (FP) | 109 / 0 | 115 / 1 | +6 TP, +1 FP |
| Bỏ sót (FN) / Âm tính đúng (TN) | 7 / 38 | 1 / 38 | -6 FN |
| Precision (RQ2) | 100,00% | 99,14% | -0,86 điểm phần trăm |
| Recall (RQ2) | 93,97% | 99,14% | +5,17 điểm phần trăm |
| Điểm F1 (RQ2) | 96,89% | 99,14% | +2,25 điểm phần trăm |
| Sai lệch nhóm chưa phân bổ (Báo cáo Sản phẩm) | 715.000 ₫ | 0 ₫ | Giảm 100,0% (-715.000 ₫) |
| MAE Báo cáo Sản phẩm (RQ3, 33 nhóm) | 61.363,64 ₫ | 23.787,88 ₫ | Giảm 61,2% (giảm 26,4 lần so với thô) |

Phân tích kết quả trong Bảng 5.8 và nhật ký phiên duyệt HITL cho thấy hai phát hiện thực nghiệm quan trọng:
1. Hiệu quả phân bổ sản phẩm với chi phí thao tác thấp: Chỉ với 47,33 giây rà soát thủ công trên giao diện 2 cột (tương ứng 4,55% số dòng phải duyệt), Recall tăng thêm 5,17 điểm phần trăm và F1 đạt 99,14%. Về mặt hạch toán theo đầu sách (RQ3), phần tiền chưa phân bổ giảm từ 715.000 ₫ xuống 0 ₫, kéo MAE của Báo cáo Sản phẩm giảm mạnh 61,2% (từ 61.363,64 ₫ xuống 23.787,88 ₫; phần sai lệch còn lại nằm ở các ca chờ đối soát trùng lặp và lỗi giá nguồn mà quy tắc bảo thủ không tự điền giá).
2. Phân tích ca duyệt nhầm duy nhất (CHL-POS-0109, FP = 1) và bài học thiết kế giao diện: Trong 3 ca có ứng viên cạnh tranh sát điểm ở kênh POS, đơn CHL-POS-0109 là bản nâng cao bị nhiễu hậu tố "cap nhat" (đơn giá gốc 95.000 ₫), khiến thuật toán tính độ tương đồng theo từ xếp bản thường mang mã 9786049001284 (giá tham chiếu 80.000 ₫, đạt 90%) lên làm ứng viên đứng đầu, sát điểm với bản nâng cao mang mã 9786049001291. Do màn hình HITL hiện tại mới hiển thị một ứng viên xếp hạng cao nhất kèm giá tham chiếu trong Danh mục chuẩn (80.000 ₫) mà chưa hiển thị song song ứng viên cạnh tranh thứ hai và đơn giá thực tế trên dòng đơn hàng (95.000 ₫), người duyệt khi thao tác nhanh (khoảng 6,8 giây mỗi ca) đã chấp thuận theo gợi ý đầu tiên (thiên lệch tự động hóa), tạo ra sai lệch cục bộ 95.000 ₫ giữa hai mã sách cùng họ. Đây là bằng chứng thực nghiệm trực tiếp dẫn tới đề xuất nâng cấp giao diện HITL hiển thị đồng thời nhiều ứng viên cạnh tranh và đối chiếu đơn giá nguồn tại Chương 6.

### 5.6.7. Đánh giá cải thiện Bảng điểm chất lượng dữ liệu 5 chiều trên cả hai tập thực nghiệm

Bảng 5.9 tổng hợp chuyển biến điểm chất lượng dữ liệu đầu ra theo mô hình 5 chiều (Mục 3.5.2) từ trạng thái cơ sở thô trước chuẩn hóa và đối chiếu sang sau khi chạy quy trình tự động và sau vòng lặp HITL trên hai tập dữ liệu chính của khóa luận.

| Chiều chất lượng dữ liệu (từ 0% đến 100%) | 266 dòng đa sàn (Cơ sở thô) | 266 dòng đa sàn (Đầu ra chuẩn) | Thử thách (Cơ sở thô) | Thử thách (Trước duyệt HITL) | Thử thách (Sau duyệt HITL) |
| :--- | ---: | ---: | ---: | ---: | ---: |
| $Q_{\text{val}}$: Hợp lệ miền giá trị | 100,0% | 100,0% | 87,7% | 98,7% | 98,7% |
| $Q_{\text{temp}}$: Xác thực thời gian | 0,0% | 93,6% | 59,1% | 87,7% | 87,7% |
| $Q_{\text{sem}}$: Nhất quán ngữ nghĩa | 0,0% | 100,0% | 28,6% | 100,0% | 100,0% |
| $Q_{\text{uniq}}$: Duy nhất giao dịch | 100,0% | 100,0% | 97,4% | 97,4% | 97,4% |
| $Q_{\text{ready}}$: Sẵn sàng phân bổ sản phẩm | 94,8% | 94,8% | 21,1% | 66,2% | 69,7% |
| $Q_{\text{overall}}$: Điểm tổng hợp 5 chiều | 59,0% | 97,7% | 58,8% | 90,0% | 90,7% |
| Ba nhóm mức xử lý (Tự sửa / Cần xem / Gắn cờ) | Không áp dụng | 233 / 1 / 374 (608) | Không áp dụng | 32 / 11 / 81 (124) | 32 / 4 / 81 (117) |

Số liệu trong Bảng 5.9 cho thấy ba kết quả kiểm soát chất lượng rõ rệt:
1. Nâng rõ rệt độ tin cậy dữ liệu đầu ra: Điểm tổng hợp 5 chiều tăng 38,7 điểm phần trăm trên bộ 266 dòng đa sàn (từ 59,0% lên 97,7%) và tăng 31,9 điểm phần trăm trên tập đánh giá book-challenge-v1 (từ 58,8% lên 90,7%).
2. Bảo tồn trung thực các ngoại lệ không được phép tự sửa: Trên tập đánh giá của book-challenge-v1, chiều sẵn sàng phân bổ sản phẩm $Q_{\text{ready}}$ đạt tối đa 69,7% sau duyệt HITL (không đạt 100%) và nhóm Cần bạn xem giữ lại đúng 4 cảnh báo (thuộc 2 cặp giao dịch nhập lặp trùng khóa dòng mạnh). Đây là biểu hiện trực tiếp của nguyên tắc bảo thủ: hệ thống không tự ý ghép 38 dòng sách ngoài danh mục hoặc xung đột ấn bản (tương ứng 6.110.000 ₫ thuộc các nhóm thử thách từ chối) và không tự xóa một bản ghi trùng khóa mạnh khi thiếu quyết định chọn bản ghi đúng từ kế toán.
3. Kiểm soát an toàn cho tính năng xuất Crosswalk tích lũy: Trong phiên duyệt 7 ca trên book-challenge-v1, vì cả 7 dòng từ nguồn POS và Shopee đều thuộc kịch bản khuyết hoàn toàn mã sản phẩm nguồn, nút xuất Crosswalk tích lũy hiển thị số lượng 0 và chủ động khóa lại thay vì tự sinh ánh xạ rỗng hoặc ánh xạ thuần theo tên, chứng minh chốt kiểm soát toàn vẹn của vòng lặp học lại (kịch bản có mã nội bộ đầy đủ khép kín từ Tầng 3 sang Tầng 2 đã được xác minh riêng trong bộ kiểm thử tự động luồng HITL).

## 5.7. Phạm vi khái quát hóa và giới hạn thực nghiệm

Các chỉ số định lượng gồm F1, Precision, Recall, sai số MAE và Bảng điểm chất lượng dữ liệu đầu ra 5 chiều từ Mục 5.1 đến Mục 5.6 được đo đạc trên hai tập dữ liệu tổng hợp có đáp án xác định trước khi tạo lỗi (book-pilot-v1 và book-challenge-v1), kết hợp cùng kịch bản kiểm toán cài lỗi biết trước trên bộ 266 dòng 4 sàn và hai phiên thao tác HITL người thật trên giao diện web (lưu tại biên bản hitl-session-2026-12-01.json và hitl-session-2026-12-02-rerun.json). Do nhóm chưa tiếp cận được nhật ký giao dịch thực tế đã ẩn danh từ doanh nghiệp bán lẻ bên ngoài trong giai đoạn thực hiện đề tài, các con số đánh giá này phản ánh hiệu quả trong phạm vi dữ liệu mô phỏng và tổng hợp có kiểm soát, chưa được suy rộng trực tiếp cho dữ liệu thị trường ngoài phạm vi thí nghiệm. Các bộ dữ liệu đối chứng cùng sổ tay gán nhãn chuẩn GT-PROTOCOL-BOOK-V2 tại Phụ lục A đóng vai trò nền tảng sẵn sàng cho bước đánh giá thực địa và đo lường độ đồng thuận khi thu thập được dữ liệu doanh nghiệp thật.
