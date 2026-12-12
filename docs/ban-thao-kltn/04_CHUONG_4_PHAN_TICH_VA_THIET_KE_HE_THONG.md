# Chương 4 Phân tích, thiết kế và triển khai hệ thống

Chương này trình bày phương thức phân tích và thiết kế phần mềm, hồ sơ yêu cầu hệ thống (tám nhóm yêu cầu chức năng từ FR1 đến FR8, năm đặc tả Use Case chi tiết từ UC-01 đến UC-05 và bốn yêu cầu phi chức năng), kiến trúc phân tầng, sáu sơ đồ thiết kế UML và mô hình dữ liệu logic, cấu trúc dữ liệu xuất 41 cột kèm các bảng báo cáo và tồn kho, giao diện người dùng thực tế và kết quả kiểm thử phần mềm tự động. Lưu ý rằng các số liệu kiểm thử đơn vị tại Mục 4.6 xác minh tính đúng đắn của cài đặt phần mềm, không thay thế cho kết quả đánh giá độ chính xác trên Ground Truth tại Chương 5.

## 4.1 Phân tích yêu cầu và phương thức thiết kế hệ thống

### 4.1.1 Phương thức phân tích và thiết kế hệ thống

Hệ thống được phân tích và thiết kế theo phương pháp kết hợp ba trụ cột nhằm bảo đảm đồng thời tính chặt chẽ về mặt công nghệ phần mềm và độ an toàn hạch toán dữ liệu bán lẻ:

1. Phân tích yêu cầu và mô hình hóa hướng đối tượng theo chuẩn UML: Toàn bộ tương tác nghiệp vụ của chuyên viên đối soát được mô hình hóa từ biểu đồ Use Case tổng quát sang đặc tả kịch bản chi tiết từng ca sử dụng (tiền điều kiện, hậu điều kiện, luồng chính, luồng thay thế và xử lý ngoại lệ); hành vi xử lý nội bộ được biểu diễn qua biểu đồ hoạt động đầu cuối (nhấn mạnh các nút rẽ nhánh quyết định theo hợp đồng dữ liệu), biểu đồ lớp cho mẫu thiết kế chiến lược đối chiếu và biểu đồ tuần tự mô tả cơ chế hai pha của vòng lặp HITL.
2. Kiến trúc phân tầng thuần trình duyệt tách rời lõi xử lý khỏi giao diện: Tầng lõi nghiệp vụ được tổ chức thành các module JavaScript thuần không phụ thuộc vào khung giao diện React, cho phép dùng chung một bộ mã nguồn duy nhất cho cả ứng dụng web chạy trực tiếp tại máy người dùng lẫn hệ thống kiểm thử tự động và kịch bản đánh giá thực nghiệm trên Node.js.
3. Thiết kế hướng hợp đồng dữ liệu và mô hình dữ liệu logic: Mọi phép biến đổi dữ liệu đều xuất phát từ đặc tả hợp đồng dữ liệu sales-contract-v2-2026-10-26 và mô hình dữ liệu logic bảo toàn truy vết nguồn gốc, tách bạch giữa dữ liệu đầu vào, bản ghi tích hợp 41 cột, nhật ký vấn đề chất lượng 6 nhóm theo 3 mức an toàn, Bảng điểm chất lượng đầu ra 5 chiều và các bản kết xuất báo cáo.

### 4.1.2 Yêu cầu chức năng

Dựa trên mục tiêu đề cương và bộ quy tắc nghiệp vụ ở Chương 3, hệ thống được phân rã thành tám nhóm chức năng chính từ FR1 đến FR8:

1. FR1 (Tiếp nhận đa tệp nguồn, danh mục và bảng Crosswalk): Hỗ trợ tải lên đồng thời tối đa 10 tệp đơn hàng (.xlsx, .xls, .csv mã hóa UTF-8), một tệp danh mục chuẩn và tùy chọn một tệp bảng quy đổi Crosswalk (gồm các cột mã nội bộ, mã chuẩn và tên nguồn). Hệ thống từ chối trùng tên tệp trong cùng lần nạp và kiểm tra tính nhất quán giữa cột dữ liệu với tham số cấu hình.
2. FR2 (Nhận diện cột tự động và chuẩn hóa bảy nhóm giá trị): Tự động chạy bộ nhận diện cột cho từng bảng, ưu tiên các từ khóa ngữ nghĩa tường minh trước bộ quy tắc chung để ánh xạ sang lược đồ đích, đồng thời nhận diện cột phân phối chi nhánh ở bảng ngang. Chuẩn hóa văn bản NFC, mã sản phẩm và mã đơn, số học, ngày tháng theo căn cứ định dạng, kênh bán, trạng thái giao dịch và thương hiệu hoặc nhà xuất bản.
3. FR3 (Đối chiếu thực thể đa chiến lược theo cấu trúc ngành sách): Khi có Danh mục chuẩn, chạy đối chiếu ba tầng gồm Tầng 1 (khớp mã chính xác có xét phạm vi loại mã nguồn), Tầng 2 (tra Crosswalk theo phạm vi nguồn) và Tầng 3 (so khớp mờ theo từ sắp xếp theo bảng chữ cái kèm hàng rào kiểm tra đặc thù ngành sách và biên điểm so với ứng viên thứ hai $\Delta = S_{(1)} - S_{(2)} > 5$ với ngưỡng biên $\delta = 5$ điểm nguyên). Khi không có Danh mục, hỗ trợ ba cơ chế lựa chọn trong hộp thoại cấu hình nâng cao: lấy một tệp nguồn làm chuẩn tạm thời, gom cụm đại diện và ghép cặp tham lam theo điểm.
4. FR4 (Kiểm soát chất lượng 6 nhóm xung đột, Bảng điểm 5 chiều và đối soát trùng lặp): Thực thi 16 quy tắc kiểm tra kết hợp với 6 kiểm tra hợp đồng dữ liệu, phân bổ theo 6 nhóm vấn đề và 3 mức xử lý an toàn (Đã tự sửa, Cần bạn xem, Đã gắn cờ), kết hợp phát hiện bản ghi trùng khóa mạnh hay nghi trùng khóa yếu và mô hình Bảng điểm chất lượng đầu ra 5 chiều đo lường $Q_{\text{val}}, Q_{\text{temp}}, Q_{\text{sem}}, Q_{\text{uniq}}, Q_{\text{ready}}$ trên thang từ 0% đến 100%.
5. FR5 (Xác nhận có con người trong vòng lặp HITL và tích lũy Crosswalk): Hiển thị tách biệt nhóm có ứng viên chờ duyệt với nhóm chưa liên kết (gồm các trường hợp xung đột biến thể sách). Cho phép chấp thuận, từ chối hoặc đổi quyết định, đồng thời cập nhật đồng bộ các chỉ số tổng hợp, biểu đồ, cảnh báo, Bảng điểm chất lượng 5 chiều và dữ liệu xuất; hỗ trợ xuất biên bản phiên duyệt JSON và xuất các cặp mã nội bộ đã chấp thuận hợp lệ thành tệp Crosswalk tích lũy để tái sử dụng cho kỳ sau.
6. FR6 (Tổng hợp báo cáo quản trị đủ điều kiện): Phân loại từng dòng theo điều kiện hạch toán (đủ điều kiện bán, đơn hủy hoàn, chờ xác nhận trạng thái, giữ chờ trùng khóa dòng, giá trị không hợp lệ, chưa rõ kiểu dữ liệu), xây dựng báo cáo đầy đủ theo Kênh, Sản phẩm và Tháng (chỉ tính những dòng có ngày hợp lệ đủ căn cứ), tách riêng phần tiền chưa phân bổ.
7. FR7 (Đề xuất đối soát tồn kho sau bán từ tồn đầu kỳ): Khi sử dụng Danh mục riêng có cột tồn đầu kỳ được người dùng xác nhận trên màn hình Tồn kho master, đối chiếu số lượng giảm chỉ trên đơn hoàn thành đã liên kết hợp lệ và giữ chờ các dòng chưa đủ căn cứ.
8. FR8 (Xuất dữ liệu truy vết và hồ sơ chất lượng đầy đủ): Xuất CSV 41 cột (UTF-8 BOM, chống lỗi tự động thực thi công thức CSV khi mở bằng bảng tính), xuất Excel (.xlsx) gồm 5 trang tính (trang dữ liệu chi tiết Ket_Qua_Tich_Hop và 4 trang báo cáo đối soát kèm 7 dòng chỉ số DQ 5 chiều trong Doi_Soat_Bao_Cao), tệp Excel tồn kho 3 trang tính, xuất biên bản phiên HITL dạng JSON (bien-ban-phien-hitl.json) và xuất tệp Crosswalk tích lũy (crosswalk-tich-luy-hitl.csv).

```mermaid
flowchart LR
    User(["Người dùng / Chuyên viên đối soát"])
    UC1(["FR1: Nạp tối đa 10 tệp đơn hàng, Danh mục và Crosswalk"])
    UC2(["FR2: Xem/chỉnh ánh xạ cột & gói cấu hình ngưỡng"])
    UC3(["FR3, FR4: Chạy Pipeline tích hợp & kiểm soát chất lượng"])
    UC4(["FR5: Duyệt HITL (Chấp thuận / Từ chối / Đổi quyết định)"])
    UC5(["FR6 đến FR8: Xem báo cáo RQ1, RQ2, RQ3, đối soát tồn kho & xuất CSV/Excel"])

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
```

