# Chương 3 Phương pháp tích hợp và xây dựng Ground Truth

Chương này đặc tả phương pháp tích hợp dữ liệu bán hàng đa nguồn, cơ chế kiểm soát chất lượng và quy trình xây dựng tập nhãn tham chiếu (Ground Truth) theo hợp đồng dữ liệu phiên bản `sales-contract-v2-2026-10-26`. Chương cũng phân định rõ các thành phần đã được hiện thực hóa và kiểm thử tự động với những kịch bản nghiệp vụ biên cần dữ liệu bổ sung. Các kết quả thực nghiệm đánh giá phương pháp theo giao thức này được trình bày tại Chương 5.

## 3.1 Mô hình bài toán

Đầu vào gồm các bảng bán hàng từ các nguồn được khai báo, danh mục sản phẩm nếu có và Crosswalk tùy chọn. Đầu ra là các dòng dữ liệu tích hợp có truy vết, tình trạng chất lượng, quyết định liên kết và điều kiện tham gia báo cáo. Đầu ra không chỉ gồm những dòng đã liên kết hoặc không có cảnh báo.

Thực nghiệm chính được đề xuất dùng chế độ đối chiếu với Catalog để xác định rõ không gian thực thể. Các chế độ không có Catalog có thể trình bày như chức năng bổ sung; không trộn các chỉ số của những chế độ khác nhau vào cùng kết luận mà thiếu giao thức đánh giá.

Đơn vị một dòng nghiên cứu là dòng sản phẩm trong đơn hàng. Nếu báo cáo nguồn ở mức đơn, từng đơn vị sản phẩm hoặc sự kiện trạng thái, cần có quy tắc chuyển đổi được kiểm định trước. Trường hợp không xác định được grain giữ riêng, không tự tạo giả dòng giao dịch.

## 3.2 Hợp đồng nguồn và schema đích

### 3.2.1 Hồ sơ từng nguồn

Mỗi phiên bản nguồn cần lưu hệ thống, shop, kênh, thị trường, tên báo cáo, thời điểm xuất, khoảng thời gian được chọn và hash tệp. Hồ sơ còn ghi grain, khóa dòng, kiểu mã sản phẩm, định dạng ngày, múi giờ nếu có, tiền tệ, nghĩa của các cột tiền và quan hệ trạng thái giao hàng–trả/hoàn.

Một tệp mới từ cùng hệ thống có thể chồng lấn dữ liệu với tệp cũ. Tên file được dùng để truy vết nhưng không đủ làm định danh nghiệp vụ để quyết định hai giao dịch có độc lập hay không. Đây là ca bắt buộc trong bộ thử trùng lặp.

### 3.2.2 Schema nghiên cứu đề xuất

Các tên trường trong Bảng 3.1 là tên logic dùng để đặc tả lược đồ nghiên cứu; trong mã nguồn triển khai, một số thuộc tính tương ứng giữ tên biến tiếng Việt không dấu như `ma_don`, `ma_dinh_danh`, `so_luong`, `gia` và `__sourceRow` để tương thích với cấu trúc bảng hiển thị. Phiên bản `sales-contract-v2-2026-10-26` bổ sung ID bản ghi, `canonicalEntityId`, bằng chứng ngày và phạm vi hệ thống/shop/dòng đơn. Đơn vị đánh giá hiện tại là bản ghi sản phẩm trong Danh mục chuẩn (Catalog); chỉ có thể gọi là ấn bản/biến thể đã xác minh khi siêu dữ liệu và GT đủ căn cứ.

