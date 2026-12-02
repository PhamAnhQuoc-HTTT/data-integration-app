# Chương 3 Phương pháp tích hợp và xây dựng Ground Truth

Chương này trình bày mô hình dữ liệu chuẩn đích, quy tắc ánh xạ bốn kênh bán hàng, phương pháp chuẩn hóa bảy nhóm dữ liệu, thuật toán đối chiếu thực thể nhiều tầng kết hợp ràng buộc đặc thù ngành sách, bộ quy tắc nghiệp vụ kiểm soát chất lượng báo cáo và giao thức xây dựng tập nhãn tham chiếu (Ground Truth) cho ba câu hỏi nghiên cứu. Các quy tắc kỹ thuật được cài đặt thống nhất theo đặc tả hợp đồng dữ liệu nội bộ phiên bản `sales-contract-v2-2026-10-26`.

## 3.1. Mô hình bài toán tích hợp

Hệ thống tiếp nhận đầu vào gồm các bảng giao dịch từ nhiều nguồn bán hàng (tối đa 10 tệp từ Shopee, Lazada, TikTok Shop, POS), một tệp Danh mục sản phẩm chuẩn (`Master Catalog`) tùy chọn và bảng quy đổi mã phụ (`Crosswalk`) tùy chọn. Đầu ra không chỉ giữ lại các dòng giao dịch khớp thành công mà phải **bảo toàn toàn bộ bản ghi đầu vào** kèm giá trị gốc, giá trị chuẩn hóa, trạng thái liên kết sản phẩm, cờ cảnh báo chất lượng và điều kiện tham gia tính doanh thu – tồn kho.

Đơn vị một dòng trong bảng tích hợp chuẩn là **một dòng sản phẩm trong đơn hàng** (order line item). Trường hợp dữ liệu nguồn ở dạng bảng ngang phân cột số lượng theo chi nhánh, hệ thống thực hiện xoay bảng dọc (`Unpivot`) để đưa về cấu trúc dòng thống nhất nhưng vẫn đánh dấu riêng nguồn gốc để không tự ý cộng nhầm vào doanh thu bán lẻ khi chưa xác minh ý nghĩa nghiệp vụ của số lượng chi nhánh.

Với mục tiêu đánh giá độ chính xác định danh thực thể một cách khách quan ở Chương 5, chế độ chuẩn hóa đối chiếu với **Danh mục chuẩn (Master Catalog)** được chọn làm trục thực nghiệm chính vì xác định rõ tập thực thể mục tiêu. Các chế độ ghép đa nguồn không có danh mục (`MASTER_SOURCE`, `BIPARTITE`, `CLUSTERING`) đóng vai trò chiến lược hỗ trợ khi cửa hàng nhỏ chưa kịp xây dựng danh mục gốc.

## 3.2. Hồ sơ nguồn và Lược đồ dữ liệu chuẩn đích

### 3.2.1. Quy ước hồ sơ từng nguồn

Trước khi tích hợp, mỗi nguồn dữ liệu cần xác định rõ các thông số bối cảnh gồm: tên hệ thống bán hàng (`Shopee`, `Lazada`, `TikTok Shop`, `POS`), mã shop (`shopId`), loại báo cáo, quy ước định dạng ngày (`DMY` hoặc `MDY`), loại mã sản phẩm chính sử dụng (`ISBN`, `INTERNAL`, hoặc `CATALOG_ASSUMED`), và danh sách nhãn xác nhận không hoàn trả. Trong trường hợp nhiều tệp trích xuất từ cùng một sàn bị chồng lấn khoảng thời gian, khóa giao dịch phải kết hợp phạm vi hệ thống, mã shop, mã đơn và mã dòng đơn để phát hiện bản sao thay vì chỉ dựa vào tên tệp.

### 3.2.2. Mô hình dữ liệu chuẩn đích

Bảng 3.1 trình bày mười nhóm trường thuộc lược đồ logic chuẩn đích dùng làm cầu nối giữa dữ liệu thô đa sàn và bảng xuất 41 cột (`getExportData`) ở Chương 4. Trong mã nguồn cài đặt, một số trường giữ tên biến tiếng Việt không dấu (`ma_don`, `ma_dinh_danh`, `so_luong`, `gia`, `__sourceRow`) để hiển thị trực tiếp lên bảng giao diện.

| Nhóm trường | Tên trường logic | Ý nghĩa nghiệp vụ và ràng buộc chính |
| :--- | :--- | :--- |
| Truy vết nguồn | `recordId`, `datasetVersion`, `sourceSystem`, `shopId`, `sourceFile`, `sourceRow` | Xác định duy nhất dòng theo vị trí Excel thực tế; tuyệt đối không dùng cột STT hiển thị làm khóa. |
| Định danh giao dịch | `sourceOrderId`, `sourceOrderLineId` | Lưu kiểu chuỗi để không mất số `0` đầu; khóa trùng kết hợp hệ thống, shop, mã đơn và mã dòng. |
| Sản phẩm nguồn | `sourceProductCode`, `sourceCodeType`, `sourceTitle`, `sourceVariant` | Tách mã SKU của shop, mã phụ của sàn (`lazadaSku`), ISBN và mô tả phân loại/biến thể gốc. |
| Sản phẩm chuẩn | `canonicalEntityId` | Mã thực thể chuẩn lấy từ Danh mục khi liên kết được xác nhận; chưa suy rộng khi thiếu metadata ấn bản. |
| Thời gian | `rawDate`, `canonicalDate`, `dateValidity`, `dateRole` | Phân biệt ngày đặt/thanh toán/giao; giữ nguyên bản gốc và tách riêng các ngày mơ hồ `DD/MM` vs `MM/DD`. |
| Số lượng và tiền | `quantity`, `currency`, `priceBasis`, `effectiveUnitPrice`, `productLineAmount` | Tách rõ đơn giá bán và tổng tiền dòng sản phẩm sau giảm; ô trống (`Null`) không bị tự điền thành `0`. |
| Trạng thái đơn | `rawOrderStatus`, `rawReturnStatus`, `normalizedStatus` | Kết hợp cả trạng thái giao hàng lẫn trạng thái hoàn/hủy để ngăn ghi nhận doanh thu từ đơn đã hoàn tiền. |
| Đối chiếu thực thể | `matchStatus`, `matchTier`, `matchScore`, `candidateId`, `reasonCode` | Lưu rõ tầng khớp, điểm tương đồng, ứng viên đề xuất và lý do giữ chờ duyệt HITL. |
| Hạch toán báo cáo | `reportDisposition`, `eligibleAmount`, `unallocatedReason` | Phân tách độc lập quyết định tính tiền với quyết định ghép mã sách; giữ riêng phần chưa phân bổ. |
| Chất lượng dữ liệu | `issueId`, `ruleId`, `field`, `rawValue`, `normalizedValue`, `severity` | Một dòng có thể gắn đồng thời nhiều cờ cảnh báo thuộc 6 nhóm lỗi theo 3 mức xử lý an toàn. |

