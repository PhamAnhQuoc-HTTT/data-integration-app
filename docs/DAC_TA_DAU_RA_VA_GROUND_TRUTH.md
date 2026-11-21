# Đặc tả đầu ra và kế hoạch Ground Truth

Ngày cập nhật: 10/10/2026, sau sửa code theo trao đổi với Quốc. DD/MM là quy ước mặc định; yêu cầu trả/hoàn chưa hoàn tất giữ chờ. Mức định danh sách và thành phần Combo còn cần Huy/Quốc chốt. Phân biệt quy tắc vận hành đã triển khai với nhãn Ground Truth được duyệt độc lập.

## 1 Mục tiêu đầu ra

Đầu ra chính là tập **dòng giao dịch sản phẩm đã tích hợp, có nguồn gốc và tình trạng xử lý**, không phải bảng chỉ chứa dòng “sạch”. Dòng hủy, hoàn, chưa liên kết hoặc nghi trùng phải được giữ để đối soát. Từ tập này mới tạo các tổng quản trị theo điều kiện cụ thể.

Hệ thống hiện xuất 33 cột. Đã bổ sung giá gốc nguồn, giá tham chiếu danh mục, NXB/Thương hiệu nguồn, mã/tên NCC nguồn, ngày nguồn và mã nguyên nhân liên kết cho Catalog/Master Source. Metadata NCC/tác giả/giá bìa Master chỉ được đưa vào giao dịch khi liên kết đã xác lập, kể cả sau Accept; không lấy metadata ứng viên đang chờ hoặc đã Reject. Giữ biến thể nguồn và số tiền gốc. Chưa có bảng thành phần Combo, ID ấn bản đầy đủ, nhật ký người duyệt, bộ đánh giá GT hoặc báo cáo theo kỳ. Không khẳng định mọi trường đề xuất bên dưới đều đã triển khai.

## 2 Các quyết định cần chốt trước

| Quyết định | Đề xuất | Cần xác nhận |
| --- | --- | --- |
| Đơn vị một dòng | Một dòng sản phẩm trong một đơn, giữ source + sourceRow ổn định | Có dòng lặp do xuất nhiều lần, cập nhật trạng thái hay nhiều SKU trong cùng đơn không? |
| Định danh sách | Tạm liên kết theo bản ghi sách trong danh mục hiện có; giữ biến thể nguồn và để canonicalVariantId chưa xác định nếu thiếu chứng cứ | Bìa cứng/mềm là hai SKU riêng? Variant A/Standard nghĩa là gì? Không được tuyên bố đã xác minh ấn bản |
| Mã nguồn | Giữ Seller SKU, SKU biến thể và mã sàn riêng; Crosswalk có phạm vi nguồn | Cột mã nào thực sự là ISBN, mã nội bộ hoặc mã sàn? |
| Giá trị bán | Giá trị sản phẩm sau phần giảm giá đã nằm trong giá/subtotal được chọn | Có tính thêm shop voucher, trợ giá sàn, thuế hoặc chiết khấu cấp đơn không? |
| Trạng thái | Chỉ cộng hoàn thành và số liệu hợp lệ; yêu cầu trả/hoàn hoặc nhãn chung giữ chờ, đã hoàn tất bị loại theo snapshot | Đã giao có đủ điều kiện báo cáo quản trị của nhóm không? Hoàn một phần/yêu cầu bị từ chối xử lý thế nào? |
| Ngày | Mặc định DD/MM/YYYY; lưu chuẩn ISO YYYY-MM-DD, giữ ngày nguồn; không đoán bằng mã đơn | Bộ gốc trộn MM/DD không mơ hồ nên vẫn hỗ trợ và cảnh báo ngoại lệ; 16 ngày slash mơ hồ và 11 ngày không tồn tại cần Huy xác minh |
| Nghi trùng | Cảnh báo đến khi có line ID/duplicate label đủ căn cứ | Giữ bản nào, khóa nào xác nhận trùng? |
| HITL | Duyệt liên kết có ứng viên và đủ thông tin; không ép duyệt dòng chưa có ứng viên | Khi thiếu variant, người duyệt có thêm nguồn chứng cứ gì để chọn đúng? |

Nếu chọn báo cáo chỉ ở mức đầu sách, phải nói rõ đó là liên kết sách nền theo mã, giữ biến thể nguồn và không báo như đã xác định đúng SKU bán. Nếu chọn mức ấn bản/biến thể, cần bổ sung danh mục tương ứng và chính sách khi thiếu metadata; không tự biến mọi tên gần giống thành đề xuất hợp lệ.

### Mức sách/ấn bản và Combo áp dụng tạm thời

