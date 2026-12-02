# Giao thức và Sổ tay Hướng dẫn Gán nhãn Ground Truth (Ngành sách)

**Mã tài liệu:** `GT-PROTOCOL-BOOK-V2`  
**Cập nhật:** 19/11/2026 (áp dụng chung cho bản thảo KLTN và đánh giá RQ1–RQ3).  
**Phạm vi sử dụng:** Tài liệu hướng dẫn trực tiếp cho hai thành viên gán nhãn độc lập — **Phạm Anh Quốc** (`reviewer-A`) và **Trần Thanh Huy** (`reviewer-B`) — cùng quy trình phân xử (Adjudication) trước khi khóa nhãn `APPROVED`.

> ⚠️ **Nguyên tắc bất khả xâm phạm:** Không lấy dự đoán của matcher hay gợi ý giao diện làm nhãn đúng. Không ghi đè workbook chú giải gốc hoặc file packet đã điền nhãn. Các nhãn chưa qua kiểm tra bằng chứng và phân xử đều giữ trạng thái `PENDING`.

---

## 1 Phân biệt ba khái niệm nền tảng

Khi đối chiếu một dòng giao dịch bán hàng, người gán nhãn phải tách bạch tuyệt đối:
1. **Thực thể gốc ở dữ liệu chuẩn trước lỗi (Latent Clean Truth):** Chỉ biết trước khi dữ liệu tổng hợp được chèn nhiễu có lưu nguồn gốc sinh (ví dụ `KNOWN_BY_CONSTRUCTION` ở bộ dữ liệu tổng hợp).
2. **Bằng chứng quan sát được trên dòng dữ liệu nguồn (Observed Evidence):** Những thông tin thực sự hiện diện trong file nguồn (`ma_dinh_danh`, `ten_sp`, `phan_loai`, `thuong_hieu`, `gia`, `sourceCodeType`) kèm bảng Crosswalk hợp lệ đã công bố từ trước.
3. **Trạng thái vận hành của thuật toán (Matcher Output):** `MATCHED_EXACT`, `NEEDS_CONFIRMATION`, `UNRESOLVED`. **Tuyệt đối không dùng `NEEDS_CONFIRMATION` làm nhãn Ground Truth**, vì đó chỉ là quyết định ngưỡng của một thuật toán cụ thể chứ không phải quan hệ đúng/sai của thế giới thực.

---

## 2 Xác định Đơn vị Thực thể (Entity Granularity)