## 3.3. Ánh xạ lược đồ và Chuẩn hóa dữ liệu (RQ1)

### 3.3.1. Ma trận ánh xạ 4 kênh bán hàng và cơ chế nhận diện cột

Để khắc phục sự khác biệt tiêu đề cột giữa Shopee, TikTok Shop, Lazada, POS và Danh mục chuẩn, nhóm khảo sát cấu trúc thực tế của từng nguồn và xây dựng ma trận đối chiếu chuẩn hóa như trong Bảng 3.2.

| Nhóm thông tin | Trường chuẩn đích | Cột trên Shopee | Cột trên TikTok Shop | Cột trên Lazada | Cột trên POS / Master | Quy tắc xử lý & Bảo vệ ngữ nghĩa |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Định danh đơn | Mã đơn (`ma_don`) | `Mã đơn hàng` | `Order ID` | `orderNumber` | `Invoice ID` | Ép kiểu chuỗi, loại ký tự ẩn, giữ nguyên số `0` đầu; 1 đơn có thể gồm nhiều dòng sách. |
| Định danh dòng | Mã dòng (`sourceOrderLineId`) | *(theo dòng)* | *(thiếu cột dòng riêng; `TikTok Shop SKU ID` là mã SP sàn)* | `orderItemId` | `Invoice + dòng` | Khóa phát hiện lặp khóa mạnh theo nguồn (`orderItemId`, `order line id`); khi nguồn thiếu mã dòng sẽ chỉ cảnh báo khóa yếu. |
| Mã sản phẩm | Mã nguồn (`ma_dinh_danh`) | `SKU sản phẩm` / `SKU phân loại` | `Seller SKU` | `sellerSku` *(tách `lazadaSku`)* | `Item Code` *(POS)* / `ISBN-13` *(Master)* | Giữ dạng chuỗi; kiểm tra độ dài và checksum ISBN-13 nếu có 13 chữ số đầu `978`/`979`. |
| Mô tả sách | Tên & Biến thể (`ten_sp`, `phan_loai`) | `Tên Sản phẩm` + `Tên phân loại hàng` | `Product Name` + `Variation` | `itemName` + `variation` | `Item Name` *(POS)* / `Tên sản phẩm` *(Master)* | Bảo toàn nguyên bản chuỗi gốc để đối chiếu số tập, kiểu bìa, tái bản và Combo. |
| Số lượng & Giá | `so_luong`, `gia`, `gia_dong` | `Số lượng`, `Giá ưu đãi`, `Tổng giá bán (sản phẩm)` | `Quantity`, `SKU Unit Original Price`, `SKU Subtotal After Discount` | `Qty`, `Unit Price` / `Selling Price`, `itemSubtotal` | `Quantity`, `Unit Price` *(POS)* / `SL` *(tồn đầu Master)* | Tách cột tiền hàng dòng khỏi tổng thanh toán (`Order Amount`) và tách cột `SL` tồn kho khỏi số lượng bán. |
| Trạng thái | `trang_thai`, `hoan_tra` | `Trạng thái đơn hàng` + `Trạng thái Trả hàng/Hoàn tiền` | `Order Status` + `Order Substatus` + `Cancelation/Return Status` | `status` + `reason` | `Status` | Giao kết hợp hoàn tiền: chỉ coi là hoàn thành khi giao thành công và không có tín hiệu hoàn/hủy. |
| Thời gian | `ngay`, `dateValidity` | `Thời gian đặt hàng` | `Created Time` | `createdAt` | `Sale Date` | Ưu tiên ngày đặt hàng theo chuẩn hợp đồng nguồn; không cộng gộp ngẫu nhiên ngày thanh toán/giao hàng. |