Một tác phẩm có thể có nhiều ấn bản, bản dịch, tập và kiểu bìa; không gộp mọi tên tương tự thành một sản phẩm. `canonicalBookId` trong bản nháp hiện chỉ là ID bản ghi danh mục mà người tạo dữ liệu xác nhận, không phải ID tác phẩm trừu tượng. ISBN thật thường gắn với ấn bản/định dạng; mã mô phỏng đang dùng lại cho bìa cứng/mềm chưa đủ chứng minh quan hệ đó. Giữ `canonicalVariantId = null` nếu chưa xác định, không tạo ID giả và không dùng 255 exact links làm độ chính xác biến thể.

Theo hướng Quốc đề xuất, mục tiêu là **xét riêng từng sách thành phần của Combo khi biết thành phần**. Để triển khai tách cần bảng `bundleId, componentBookId, componentVariantId (nếu có), componentQuantity` và quy tắc phân bổ giá được nhóm duyệt. Ví dụ một Combo gồm A × 1 và B × 1, mua 2 Combo thì có A × 2 và B × 2; đây chỉ là ví dụ thiết kế, không phải suy đoán thành phần 11 dòng TikTok.

Giữ dòng Combo cha để truy vết; dòng phân tích thành phần phải có khóa con riêng và liên kết về dòng cha. Tổng tiền phân bổ phải bằng tiền dòng Combo; không cộng đồng thời tiền cha và tiền con. Biết thành phần nhưng chưa biết phân bổ giá thì có thể đánh giá liên kết/số lượng, chưa tạo doanh thu từng sách. Bộ hiện chỉ ghi “Combo”, vì vậy code **chưa triển khai tách Combo**, vẫn giữ 11 dòng chưa liên kết, không ép thành 22 dòng hay chia đôi tiền.

### Trả hàng/hoàn tiền và phạm vi tiền báo cáo

- Đã giao/hoàn thành, không có yêu cầu trả/hoàn chưa giải quyết, giá và số lượng hợp lệ: cộng vào tổng quản trị.
- Có yêu cầu hoặc đang xử lý/đối soát trả/hoàn: `UNCONFIRMED_STATUS`, không cộng tạm thời, không gọi là đã hoàn tiền.
- Nhãn chung “Trả hàng/Hoàn tiền”, “Hoàn tiền” hoặc “Refund” không nêu giai đoạn: giữ chờ. “Đã hoàn tiền”/“Refunded”/“Refund completed” hoặc đã trả xác định: loại theo snapshot. Canonical “Trả hàng” giữ ý nghĩa trạng thái returned; cột yêu cầu/hoàn nguồn mơ hồ vẫn phải đối soát.
- Không tự suy ra tiền hoàn một phần, không ghi âm thêm một lần, không xóa tiền gốc. Yêu cầu bị từ chối/rút lại cần trạng thái kết thúc rõ ràng mới xét lại.

Đây là quy tắc thận trọng cho **giá trị bán đủ điều kiện tại snapshot**, không phải kết luận kế toán rằng giao dịch đang yêu cầu trả chưa từng phát sinh doanh thu. Luồng trả/hoàn của sàn khác HITL: nút Accept/Reject chỉ duyệt liên kết sản phẩm, không duyệt hoàn tiền hay xác nhận doanh thu.

## 3 Hợp đồng các đầu ra đề xuất

### Tập giao dịch tích hợp

- Truy vết: recordId, sourceId/sourceName, sourceRow, sourceOrderId, sourceOrderLineId nếu có; giữ ô gốc hoặc bản snapshot nguồn có hash.
- Thông tin nguồn: sourceProductId, sourceVariantId, sourceTitle, sourceVariant, rawPublisher/rawSupplier, rawDate, rawOrderStatus, rawRefundStatus.
- Dữ liệu chuẩn: canonicalBookId, canonicalVariantId, canonicalTitle, publisher, supplierCode/supplierName, canonicalDate, dateValidity, periodEligible, channel, quantity.
- Tiền: sourceUnitOriginalPrice, effectiveUnitPrice, sourceProductLineAmount, priceBasis, catalogListPrice, lineAmount, revenueDisposition, eligibleAmount. Không thay số thiếu bằng 0. Không gọi giá gốc của sàn là giá bìa của Master.
- Liên kết: matchStatus, matchTier, matchScore, candidateId/candidateTitle/candidateVariant, reasonCode, reviewDecision. Khi NEEDS_CONFIRMATION, candidate không được coi là canonical đã xác lập.
- Chất lượng: danh sách ruleId và issueId; không dùng tên sản phẩm hay số dòng hiển thị làm định danh duy nhất cho nhãn.

Giá trị bán đủ điều kiện hiện tại:

