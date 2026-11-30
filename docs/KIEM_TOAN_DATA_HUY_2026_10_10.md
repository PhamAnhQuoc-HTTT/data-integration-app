# Kiểm toán dữ liệu của Huy và kết quả hệ thống

Ngày kiểm tra: 10/10/2026. Phạm vi: 5 workbook trong `sample-data/new/`, hệ thống local hiện tại và đề cương trong `docs/Đề cương chi tiết.docx`. Các mục 1–7 ghi phát hiện ban đầu trước sửa code. Mục 8 cập nhật sửa lỗi theo trao đổi tiếp theo với Quốc; `audit.json` hiện chứa lần chạy mới nhất. Không chỉnh file nguồn hoặc push Git.

## Kết luận chính

Bộ dữ liệu đủ để thử luồng tích hợp ngành sách. Mapping các cột cốt lõi và phép tính từng dòng khớp với hợp đồng xử lý đang dùng. Chưa thể kết luận toàn bộ dữ liệu, liên kết và báo cáo đã đúng về nghiệp vụ: chưa có Ground Truth được hai thành viên duyệt; còn thiếu định nghĩa biến thể sách, ngày mơ hồ, giai đoạn hoàn tiền, khóa dòng giao dịch và ý nghĩa các trường tiền.

Không chỉ thiếu dữ liệu thật. Theo đề cương, dữ liệu tổng hợp có kiểm soát và Ground Truth độc lập cũng là hướng thực nghiệm hợp lệ. Phần cần làm ngay là chốt đầu ra và xây dựng nhãn đúng, không phải tăng số cột cho giống file của sàn.

## 1 Cách kiểm tra

1. Đọc tên sheet, tiêu đề, giá trị và kiểu ô của từng workbook, lưu SHA-256 để nhận diện phiên bản dữ liệu.
2. Viết ánh xạ cột tường minh và oracle tính số lượng, tiền, trạng thái, ngày và liên kết dự kiến trong `scripts/auditHuyData.mjs`. Oracle không import các hàm mapping, normalize, matching hoặc pipeline của ứng dụng.
3. Đọc file lần thứ hai theo đúng cách của `App.parseToFileState`: bytes array, `cellDates:true`, sheet đầu tiên, dòng đầu là tiêu đề. Chạy pipeline rồi so từng dòng theo tên nguồn và số dòng Excel, không dựa chỉ vào tổng KPI.
4. Kiểm tra các chế độ không có Catalog, logic Accept/Reject và HTML render của HITL/báo cáo. Không dùng các quyết định mô phỏng để làm nhãn Ground Truth.
5. Chạy test, build và lint. Chưa thao tác upload/bấm nút/download trực tiếp bằng trình duyệt trong đợt kiểm toán này; test logic và render tĩnh không thay thế kiểm thử tương tác.

Oracle là phép kiểm tra theo hợp đồng hiện hành, không phải Ground Truth đã phê duyệt. Cột nào chưa chắc ý nghĩa được ghi thành vấn đề cần chủ dữ liệu xác nhận, không ép hệ thống hoặc dữ liệu về cùng một kết quả.

Bằng chứng tái lập:

```powershell
npm.cmd test -- scripts/auditHuyData.test.jsx
npm.cmd test
npm.cmd run build
npm.cmd run lint
```

`outputs/audit-huy-2026-10-10/audit.json` chứa mapping, tổng mong đợi/thực tế, chênh lệch, hash đầu vào và các chẩn đoán. `row_expectations.json` chứa 266 kỳ vọng theo hợp đồng, không có thông tin người nhận/địa chỉ. `ground_truth_review.json` là bản nháp 266 dòng cho Huy và Quốc duyệt; mọi trường nhãn chính thức vẫn để trống.

## 2 Cấu trúc và mapping

