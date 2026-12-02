# TÀI LIỆU THỐNG NHẤT MỤC TIÊU NGHIÊN CỨU & ĐỊNH HƯỚNG BÁO CÁO GVHD

**Đề tài KLTN:** Thiết kế và đánh giá hệ thống tích hợp và kiểm soát chất lượng dữ liệu bán hàng đa nguồn  
**Sinh viên thực hiện:** Trần Thanh Huy (`23520649`) & Phạm Anh Quốc (`23521307`)  
**Giảng viên hướng dẫn:** ThS. Tạ Việt Phương  
**Mục đích tài liệu:** Hai thành viên thống nhất đúng một trục mục tiêu nghiên cứu, đồng bộ thông số giữa phần đặc tả nghiệp vụ với mã nguồn thực tế, và làm căn cứ báo cáo tiến độ với GVHD.

---

## 1. Thực chất bài toán nhóm đang giải quyết (minh họa bằng chính dữ liệu của nhóm)

Trong bán lẻ sách đa kênh, khi tải file Excel/CSV đơn hàng từ **Shopee**, **Lazada**, **TikTok Shop** và phần mềm **POS** về để tổng hợp doanh thu và cập nhật tồn kho vào Danh mục chuẩn (`Danh_Muc_Sach_Master`), người bán gặp ba nhóm vấn đề khiến việc ghép bằng Excel thủ công rất dễ sai số:

1. **Khác biệt cấu trúc bảng và định dạng dữ liệu:**
   - File Shopee có 44 cột, TikTok Shop 38 cột, Lazada 34 cột, POS 10 cột; cùng chỉ ngày đặt hàng nhưng Shopee gọi là `Thời gian đặt hàng`, TikTok dùng `Created Time`, Lazada dùng `createdAt`, POS dùng `Sale Date`.
   - Ngay trong cùng một file xuất, cột ngày trộn lẫn chuỗi chuẩn (`2025-07-04 08:17:00`), số serial Excel (`45869.65417`), chữ tiếng Việt (`ngày 7 tháng 7 năm 2025`), ngày mơ hồ (`07/11/2025` có thể hiểu là 07/11 hoặc 11/07) và cả ngày lỗi không tồn tại (`2025-07-32` ở đơn `POS-2025-005`).
   - Cùng mang tên cột tiền nhưng ý nghĩa tài chính khác nhau: trên TikTok Shop, đơn *Spy x Family - Tập 1* có tiền sản phẩm sau giảm giá (`SKU Subtotal After Discount`) là `67.500 ₫`, còn cột tổng thanh toán (`Order Amount`) là `98.175 ₫` vì đã cộng thêm phí ship và thuế. Cộng nhầm cột tổng đơn sẽ đội doanh thu bán sách.
2. **Mất chuẩn mã định danh và dễ ghép nhầm biến thể sách:**
   - Nhiều nguồn không dùng mã ISBN chuẩn mà dùng mã nội bộ của shop; một số mã 13 chữ số bị sai checksum (ví dụ `9786042005269`) hoặc mã đơn 18 chữ số trên TikTok Shop (`580220600000000900`) bị Excel làm tròn mất các chữ số cuối.
   - Tên sách chỉ cần lệch một thông tin nhỏ về **số tập**, **kiểu bìa (bìa mềm/bìa cứng)**, **lần tái bản** hoặc **Combo** (ví dụ: *Đắc Nhân Tâm (Tái bản 2025) – Bìa mềm* hay *Spy x Family - Tập 1* có dòng bán lẻ và dòng `Variation = Combo`) thì đã là hai mặt hàng khác nhau về giá và tồn kho. Nếu chỉ so khớp tên mờ thông thường rất dễ gộp sai.
3. **Nhiễu trạng thái giao dịch và trùng lặp bản ghi:**
   - Đơn Shopee `250712RSTKJXY` (*Hoàng Tử Bé*) có trạng thái giao hàng là `'Đã giao'` nhưng cột `Trạng thái Trả hàng/Hoàn tiền` lại ghi `'Đã hoàn tiền'` (`77.280 ₫`). Nếu chỉ lọc theo cột trạng thái chính sẽ hạch toán nhầm tiền hàng đã hoàn.
   - Nhiều file xuất theo kỳ có thể lặp lại cùng một dòng giao dịch hoặc chứa dòng giá `0 ₫` / số lượng thập phân (`1.5`), đòi hỏi cơ chế giữ chờ kiểm soát thay vì tự ý cộng hoặc tự ý xóa.

