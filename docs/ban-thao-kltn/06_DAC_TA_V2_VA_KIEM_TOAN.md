# Đặc tả v2 và kết quả kiểm toán dữ liệu

Cập nhật ngày 26/10/2026. Phiên bản quy tắc: `sales-contract-v2-2026-10-26`. Tài liệu ghi các lựa chọn bảo thủ đã triển khai, bằng chứng kiểm tra và phần còn cần dữ liệu/chấp thuận nghiệp vụ. Không xem các lựa chọn này là xác nhận của GVHD.

## 1 Các quyết định áp dụng

Đơn vị liên kết hiện tại là **bản ghi sản phẩm trong Catalog**, có một `canonicalEntityId`. Mã này giữ ổn định khi thay thứ tự các dòng có mã chuẩn; nó chưa phải bằng chứng rằng ấn bản, tác phẩm và biến thể đã được xác minh độc lập. Không tự chia ba cấp Work–Edition–Variant khi master thiếu metadata. Catalog không có mã chỉ có khóa bản ghi suy ra từ nội dung, không được coi là định danh toàn cục bền vững qua mọi phiên bản.

Giá trị bán dùng trong hệ thống là tiền sản phẩm đủ điều kiện theo snapshot, chưa phải doanh thu thuần kế toán hoặc tiền sàn quyết toán. Dòng hoàn thành, giá hợp lệ, số lượng nguyên dương an toàn mới tham gia. Giá bìa, giá vốn và tổng thanh toán đơn không thay cho giá bán đơn vị. Tổng dòng sau giảm giá được giữ nguyên để đối soát, kể cả khi số lượng không đủ điều kiện tính báo cáo; không nhân lại đơn giá suy ra đã làm tròn.

Trạng thái hoàn tiền hoàn tất, đang yêu cầu và yêu cầu bị từ chối được phân biệt. Dấu `-`, `N/A`, `0` chưa mặc nhiên là không hoàn trả. Nguồn muốn dùng những dấu này cần khai báo `noReturnMarkers` đã được xác nhận. Hoàn một phần và thiếu số tiền hoàn vẫn giữ chờ; chưa tự tính doanh thu thuần hoặc hoàn nhập kho.

Ngày không mơ hồ có thể được xác lập từ cấu trúc hợp lệ. Ngày dạng số mà hai thành phần đều không quá 12 và khác nhau giữ mơ hồ nếu chưa có locale nguồn, kể cả dấu `/`, `-`, `.`. Mặc định DD/MM chỉ phục vụ hiển thị và truy vết. Chỉ `canonicalDate` có trạng thái `VALID_CONFIRMED` tham gia tổng theo tháng. Một date locale do người dùng khai báo là căn cứ vận hành của nguồn, không tự là GT được duyệt độc lập.

Combo chưa có bảng thành phần và quy tắc phân bổ tiền vẫn giữ riêng. Tồn kho là đề xuất từ tồn đầu kỳ mà người dùng xác nhận chưa trừ các đơn tải lên; không tự cộng hàng trả hoặc suy đoán các lần nhập/xuất khác.

## 2 Mapping và matching đã sửa

Mapping giữ chỗ alias tường minh trước khi chạy luật tổng quát; không dùng `amount` như số lượng, không dùng giá vốn/giá bìa như giá bán. Có `Units` và các cột phạm vi hệ thống/shop/dòng đơn. Dữ liệu hiển thị/raw giữ nguyên; việc nhận diện cột vẫn dựa vào header, chưa phải suy luận ngữ nghĩa tự động bằng AI hoặc profiling giá trị.

Matching giữ nội dung trong ngoặc. Các số được xét theo vai trò tập, năm ấn bản và số thuộc tên; ký hiệu La Mã cần hình thức hợp lệ, tránh hiểu các từ như “đi”, “vì” là số. Các quy tắc này vẫn là heuristic, cần ca đối chứng và không bao phủ mọi cách ghi sách. Một bên thiếu thông tin phân biệt không tự là xung đột, nhưng không được chấp thuận Fuzzy tự động chỉ vì tên gần giống. HITL hiển thị lý do thiếu metadata.

Mã khớp trực tiếp liên kết tới bản ghi master; với master hiện có, không gọi đó là độ chính xác biến thể. Những mã mô phỏng vẫn được giữ theo yêu cầu, cảnh báo checksum không tự loại dữ liệu.

