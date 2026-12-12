# Chương 1 Mở đầu

Khóa luận thực hiện đề tài “Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn” (tên tiếng Anh: *Design and evaluation of a multi-source sales data integration and data quality management system*) theo Quyết định giao đề tài số 1264/QĐ-ĐHCNTT ngày 07/10/2026 của Trường Đại học Công nghệ Thông tin, Đại học Quốc gia TP.HCM, tuân thủ quy cách trình bày của Khoa Hệ thống Thông tin [1], [2] và phạm vi đề cương chi tiết đã được phê duyệt [3]. Chương này trình bày bối cảnh bài toán thực tế, lý do chọn đề tài, mục tiêu, ba câu hỏi nghiên cứu, phạm vi áp dụng và bố cục báo cáo.

## 1.1. Bài toán nghiên cứu

Hoạt động bán lẻ hiện đại diễn ra song song trên nhiều kênh như cửa hàng trực tiếp (POS) và các sàn thương mại điện tử Shopee, Lazada, TikTok Shop. Khi cần tổng hợp tình hình kinh doanh hoặc cập nhật tồn kho cuối kỳ về Danh mục sản phẩm chuẩn, người bán phải xuất tệp Excel hoặc CSV từ từng kênh rồi đối chiếu thủ công. Tuy nhiên, dữ liệu giữa các nguồn tồn tại bốn dạng khác biệt phổ biến dễ gây sai sót khi cộng gộp bằng bảng tính thông thường.

Thứ nhất là sự khác biệt về cấu trúc và tên cột. Trong bộ dữ liệu thực nghiệm ngành sách của nhóm, tệp xuất từ Shopee có tới 44 cột, TikTok Shop có 38 cột, Lazada có 34 cột, trong khi POS chỉ có 10 cột. Cùng biểu diễn thông tin ngày đặt hàng nhưng tên gọi rất khác nhau giữa các hệ thống: Shopee đặt là Thời gian đặt hàng, TikTok Shop đặt là *Created Time*, Lazada đặt là *createTime*, còn POS đặt là *Sale Date*. Ngoài ra, một số báo cáo nội bộ còn trình bày dưới dạng bảng ngang chia cột theo từng chi nhánh thay vì ghi nhận theo từng dòng giao dịch.

Thứ hai là tình trạng bất đồng nhất về định dạng và dữ liệu lỗi ngay trong cùng một tệp xuất. Cột thời gian có thể lẫn lộn giữa chuỗi tiêu chuẩn (2025-07-04 08:17:00), số tuần tự của Excel (45869.65417), chuỗi ngày tiếng Việt (ngày 7 tháng 7 năm 2025), ngày mơ hồ (07/11/2025 có thể hiểu là ngày 7 tháng 11 hoặc ngày 11 tháng 7) và cả ngày không tồn tại (2025-07-32 ở hóa đơn POS-2025-005). Bên cạnh đó, các mã đơn hàng dài 18 chữ số trên TikTok Shop dễ bị Excel chuyển sang kiểu số thực làm mất các chữ số cuối nếu không giữ nguyên định dạng chuỗi.

Thứ ba là xung đột định danh và biến thể sản phẩm đặc thù của ngành sách. Các kênh bán thường dùng mã SKU nội bộ khác nhau hoặc bị sai chữ số kiểm tra ISBN-13, chẳng hạn mã 9786042005269. Khi thiếu mã chuẩn để khớp chính xác và phải đối chiếu theo tên sách, những thay đổi nhỏ về số tập, kiểu bìa (bìa mềm hay bìa cứng), lần tái bản, ngôn ngữ hoặc quy cách đóng gói Combo nhiều cuốn làm tách cùng một nhan đề thành nhiều mặt hàng khác nhau. Chẳng hạn, *Spy x Family - Tập 1 (Bản thường)* có dòng bán lẻ mang nhãn phân loại *Variant A* và dòng bán bộ mang nhãn phân loại *Combo*, hay *Đắc Nhân Tâm (Tái bản 2025)* phải được phân biệt với ấn bản cũ hoặc bản bìa cứng khi trừ tồn kho.

