# Chương 1 Mở đầu

Khóa luận thực hiện đề tài “Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn” (tiếng Anh: “Design and evaluation of a multi-source sales data integration and data quality management system”) theo Quyết định giao đề tài số `1264/QĐ-ĐHCNTT` ngày `07/10/2026` của Trường Đại học Công nghệ Thông tin – ĐHQG-HCM, tuân thủ quy định hình thức trình bày khóa luận của Khoa Hệ thống Thông tin [1], [2] và khung mục tiêu nghiên cứu tại đề cương chi tiết [3]. Chương này trình bày bối cảnh bài toán, động cơ nghiên cứu, mục tiêu, ba câu hỏi nghiên cứu cốt lõi, phạm vi áp dụng trên ngành hàng sách, phương pháp tiếp cận và cấu trúc tổng thể của báo cáo.

## 1.1 Bài toán nghiên cứu

Một đơn vị bán lẻ có thể bán hàng tại cửa hàng, trên website và trên nhiều sàn thương mại điện tử. Để tổng hợp hoạt động bán hàng, đơn vị cần kết hợp dữ liệu giao dịch với danh mục sản phẩm và các bảng tham chiếu. Tuy nhiên, các nguồn có thể biểu diễn cùng thông tin bằng những tên cột, mã sản phẩm, định dạng số, ngày tháng và trạng thái khác nhau. Việc nối các tệp theo tên cột hoặc mã nhìn giống nhau có thể tạo ra liên kết và tổng hợp không phù hợp với ý nghĩa nghiệp vụ.

Khóa luận nghiên cứu quá trình chuyển các bảng bán hàng không đồng nhất về một mô hình dữ liệu thống nhất, đồng thời giữ thông tin nguồn và các trường hợp chưa đủ căn cứ xử lý. Hệ thống cần trả lời ba vấn đề liên tiếp: cột nào và giá trị nào tương ứng với schema đích; bản ghi sản phẩm nào thuộc cùng một thực thể; dữ liệu sau xử lý ảnh hưởng như thế nào đến các báo cáo quản trị đã xác định.

Trong tình huống minh họa do nhóm đặt ra, một cửa hàng bán sách sử dụng mã nội bộ `BOOK-A17`, trong khi danh mục chuẩn dùng mã `ED-001`. Một nguồn khác thiếu mã nhưng có tên gần giống. Ngoài ra, một tên tác phẩm có thể xuất hiện ở bìa mềm, bìa cứng hoặc các tập khác nhau. Bài toán vì vậy cần xử lý cả khác biệt định dạng, quan hệ mã và ràng buộc định danh sản phẩm. Các ví dụ trên đóng vai trò là tình huống minh họa cho bài toán thiết kế kỹ thuật của khóa luận, không phải số liệu thống kê từ khảo sát thị trường.

## 1.2 Động cơ và ý nghĩa của đề tài

Nếu ánh xạ sai đơn giá thành tổng thanh toán, kết quả tính tiền có thể sai dù dữ liệu đọc được thành công. Nếu gộp hai ấn bản khác nhau chỉ vì tên tương đồng, báo cáo theo sản phẩm và đề xuất tồn kho có thể phân bổ sai. Nếu trạng thái chưa xác định bị coi là hoàn thành, tổng giá trị bán có thể khác kết quả mong đợi theo quy tắc quản trị của đơn vị.

Đề tài tập trung xây dựng một quy trình xử lý có thể giải thích và kiểm tra được. Mỗi quyết định cần chỉ ra dữ liệu nguồn, quy tắc áp dụng, kết quả chuẩn hóa hoặc ứng viên liên kết, cùng những điều kiện chưa được đáp ứng. Giá trị thực tiễn dự kiến là giảm thao tác đối soát bảng tính trong phạm vi được hỗ trợ. Hiệu quả của quy trình được kiểm chứng thông qua bộ tiêu chí và giao thức thực nghiệm định lượng ở Chương 5 thay vì chỉ đánh giá qua tính năng giao diện.

## 1.3 Mục tiêu nghiên cứu

Mục tiêu tổng quát là thiết kế, xây dựng và đánh giá hệ thống hỗ trợ tích hợp dữ liệu bán hàng từ các nguồn có cấu trúc và cách biểu diễn không đồng nhất, tạo dữ liệu có nguồn gốc rõ ràng cho các báo cáo quản trị cơ bản.

Các mục tiêu cụ thể gồm xác định schema đích và hợp đồng dữ liệu nguồn; xây dựng quy tắc ánh xạ và chuẩn hóa; đối chiếu thực thể theo mã, Crosswalk và độ tương đồng tên có xét ràng buộc nghiệp vụ; hỗ trợ người dùng duyệt các liên kết chưa chắc chắn; phát hiện một số vấn đề chất lượng dữ liệu; và đánh giá đầu ra so với Ground Truth được xác lập độc lập.

## 1.4 Câu hỏi nghiên cứu

**RQ1:** Hệ thống đạt hiệu quả như thế nào trong việc ánh xạ và chuẩn hóa dữ liệu bán hàng không đồng nhất từ nhiều nguồn?