| Nguồn | Dòng dữ liệu | Số cột | Mã đơn riêng biệt sau trim |
| --- | ---: | ---: | ---: |
| Danh mục inventory | 57 | 9 | Không áp dụng |
| Shopee | 100 | 44 | 93 |
| POS | 100 | 10 | 93 |
| Lazada | 33 | 34 | 31 |
| TikTok Shop | 33 | 38 | 31 |

Có 266 dòng giao dịch, nhưng chỉ 248 mã đơn riêng biệt khi phân biệt theo nguồn. Không gọi 266 là số đơn duy nhất. Mã đơn lặp có thể là nhiều sản phẩm trong một đơn; không đồng nghĩa bản ghi bị trùng.

| Nguồn | Mã sản phẩm dùng đối chiếu | Ngày giao dịch | Giá trị sản phẩm sử dụng |
| --- | --- | --- | --- |
| Danh mục | ISBN-13, bỏ gạch nối | Không có | Giá bìa là giá tham chiếu, SL không phải lượng bán |
| Shopee | SKU sản phẩm | Thời gian đặt hàng | Giá ưu đãi × Số lượng |
| POS | Item Code | Sale Date | Unit Price × Quantity |
| Lazada | sellerSku | createTime | itemSubtotal; đơn giá suy ra bằng tổng dòng / Qty |
| TikTok Shop | Seller SKU | Created Time | SKU Subtotal After Discount; đơn giá suy ra bằng tổng dòng / Quantity |

Mapping cốt lõi của cả 5 file khớp ánh xạ tường minh. Không dùng orderItemId thay orderNumber; không dùng Order Substatus thay Order Status; không dùng phí/voucher làm kênh; không nhân subtotal với số lượng lần nữa. Cả 4 file giao dịch không có cột kênh chuẩn; giao diện lấy kênh từ tên file hoặc nhãn người dùng chọn. Đổi tên file có thể cần đặt lại nhãn kênh.

31 dòng Lazada/TikTok có mã sàn khác Seller SKU. Đây có thể là hai hệ mã, không tự chứng minh dữ liệu sai. Danh mục cũng có cả Barcode EAN-13 và ISBN-13. Cần chốt hệ mã và Crosswalk khi thử dữ liệu dùng EAN/mã nội bộ; hiện toàn bộ Seller SKU/Item Code đã có ISBN tương ứng trong danh mục, nên tầng Crosswalk chưa được sử dụng.

Số cột nhiều không phải tiêu chí hoàn thành. Thông tin người nhận, địa chỉ, đơn vị vận chuyển và phí có thể tồn tại trong nguồn nhưng chưa được sử dụng cho báo cáo này. Không xem chúng là chức năng đã hỗ trợ chỉ vì file nạp được.

## 3 Phép tính đã đối soát

Không có chênh lệch ở các trường được so sánh trên 266 dòng: nguồn, số dòng nguồn, mã đơn, số lượng, giá, giá trị dòng, trạng thái, điều kiện tính tiền, ngày theo quy ước hiện hành và liên kết theo mã/guard Combo. Không biến mã đơn TikTok 18 chữ số thành số gây mất độ chính xác.

| Kênh | Dòng đủ điều kiện | Giá trị bán đủ điều kiện |
| --- | ---: | ---: |
| Shopee | 63 | 10.689.572 ₫ |
| POS | 95 | 9.021.099 ₫ |
| Lazada | 27 | 3.380.120 ₫ |
| TikTok Shop | 26 | 3.553.969 ₫ |
| Tổng | 211 | 26.644.760 ₫ |

266 dòng gồm 211 `INCLUDED`, 35 `CANCELLED`, 13 `UNCONFIRMED_STATUS`, 7 `INVALID_VALUE`. Giá trị giao dịch tính được 34.266.412 ₫ = giá trị đủ điều kiện 26.644.760 ₫ + hủy/hoàn 5.711.312 ₫ + chưa xác nhận trạng thái 1.910.340 ₫. 55 dòng không đưa vào tổng đủ điều kiện.

