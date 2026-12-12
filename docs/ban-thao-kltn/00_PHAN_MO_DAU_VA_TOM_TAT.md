# Lời cảm ơn

Nhóm thực hiện đề tài xin gửi lời cảm ơn chân thành đến Ban Giám hiệu Trường Đại học Công nghệ Thông tin, Đại học Quốc gia TP.HCM và quý Thầy, Cô Khoa Hệ thống Thông tin đã tận tình giảng dạy, truyền đạt kiến thức chuyên môn và tạo điều kiện thuận lợi cho nhóm trong suốt thời gian học tập và nghiên cứu.

Đặc biệt, nhóm xin bày tỏ lòng biết ơn sâu sắc đến ThS. Tạ Việt Phương, giảng viên hướng dẫn trực tiếp đề tài, đã luôn theo sát, góp ý thẳng thắn về phương pháp thực nghiệm, thiết kế Ground Truth và cấu trúc khoa học của khóa luận.

# Danh mục từ viết tắt

| Từ viết tắt | Thuật ngữ đầy đủ | Giải nghĩa áp dụng trong khóa luận |
| :--- | :--- | :--- |
| API | Application Programming Interface | Giao diện lập trình ứng dụng |
| BOM | Bill of Materials | Bảng định mức thành phần cấu tạo Combo hoặc bộ sách |
| CSV | Comma-Separated Values | Định dạng tệp văn bản phân tách trường bằng dấu phẩy |
| DMY | Day-Month-Year | Định dạng ngày tháng năm |
| DQ | Data Quality | Chất lượng dữ liệu |
| FN | False Negative | Âm tính giả (bỏ sót liên kết đúng trong Danh mục chuẩn) |
| FP | False Positive | Dương tính giả (liên kết sai sản phẩm hoặc nhận nhầm sách ngoài danh mục) |
| FR | Functional Requirement | Nhóm yêu cầu chức năng của hệ thống (từ FR1 đến FR8) |
| HITL | Human-in-the-Loop | Cơ chế có con người xác nhận và phản hồi trong vòng lặp xử lý |
| ISBN | International Standard Book Number | Mã số sách tiêu chuẩn quốc tế |
| ISO | International Organization for Standardization | Tổ chức Tiêu chuẩn hóa Quốc tế (chuẩn ngày giờ ISO 8601) |
| JSON | JavaScript Object Notation | Định dạng trao đổi dữ liệu có cấu trúc khóa và giá trị |
| KPI | Key Performance Indicator | Chỉ số đo lường hiệu quả hoạt động |
| MAE | Mean Absolute Error | Sai số tuyệt đối trung bình dùng đánh giá chênh lệch báo cáo (RQ3) |
| MDY | Month-Day-Year | Định dạng tháng ngày năm |
| NCC | Nhà cung cấp | Mã hoặc tên đơn vị cung cấp hàng hóa |
| NFC | Normalization Form Canonical Composition | Dạng chuẩn hóa dựng sẵn tổ hợp ký tự Unicode cho tiếng Việt |
| NXB | Nhà xuất bản | Đơn vị xuất bản ấn phẩm sách |
| POS | Point of Sale | Hệ thống quản lý bán hàng tại quầy hoặc cửa hàng trực tiếp |
| RQ | Research Question | Câu hỏi nghiên cứu trọng tâm của khóa luận (RQ1, RQ2 và RQ3) |
| SKU | Stock Keeping Unit | Mã đơn vị quản lý tồn kho hoặc mã hàng hóa nội bộ |
| TF-IDF | Term Frequency-Inverse Document Frequency | Phương pháp biểu diễn trọng số từ ngữ theo tần suất nghịch đảo tài liệu |
| TN | True Negative | Âm tính đúng (giữ đúng trạng thái không liên kết với sách ngoài danh mục) |
| TP | True Positive | Dương tính đúng (liên kết chính xác mã thực thể mục tiêu) |
| UTF-8 | 8-bit Unicode Transformation Format | Bảng mã hóa ký tự Unicode phổ biến hỗ trợ đầy đủ tiếng Việt |

# Tóm tắt khóa luận

Hoạt động bán sách đa kênh tại cửa hàng POS và các sàn thương mại điện tử Shopee, Lazada, TikTok Shop tạo ra nhiều tệp đơn hàng có tên cột, định dạng ngày tháng, quy ước tiền tệ, trạng thái giao nhận hoặc hoàn trả và hệ thống mã sản phẩm không đồng nhất. Khi tổng hợp thủ công bằng bảng tính, việc nhầm lẫn cột tổng thanh toán đơn (đã gồm phí vận chuyển) với tiền hàng của dòng sản phẩm, gộp nhầm các ấn bản sách có tên gần giống như khác số tập, kiểu bìa, lần tái bản hoặc Combo, hay hạch toán cả đơn đã hoàn tiền và dòng nhập lặp gây sai lệch trực tiếp cho báo cáo doanh thu và tồn kho.