Theo mô hình thư mục học chuẩn quốc tế (Open Library [TL5](TAI_LIEU_THAM_KHAO.md#tl5) / FRBR & International ISBN Agency), sản phẩm sách gồm ba cấp độ:
- **Đầu sách / Tác phẩm (`Work`):** Nội dung sáng tạo trừu tượng (ví dụ: tác phẩm *“Đắc Nhân Tâm”*).
- **Ấn bản / Biến thể vật lý (`Edition / Variant`):** Sản phẩm cụ thể có thể xuất bản và bán lẻ, phân biệt bởi **Tập/Quyển**, **Kiểu bìa (`Bìa mềm` vs `Bìa cứng`)**, **Ngôn ngữ (`Tiếng Việt`, `Tiếng Anh`, `Tiếng Nhật`)**, **Đơn vị xuất bản/Ấn bản kỷ niệm**, và **Quy cách đóng gói (`Sách lẻ` vs `Combo/Boxset`)**.
- **Bản ghi Danh mục (`Catalog Record`):** Một dòng định danh bằng `canonicalEntityId` trong tệp Master Catalog đã khóa SHA-256 hash.

### 2.1 Quy tắc chốt đơn vị gán nhãn
1. Đích liên kết của bài toán `Query-to-Catalog Linking` là **một bản ghi `canonicalEntityId` trong Master Catalog đã khóa**, **với điều kiện bắt buộc hai bên tương thích ở cấp Ấn bản/Biến thể vật lý** (không xung đột tập, bìa, ngôn ngữ, hay combo).
2. Nhiều dòng giao dịch (ở nhiều đơn hàng và nhiều sàn khác nhau) được phép cùng trỏ về một `canonicalEntityId`.
3. Nếu bản ghi Master Catalog thiếu cột kiểu bìa/biến thể, việc gán `MATCH` về `canonicalEntityId` chỉ được phép ghi nhận ở mức **liên kết bản ghi danh mục có kiểm soát xung đột**, không tự suy diễn thành độ chính xác xác minh ấn bản hoàn chỉnh cho đến khi `catalog-evidence.json` bổ sung đầy đủ bằng chứng ấn bản.

---

## 3 Định nghĩa ba lớp nhãn RQ2: `MATCH`, `NO_MATCH`, `UNDETERMINED`

Bảng A.1 quy định chi tiết điều kiện bắt buộc, giá trị `expectedEntityId` và yêu cầu bằng chứng đối với ba lớp nhãn đánh giá cho bài toán đối chiếu thực thể.

| Nhãn | Điều kiện áp dụng bắt buộc | Trường `expectedEntityId` | Bằng chứng (`evidence`) & Ghi chú (`notes`) bắt buộc |
| :--- | :--- | :---: | :--- |
| **`MATCH`** | Thông tin quan sát trong dòng giao dịch (và Crosswalk có phạm vi nguồn, nếu áp dụng) đủ để xác lập **duy nhất 1 bản ghi** trong Master Catalog đã khóa, đồng thời **không vi phạm** bất kỳ xung đột nào về tập, kiểu bìa, ngôn ngữ, ấn bản hay combo. | `"ID:<mã_catalog>"` *(hoặc ID bản ghi tương ứng)* | Phải điền mảng `evidence` (khác rỗng), ghi rõ `source` (Catalog / bản sạch / trang NXB), `location` (số dòng) và `reason` (khớp thuộc tính nào). |
| **`NO_MATCH`** | Có căn cứ chắc chắn khẳng định sản phẩm giao dịch **khác với mọi bản ghi trong Master Catalog đã khóa** (sách ngoài danh mục, hoặc khác tập/kiểu bìa/ngôn ngữ/combo so với bản ghi đang có trong Catalog). | `null` | Phải điền `evidence` giải thích bằng chứng loại trừ (ví dụ: *"Giao dịch ghi Tập 2, Catalog dòng 14 chỉ có Tập 1"*). Không tự kết luận `NO_MATCH` chỉ vì thiếu mã ISBN. |
| **`UNDETERMINED`** | Dữ liệu quan sát bị cắt cụt hoặc thiếu thuộc tính phân biệt đến mức chuyên viên đối chiếu Catalog vẫn **không thể khẳng định hay phủ định** (ví dụ: giao dịch không ghi kiểu bìa mà Catalog có cả 2 dòng `Bìa mềm` và `Bìa cứng`; hoặc tên quá chung chung như *"Sách mới 2025"* không kèm mã). | `null` | `evidence` để `[]`, bắt buộc điền `notes` nêu rõ thông tin gì đang thiếu. Dòng này sẽ được tính riêng trong `Label Coverage`, **không ép thành `NO_MATCH` hay `MATCH`**. |

---

## 4 Quy tắc xử lý 5 trường hợp đặc thù của ngành sách

Bảng A.2 hướng dẫn cách phân xử thống nhất năm tình huống biến thể thường gặp trong ngành sách để bảo đảm hai người gán nhãn áp dụng cùng một tiêu chuẩn.

| Trường hợp đặc thù | Quy tắc phân xử của người gán nhãn | Ví dụ áp dụng |
| :--- | :--- | :--- |
| **1. Bìa mềm vs Bìa cứng (`Binding`)** | Hai kiểu bìa có giá bìa, mã SKU và tồn kho riêng $\rightarrow$ **là hai sản phẩm bán khác nhau**.<ul><li>Giao dịch ghi rõ *Bìa cứng*, Catalog chỉ có bản *Bìa mềm* (kể cả khi dữ liệu mô phỏng dùng lại cùng số ISBN!) $\rightarrow$ Gán **`NO_MATCH`**.</li><li>Catalog có cả bản *Bìa mềm* và *Bìa cứng* riêng, còn giao dịch thiếu cả mã phân biệt lẫn thông tin bìa $\rightarrow$ Gán **`UNDETERMINED`**.</li></ul> | Giao dịch: `"Mãi Mãi Tuổi Hai Mươi (Bìa cứng)"`. Catalog chỉ có `"Mãi Mãi Tuổi Hai Mươi (Bìa mềm)"` $\rightarrow$ **`NO_MATCH`**. |
| **2. Tập / Quyển / Phần (`Volume`)** | Khác số tập (dù viết bằng số Ả Rập `1, 2` hay số La Mã chuẩn `I, II, III, IV...`) $\rightarrow$ **khác sản phẩm (`NO_MATCH`)**. Nếu giao dịch thiếu số tập trong khi Catalog quản lý bộ nhiều tập riêng $\rightarrow$ **`UNDETERMINED`**. | `"One Piece - Tập 100"` vs `"One Piece - Tập 99"` $\rightarrow$ **`NO_MATCH`**. |
| **3. Tái bản vs Ấn bản mới (`Reprint vs Edition`)** | Theo quy định của *International ISBN Agency*:<ul><li>**In nối bản / Tái bản không đổi nội dung và quy cách bìa** (chỉ ghi năm in mới trên cùng ISBN của cùng NXB): Nếu cửa hàng bán chung 1 SKU/bản ghi Catalog $\rightarrow$ **`MATCH`** (ghi chú năm in vào `notes`).</li><li>**Ấn bản mới / Bản kỷ niệm có đổi nội dung, khổ giấy hoặc phụ kiện** $\rightarrow$ Sản phẩm riêng (**`NO_MATCH`** với bản thường).</li></ul> | `"Đắc Nhân Tâm (Tái bản 2025)"` khớp cùng ISBN với `"Đắc Nhân Tâm"` (cùng NXB, cùng bìa mềm) $\rightarrow$ **`MATCH`**. |
| **4. Ngôn ngữ (`Language`)** | Bản tiếng Việt, tiếng Anh, tiếng Nhật của cùng một tác phẩm là **các sản phẩm khác nhau** $\rightarrow$ Khác ngôn ngữ phải gán **`NO_MATCH`**. | `"Rừng Na Uy (Tiếng Anh)"` vs `"Rừng Na Uy (Tiếng Việt)"` $\rightarrow$ **`NO_MATCH`**. |
| **5. Combo / Boxset (`Bundle`)** | <ul><li>Khi Master Catalog chỉ chứa sách lẻ và chưa có bảng thành phần BOM kèm quy tắc phân bổ giá: dòng `Combo / Boxset / Trọn bộ` luôn gán **`NO_MATCH`** đối với danh mục sách lẻ (dù có chứa tên hoặc mã của một cuốn trong bộ).</li><li>Tuyệt đối không tự ý gán `MATCH` một đơn Combo vào một cuốn sách lẻ.</li></ul> | 11 dòng `Variation = Combo` trên TikTok so với Master 57 sách lẻ $\rightarrow$ Gán **`NO_MATCH`** (giữ đối soát doanh thu Combo riêng). |

---

## 5 Chiến lược chọn mẫu và tách tập (Sampling & Split)

1. **Với bộ dữ liệu mô phỏng đa sàn (57 sách Master, 266 dòng giao dịch):** Gán nhãn toàn bộ **100% (266/266 dòng)**. Dùng khóa định danh dòng ổn định `recordId = [sourceFile, sourceRow, branchIndex]`, tuyệt đối không dùng `ma_don` làm khóa nhãn vì có 16 đơn chứa nhiều dòng.
2. **Với bộ dữ liệu thực nghiệm tổng hợp (`book-challenge-v1` / mở rộng):**
   - Tách cứng ở cấp **Họ sách (`Title Family`)** thành 2 tập không giao nhau trước khi chỉnh luật hay chọn ngưỡng: **Development Families** (dùng tinh chỉnh regex/ngưỡng) và **Held-out Evaluation Families** (khóa hoàn toàn đến bước đánh giá cuối).
   - Lấy mẫu phân tầng bảo phủ 5 kịch bản bắt buộc: (1) Mã chuẩn/định dạng; (2) Mã nội bộ qua Crosswalk kèm tên rút gọn trên sàn; (3) Thiếu mã + tên nhiễu/đảo từ; (4) Các cặp **Hard Negatives** khác tập, khác bìa, khác ngôn ngữ, Combo (tên giống $\ge 90\%$); (5) Sách ngoài danh mục và ca thiếu thông tin phân biệt.

---

## 6 Quy trình hai người gán nhãn độc lập & Lập biên bản Phân xử

### 6.1 Các bước thực hiện chuẩn
1. **Khóa phiên bản nguồn:** Đảm bảo file `manifest.json` đã lưu SHA-256 hash của toàn bộ workbook nguồn và Catalog.
2. **Hiệu chuẩn (Calibration):** Quốc và Huy cùng đọc thử **20 dòng đầu đa dạng** trong phạm vi phát triển để thống nhất cách ghi `evidence` và `notes`.
3. **Gán nhãn mù độc lập (Independent Blind Annotation):**
   - Quốc điền vào `reviewer-A.json` (`reviewerId: "PhamAnhQuoc"`), Huy điền vào `reviewer-B.json` (`reviewerId: "TranThanhHuy"`).
   - Mỗi bản điền đầy đủ: `decision`, `expectedEntityId`, `evidence` (hoặc `notes` nếu `UNDETERMINED`) và `reviewedAt` theo chuẩn ISO 8601 có múi giờ (`+07:00`).
   - **Không trao đổi, không mở web app xem dự đoán matching, và không mở file chú giải kịch bản cũ trong lúc gán nhãn.**
4. **Đối chiếu tự động & Tính Cohen’s Kappa ($\kappa$):**
   Chạy lệnh sau tại thư mục `data-integration-app`:
   ```powershell
   npm run gt:compare
   ```
   Hệ thống gọi `compareIndependentReviews` và `computeInterAnnotatorAgreement` trong [`src/research/reviewPackets.js`](../../src/research/reviewPackets.js), xuất tệp `adjudication_queue.json` gồm 3 danh sách:
   - `disagreements`: Các dòng hai người khác `decision` hoặc cùng `MATCH` nhưng khác `expectedEntityId`.
   - `agreedNeedsAdjudication`: Các dòng hai người giống nhau (vẫn ở trạng thái `PENDING` để kiểm tra lại bằng chứng, không tự `APPROVED`).
   - `pendingReview`: Các dòng bị thiếu trường bắt buộc (`evidence`, `notes`, hoặc `reviewedAt`).
5. **Phân xử bất đồng & Khóa phiên bản `APPROVED`:**
   - Hai người họp rà soát từng dòng trong `disagreements` dựa trên bằng chứng Catalog/NXB, ghi rõ nguyên nhân bất đồng, quyết định cuối và bằng chứng vào mục `adjudication` của biên bản phân xử.
   - Rà soát ngẫu nhiên tối thiểu 20% số dòng trong `agreedNeedsAdjudication` để chắc chắn hai người không đồng thuận sai vì thiếu metadata ấn bản.
   - **Công bố Prior Exposure:** Trong báo cáo KLTN, phải công bố minh bạch rằng hai người gán nhãn là thành viên nhóm nghiên cứu đã tham gia thiết kế hệ thống và tạo kịch bản lỗi trước đó (mặc dù gói JSON đã ẩn dự đoán và chú giải).

### 6.2 Mẫu biên bản phân xử bất đồng (Adjudication Record Schema)
```json
{
  "recordId": "[\"Don_Hang_TikTok_Shop.xlsx\",3,null]",
  "reviewerA": { "reviewerId": "PhamAnhQuoc", "decision": "NO_MATCH", "expectedEntityId": null },
  "reviewerB": { "reviewerId": "TranThanhHuy", "decision": "MATCH", "expectedEntityId": "ID:978604..." },
  "rootCauseOfDisagreement": "Reviewer B khớp theo ISBN cơ sở nhưng dòng TikTok có Variation = Combo",
  "adjudication": {
    "finalDecision": "NO_MATCH",
    "finalExpectedEntityId": null,
    "adjudicatedBy": "PhamAnhQuoc & TranThanhHuy",
    "adjudicationEvidence": [{ "source": "Danh_Muc_Sach_Master.xlsx", "location": "Toàn bộ 57 dòng", "reason": "Catalog chỉ có sách lẻ, thiếu BOM cho Combo theo trường hợp 5 trong Bảng A.2 (Mục A.4)" }],
    "adjudicatedAt": "2026-11-22T20:30:00+07:00"
  },
  "reviewStatus": "APPROVED"
}
```

---

## 7 Công thức các chỉ số đánh giá chính thức

Trên tập bản ghi đã khóa `reviewStatus === 'APPROVED'` (hoặc `KNOWN_BY_CONSTRUCTION` ở tập tổng hợp mô phỏng), ký hiệu tập xác định là $D_{\text{det}} = \{r \mid \text{decision}(r) \in \{\text{MATCH}, \text{NO\_MATCH}\}\}$:

1. **Độ đồng thuận liên người gán nhãn (Inter-Annotator Agreement):**
   - $\text{Decision Raw Agreement } (p_o) = \frac{\text{Số dòng đồng thuận lớp quyết định}}{N_{\text{completed}}}$
   - $\text{Exact Entity Agreement} = \frac{\text{Số dòng đồng thuận cả quyết định và } expectedEntityId}{N_{\text{completed}}}$
   - $\text{Cohen's Kappa } (\kappa) = \frac{p_o - p_e}{1 - p_e}$, với $p_e = \sum_{c \in \{\text{MATCH}, \text{NO\_MATCH}, \text{UNDETERMINED}\}} \frac{n_{A,c}}{N_{\text{completed}}} \cdot \frac{n_{B,c}}{N_{\text{completed}}}$ (báo `null` nếu $1 - p_e \approx 0$).
2. **Độ bao phủ nhãn (Label Coverage):** $\frac{|D_{\text{det}}|}{|D_{\text{approved}}|}$.
3. **Chấm điểm liên kết thực thể (`evaluateEntityLinks` trong `researchEvaluation.js`):**
   - Gọi $\hat{y}(r)$ là `canonicalEntityId` nếu trạng thái thuật toán thuộc tập **đã chấp nhận** (`MATCHED_EXACT`, `MATCHED_FUZZY_HIGH`, hoặc sau HITL là `MATCHED_CONFIRMED_USER`). Trạng thái `NEEDS_CONFIRMATION` (chưa duyệt) và `UNRESOLVED` có $\hat{y}(r) = \varnothing$.
   - **$TP$:** $\text{MATCH}$ và $\hat{y}(r) = y^*(r)$.
   - **$FP$:** ($\text{NO\_MATCH}$ và $\hat{y}(r) \neq \varnothing$) hoặc ($\text{MATCH}$ và $\hat{y}(r) \neq \varnothing, \hat{y}(r) \neq y^*(r)$).
   - **$FN$:** $\text{MATCH}$ và ($\hat{y}(r) = \varnothing$ hoặc $\hat{y}(r) \neq y^*(r)$). *(Liên kết sai sách trong Catalog cộng cả 1 $FP$ và 1 $FN$)*.
   - **$TN$:** $\text{NO\_MATCH}$ và $\hat{y}(r) = \varnothing$.
   - $\text{Precision} = \frac{TP}{TP + FP}$, $\text{Recall} = \frac{TP}{TP + FN}$, $F_1 = \frac{2 \cdot TP}{2 \cdot TP + FP + FN}$.
4. **Chỉ số vận hành & công việc HITL:**
   - $\text{Auto-link Coverage} = \frac{\text{Số dòng tự động chấp nhận}}{|D_{\text{det}}|}$
   - $\text{Review Rate (Workload)} = \frac{\text{Số dòng } \text{NEEDS\_CONFIRMATION}}{|D_{\text{det}}|}$
   - $\text{False Auto-link Rate} = \frac{FP_{\text{auto}}}{TP_{\text{auto}} + FP_{\text{auto}}}$

---

## 8 Các sai lệch (Biases) cần kiểm soát khi dùng dữ liệu mô phỏng

1. **Thiên kiến đồng thuận cấu trúc (Constructive Alignment Bias):** Quy tắc sinh nhiễu và biểu thức chính quy trong `bookMatching.js` có thể cùng tuân theo các mẫu chữ Việt chuẩn (như `"Tập 1"`, `"Bìa mềm"`), khiến hiệu năng mô phỏng lạc quan hơn dữ liệu sàn thương mại thực tế vốn có nhiều từ ngữ tự phát của người bán.
2. **Khoảng cách giữa Đáp án gốc và Bằng chứng quan sát:** Khi bộ sinh cố tình xóa chữ `"Bìa mềm"`, đáp án gốc vẫn là bản bìa mềm (`KNOWN_BY_CONSTRUCTION`), nhưng nếu Catalog có cả hai kiểu bìa thì người gán nhãn chỉ nhìn dòng lỗi buộc phải chọn `UNDETERMINED`. Cần báo cáo riêng nhóm dòng mất thông tin này.
3. **Thiên kiến do làm tròn số Excel trên 19 ID dài:** Trong 5 tệp nguồn mô phỏng đa sàn, 19 mã đơn hàng/sản phẩm dài $> 15$ chữ số đã bị Excel lưu dạng `float64` làm mất các chữ số cuối. Tuyệt đối **không** nối thêm số `0` vào cuối để khôi phục khi không có bản gốc, mà giữ nguyên giá trị quan sát và đánh dấu rõ nguyên nhân `ID_TRUNCATED_IN_SOURCE`.

