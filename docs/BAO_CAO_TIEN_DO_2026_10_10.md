# Báo cáo tiến độ khóa luận tốt nghiệp

**Đề tài:** Hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn  
**Cán bộ hướng dẫn:** ThS Tạ Việt Phương  
**Sinh viên:** Trần Thanh Huy – 23520649; Phạm Anh Quốc – 23521307  
**Ngày cập nhật:** 10/10/2026

## 1 Tình trạng chung

Nhóm đã xây dựng được bản thử nghiệm hệ thống cho ngành sách, từ nạp file đa nguồn đến chuẩn hóa, liên kết sản phẩm, cảnh báo chất lượng, duyệt liên kết và xuất dữ liệu. Hiện nhóm đang ở **giai đoạn 3 xây dựng và thử nghiệm hệ thống**, đồng thời tiếp tục hoàn thiện **giai đoạn 2 về quy tắc nghiệp vụ và Ground Truth**. Chưa hoàn tất thực nghiệm trả lời ba câu hỏi nghiên cứu và chưa coi hệ thống hoàn thiện 100%.

Nhóm đã liên hệ xin dữ liệu FAHASA nhưng chưa được cung cấp dữ liệu giao dịch đầy đủ. Mẫu FAHASA chỉ dùng tham khảo cấu trúc. Thực nghiệm hiện sử dụng dữ liệu mô phỏng theo cấu trúc bán hàng; hướng này nằm trong phạm vi đề cương. Dữ liệu thực đã ẩn danh sẽ được bổ sung nếu có thể tiếp cận và được phép sử dụng.

## 2 Những phần đã thực hiện

- Bản ứng dụng React/Vite xử lý dữ liệu trong trình duyệt, hỗ trợ đọc Excel/CSV, nhận diện cột và cấu hình ngưỡng.
- Pipeline chuẩn hóa theo 7 nhóm trong đề cương: mã định danh, văn bản, số, thời gian, phân loại, cấu trúc và encoding. Encoding hiện phát hiện/cảnh báo dấu hiệu lỗi và xuất UTF-8, không tự suy đoán sửa nội dung.
- Đối chiếu theo Catalog qua mã, Crosswalk và fuzzy token-sort; các chế độ không có Catalog gồm Master Source, Bipartite greedy và Clustering. Không khẳng định greedy bảo đảm tối ưu toàn cục.
- Kiểm soát 6 nhóm chất lượng: cấu trúc, thực thể, giá trị, thời gian, ngữ nghĩa, kỹ thuật. Giữ truy vết nguồn và dữ liệu gốc.
- HITL cho đề xuất liên kết chưa chắc chắn: chấp thuận, từ chối và đổi quyết định; cập nhật lại KPI, dữ liệu và đầu ra xuất. Không gọi đây là Active Learning vì chưa có cơ chế học mô hình từ nhãn.
- Báo cáo quản trị cơ bản theo kênh và sản phẩm; loại dòng hủy/hoàn đã xác định hoặc không đủ điều kiện khỏi tổng giá trị sản phẩm. Chưa phải báo cáo doanh thu thuần kế toán/đối soát phí sàn.
- Xuất dữ liệu tích hợp với 33 cột, có tên/mã gốc, nguồn, số dòng nguồn, trạng thái/ nguyên nhân liên kết, điều kiện tính giá trị bán, giá gốc nguồn và giá tham chiếu. Làm giàu NCC/tác giả/giá bìa từ Master chỉ khi liên kết được xác lập; giữ metadata nguồn riêng.
- Đã sửa cảnh báo sai nguyên nhân Combo, diễn đạt hủy/hoàn, so giá giữa biến thể chưa tương thích và bộ đếm mã đơn/mã sản phẩm. Yêu cầu trả/hoàn giữ chờ, phân biệt với hoàn tất; mặc định ngày DD/MM, giữ ISO nội bộ và cảnh báo ngoại lệ MM/DD trong dữ liệu gốc.

## 3 Kết quả kiểm thử gần nhất

Nhóm rà soát bộ 5 file gồm danh mục 57 sách và 266 dòng giao dịch từ Shopee, POS, Lazada, TikTok Shop. Shopee có 44 cột, Lazada 34, TikTok 38, POS 10; chọn các trường liên quan theo phạm vi hệ thống, không dựa vào số cột để kết luận tính đầy đủ.

Một bộ quy tắc tường minh độc lập với các hàm xử lý của ứng dụng đã được viết để kiểm tra mapping và kết quả từng dòng. Với hợp đồng hiện hành, không có chênh lệch ở các trường được đối chiếu: số lượng, tiền, trạng thái, ngày theo quy ước, nguồn và liên kết theo mã/điều kiện Combo. Kết quả này xác nhận tính nhất quán của triển khai, chưa thay thế Ground Truth được duyệt về nghiệp vụ.

| Chỉ số lần chạy có Catalog | Kết quả |
| --- | ---: |
| Dòng giao dịch nạp | 266 |
| Dòng liên kết tự động theo mã | 255 |
| Dòng Combo giữ riêng | 11 |
| Đề xuất HITL | 0 |
| Dòng đủ điều kiện tính giá trị sản phẩm | 211 |
| Giá trị bán đủ điều kiện | 26.644.760 ₫ |

Exact và Multi-tier cùng liên kết 255/266 dòng, delta bằng 0. Bộ hiện chủ yếu chứa mã đã có trong Master nên chưa phù hợp để chứng minh cải thiện của tầng Fuzzy/Crosswalk. Tỷ lệ liên kết 96% làm tròn không phải precision hoặc accuracy.