Đây là tổng giá trị sản phẩm theo quy ước, không phải tiền sàn trả cho shop, doanh thu thuần kế toán hoặc lợi nhuận. Chưa trừ phí sàn, shop voucher ngoài giá đã chọn, các khoản trợ giá khác hay nghi trùng. Không được gọi phần chênh 7.621.652 ₫ là mức giảm sai số RQ3 khi chưa có tổng đúng độc lập.

### Những phép tính nguồn cần Huy chốt

- Shopee: cả 100 dòng thỏa `Tổng giá bán (sản phẩm) = Giá ưu đãi × Số lượng` và `Giá ưu đãi = Giá gốc − Người bán trợ giá − Được Shopee trợ giá`. Vì vậy không trừ lại hai khoản trợ giá vào giá đã ưu đãi. Đây là quan hệ quan sát trong bộ mô phỏng, không phải xác nhận cấu trúc xuất chính thức của Shopee.
- Lazada: 31/33 dòng thỏa `itemSubtotal = unitPrice × Qty − voucherPlatform − voucherSeller`. Hai dòng Excel 10, 29 có Qty = 0, subtotal = 0 nhưng voucher còn dương.
- TikTok: 31/33 dòng thỏa `SKU Subtotal After Discount = original unit × Quantity − Seller Discount − Platform Discount`. Hai dòng Excel 28, 30 có Quantity = 0 nhưng discount còn dương. Toàn bộ Order Amount lại bằng subtotal + Original Shipping Fee + Taxes, chưa trừ shipping discounts. Không dùng Order Amount làm giá trị sản phẩm.
- Công thức tiền người mua Shopee có 3 ngoại lệ ở dòng 38, 57, 65: nguồn ghi 0 trong khi phép trừ voucher/xu cho kết quả âm. Có thể nguồn cố ý chặn ở 0; phải ghi quy tắc này trong đặc tả dữ liệu, không tự kết luận phần mềm tính sai.
- 17 dòng có giá hiệu dụng bằng 0; 13 dòng trong đó có trạng thái hoàn thành và được coi đủ điều kiện với giá trị bằng 0. Phải xác định quà tặng hay lỗi nhập; hệ thống hiện chỉ cảnh báo.

## 4 Liên kết và xác nhận người dùng

### Có danh mục chuẩn

Kết quả: 255 `MATCHED_EXACT`, 11 `UNRESOLVED`, 0 Crosswalk, 0 fuzzy tự động và 0 đề xuất cần duyệt. Tỷ lệ liên kết tự động là 255/266 = 95,86%, giao diện làm tròn 96%; không phải precision.

11 dòng chưa liên kết đều thuộc TikTok Variation = Combo, tại các dòng Excel 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33. Mã và tên nền có trong danh mục, nhưng danh mục chỉ biểu diễn sách lẻ nên guard Combo giữ riêng. Đây không phải 11 trường hợp thiếu mã trong danh mục. Có 7 dòng Combo đủ điều kiện theo trạng thái và tiền, tổng 1.281.700 ₫, bao gồm một dòng giá 0. Việc chưa liên kết không tự làm mất giá trị giao dịch nguồn.

Tên nguồn và tên danh mục sau bỏ dấu/case/khoảng trắng không khác nhau trong quan hệ cùng mã. Cả lỗi tên như “Chiếc Th thuyền Ngoài Xa” cũng xuất hiện ở danh mục tương ứng, nên không tạo bài toán sửa lỗi tên chỉ bằng matching. Bộ này ở chế độ Catalog chưa chứng minh giá trị tăng thêm của tầng Fuzzy hoặc Crosswalk.

### Không tải danh mục chuẩn

Kết quả dưới đây dùng thứ tự nguồn Lazada, POS, Shopee, TikTok và ngưỡng 70/90 mặc định. Greedy/clustering có thể phụ thuộc thứ tự nguồn; không gọi bảng này là so sánh độ chính xác.