| Nhóm | Trường logic | Ý nghĩa và ràng buộc |
| --- | --- | --- |
| Truy vết | `recordId`, `datasetVersion`, `sourceSystem`, `shopId`, `sourceFile`, `sourceRow` | Xác định dòng trong snapshot; không dùng tên sản phẩm làm khóa duy nhất |
| Giao dịch | `sourceOrderId`, `sourceOrderLineId` | Chuỗi giữ nguyên độ chính xác; khóa cần phạm vi hệ thống/shop |
| Sản phẩm nguồn | `sourceProductCode`, `sourceCodeType`, `sourceTitle`, `sourceVariant` | Tách mã shop, mã sàn, ISBN và mô tả nguồn nếu có căn cứ |
| Sản phẩm chuẩn | `canonicalEntityId` | Một ID của bản ghi Catalog khi liên kết được chấp nhận; mô hình Work–Edition–Variant riêng là hướng mở rộng, chưa suy ra từ ID này |
| Thời gian | `rawDate`, `canonicalDate`, `dateValidity`, `dateRole` | Phân biệt ngày đặt/thanh toán/giao; trạng thái ngày mơ hồ được giữ riêng |
| Số lượng và tiền | `quantity`, `currency`, `priceBasis`, `effectiveUnitPrice`, `productLineAmount` | Phân biệt đơn giá và tổng dòng; giá trị thiếu khác 0 |
| Trạng thái | `rawOrderStatus`, `rawReturnStatus`, `normalizedStatus` | Lưu cả bằng chứng nguồn và kết quả quy tắc |
| Liên kết | `matchStatus`, `matchTier`, `matchScore`, `candidateId`, `reasonCode` | Ứng viên chờ duyệt chưa là canonical được xác lập |
| Báo cáo | `reportDisposition`, `eligibleAmount`, `unallocatedReason` | Tách quyết định tính tổng với quyết định liên kết sản phẩm |
| Chất lượng | `issueId`, `ruleId`, `field`, `rawValue`, `normalizedValue`, `severity` | Một dòng có thể có nhiều issue; cần bảng issue riêng hoặc cấu trúc tương đương |

Danh mục cho đánh giá biến thể cần mô tả đủ các thuộc tính phân biệt; nếu Catalog chỉ có tên và một mã chung, phạm vi đánh giá dừng ở mức bản ghi danh mục thay vì mức ấn bản đã xác minh. Mối quan hệ giữa các trường logic trong Bảng 3.1 và cấu trúc 41 cột dữ liệu đầu ra được trình bày chi tiết tại Chương 4.

## 3.3 Ánh xạ thuộc tính cho RQ1

### 3.3.1 Nhận diện và xác minh quan hệ

