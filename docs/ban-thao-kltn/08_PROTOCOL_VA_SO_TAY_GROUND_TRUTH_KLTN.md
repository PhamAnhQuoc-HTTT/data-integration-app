# Giao thức và Sổ tay Hướng dẫn Gán nhãn Ground Truth (Ngành sách)

Mã tài liệu: GT-PROTOCOL-BOOK-V2. Cập nhật ngày 19/11/2026, áp dụng thống nhất cho bản thảo khóa luận và đánh giá các câu hỏi nghiên cứu từ RQ1 đến RQ3.

Phạm vi sử dụng: Tài liệu này quy ước cách xác định nhãn đáp án cho bài toán đối chiếu thực thể ngành sách. Giao thức áp dụng cho các bộ dữ liệu tổng hợp có kiểm soát (đáp án được ghi nhận ngay từ khâu tạo dữ liệu) trong khóa luận, đồng thời làm cơ sở để mở rộng sang gán nhãn độc lập khi nhóm tiếp cận được dữ liệu giao dịch thực tế của doanh nghiệp.

Nguyên tắc bất khả xâm phạm: Không lấy dự đoán của bộ đối chiếu hay gợi ý từ giao diện làm nhãn đúng. Không ghi đè lên các tệp dữ liệu nguồn gốc. Mọi bản ghi chưa có bằng chứng kiểm tra đều giữ ở trạng thái chờ xử lý.

---

## 1 Phân biệt ba khái niệm nền tảng

Khi đối chiếu một dòng giao dịch bán hàng, người gán nhãn phải tách bạch tuyệt đối ba khái niệm sau:

1. Thực thể gốc ở dữ liệu chuẩn trước khi phát sinh lỗi: Chỉ được biết trước khi dữ liệu tổng hợp được chèn nhiễu có lưu vết nguồn gốc khởi tạo.
2. Bằng chứng quan sát được trên dòng dữ liệu nguồn: Những thông tin thực sự hiện diện trong tệp nguồn (mã định danh, tên sản phẩm, phân loại, thương hiệu hoặc nhà xuất bản, đơn giá và loại mã nguồn) kèm bảng Crosswalk hợp lệ đã công bố từ trước.
3. Trạng thái vận hành của thuật toán đối chiếu: Bao gồm các trạng thái đầu ra như tự động khớp chính xác, giữ lại chờ người dùng xác nhận hoặc chưa thể đối chiếu. Tuyệt đối không dùng trạng thái chờ xác nhận làm nhãn Ground Truth, vì đó chỉ là quyết định ngưỡng của một thuật toán cụ thể chứ không phải quan hệ đúng sai ngoài thực tế.

---

## 2 Xác định đơn vị thực thể