| Chế độ | Liên kết đã chấp nhận trước duyệt | Cần duyệt | Giữ riêng |
| --- | ---: | ---: | ---: |
| Bipartite | 211 | 0 | 55 |
| Clustering | 234 | 5 | 27 |
| Master Source Lazada | 145 | 3 | 118 |
| Master Source POS | 227 | 0 | 39 |
| Master Source Shopee | 170 | 71 | 25 |
| Master Source TikTok | 114 | 0 | 152 |

Cả 6 lần chạy đều giữ 266 dòng, tổng giá trị đủ điều kiện 26.644.760 ₫ và không tạo khóa `CAT:-1`.

Để tự thấy HITL trên chính data của Huy: chỉ chọn 4 file đơn hàng, không tải Catalog; chọn Master Source và chỉ định file Shopee làm chuẩn. Sẽ có 71 dòng cần duyệt. Ví dụ Lazada dòng 4 có Variation = Standard; cùng tên Dungeon Tập 1 có nhiều biến thể trong nguồn Shopee. Điểm tên 100 vẫn cần duyệt vì không đủ thông tin chọn biến thể. Điểm 100 là tương đồng tên, không phải xác suất đúng 100%.

Đã mô phỏng chấp thuận một đề xuất: 170 → 171 dòng được liên kết, 71 → 70 cần duyệt, 1 đã duyệt; từ chối lại trả số liên kết về 170. Tổng tiền giữ nguyên. Đây là kiểm thử tính năng, không phải phê duyệt liên kết đó là đúng nghiệp vụ. Bộ demo 9 dòng riêng cũng được kiểm tra qua Excel đã xuất và HTML render của nút Accept/Reject.

## 5 Các điểm chưa chuẩn

### Cần sửa trong code hoặc nhãn đầu ra

1. **Thông báo thiếu danh mục sai nguyên nhân.** `checkReferentialIntegrity` hiện báo 11 mã “không tồn tại” chỉ vì `UNRESOLVED`, trong khi chúng tồn tại nhưng bị chặn do Combo. Cần phân biệt `ID_NOT_FOUND`, `VARIANT_CONFLICT`, `AMBIGUOUS_CANDIDATES` và `NO_SUITABLE_CANDIDATE`.
2. **Thông báo hủy/hoàn sai ngữ cảnh.** 33 cảnh báo nói “vẫn ghi nhận doanh thu” khi dòng chỉ giữ giá và số lượng nguồn; pipeline đã loại tiền. Nên nói “nguồn có giá trị giao dịch nhưng bị loại theo trạng thái”, không cáo buộc kết quả đang cộng sai.
3. **Metadata danh mục bị rơi.** Mapping đã nhận Mã NCC/Tên NCC, nhưng `buildCatalog` không giữ chúng. 0/57 catalog record giữ NCC; chỉ 33 dòng Lazada có tên NCC nguồn trong xuất. Không nói đầu ra đã làm giàu đầy đủ từ Master. Cũng chưa giữ Barcode EAN thứ hai làm alias.
4. **Giá gốc Shopee không tự là giá bìa.** 100 ô `gia_bia` xuất lấy từ Giá gốc Shopee, không phải giá bìa Master. Các nguồn khác không được bổ sung giá bìa dù liên kết thành công. Cần tách giá gốc nguồn, giá tham chiếu Master và cơ sở giá bán.
5. **NXB không đồng nghĩa NCC.** Publisher ở Shopee/TikTok chứa cả công ty phát hành; `normalizeBrand` còn đổi Nhã Nam thành “NXB Nhã Nam”. Cần giữ giá trị nguồn và phân biệt NXB cấp phép/NCC/phát hành theo Master, không suy diễn vai trò từ tên công ty.
6. **Cảnh báo giá chưa khóa theo biến thể.** `checkCrossChannelPrice` nhóm chỉ theo mã nên so Combo với sách lẻ. Chẩn đoán ban đầu đếm 3 thông báo bắt đầu bằng “Giá bán” trên Combo; 1 trong đó thực ra là cảnh báo giá 0, không phải chênh giá giữa kênh. Cần khóa theo liên kết đã xác lập và biến thể tương thích; đây không phải bằng chứng thất thoát hoặc sai giá.
7. **Bộ đếm RQ1 đặt nhãn chưa khớp.** `idCount = 8` trong bộ này đều là trim mã đơn; mã sản phẩm giao dịch có 0 thay đổi. Nhãn “Mã Định Danh (SKU)” đang làm người đọc tưởng đã sửa 8 SKU. Tách bộ đếm mã đơn/mã sản phẩm hoặc sửa nhãn chung.
8. **HITL hiện chỉ duyệt liên kết.** Có 1 cảnh báo nghi trùng `NEEDS_CONFIRMATION` nhưng không có thao tác duyệt loại trùng ở HITL. Không trình bày mọi cảnh báo “Cần bạn xem” như đều có luồng Accept/Reject.