RQ1 được đánh giá ở hai mức: sự đúng đắn của quan hệ cột nguồn–trường đích và sự đúng đắn của giá trị sau biến đổi. Số thao tác chuẩn hóa được thực hiện là thống kê hoạt động; để kết luận đúng cần đối chiếu các quan hệ và giá trị mong đợi đã gán nhãn.

**RQ2:** Phương pháp đối chiếu thực thể nhiều tầng có cải thiện khả năng liên kết sản phẩm so với exact matching đơn giản hay không?

RQ2 so sánh các phương pháp trên cùng dữ liệu, danh mục và tập nhãn. Kết quả gồm liên kết đúng, liên kết sai, bỏ sót, trường hợp ngoài danh mục và công việc duyệt thủ công. Một phương pháp liên kết nhiều dòng hơn chỉ được coi là cải thiện khi chất lượng liên kết và chi phí duyệt được đánh giá theo tiêu chí đã xác định. Bên cạnh đối chứng khớp chính xác theo mã (Exact-only), khóa luận bổ sung cấu hình chỉ so khớp xấp xỉ theo tên (Fuzzy-only) và các cấu hình cắt bỏ thành phần (Ablation) nhằm phân tách rõ đóng góp của từng tầng đối chiếu.

**RQ3:** Việc tích hợp và kiểm soát chất lượng dữ liệu có làm giảm sai lệch trong các báo cáo quản trị cơ bản hay không?

RQ3 yêu cầu xác định trước báo cáo nào cần tính, đơn vị và kỳ tổng hợp, các dòng được đưa vào hoặc giữ chờ, rồi so sánh với kết quả đúng. Khóa luận dự kiến đánh giá giá trị bán đủ điều kiện theo kênh và phân bổ số lượng/giá trị theo sản phẩm (gọi tắt là giá trị bán đủ điều kiện hay doanh thu sản phẩm đủ điều kiện theo snapshot, chưa bao gồm báo cáo lợi nhuận hoặc đối soát quyết toán đầy đủ với sàn).

## 1.5 Đối tượng và phạm vi nghiên cứu

### 1.5.1 Đối tượng dữ liệu và người dùng

Đối tượng nghiên cứu là các bảng dữ liệu bán hàng có cấu trúc, danh mục sản phẩm và các bảng tham chiếu phục vụ tích hợp. Người dùng hướng đến là cá nhân hoặc đơn vị bán lẻ cần tổng hợp dữ liệu từ nhiều hệ thống mà hiện phải đối chiếu thủ công.

Trong khóa luận, đa kênh được dùng để mô tả các nơi phát sinh hoạt động bán như cửa hàng và sàn thương mại điện tử. Đa nguồn được dùng để mô tả các hệ thống hoặc tập dữ liệu cung cấp đầu vào, gồm tệp đơn hàng, POS, danh mục và Crosswalk. Một kênh có thể cung cấp nhiều loại báo cáo. Một nguồn có thể xuất nhiều tệp theo kỳ. Số tệp vì vậy không tự chứng minh mức độ không đồng nhất của dữ liệu.

### 1.5.2 Phạm vi ngành hàng và mức định danh

Hệ thống hướng đến kiến trúc có thể cấu hình cho nhiều ngành bán lẻ, nhưng được triển khai và đánh giá trọng tâm trên ngành hàng sách nhằm tận dụng hệ thống quy tắc định danh và kiểm soát xung đột chuyên sâu; khả năng áp dụng cho ngành khác là định hướng thiết kế, chưa được coi là kết quả đã kiểm chứng.

Trong hệ thống, đơn vị định danh chuẩn là một bản ghi sản phẩm trong Danh mục sản phẩm chuẩn (Master Catalog, gọi tắt là Danh mục chuẩn hoặc Catalog) với khóa `canonicalEntityId`. Mục tiêu ứng dụng hướng tới cấp độ ấn bản hoặc biến thể bán lẻ (`Edition/Variant`), song việc đánh giá độ chính xác ở cấp độ này đòi hỏi cả Danh mục chuẩn lẫn tập nhãn tham chiếu (Ground Truth – GT) phải mô tả đầy đủ các thuộc tính phân biệt. Cùng tên tác phẩm chưa đủ căn cứ để kết luận cùng một sản phẩm bán lẻ; khi thiếu siêu dữ liệu (metadata), hệ thống không suy rộng liên kết theo mã thành kết luận xác minh ấn bản. Mức định danh được cố định xuyên suốt giao thức thực nghiệm trước khi tiến hành đo đạc.

Combo chỉ được phân rã khi có bảng thành phần và số lượng tương ứng. Việc phân bổ giá trị cho từng sách còn cần quy tắc riêng. Nếu thiếu thông tin, hệ thống giữ dòng Combo để đối soát. Đây là giới hạn thông tin đầu vào, không phải cơ sở để tự suy ra thành phần từ tên gần giống.

### 1.5.3 Phạm vi chức năng