Thứ tư là nhầm lẫn ngữ nghĩa tiền hàng và trạng thái hoàn, hủy đơn. Trên TikTok Shop, đơn mua *Spy x Family - Tập 1* ghi nhận tiền sản phẩm sau giảm giá (*SKU Subtotal After Discount*) là 67.500 ₫, trong khi cột tổng thanh toán (*Order Amount*) lên tới 98.175 ₫ vì đã cộng thêm phí vận chuyển và thuế. Tương tự, đơn Shopee 250712RSTKJXY (*Hoàng Tử Bé*) có cột Trạng thái đơn hàng ghi "Đã giao" nhưng cột Trạng thái Trả hàng/Hoàn tiền lại ghi "Đã hoàn tiền" với giá trị 77.280 ₫. Nếu chỉ nối bảng và cộng gộp theo trạng thái giao hàng, báo cáo doanh thu sẽ tính thừa cả tiền vận chuyển lẫn các đơn đã hoàn trả.

Từ thực tế trên, bài toán đặt ra là phải thiết kế được một quy trình khép kín chuyển đổi các bảng bán hàng không đồng nhất về một mô hình dữ liệu chuẩn thống nhất. Quy trình này cần giải thích được căn cứ của từng quyết định khớp sản phẩm và kiểm tra lỗi, đồng thời giữ nguyên dữ liệu gốc và các trường hợp chưa đủ thông tin để người dùng kiểm chứng trước khi chốt báo cáo doanh thu và tồn kho.

## 1.2. Động cơ và ý nghĩa của đề tài

Về mặt thực tiễn, việc nhập liệu và đối chiếu đa nguồn thủ công trên Excel tốn nhiều thời gian và dễ phát sinh sai sót khó nhận biết: ánh xạ nhầm tổng đơn thành đơn giá làm đội doanh thu; gộp nhầm ấn bản sách làm sai số liệu bán chạy và lệch tồn kho; hoặc tính cả đơn hoàn tiền và đơn nhập lặp khiến số liệu tài chính không khớp khi đối soát cuối tháng. Bên cạnh đó, nhiều doanh nghiệp và hộ kinh doanh sách nhỏ e ngại nguy cơ rò rỉ thông tin kinh doanh khi đưa dữ liệu doanh thu thô lên các nền tảng đám mây bên ngoài. Do đó, việc xây dựng một ứng dụng chạy hoàn toàn trên trình duyệt, minh bạch quy tắc xử lý và cho phép người dùng tự rà soát các ca nghi ngờ theo cơ chế con người tham gia trong vòng lặp (HITL) mang lại tính ứng dụng trực tiếp.

Về mặt học thuật trong ngành Hệ thống Thông tin, giá trị của khóa luận không nằm ở thao tác đọc tệp Excel thông thường mà ở việc hình thức hóa bài toán tích hợp có kiểm soát chất lượng cho miền bán lẻ sách, kết hợp nhiều tầng đối chiếu với ràng buộc đặc thù sản phẩm và đo lường định lượng hiệu quả từng thành phần qua thực nghiệm có đối chứng.

## 1.3. Mục tiêu nghiên cứu

### 1.3.1. Mục tiêu tổng quát

Khóa luận hướng đến mục tiêu thiết kế, xây dựng và đánh giá một hệ thống phần mềm chạy phía trình duyệt hỗ trợ tự động hóa quy trình tích hợp, chuẩn hóa, đối chiếu thực thể và kiểm soát chất lượng dữ liệu bán hàng từ nhiều nguồn không đồng nhất, tạo ra tập dữ liệu tích hợp có truy vết nguồn gốc rõ ràng phục vụ đối soát doanh thu bán hàng và đề xuất tồn kho.

### 1.3.2. Mục tiêu cụ thể