Khóa luận thiết kế, xây dựng và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn chạy hoàn toàn trên trình duyệt bằng React và Vite. Hệ thống thực hiện sáu bước xử lý khép kín gồm: nhận diện và ánh xạ cột đa kênh kết hợp chuẩn hóa bảy nhóm giá trị kèm bằng chứng độ tin cậy ngày tháng; kiểm soát chất lượng bằng 16 quy tắc thuộc 6 nhóm lỗi, tách rạch ròi 3 mức xử lý an toàn và đánh giá chất lượng đầu ra theo mô hình bảng điểm 5 chiều (Hợp lệ, Thời gian, Ngữ nghĩa, Duy nhất và Sẵn sàng phân bổ sản phẩm trên thang từ 0% đến 100%); đối chiếu thực thể theo bốn chiến lược tùy chọn với quy trình ba tầng (khớp mã định danh theo phạm vi nguồn, tra bảng quy đổi Crosswalk và so khớp tên mờ có hàng rào ràng buộc ngành sách); giao diện duyệt HITL hỗ trợ xuất biên bản JSON và xuất Crosswalk tích lũy dạng CSV cho kỳ tiếp theo; cùng báo cáo doanh thu đủ điều kiện và đề xuất tồn sau bán.

Về kiểm chứng kỹ thuật, bộ kiểm thử tự động trên Vitest đạt 250/250 ca kiểm thử thuộc 20 tệp kiểm thử với 0 lỗi và 0 cảnh báo phân tích tĩnh khi chạy oxlint trên 93 tệp nguồn. Trên bộ dữ liệu thử thách tổng hợp có đối chứng book-challenge-v1 (gồm 154 truy vấn đánh giá thuộc 24 họ sách và 6 sách ngoài danh mục, tách hoàn toàn khỏi 12 họ sách phát triển), cấu hình kết hợp nhiều tầng đạt F1 = 96,89% (Precision = 100,00%, Recall = 93,97%, 0 dương tính giả) trước HITL, vượt trội có ý nghĩa so với đối chiếu mã chính xác đơn thuần (+60,27 điểm phần trăm, khoảng tin cậy Bootstrap 95% từ 58,00 đến 62,32 điểm phần trăm) và chứng minh rõ đóng góp của Crosswalk (+30,99 điểm phần trăm) cùng ràng buộc miền sách (+4,91 điểm phần trăm). Khi thực hiện phiên duyệt HITL người thật trên 7 đề xuất chờ xác nhận trong 47,33 giây (6,76 giây mỗi ca), F1 tăng lên 99,14%, sai số MAE phân bổ sản phẩm giảm thêm 61,2% (từ 61.363,64 ₫ xuống 23.787,88 ₫) và điểm chất lượng đầu ra 5 chiều tăng từ mức cơ sở 58,8% lên 90,7% (tương tự tăng từ 59,0% lên 97,7% trên bộ 266 dòng mô phỏng 4 sàn). Khóa luận nêu rõ phạm vi thực nghiệm hiện tại vẫn sử dụng dữ liệu mô phỏng và tổng hợp có kiểm soát do chưa thu thập được dữ liệu giao dịch doanh nghiệp thật.

# Abstract

Multi-channel retail operations generate heterogeneous sales exports whose schemas, date and numeric representations, order statuses, and product identifiers vary across POS and marketplaces. To address header mis-mapping, variant conflation in book retail, and revenue distortion from cancellations or duplicate imports, this thesis designs and evaluates a client-side multi-source sales data integration and quality management system. The pipeline combines six quality-rule groups, a 5-dimension output Data Quality Scorecard (0-100% across validity, timeliness, semantic consistency, uniqueness, and entity-allocation readiness grounded in Wang & Strong and ISO/IEC 25012), a Strategy-Pattern three-tier entity resolution engine with book-domain guards, Human-in-the-Loop (HITL) verification with closed-loop learned Crosswalk export, and contract-audited revenue and inventory reporting. Verification achieves 250/250 passing tests across 20 test suites with zero lint issues. On the held-out challenge benchmark book-challenge-v1 (154 evaluation queries from 24 held-out families plus 6 out-of-catalog titles), Hybrid reaches 100.00% precision and 96.89% F1 pre-HITL. In an operational HITL session resolving all 7 pending proposals in 47.33 s (6.76 s/decision), post-HITL F1 increases to 99.14%, product-level MAE drops by 61.2% (61,363.64 to 23,787.88 VND), and the 5-dimension Data Quality Scorecard improves from 58.8% raw baseline to 90.7% (and from 59.0% to 97.7% on the 266-row 4-channel audit dataset). Because real enterprise transaction logs remain unavailable, findings are explicitly scoped to controlled synthetic and simulated multi-channel datasets.