### Cần chốt nghiệp vụ trước khi sửa

- Có 12 ISBN xuất hiện đồng thời ở cả bìa cứng và bìa mềm; Master không có cột kiểu bìa/variant ID. 133 dòng có mô tả bìa cứng, bìa mềm, Variant A hoặc phiên bản tiêu chuẩn. 255 liên kết đúng quy tắc ISBN hiện hành không chứng minh đã xác định đúng SKU bán hàng. Chọn rõ mức đầu sách hay ấn bản/biến thể, không silently coi các mức là một.
- Có 16 ngày slash mơ hồ. Ví dụ Shopee dòng 14 ghi `07/09/2025`, hệ thống dùng DD/MM thành `2025-09-07`, trong khi mã đơn `250709...` gợi ý ngày 09/07/2025. Đây là dấu hiệu cần hỏi Huy về cách sinh ngày, không đủ để tự sửa dữ liệu. Các mốc thanh toán/giao hàng trong file cũng cần kiểm tra cách sinh trước khi dùng làm chứng cứ.
- Có 11 ngày không tồn tại. 10 dòng trong đó vẫn đủ điều kiện trạng thái/tiền, tổng 1.079.560 ₫. Tổng không lọc kỳ có thể giữ, nhưng báo cáo theo tháng/ngày không được phân bổ các dòng này khi chưa biết ngày đúng. Nên có cờ `dateValidity`/`periodEligible` riêng, không âm thầm xóa giao dịch khỏi mọi tổng.
- 13 dòng chờ trạng thái gồm 7 “Đang vận chuyển”, 2 “Đang xử lý”, 4 “Trả hàng/Hoàn tiền”. Hai dòng Shopee 12, 68 có trạng thái chính Trả hàng/Hoàn tiền nhưng cột refund lại Không trả hàng. Không tự quy tất cả nhãn ghép này thành hoàn tiền đã hoàn tất.
- 20 dòng Shopee ghi Đã hoàn tiền đều được loại khỏi giá trị đủ điều kiện. Bộ hiện chỉ cho biết trạng thái, chưa có số lượng/số tiền hoàn một phần; quy tắc loại cả dòng cần ghi rõ giới hạn.
- Một cặp nghi trùng Shopee dòng 45 và 99 có cùng chữ ký giao dịch, phần giá trị lần sau 245.640 ₫. Các cột nguồn khác không giống hoàn toàn; chưa có nhãn xác nhận là trùng nên không được tự trừ. Nếu giả sử đúng là trùng thì tổng sau loại một bản ghi là 26.399.120 ₫, nhưng đây chỉ là kịch bản giả định, không phải tổng chuẩn.

## 6 Báo cáo học thuật