*Hình 4.1: Biểu đồ Use Case tổng quát mô tả các chức năng tương tác chính của hệ thống (Nguồn: Nhóm tác giả).*

### 4.1.3 Đặc tả chi tiết các Use Case chính

Từ biểu đồ tổng quát ở Hình 4.1, Bảng 4.1 tóm tắt phạm vi năm Use Case chính của hệ thống trước khi đi vào đặc tả từng kịch bản chi tiết trong các bảng từ Bảng 4.2 đến Bảng 4.6.

| Mã UC | Tên Use Case | Tiền điều kiện và tác nhân | Luồng sự kiện chính | Kết quả sau thực hiện và ngoại lệ |
| :--- | :--- | :--- | :--- | :--- |
| UC-01 | Nạp tệp đa nguồn và nhận diện ánh xạ cột | Người dùng mở màn hình Tải dữ liệu. | Kéo thả hoặc chọn tối đa 10 tệp đơn hàng (.xlsx, .xls, .csv), 1 tệp Danh mục chuẩn và Crosswalk (tùy chọn); chạy nhận diện ánh xạ cột và xoay bảng ngang nếu có. | Lưu cấu trúc bảng kèm bảng xem trước ánh xạ; từ chối nếu tệp sai định dạng hoặc trùng tên tệp. |
| UC-02 | Cấu hình gói ngưỡng nghiệp vụ và chiến lược đối chiếu | Đã nạp ít nhất 1 tệp đơn hàng. | Chọn gói cấu hình (Tiêu chuẩn từ 70% đến 90%, Nghiêm ngặt từ 85% đến 95%, Tự động hóa cao từ 55% đến 80%), ngưỡng lệch giá và chiến lược khi thiếu Danh mục (nguồn chuẩn tạm, ghép hai phía hoặc gom cụm). | Lưu cấu hình mới vào trạng thái chạy; báo lỗi nếu ngưỡng ngoài miền hợp lệ (từ 40% đến 90% cho ngưỡng duyệt, từ 75% đến 99% cho ngưỡng tự ghép, từ 10% đến 60% cho lệch giá) hoặc ngưỡng duyệt vượt ngưỡng tự động. |
| UC-03 | Thực thi quy trình tích hợp và kiểm soát chất lượng | Hợp lệ cấu hình và tệp dữ liệu khác rỗng. | Chạy tuần tự chuẩn hóa 7 nhóm, đối chiếu 3 tầng hoặc chiến lược thay thế, quét 16 luật chất lượng cùng 6 kiểm tra hợp đồng, và tính doanh thu đủ điều kiện. | Chuyển sang màn hình 6 tab kết quả; giữ nguyên kết quả hợp lệ cũ qua cơ chế cô lập lỗi nếu gặp sự cố xử lý. |
| UC-04 | Duyệt đối chiếu thực thể HITL và tích lũy Crosswalk | Có dòng chờ duyệt kèm ứng viên đề xuất. | Xem so sánh 2 cột (dữ liệu nguồn với ứng viên đề xuất kèm lý do giữ chờ), bấm "Chấp thuận ghép" hoặc "Từ chối ghép"; bấm xuất biên bản JSON hoặc xuất Crosswalk tích lũy (CSV) cho các ca có đủ mã nội bộ. | Cập nhật đồng bộ trạng thái khớp, KPI, Bảng điểm DQ 5 chiều, báo cáo phân bổ sản phẩm và tồn kho mà không đổi tổng doanh thu kênh; chỉ xuất cặp Crosswalk hợp lệ, không mâu thuẫn. |
| UC-05 | Đối soát tồn kho đề xuất và kết xuất báo cáo | Đã thực thi UC-03 thành công. | Chọn xuất CSV 41 cột (UTF-8 BOM), Excel 5 trang tính kinh doanh (gồm 7 dòng điểm chất lượng DQ 5 chiều) hoặc chọn cột tồn đầu kỳ ở tab Tồn kho master để xuất Excel tồn kho 3 trang tính. | Trình duyệt tải tệp trực tiếp về máy cá nhân, không gửi dữ liệu ra máy chủ ngoài. |

Bảng 4.2 đặc tả chi tiết kịch bản tương tác, luồng thay thế và các ngoại lệ kiểm soát của Use Case UC-01.

| Thuộc tính đặc tả | Nội dung chi tiết |
| :--- | :--- |
| Mã và tên Use Case | UC-01: Nạp tệp đa nguồn và nhận diện ánh xạ cột |
| Tác nhân và sự kiện kích hoạt | Chuyên viên đối soát thao tác kéo thả hoặc chọn tệp từ vùng Tải tệp đơn hàng, Danh mục chuẩn hoặc Crosswalk. |
| Tiền điều kiện | Ứng dụng đã khởi tạo tại màn hình tải dữ liệu; chưa vượt quá giới hạn phiên đọc đồng thời. |
| Hậu điều kiện | Danh sách tệp nguồn, bảng ánh xạ cột tự động, nhãn kênh bán suy đoán và dữ liệu thô được lưu trong bộ nhớ trình duyệt; nút "Bắt đầu" được mở khóa khi có ít nhất 1 tệp đơn hàng hợp lệ. |
| Luồng sự kiện chính | 1. Người dùng chọn từ 1 đến 10 tệp đơn hàng (.xlsx, .xls hoặc .csv UTF-8).<br>2. Hệ thống phân tích cấu trúc bảng tính, tách hàng tiêu đề và giữ nguyên chỉ số dòng gốc thực tế.<br>3. Bộ nhận diện cột thực thi 2 lượt ưu tiên ngữ nghĩa để ánh xạ cột thô sang trường đích chuẩn và phát hiện cột chi nhánh nếu là bảng ngang.<br>4. Hệ thống suy đoán tên kênh bán mặc định theo tên tệp và hiển thị thẻ xem trước "Xem ánh xạ cột".<br>5. Người dùng nạp thêm tệp Danh mục chuẩn (tùy chọn) và bảng Crosswalk (tùy chọn), đối chiếu lại các cặp cột đã nhận diện và chỉnh sửa tên kênh nếu cần. |
| Luồng thay thế | A1: Nếu không nạp Danh mục chuẩn, hệ thống tự động kích hoạt vùng chọn 1 trong 3 chiến lược đối chiếu không có danh mục và thông báo chế độ tương ứng.<br>A2: Nếu tệp đơn hàng ở định dạng bảng ngang đa chi nhánh, hệ thống ghi nhận danh sách cột chi nhánh để xoay dọc ở bước xử lý.<br>A3: Nếu người dùng xóa bớt tệp đang làm nguồn chuẩn tạm, hệ thống tự cập nhật lại chỉ số nguồn chuẩn về mục đầu tiên. |
| Ngoại lệ và xử lý an toàn | E1: Tệp sai phần mở rộng hoặc lỗi giải mã UTF-8 bị từ chối và hiển thị thông báo rõ tên tệp.<br>E2: Tệp trùng tên trong cùng phiên nạp bị bỏ qua kèm cảnh báo.<br>E3: Khi nạp quá 10 tệp đơn hàng, các tệp thứ 11 trở đi không được đưa vào hàng đợi để bảo vệ hiệu năng trình duyệt.<br>E4: Tệp đang đọc dở thì chặn thao tác nạp chồng tiếp cho tới khi đọc xong. |

Bảng 4.3 đặc tả chi tiết kịch bản tương tác và ràng buộc hợp lệ tham số của Use Case UC-02.

| Thuộc tính đặc tả | Nội dung chi tiết |
| :--- | :--- |
| Mã và tên Use Case | UC-02: Cấu hình gói ngưỡng nghiệp vụ và chiến lược đối chiếu |
| Tác nhân và sự kiện kích hoạt | Chuyên viên đối soát mở hộp thoại "Gói cấu hình" từ màn hình khởi tạo hoặc bấm nút "Cấu hình" tại thanh kết quả. |
| Tiền điều kiện | Hệ thống đang ở màn hình tải dữ liệu hoặc đang hiển thị kết quả của một lần chạy hợp lệ trước đó. |
| Hậu điều kiện | Bộ tham số ngưỡng (ngưỡng cần duyệt, ngưỡng tự ghép, ngưỡng lệch giá) và chiến lược đối chiếu được cập nhật hợp lệ; nếu cấu hình lại từ màn hình kết quả thì kích hoạt tính toán lại toàn bộ pipeline. |
| Luồng sự kiện chính | 1. Người dùng chọn nhanh 1 trong 3 gói dựng sẵn (Tiêu Chuẩn 70% đến 90% và lệch giá 30%; Nghiêm Ngặt 85% đến 95% và lệch giá 15%; Tự Động Hóa Cao 55% đến 80% và lệch giá 50%).<br>2. Hệ thống điền giá trị tương ứng vào ba thanh trượt Tùy chỉnh chi tiết.<br>3. Người dùng điều chỉnh tinh ngưỡng theo yêu cầu kiểm toán của kỳ báo cáo.<br>4. Hệ thống kiểm tra hợp lệ tham số và lưu vào cấu hình đang hoạt động hoặc chạy lại pipeline khi bấm "Áp dụng và chạy lại". |
| Luồng thay thế | A1: Khi không có Danh mục chuẩn, người dùng chọn 1 trong 3 cơ chế ghép đa nguồn (Ghép cặp tự động giữa các tệp, Gom nhóm sản phẩm giống nhau hoặc Chọn một tệp đơn hàng làm chuẩn kèm tệp nguồn chuẩn).<br>A2: Khi đã nạp Danh mục chuẩn, hệ thống làm mờ 3 nút chọn thay thế và khóa vào chế độ đối chiếu theo Danh mục chuẩn. |
| Ngoại lệ và xử lý an toàn | E1: Ngưỡng ngoài miền hợp lệ (từ 40% đến 90% cho ngưỡng cần duyệt, từ 75% đến 99% cho ngưỡng tự động ghép, từ 10% đến 60% cho lệch giá) hoặc ngưỡng cần duyệt lớn hơn ngưỡng tự động ghép bị chặn lưu và báo lỗi trực tiếp.<br>E2: Nếu đã nạp Crosswalk mà lại chọn chiến lược không hỗ trợ Crosswalk (ghép cặp hoặc gom cụm khi thiếu Danh mục), hệ thống yêu cầu đổi chiến lược hoặc gỡ Crosswalk trước khi chạy. |