1. Đặc tả mô hình dữ liệu chuẩn đích và bộ quy tắc ánh xạ lược đồ từ nhiều nguồn bán hàng khác nhau (Shopee, Lazada, TikTok Shop, POS và Danh mục chuẩn), kể cả trường hợp xoay bảng ngang đa chi nhánh thành bảng chi tiết theo giao dịch, bảo đảm phân tách đúng đơn giá, tiền hàng dòng và tổng thanh toán cấp đơn hàng.
2. Xây dựng luồng chuẩn hóa 7 nhóm đối tượng dữ liệu (mã định danh, văn bản, số và tiền tệ, thời gian kèm bằng chứng độ tin cậy ngày, phân loại kênh và trạng thái, cấu trúc bảng và bảng mã UTF-8) theo nguyên tắc bảo toàn dữ liệu gốc và không tự suy đoán giá trị thiếu.
3. Thiết kế và đánh giá phương pháp đối chiếu thực thể ba tầng (khớp mã định danh chính xác, tra cứu bảng quy đổi Crosswalk theo phạm vi nguồn và so khớp tên mờ có hàng rào kiểm tra đặc thù ngành sách) kết hợp các chiến lược ghép khi thiếu Danh mục chuẩn, giao diện xác nhận HITL cho các cặp chưa chắc chắn và cơ chế xuất Crosswalk tích lũy từ các quyết định đã duyệt để tái sử dụng cho các kỳ đối soát tiếp theo.
4. Xây dựng bộ quy tắc kiểm soát chất lượng theo 6 nhóm vấn đề, phân rã theo 3 mức xử lý an toàn và Mô hình Bảng điểm chất lượng dữ liệu đầu ra 5 chiều trên thang từ 0% đến 100%, kết hợp phân loại rõ trạng thái giao dịch đủ điều kiện bán, đơn hủy hoặc hoàn và bản ghi trùng lặp nhằm bảo vệ độ tin cậy của báo cáo doanh thu theo kênh, sản phẩm, kỳ và đề xuất tồn kho sau bán.
5. Tổ chức thực nghiệm định lượng có đối chứng (thông qua thiết kế bộ dữ liệu thử thách tách rời họ sách book-challenge-v1, phiên thao tác HITL người thật và kiểm toán cài lỗi 4 sàn) để đo lường hiệu quả cải thiện chất lượng dữ liệu đầu ra và độ chính xác phân bổ doanh thu trên cả 3 câu hỏi nghiên cứu.

## 1.4. Câu hỏi nghiên cứu

Khóa luận tập trung trả lời ba câu hỏi nghiên cứu (ký hiệu RQ1, RQ2 và RQ3) liên tiếp nhau trong quy trình tích hợp:

- RQ1: Hệ thống đạt hiệu quả như thế nào trong việc ánh xạ lược đồ và chuẩn hóa dữ liệu bán hàng không đồng nhất từ nhiều nguồn?
- RQ2: Phương pháp đối chiếu thực thể nhiều tầng (có bổ sung Crosswalk, ràng buộc miền sách và HITL) có cải thiện khả năng liên kết sản phẩm so với đối chiếu mã chính xác đơn thuần và đối chiếu tên mờ đơn lẻ hay không?
- RQ3: Việc tích hợp và kiểm soát chất lượng dữ liệu theo quy tắc nghiệp vụ ảnh hưởng như thế nào đến độ tin cậy của các báo cáo doanh thu đủ điều kiện và đề xuất tồn kho?

Bảng 1.1 tóm tắt mối liên hệ giữa từng câu hỏi nghiên cứu với giải pháp kỹ thuật và thước đo đánh giá tương ứng trong khóa luận.

| Câu hỏi nghiên cứu | Vấn đề giải quyết | Giải pháp trong hệ thống | Thước đo đánh giá chính |
| :--- | :--- | :--- | :--- |
| RQ1 (Ánh xạ và Chuẩn hóa) | Tên cột mỗi sàn khác nhau; dễ nhầm cột tiền hàng với cột tồn kho; ngày, số và mã bị lỗi hoặc khác quy ước vùng. | Cơ chế phát hiện ánh xạ ưu tiên ngữ nghĩa kèm quy tắc loại trừ ngữ cảnh; chuẩn hóa 7 nhóm dữ liệu kèm bằng chứng độ tin cậy ngày tháng. | Precision, Recall, F1 ánh xạ cột; tỷ lệ giá trị chuẩn đúng và tỷ lệ sửa nhầm giá trị vốn đúng. |
| RQ2 (Đối chiếu thực thể) | Thiếu mã chung hoặc mã nội bộ khác nhau; khớp tên dễ ghép nhầm tập, bìa, lần tái bản và Combo. | Đối chiếu 3 tầng (mã chính xác, Crosswalk và so khớp tên mờ) kèm hàng rào đặc thù ngành sách, biên cạnh tranh $\Delta > 5$ và duyệt HITL. | Precision, Recall, F1 trước và sau HITL; số dương tính giả (FP); tỷ lệ ca cần duyệt; thí nghiệm cắt bỏ thành phần và kiểm định Bootstrap. |
| RQ3 (Chất lượng báo cáo) | Đơn hủy hoặc hoàn, dòng lỗi giá hoặc số lượng, ngày mơ hồ và dòng nhập lặp làm lệch doanh thu, tồn kho; khó đo chất lượng tập dữ liệu đầu ra trước và sau xử lý. | 16 luật kiểm soát 6 nhóm lỗi, Mô hình Bảng điểm chất lượng đầu ra 5 chiều (từ 0% đến 100%) kết hợp phân tách 3 mức xử lý an toàn, cô lập nhóm nghi trùng khóa giao dịch mạnh và chỉ trừ tồn trên đơn hoàn thành đã khớp chuẩn. | Điểm chất lượng đầu ra 5 chiều trước và sau xử lý; sai số tuyệt đối trung bình (MAE) doanh thu theo kênh, sản phẩm, tháng và kiểm toán cân đối báo cáo. |