Phạm vi chính gồm nhận diện và ánh xạ cột, chuẩn hóa bảy nhóm đối tượng trong đề cương, kiểm tra sáu nhóm vấn đề dữ liệu, đối chiếu thực thể, duyệt liên kết chưa chắc chắn, tích hợp và xuất dữ liệu. Các báo cáo được tạo từ dữ liệu tích hợp theo điều kiện công bố rõ ràng.

Đầu ra chính là tập dòng dữ liệu đã tích hợp kèm truy vết và trạng thái xử lý. Dòng chưa liên kết, hủy/hoàn hoặc nghi trùng vẫn cần được giữ. Việc không đưa một dòng vào một chỉ tiêu tổng hợp không đồng nghĩa xóa dòng đó khỏi dữ liệu xuất.

Đề xuất tồn cuối từ tồn đầu và số lượng bán là chức năng bổ sung. Nó phụ thuộc mức định danh, phạm vi kho, kỳ dữ liệu và quy tắc xử lý trùng. Chức năng này chưa tự biến hệ thống thành một sổ kho đầy đủ có nhập hàng, chuyển kho và hoàn nhập.

### 1.5.4 Phạm vi dữ liệu thực nghiệm

Nghiên cứu sử dụng dữ liệu tổng hợp có kiểm soát dựa trên cấu trúc bán lẻ và metadata sản phẩm có nguồn rõ ràng. Dữ liệu được tạo cùng đáp án ban đầu, sau đó biểu diễn thành các nguồn khác nhau và bổ sung các sai lệch được ghi nhận. Dữ liệu shop thực đã ẩn danh được bổ sung nếu có quyền tiếp cận và sử dụng.

Trong khóa luận, các bộ dữ liệu mô phỏng được phân biệt rõ với dữ liệu giao dịch thực tế của doanh nghiệp. Đồng thời, tài liệu đặc tả giao diện lập trình (API) và tài liệu hướng dẫn xuất tệp của các sàn thương mại điện tử được ghi nhận đúng theo loại nguồn; cấu trúc trả về của API không mặc nhiên đồng nhất với định dạng tệp Excel xuất thực tế tại thị trường Việt Nam.

## 1.6 Phương pháp nghiên cứu

Nhóm khảo sát bốn công trình nghiên cứu học thuật cốt lõi gắn trực tiếp với các mục tiêu nghiên cứu của khóa luận: phân loại đối chiếu lược đồ tự động [TL1], khung chất lượng dữ liệu hướng người tiêu thụ [TL9], đánh giá thực nghiệm đối chiếu thực thể trên dữ liệu thư mục sách và sản phẩm thương mại điện tử [TL11], và hệ thống quản trị quy trình ghép cặp thực thể đầu–cuối kèm vòng lặp xác nhận [TL12], đồng thời đối chiếu tài liệu nguồn của các sàn với các trường dữ liệu cần hỗ trợ. Từ đó nhóm đặc tả schema đích, quy tắc nghiệp vụ và bộ kiểm tra chất lượng. Hệ thống thử nghiệm là phương tiện triển khai và kiểm chứng các quy tắc.

Nhóm xây dựng Ground Truth cho ánh xạ/chuẩn hóa, liên kết sản phẩm và kết quả báo cáo. Hai thành viên duyệt chéo các trường hợp khó, lưu căn cứ và giải quyết bất đồng trước khi khóa nhãn. Các trường hợp không đủ thông tin được giữ riêng, báo độ bao phủ nhãn và không bị ép thành đáp án đúng/sai.

Thực nghiệm sử dụng dữ liệu và cấu hình có phiên bản; tách dữ liệu chỉnh quy tắc/ngưỡng khỏi dữ liệu đánh giá cuối. Các phương pháp được so sánh trên cùng điều kiện. Kết quả tự động và kết quả sau duyệt người dùng được báo riêng; người duyệt không được xem đáp án của tập test trong khi thực hiện thao tác đo.

## 1.7 Đóng góp dự kiến

Đóng góp dự kiến của khóa luận gồm bộ đặc tả dữ liệu và quy tắc tích hợp cho trường hợp bán sách đa nguồn; hệ thống triển khai quy trình có truy vết và cơ chế duyệt liên kết; bộ dữ liệu thực nghiệm cùng hướng dẫn Ground Truth; và phân tích thực nghiệm trả lời ba RQ.

Đóng góp trọng tâm của khóa luận nằm ở việc đặc tả hình thức hóa bài toán, kết hợp các ràng buộc nghiệp vụ đặc thù của ngành sách vào quy trình đối chiếu đa tầng và kiểm chứng thực nghiệm một cách có hệ thống trong phạm vi dữ liệu đã xác định.

## 1.8 Cấu trúc khóa luận

Chương 2 trình bày khái niệm và các nghiên cứu liên quan. Chương 3 đặc tả phương pháp tích hợp và Ground Truth. Chương 4 mô tả phân tích, thiết kế và triển khai hệ thống. Chương 5 trình bày thiết kế thực nghiệm, kết quả và phân tích sai. Chương 6 đưa ra kết luận theo từng RQ, các hạn chế và hướng phát triển.