## 3 Snapshot và đối soát trùng

Khóa mạnh gồm `sourceSystem + shopId + orderId + sourceOrderLineId`. Nếu khóa này lặp, tất cả bản ghi được giữ và đưa `DUPLICATE_REVIEW`; không tự chọn lần xuất cuối hoặc xóa bản ghi. Tiền chờ được báo riêng. Đây là chính sách bảo thủ khi chưa đủ mốc cập nhật/ưu tiên nguồn, không phải hoàn tất khử trùng hay xác nhận mọi lần lặp đều là bản sao lỗi.

Khi thiếu shop hoặc mã dòng, tổ hợp yếu chỉ phát hiện `POSSIBLE_DUPLICATE`: có thể là nhiều dòng hợp lệ hoặc file xuất chồng lấn. Tiền chưa tự trừ; tồn kho giữ chờ để tránh giảm hai lần. Hai shop cùng sàn và hai mã dòng khác nhau trong cùng đơn không bị tự gộp.

Nếu nguồn không có cột shop, có thể khai báo profile theo tên file khi gọi pipeline:

```js
runPipeline(orderFiles, catalog, {
  sourceProfiles: {
    'orders.xlsx': {
      sourceSystem: 'Shopee',
      shopId: 'SHOP-A',
      sourceCodeType: 'INTERNAL', // Mã shop cần Crosswalk, không coi bằng mã Catalog chỉ vì cùng chuỗi.
      dateLocale: 'DMY',
      noReturnMarkers: ['-'], // Chỉ thêm khi nguồn đã xác nhận ý nghĩa này.
    },
  },
});
```

Đây là cấu hình kỹ thuật; chưa thêm giao diện profile riêng. Cột nguồn cũng có thể cung cấp `Shop ID`, `Source System`, `Order Item ID`, `Source Code Type`. Loại mã hỗ trợ `INTERNAL`, `CATALOG`, `ISBN`; nếu chưa khai báo, chế độ cũ dùng giả định `CATALOG_ASSUMED`, được lưu rõ trong đầu ra và cấu hình. Mã INTERNAL không được khớp trực tiếp với mã Catalog chỉ vì cùng chuỗi; có thể dùng Crosswalk theo nguồn hoặc bằng chứng Fuzzy phù hợp. Không khai báo giả một shop chỉ để có khóa mạnh. Nếu cấu hình shop hoặc loại mã mâu thuẫn cột nguồn, pipeline dừng yêu cầu sửa.

## 4 Đầu ra và báo cáo

CSV/Excel dữ liệu dòng hiện có 41 cột, bổ sung ID bản ghi Catalog, ngày có căn cứ, tình trạng ngày, hệ thống nguồn, shop, mã dòng, trạng thái đối soát trùng và loại mã. Các cột cũ được giữ thứ tự để không làm đổi vai trò tiền/metadata.

Excel có năm sheet: `Ket_Qua_Tich_Hop`, `Bao_Cao_Kenh`, `Bao_Cao_San_Pham`, `Bao_Cao_Thang`, `Doi_Soat_Bao_Cao`. Báo cáo sản phẩm đầy đủ, không giới hạn ở Top 8 trên biểu đồ. Phần chưa liên kết và chưa phân bổ tháng được thể hiện riêng; hai phần này đã nằm trong tổng, không cộng thêm lần nữa. Duyệt Accept/Reject chỉ đổi phân bổ sản phẩm, không tạo hoặc làm mất tiền giao dịch.

## 5 Kiểm toán Ground Truth Huy cung cấp

Đọc cả năm workbook GT và kiểm tra file tổng hợp với các file riêng. Có **149 chú giải kịch bản**; nội dung tổng hợp khớp theo kênh, mã đơn và mã kịch bản, kể cả số lần xuất hiện. Đây là công sức mô tả tình huống lỗi của nhóm, được giữ nguyên.

| Trạng thái đối chiếu chú giải | Số mục | Ý nghĩa |
| --- | ---: | --- |
| Tìm được một dòng theo mã đơn | 114 | Chỉ xác định vị trí ứng viên; chưa chứng minh canonical ID hoặc giá trị đúng |
| Một mã đơn có nhiều dòng | 16 | Cần người tạo dữ liệu xác định lỗi áp dụng dòng nào; không gọi mọi lần lặp đơn là trùng giao dịch |
| ID số vượt giới hạn số nguyên an toàn | 19 | Không tự phục hồi chuỗi chính xác từ giá trị số; các dòng gợi ý chỉ để người duyệt kiểm tra |