---

## 2. Mục tiêu khóa luận và Trục 3 Câu hỏi nghiên cứu (RQ1 – RQ2 – RQ3)

Thay vì dừng ở một công cụ ghép file Excel đơn giản, **mục tiêu trọng tâm của khóa luận** là *xây dựng quy trình tích hợp dữ liệu bán sách đa nguồn chạy hoàn toàn trên trình duyệt (để giữ bí mật dữ liệu doanh nghiệp), kết hợp đối chiếu thực thể nhiều tầng có ràng buộc ngành sách với xác nhận của con người (HITL) và đo lường định lượng hiệu quả qua 3 câu hỏi nghiên cứu*:

| Câu hỏi nghiên cứu | Trọng tâm giải quyết trong khóa luận | Cách làm cụ thể trong hệ thống | Chỉ số đo lường & Đánh giá |
| :--- | :--- | :--- | :--- |
| **RQ1: Chuẩn hóa & Ánh xạ lược đồ đa nguồn** | Làm sao đưa 4 cấu trúc bảng khác nhau và dữ liệu bẩn (ngày, số, mã, bảng ngang) về cùng lược đồ chuẩn mà không sửa sai dữ liệu vốn đúng? | Từ điển ánh xạ tên cột ưu tiên ngữ nghĩa + tách biệt tiền dòng/tổng đơn (`fieldMapping.js`); 7 nhóm chuẩn hóa có lưu bằng chứng ngày `dateEvidence` (`normalize.js`), tuyệt đối không ép ngày mơ hồ hay điền `0` vào ô trống. | Precision / Recall / F1 ánh xạ cột; tỷ lệ chuẩn hóa đúng và tỷ lệ sửa sai giá trị vốn đúng (`0%`). |
| **RQ2: Đối chiếu thực thể nhiều tầng cho ngành sách** *(Trọng tâm nghiên cứu)* | Ghép 3 tầng + luật ngành sách + HITL có chính xác và đầy đủ hơn chỉ khớp mã hoặc chỉ khớp tên mờ không? Từng tầng đóng góp bao nhiêu? | **Tầng 1:** Khớp mã định danh theo phạm vi nguồn; **Tầng 2:** Bảng quy đổi mã nội bộ (`Crosswalk`); **Tầng 3:** So khớp tên `Token-Sort` kèm hàng rào loại trừ xung đột Tập/Bìa/Ngôn ngữ/Combo (`bookMatching.js`) và biên cạnh tranh `> 5` điểm; ca nghi ngờ (`70%–90%`) chuyển sang người dùng duyệt HITL. | Precision, Recall, F1, số ca ghép sai (`FP`), tỷ lệ cần duyệt (`Review Rate`) qua đối chứng Baseline & Ablation + Bootstrap. |
| **RQ3: Kiểm soát chất lượng lên Báo cáo & Tồn kho** | Việc lọc lỗi trạng thái, trùng lặp và chuẩn hóa ảnh hưởng ra sao đến độ tin cậy của doanh thu đủ điều kiện và đề xuất tồn kho? | 16 luật kiểm tra 6 nhóm lỗi (`qualityRules.js`), gộp tín hiệu giao–hoàn để loại đơn hủy/hoàn, giữ chờ cặp trùng khóa mạnh (`DUPLICATE_REVIEW`), báo cáo tách phần chưa phân bổ (`CHUA_PHAN_BO`) và chỉ trừ tồn đầu kỳ trên đơn hoàn thành đã khớp chuẩn. | Sai số tuyệt đối trung bình (**MAE**) doanh thu theo kênh/sản phẩm/tháng và cân đối kiểm toán trước vs. sau xử lý. |

---

## 3. Thống nhất lại thông số giữa đặc tả của Huy và mã nguồn thực tế