- **RQ1:** 8 mã định danh, 86 chuỗi, 255 ngày, 161 trạng thái là số thao tác. Các cột số trong dữ liệu này đã là số, nên numberCount = 0 là hợp lý. Chưa đo accuracy mapping/normalization, chưa thử encoding và unpivot bằng bộ Huy.
- **RQ2:** Exact và Multi-tier đều 255/266, delta 0 điểm %. Đúng về thống kê lần chạy; chưa trả lời được cải thiện accuracy/precision/recall. Giữ baseline trước HITL riêng với KPI sau HITL.
- **RQ3:** Các tổng đã đối soát nhưng chưa có tổng đúng độc lập, xử lý trùng/hoàn một phần/kỳ thời gian đầy đủ. Chưa kết luận giảm sai lệch báo cáo.
- **Chất lượng:** Có 678 thông báo, gồm cả 213 ghi nhận tách giờ, 103 cảnh báo checksum mã mô phỏng và nhiều cảnh báo trên cùng dòng. Không gọi là 678 giao dịch sai hay 678 lỗi nghiệp vụ đã chứng minh. Checksum vẫn là cảnh báo theo thỏa thuận, không chặn dữ liệu.
- **Thuật ngữ:** HITL là duyệt thủ công, chưa phải Active Learning vì chưa huấn luyện/cập nhật mô hình từ nhãn. Bipartite hiện là greedy, không bảo đảm tối ưu tổng trọng số. Không dùng “100% doanh thu ảo đã bóc tách”, “core hoàn thành 100%” hoặc “độ chính xác 96%”.

## 7 Việc tiếp theo theo thứ tự

1. Hai thành viên duyệt hợp đồng đầu ra trong `DAC_TA_DAU_RA_VA_GROUND_TRUTH.md`: mức định danh, cơ sở tiền, ngày, hoàn tiền, khóa trùng và phạm vi HITL.
2. Huy bổ sung data dictionary cho cột do mình tạo, công thức sinh tiền/ngày, ID biến thể hoặc quy ước gộp đầu sách. Đóng băng bộ Huy như bộ smoke test có hash, giữ nguyên các lỗi chủ động kèm nhãn.
3. Sửa các vấn đề code/nhãn đã xác định ở mục 5; không thay tổng/ghép sách chỉ để làm đẹp số liệu. Bổ sung regression về đúng nguyên nhân cảnh báo, metadata và variant-aware price checks.
4. Huy và Quốc duyệt `ground_truth_review.json` độc lập với dự đoán hệ thống. Không lấy 255 MATCHED_EXACT của chương trình làm 255 nhãn đúng. Với dòng thiếu căn cứ, ghi UNDETERMINED và báo cáo độ bao phủ nhãn.
5. Tạo bộ challenge có thiếu mã/mã nội bộ, biến thể tên, sách mới ngoài danh mục, ứng viên cạnh tranh, tập/bìa/combo khác, hoàn một phần, trùng thật và nhiều sản phẩm hợp lệ trong cùng đơn. Bộ Huy gốc không đủ độ khó để đánh giá riêng RQ2.
6. Xây evaluator RQ1/RQ2/RQ3, split theo đầu sách/họ sách trước khi sinh biến thể để tránh leakage; chỉnh ngưỡng trên validation, chỉ báo kết quả cuối trên test. Đo tự động trước duyệt và sau duyệt riêng; người duyệt không được xem nhãn đáp án khi đánh giá HITL.
7. Kiểm thử tương tác trình duyệt với data gốc, Master Source Shopee và bộ challenge: upload, chọn mapping/config, Accept/Reject/đổi quyết định, chạy lại/reset, tải Excel/CSV. Kiểm tra hiệu năng và dữ liệu lớn riêng.
8. Gửi thầy bản tiến độ cập nhật. Đang xây dựng/thử nghiệm giai đoạn 3, nhưng giai đoạn 2 chưa hoàn tất phần đặc tả và Ground Truth. Không báo là đã sang hoàn thiện nghiên cứu chỉ vì phần mềm chạy được.