Bảng 4.4 đặc tả chi tiết kịch bản thực thi tuần tự trong lõi xử lý của Use Case UC-03.

| Thuộc tính đặc tả | Nội dung chi tiết |
| :--- | :--- |
| Mã và tên Use Case | UC-03: Thực thi quy trình tích hợp và kiểm soát chất lượng |
| Tác nhân và sự kiện kích hoạt | Chuyên viên đối soát bấm nút "Bắt đầu" tại màn hình Tải dữ liệu hoặc bấm "Áp dụng và chạy lại" trong hộp thoại cấu hình. |
| Tiền điều kiện | Đã có ít nhất 1 tệp đơn hàng hợp lệ; cấu hình tham số không có lỗi ràng buộc; bảng Danh mục (nếu nạp) đã được phân tích cột. |
| Hậu điều kiện | Toàn bộ bản ghi được chuẩn hóa, đối chiếu, gán cảnh báo, chấm Bảng điểm chất lượng 5 chiều, tính KPI và tổng hợp báo cáo; giao diện chuyển sang màn hình 6 tab kết quả. |
| Luồng sự kiện chính | 1. Tầng lõi đọc dữ liệu thô, xoay dọc bảng ngang (nếu có) và chuẩn hóa 7 nhóm dữ liệu kèm đánh giá căn cứ ngày.<br>2. Kiểm tra nghi trùng lặp theo bộ 4 khóa mạnh và tổ hợp khóa yếu.<br>3. Thực thi chiến lược đối chiếu thực thể đã chọn qua StrategyRegistry (khi có Danh mục chuẩn sẽ chạy tuần tự 3 tầng kèm hàng rào ngành sách và biên cạnh tranh).<br>4. Quét 16 quy tắc chất lượng theo 6 nhóm vấn đề và 3 mức an toàn (Đã tự sửa, Cần bạn xem, Đã gắn cờ).<br>5. Tính Bảng điểm chất lượng đầu ra 5 chiều trước và sau xử lý, phân loại hạch toán doanh thu và tổng hợp các báo cáo theo kênh, sản phẩm, tháng. |
| Luồng thay thế | A1: Nếu không nạp Danh mục chuẩn, bước đối chiếu chuyển sang thực thi chiến lược tổng hợp hoặc ghép cặp giữa các tệp đơn hàng thay vì đối chiếu 3 tầng theo Danh mục gốc.<br>A2: Nếu phát hiện dữ liệu bảng ngang đa chi nhánh, các dòng sinh ra được giữ cờ tham khảo riêng, không tự cộng vào doanh thu bán lẻ. |
| Ngoại lệ và xử lý an toàn | E1: Nếu dữ liệu nguồn gây lỗi ngoại lệ trong quá trình chạy pipeline, thành phần cô lập lỗi giữ nguyên trạng thái kết quả hợp lệ trước đó và hiển thị thông báo khôi phục an toàn.<br>E2: Bảng đơn hàng rỗng hoặc cấu hình không khớp bị chặn ngay từ đầu trước khi xóa trạng thái cũ. |

Bảng 4.5 đặc tả chi tiết luồng rà soát HITL hai cột và vòng lặp tích lũy Crosswalk của Use Case UC-04.

| Thuộc tính đặc tả | Nội dung chi tiết |
| :--- | :--- |
| Mã và tên Use Case | UC-04: Duyệt đối chiếu thực thể HITL và tích lũy Crosswalk |
| Tác nhân và sự kiện kích hoạt | Chuyên viên đối soát mở Tab HITL sau khi chạy UC-03, xem xét các đề xuất chờ xác nhận và bấm quyết định hoặc nút xuất hồ sơ HITL. |
| Tiền điều kiện | Phiên tích hợp đã hoàn tất và tồn tại danh sách dòng chờ duyệt hoặc dòng đã duyệt trong tab HITL. |
| Hậu điều kiện | Mọi quyết định chấp thuận, từ chối hoặc đổi quyết định được cập nhật tức thì vào trạng thái khớp, Bảng điểm DQ 5 chiều, báo cáo phân bổ sản phẩm và đề xuất tồn kho; biên bản JSON hoặc Crosswalk CSV hợp lệ được tải về máy. |
| Luồng sự kiện chính | 1. Giao diện tách riêng danh sách đề xuất chờ duyệt ở trên (hiển thị 2 cột so sánh bản ghi nguồn và ứng viên Danh mục kèm mức tương đồng và cảnh báo biên điểm) với danh sách dòng chưa liên kết (như Combo không có BOM) ở dưới.<br>2. Chuyên viên đối chiếu ấn bản và bấm "Chấp thuận ghép" hoặc "Từ chối ghép" cho từng ca.<br>3. Hệ thống gọi lại pha kết xuất để cập nhật đồng bộ nhãn khớp, làm giàu thông tin từ Danh mục cho ca chấp thuận và tái tính Bảng điểm DQ 5 chiều mà không thay đổi tổng doanh thu kênh.<br>4. Chuyên viên bấm "Xuất biên bản phiên HITL (JSON)" để lưu dấu vết kiểm toán thời gian và quyết định.<br>5. Chuyên viên bấm "Xuất Crosswalk tích lũy" để trích xuất các cặp mã nội bộ đã duyệt sang mã chuẩn dùng cho kỳ đối soát tiếp theo. |
| Luồng thay thế | A1: Người dùng có thể bấm nút chuyển đổi để đảo ngược quyết định đã duyệt trước đó trong cùng phiên làm việc.<br>A2: Khi người dùng chọn "Đổi file" lúc đang có quyết định HITL hoặc kết quả chạy, hộp thoại xác nhận xuất hiện để chống mất dữ liệu do bấm nhầm (có thể hủy bằng Escape). |
| Ngoại lệ và xử lý an toàn | E1: Khi chưa có dòng nào được duyệt (0 dòng đã duyệt), hai nút xuất biên bản JSON và xuất Crosswalk tích lũy tự động bị khóa.<br>E2: Khi xuất Crosswalk tích lũy, các cặp có mã nội bộ trùng với mã chuẩn, mã đích không có trong Danh mục, hoặc ánh xạ mâu thuẫn một-nhiều trong cùng nguồn hoặc với ánh xạ chung đều bị loại bỏ và đếm số xung đột để ngăn nhiễm bẩn kỳ sau. |

Bảng 4.6 đặc tả chi tiết cơ chế kiểm soát xuất báo cáo và đối soát tồn kho an toàn của Use Case UC-05.

| Thuộc tính đặc tả | Nội dung chi tiết |
| :--- | :--- |
| Mã và tên Use Case | UC-05: Đối soát tồn kho đề xuất và kết xuất báo cáo |
| Tác nhân và sự kiện kích hoạt | Chuyên viên đối soát bấm xuất CSV/Excel trên thanh công cụ hoặc thao tác trên Tab Tồn kho master. |
| Tiền điều kiện | Đã thực thi UC-03 thành công; riêng thao tác xuất tồn kho đề xuất yêu cầu có tệp Danh mục chuẩn đầu vào chứa cột tồn đầu kỳ. |
| Hậu điều kiện | Trình duyệt tải về tệp CSV 41 cột (UTF-8 BOM), tệp Excel 5 trang tính (có 7 dòng chỉ số DQ 5 chiều) hoặc tệp Excel tồn kho 3 trang tính về máy cục bộ. |
| Luồng sự kiện chính | 1. Người dùng bấm "Xuất CSV" để nhận bảng chi tiết 41 cột kèm khóa chống thực thi công thức bảng tính.<br>2. Hoặc bấm "Xuất Excel (.xlsx)" để nhận sổ làm việc gồm 5 trang tính (Ket_Qua_Tich_Hop, Bao_Cao_Kenh, Bao_Cao_San_Pham, Bao_Cao_Thang, Doi_Soat_Bao_Cao).<br>3. Nếu cần đối soát kho, người dùng mở Tab Tồn kho master, chọn đúng cột tồn đầu kỳ trong Danh mục (ví dụ cột SL ở vị trí 9) và tích ô xác nhận đây là tồn đầu kỳ chưa trừ các đơn tải lên.<br>4. Hệ thống chỉ trừ số lượng của đơn hoàn thành đã gắn mã thực thể chuẩn, đủ căn cứ ngày và không vướng nghi trùng khóa yếu; sau đó mở khóa nút xuất master-ton-sau-ban-de-xuat.xlsx (3 trang tính). |
| Luồng thay thế | A1: Các giao dịch đang trả hàng, hoàn tiền, thiếu ngày hợp lệ đủ căn cứ hoặc nghi trùng khóa yếu được giữ ở trạng thái chờ đối soát trên trang tính Doi_Soat_Ton thay vì trừ kho sớm. |
| Ngoại lệ và xử lý an toàn | E1: Nếu chưa chọn cột tồn đầu kỳ hoặc chưa đánh dấu xác nhận an toàn, nút xuất Excel tồn kho bị khóa.<br>E2: Nếu chạy trong chế độ không có Danh mục chuẩn riêng, Tab Tồn kho master thông báo không đủ điều kiện tính tồn kho.<br>E3: Khi số bán vượt tồn đầu kỳ, hệ thống giữ nguyên số tồn âm và ghi chú cảnh báo sai lệch chứ không tự làm tròn về 0; lỗi tạo tệp Excel được bắt giữ để không làm mất kết quả hiện hành. |