```text
unit-price source: lineAmount = quantity × effectiveUnitPrice
line-subtotal source: lineAmount = sourceProductLineAmount
eligibleAmount = lineAmount nếu hoàn thành, quantity nguyên dương, giá hợp lệ
eligibleAmount = 0 cho tổng báo cáo nếu bị loại
```

eligibleAmount = 0 ở tổng không có nghĩa lineAmount nguồn bị thay thành 0. Dòng thiếu dữ liệu giữ unavailable và lý do. Liên kết sách và ghi nhận giá trị giao dịch là hai quyết định khác nhau; chưa liên kết vẫn có thể cộng giao dịch hợp lệ, nhưng không gán tiền vào sản phẩm chuẩn chưa xác lập.

### Báo cáo chất lượng

Mỗi issue một dòng: issueId, recordId, ruleId, group, severity, field, rawValue, normalizedValue, reason, xử lý tự động/đang cần duyệt/chỉ cảnh báo. Báo số issue và số dòng bị ảnh hưởng riêng. Phân biệt cảnh báo ISBN mô phỏng, thao tác chuẩn hóa định dạng và lỗi nghiệp vụ.

### Báo cáo quản trị

Giá trị sản phẩm đủ điều kiện theo kênh; số dòng và số đơn phân biệt; trạng thái hủy/hoàn/chờ; chưa liên kết; số lượng theo sản phẩm chuẩn đã xác lập và phần nguồn chưa liên kết. Báo cáo theo kỳ chỉ dùng ngày đã đủ căn cứ, kèm phần tiền chưa phân bổ kỳ. Nếu cần doanh thu thuần/đối soát sàn/lợi nhuận phải bổ sung đặc tả phí, thanh toán, thuế, giá vốn và hoàn một phần trước.

### Báo cáo nghiên cứu

Ghi datasetVersion/hash, schema/ruleVersion, ngưỡng, chế độ/cấu hình, phân chia dữ liệu, GT version, số nhãn được duyệt và số không xác định. Phân biệt kết quả tự động trước HITL với kết quả sau HITL. Không nhúng các nhãn GT hoặc đáp án kỳ vọng vào file giao dịch dùng cho matching.

## 4 Nhãn Ground Truth

Khóa nhãn là `source + sourceRow` trong snapshot đã đóng băng. Mã đơn có thể lặp nên không đủ làm khóa nhãn. Nếu đổi thứ tự dòng, phải ánh xạ phiên bản chứ không tự tái sử dụng số dòng cũ.

`outputs/audit-huy-2026-10-10/ground_truth_review.json` có 266 dòng. Trường suggestions được tính theo hợp đồng để hỗ trợ đọc; trường expected và reviewer vẫn chưa điền. Huy/Quốc không được phê duyệt hàng loạt chỉ vì chương trình hiện cho đúng tổng.

Đã thêm `policyVersion`/`policies` vào bản nháp, cập nhật 5 gợi ý trạng thái “Trả hàng/Hoàn tiền” sang chờ đối soát và 7 gợi ý “Đang vận chuyển” sang Đang xử lý; giữ rawStatus, rawDate, expected, reviewer và notes. Không tự sửa 16 ngày mơ hồ hoặc nhận một ISBN là đúng mọi kiểu bìa. Test kiểm toán không còn tạo lại/ghi đè file GT; khi đổi dữ liệu phải lập phiên bản mới và đối soát hash trước khi tái dùng nhãn.

Với ngày, gợi ý vận hành DD/MM chưa tự là nhãn ngày đúng. Khi duyệt dùng `dateValidity` phân biệt `VALID_CONFIRMED`, `AMBIGUOUS_LOCALE`, `INVALID`, `MISSING`; để canonicalDate chưa xác định nếu không có bằng chứng. Đây là quy ước nhãn đề xuất, chưa phải cờ lọc kỳ đã triển khai trong pipeline.

| Nhóm nhãn | Nội dung phải xác định |
| --- | --- |
| RQ1 | mapping từng cột cần hỗ trợ; giá trị chuẩn mong đợi cho mã, văn bản, số, ngày, trạng thái; ô có lỗi thật hoặc không đủ căn cứ |
| RQ2 | canonicalBookId/variantId, quyết định đúng là MATCH hoặc NO_MATCH hoặc UNDETERMINED; các ứng viên dễ nhầm và quan hệ khác tập/bìa/combo |
| RQ3 | revenueDisposition và eligibleAmount đúng; duplicateGroupId/isDuplicate; số lượng/số tiền hoàn nếu có; tổng theo kênh/kỳ đúng |
| Chất lượng | ruleId kỳ vọng; dữ liệu thiếu/lỗi/biến thể hợp lệ phải phân biệt, không coi mọi khác biệt giá là sai |