## 1.5. Đối tượng và phạm vi nghiên cứu

### 1.5.1. Đối tượng dữ liệu và người dùng

Đối tượng nghiên cứu là các bảng dữ liệu đơn hàng bán lẻ đa kênh (tệp xuất Excel hoặc CSV từ Shopee, Lazada, TikTok Shop và POS), Danh mục sản phẩm chuẩn và bảng quy đổi mã phụ Crosswalk. Đối tượng sử dụng hướng đến là các cửa hàng, nhà sách vừa và nhỏ hoặc nhân viên đối soát vận hành cần tổng hợp báo cáo mà hiện phải xử lý thủ công bằng bảng tính.

Trong khóa luận, khái niệm kênh chỉ nơi phát sinh giao dịch bán hàng (Shopee, Lazada, TikTok Shop, POS), còn nguồn chỉ từng hệ thống hoặc tệp dữ liệu đầu vào cụ thể. Một kênh có thể xuất nhiều tệp báo cáo theo từng kỳ trích xuất.

### 1.5.2. Phạm vi ngành hàng và mức định danh

Kiến trúc phần mềm được thiết kế mở theo hướng cấu hình được cho nhiều ngành bán lẻ, nhưng phần ràng buộc nghiệp vụ chuyên sâu và thực nghiệm đánh giá được giới hạn trọng tâm trong ngành hàng sách.

Đơn vị định danh chuẩn trong Danh mục là mã thực thể chuẩn của từng mặt hàng. Về mặt thư mục học, hệ thống hướng tới cấp độ ấn bản hoặc biến thể bán lẻ (phân biệt theo ISBN, số tập, kiểu bìa, lần tái bản và ngôn ngữ). Tuy nhiên, mức độ xác minh thực tế phụ thuộc vào độ chi tiết của Danh mục đầu vào: nếu Danh mục chỉ mô tả ở mức tên sách chung và thiếu siêu dữ liệu ấn bản, hệ thống giữ bản ghi ở trạng thái chờ xác nhận thủ công thay vì tự gộp. Đối với Combo nhiều cuốn, nếu không được cung cấp bảng định mức thành phần (BOM) và quy tắc phân bổ giá, hệ thống giữ nguyên dòng Combo ở trạng thái độc lập để đối soát chứ không tự tách từ tên sách.

### 1.5.3. Phạm vi chức năng

Hệ thống hỗ trợ nạp tối đa 10 tệp đơn hàng cùng 1 tệp Danh mục chuẩn và Crosswalk tùy chọn; nhận diện ánh xạ cột; chuẩn hóa 7 nhóm dữ liệu; kiểm tra 6 nhóm vấn đề chất lượng kết hợp Bảng điểm chất lượng đầu ra 5 chiều và phân tách 3 mức xử lý an toàn; đối chiếu thực thể theo 4 chiến lược (áp dụng cho cả trường hợp có và không có Danh mục chuẩn); cung cấp giao diện duyệt HITL 2 cột kèm xuất biên bản phiên duyệt JSON và xuất Crosswalk tích lũy dạng CSV có kiểm tra xung đột ánh xạ một nhiều cho kỳ tiếp theo; xuất dữ liệu tích hợp CSV 41 cột kèm truy vết gốc, tệp Excel báo cáo 5 trang tính (tích hợp chỉ số chất lượng 5 chiều trong trang tính đối soát báo cáo) và tệp Excel đề xuất tồn kho 3 trang tính tính từ tồn đầu kỳ. Chức năng đề xuất tồn kho dừng ở mức trừ số lượng đã bán hợp lệ từ mốc tồn đầu kỳ trong kỳ đối soát, chưa thay thế hệ thống quản lý kho đầy đủ gồm nhập hàng, chuyển kho hay hoàn nhập kho tự động.