### 4.1.4 Yêu cầu phi chức năng

1. Bảo mật dữ liệu bán hàng trên trình duyệt: Toàn bộ thao tác đọc tệp Excel và CSV (thư viện SheetJS), đối chiếu thực thể, kiểm toán chất lượng và tạo tệp xuất đều diễn ra trực tiếp trong trình duyệt trên nền tảng React 19 và Vite. Hệ thống không gửi dữ liệu giao dịch thô lên máy chủ hay API bên ngoài.
2. Bảo toàn dữ liệu gốc và truy vết nguồn: Hệ thống không tự ý xóa dòng hủy, dòng lỗi hay ghi đè tên và mã gốc. Mỗi bản ghi đầu ra giữ nguyên tên tệp, vị trí dòng Excel gốc, các giá trị nguồn trước chuẩn hóa và lý do trạng thái.
3. Ổn định giao diện và cô lập lỗi: Toàn bộ khu vực hiển thị 6 tab kết quả được bọc trong thành phần cô lập lỗi giao diện; các thao tác thất bại khi cấu hình lại hoặc xuất tệp đều giữ nguyên kết quả của lần chạy hợp lệ trước đó.
4. Tính tất định và khả năng tái lập thực nghiệm: Cùng một bộ tệp nguồn, cấu hình và thứ tự nạp luôn cho kết quả định danh, tổng tiền và cảnh báo chất lượng giống hệt nhau, lưu kèm phiên bản hợp đồng dữ liệu sales-contract-v2-2026-10-26 và tham số cấu hình trong dữ liệu đầu ra.

---

## 4.2 Kiến trúc tổng thể và phân rã module

Hệ thống áp dụng kiến trúc phân tầng tách biệt rõ giữa Tầng trình bày, Tầng lõi xử lý dữ liệu và điều phối, cùng Tầng đánh giá khoa học và thử nghiệm như minh họa tại Hình 4.2. Tầng lõi được viết hoàn toàn bằng JavaScript thuần (không phụ thuộc cấu trúc giao diện hay React), cho phép dùng chung thống nhất giữa ứng dụng web trên trình duyệt và các kịch bản đánh giá thực nghiệm trên môi trường Node.js.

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

### 4.2.1 Bảng phân vai các module trong src/logic/

Bảng 4.7 tổng hợp chức năng và các hàm xử lý trọng tâm của từng module trong tầng lõi src/logic/.

| Module | Vai trò chính | Hàm và cấu trúc trọng tâm |
| :--- | :--- | :--- |
| fieldMapping.js | Ánh xạ cột nguồn về lược đồ chuẩn và xoay bảng ngang | EXPLICIT_FIELDS, FIELD_PATTERNS, detectFields, buildRows, buildCatalog |
| normalize.js | Chuẩn hóa 7 nhóm đối tượng và kiểm chứng căn cứ ngày | normalizeText, normalizeNumber, normalizeDate, dateEvidence, normalizeTransactionStatus, validateISBN13 |
| catalogValidation.js và crosswalk.js | Kiểm tra tính nhất quán danh mục và bảng mã nội bộ theo phạm vi nguồn | validateCatalog, parseCrosswalk, validateCrosswalk |
| bookMatching.js | Trích xuất đặc trưng sách và áp dụng ràng buộc ấn bản, tập, bìa, Combo | bookFeatures, bookConflict, bookNeedsReview, canMatchIdentifier, bookEntityKey |
| entityResolution.js | Động cơ đối chiếu 3 tầng và tính điểm Token-Sort | tokenSortRatio, resolveEntities (hỗ trợ EXACT_ONLY, FUZZY_ONLY, MULTI_TIER) |
| bipartiteMatching.js và strategies/ | Bốn chiến lược đối chiếu thực thể theo mẫu thiết kế chiến lược | runResolutionStrategy, matchBipartiteEntities, synthesizeCanonicalCatalog |
| transactionIdentity.js | Khử trùng lặp theo khóa dòng mạnh và chữ ký nghi trùng yếu | annotateDuplicateReview (REVIEW_REQUIRED, POSSIBLE_DUPLICATE) |
| qualityRules.js và dataQualityScorecard.js | Phát hiện 6 nhóm lỗi, phân 3 mức xử lý và chấm Bảng điểm chất lượng đầu ra 5 chiều (từ 0% đến 100%) | runAllChecks, summarizeIssues, buildDataQualityScorecard |
| reconciliation.js | Phân loại ứng viên HITL, xuất biên bản phiên duyệt và xuất Crosswalk tích lũy vòng lặp sau | getReviewCandidate, reconciliationCounts, buildHitlSessionAudit, buildLearnedCrosswalkEntries |
| pipeline.js | Điều phối đầu cuối, hạch toán trạng thái và cập nhật sau HITL | revenueDisposition, finalize, applyManualDecisions, runPipeline |
| businessReports.js và inventory.js | Tổng hợp 3 chiều báo cáo đủ điều kiện và đề xuất trừ tồn kho | buildBusinessReports, suggestedStockColumn, buildInventoryProposal |
| exportData.js, reportExport.js, inventoryExport.js | Sinh cấu trúc bảng CSV 41 cột và các tệp Excel nhiều trang tính | getExportData, csvCell, getReportTables, inventoryWorkbook |

### 4.2.2 Mẫu thiết kế Strategy Pattern cho bài toán đối chiếu thực thể

Để tách biệt luồng điều phối chính khỏi các kịch bản có hoặc không có Danh mục sản phẩm chuẩn, hệ thống cài đặt mẫu thiết kế này thông qua sổ đăng ký chiến lược trong tầng lõi xử lý như thể hiện ở Hình 4.3:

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

*Hình 4.3: Sơ đồ lớp minh họa mẫu thiết kế chiến lược cho 4 cơ chế đối chiếu thực thể (Nguồn: Nhóm tác giả).*

---

## 4.3 Thiết kế luồng xử lý dữ liệu và vòng lặp HITL

### 4.3.1 Luồng hoạt động tổng thể từ nạp dữ liệu đến kết xuất báo cáo

Toàn bộ chu trình xử lý dữ liệu trong ứng dụng đi qua chuỗi hoạt động có rẽ nhánh quyết định theo hợp đồng dữ liệu như thể hiện trên Biểu đồ hoạt động ở Hình 4.4. Ngay sau bước tiếp nhận tệp và kiểm tra điều kiện ràng buộc đầu vào, luồng dữ liệu rẽ nhánh theo tình trạng Danh mục chuẩn (chạy đối chiếu 3 tầng khi có Danh mục hoặc rẽ sang một trong ba chiến lược không có Danh mục), hội tụ ở bước kiểm soát chất lượng 6 nhóm và Bảng điểm DQ 5 chiều, tách nhánh vòng lặp xác nhận HITL cho các ca biên điểm hoặc thiếu siêu dữ liệu, và kết thúc ở bước tạo các tệp báo cáo CSV, Excel và Crosswalk tích lũy cho kỳ tiếp theo.

```mermaid
flowchart TD
    Start((Bắt đầu)) --> Upload["Nạp tối đa 10 tệp đơn hàng, Danh mục & Crosswalk"]
    Upload --> Valid{Hợp lệ định dạng &\ncấu hình tham số?}
    Valid -- Không --> Err["Hiển thị cảnh báo lỗi &\ngiữ trạng thái an toàn"]
    Err --> Upload
    Valid -- Có --> Norm["Xoay bảng ngang (nếu có), chuẩn hóa 7 nhóm &\nghi nhận nghi trùng khóa dòng"]
    Norm --> HasCat{Có Danh mục\nchuẩn?}
    HasCat -- Có --> Tier3["Đối chiếu 3 tầng (Mã → Crosswalk → Mờ)\n+ Hàng rào ngành sách + Biên điểm > 5"]
    HasCat -- Không --> AltStrat["Chạy chiến lược thay thế\n(Nguồn chuẩn tạm / Ghép hai phía / Gom cụm)"]
    Tier3 --> QC["Quét 16 quy tắc chất lượng (6 nhóm, 3 mức)\n& Tính Bảng điểm DQ 5 chiều + Hạch toán"]
    AltStrat --> QC
    QC --> HasHitl{Có ca chờ duyệt\nHITL & người dùng rà soát?}
    HasHitl -- Có --> HitlLoop["Chấp thuận / Từ chối / Đổi quyết định\n-> Tái tính toán finalize() đồng bộ"]
    HitlLoop --> Outputs
    HasHitl -- Không --> Outputs["Kết xuất CSV 41 cột, Excel 5 trang tính,\nExcel tồn kho 3 trang tính & Crosswalk tích lũy"]
    Outputs --> Stop((Kết thúc))
```