Nhóm xây dựng từ điển alias để tạo ứng viên cột nguồn–trường đích, sau đó kiểm tra ngữ nghĩa, grain, đơn vị và giá trị mẫu bằng hợp đồng nguồn theo cách tiếp cận đối chiếu lược đồ dựa trên cả tên và ràng buộc [TL1](TAI_LIEU_THAM_KHAO.md#tl1). Mỗi mapping lưu trường đích, cột nguồn hoặc tập cột nguồn, phép biến đổi, điều kiện áp dụng, căn cứ và phiên bản.

Ví dụ thiết kế: `quantity = parseInteger(Qty)` và `productLineAmount = parseMoney(ItemSubtotal)` khi tài liệu/nguồn xác nhận subtotal là tiền sản phẩm của dòng. Nếu cần đơn giá suy ra, lấy tiền dòng chia số lượng dương. Khi tính tổng báo cáo vẫn giữ tiền dòng gốc, tránh nhân lại đơn giá đã làm tròn.

Dựa theo phân tách trường tiền của các tài liệu sàn thương mại điện tử [TL6](TAI_LIEU_THAM_KHAO.md#tl6), [TL7](TAI_LIEU_THAM_KHAO.md#tl7), hệ thống không ánh xạ `Order Amount` vào đơn giá và không đồng nhất giá bìa, giá gốc, giá bán sau giảm với tổng người mua trả. Tương tự, cột `SL` trong Catalog (tồn đầu kỳ) được tách biệt hoàn toàn với cột `SL` (số lượng bán) trên dòng đơn hàng.

### 3.3.2 Hiện trạng của luật header

Trong [fieldMapping.js](../../src/logic/fieldMapping.js), `detectFields` chuẩn hóa header bằng cách xử lý dấu, chữ hoa/thường, dấu phân cách và khoảng trắng. Các alias tường minh được giữ chỗ trước khi chạy đối chiếu tổng quát; cột đã gán không bị tái dùng bởi phép đoán trường khác. Sau đó hàm so với `FIELD_PATTERNS`, ưu tiên khớp toàn bộ, ranh giới từ rồi chuỗi con. Giá bìa và giá tham chiếu có thể chủ ý cùng đọc một cột niêm yết; không được tái dùng cột đó như số lượng hoặc giá bán.

Đây là cách ánh xạ dựa trên luật. Hàm hiện chỉ nhận header, chưa suy luận từ kiểu hoặc phân bố giá trị. Phiên bản v2 bỏ `amount` khỏi alias số lượng, thêm `units`, loại giá vốn/giá bìa khỏi giá bán và giữ riêng mã dòng đơn. Cần tiếp tục đánh giá trên header chưa dùng để xây dựng luật.

### 3.3.3 Chuẩn hóa giá trị

Bảng 3.2 tổng hợp các quy tắc chuẩn hóa đối với bảy nhóm dữ liệu trong đề cương cùng các trường hợp biên cần kiểm chứng.

| Nhóm trong đề cương | Quy tắc nghiên cứu cần chốt | Trường hợp cần kiểm tra |
| --- | --- | --- |
| Mã | Chuỗi; biết loại và phạm vi; giữ raw | Số 0 đầu, ID dài, mã giống nhau khác shop, checksum mô phỏng |
| Văn bản | Unicode NFC và khoảng trắng cho dữ liệu hiển thị; khóa tìm kiếm riêng | Không mất thông tin ấn bản trong tên hiển thị |
| Số | Quy ước dấu phân cách và đơn vị; không parse được giữ thiếu kèm lý do | `1.000`, `1,000`, `1.000,50`, rỗng, 0 và số âm |
| Thời gian | DD/MM cho nguồn Việt Nam khi hợp đồng xác nhận; ISO nội bộ | `03/04` mơ hồ, ngày không tồn tại, Excel serial, giờ/múi giờ |
| Phân loại | Từ điển trạng thái theo nguồn và phiên bản | Yêu cầu hoàn, hoàn hoàn tất, từ chối yêu cầu, xung đột trạng thái |
| Cấu trúc | Chuyển grain hoặc unpivot khi biết nghĩa dữ liệu | Bảng phân phối theo chi nhánh không tự thành doanh thu |
| Encoding | Đọc đúng và cảnh báo dữ liệu hỏng; xuất Unicode phù hợp | Chuỗi lỗi ký tự không được tự đoán thành tên sách đúng |

Chọn DD/MM là chính sách hiển thị mặc định. Với nguồn chưa xác nhận locale, ngày hai thành phần đều không quá 12 và khác nhau được giữ `AMBIGUOUS_LOCALE`, bao gồm phân cách `/`, `-`, `.`. Phiên bản v2 đã triển khai `VALID_CONFIRMED`, `AMBIGUOUS_LOCALE`, `INVALID`, `MISSING`; `canonicalDate` chỉ có khi đủ căn cứ. Cấu hình nguồn `dateLocale: DMY/MDY` xác định cách đọc, và các tổng theo tháng chỉ dùng ngày đã xác lập. Giá trị hiển thị mặc định không tự thành GT ngày đúng.

## 3.4 Định danh sản phẩm và quy tắc nghiệp vụ

### 3.4.1 Mức thực thể

Phù hợp với mô hình thư mục phân tách tác phẩm (`Work`) và ấn bản (`Edition`) của Open Library [TL5](TAI_LIEU_THAM_KHAO.md#tl5), thực nghiệm chính xác định sản phẩm bán ở mức ấn bản/biến thể khi đủ siêu dữ liệu. Các dòng có thể cùng tác phẩm nhưng khác sản phẩm chuẩn; mã nguồn được hiểu trong phạm vi cấp mã, và việc bằng nhau giữa hai shop chưa đủ để xác lập quan hệ đúng.

Nếu nguồn chứa tên “bản thường” nhưng cột biến thể ghi “Combo”, đó là xung đột bằng chứng. Quy tắc an toàn là giữ chờ để xác minh, không tự chọn cột phù hợp với mong muốn liên kết. Khi tạo dữ liệu mô phỏng, người sinh dữ liệu phải ghi rõ đáp án dự định hoặc đánh dấu trường hợp cố ý không đủ thông tin.

### 3.4.2 Crosswalk

Crosswalk liên kết mã nội bộ với mã chuẩn đã có trong danh mục, theo phạm vi nguồn. Một mã trong cùng phạm vi không được trỏ đến hai đích. Mã đích phải tồn tại; quan hệ mã không tự xóa xung đột về tập/ấn bản/biến thể.

Nguồn khai báo `sourceCodeType: INTERNAL` không được đi thẳng qua Exact chỉ vì chuỗi mã trùng một ID Catalog; Crosswalk theo nguồn có thể xác định đích khác. Nếu chưa khai báo loại mã, phiên bản tương thích dùng `CATALOG_ASSUMED`, được lưu trong cấu hình và tệp xuất. Đây là giả định cần kiểm tra bằng hợp đồng nguồn, không phải thuật toán tự nhận biết namespace từ dãy số.

Trong thực nghiệm, phải công bố Crosswalk được lấy từ cấu hình nghiệp vụ nào và có sẵn vào thời điểm nào. Không tạo Crosswalk từ toàn bộ đáp án test rồi dùng nó như tri thức đầu vào không được khai báo. So sánh có/không Crosswalk giúp tách lợi ích của bảng tham chiếu khỏi lợi ích của Fuzzy.

### 3.4.3 Combo

Quy tắc đề xuất cần bảng định mức `bundleId, componentProductId, componentQuantity` có thể kèm biến thể. Ví dụ, nếu đơn mua 2 Combo và mỗi Combo gồm sách A với số lượng 1 cùng sách B với số lượng 2, lượng thành phần tương ứng là 2 bản sách A và 4 bản sách B; đây là ví dụ minh họa nguyên tắc quy đổi định mức thành phần chứ không phản ánh định mức chưa xác nhận của các dòng Combo mô phỏng.

Biết thành phần đủ để phân tích số lượng, nhưng doanh thu theo sách còn cần luật phân bổ giá và xử lý phần làm tròn. Về mặt hạch toán, tổng giá trị phân bổ cho các sách thành phần phải bằng đúng giá trị của dòng Combo gốc và không cộng trùng cả dòng tổng lẫn dòng thành phần. Khi thiếu bảng định mức thành phần (`BOM`), hệ thống giữ nguyên dòng Combo gốc để đối soát riêng; phiên bản phần mềm hiện tại chưa triển khai cơ chế tự động phân rã Combo.

## 3.5 Đối chiếu thực thể nhiều tầng cho RQ2

### 3.5.1 Trình tự quyết định

Chế độ Catalog hiện trong [entityResolution.js](../../src/logic/entityResolution.js) xét ba tầng. Tầng 1 tìm mã phù hợp và kiểm tra ứng viên tương thích. Tầng 2 tra Crosswalk rồi kiểm tra ứng viên đích. Tầng 3 xét tên tương đồng trên các ứng viên không bị ràng buộc sách loại trừ.

[bookMatching.js](../../src/logic/bookMatching.js) kiểm tra mã dạng sách, số tập theo ngữ cảnh, năm ấn bản/tái bản, bìa, ngôn ngữ và Combo. Số thuộc tên tác phẩm được giữ riêng với năm tái bản; số La Mã chỉ được nhận theo ký hiệu viết hoa hợp lệ sau ngữ cảnh tập/quyển/phần. Đây là heuristic, chưa phải bộ suy luận đầy đủ. Thiếu thuộc tính ở một bên tạo nhu cầu đối soát Fuzzy, không tự chứng minh hai sản phẩm khác nhau.

### 3.5.2 Độ tương đồng đang triển khai

Sau khi tạo khóa tên, chương trình sắp các token, nối lại thành chuỗi và tính Levenshtein. Điểm bằng `round(100 × (1 − distance / maxLength))`, với các nhánh riêng cho chuỗi rỗng. Khi dùng trong matching, tên rỗng không được coi là bằng chứng tạo liên kết. Không tự gọi điểm này là xác suất hoặc mặc nhiên đồng nhất với mọi thư viện token-sort.

`normalizeTextForMatching` ở v2 giữ nội dung trong ngoặc, chỉ bỏ dấu câu để không làm mất thông tin ấn bản/ngôn ngữ. Ràng buộc được xét trên dữ liệu nguồn và biến thể; trường hợp một bên thiếu thông tin phân biệt không được tự chấp thuận chỉ vì điểm tên cao. Bộ kiểm thử có các cặp thiếu số tập, khác ngôn ngữ và từ tiếng Việt không phải số La Mã.

### 3.5.3 Ngưỡng và HITL

Với cấu hình mặc định Catalog, điểm ít nhất 90, hơn ứng viên thứ hai quá 5 điểm ($\text{bestScore} - \text{runnerUpScore} > 5$) và không thiếu thuộc tính phân biệt mới được tự chấp thuận Fuzzy. Từ 70 điểm trở lên nhưng chưa đủ điều kiện tự động thì chuyển sang hàng đợi duyệt với thứ tự ưu tiên gán lý do: `AMBIGUOUS_CANDIDATES` (khi biên $\Delta \le 5$), tiếp đến `INCOMPLETE_IDENTITY` (khi `bookNeedsReview` phát hiện khuyết thuộc tính), rồi `FUZZY_REVIEW`. Các trường hợp còn lại giữ chưa liên kết. Mã khớp trực tiếp xác lập liên kết tới bản ghi Catalog; không tự chứng minh mọi metadata ấn bản của Catalog đã đúng.

Người dùng duyệt ứng viên theo bằng chứng được phép xem. Accept chuyển ứng viên thành liên kết; Reject giữ dòng chưa xác lập liên kết với ứng viên đó. Không có ứng viên thì không có đề xuất để bấm duyệt. HITL hiện là quy trình xác nhận, chưa có cơ chế tự huấn luyện mô hình từ các lần duyệt.

Tỷ lệ tự động liên kết và tỷ lệ cần duyệt phản ánh tải công việc, không thay cho precision. Một cấu hình tự động hóa nhiều có thể tạo thêm sai liên kết; cần báo cả chất lượng và công duyệt.

## 3.6 Quy tắc báo cáo cho RQ3

Chỉ tiêu làm việc được đề xuất là **giá trị bán đủ điều kiện theo snapshot**, chưa trừ phí sàn/vận chuyển nếu nguồn chưa cung cấp và đặc tả chưa bao gồm. Đây là chỉ tiêu quản trị của nghiên cứu; không trình bày như doanh thu thuần kế toán hoặc tiền quyết toán người bán nhận.

Với nguồn đơn giá, tiền dòng bằng số lượng nhân giá bán đơn vị đã chọn. Với nguồn tổng dòng sau giảm giá, tiền dòng là số tiền nguồn đó. Quy tắc cần nêu khoản giảm nào đã được phản ánh để tránh trừ hai lần. Tiền tệ và cách làm tròn phải thống nhất trước khi so với GT.

Theo hợp đồng hiện đang triển khai, dòng hoàn thành với số lượng nguyên dương và giá hợp lệ được tính; hủy/hoàn đã xác định bị loại khỏi chỉ tiêu; trạng thái chưa xác nhận hoặc yêu cầu trả/hoàn giữ chờ. Phải phân biệt yêu cầu đang xử lý với hoàn hoàn tất. Hoàn một phần, yêu cầu bị từ chối và chênh trạng thái giữa nhiều snapshot cần quy tắc bổ sung; không tuyên bố phiên bản hiện tại đã bao phủ đầy đủ.

Quyết định liên kết và quyết định tính giá trị giao dịch độc lập. Một dòng chưa liên kết nhưng tiền/trạng thái hợp lệ có thể tham gia tổng theo kênh, đồng thời nằm ở phần chưa phân bổ sản phẩm chuẩn. Đổi Accept/Reject không được tự tạo hoặc làm mất tiền giao dịch. Tổng theo sản phẩm đã xác lập cộng phần chưa phân bổ phải đối soát được với tổng cùng phạm vi.

Báo cáo theo kỳ cần ngày có căn cứ; v2 giữ tiền ngày mơ hồ ở phần chưa phân bổ kỳ. Khóa dòng đầy đủ gồm hệ thống, shop, đơn và dòng đơn. Nếu khóa này lặp, giữ tất cả bản ghi với `DUPLICATE_REVIEW`, không tự chọn snapshot thắng; đây là phần tiền chờ đối soát, không phải doanh số chắc chắn mất. Khóa yếu chỉ tạo nghi trùng, chưa tự trừ tiền. Tồn kho đề xuất giữ chờ các nhóm nghi trùng và ngày chưa xác lập.

`businessReports` đã tổng hợp đầy đủ theo kênh, sản phẩm và tháng, tách phần chưa phân bổ. Xuất Excel có bảng dữ liệu tích hợp 41 cột (`Ket_Qua_Tich_Hop`) và bốn sheet báo cáo/đối soát. Cấu hình nguồn qua `sourceProfiles` hoặc metadata cột hỗ trợ shop, loại mã và quy ước ngày; chưa có giao diện nhập profile riêng. Nhãn hoàn trả bị từ chối được phân biệt với hoàn tất; các dấu `-`, `N/A`, `0` không tự được hiểu là không hoàn trả trừ khi hợp đồng nguồn xác nhận.

## 3.7 Xây dựng Ground Truth

### 3.7.1 Ba lớp nhãn

Bảng 3.3 phân tách ba lớp nhãn tham chiếu và căn cứ xác lập tương ứng cho từng câu hỏi nghiên cứu.

| Lớp | Đáp án cần xác lập | Căn cứ |
| --- | --- | --- |
| RQ1 | Mapping đúng, phép biến đổi, giá trị chuẩn, tình trạng không xác định | Hợp đồng nguồn và dữ liệu sạch đã lưu trước khi chèn lỗi |
| RQ2 | Canonical ID đúng, không có sản phẩm tương ứng trong Catalog, hoặc chưa đủ căn cứ | Danh mục đã kiểm tra, quan hệ sinh dữ liệu và duyệt chéo |
| RQ3 | Điều kiện tham gia, số tiền/số lượng đúng, nhóm trùng, phân bổ kênh/kỳ/sản phẩm và tổng mong đợi | Giao dịch sạch cùng chính sách chỉ tiêu độc lập với dự đoán |

`NO_MATCH` được hiểu tương đối với danh mục và mức định danh đã công bố. `UNDETERMINED` được giữ khi không đủ bằng chứng. Nó không bị ép thành `NO_MATCH`. Đáp án `NEEDS_CONFIRMATION` đơn lẻ không đủ cho RQ2, vì đó là quyết định vận hành của một thuật toán.

### 3.7.2 Tạo dữ liệu tổng hợp có kiểm soát

Quy trình đề xuất kế thừa nguyên tắc quản trị dữ liệu thực nghiệm có kiểm soát kèm tách tập phát triển/đánh giá từ Magellan [TL12](TAI_LIEU_THAM_KHAO.md#tl12) và FEVER [TL11](TAI_LIEU_THAM_KHAO.md#tl11), gồm: xác định danh mục ấn bản/biến thể và giao dịch sạch; tính đáp án từ thế giới sạch; tạo các biểu diễn nguồn theo hợp đồng; chèn sai lệch theo kịch bản và seed; duyệt kiểm tra; rồi khóa phiên bản. Lưu vị trí và loại sai lệch để phân tích, nhưng không đưa các cột đáp án vào file đầu vào của matcher.

Đáp án độc lập nghĩa là không lấy output của pipeline rồi đổi tên thành GT. Với tổng hợp mô phỏng, đáp án có thể đến từ trạng thái sạch trước khi chèn lỗi. Với dữ liệu vốn có, người duyệt cần kiểm tra chứng cứ nguồn. Viết một chương trình tính lại bằng cùng giả định giúp kiểm tra nhất quán nhưng chưa chứng minh giả định nghiệp vụ đúng.

Quá trình kiểm toán bộ 5 workbook chú giải kịch bản ban đầu (`Ground Truth/`) ghi nhận 149 mục mô tả lỗi, trong đó tệp tổng hợp khớp hoàn toàn với các tệp thành phần. Tuy nhiên, do các bảng chú giải này chưa bao gồm đầy đủ nhãn đáp án cấp dòng cho cả ba câu hỏi nghiên cứu (có 16 mục trỏ tới mã đơn hàng chứa nhiều dòng sản phẩm và 19 mục dùng mã định danh dạng số vượt giới hạn số nguyên an toàn 53-bit), nhóm đã khởi tạo gói dữ liệu đối soát độc lập gồm 266 dòng ở trạng thái chờ gán nhãn (`PENDING`) theo quy trình tại Phụ lục A mà không ghi đè lên các workbook gốc.

### 3.7.3 Duyệt và lưu phiên bản

Mỗi nhãn cần khóa `datasetVersion + sourceFile + sourceRow` hoặc record ID ổn định tương đương, giá trị mong đợi, người duyệt, căn cứ và trạng thái duyệt. Mã đơn có thể lặp nên không đủ làm khóa nhãn. Đổi thứ tự dòng hoặc nội dung tệp đòi hỏi kiểm tra lại ánh xạ nhãn.

Hai thành viên duyệt độc lập các trường hợp khó và một mẫu kiểm tra các ca dễ. Ghi số bất đồng trước khi thảo luận; lưu quyết định cuối và lý do. Các dòng chưa xác định vẫn ở dữ liệu vận hành, đồng thời báo riêng phạm vi nhãn dùng để tính điểm.

### 3.7.4 Chia dữ liệu và ngăn rò rỉ

Phù hợp với khuyến nghị phân tách rạch ròi tập phát triển và tập đánh giá nhằm tránh tinh chỉnh quá khớp và rò rỉ dữ liệu trong Magellan [TL12](TAI_LIEU_THAM_KHAO.md#tl12), tập phát triển và tập đánh giá được phân tách theo họ sản phẩm (bao gồm cả thực thể chưa từng xuất hiện ở tập phát triển) trước khi chỉnh alias, quy tắc và ngưỡng. Với dữ liệu sinh biến thể, phân nhóm theo họ sản phẩm hoặc nguồn gốc sinh để tránh cùng một mẫu gần trùng xuất hiện ở cả hai tập; đồng thời công bố rõ kịch bản thực thể đã thấy và chưa thấy nếu đánh giá cả hai.

Trong bài toán Catalog, matcher cần được thấy bản ghi danh mục của sản phẩm có thể liên kết khi suy luận; điều này không đồng nghĩa được thấy nhãn truy vấn–đáp án của tập test. Cần phân biệt danh mục tham chiếu hợp lệ với Crosswalk sinh từ đáp án test. Người duyệt HITL không được xem GT của tập đang đo.

## 3.8 Giao thức đánh giá

### 3.8.1 RQ1

Đối với ánh xạ, xem một dự đoán là cặp cột nguồn–trường đích hoặc một mapping nhiều cột đã được đặc tả. Tính precision/recall trên mapping có nhãn và tỷ lệ trường bắt buộc được ánh xạ đúng. Mapping sai đích vừa tạo dự đoán sai vừa bỏ sót quan hệ đúng. Các cột ngoài phạm vi được thống kê riêng; không nhận điểm chỉ vì đọc được file.

Đối với chuẩn hóa, tính tỷ lệ ô có giá trị chuẩn đúng trên số ô có nhãn xác định; tỷ lệ sửa được trên ô cần sửa; tỷ lệ sửa sai trong ô vốn đúng; và độ bao phủ nhãn. Dòng/ô không đủ căn cứ không được đưa vào mẫu số như nhãn sai hoặc nhãn đúng. Mọi tỷ lệ cần công bố mẫu số.

### 3.8.2 RQ2

Đề xuất so sánh Exact-only, Fuzzy-only, Multi-tier tự động và Multi-tier sau HITL. Giữ cùng snapshot, Catalog, chính sách định danh và tập đánh giá. Trong phép so sánh chính, các kiểm tra xung đột áp dụng nhất quán; có thể thêm phép bỏ từng thành phần để phân tích tác động của guard hoặc Crosswalk. Không gọi một phương pháp là Fuzzy-only nếu nó âm thầm sử dụng các tầng Exact/Crosswalk.

Với một truy vấn chỉ có một canonical đúng, TP là liên kết đúng ID. FP là liên kết nhầm hoặc gán ID cho truy vấn thật sự ngoài Catalog. FN là truy vấn có đích đúng trong Catalog nhưng chưa được liên kết đúng. Liên kết sai sang ID khác tạo cả FP và FN. Từ đó tính `precision = TP / (TP + FP)`, `recall = TP / (TP + FN)` và `F1 = 2 × TP / (2 × TP + FP + FN)`; mẫu số bằng 0 được báo không xác định cùng số đếm.

Truy vấn thật sự ngoài Catalog (`NO_MATCH`) được hệ thống giữ đúng ở trạng thái không liên kết được tính vào nhóm không-match đúng (TN), không cộng vào TP của precision/recall liên kết. Truy vấn chưa đủ căn cứ gán nhãn (`UNDETERMINED`) không được coi là TN. TP chỉ đếm truy vấn có đích đúng trong Catalog và được gán đúng canonical ID.

Ca `UNDETERMINED` được loại khỏi điểm có giám sát và báo độ bao phủ riêng. Báo thêm tỷ lệ trả về không-match đúng trên nhóm ngoài danh mục, số chưa liên kết, số cần duyệt, sai sau Accept/Reject và thời gian duyệt nếu thực sự đo. Không để dữ liệu gồm nhiều đơn mua cùng một sách làm che sai sót: báo cả kết quả theo dòng và theo nhóm thực thể hoặc kịch bản.

### 3.8.3 RQ3

Chốt các nhóm tổng hợp trước: kênh, sản phẩm và kỳ nếu ngày có nhãn. Với mỗi nhóm có tổng đúng G và dự đoán P, sai số tuyệt đối là `|P − G|`; sai số tương đối là `|P − G| / |G|` khi G khác 0. Khi G bằng 0, báo sai số tuyệt đối. Có thể báo MAE trên các nhóm cố định; cần tính cả nhóm bị dự đoán thừa và thiếu theo chính sách đã công bố.

Baseline báo cáo phải dùng cùng grain, tiền tệ, quy tắc chọn cột tiền và khả năng đọc số tối thiểu để so sánh có nghĩa. Sau đó bỏ hoặc thêm rõ các bước chuẩn hóa, kiểm soát trạng thái, liên kết và khử trùng đã thực hiện. Các bản ghi không tính được hoặc chưa đủ căn cứ phân bổ phải được thống kê tách biệt, không tự động gán giá trị thiếu thành 0 làm sai lệch chỉ số đánh giá.

Nếu hệ thống giữ mọi giao dịch hợp lệ, ER có thể cải thiện phân bổ theo sản phẩm mà không đổi tổng theo kênh. Vì vậy tổng không thay đổi chưa bác bỏ lợi ích ER; cần nhìn đúng chỉ tiêu chịu tác động. Ngược lại, số tiền đơn hủy/hoàn bị loại không tự bằng mức giảm sai số: chỉ chênh với tổng GT mới trả lời RQ3.

### 3.8.4 Tái lập và phân tích sai

Mỗi lần chạy lưu hash đầu vào, GT version, phiên bản code/rules, cấu hình, tập được đánh giá và môi trường. Nếu có tạo dữ liệu ngẫu nhiên, lưu seed và kiểm tra nhiều lần sinh theo kế hoạch trước. Thời gian parsing, pipeline và export cần tách riêng nếu báo hiệu năng; không dùng thời gian chờ hoặc hoạt ảnh UI làm thời gian thuật toán.

Phân tích ít nhất các nhóm mã thiếu/sai, tên gần, khác ấn bản/tập, Combo, ngoài Catalog, trạng thái mơ hồ, ngày không xác định, tiền sai định dạng và trùng giữa các snapshot. Chỉ kết luận cải thiện ở các phạm vi có dữ liệu đủ căn cứ. Quy mô nhỏ hoặc dữ liệu mô phỏng cần được nêu như giới hạn khả năng khái quát.

## 3.9 Các tham số cấu hình và điều kiện khóa giao thức thực nghiệm

Trước khi khóa phiên bản thực nghiệm, nhóm cố định bộ tham số cấu hình gồm: đơn vị sản phẩm đánh giá (`canonicalEntityId`), siêu dữ liệu phân biệt ấn bản/biến thể, định nghĩa giá trị bán đủ điều kiện theo snapshot và mốc trạng thái hạch toán, quy tắc giữ chờ trùng khóa dòng mạnh (`DUPLICATE_REVIEW`), quy ước ngày theo `dateLocale` và bảng Crosswalk có phạm vi nguồn; đồng thời ghi nhận giới hạn hiện hành đối với Combo thiếu BOM và hoàn tiền một phần.

Mọi kết quả thực nghiệm tại Chương 5 đều được gắn với mã phiên bản quy tắc và mã băm (hash) dữ liệu tương ứng để đảm bảo khả năng kiểm chứng và tái lập độc lập.