Trong cài đặt thực tế tại [`fieldMapping.js`](../../src/logic/fieldMapping.js), hàm `detectFields(headers)` chuẩn hóa tiêu đề cột nguồn (bỏ dấu, tách cụm *camelCase*, đồng nhất khoảng trắng), sau đó đối chiếu theo hai lượt có thứ tự ưu tiên:
1. **Lượt tường minh (`EXPLICIT_FIELDS`):** Khớp chính xác các cụm tên cột đặc thù dễ nhầm lẫn ngữ nghĩa — ví dụ tách `Tổng giá bán (sản phẩm)` hoặc `SKU Subtotal After Discount` vào tiền dòng sản phẩm (`gia_dong`) trước khi quét trường đơn giá (`gia`), đồng thời loại trừ cột tổng thanh toán (`Order Amount`), phí vận chuyển (`Shipping Fee`) và giá bìa niêm yết (`Giá bìa`) khỏi giá bán thực tế [TL1](TAI_LIEU_THAM_KHAO.md#tl1), [TL6](TAI_LIEU_THAM_KHAO.md#tl6), [TL7](TAI_LIEU_THAM_KHAO.md#tl7), [TL13](TAI_LIEU_THAM_KHAO.md#tl13).
2. **Lượt mẫu tổng quát (`FIELD_PATTERNS`):** Gán các cột còn lại theo mức ưu tiên khớp toàn phần, khớp ranh giới từ và khớp chuỗi con; cột đã ánh xạ không bị gán đè. Với tệp Danh mục chuẩn, cột `SL` được khóa riêng sang `ton_dau_ky` (tồn đầu kỳ), không ghép nhầm thành số lượng bán.

### 3.3.2. Chuẩn hóa 7 nhóm dữ liệu đầu vào

Sau bước ánh xạ cột, các giá trị thô đi qua hàm chuẩn hóa trong [`normalize.js`](../../src/logic/normalize.js) theo nguyên tắc **chuyển về dạng thống nhất nhưng không làm mất hoặc bịa dữ liệu gốc**. Bảng 3.3 tổng hợp quy tắc chuẩn hóa 7 nhóm đối tượng và các trường hợp biên cần kiểm chứng.

| Nhóm chuẩn hóa | Quy tắc xử lý cốt lõi | Trường hợp biên và xử lý bảo toàn |
| :--- | :--- | :--- |
| 1. Mã định danh | Ép sang chuỗi, xóa ký tự điều khiển ẩn và khoảng trắng dư; giữ nguyên số `0` đầu. | Kiểm tra checksum ISBN-13/EAN-13; nếu sai checksum vẫn giữ mã gốc, gắn cờ cảnh báo và không cho khớp tự động. |
| 2. Văn bản | Đưa về chuẩn Unicode NFC, chuẩn hóa khoảng trắng; tách riêng khóa chuẩn hóa phục vụ tìm kiếm (`normalizeTextForMatching`). | Giữ thông tin trong ngoặc đơn (như `(Bìa cứng)`, `(Tái bản 2025)`) thay vì cắt bỏ để tránh mất dấu hiệu phân biệt ấn bản. |
| 3. Số và Tiền tệ | Xử lý dấu phân cách hàng nghìn (`.` hoặc `,`), loại bỏ ký hiệu tiền tệ (`đ`, `₫`, `VNĐ`). | Ô trống giữ là `Null` (không điền `0`); chuỗi sai định dạng (`12abc34`) hoặc số lượng lẻ (`1.5`) bị gắn cờ loại khỏi doanh thu. |
| 4. Thời gian | Hỗ trợ chuỗi ISO, `DD/MM/YYYY`, ngày có giờ, số serial Excel và chuỗi ngày tiếng Việt (`ngày 7 tháng 7 năm 2025`). | Đánh dấu rõ bằng chứng ngày (`dateEvidence`): `VALID_CONFIRMED`, `AMBIGUOUS_LOCALE` (như `07/11/2025` khi thiếu khai báo DMY/MDY), `INVALID` (`31/02/2026`, `2025-07-32`), `MISSING`. Chỉ `VALID_CONFIRMED` được tham gia báo cáo tháng. |
| 5. Phân loại | Chuẩn hóa tên kênh (`Shopee`, `Lazada`, `TikTok Shop`, `POS`), NXB và trạng thái đơn theo từ điển có xét kèm cột trả hàng/hoàn tiền. | Nhãn trạng thái lạ giữ nguyên làm giá trị chờ (`CHƯA RÕ`); phân biệt yêu cầu hoàn tiền đang xử lý với hoàn tiền đã hoàn tất. |
| 6. Cấu trúc bảng | Tự động phát hiện và xoay bảng ngang đa chi nhánh (`Unpivot`) về dạng dòng. | Dòng sinh ra từ bảng ngang giữ cờ tham khảo riêng, không tự cộng vào doanh thu bán hàng nếu chưa xác nhận ý nghĩa nghiệp vụ. |
| 7. Bảng mã (Encoding) | Đọc đúng UTF-8, phát hiện lỗi mã hóa ký tự (Mojibake) và xuất tệp CSV kèm UTF-8 BOM (`\uFEFF`). | Cảnh báo chuỗi tên sách bị lỗi font để người dùng kiểm tra thay vì tự sửa đoán thành tên khác. |

## 3.4. Đối chiếu thực thể sách nhiều tầng và HITL (RQ2)

### 3.4.1. Đơn vị định danh và Hàng rào đặc thù ngành sách

Kế thừa mô hình thư mục học tách biệt Tác phẩm (`Work`) với Ấn bản (`Edition`) [TL5](TAI_LIEU_THAM_KHAO.md#tl5), hệ thống định nghĩa mục tiêu liên kết là **bản ghi sản phẩm bán lẻ ở mức ấn bản / biến thể** (`canonicalEntityId`) trong Danh mục chuẩn. Trong [`bookMatching.js`](../../src/logic/bookMatching.js), mỗi tên sách và phân loại nguồn được trích xuất 5 nhóm đặc trưng (`bookFeatures`) làm hàng rào loại trừ tự động (`bookConflict`):
1. **Mã định danh 13 chữ số:** Ngăn khớp hai cuốn sách có mã ISBN/EAN hợp lệ khác nhau dù tên tương đồng.
2. **Số tập & số La Mã:** Phân tách số tập đứng sau ngữ cảnh (`Tập 1`, `Tập II`, `Vol. 3`) khỏi số thuộc nhan đề tác phẩm hoặc năm tái bản (tránh nhầm *Tắt Đèn* hay các từ tiếng Việt trùng chữ `I`, `V`, `X`).
3. **Kiểu bìa và Ấn bản / Tái bản:** Phân biệt `Bìa mềm` với `Bìa cứng`, phân biệt năm tái bản/phiên bản đặc biệt nếu Danh mục có khai báo khác nhau.
4. **Ngôn ngữ và Dịch giả:** Phân biệt bản tiếng Việt với bản tiếng Anh/song ngữ nếu hai bên ghi khác ngôn ngữ.
5. **Quy cách Combo / Bộ sách:** Chặn khớp chéo giữa sách bán lẻ từng cuốn với dòng mang biến thể `Combo` hoặc `Trọn bộ`. Nếu Combo thiếu bảng định mức thành phần (`BOM`) và quy tắc phân bổ giá, hệ thống giữ riêng dòng Combo để đối soát thay vì tự chia tách từ tên sách.

### 3.4.2. Kiến trúc đối chiếu 3 tầng kết hợp vòng lặp HITL

Khi vận hành ở chế độ có Danh mục chuẩn ([`entityResolution.js`](../../src/logic/entityResolution.js)), từng dòng giao dịch đi qua tuần tự ba tầng quyết định:

1. **Tầng 1 — Khớp chính xác theo mã định danh (`EXACT`):** Chỉ thực hiện khi `sourceCodeType` được phép đối chiếu trực tiếp (`ISBN`, `CATALOG`, hoặc `CATALOG_ASSUMED`) và ứng viên tìm thấy không vi phạm xung đột biến thể sách (`!bookConflict`). Nếu nguồn khai báo mã nội bộ (`INTERNAL`), hệ thống bỏ qua Tầng 1 để tránh rủi ro hai shop đặt trùng chuỗi mã nội bộ cho hai cuốn sách khác nhau.
2. **Tầng 2 — Quy đổi qua bảng mã phụ (`CROSSWALK`):** Tra cứu cặp `(sourceName, ma_dinh_danh)` hoặc mã nguồn tương đương trong bảng Crosswalk do cửa hàng khai báo để suy ra mã chuẩn trong Danh mục, đồng thời kiểm tra lại điều kiện không xung đột biến thể sách trước khi chấp nhận.
3. **Tầng 3 — So khớp mờ theo tên có ràng buộc và biên cạnh tranh (`FUZZY`):** Với các dòng chưa khớp được ở Tầng 1 và Tầng 2, chuẩn hóa văn bản bằng `normalizeTextForMatching`, sắp xếp các từ theo bảng chữ cái và tính điểm tương đồng dựa trên khoảng cách chỉnh sửa Levenshtein:
   $$\text{Score} = \text{round}\left(100 \times \left(1 - \frac{\text{Levenshtein}(s_1, s_2)}{\max(|s_1|, |s_2|)}\right)\right)$$
   Ngưỡng mặc định của hệ thống quy định:
   - **Tự động khớp (`MATCHED_FUZZY_HIGH`):** Khi `bestScore >= 90`, ứng viên đứng đầu hơn ứng viên đứng thứ hai tối thiểu 6 điểm ($\Delta = \text{bestScore} - \text{runnerUpScore} > 5$), không xung đột biến thể và không rơi vào trường hợp một bên bị khuyết thông tin tập/bìa/ngôn ngữ.
   - **Chuyển người dùng xác nhận HITL (`NEEDS_CONFIRMATION`):** Khi `70 <= bestScore < 90`, hoặc `bestScore >= 90` nhưng cạnh tranh sát điểm ($\Delta \le 5$, gắn nhãn `AMBIGUOUS_CANDIDATES`), hoặc khuyết thông tin phân biệt biến thể (`INCOMPLETE_IDENTITY`). Người dùng xem đối chiếu 2 cột trên màn hình HITL để chọn `Chấp thuận ghép` (`MATCHED_CONFIRMED_USER`) hoặc `Từ chối ghép` (`REJECTED_USER`).
   - **Giữ chưa liên kết (`UNRESOLVED`):** Khi `bestScore < 70` hoặc tất cả ứng viên đều bị loại do `VARIANT_CONFLICT`.

Khi người dùng không có Danh mục chuẩn, hệ thống cho phép chọn một trong ba chiến lược thay thế theo mẫu *Strategy Pattern*: dùng một tệp nguồn làm chuẩn tạm thời (`MASTER_SOURCE`), ghép cặp tham lam đồ thị hai phía (`BIPARTITE`), hoặc gom cụm các bản ghi tương đồng (`CLUSTERING`).

## 3.5. Mô hình kiểm soát chất lượng dữ liệu, Bảng điểm 5 chiều và vòng lặp cải tiến (RQ3)

### 3.5.1. Khung phân tầng kiểm soát 3 mức an toàn và 15 quy tắc nghiệp vụ

Để gắn chặt kiểm tra chất lượng kỹ thuật với độ tin cậy của số liệu tài chính và tồn kho theo tinh thần đánh giá trực tiếp trên bài toán đích của *CleanML* [TL14](TAI_LIEU_THAM_KHAO.md#tl14), hệ thống áp dụng 16 quy tắc kiểm tra trong [`qualityRules.js`](../../src/logic/qualityRules.js) (chia thành 6 nhóm: `schema`, `entity`, `value`, `temporal`, `semantic`, `technical`) kết hợp với 6 kiểm tra hợp đồng tại [`pipeline.js`](../../src/logic/pipeline.js) theo **3 mức xử lý an toàn** — qua đó tách rạch ròi số lượng thao tác máy đã tự dọn sạch với các việc cần con người xử lý:
- **`AUTO_FIXED` (Đã tự sửa):** Các chuẩn hóa tất định về hình thức (chuẩn hóa Unicode NFC, tách phần giờ khỏi ngày hợp lệ, ánh xạ từ điển tên kênh và trạng thái).
- **`NEEDS_CONFIRMATION` (Cần bạn xem):** Các ca ảnh hưởng trực tiếp tới phân bổ sản phẩm hoặc chống nhân đôi doanh thu đòi hỏi người vận hành quyết định (ứng viên HITL hoặc nhóm bản ghi trùng khóa dòng mạnh `REVIEW_REQUIRED` / nghi trùng khóa yếu).
- **`FLAGGED_ONLY` (Đã gắn cờ):** Các bất thường giữ nguyên dữ liệu gốc và chặn/cô lập khỏi tổng báo cáo kỳ hoặc chỉ để tham khảo nghiệp vụ (giá bán `= 0`, lệch giá vượt ngưỡng, sai checksum ISBN-13, ngày không tồn tại hoặc mơ hồ locale, khuyết cột thuộc tính).

Bảng 3.4 tổng hợp 15 quy tắc nghiệp vụ cốt lõi (`BR-01` đến `BR-15`) chi phối quá trình chuẩn hóa, đối chiếu, hạch toán doanh thu và cập nhật tồn kho (được chuẩn hóa thống nhất theo ngưỡng mặc định của mã nguồn).

| Mã quy tắc | Tên quy tắc nghiệp vụ | Logic xử lý áp dụng trong hệ thống | Ảnh hưởng tới báo cáo & tồn kho |
| :--- | :--- | :--- | :--- |
| `BR-01` | Truy vết dòng gốc | Lưu kèm tên tệp nguồn, chỉ số dòng Excel thực tế (`__sourceRow`) và `recordId`; không dùng cột STT hiển thị. | Bảo đảm đối chiếu ngược 100% về chứng từ gốc. |
| `BR-02` | Bảo toàn dữ liệu nguồn | Không ghi đè tên/mã/ngày thô; mọi giá trị chuẩn hóa được lưu ở trường riêng hoặc kèm truy vết `original`. | Giữ nguyên dòng lỗi và dòng hủy trong dữ liệu xuất 41 cột. |
| `BR-03` | Xử lý mã dạng văn bản | Mọi mã SKU, ISBN-13, EAN-13, mã đơn phải đọc/lưu ở dạng chuỗi; kiểm tra checksum 13 số theo chuẩn modulo 10. | Tránh mất số `0` đầu; chặn khớp tự động nếu sai checksum. |
| `BR-04` | Thứ tự ưu tiên đối chiếu | Khớp tuần tự: (1) Mã chuẩn theo phạm vi `sourceCodeType` $\rightarrow$ (2) `Crosswalk` theo nguồn $\rightarrow$ (3) `Fuzzy Token-Sort`. | Giảm phép so sánh mờ và bảo đảm tính nhất quán liên kết. |
| `BR-05` | Chặn xung đột biến thể | Đối chiếu chéo tên, số tập/La Mã, kiểu bìa, tái bản, ngôn ngữ và Combo (`bookMatching.js`) trước mọi tầng khớp. | Ngăn ghép sai hai ấn bản khác nhau có tên hoặc mã gần giống. |
| `BR-06` | Phân ngưỡng HITL mặc định | Đạt `>= 90%`, biên ứng viên thứ hai `> 5` điểm và đủ thông tin biến thể $\rightarrow$ tự khớp; `70% đến < 90%` hoặc nghi ngờ $\rightarrow$ chờ duyệt HITL; `< 70%` $\rightarrow$ chưa liên kết. | Cân bằng giữa tự động hóa và kiểm soát an toàn trước khi chốt tồn kho. |
| `BR-07` | Tách biệt NXB và NCC | Ánh xạ riêng cột `Nhà cung cấp / Phát hành` với `NXB cấp phép`; không gộp cột `Vendor` của sàn vào NXB. | Giữ đúng thuộc tính danh mục khi làm giàu dữ liệu bán. |
| `BR-08` | Phân tách giá bán & phí ship | Doanh thu dòng tính theo đơn giá ưu đãi thực tế (Shopee/POS) hoặc `SKU Subtotal After Discount` / `itemSubtotal` (TikTok/Lazada); không thay bằng Giá bìa Master và không cộng phí ship (`Order Amount`). | Loại bỏ sai lệch đội doanh thu từ phí vận chuyển và thuế. |
| `BR-09` | Loại trừ đơn hủy & hoàn trả | Kết hợp trạng thái giao hàng với cột hoàn tiền/trả hàng/lý do hủy; có tín hiệu hoàn hoặc hủy $\rightarrow$ `CANCELLED`. | Ngăn ghi nhận doanh thu ảo từ đơn đã giao nhưng sau đó hoàn tiền. |
| `BR-10` | Điều kiện ghi nhận bán | Chỉ ghi nhận `INCLUDED` khi đơn `Hoàn thành`, số lượng nguyên dương (`> 0`), giá hợp lệ (`>= 0`), không thuộc bảng ngang và không rơi vào diện chờ trùng khóa mạnh. | Chuẩn hóa nhất quán khái niệm giá trị bán đủ điều kiện theo snapshot. |
| `BR-11` | Giữ chờ trùng khóa mạnh | Nhóm bản ghi lặp cùng `sourceSystem + shopId + ma_don + sourceOrderLineId` bị giữ toàn bộ vào `DUPLICATE_REVIEW` thay vì tự xóa ngẫu nhiên một bản ghi. | Tránh nhân đôi doanh thu hoặc xóa nhầm giao dịch hợp lệ. |
| `BR-12` | Phân tách lỗi thiếu & số 0 | Ô giá trị hoặc số lượng bị trống (`Null`) được gắn cờ giữ chờ, không tự điền thành `0` và không lấy giá bìa đắp vào. | Giữ trung thực số liệu thiếu từ file nguồn. |
| `BR-13` | Bảo toàn ngày mơ hồ | Chỉ dòng có `dateValidity === 'VALID_CONFIRMED'` mới phân bổ vào báo cáo tháng; ngày mơ hồ DMY/MDY hoặc sai (`31/02`) đưa vào nhóm `CHUA_PHAN_BO`. | Ngăn thống kê sai doanh thu giữa các tháng khi ngày chưa đủ căn cứ. |
| `BR-14` | Độc lập khớp mã & cộng tổng | Chấp thuận/từ chối trên HITL chỉ chuyển phân bổ giữa sản phẩm chuẩn với nhóm `CHUA_PHAN_BO`, không làm thay đổi tổng giá trị bán đủ điều kiện theo kênh. | Giữ tính bảo toàn doanh thu toàn hệ thống sau mỗi lần duyệt. |
| `BR-15` | Cập nhật tồn từ mốc đầu kỳ | Chỉ trừ số lượng của đơn `Hoàn thành` (`INCLUDED`) đã liên kết rõ `canonicalEntityId`, có `dateValidity === 'VALID_CONFIRMED'`, không vướng `POSSIBLE_DUPLICATE` và không trùng khóa `orderKey`; giữ nguyên số âm kèm cảnh báo nếu bán vượt tồn đầu. | Bảo vệ an toàn tồn kho chặt hơn điều kiện cộng doanh thu kênh/sản phẩm (chỉ trừ khi đủ căn cứ thời gian và đơn hàng) và chống trừ lặp khi chạy lại. |

### 3.5.2. Mô hình định lượng Bảng điểm chất lượng dữ liệu đầu ra 5 chiều (DQ Scorecard) và vòng lặp tích lũy Crosswalk

Nếu chỉ thống kê tổng lượt cảnh báo thô (ví dụ `645` lượt cảnh báo), người quản trị doanh nghiệp vừa và nhỏ rất khó đánh giá liệu tập dữ liệu đầu ra đã đủ tin cậy để chốt báo cáo hay chưa, vì con số đếm thô phụ thuộc vào kích thước tập dữ liệu và gộp chung thao tác đã tự sửa thành công với cảnh báo tham khảo. Kế thừa khung chất lượng dữ liệu đa chiều hướng người tiêu dùng dữ liệu của Wang & Strong (1996) [TL9](TAI_LIEU_THAM_KHAO.md#tl9) và chuẩn chất lượng dữ liệu **ISO/IEC 25012** [TL18](TAI_LIEU_THAM_KHAO.md#tl18), hệ thống chuẩn hóa mô hình **Bảng điểm chất lượng dữ liệu đầu ra 5 chiều** ([`dataQualityScorecard.js`](../../src/logic/dataQualityScorecard.js)), đo lường mức độ tuân thủ hợp đồng dữ liệu trên thang $[0\%, 100\%]$ song song giữa trạng thái **cơ sở thô trước xử lý** với **đầu ra sau chuẩn hóa/đối chiếu/HITL** theo Bảng 3.5 (gọi $N$ là tổng số bản ghi nạp).

| Ký hiệu & Chiều chất lượng | Cơ sở chuẩn học thuật | Công thức định lượng trên tập dữ liệu đầu ra (%) | Mức cơ sở thô so sánh (`rawScore`) & Ý nghĩa vận hành |
| :--- | :--- | :--- | :--- |
| **`Q_val`** — Hợp lệ miền giá trị | ISO/IEC 25012 (*Accuracy* – tính chính xác cú pháp) | $Q_{\text{val}} = \frac{100}{N}\sum_{i=1}^{N} \mathbb{I}(\neg\text{unpivoted}_i \land \text{ma\_don}_i \neq \emptyset \land \text{disp}_i \notin \{\text{INVALID\_VALUE}, \text{UNKNOWN\_DATA\_TYPE}\})$ | Tỷ lệ dòng thô vốn đã sạch sẵn (`rawQty` nguyên dương thuần túy, không ký tự tiền/dấu phẩy, không mất mã đơn). Bảo đảm dữ liệu hợp lệ cú pháp miền. |
| **`Q_temp`** — Xác thực thời gian | Wang & Strong (*Timeliness*) / ISO/IEC 25012 (*Currentness*) | $Q_{\text{temp}} = \frac{100}{N}\sum_{i=1}^{N} \mathbb{I}(\text{dateValidity}_i = \text{VALID\_CONFIRMED})$ | Tỷ lệ dòng thô vốn đã ở chuẩn `YYYY-MM-DD` hợp lệ trước khi tách giờ/Excel serial/chữ Việt. Cho biết mức độ sẵn sàng lên báo cáo theo kỳ tháng. |
| **`Q_sem`** — Nhất quán ngữ nghĩa | ISO/IEC 25012 (*Consistency*) | $Q_{\text{sem}} = \frac{100}{N}\sum_{i=1}^{N} \mathbb{I}(\text{kenh}_i \in \mathcal{C}^* \land \text{trang\_thai}_i \in \mathcal{S}^*)$ | Tỷ lệ dòng thô đã dùng đúng nhãn chuẩn $\mathcal{C}^*, \mathcal{S}^*$ và không mâu thuẫn cột hoàn/trả. Ngăn phân mảnh kênh hoặc hạch toán nhầm đơn hoàn tiền. |
| **`Q_uniq`** — Duy nhất giao dịch | ISO/IEC 25012 (*Consistency* – không mâu thuẫn do bản sao trùng khóa) | $Q_{\text{uniq}} = \frac{100}{N}\sum_{i=1}^{N} \mathbb{I}(\text{duplicateStatus}_i \neq \text{REVIEW\_REQUIRED})$ | Tách phần lặp khóa dòng mạnh đang bị giữ chờ đối soát snapshot (kèm đếm riêng ca nghi trùng khóa yếu), phản ánh tỷ lệ bản ghi sạch trùng lặp mạnh. |
| **`Q_ready`** — Sẵn sàng phân bổ SP | Wang & Strong (*Completeness*) / ISO/IEC 25012 (*Completeness*) | $Q_{\text{ready}} = \frac{100 \cdot (R_{\text{included}} - R_{\text{unalloc\_prod}})}{R_{\text{included}}}$ *(hoặc tỷ lệ dòng khớp nếu $R_{\text{included}} = 0$)* | So sánh với tỷ lệ doanh thu chỉ khớp ở Tầng 1 (`Exact ID`), đo trực tiếp **tỷ lệ doanh thu đủ điều kiện đã gắn đúng mã sản phẩm chuẩn** trước và sau HITL. |

Từ 5 chiều độc lập trên, **Điểm chất lượng dữ liệu đầu ra tổng hợp** được tính bằng trung bình cộng đều 5 chiều $Q_{\text{overall}} = \frac{1}{5}\sum_{k} Q_k \in [0\%, 100\%]$ (mỗi $Q_k$ được làm tròn một chữ số thập phân trước khi lấy trung bình, đúng với giá trị hiển thị trên giao diện) nhằm cho phép người vận hành và kiểm toán viên so sánh tức thời trạng thái *Cơ sở trước xử lý* $\rightarrow$ *Sau Pipeline tự động* $\rightarrow$ *Sau duyệt HITL* (cùng hiển thị trực tiếp trên Tab `Kiểm Soát Chất Lượng` và sheet Excel `Doi_Soat_Bao_Cao`). Song song đó, khối điều phối đối soát ([`reconciliation.js`](../../src/logic/reconciliation.js)) bổ sung **vòng lặp tích lũy Crosswalk khép kín**: các cặp mã nội bộ đã được người dùng xác nhận `ACCEPT` trên HITL (với điều kiện đủ `internal_code` nguồn $\neq$ mã chuẩn, mã đích tồn tại trong Catalog và không gây xung đột một–nhiều trong cùng nguồn hoặc với ánh xạ chung) được kết xuất thành tệp CSV (`crosswalk-tich-luy-hitl.csv`) để nạp thẳng vào Tầng 2 ở kỳ đối soát tháng sau, giúp nâng dần $Q_{\text{ready}}$ theo thời gian mà không phải duyệt lặp lại cùng một đầu sách.

**Phân biệt hai hệ trục: sáu nhóm xung đột và năm chiều chất lượng.** *Sáu nhóm xung đột* (`schema`, `entity`, `value`, `temporal`, `semantic`, `technical`) phân loại **nguyên nhân** của từng cảnh báo để người vận hành lọc và xử lý trên Tab `Kiểm Soát Chất Lượng`; còn *năm chiều* $Q_k$ đo **mức chất lượng của tập dữ liệu đầu ra**. Hai hệ trục có quan hệ ánh xạ gần đúng: lỗi khiến dòng không đủ điều kiện hạch toán (thiếu mã đơn, số lượng hoặc giá không hợp lệ, bảng ngang) làm giảm $Q_{\text{val}}$; lỗi `temporal` (ngày không tồn tại hoặc mơ hồ locale) làm giảm $Q_{\text{temp}}$; kênh hoặc trạng thái chưa quy về từ vựng chuẩn làm giảm $Q_{\text{sem}}$; nhóm bản ghi trùng khóa dòng mạnh làm giảm $Q_{\text{uniq}}$; và các dòng chưa liên kết hoặc đang chờ duyệt làm giảm $Q_{\text{ready}}$. Một số cảnh báo chỉ mang tính tham khảo (giá bán `= 0` nhưng vẫn hợp lệ miền giá trị, lệch giá so với Danh mục, sai checksum ISBN-13, khuyết cột `thuong_hieu`) vẫn được đếm vào số lượt cảnh báo nhưng không làm đổi điểm $Q_k$; vì vậy hai con số `645` lượt cảnh báo và `96,4%` điểm tổng hợp không mâu thuẫn mà bổ trợ nhau.

## 3.6. Giao thức xây dựng Ground Truth và Đánh giá thực nghiệm

### 3.6.1. Ba lớp nhãn Ground Truth

Để không trộn lẫn kết quả dự đoán của hệ thống với đáp án chuẩn, khóa luận tách biệt ba lớp nhãn tham chiếu độc lập tương ứng với ba câu hỏi nghiên cứu như trong Bảng 3.6.

| Lớp nhãn | Đáp án chuẩn cần xác lập | Căn cứ xác lập độc lập |
| :--- | :--- | :--- |
| **RQ1** (Ánh xạ & Chuẩn hóa) | Quan hệ cột nguồn – trường đích đúng; giá trị chuẩn kỳ vọng; tình trạng ngày hợp lệ/mơ hồ/lỗi. | Đặc tả hợp đồng từng nguồn và dữ liệu gốc trước khi chèn nhiễu. |
| **RQ2** (Đối chiếu thực thể) | Nhãn `MATCH` (kèm `canonicalEntityId` đúng), `NO_MATCH` (ngoài danh mục), hoặc `UNDETERMINED` (thiếu căn cứ phân biệt). | Siêu dữ liệu trong Danh mục chuẩn, quy tắc ngành sách và giao thức kiểm chứng chéo tại Phụ lục A. |
| **RQ3** (Báo cáo & Tồn kho) | Trạng thái đủ điều kiện bán (`INCLUDED`/`CANCELLED`/`DUPLICATE_REVIEW`), số lượng và tổng tiền kỳ vọng theo Kênh, Sản phẩm, Tháng. | Giá trị sạch của giao dịch gốc trước khi làm bẩn kết hợp quy tắc hạch toán ở Bảng 3.4. |

Nguyên tắc quan trọng trong giao thức là **không dùng trạng thái chờ duyệt `NEEDS_CONFIRMATION` làm nhãn Ground Truth**, và trường hợp thiếu thông tin phân biệt ở dữ liệu quan sát được giữ ở `UNDETERMINED` (tách riêng độ bao phủ nhãn) thay vì ép thành `NO_MATCH`.

### 3.6.2. Quy trình tạo dữ liệu tổng hợp có kiểm soát và chống rò rỉ dữ liệu

Nhằm đánh giá định lượng thuật toán khi chưa có bộ log giao dịch thật quy mô lớn từ doanh nghiệp, nhóm áp dụng quy trình chế tạo dữ liệu kiểm soát lấy cảm hứng từ Magellan [TL12](TAI_LIEU_THAM_KHAO.md#tl12), khung thực nghiệm FEVER [TL11](TAI_LIEU_THAM_KHAO.md#tl11) và chuẩn chế tạo dữ liệu của Valentine [TL13](TAI_LIEU_THAM_KHAO.md#tl13):
1. Khởi tạo Danh mục ấn bản sách sạch và các giao dịch chuẩn kèm đáp án đúng ban đầu (`KNOWN_BY_CONSTRUCTION`).
2. Phân rã ra các bảng nguồn theo cấu trúc cột riêng của POS, Shopee, Lazada và chèn có chủ đích các nhóm nhiễu (mất dấu, viết tắt kèm mã nội bộ, sai số tập/bìa/ngôn ngữ/Combo, trùng khóa dòng, ngày không hợp lệ).
3. **Tách rời tuyệt đối theo họ sách (*Entity-Family Disjoint Split*):** Toàn bộ các họ tên sách dùng để tinh chỉnh tham số ở tập phát triển (`Development`) được tách hoàn toàn khỏi tập đánh giá (`Evaluation`), bảo đảm không một cuốn sách nào của tập đánh giá xuất hiện trong quá trình chọn ngưỡng để tránh hiện tượng học vẹt hoặc rò rỉ đáp án [TL12](TAI_LIEU_THAM_KHAO.md#tl12).

Đối với bộ 5 tệp mô phỏng đa sàn gồm `266` dòng giao dịch của nhóm (mang sẵn cấu trúc cột thực tế từ Shopee, Lazada, TikTok Shop, POS và `149` kịch bản lỗi cài đặt có chủ đích, trong đó có 11 dòng biến thể `Combo`, 19 mã vượt độ chính xác 53-bit và các ca lệch ngày/hoàn trả), hệ thống áp dụng phương pháp **kiểm toán cài lỗi định danh theo hợp đồng (*Seeded-Error Integration & DQ Scorecard Audit*)** kết hợp đối chiếu tự động trong `auditHuyData.test.jsx`. Phụ lục A (`GT-PROTOCOL-BOOK-V2`) ghi lại quy ước xác định nhãn (ba lớp `MATCH`, `NO_MATCH`, `UNDETERMINED` và năm trường hợp đặc thù của ngành sách) và là cơ sở để mở rộng sang gán nhãn độc lập khi nhóm tiếp cận được dữ liệu giao dịch doanh nghiệp thật; khóa luận này chưa thực hiện bước gán nhãn độc lập đó nên không báo cáo chỉ số đồng thuận nào.

### 3.6.3. Bộ chỉ số đo lường cho RQ1, RQ2 và RQ3

- **Với RQ1:** Đo `Precision`, `Recall`, `F1` cho bài toán ánh xạ cột (trên tập cột nguồn có nhãn đích), tỷ lệ chuẩn hóa giá trị đúng trên tổng số ô có nhãn xác định, và **tỷ lệ sửa sai giá trị vốn đúng** (false correction rate — bắt buộc tiệm cận `0%`).
- **Với RQ2:** Chỉ tính trên các dòng có nhãn `MATCH` hoặc `NO_MATCH` rõ ràng (loại riêng `UNDETERMINED` và công bố độ bao phủ). Định nghĩa:
  - **TP (True Positive):** Dòng `MATCH` được liên kết tự động đúng mã `canonicalEntityId` kỳ vọng.
  - **FP (False Positive):** Dòng `NO_MATCH` bị ghép nhầm vào một sản phẩm trong Catalog, hoặc dòng `MATCH` bị ghép sai sang mã sản phẩm khác.
  - **FN (False Negative):** Dòng `MATCH` không được liên kết tự động (gồm cả `UNRESOLVED`, `NEEDS_CONFIRMATION` ở phép đo trước HITL, hoặc ghép sai mã).
  - **TN (True Negative):** Dòng `NO_MATCH` được giữ đúng ở trạng thái chưa liên kết (`UNRESOLVED`).
  Từ đó tính:
  $$\text{Precision} = \frac{TP}{TP + FP}, \quad \text{Recall} = \frac{TP}{TP + FN}, \quad F_1 = \frac{2 \cdot TP}{2 \cdot TP + FP + FN}$$
  Đồng thời theo dõi **tỷ lệ cần duyệt (`Review Rate`)**, **số phép so sánh mờ** và kiểm định khoảng tin cậy `95%` bằng **Paired Cluster Bootstrap** (lấy mẫu lại 1.000 lần theo từng cụm họ sách) giữa phương pháp Hybrid đề xuất với các baseline (`Exact-only`, `Fuzzy-only`, `TF-IDF`) và các biến thể cắt bỏ thành phần (*ablation*: tắt Crosswalk, tắt `bookMatching`, tắt biên cạnh tranh).
- **Với RQ3:** Đo **Sai số tuyệt đối trung bình (MAE)** giữa tổng doanh thu dự đoán ($P_g$) và tổng doanh thu chuẩn kỳ vọng ($G_g$) trên từng nhóm báo cáo $g \in \{1, \dots, K\}$ (theo Kênh, Sản phẩm, Tháng):
  $$\text{MAE} = \frac{1}{K} \sum_{g=1}^{K} |P_g - G_g|$$
  Ngoài đối chiếu với baseline cộng gộp thô chưa làm sạch (dùng cùng đơn vị tiền tệ và cùng cấu trúc cột cơ bản), nhóm thực hiện kiểm toán đối soát từng khoản chênh lệch từ đơn hủy, đơn hoàn, bản ghi trùng khóa mạnh và dòng khuyết giá/ngày lỗi để chứng minh nguyên nhân toán học của sai số sau xử lý.