*Hình 4.4: Biểu đồ hoạt động mô tả luồng xử lý dữ liệu và các nhánh rẽ quyết định đầu cuối của hệ thống (Nguồn: Nhóm tác giả).*

### 4.3.2 Cơ chế hai pha và biểu đồ tuần tự vòng lặp HITL

Mỗi lần người dùng bấm nút thực thi hoặc thay đổi một quyết định ở màn hình duyệt thủ công (HITL), hệ thống bảo đảm tính nhất quán theo hai pha tách biệt như mô tả trên biểu đồ tuần tự ở Hình 4.5:

1. Pha chạy nền: Hệ thống kiểm tra xung đột giữa tham số cấu hình hồ sơ nguồn với cột dữ liệu đầu vào; chuẩn hóa 7 nhóm thuộc tính kèm đánh giá bằng chứng ngày tháng và gắn trạng thái giao dịch có xét kèm trả hàng, hoàn tiền; đánh dấu nghi trùng lặp dựa trên bộ 4 khóa mạnh (hệ thống nguồn, mã shop, mã đơn, mã dòng đơn) hoặc tổ hợp khóa yếu; sau đó thực thi chiến lược đối chiếu thực thể để tạo tập dữ liệu nền ban đầu.
2. Pha kết xuất và tái tính toán sau HITL: Hệ thống áp dụng bản đồ quyết định của người dùng lên các dòng đang ở trạng thái chờ xác nhận (lý do giữ chờ được gán theo thứ tự ưu tiên tất định: ứng viên cạnh tranh sát điểm khi khoảng cách $\Delta \le 5$, kế đến là thiếu thông tin phân biệt biến thể, sau cùng là mức điểm tương đồng trung bình). Thao tác chấp thuận chuyển bản ghi sang trạng thái đã duyệt khớp; thao tác từ chối xóa ứng viên gợi ý và giữ bản ghi chưa liên kết. Hệ thống chỉ làm giàu thông tin từ Danh mục (tên sách, mã chuẩn, NXB hoặc thương hiệu, giá bìa, giá tham chiếu, nhà cung cấp, tác giả, mã thực thể chuẩn) khi liên kết đã được xác lập; các dòng chờ duyệt hoặc bị từ chối luôn giữ nguyên thông tin nguồn. Tiếp đó, hệ thống chạy lại toàn bộ 16 quy tắc chất lượng cùng 6 kiểm tra hợp đồng, xác định trạng thái doanh thu và tổng hợp báo cáo. Do việc tổng hợp tiền chỉ phụ thuộc vào trạng thái giao dịch và tính hợp lệ của số liệu nguồn, thao tác chấp thuận hay từ chối trên tab HITL chỉ làm dịch chuyển phân bổ giữa sản phẩm chuẩn với nhóm chưa phân bổ sản phẩm, không làm thay đổi tổng giá trị bán đủ điều kiện toàn hệ thống.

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

*Hình 4.5: Biểu đồ tuần tự mô tả luồng chạy Pipeline và cơ chế tái tính toán nhất quán sau mỗi quyết định HITL (Nguồn: Nhóm tác giả).*

---

## 4.4 Thiết kế mô hình dữ liệu logic và cấu trúc dữ liệu đầu ra

### 4.4.1 Mô hình dữ liệu logic của hệ thống tích hợp

Hình 4.6 trình bày mô hình dữ liệu logic kết nối tám thực thể trọng tâm trong một phiên làm việc khép kín của hệ thống. Mỗi tệp nguồn đơn hàng sau ánh xạ tạo ra các dòng giao dịch gắn chặt khóa truy vết (tên tệp nguồn và vị trí dòng gốc) và đối chiếu với Danh mục chuẩn cùng bảng Crosswalk để hình thành thực thể trung tâm là Bản ghi tích hợp 41 cột (liên kết theo mã thực thể chuẩn). Từ tập bản ghi tích hợp này, hệ thống phát sinh đồng thời Nhật ký vấn đề chất lượng (quan hệ một-nhiều theo mã bản ghi), Biên bản phiên HITL cho các ca cần người dùng xác nhận (đồng thời kết xuất cặp mã hợp lệ thành Crosswalk tích lũy cho kỳ sau), Bảng điểm DQ 5 chiều và các Báo cáo kinh doanh, Tồn kho đề xuất.

```mermaid
erDiagram
    TE_NGUON ||--|{ BAN_GHI_TICH_HOP : "sinh ra (1..*)"
    DANH_MUC_CHUAN ||--o{ BAN_GHI_TICH_HOP : "đối chiếu qua canonicalEntityId (0..*)"
    CROSSWALK ||--o{ BAN_GHI_TICH_HOP : "hỗ trợ tra cứu Tầng 2 (0..*)"
    BAN_GHI_TICH_HOP ||--o{ VAN_DE_CHAT_LUONG : "gắn cờ theo recordId (0..*)"
    BAN_GHI_TICH_HOP ||--o| BIEN_BAN_HITL : "đề xuất duyệt (0..1)"
    BAN_GHI_TICH_HOP }|--|| BANG_DIEM_DQ_5D : "tổng hợp đo lường"
    BAN_GHI_TICH_HOP }|--|{ BAO_CAO_DOANH_THU_TON_KHO : "hạch toán & trừ tồn"
    BIEN_BAN_HITL }o..o{ CROSSWALK : "tích lũy kỳ sau"
```

*Hình 4.6: Mô hình dữ liệu logic thể hiện các thực thể trung tâm và quan hệ khóa trong hệ thống tích hợp (Nguồn: Nhóm tác giả).*

### 4.4.2 Tập giao dịch tích hợp 41 cột theo hợp đồng getExportData

Thay vì cắt bỏ các dòng lỗi hay hủy, tệp xuất CSV (du-lieu-tich-hop-ban-hang.csv, UTF-8 BOM) và trang tính đầu tiên Ket_Qua_Tich_Hop của tệp Excel (du-lieu-tich-hop-ban-hang.xlsx) lưu đầy đủ toàn bộ bản ghi đầu vào theo 41 cột được phân nhóm trong Bảng 4.8:

| Nhóm cột | Số lượng | Danh sách cột trong đầu ra | Vai trò thiết kế |
| :--- | :---: | :--- | :--- |
| 1. Dữ liệu chuẩn hóa và kết quả | 13 | Nguồn, Mã đơn, Ngày (ISO), Tên sách, Mã định danh, NXB/Thương hiệu, Kênh, Trạng thái, Số lượng, Giá bán, Giá trị dòng, Trạng thái khớp, Vấn đề chất lượng | Dùng cho tra cứu vận hành và hiển thị bảng tích hợp chính. |
| 2. Truy vết nguồn và làm giàu Danh mục | 8 | Dòng nguồn, Tên gốc, Mã gốc, Giá bìa, Mã NCC, Tên NCC, Tác giả, Điều kiện tính giá trị bán | Giữ bằng chứng dòng gốc và thông tin làm giàu chỉ khi liên kết được xác lập. |
| 3. Ngữ nghĩa sàn và biến thể | 5 | Biến thể sách, Trạng thái trả hàng/hoàn tiền gốc, Trạng thái giao hàng gốc, Cơ sở giá bán, Tổng tiền sản phẩm nguồn | Phân biệt nguồn tính theo đơn giá hay tổng dòng sau giảm giá. |
| 4. Phân tách giá trị và nguồn gốc | 7 | Giá gốc nguồn, Giá tham chiếu danh mục, NXB/Thương hiệu nguồn, Mã NCC nguồn, Tên NCC nguồn, Ngày nguồn, Nguyên nhân liên kết | Ngăn nhầm lẫn giữa giá gốc sàn với giá bìa Danh mục và giải trình lý do xung đột biến thể, không tìm thấy mã hay thiếu thông tin phân biệt. |
| 5. Định danh và hợp đồng phiên bản 2 | 8 | Mã thực thể danh mục, Ngày có căn cứ, Tình trạng ngày, Hệ thống nguồn, Mã shop, Mã dòng đơn nguồn, Đối soát trùng, Loại mã nguồn | Phục vụ kiểm toán theo mã thực thể danh mục, lọc kỳ an toàn theo ngày hợp lệ đủ căn cứ và khóa trùng mạnh. |

### 4.4.3 Năm trang tính báo cáo Excel và tệp đối soát tồn kho

Ngoài trang tính chi tiết Ket_Qua_Tich_Hop, tệp Excel tổng hợp bổ sung 4 trang tính báo cáo kinh doanh và đối soát:

1. Bao_Cao_Kenh: Tổng hợp giá trị bán đủ điều kiện theo từng kênh bán.
2. Bao_Cao_San_Pham: Tổng hợp số lượng và giá trị đủ điều kiện cho toàn bộ các sản phẩm chuẩn đã xác lập mã thực thể danh mục, kèm dòng cuối dành cho phần tiền chưa phân bổ sản phẩm.
3. Bao_Cao_Thang: Tổng hợp theo tháng định dạng YYYY-MM chỉ từ những dòng có ngày hợp lệ đủ căn cứ, kèm dòng chưa phân bổ kỳ cho các dòng thiếu ngày, ngày không tồn tại hoặc ngày mơ hồ quy ước DMY hay MDY.
4. Doi_Soat_Bao_Cao: Bảng cân đối kiểm toán giữa Giá trị bán đủ điều kiện, Giá trị giao dịch tính được, Không cộng hủy/hoàn, Chờ trạng thái, Giữ chờ lặp khóa dòng, Nghi trùng chưa tự trừ, Chưa phân bổ sản phẩm, Chưa phân bổ kỳ, cùng ghi chú Phiên bản quy tắc, Phạm vi chỉ số chất lượng và 7 dòng chỉ số Bảng điểm DQ 5 chiều ([DQ] Hợp lệ miền giá trị, [DQ] Xác thực thời gian, [DQ] Nhất quán ngữ nghĩa, [DQ] Duy nhất giao dịch, [DQ] Sẵn sàng phân bổ SP, [DQ] Điểm chất lượng đầu ra tổng hợp (5 chiều) kèm mức cơ sở trước xử lý, và [DQ] Phân loại cảnh báo (Tự sửa / Cần duyệt / Gắn cờ)).

Trong khi đó, chức năng đối soát tồn kho xuất riêng tệp master-ton-sau-ban-de-xuat.xlsx gồm 3 trang tính: Master_Sau_Ban (giữ nguyên toàn bộ cột gốc của Danh mục kèm 4 cột SL giảm theo đơn hoàn thành, Tồn sau bán đề xuất, Dòng chờ đối soát, Ghi chú tồn kho), Doi_Soat_Ton (lịch sử xử lý đã trừ tồn, không trừ tồn hay chờ đối soát cho từng dòng giao dịch) và Pham_Vi (ghi rõ điều kiện và giả định).

---

## 4.5 Thiết kế giao diện người dùng

Giao diện React được tổ chức theo ba trạng thái tuần tự gồm màn hình tải dữ liệu và cấu hình, màn hình theo dõi tiến trình xử lý 4 bước, và màn hình kết quả gồm 6 tab điều hướng. Các hình minh họa từ Hình 4.7 đến Hình 4.16 dưới đây được chụp trực tiếp từ phiên chạy thực tế trên hai bộ dữ liệu thử nghiệm của nhóm (266 dòng đa kênh đối chiếu với 57 đầu sách Danh mục gốc và tập đánh giá book-challenge-v1 gồm 154 dòng có đề xuất HITL).

### 4.5.1 Giao diện tải tệp, nhận diện ánh xạ cột và cấu hình tham số

Màn hình khởi tạo (Hình 4.7) tách biệt rõ ba đầu vào nhằm tránh nhầm lẫn vai trò giữa giao dịch bán hàng, dữ liệu chủ và bảng ánh xạ mã nội bộ: vùng “Tệp Đơn Hàng Đa Nguồn” nhận tối đa 10 tệp .xlsx, .xls hoặc .csv; vùng “Danh Mục Sản Phẩm Gốc” được gắn nhãn Tùy chọn (nếu bỏ trống sẽ tự chuyển sang chiến lược đối chiếu không có Danh mục chuẩn theo cấu hình đã chọn); và vùng “Crosswalk mã sách (tùy chọn)” kèm hai biểu tượng chú thích ngữ cảnh ? giải thích quy tắc ánh xạ một-một trong phạm vi từng nguồn giữa cột mã nội bộ, mã chuẩn và tên nguồn (nếu có) cùng cơ sở tính giá theo từng kênh để giữ màn hình gọn gàng. Nút “Gói cấu hình: Tiêu Chuẩn” ở góc trên bên phải cho phép mở hộp thoại cấu hình ngưỡng nghiệp vụ. Khi chưa có ít nhất một tệp đơn hàng hợp lệ, nút “Bắt đầu” được giữ ở trạng thái khóa để ngăn thao tác chạy rỗng.

![Giao diện khởi tạo tải dữ liệu](assets/figures/ui_4_5_upload_empty.png)

*Hình 4.7: Giao diện khởi tạo màn hình tải dữ liệu đa nguồn, danh mục sản phẩm gốc, bảng quy đổi Crosswalk và gói cấu hình nghiệp vụ (Nguồn: Nhóm tác giả).*

Khi người dùng nạp đủ 4 tệp đơn hàng và 1 tệp Danh mục chuẩn như ở Hình 4.8 và mở chi tiết trên Hình 4.9, hệ thống tự động đọc trang tính, suy đoán tên kênh bán mặc định theo tên tệp (Lazada, POS, Shopee, TikTok Shop), đếm số dòng và thống kê số cột đã ánh xạ được cho từng nguồn (Don_Hang_Lazada.xlsx: 33 dòng / 10 trường; Hoa_Don_Cua_Hang.xlsx: 100 dòng / 7 trường; Don_Hang_Shopee.xlsx: 100 dòng / 12 trường; Don_Hang_TikTok_Shop.xlsx: 33 dòng / 11 trường). Bên khung phải, tệp Danh_Muc_Sach_Chuan.xlsx hiển thị nhãn 57 sản phẩm gốc cùng 8 trường chuẩn đã nhận diện (Mã định danh, Tên sản phẩm, Giá chuẩn, Mã NCC, Nhà cung cấp, NXB/Thương hiệu, Số lượng, Giá bìa), khung xác nhận xanh hiển thị thông báo “Sẵn sàng đối chiếu theo danh mục gốc” (kèm chú thích thứ tự 3 tầng Mã định danh → Crosswalk → Tên sản phẩm trong biểu tượng ?), đồng thời nút “Bắt đầu” chuyển sang trạng thái kích hoạt cùng dòng thông báo “Sẵn sàng xử lý: 4 tệp đơn hàng & danh mục gốc 57 sản phẩm.”

![Giao diện sau khi nạp 5 tệp mẫu](assets/figures/ui_4_6_upload_loaded.png)

*Hình 4.8: Trạng thái màn hình sau khi nạp 4 tệp đơn hàng đa kênh (266 dòng) và Danh mục sách chuẩn (57 sản phẩm gốc) (Nguồn: Nhóm tác giả).*

Khi mở rộng mục “Xem ánh xạ cột” trên từng thẻ tệp (Hình 4.9), người dùng đối soát được trực tiếp từng cặp ánh xạ giữa trường hệ thống đích với tên cột gốc và vị trí cột Excel thực tế, kèm biểu tượng ? cạnh tiêu đề để giải thích ngắn gọn cơ sở tính giá (phân biệt rõ nguồn dùng tổng tiền dòng sau giảm giá sẽ không nhân lại với số lượng, khác với nguồn dùng đơn giá nhân số lượng): trên Lazada (Hình 4.9a), Tổng tiền sản phẩm sau giảm giá khớp vào cột itemSubtotal (cột 12) tách biệt với Danh mục chuẩn lấy Mã định danh từ ISBN-13 (cột 3), Số lượng từ SL (cột 9) và Giá chuẩn, Giá bìa từ Giá bìa (cột 8); trên POS (Hình 4.9b), Giá bán lấy từ Unit Price (cột 6) ghép cùng Quantity (cột 5); trên Shopee (Hình 4.9c), Giá bán lấy từ Giá ưu đãi (cột 23) được tách khỏi Giá gốc nguồn lấy từ Giá gốc (cột 20) và có thêm Trạng thái trả hàng/hoàn tiền (cột 5); còn trên TikTok Shop (Hình 4.9d), SKU Subtotal After Discount (cột 22) và Cancelation/Return Status (cột 5) được nhận diện chính xác để phục vụ kiểm soát hoàn tiền và đơn vị tiền hàng ở bước sau.

![Chi tiết bảng ánh xạ cột 5 nguồn](assets/figures/ui_4_7_mapping_all_channels.png)

*Hình 4.9: Chi tiết bảng ánh xạ cột tự động (Xem ánh xạ cột) cho toàn bộ 4 tệp đơn hàng và tệp Danh mục sách chuẩn (UC-01, Nguồn: Nhóm tác giả).*

Hình 4.10 minh họa hộp thoại “Gói cấu hình” (UC-02) cho phép chọn nhanh một trong ba gói nghiệp vụ đi kèm vùng “Tùy chỉnh chi tiết” chứa ba thanh trượt tham số (mỗi nhãn đều kèm biểu tượng ? giải thích điều kiện ấn bản và biên điểm): (a) Gói Tiêu Chuẩn (Khuyên dùng: từ 70% đến 90%, mức lệch giá cần báo 30%), (b) Gói Nghiêm Ngặt (Chặt chẽ: từ 85% đến 95%, lệch giá 15%) và (c) Gói Tự Động Hóa Cao (Nhanh: từ 55% đến 80%, lệch giá 50%). Phía dưới, vùng “Cách ghép khi chưa có danh mục gốc” tự động làm mờ ba nút chọn (“Ghép cặp tự động giữa các tệp”, “Gom nhóm sản phẩm giống nhau”, “Chọn một tệp đơn hàng làm chuẩn”) vì đã nạp Danh mục chuẩn; khi người dùng mở lại hộp thoại này từ màn hình Kết quả, hộp thông báo vàng xuất hiện kèm nút “Áp dụng và chạy lại” để tái tính toán theo tham số mới.