Không tự coi dòng không có chú giải là dòng sạch. Các workbook chưa chứa đủ đáp án từng trường, canonical ID, số tiền đúng và thông tin duyệt để chấm cả ba RQ. Đã tạo bản nhập đối soát **266 dòng** trong `outputs/research-2026-10-26/ground_truth_audit.json`, gồm dữ liệu nguồn cần đọc, chú giải liên quan, hash và trường đáp án để trống `PENDING`. Không thay thế hay ghi đè workbook hoặc JSON nhãn cũ.

Có **11 chú giải `no_catalog_match`** mà ít nhất một dòng nguồn ứng viên vẫn có mã Seller SKU trong master. Cần hỏi lại người tạo dữ liệu đang nói đến mã shop, mã sàn hay biến thể, không sửa thuật toán để làm “không khớp” theo tên kịch bản. Có **17 chú giải `duplicate`** trỏ tới các dòng khác sản phẩm hoặc biến thể trong cùng đơn; đó có thể là dòng bán hợp lệ. Các quan sát này được lưu riêng, không tự đổi nhãn và không dùng gợi ý từ ID số không an toàn làm phép ghép đã xác nhận.

Điểm cần Huy/Quốc xác nhận là đáp án sạch trước khi chèn lỗi, quan hệ ấn bản/biến thể, 19 ID dài dạng số, các đơn nhiều dòng, ngày mơ hồ và trạng thái trả/hoàn. Chỉ sau khi duyệt mới chuyển nhãn sang `APPROVED`; không phê duyệt từ output pipeline.

## 6 Kiểm tra lại năm file nguồn Huy

Lần chạy dùng master 57 dòng và 266 dòng giao dịch, không thay đổi nguồn. Kết quả vận hành: 255 dòng liên kết theo mã, 11 dòng Combo chưa liên kết, 0 ứng viên HITL. Giá trị bán đủ điều kiện vẫn **26.644.760 đồng**. Các con số này là đối soát hợp đồng xử lý, chưa phải precision trên GT được duyệt.

Tổng có thể phân bổ tháng 07/2025 là 23.529.564 đồng; 3.115.196 đồng chưa phân bổ kỳ do ngày chưa đủ căn cứ. Trong 266 dòng có 238 ngày đủ căn cứ, 17 ngày mơ hồ và 11 ngày không hợp lệ. Phần chưa phân bổ sản phẩm là 1.281.700 đồng. Đã kiểm tra tổng sản phẩm cộng phần chưa phân bổ và tổng tháng cộng phần chưa phân bổ đều bằng tổng đủ điều kiện.

Tồn kho đề xuất giảm **271 đơn vị**, có 72 dòng chờ đối soát, không có tồn âm. Mức giảm khác lần cũ 299 vì phiên bản mới giữ chờ cả ngày mơ hồ, cùng các trường hợp đã giữ chờ trước đó. Không gọi 271 là số tồn thực đã được kiểm kê. Xuất Excel được round-trip trong bộ nhớ: 266 dòng, 41 cột, đủ năm sheet và giữ chuỗi mã đơn.

Chi tiết lần chạy ở `outputs/research-2026-10-26/huy_pipeline_verification.json`.

## 7 Bộ đánh giá và cách chạy lại

`researchEvaluation.js` kiểm tra record ID duy nhất, nhãn đã duyệt/biết trước khi sinh, trạng thái dự đoán và sự hiện diện dự đoán cho nhãn được chấm. Wrong-link trong Catalog tạo FP và FN; no-match đúng là TN; ứng viên pending không được tính là TP. Nhãn chưa duyệt hoặc không xác định không bị biến thành đáp án đúng/sai. Chỉ số không có mẫu số được để `null`, không ghi thành 0% hoặc 100%.

Các lệnh:

```text
npm run audit:gt
npm run evaluate:research
node scripts/verifyHuyPipeline.mjs
npm test
npm run lint
npm run build
```