### 1.5.4. Phạm vi dữ liệu thực nghiệm

Do nhóm chưa thu thập được dữ liệu giao dịch thực tế từ doanh nghiệp bên ngoài trong giai đoạn thực hiện, phần đánh giá định lượng được triển khai và chốt chính thức trên ba bộ dữ liệu mô phỏng và tổng hợp có kiểm soát (chi tiết quy trình thu thập, phân tích thuộc tính từng nguồn và cấu trúc chốt trình bày tại Mục 3.2): bộ 5 tệp mô phỏng đa sàn của nhóm với 266 dòng giao dịch từ Shopee, Lazada, TikTok Shop, POS (xây dựng từ khuôn mẫu cột xuất chuẩn của Seller Center ba sàn và phần mềm POS trên 57 đầu sách thực tế tại Việt Nam kèm bộ 405 kịch bản lỗi và ngoại lệ nghiệp vụ trích xuất độc lập theo hợp đồng dữ liệu), dùng để kiểm toán ánh xạ cột thô, kiểm soát chất lượng, đo Bảng điểm DQ 5 chiều và đối soát tồn kho đề xuất cho RQ1 và RQ3; bộ dữ liệu thử nghiệm bước đầu book-pilot-v1 gồm 570 dòng phục vụ kiểm chứng bước đầu tính khả thi của pipeline cho RQ2 và RQ3; và bộ thử thách book-challenge-v1 gồm 77 dòng phát triển cùng 154 dòng đánh giá tách rời tuyệt đối 30 họ sách kèm phiên duyệt HITL người thật, làm benchmark định lượng chính trả lời đồng bộ cả RQ1, RQ2 và RQ3. Khóa luận phân tách rạch ròi kết quả trên dữ liệu mô phỏng với kết luận cho dữ liệu doanh nghiệp thực tế ngoài thị trường.

## 1.6. Phương pháp nghiên cứu

Quy trình thực hiện đề tài kết hợp bốn phương pháp chính:

1. Khảo sát lý thuyết và đặc tả kỹ thuật: Nghiên cứu hệ thống các công trình học thuật qua hai giai đoạn từ nền tảng (đối chiếu lược đồ tự động [TL1], khung chất lượng dữ liệu hướng người dùng [TL9], thực nghiệm đối chiếu thực thể FEVER [TL11], quy trình quản trị đối chiếu thực thể Magellan [TL12]) đến các nghiên cứu hiện đại từ năm 2018 đến 2025 (đánh giá ánh xạ lược đồ Valentine [TL13], tác động làm sạch dữ liệu CleanML [TL14], học sâu DeepMatcher [TL16], mô hình ngôn ngữ tiền huấn luyện Ditto [TL15] và mô hình ngôn ngữ lớn cho đối chiếu thực thể [TL17]); đồng thời đối chiếu tài liệu kỹ thuật xuất đơn hàng của các sàn, tiêu chuẩn ISO/IEC 25012 [TL18] và quy ước thư mục sách để xây dựng bộ quy tắc nghiệp vụ cùng mô hình chất lượng 5 chiều.
2. Thiết kế và xây dựng hệ thống thực nghiệm: Hiện thực hóa mô hình trên ứng dụng web React và Vite xử lý phía trình duyệt, tách rời tầng lõi xử lý bằng JavaScript thuần khỏi giao diện để vừa phục vụ người dùng trực quan vừa chạy kiểm thử tự động và kịch bản đánh giá trên môi trường Node.js.
3. Xây dựng bộ kiểm chứng đa tầng trên dữ liệu tổng hợp có đối chứng và kiểm toán cài lỗi: Thiết lập bộ quy tắc đối chiếu tách rời họ sách trên tập tổng hợp có đáp án gốc gắn trước khi chèn nhiễu, kết hợp bộ kiểm toán cài lỗi biết trước trên cấu trúc cột 4 sàn và đóng gói sẵn sổ tay gán nhãn chuẩn GT-PROTOCOL-BOOK-V2 (Phụ lục A) để phục vụ mở rộng thu thập dữ liệu doanh nghiệp thật.
4. Thực nghiệm đối chứng và kiểm định thống kê: Chạy so sánh song song giữa cấu hình đề xuất với các phương pháp cơ sở (đối chiếu mã chính xác đơn thuần, đối chiếu tên mờ đơn lẻ, TF-IDF) và các biến thể cắt bỏ từng thành phần trên cùng điều kiện dữ liệu, kết hợp kiểm định Bootstrap phân tầng theo cụm và đối sánh điểm chất lượng dữ liệu 5 chiều trước và sau xử lý.