![Ba gói cấu hình tham số nghiệp vụ](assets/figures/ui_4_8_config_presets.png)

*Hình 4.10: Hộp thoại Gói cấu hình với ba gói tham số nghiệp vụ Tiêu Chuẩn, Nghiêm Ngặt và Tự Động Hóa Cao cùng thanh trượt Tùy chỉnh chi tiết (UC-02, Nguồn: Nhóm tác giả).*

### 4.5.2 Giao diện tổng quan phân tích, kiểm soát chất lượng 6 chiều và đối soát HITL

Sau khi quy trình hoàn tất, màn hình kết quả (Hình 4.11) hiển thị thanh tóm tắt phiên chạy ở phía trên (Tích Hợp Hoàn Tất: 266 dòng dữ liệu, chế độ Đối chiếu Danh mục chuẩn, gói Tiêu Chuẩn), thanh nút thao tác nhanh ở góc phải (“Cấu hình”, “Xuất CSV”, “Xuất Excel (.xlsx)”, “Đổi file”) và bốn thẻ KPI cố định xuyên suốt các tab: Tổng bản ghi nạp (266 dòng từ 4 tệp), Tỷ lệ định danh (96% tương ứng 255/266 dòng khớp), Vấn đề chất lượng (608 lượt cảnh báo qua 6 chiều kiểm soát), và Giá trị bán đủ điều kiện (29.240.860 ₫, kèm chú thích đỏ “Không cộng 8.244.552 ₫ từ dòng hủy/hoàn hoặc chờ”). Bên dưới là 6 tab điều hướng; tại Tab 1 (Tổng Quan Phân Tích), thư viện Recharts vẽ biểu đồ cột giá trị bán đủ điều kiện theo từng kênh bán và biểu đồ thanh ngang thống kê các sản phẩm bán nhiều trên giao dịch đủ điều kiện (kèm biểu tượng ? giải thích quy tắc giữ riêng các dòng chưa liên kết theo nguồn để tránh cộng gộp nhầm tên gần giống).

![Tab Tổng quan phân tích](assets/figures/ui_4_7_tab_overview.png)

*Hình 4.11: Màn hình kết quả sau tích hợp với thanh trạng thái, 4 thẻ chỉ số tổng hợp (KPI) và Tab Tổng Quan Phân Tích (Nguồn: Nhóm tác giả).*

Tab 2 (Kiểm Soát Chất Lượng (608), Hình 4.12) tích hợp hai tầng kiểm soát bổ trợ: ngay phía trên là khối Bảng điểm chất lượng dữ liệu đầu ra 5 chiều hiển thị Điểm tổng hợp 97,7% (so với mức cơ sở trước chuẩn hóa và đối chiếu 59,0%), 5 thanh đo chiều chất lượng ($Q_{\text{val}} = 100,0\%$, $Q_{\text{temp}} = 93,6\%$, $Q_{\text{sem}} = 100,0\%$, $Q_{\text{uniq}} = 100,0\%$, $Q_{\text{ready}} = 94,8\%$) và 3 thẻ phân tách rạch ròi “Đã tự sửa: 233”, “Cần bạn xem: 1” và “Đã gắn cờ: 374” (tổng cộng đúng 608 lượt trên 260 dòng bị ảnh hưởng); phía dưới là thanh lọc 6 chiều xung đột đếm số dòng duy nhất có ít nhất một lỗi thuộc chiều đó trên giao diện (Cấu Trúc & Ánh Xạ: 230 dòng, Giá Trị & Tiền Tệ: 205 dòng, Ngày Tháng & Giờ: 43 dòng, Ngữ Nghĩa Kênh/Đơn: 23 dòng, Thực Thể & Danh Mục: 11 dòng và Kỹ Thuật & Khóa: 1 dòng). Minh họa trên đơn 400000000000000 sản phẩm *Cà Phê Cùng Tony (Bản thường)* từ Don_Hang_Lazada.xlsx, cột chi tiết kiểm toán và xử lý phân tách rõ giữa huy hiệu xanh “Đã tự sửa” cho thao tác tách phần giờ khỏi trường ngày với huy hiệu đỏ “Đã gắn cờ” cho các bất thường không tự ý suy đoán như thiếu cột thương hiệu, mã ISBN-13 9786041200186 sai chữ số kiểm tra và ngày MM/DD khác quy ước DD/MM mặc định.

![Tab Kiểm soát chất lượng](assets/figures/ui_4_8_tab_issues.png)

*Hình 4.12: Tab Kiểm Soát Chất Lượng hiển thị Bảng điểm chất lượng đầu ra 5 chiều (97,7%), 3 nhóm mức xử lý (233 / 1 / 374), bộ lọc 6 chiều xung đột và nhật ký chi tiết từng bản ghi (Nguồn: Nhóm tác giả).*

Tab 3 (HITL, Hình 4.13) phục vụ khâu rà soát có con người trong vòng lặp. Khối đầu “Đối soát liên kết sách” tích hợp biểu tượng ? giải thích quy tắc xử lý biên điểm ($\le 5$ điểm) và nguyên tắc điểm tương đồng văn bản không đồng nghĩa với độ chính xác liên kết, đi kèm dòng tóm tắt “Có 0 dòng cần duyệt, 0 dòng đã duyệt và 11 dòng chưa có liên kết (tính theo dòng dữ liệu · ngưỡng lần chạy: từ 70% đến 90%)” cùng cặp nút xuất “Xuất biên bản phiên HITL (JSON)” (lưu thời gian thao tác, thời gian trung bình mỗi quyết định, khóa định danh dòng, chỉ số dòng nguồn, số lần sửa quyết định và ghi chú phương pháp) và “Xuất Crosswalk tích lũy (0)” (khép kín vòng lặp cải tiến cho kỳ sau khi có các ca chấp thuận mang mã nội bộ hợp lệ). Phía dưới chia làm hai vùng tách biệt: vùng “Đề xuất ghép cần xác nhận” (0 dòng trên bộ 5 tệp mẫu này vì các đơn sách lẻ đều mang mã khớp ở Tầng 1) và vùng các dòng chưa có liên kết được giữ nguyên dữ liệu (11 dòng). Hình 4.13 cho thấy điển hình ở dòng đầu tiên: đơn 580220600000000900 từ Don_Hang_TikTok_Shop.xlsx (*Spy x Family - Tập 1 (Bản thường)*, mã nguồn 9786042005269) mang biến thể nguồn Combo; hệ thống chủ động không hiển thị nút chấp thuận ép ghép vào sách lẻ trong Danh mục mà giữ nguyên trạng thái chưa liên kết kèm chú thích ngữ cảnh (?) nêu rõ chỉ nên tách Combo khi có đủ danh sách thành phần và quy tắc phân bổ giá.

![Tab đối soát HITL](assets/figures/ui_4_9_tab_hitl.png)

*Hình 4.13: Tab đối soát có con người giám sát (HITL) trên bộ 266 dòng tách riêng đề xuất chờ xác nhận (0 dòng) với các dòng Combo chưa đủ căn cứ liên kết và cặp nút xuất biên bản JSON / Crosswalk tích lũy (Nguồn: Nhóm tác giả).*

Để minh họa trọn vẹn trạng thái vận hành khi có ứng viên chờ duyệt thực tế, Hình 4.14 ghi nhận quy trình thao tác hai cột trên tập đánh giá book-challenge-v1 (154 dòng, chi tiết kết quả trình bày ở Mục 5.6.6). Ở trạng thái trước duyệt (Hình 4.14a), nút “Xuất biên bản phiên HITL (JSON)” đang ở trạng thái khóa khi có 0 dòng đã duyệt; mỗi thẻ đề xuất đặt song song khối thông tin dòng đơn hàng nguồn (bên trái) với bản ghi Danh mục gợi ý kèm mã định danh và giá tham chiếu (bên phải), hiển thị huy hiệu mức độ tương đồng văn bản (từ 90% đến 95%) và cặp nút “Chấp thuận ghép” / “Từ chối ghép”. Với các ca thiếu siêu dữ liệu kiểu bìa hoặc sát điểm ứng viên thứ hai, hệ thống in dòng cảnh báo màu cam nhắc người duyệt đối chiếu trước khi xác nhận. Sau khi hoàn tất thao tác duyệt cả 7 đề xuất (7 dòng đã duyệt, Hình 4.14b), nhãn chuyển sang màu xanh “Đã duyệt khớp” kèm xác nhận “Đã chấp thuận”, nút “Xuất biên bản phiên HITL (JSON)” được kích hoạt, thanh tab cập nhật về “HITL (0 cần duyệt · 38 chưa liên kết)”, tổng số cảnh báo chất lượng tự động giảm tương ứng từ 124 xuống 117, trong khi 38 bản ghi xung đột ấn bản hoặc ngoài danh mục ở vùng dưới vẫn được giữ nguyên trạng thái chưa liên kết.

![Giao diện HITL 2 cột trước và sau khi duyệt 7 đề xuất](assets/figures/ui_4_12_hitl_active_workflow.png)