Nhờ người tạo dữ liệu cung cấp giá trị sạch **trước khi chèn lỗi**, quan hệ sách/biến thể, duplicate group và logic sinh tiền/ngày. Hai thành viên duyệt chéo các trường hợp khó, ghi người duyệt và bằng chứng, giải quyết bất đồng rồi khóa nhãn. Dòng không đủ căn cứ giữ UNDETERMINED; báo tỷ lệ bao phủ nhãn và không âm thầm coi nó là sai hay không-match.

Không gắn “NEEDS_CONFIRMATION” làm nhãn chân lý duy nhất: đó là quyết định của thuật toán theo ngưỡng, còn GT phải xác định thực thể đúng hoặc quan hệ không tồn tại. Đánh giá tỷ lệ chuyển HITL là chỉ số vận hành riêng.

## 5 Thiết kế thực nghiệm

Giữ bộ Huy gốc làm smoke test và nguồn cấu trúc. Bộ này có 255 exact theo mã nên không đủ sức phân biệt Exact với Multi-tier. Tạo bản challenge độc lập, không sửa ngược dữ liệu gốc để đạt tỷ lệ đẹp. Tối thiểu bao phủ:

- Exact đúng, mã nội bộ qua Crosswalk có phạm vi nguồn, thiếu mã nhưng tên đủ rõ.
- Lỗi tên/không dấu/đảo từ và tên gần giống không phải cùng sách.
- Sách mới không có danh mục, hai ứng viên cạnh tranh, khác tập, năm tái bản, kiểu bìa và combo.
- Nhiều sản phẩm hợp lệ trong một đơn, trùng thật, cập nhật trạng thái không phải trùng, cùng mã nội bộ ở hai nguồn khác sách.
- Đơn hoàn thành/hủy/hoàn hoàn tất/hoàn một phần/đang yêu cầu hoàn; thiếu hoặc xung đột trạng thái.
- Giá 0 hợp lệ và giá 0 lỗi, số lượng 0/âm/lẻ, tiền sai định dạng; ngày ISO/Excel/slash có locale xác định, ngày không tồn tại, thiếu ngày, encoding lỗi và bảng ngang không phải dữ liệu bán.

Chia train/validation/test theo họ sách/nhóm thực thể trước khi tạo biến thể để tránh cùng một sách lọt vào cả tập chỉnh ngưỡng và tập đánh giá. Giữ tỷ lệ lỗi và số lượng từng nhóm minh bạch. Khóa schema và dataset hash trước chạy; không đổi ngưỡng sau khi nhìn test.

### Chỉ số

- RQ1: accuracy ánh xạ trên trường trong phạm vi đã khai báo; tỷ lệ chuẩn hóa đúng trên ô có nhãn; false correction rate; độ bao phủ. Cột ngoài phạm vi phải báo riêng, không tự coi “đã map” vì file đọc được.
- RQ2: so canonical ID dự đoán với ID đúng, không chỉ đếm MATCHED. Tính precision/recall/F1 cho exact, multi-tier tự động và sau HITL với cùng tập nhãn; xác định trước cách tính wrong-link và no-match. Báo wrong-link, unresolved, review workload, thời gian duyệt, theo từng nhóm lỗi. Baseline Exact phải dùng cùng điều kiện dữ liệu/candidate set.
- RQ3: so tổng thô và tổng sau xử lý với tổng GT theo cùng metric/kênh/kỳ. Báo sai số tuyệt đối, sai số tương đối khi tổng đúng khác 0, và MAE theo nhóm/kỳ nếu đủ mẫu; không biến tiền hủy/hoàn bị loại thành mức giảm sai số mặc định.
- Hiệu năng: đo file parsing, runPipeline, export riêng; dùng cùng môi trường, lặp lại nhiều lần. Không dùng các `delay` của thanh tiến trình UI làm thời gian thuật toán.

Với HITL, người duyệt chỉ nhìn thông tin mà người dùng thực có thể có; không được xem nhãn đáp án rồi chấp thuận. Nếu UI chỉ đưa một ứng viên nhưng dữ liệu không đủ chọn biến thể, phải ghi thiếu căn cứ, không bắt người dùng “đoán đúng”.

## 6 Phân công đề xuất

- Huy: xác nhận data dictionary, quy tắc sinh dữ liệu và đầu ra mong đợi; chuẩn bị nhãn, giải thích các dòng mơ hồ; thử UI và kiểm tra file xuất.
- Quốc: sửa pipeline/đầu ra theo đặc tả đã chốt; viết regression và evaluator; đo thời gian, lập bảng kết quả/biểu đồ.
- Cả hai: duyệt chéo GT, quyết định phạm vi báo cáo, phân tích sai sót, đối chiếu đề cương và cập nhật thầy.

Phân công này nối tiếp vai trò trong đề cương; không coi là cam kết thời hạn khi nhóm chưa thống nhất lịch.