Quá trình rà soát cho thấy bộ Excel đặc tả của Huy (`Business_Rules_v3.xlsx`, `Crosswalk_v3.xlsx`, `Đặc tả.docx`) có khung phân tích rất tốt nhưng vài con số nháp ban đầu bị lệch với code đang chạy. Hai thành viên thống nhất **chuẩn chung duy nhất** từ nay trở đi:

| Hạng mục | Bản nháp Excel cũ | Thống nhất theo hệ thống đang chạy (áp dụng vào Báo cáo KLTN) |
| :--- | :--- | :--- |
| **Ngưỡng đối chiếu mặc định** | `>= 0.95` tự khớp; `0.80–0.95` chờ duyệt | **`>= 90%`** (và hơn ứng viên thứ hai `> 5` điểm, không xung đột biến thể sách) $\rightarrow$ Tự động khớp; **`70% đến < 90%`** (hoặc thiếu thông tin tập/bìa) $\rightarrow$ Chờ duyệt HITL; **`< 70%`** $\rightarrow$ Giữ chưa liên kết. |
| **Lược đồ dữ liệu đầu ra** | 20 trường chuẩn lõi | Lõi 20 trường nghiệp vụ được mở rộng kèm cột dữ liệu gốc và truy vết kiểm toán thành **41 cột CSV** + **5 sheet Excel báo cáo** + **3 sheet Excel tồn kho**. |
| **Kế thừa vào báo cáo KLTN** | Nằm rời trong các file Excel/Word | Gộp trực tiếp **Ma trận ánh xạ 4 kênh**, **Bảng quy tắc nghiệp vụ `BR`** (đã chỉnh ngưỡng `70%–90%`) vào **Chương 3**, và **5 Bảng đặc tả Use Case `UC-01`–`UC-05`** vào **Chương 4**. |
| **Nguồn tài liệu Chương 2** | Chưa có bài báo trích dẫn | Hệ thống **9 bài báo học thuật (1996–2025)** từ 4 nền tảng (`Rahm & Bernstein 2001`, `Wang & Strong 1996`, `FEVER 2010`, `Magellan 2016`) đến 5 công trình hiện đại (`DeepMatcher 2018`, `Ditto 2020`, `Valentine 2021`, `CleanML 2021`, `Peeters et al. LLM EM EDBT 2025`) + 3 đặc tả sàn/sách + 3 tài liệu UIT (`[1]`–`[15]`). |

---

## 4. Lộ trình thực hiện báo cáo lại Thầy Phương vào tuần tới

1. **Hoàn tất gán nhãn bộ Ground Truth 266 dòng (Ưu tiên số 1):**
   - Nhóm đã chạy hệ thống trên cả bộ `266` dòng lẫn tập đánh giá `book-challenge-v1` (`154` dòng), chụp đầy đủ bộ ảnh giao diện thực tế (`Hình 4.5`–`4.14` và `Hình 5.1`–`5.2`, `5.4`) và hoàn thành **1 phiên duyệt HITL người thật** (`47,33 giây`, `6,76 giây/ca`, F1 đạt `99,14%`, MAE sản phẩm giảm về `23.787,88 ₫`, lưu tại `outputs/challenge-benchmark-2026-11-19/hitl-session-2026-12-01.json`).
   - Tiếp theo, hai thành viên tự điền độc lập nhãn chuẩn cho **266 dòng** trên hai tệp Excel (`Phieu_Gan_Nhan_GT_266_Dong_ReviewerA_Quoc.xlsx` và `ReviewerB_Huy.xlsx`), sau đó chạy `npm run gt:import-excel` và `npm run gt:compare` để có hệ số đồng thuận **Cohen's kappa** và biên bản phân xử chính thức.
2. **Đánh giá bổ sung ngoài nhóm / dữ liệu thực tế ẩn danh (nếu tiếp cận được):**
   - Nếu xin được log xuất đơn hàng thật đã xóa thông tin khách hàng từ một nhà sách, nhóm chạy đối chiếu kiểm nghiệm bổ sung ngoài hai benchmark mô phỏng `book-pilot-v1` và `book-challenge-v1`.