*Hình 4.14: Trạng thái hoạt động thực tế của Tab HITL trước duyệt (7 thẻ đối chiếu 2 cột với nút Chấp thuận ghép / Từ chối ghép, nút xuất JSON khóa) và sau khi duyệt hết sang huy hiệu xanh Đã duyệt khớp (7 dòng đã duyệt, mở khóa nút xuất JSON) (Nguồn: Nhóm tác giả).*

### 4.5.3 Giao diện đối soát tồn kho sau bán và bảng dữ liệu tích hợp

Tab 5 (Tồn kho master, Hình 4.15) cung cấp chức năng tính tồn sau bán đề xuất với cơ chế hai chốt khóa an toàn: người vận hành phải chọn đúng cột tồn đầu kỳ (cột SL ở vị trí cột 9 trên tệp Danh_Muc_Sach_Chuan.xlsx) và đánh dấu xác nhận đây là tồn đầu kỳ chưa trừ các đơn tải lên, không dùng tệp tồn sau bán để trừ lặp lại cùng một bộ đơn. Ngay trên giao diện xem trước, hệ thống tổng hợp “SL giảm: 288 · Chờ đối soát: 58 dòng · Tồn âm: 0 dòng”, hiển thị bảng đối soát từng mã sách (như mã 978-604-9-50014-1 tồn đầu 180, giảm 7, tồn đề xuất 173 kèm ghi chú giữ chờ 1 dòng chưa hoàn thành; hay mã 978-604-1-27395-5 tồn đầu 165, giảm 8, tồn đề xuất 157 kèm ghi chú giữ nguyên phần giao dịch đang Trả hàng/hoàn tiền để không suy đoán xuất kho trước khi có chứng từ), đồng thời kích hoạt nút xanh “Xuất master & đối soát tồn (.xlsx)” (UC-05).

![Tab Tồn kho master](assets/figures/ui_4_10_tab_inventory.png)

*Hình 4.15: Tab Tồn kho master sau khi chọn cột tồn đầu kỳ (cột SL ở vị trí cột 9) và xác nhận an toàn, hiển thị bảng đối soát chi tiết và mở khóa nút xuất báo cáo tồn (.xlsx) (Nguồn: Nhóm tác giả).*

Tab 6 (Bảng Dữ Liệu Tích Hợp (266), Hình 4.16) đóng vai trò bảng tra cứu vận hành cho toàn bộ 266 bản ghi sau chuẩn hóa, hiển thị trực quan nguồn tệp, mã đơn ở dạng chuỗi (riêng các mã dài trên 15 chữ số vốn đã bị Excel nguồn lưu dạng số thực làm tròn thành 400000000000000 được giữ nguyên hiện trạng để đối soát theo ghi nhận mã đã bị cắt ngắn trong nguồn thay vì tự điền thêm chữ số), ngày chuẩn hóa YYYY-MM-DD, tên sản phẩm đã chuẩn hóa, mã định danh SKU/ISBN, kênh bán và trạng thái chuẩn, kèm ô tìm kiếm theo từ khóa và cặp nút kết xuất CSV (41 cột) và Excel (.xlsx, 5 trang tính). Riêng Tab 4 (Báo Cáo Học Thuật [RQ1-RQ2-RQ3]) tổng hợp số liệu kiểm toán theo ba câu hỏi nghiên cứu của khóa luận nên được trình bày và phân tích chi tiết cùng kết quả thực nghiệm tại Mục 5.5 của Chương 5.

![Tab Bảng dữ liệu tích hợp](assets/figures/ui_4_11_tab_master_grid.png)

*Hình 4.16: Tab Bảng Dữ Liệu Tích Hợp cho phép tìm kiếm trên 266 bản ghi chuẩn hóa và kết xuất tệp CSV / Excel (Nguồn: Nhóm tác giả).*

---

## 4.6 Kiểm thử và xác minh phần mềm

Hệ thống đã được kiểm thử tự động bằng Vitest (môi trường Node.js và jsdom cho thành phần React) kết hợp kiểm tra tĩnh bằng oxlint (0 lỗi và 0 cảnh báo trên 92 tệp nguồn) và đóng gói bản phát hành bằng Vite. Tổng cộng có 250 test cases đạt 100% trên 20 tệp kiểm thử, được tổng hợp theo 5 nhóm trong Bảng 4.9:

| Nhóm kiểm thử | Tệp kiểm thử tiêu biểu | Số tests | Phạm vi xác minh |
| :--- | :--- | :---: | :--- |
| Chuẩn hóa, ánh xạ, luật chất lượng và pipeline nền | logic.test.js (62), marketplace.test.js (17), regression.test.js (31) | 110 | Đọc phân tích số/ngày/mã, xoay bảng ngang, tách camelCase, bảo vệ alias tiền hàng, chữ số kiểm tra ISBN-13, hồi quy 41 cột. |
| Đối chiếu sách, nguồn chuẩn và đồng nhất đầu ra phiên bản 2 | identity.test.js (13), masterSource.test.js (6), auditCorrections.test.js (14), researchCorrections.test.js (16) | 49 | Bìa cứng/mềm, tập số và La Mã, Crosswalk phạm vi nguồn, biến thể nguồn chuẩn, 6 trạng thái hạch toán. |
| Kiểm toán bộ 266 dòng, kiểm tra Ground Truth, tồn kho và Bảng điểm DQ 5 chiều | dataset.test.js (3), groundTruthAudit.test.js (2), inventory.test.js (16), auditHuyData.test.jsx (10), dataQualityScorecard.test.js (2) | 33 | Kiểm tra hợp đồng dữ liệu trên bộ 266 dòng, bảo toàn tệp Ground Truth gốc, không tồn âm hay hoàn kho, tính điểm DQ 5 chiều và xuất chỉ số DQ ra Excel. |
| Giao diện React, luồng HITL, vòng lặp Crosswalk và tải 10 tệp | uiFlow.test.jsx (28), presentation.test.jsx (9), hitlFlow.test.jsx (7), verify.test.js (1) | 45 | Hiển thị HITL, thao tác chấp thuận, từ chối và đổi quyết định cập nhật KPI và Excel, xuất biên bản JSON, vòng lặp Crosswalk CSV từ Tầng 3 lên Tầng 2, giới hạn 10 tệp. |
| Bộ chấm điểm thực nghiệm, hạ tầng đối chiếu nhãn và thử thách | researchEvaluation.test.js (4), paperBenchmark.test.js (4), reviewPackets.test.js (3), challengeDataset.test.js (2) | 13 | Công thức TF-IDF, Bootstrap phân tầng, công cụ đối chiếu hai bộ nhãn độc lập phục vụ hướng mở rộng, bộ thử thách phân tầng không rò rỉ họ sách. |

Về giới hạn của kiểm thử phần mềm, các bài kiểm thử trên jsdom và kiểm thử đơn vị chỉ xác minh tính nhất quán cài đặt logic và hành vi tương tác theo kịch bản lập trình sẵn; chúng không thay thế cho việc kiểm chứng bố cục trực quan trên trình duyệt thật và không phải là chỉ số Precision/Recall trên Ground Truth độc lập.

---

## 4.7 Giới hạn kỹ thuật của bản triển khai hiện tại

1. Chiến lược không có Danh mục còn giới hạn ở thuật toán tham lam và thứ tự nguồn: Cơ chế ghép đồ thị hai phía hiện ghép theo thứ tự điểm giảm dần, chưa cài đặt thuật toán tối ưu tổng trọng số toàn cục (như thuật toán Hungarian), và kết quả ghép lũy tiến từ ba nguồn trở lên có thể phụ thuộc vào thứ tự tệp nạp.
2. Nhận diện cột chủ yếu dựa trên tên tiêu đề: Bộ phát hiện ánh xạ cột chưa thực hiện kiểm tra phân bố kiểu dữ liệu mẫu ở các hàng dữ liệu bên dưới để phát hiện trường hợp tiêu đề cột bị đặt sai hoàn toàn.
3. Cấu hình hồ sơ nguồn và duyệt trùng chưa có giao diện riêng: Các thông số bối cảnh nguồn như mã cửa hàng, loại mã sản phẩm, quy ước định dạng ngày và nhãn không hoàn trả hiện mới khai báo qua cấu hình lập trình hoặc đọc từ cột trong tệp; giao diện HITL hiện mới duyệt liên kết sản phẩm, chưa có luồng thao tác riêng để chọn bản ghi thắng trong nhóm nghi trùng khóa mạnh.
4. Chưa hỗ trợ bảng định mức thành phần Combo (BOM) và hoàn tiền một phần: 11 dòng Combo thiếu bảng định mức được giữ nguyên trạng thái chưa liên kết; trạng thái hoàn tiền một phần giữ chờ đối soát thay vì suy đoán số tiền hoàn.
5. Chưa đo tải quy mô lớn hàng chục nghìn dòng: Thuật toán so khớp chuỗi có độ phức tạp $O(|Q| \times |C|)$ trên trình duyệt phù hợp với quy mô cửa hàng vừa và nhỏ, cần bổ sung cơ chế chặn lọc ứng viên bằng kỹ thuật phân khối Blocking, băm nhạy cục bộ LSH hoặc xử lý nền qua Web Worker nếu mở rộng quy mô danh mục lên hàng chục nghìn mã.