## 1.7. Đóng góp và bố cục khóa luận

### 1.7.1. Đóng góp chính của khóa luận

Khóa luận đề xuất bộ đặc tả mô hình dữ liệu chuẩn đích, ma trận ánh xạ 4 kênh bán hàng, hệ thống 15 quy tắc nghiệp vụ và Mô hình Bảng điểm chất lượng dữ liệu đầu ra 5 chiều gắn trực tiếp khung chất lượng Wang và Strong cùng chuẩn ISO/IEC 25012 với quyết định hạch toán bán lẻ. Về mặt triển khai, đề tài thiết kế và cài đặt hoàn chỉnh hệ thống web chạy phía trình duyệt minh bạch truy vết, kết hợp đối chiếu thực thể 3 tầng có hàng rào ngữ nghĩa ngành sách, vòng lặp HITL kèm cơ chế xuất Crosswalk tích lũy cho kỳ sau và xuất báo cáo kiểm toán doanh thu, tồn kho đa chiều. Ngoài ra, nhóm xây dựng bộ dữ liệu thử thách tách rời họ sách book-challenge-v1 cùng bộ kiểm toán 4 sàn 266 dòng, qua đó đánh giá định lượng rõ đóng góp của Crosswalk, ràng buộc biến thể sách, chốt chặn an toàn và mức cải thiện chất lượng dữ liệu đầu ra trước và sau xử lý.

### 1.7.2. Bố cục báo cáo

Ngoài phần mở đầu và phụ lục, nội dung chính của khóa luận được tổ chức thành 6 chương:

- Chương 1 (Mở đầu): Trình bày bối cảnh, bài toán thực tế, mục tiêu, 3 câu hỏi nghiên cứu, phạm vi và phương pháp tiếp cận.
- Chương 2 (Cơ sở lý thuyết và nghiên cứu liên quan): Hệ thống hóa các khái niệm về tích hợp dữ liệu đa nguồn, mức chi tiết bản ghi, đối chiếu lược đồ, chất lượng dữ liệu, đối chiếu thực thể ngành sách và phân tích đối sánh 9 công trình nghiên cứu tiêu biểu từ năm 1996 đến 2025.
- Chương 3 (Phương pháp tích hợp và xây dựng Ground Truth): Trình bày quy trình thu thập dữ liệu đa nguồn, chốt ba bộ dữ liệu thực nghiệm chính thức, phân tích lựa chọn và ngữ nghĩa thuộc tính từng nguồn (các trường trích xuất và nhóm cột chủ động loại trừ), mô hình dữ liệu đích, ma trận ánh xạ 4 kênh, 7 nhóm chuẩn hóa, đối chiếu sách 3 tầng, kiểm soát chất lượng 5 chiều và giao thức xây dựng Ground Truth.
- Chương 4 (Phân tích, thiết kế và triển khai hệ thống): Trình bày phương thức phân tích thiết kế hướng đối tượng và hợp đồng dữ liệu, tám yêu cầu chức năng, năm đặc tả Use Case chi tiết, kiến trúc phân tầng, sáu sơ đồ thiết kế UML và mô hình dữ liệu logic (Use Case, Kiến trúc, Chiến lược, Biểu đồ hoạt động, Biểu đồ tuần tự HITL và Mô hình dữ liệu logic), cấu trúc dữ liệu xuất 41 cột, giao diện 6 tab và kết quả kiểm thử phần mềm tự động.
- Chương 5 (Thực nghiệm và đánh giá kết quả): Trình bày thiết lập thực nghiệm, kết quả trả lời các câu hỏi RQ1, RQ2 và RQ3 trên các bộ dữ liệu mô phỏng, phân tích cắt bỏ thành phần, kiểm định Bootstrap và phân tích sai số trung thực.
- Chương 6 (Kết luận và hướng phát triển): Tổng kết kết quả đạt được theo từng câu hỏi nghiên cứu, chỉ rõ các hạn chế còn tồn tại và kế hoạch hoàn thiện mở rộng.