Kiểm tra không có Catalog cho thấy Master Source Shopee tạo 71 đề xuất cần duyệt và Clustering tạo 5 đề xuất. Đã mô phỏng chấp thuận/từ chối một đề xuất từ chính bộ dữ liệu, xác nhận số liên kết/số cần duyệt cập nhật và tổng giá trị giao dịch không bị đổi do quyết định liên kết. Chưa dùng quyết định mô phỏng này làm nhãn đúng.

Bộ kiểm tra chức năng, dữ liệu và demo Excel có **162 test đạt trong 10 test files** sau khi sửa lỗi và bổ sung hồi quy. Test kiểm toán không ghi đè nhãn/ghi chú Ground Truth; có kiểm tra hash dữ liệu và khóa 266 dòng nhãn. Production build đạt; có cảnh báo bundle lớn. Lint không có lỗi chặn, còn cảnh báo hiện hữu cần dọn. Các kiểm tra bao gồm logic và render HTML tĩnh; kiểm thử tương tác trình duyệt đầy đủ và hiệu năng trên dữ liệu lớn chưa hoàn tất.

## 4 Phần còn thiếu và các phát hiện cần xử lý

- Tạm liên kết theo bản ghi sách trong danh mục và giữ biến thể nguồn, chưa xác minh SKU/ấn bản đầy đủ. Có ISBN xuất hiện với cả bìa cứng và bìa mềm nhưng Master chưa mô tả biến thể.
- Cần xác nhận 16 ngày slash mơ hồ và 11 ngày không tồn tại. Đã chọn DD/MM mặc định nhưng không tự xem ngày suy ra là nhãn đúng; bộ gốc còn MM/DD không mơ hồ. Báo cáo theo kỳ cần quy tắc riêng cho dòng chưa biết ngày đúng.
- Đã sửa metadata Master và tách giá gốc/giá bìa. Vẫn cần danh mục ấn bản, alias EAN và data dictionary xác minh vai trò NXB/phát hành/NCC đầy đủ.
- Có định hướng xét từng sách trong Combo, nhưng chưa thể tách 11 dòng Combo khi thiếu danh sách thành phần, số lượng và quy tắc phân bổ giá. Không tự tạo thành phần hoặc nhân đôi tiền.
- Có một cặp nghi trùng cần xác nhận; hệ thống chỉ cảnh báo, chưa tự trừ tiền và chưa có luồng duyệt loại trùng.
- Chưa có Ground Truth được nhóm duyệt cho bộ Huy, chưa có precision/recall/F1 hoặc sai số tổng báo cáo để trả lời RQ1–RQ3. Đã chuẩn bị bản nháp 266 dòng với các trường nhãn chính thức để trống và danh sách quyết định cần duyệt.

## 5 Đối chiếu kế hoạch đề cương

| Giai đoạn trong đề cương | Tình trạng hiện tại |
| --- | --- |
| 1 Chuẩn bị | Có đề cương/phạm vi ngành sách, đã liên hệ nguồn dữ liệu và có bộ mô phỏng thử luồng; chưa thu được giao dịch thực đầy đủ |
| 2 Xây dựng quy tắc | Có triển khai Crosswalk, chuẩn hóa, matching và quality rules; đặc tả nghiệp vụ cần chốt, Ground Truth chưa hoàn tất |
| 3 Xây dựng và thử nghiệm | Có hệ thống chạy được và kiểm thử chức năng; đang đối soát data, chưa hoàn tất so sánh với GT và phân tích thực nghiệm |
| 4 Hoàn thiện hệ thống và báo cáo | Bắt đầu soạn báo cáo/ghi chú; chưa hoàn tất hệ thống, chương thực nghiệm hoặc slide |
| 5 Tổng kết | Chưa thực hiện kiểm tra tổng kết và xác nhận cuối cùng |

## 6 Kế hoạch tiếp theo

1. Chốt data dictionary và hợp đồng đầu ra: khóa dòng, mức định danh, tiền, trạng thái, ngày, nghi trùng và phạm vi HITL.
2. Sửa lỗi còn lại khi kiểm thử UI; các lỗi cảnh báo/metadata đã phát hiện trong đợt kiểm toán đã được sửa và bổ sung hồi quy. Bổ sung dữ liệu thành phần Combo/ấn bản trước khi triển khai đầu ra tương ứng.
3. Huy và Quốc duyệt chéo Ground Truth; bổ sung bộ challenge có mã nội bộ/thiếu mã/lỗi tên, sách ngoài danh mục, biến thể dễ nhầm và các lỗi tiền/ngày/trạng thái có đáp án biết trước.
4. Đánh giá RQ1 bằng nhãn mapping/chuẩn hóa, RQ2 bằng Exact so với Multi-tier trước/sau HITL, RQ3 bằng sai số báo cáo so với tổng đúng độc lập. Ghi phiên bản dữ liệu và tách tập chỉnh ngưỡng khỏi tập test.
5. Hoàn tất kiểm thử UI, dữ liệu lớn, phân tích sai sót; cập nhật chương thực nghiệm và slide theo kết quả đo được.

**Nội dung xin ý kiến thầy:** Nhóm xin thầy góp ý về mức định danh sản phẩm sách/biến thể, định nghĩa giá trị bán dùng cho RQ3 và thiết kế Ground Truth/bộ challenge. Nhóm đề xuất tiếp tục thực nghiệm trên dữ liệu tổng hợp có kiểm soát theo đề cương trong khi tiếp tục tìm nguồn dữ liệu thực đã ẩn danh.