`evaluate:research` chạy ba baseline độc lập trên tập pilot tổng hợp có đáp án từ trước khi chèn lỗi. Nó chưa tự chấm GT Huy đang chờ duyệt, chưa mô phỏng người dùng nhìn đáp án để duyệt HITL, và không khẳng định thắng mọi baseline. Xem chương 5 pilot cho kết quả và giới hạn.

## 8 Phản biện và việc còn cần xác nhận

Đã chọn model Argon 4 từ danh sách CLI. Lượt High đọc toàn bộ bị timeout, không dùng trạng thái SUCCESS kèm response rỗng làm bằng chứng phê duyệt. Lượt Argon 4 Medium trên code được cung cấp trả nhận xét; các ca về kiểu số lượng, trạng thái dự đoán thiếu, khóa yếu, ký hiệu La Mã và ngày dùng dấu khác đã được đối chiếu và bổ sung kiểm thử. Agent không chạy test thay nhóm.

Phần còn lại cần dữ liệu/quyết định nghiệp vụ: GT được duyệt, metadata ấn bản/biến thể, bảng thành phần Combo, hoàn một phần, chính sách chọn snapshot và phạm vi kho. Các thiếu hụt này được bộc lộ thay vì tự điền đáp án. Chưa có bản Word dàn trang hay kết quả người dùng thực.

## 9 Xác minh cuối lượt triển khai

Ngày 26/10/2026: 16 file kiểm thử, **233/233 test đạt**; lint không có lỗi, còn 9 cảnh báo; production build thành công, còn cảnh báo kích thước bundle. Đã chạy lại kiểm toán GT, pilot ba RQ và đối soát năm file Huy. Hash của cả 10 workbook nguồn/GT khớp snapshot trước khi kiểm toán. `git diff --check` không báo lỗi khoảng trắng.

Các kiểm tra này bao gồm logic HITL, báo cáo, tồn kho và đọc lại Excel xuất trong bộ nhớ. Chưa kiểm tra tương tác và bố cục bằng trình duyệt thật trong lượt này; không suy từ test/build thành kết luận đã kiểm thử UI toàn diện. Chưa commit hoặc push các thay đổi.

## 10 Nâng giới hạn upload lên 10 tệp

Đã nâng giới hạn từ 4 lên 10 tệp đơn hàng; Catalog và Crosswalk được nạp riêng. Một kênh có thể có nhiều tệp. Danh sách tệp có vùng cuộn, hỗ trợ focus bàn phím và thu gọn tên dài để giữ chỗ cho số dòng/nút xóa.

Kiểm thử React/JSDOM đã xác minh: nạp cả lô hoặc bổ sung nhiều lô, báo rõ file thứ 11 không được nạp, xóa rồi nạp thay thế, giữ thứ tự chọn Master Source, và nạp Catalog/Crosswalk khi đã đủ 10 file. Ca 10 nguồn có 20 dòng gồm hoàn thành/hủy được xử lý qua UI và hai nút xuất: CSV/Excel giữ mã đơn dài, đủ 41 cột và đúng tổng 2.000.000 đồng; năm sheet Excel được đọc lại và đối soát.

Ca dùng dữ liệu Huy chia bốn workbook đơn hàng thành mười workbook trong bộ nhớ, giữ nguyên giá trị nguồn: 266 dòng, 255 liên kết, 11 chưa liên kết, tổng đủ điều kiện 26.644.760 đồng; phần chưa phân bổ sản phẩm/kỳ không đổi, tồn kho đề xuất giảm 271 đơn vị. File Excel từ nút xuất có đủ 266 dòng thuộc mười nguồn, giữ mã đơn và tổng cả ba chiều báo cáo.

Lượt kiểm tra sau thay đổi: **236/236 test đạt** trong 16 file, gồm 28 test tương tác UI; lint không có lỗi, còn 9 cảnh báo; build thành công, còn cảnh báo bundle lớn. Công cụ Windows đã dừng do không xác định được URL trình duyệt, nên lượt này chưa xác minh trực quan bố cục/scroll trên trình duyệt thật. Các kết quả UI trên là kiểm thử tự động React/JSDOM, không phải ảnh chụp hoặc click trình duyệt. Giới hạn 10 file là giới hạn vận hành bản thử nghiệm, chưa phải cam kết hiệu năng cho mọi dung lượng/số dòng.