## 8 Cập nhật sau sửa code và quy ước Ground Truth

- Đã tách nguyên nhân `VARIANT_CONFLICT`, `ID_NOT_FOUND`, `AMBIGUOUS_CANDIDATES`, `NO_SUITABLE_CANDIDATE` trong Catalog/Master Source. 11 Combo không còn bị báo thiếu mã trong Master; vẫn không ép tạo HITL hoặc tách khi thiếu thành phần.
- Đã sửa câu hủy/hoàn: giữ tiền giao dịch nguồn nhưng không cộng vào tổng đủ điều kiện, không nói hệ thống đang ghi nhận doanh thu sai.
- 57/57 bản ghi danh mục giữ NCC; 255 dòng được liên kết có metadata NCC và giá bìa Master. Giữ NXB/Thương hiệu và NCC nguồn riêng. Giá gốc Shopee/TikTok không bị gọi là giá bìa. Nhã Nam không bị tự đổi thành “NXB Nhã Nam”. Alias EAN thứ hai chưa triển khai.
- So giá giữa kênh chỉ trên liên kết đã xác lập, biến thể nguồn tương thích và không có xung đột tập/bìa/Combo. Cảnh báo giá 0 vẫn giữ; không coi khác giá là lỗi nghiệp vụ đã chứng minh.
- RQ1 báo 8 mã đơn được làm sạch, 0 mã sản phẩm, 86 chuỗi và 255 ngày; 173 trạng thái được chuẩn hóa sau bổ sung Đang vận chuyển và nhãn chung trả/hoàn. Đây vẫn là số thao tác, không phải accuracy.
- Ngày mặc định DD/MM; MM/DD không mơ hồ trong bộ gốc vẫn được đọc và cảnh báo ngoại lệ. Chưa sửa ngày mơ hồ/không tồn tại hoặc tự phân bổ báo cáo theo kỳ.
- Trả/hoàn đang yêu cầu hoặc không rõ giai đoạn giữ chờ, hoàn tất xác định bị loại theo snapshot. Chính sách không phải doanh thu thuần kế toán và không hỗ trợ tự suy đoán hoàn một phần. Duyệt liên kết không phải phê duyệt hoàn tiền.
- Xuất 33 cột, thêm giá gốc, tham chiếu danh mục, metadata nguồn, ngày nguồn, nguyên nhân liên kết. Accept bổ sung metadata; Reject không giữ metadata từ ứng viên.
- Ground Truth có policyVersion/policies và 12 gợi ý trạng thái cập nhật; giữ nhãn chính thức chưa duyệt. Test không còn ghi đè GT; đối soát nguồn bằng hash và sourceRow. Mục tiêu xét từng sách trong Combo cần bảng thành phần và quy tắc phân bổ tiền trước khi triển khai.

Kiểm tra lại 266 dòng: không có chênh lệch trong các trường oracle; 255 exact, 11 chưa liên kết, 0 HITL ở Catalog; tổng giá trị đủ điều kiện **26.644.760 ₫** không đổi. Chẩn đoán thông báo thiếu mã sai, thông báo vẫn ghi nhận doanh thu và chênh giá kênh trên Combo đều bằng 0. Có **644 thông báo chất lượng**, bao gồm thao tác chuẩn hóa và cảnh báo, không phải 644 giao dịch sai.

**162 test đạt trong 10 test files**, production build đạt, lint không có lỗi chặn (còn cảnh báo hiện hữu), `git diff --check` không có lỗi whitespace. Chưa kiểm thử tương tác trình duyệt hoặc dữ liệu lớn. Các vấn đề về nhãn ấn bản, thành phần Combo, ngày đúng, nghi trùng và hoàn một phần vẫn cần dữ liệu/chứng cứ độc lập; không coi là đã giải quyết chỉ vì test đạt.