Theo mô hình thư mục học chuẩn quốc tế của Open Library [TL5](TAI_LIEU_THAM_KHAO.md#tl5) và Cơ quan Quản lý ISBN Quốc tế, sản phẩm sách gồm ba cấp độ:

- Đầu sách hay tác phẩm: Nội dung sáng tạo trừu tượng, ví dụ tác phẩm “Đắc Nhân Tâm”.
- Ấn bản hay biến thể vật lý: Sản phẩm cụ thể có thể xuất bản và bán lẻ, phân biệt bởi tập hoặc quyển, kiểu bìa (bìa mềm và bìa cứng), ngôn ngữ (tiếng Việt, tiếng Anh, tiếng Nhật), đơn vị xuất bản hoặc ấn bản kỷ niệm, và quy cách đóng gói (sách lẻ và bộ Combo hoặc Boxset).
- Bản ghi danh mục: Một dòng định danh bằng mã thực thể chuẩn duy nhất trong tệp Danh mục chuẩn đã được khóa toàn vẹn bằng mã băm SHA-256.

### 2.1 Quy tắc chốt đơn vị gán nhãn

1. Đích liên kết của bài toán đối chiếu dòng giao dịch với danh mục là một bản ghi mã thực thể chuẩn trong Danh mục chuẩn đã khóa, với điều kiện bắt buộc hai bên tương thích ở cấp ấn bản hoặc biến thể vật lý (không xung đột số tập, kiểu bìa, ngôn ngữ hay quy cách đóng gói).
2. Nhiều dòng giao dịch ở nhiều đơn hàng và nhiều sàn khác nhau được phép cùng trỏ về một mã thực thể chuẩn nếu cùng thuộc một ấn bản.
3. Nếu bản ghi Danh mục chuẩn thiếu cột kiểu bìa hoặc biến thể, việc gán nhãn MATCH về mã thực thể đó chỉ được ghi nhận ở mức liên kết bản ghi danh mục có kiểm soát xung đột, không tự suy diễn thành độ chính xác xác minh ấn bản hoàn chỉnh cho đến khi hồ sơ bằng chứng danh mục được bổ sung đầy đủ thông tin ấn bản.

---

## 3 Định nghĩa ba lớp nhãn RQ2: MATCH, NO_MATCH, UNDETERMINED

Bảng A.1 quy định chi tiết điều kiện áp dụng bắt buộc, giá trị mã thực thể kỳ vọng và yêu cầu bằng chứng đối với ba lớp nhãn đánh giá cho bài toán đối chiếu thực thể.

| **Nhãn** | **Điều kiện áp dụng bắt buộc** | **Mã thực thể kỳ vọng** | **Bằng chứng và ghi chú bắt buộc** |
| :--- | :--- | :---: | :--- |
| MATCH | Thông tin quan sát trong dòng giao dịch (và Crosswalk có phạm vi nguồn, nếu áp dụng) đủ để xác lập duy nhất 1 bản ghi trong Danh mục chuẩn đã khóa, đồng thời không vi phạm bất kỳ xung đột nào về tập, kiểu bìa, ngôn ngữ, ấn bản hay Combo. | Mã bản ghi danh mục tương ứng | Phải điền đầy đủ danh sách bằng chứng (không để trống), ghi rõ nguồn đối chiếu (Danh mục chuẩn, bản sạch hoặc trang nhà xuất bản), vị trí số dòng và lý do khớp theo thuộc tính nào. |
| NO_MATCH | Có căn cứ chắc chắn khẳng định sản phẩm giao dịch khác với mọi bản ghi trong Danh mục chuẩn đã khóa (sách ngoài danh mục, hoặc khác tập, kiểu bìa, ngôn ngữ, quy cách Combo so với bản ghi đang có trong danh mục). | Không có (rỗng) | Phải điền bằng chứng giải thích căn cứ loại trừ (ví dụ: “Giao dịch ghi Tập 2, danh mục dòng 14 chỉ có Tập 1”). Không tự kết luận NO_MATCH chỉ vì thiếu mã ISBN. |
| UNDETERMINED | Dữ liệu quan sát bị cắt cụt hoặc thiếu thuộc tính phân biệt đến mức chuyên viên đối chiếu danh mục vẫn không thể khẳng định hay phủ định (ví dụ: giao dịch không ghi kiểu bìa mà danh mục có cả 2 dòng Bìa mềm và Bìa cứng; hoặc tên quá chung chung như “Sách mới 2025” không kèm mã). | Không có (rỗng) | Danh sách bằng chứng để trống, bắt buộc ghi rõ trong phần ghi chú thông tin phân biệt nào đang thiếu. Dòng này sẽ được thống kê riêng qua độ bao phủ nhãn, không ép thành NO_MATCH hay MATCH. |

---

## 4 Quy tắc xử lý 5 trường hợp đặc thù của ngành sách

Bảng A.2 hướng dẫn cách phân xử thống nhất năm tình huống biến thể thường gặp trong ngành sách để bảo đảm người gán nhãn áp dụng cùng một tiêu chuẩn.

| **Trường hợp đặc thù** | **Quy tắc phân xử của người gán nhãn** | **Ví dụ áp dụng** |
| :--- | :--- | :--- |
| 1. Bìa mềm và Bìa cứng | Hai kiểu bìa có giá bìa, mã SKU và tồn kho riêng nên là hai sản phẩm bán khác nhau.<ul><li>Giao dịch ghi rõ Bìa cứng, Danh mục chuẩn chỉ có bản Bìa mềm (kể cả khi dữ liệu mô phỏng dùng lại cùng số ISBN), gán NO_MATCH.</li><li>Danh mục chuẩn có cả bản Bìa mềm và Bìa cứng riêng, còn giao dịch thiếu cả mã phân biệt lẫn thông tin kiểu bìa, gán UNDETERMINED.</li></ul> | Giao dịch: “Mãi Mãi Tuổi Hai Mươi (Bìa cứng)”. Danh mục chuẩn chỉ có “Mãi Mãi Tuổi Hai Mươi (Bìa mềm)”, kết quả gán NO_MATCH. |
| 2. Tập, quyển và phần | Khác số tập (dù viết bằng chữ số Ả Rập 1, 2 hay chữ số La Mã chuẩn I, II, III, IV...) được xác định là khác sản phẩm và gán NO_MATCH. Nếu giao dịch thiếu số tập trong khi Danh mục chuẩn quản lý bộ nhiều tập riêng, gán UNDETERMINED. | “One Piece - Tập 100” so với “One Piece - Tập 99”, kết quả gán NO_MATCH. |
| 3. Tái bản và ấn bản mới | Theo quy định của Cơ quan Quản lý ISBN Quốc tế:<ul><li>In nối bản hoặc tái bản không đổi nội dung và quy cách bìa (chỉ ghi năm in mới trên cùng số ISBN của cùng nhà xuất bản): nếu cửa hàng bán chung một mã SKU hoặc một bản ghi danh mục, gán MATCH và ghi chú năm in.</li><li>Ấn bản mới hoặc bản kỷ niệm có thay đổi nội dung, khổ giấy hoặc phụ kiện: xác định là sản phẩm riêng, gán NO_MATCH đối với bản thường.</li></ul> | “Đắc Nhân Tâm (Tái bản 2025)” khớp cùng số ISBN với “Đắc Nhân Tâm” (cùng nhà xuất bản, cùng bìa mềm), kết quả gán MATCH. |
| 4. Ngôn ngữ | Bản tiếng Việt, tiếng Anh, tiếng Nhật của cùng một tác phẩm là các sản phẩm khác nhau, do đó khác ngôn ngữ phải gán NO_MATCH. | “Rừng Na Uy (Tiếng Anh)” so với “Rừng Na Uy (Tiếng Việt)”, kết quả gán NO_MATCH. |
| 5. Bộ Combo và Boxset | <ul><li>Khi Danh mục chuẩn chỉ chứa sách lẻ và chưa có bảng định mức thành phần kèm quy tắc phân bổ giá, dòng giao dịch Combo, Boxset hoặc Trọn bộ luôn gán NO_MATCH đối với danh mục sách lẻ (dù có chứa tên hoặc mã của một cuốn trong bộ).</li><li>Tuyệt đối không tự ý gán MATCH một đơn Combo vào một cuốn sách lẻ.</li></ul> | 11 dòng biến thể Combo trên kênh TikTok Shop khi đối chiếu với Danh mục chuẩn gồm 57 sách lẻ đều gán NO_MATCH để giữ đối soát doanh thu Combo riêng. |

---

## 5 Chiến lược chọn mẫu và tách tập

1. Đối với bộ dữ liệu mô phỏng đa sàn (57 sách trong Danh mục chuẩn, 266 dòng giao dịch): Không sinh nhãn đúng sai độc lập cho từng dòng. Bộ dữ liệu này được đánh giá bằng kiểm toán cài lỗi theo hợp đồng dữ liệu (trình bày tại Mục 3.5, Mục 3.6.2 và Mục 5.5): mỗi kịch bản lỗi được cài đặt có chủ đích và đối chiếu trực tiếp với kết quả của quy trình xử lý. Khóa định danh dòng ổn định dựa trên bộ ba tệp nguồn, số thứ tự dòng gốc và chỉ số nhánh tách dòng; tuyệt đối không dùng mã đơn hàng làm khóa duy nhất vì có 16 đơn hàng chứa nhiều dòng sản phẩm.
2. Đối với bộ dữ liệu thực nghiệm tổng hợp book-challenge-v1 và tập mở rộng:
   - Tách cứng ở cấp họ sách thành hai tập không giao nhau trước khi chỉnh luật hay chọn ngưỡng: tập họ sách phát triển dùng để tinh chỉnh quy tắc nhận diện và ngưỡng điểm, và tập họ sách đánh giá được khóa hoàn toàn đến bước đánh giá cuối.
   - Lấy mẫu phân tầng bao phủ năm kịch bản bắt buộc: (1) khớp mã chuẩn và chuẩn hóa định dạng; (2) mã nội bộ qua bảng Crosswalk kèm tên rút gọn trên sàn; (3) thiếu mã định danh kèm tên sách bị nhiễu hoặc đảo từ; (4) các cặp âm tính khó khác tập, khác kiểu bìa, khác ngôn ngữ hoặc Combo có độ tương đồng tên $\ge 90\%$; (5) sách ngoài danh mục và các ca thiếu thông tin phân biệt.

---

## 6 Quy trình khóa nhãn và kiểm tra bằng chứng

### 6.1 Với bộ dữ liệu tổng hợp có kiểm soát (book-pilot-v1, book-challenge-v1)

1. Xác định nhãn trước khi chèn nhiễu: Đáp án thực thể kỳ vọng và giá trị sạch chuẩn được ghi nhận ngay tại thời điểm sinh dữ liệu, hoàn toàn độc lập với thuật toán đối chiếu.
2. Khóa phiên bản nguồn: Tệp kê khai phiên bản lưu trữ mã băm SHA-256 của các tệp dữ liệu nguồn và Danh mục chuẩn.
3. Tách tập theo họ sách: Toàn bộ họ sách được chia cứng thành tập phát triển và tập đánh giá không giao nhau trước khi chỉnh luật hay chọn ngưỡng (Mục 5.6).
4. Không rò rỉ đáp án: Bộ đối chiếu chỉ đọc dữ liệu quan sát được; trường đáp án chỉ được sử dụng ở bước chấm điểm đánh giá.

### 6.2 Với dữ liệu giao dịch thực tế (hướng mở rộng, chưa thực hiện trong khóa luận này)

Khi tiếp cận được nhật ký giao dịch thực tế từ doanh nghiệp, nhãn chuẩn cần được gán bởi chuyên viên độc lập thay vì sinh theo cấu trúc. Quy trình đề xuất gồm hai người gán nhãn làm việc tách biệt theo Bảng A.1 và Bảng A.2, ghi chép đầy đủ bằng chứng hoặc ghi chú cho từng dòng, sau đó đối chiếu bất đồng và phân xử dựa trên bằng chứng Danh mục chuẩn hoặc thông tin từ nhà xuất bản trước khi khóa phê duyệt nhãn. Báo cáo thực nghiệm khi đó cần công bố mức độ nhất quán giữa những người gán nhãn và ghi nhận rõ mức độ tham gia thiết kế hệ thống trước đó của thành viên gán nhãn. Khóa luận hiện chưa thực hiện bước gán nhãn độc lập này nên không báo cáo chỉ số đồng thuận nào; phần công cụ tạo và đối soát gói rà soát trong tầng nghiên cứu chỉ là hạ tầng chuẩn bị sẵn sàng cho giai đoạn tiếp theo.

---

## 7 Công thức các chỉ số đánh giá chính thức

Gọi $D_{\text{approved}}$ là tập toàn bộ bản ghi đã khóa nhãn chuẩn (gồm các bản ghi tổng hợp đã biết trước đáp án hoặc các bản ghi thực tế đã phê duyệt), và tập con có nhãn xác định là $D_{\text{det}} = \{r \mid \text{decision}(r) \in \{\text{MATCH}, \text{NO\_MATCH}\}\}$:

1. Độ bao phủ nhãn: $\frac{|D_{\text{det}}|}{|D_{\text{approved}}|}$.
2. Các chỉ số chấm điểm liên kết thực thể:
   - Gọi $\hat{y}(r)$ là mã thực thể chuẩn đầu ra nếu trạng thái thuật toán thuộc nhóm đã chấp nhận liên kết (tự động khớp chính xác, tự động khớp mờ tin cậy cao, hoặc đã được người dùng xác nhận qua vòng lặp HITL). Các dòng đang chờ xác nhận hoặc chưa thể liên kết có $\hat{y}(r) = \varnothing$. Gọi $y^*(r)$ là mã thực thể đáp án chuẩn của dòng $r$.
   - $TP$ (Dương tính đúng): Nhãn chuẩn là MATCH và $\hat{y}(r) = y^*(r)$.
   - $FP$ (Dương tính giả): Nhãn chuẩn là NO_MATCH và $\hat{y}(r) \neq \varnothing$, hoặc nhãn chuẩn là MATCH nhưng $\hat{y}(r) \neq \varnothing$ và $\hat{y}(r) \neq y^*(r)$.
   - $FN$ (Âm tính giả): Nhãn chuẩn là MATCH và ($\hat{y}(r) = \varnothing$ hoặc $\hat{y}(r) \neq y^*(r)$). Trường hợp liên kết sai sang một sách khác trong Danh mục chuẩn cộng đồng thời 1 $FP$ và 1 $FN$.
   - $TN$ (Âm tính đúng): Nhãn chuẩn là NO_MATCH và $\hat{y}(r) = \varnothing$.
   - $\text{Precision} = \frac{TP}{TP + FP}$, $\text{Recall} = \frac{TP}{TP + FN}$, $F_1 = \frac{2 \cdot TP}{2 \cdot TP + FP + FN}$.
3. Chỉ số vận hành và khối lượng công việc HITL:
   - $\text{Auto-link Coverage} = \frac{\text{Số dòng tự động chấp nhận}}{|D_{\text{det}}|}$.
   - $\text{Review Rate} = \frac{\text{Số dòng chờ xác nhận}}{|D_{\text{det}}|}$.
   - $\text{False Auto-link Rate} = \frac{FP_{\text{auto}}}{TP_{\text{auto}} + FP_{\text{auto}}}$, với $TP_{\text{auto}}$ và $FP_{\text{auto}}$ lần lượt là số ca đúng và sai do hệ thống tự động chấp nhận trước bước duyệt HITL.

---

## 8 Các sai lệch cần kiểm soát khi dùng dữ liệu mô phỏng

1. Thiên kiến đồng thuận cấu trúc: Quy tắc sinh nhiễu và bộ phân tích thuộc tính sách có thể cùng tuân theo các mẫu ngữ pháp tiếng Việt chuẩn (như “Tập 1”, “Bìa mềm”), khiến hiệu năng mô phỏng lạc quan hơn dữ liệu sàn thương mại thực tế vốn chứa nhiều cách diễn đạt tự phát của người bán.
2. Khoảng cách giữa đáp án gốc và bằng chứng quan sát: Khi bộ sinh dữ liệu cố tình xóa chữ “Bìa mềm”, đáp án gốc vẫn là bản bìa mềm đã biết từ lúc khởi tạo, nhưng nếu Danh mục chuẩn có cả hai kiểu bìa thì người gán nhãn chỉ nhìn dòng lỗi buộc phải chọn UNDETERMINED. Cần báo cáo riêng nhóm dòng mất thông tin phân biệt này.
3. Sai lệch do làm tròn số Excel trên 19 mã định danh dài: Trong 5 tệp nguồn mô phỏng đa sàn, 19 mã đơn hàng và mã sản phẩm dài hơn 15 chữ số đã bị Excel lưu dạng số thực dấu phẩy động làm mất các chữ số cuối. Tuyệt đối không nối thêm số 0 vào cuối để khôi phục khi không có bản gốc, mà giữ nguyên giá trị quan sát và đánh dấu rõ nguyên nhân cắt cụt mã từ tệp nguồn.
