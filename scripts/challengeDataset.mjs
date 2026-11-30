// Controlled synthetic challenge benchmark (book-challenge-v1).
// Completely disjoint from scripts/bookDataset.mjs families.
// Deterministic (no Math.random). Ground-truth answers originate BEFORE
// corruption, never from any matcher prediction.

function plain(str) {
  return String(str || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D');
}

export function makeSyntheticIsbn13(seq) {
  const body = `9786049${String(seq).padStart(5, '0')}`;
  let sum = 0;
  for (let i = 0; i < 12; i++) {
    const d = Number(body[i]);
    sum += i % 2 === 0 ? d : d * 3;
  }
  const check = (10 - (sum % 10)) % 10;
  return `${body}${check}`;
}

function acronymOf(title) {
  return plain(title)
    .split(/\s+/)
    .filter(Boolean)
    .map(w => w[0].toUpperCase())
    .join('')
    .slice(0, 6);
}

// 36 distinct book families (>= 42 chars on base titles to test high-similarity book guards)
const CHALLENGE_FAMILIES = [
  // Development families (0..11)
  'Cẩm nang thực hành phân tích dữ liệu bán lẻ hiện đại',
  'Phương pháp thiết kế hệ thống thông tin quản trị doanh nghiệp',
  'Kiến trúc đường ống dữ liệu và kiểm soát chất lượng thực tế',
  'Kỹ thuật lập trình hướng đối tượng và mẫu thiết kế phần mềm',
  'Nghệ thuật biên tập nội dung số và truyền thông đa kênh mới',
  'Cấu trúc giải thuật và tối ưu hóa tìm kiếm thực nghiệm cao',
  'Quản trị chuỗi cung ứng thông minh trong thương mại điện tử số',
  'Nguyên lý thiết kế cơ sở dữ liệu quan hệ phân tán hiện đại',
  'Phân tích hành vi người tiêu dùng trên các nền tảng bán lẻ',
  'Hành trình khám phá lịch sử phát triển khoa học máy tính trẻ',
  'Sổ tay đối soát kế toán bán hàng và kiểm toán doanh thu sạch sẽ',
  'Tiêu chuẩn quốc tế về quản lý danh mục sản phẩm và mã vạch',

  // Held-out Evaluation families (12..35)
  'Nghệ thuật kể chuyện bằng biểu đồ và dữ liệu trực quan hóa',
  'Kỹ năng trình bày báo cáo phân tích kinh doanh chuyên sâu',
  'Chiến lược định giá sản phẩm trên sàn thương mại điện tử mới nhất',
  'Thiết kế trải nghiệm người dùng cho ứng dụng quản lý kho vận',
  'Hướng dẫn xây dựng hệ thống gợi ý sản phẩm bán lẻ đa kênh',
  'Nhập môn xử lý ngôn ngữ tự nhiên tiếng Việt ứng dụng thực tế',
  'Lịch sử hình thành ngành xuất bản sách điện tử và sách giấy Việt Nam',
  'Phương pháp kiểm thử phần mềm tự động và đảm bảo chất lượng',
  'Mô hình hóa quy trình nghiệp vụ doanh nghiệp vừa và nhỏ Việt',
  'Kỹ thuật làm sạch dữ liệu bảng tính và chống trùng lặp bản ghi',
  'Tư duy hệ thống trong thiết kế kiến trúc phần mềm mô đun hóa hiện đại',
  'Kinh tế học hành vi và quyết định mua sắm trực tuyến ngày nay',
  'Quản trị rủi ro vận hành kho hàng và giao nhận chặng cuối',
  'Nền tảng toán rời rạc và lý thuyết đồ thị ứng dụng thực tiễn',
  'Phát triển ứng dụng web tương tác hiệu năng cao phía trình duyệt web',
  'Tiếp cận thực nghiệm trong đánh giá thuật toán đối chiếu thực thể',
  'Chuẩn hóa dữ liệu đa nguồn và hợp đồng giao dịch bán hàng số',
  'Cẩm nang biên mục thư viện và phân loại ấn bản sách quốc gia',
  'Giải pháp tích hợp báo cáo tài chính cho cửa hàng bán lẻ nhỏ hiện nay',
  'Thiết kế thí nghiệm khoa học dữ liệu và phân tích độ nhạy tham số',
  'Tự động hóa quy trình nhập liệu và đối soát đơn hàng sàn điện tử',
  'Tổng quan các phương pháp so khớp chuỗi và nhận dạng bản sao mờ',
  'Quản lý tồn kho đa chi nhánh và dự báo nhu cầu theo mùa vụ bán lẻ',
  'Thực hành bảo đảm chất lượng dữ liệu trong hệ thống thông tin',
];

// Outside-catalog books (completely distinct vocabularies)
const OUTSIDE_BOOKS = [
  'Bách khoa toàn thư thế giới thực vật nhiệt đới vùng Đông Nam Á',
  'Tuyển tập truyện ngắn văn học dân gian miền núi phía Bắc',
  'Giáo trình nhạc lý cơ bản và kỹ thuật hòa âm guitar cổ điển',
  'Hướng dẫn chăm sóc cây cảnh nội thất và thiết kế sân vườn nhỏ',
  'Lịch sử kiến trúc gỗ truyền thống tại khu vực miền Trung Việt Nam',
  'Sổ tay công thức nấu ăn gia đình ba miền Bắc Trung Nam đặc sắc',
  'Kỹ thuật nhiếp ảnh phong cảnh ngoài trời và xử lý ánh sáng tự nhiên',
  'Từ điển thuật ngữ y học cổ truyền và các bài thuốc thảo dược quý',
];

export function createChallengeDataset() {
  const catalogEntries = [];
  const familyRecords = new Map();
  let isbnSeq = 100;

  CHALLENGE_FAMILIES.forEach((baseTitle, famIdx) => {
    const split = famIdx < 12 ? 'development' : 'evaluation';
    const isSeries = famIdx % 3 === 0;
    const isDualBinding = famIdx % 2 === 0;
    const isLangCase = famIdx % 4 === 1;
    const isComboTrap = famIdx % 4 === 2;
    const isSiblingPair = famIdx % 6 === 5;

    const coreTitle = isSeries ? `${baseTitle} - Tập 1` : baseTitle;
    const langTag = isLangCase ? ' (Tiếng Việt)' : '';
    const primaryTitle = `${coreTitle}${langTag} (Bìa mềm)`;
    const primaryIsbn = makeSyntheticIsbn13(isbnSeq++);
    const publisher = `NXB Thách Thức ${famIdx % 4 + 1}`;
    const basePrice = 75000 + (famIdx % 8) * 5000;

    const primary = {
      id: primaryIsbn,
      title: primaryTitle,
      publisher,
      price: basePrice,
      family: famIdx,
      split,
      binding: 'Bìa mềm',
    };
    catalogEntries.push(primary);

    let hardcover = null;
    if (isDualBinding && !isLangCase) {
      const hardIsbn = makeSyntheticIsbn13(isbnSeq++);
      hardcover = {
        id: hardIsbn,
        title: `${coreTitle} (Bìa cứng)`,
        publisher,
        price: basePrice + 30000,
        family: famIdx,
        split,
        binding: 'Bìa cứng',
      };
      catalogEntries.push(hardcover);
    }

    let sibling = null;
    if (isSiblingPair) {
      const sibIsbn = makeSyntheticIsbn13(isbnSeq++);
      sibling = {
        id: sibIsbn,
        title: `${baseTitle} nâng cao${langTag} (Bìa mềm)`,
        publisher,
        price: basePrice + 15000,
        family: famIdx,
        split,
        binding: 'Bìa mềm',
      };
      catalogEntries.push(sibling);
    }

    familyRecords.set(famIdx, {
      famIdx,
      split,
      baseTitle,
      coreTitle,
      langTag,
      isSeries,
      isDualBinding,
      isLangCase,
      isComboTrap,
      isSiblingPair,
      primary,
      hardcover,
      sibling,
    });
  });

  const headers = {
    POS: ['Order ID', 'Source System', 'Shop ID', 'Order Item ID', 'Source Code Type', 'ISBN', 'Product Name', 'Variation', 'Quantity', 'Unit Price', 'Order Status', 'Sale Date', 'Publisher', 'Channel'],
    Shopee: ['Mã đơn hàng', 'Hệ thống nguồn', 'Mã shop', 'Mã dòng đơn hàng', 'Loại mã nguồn', 'SKU sản phẩm', 'Tên sản phẩm', 'Tên phân loại hàng', 'Số lượng', 'Giá ưu đãi', 'Trạng thái đơn hàng', 'Thời gian đặt hàng', 'NXB', 'Kênh bán'],
    Lazada: ['orderNumber', 'Source System', 'Shop ID', 'orderItemId', 'Source Code Type', 'sellerSku', 'itemName', 'variation', 'Qty', 'itemSubtotal', 'orderStatus', 'createTime', 'publisher', 'Platform'],
  };

  const sources = [
    { key: 'POS', fileName: 'POS_challenge.xlsx', system: 'POS', shopId: 'POS-STORE-01', codeType: 'ISBN', noisyChannels: ['POS', 'Tại quầy', 'cua hang'] },
    { key: 'Shopee', fileName: 'Shopee_challenge.xlsx', system: 'Shopee', shopId: 'SHP-MALL-01', codeType: 'INTERNAL', noisyChannels: ['Shopee', 'shopee vn', 'SHOPEE MALL'] },
    { key: 'Lazada', fileName: 'Lazada_challenge.xlsx', system: 'Lazada', shopId: 'LZD-BOOK-01', codeType: 'INTERNAL', noisyChannels: ['Lazada', 'lazada.vn', 'Lazada Mall'] },
  ];

  const rowsBySource = Object.fromEntries(sources.map(s => [s.key, []]));
  const crosswalkRows = [];
  const usedCrosswalkKeys = new Set();
  const truth = [];
  const scenarioCounts = {};

  function addCrosswalk(internalCode, standardCode, fileName) {
    const key = `${fileName}|${internalCode}`;
    if (usedCrosswalkKeys.has(key)) return;
    usedCrosswalkKeys.add(key);
    crosswalkRows.push([internalCode, standardCode, fileName]);
  }

  let seqCounter = 0;

  function pushTransaction({
    sourceObj,
    famMeta,
    entityIdForCluster,
    expectedCatalogId,
    rawCode,
    rawTitle,
    rawVariant,
    rawQty,
    rawPriceOrSubtotal,
    rawStatus,
    rawDate,
    targetBook = famMeta.primary,
    observedQtyClean,
    observedPriceClean,
    observedStatusClean,
    observedDateClean,
    latentQty = observedQtyClean,
    latentPrice = observedPriceClean,
    latentStatus = observedStatusClean,
    latentDate = observedDateClean,
    latentOrderId = null,
    mutations = [],
    injectDuplicate = false,
  }) {
    seqCounter++;
    const lineSeq = rowsBySource[sourceObj.key].length + 1;
    const cleanOrderId = latentOrderId || `CHL-${sourceObj.key}-${String(seqCounter).padStart(4, '0')}`;
    const rawOrderId = mutations.includes('order_id_whitespace') ? `  ${cleanOrderId}\u200B ` : cleanOrderId;
    const lineId = `LN-${sourceObj.key}-${String(seqCounter).padStart(4, '0')}`;
    const publisher = targetBook ? targetBook.publisher : 'NXB Ngoài Danh Mục';
    const rawChannel = sourceObj.noisyChannels[seqCounter % sourceObj.noisyChannels.length];

    const row = [
      rawOrderId,
      sourceObj.system,
      sourceObj.shopId,
      lineId,
      sourceObj.codeType,
      rawCode,
      rawTitle,
      rawVariant,
      rawQty,
      rawPriceOrSubtotal,
      rawStatus,
      rawDate,
      publisher,
      rawChannel,
    ];
    rowsBySource[sourceObj.key].push(row);

    const hasInvalidQty = typeof observedQtyClean !== 'number' || !Number.isInteger(observedQtyClean) || observedQtyClean <= 0;
    const hasInvalidPrice = typeof observedPriceClean !== 'number' || !Number.isFinite(observedPriceClean) || observedPriceClean < 0;
    const eligible = !hasInvalidQty && !hasInvalidPrice && observedStatusClean === 'Hoàn thành';
    const expectedAmount = eligible ? observedQtyClean * observedPriceClean : 0;
    // When a strong line key repeats, both snapshots enter DUPLICATE_REVIEW under the contract.
    const contractEligibleAmount = injectDuplicate ? 0 : expectedAmount;

    const record = {
      source: sourceObj.fileName,
      sourceRow: lineSeq + 1,
      orderId: cleanOrderId,
      sourceOrderLineId: lineId,
      split: famMeta.split,
      entityId: entityIdForCluster,
      familyCluster: `family:${famMeta.famIdx ?? entityIdForCluster}`,
      expectedCatalogId,
      mutations: [...mutations],
      expectedEligibleRevenue: contractEligibleAmount,
      expectedUniqueRevenue: expectedAmount,
      latent: {
        orderId: cleanOrderId,
        code: targetBook ? targetBook.id : null,
        title: targetBook ? targetBook.title : rawTitle,
        quantity: latentQty,
        price: latentPrice,
        status: latentStatus,
        date: latentDate,
        channel: sourceObj.system,
      },
      duplicateOf: null,
    };
    truth.push(record);

    if (injectDuplicate) {
      const dupLineSeq = rowsBySource[sourceObj.key].length + 1;
      rowsBySource[sourceObj.key].push([...row]);
      truth.push({
        ...record,
        sourceRow: dupLineSeq + 1,
        mutations: [...mutations, 'duplicate_import'],
        expectedEligibleRevenue: 0,
        expectedUniqueRevenue: 0,
        duplicateOf: record.sourceRow,
      });
    }
  }

  // Generate controlled queries for all 36 families
  for (const famMeta of familyRecords.values()) {
    const { famIdx, primary, hardcover, sibling } = famMeta;
    const baseDate = `2026-08-${String(1 + (famIdx % 25)).padStart(2, '0')}`;
    const qty = 1 + (famIdx % 3);
    const salePrice = primary.price;

    // 1. POS Exact clean or formatted ISBN + optional order_id_whitespace + optional duplicate_import
    const hasWhitespaceId = famIdx % 3 === 1;
    pushTransaction({
      sourceObj: sources[0],
      famMeta,
      entityIdForCluster: primary.id,
      expectedCatalogId: primary.id,
      rawCode: famIdx % 2 === 0 ? primary.id : `${primary.id.slice(0, 3)}-${primary.id.slice(3, 6)}-${primary.id.slice(6)}`,
      rawTitle: primary.title,
      rawVariant: primary.binding,
      rawQty: qty,
      rawPriceOrSubtotal: famIdx % 2 === 0 ? salePrice : `${salePrice.toLocaleString('vi-VN')} đ`,
      rawStatus: famIdx % 2 === 0 ? 'Hoàn thành' : 'Đã giao',
      rawDate: famIdx % 2 === 0 ? baseDate : baseDate.split('-').reverse().join('/'),
      targetBook: primary,
      observedQtyClean: qty,
      observedPriceClean: salePrice,
      observedStatusClean: 'Hoàn thành',
      observedDateClean: baseDate,
      mutations: [
        ...(famIdx % 2 === 0 ? ['exact_clean'] : ['exact_formatted_id', 'price_vn_format', 'date_slash_dmy', 'status_alias']),
        ...(hasWhitespaceId ? ['order_id_whitespace'] : []),
      ],
      injectDuplicate: famIdx % 9 === 0,
    });

    // 2. Shopee Crosswalk with shortened commercial title (Fuzzy alone CANNOT match)
    const shopeeSku = `SHP-SKU-${String(famIdx + 1).padStart(3, '0')}`;
    addCrosswalk(shopeeSku, primary.id, sources[1].fileName);
    const isCancelled = famIdx % 5 === 0;
    pushTransaction({
      sourceObj: sources[1],
      famMeta,
      entityIdForCluster: primary.id,
      expectedCatalogId: primary.id,
      rawCode: shopeeSku,
      rawTitle: `FLASH SALE DOC QUYEN - ${acronymOf(primary.title)} [Qua tang kem] (${primary.binding})`,
      rawVariant: primary.binding,
      rawQty: 2,
      rawPriceOrSubtotal: salePrice,
      rawStatus: isCancelled ? 'Đã hủy' : 'Hoàn thành',
      rawDate: `${baseDate.split('-').reverse().join('-')} 14:25:00`,
      targetBook: primary,
      observedQtyClean: 2,
      observedPriceClean: salePrice,
      observedStatusClean: isCancelled ? 'Đã hủy' : 'Hoàn thành',
      observedDateClean: baseDate,
      mutations: ['crosswalk_short_title', 'date_with_time', ...(isCancelled ? ['cancelled_order'] : [])],
    });

    // 3. Lazada Crosswalk (plus source-scoped code collision where Shopee uses the same code for hardcover!)
    const lazSku = `COMMON-LOC-${String((famIdx % 6) + 1).padStart(2, '0')}-${Math.floor(famIdx / 6)}`;
    addCrosswalk(lazSku, primary.id, sources[2].fileName);
    if (famIdx % 6 === 0 && hardcover) {
      addCrosswalk(lazSku, hardcover.id, sources[1].fileName);
      pushTransaction({
        sourceObj: sources[1],
        famMeta,
        entityIdForCluster: hardcover.id,
        expectedCatalogId: hardcover.id,
        rawCode: lazSku,
        rawTitle: `UU DAI SAN SACH - ${acronymOf(hardcover.title)} (Bia cung)`,
        rawVariant: 'Bìa cứng',
        rawQty: 1,
        rawPriceOrSubtotal: hardcover.price,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: hardcover,
        observedQtyClean: 1,
        observedPriceClean: hardcover.price,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['crosswalk_source_scoped'],
      });
    }
    const lazPrice = famIdx % 7 === 0 ? salePrice * 3 : salePrice;
    const isPendingRefund = famIdx % 6 === 0;
    pushTransaction({
      sourceObj: sources[2],
      famMeta,
      entityIdForCluster: primary.id,
      expectedCatalogId: primary.id,
      rawCode: lazSku,
      rawTitle: `SACH MOI DEAL HOT - ${acronymOf(primary.title)} (${primary.binding})`,
      rawVariant: primary.binding,
      rawQty: 1,
      rawPriceOrSubtotal: lazPrice,
      rawStatus: isPendingRefund ? 'Trả hàng/Hoàn tiền' : 'Hoàn thành',
      rawDate: `ngày ${Number(baseDate.slice(8))} tháng ${Number(baseDate.slice(5, 7))} năm ${baseDate.slice(0, 4)}`,
      targetBook: primary,
      observedQtyClean: 1,
      observedPriceClean: lazPrice,
      observedStatusClean: isPendingRefund ? 'Chờ đối soát trả hàng/hoàn tiền' : 'Hoàn thành',
      observedDateClean: baseDate,
      mutations: ['crosswalk_short_title', 'date_vietnamese_text', ...(famIdx % 7 === 0 ? ['price_outlier'] : []), ...(isPendingRefund ? ['refund_pending'] : [])],
    });

    // 4. Fuzzy noisy title without code (no accents + reordered title words, keeping - Tập 1 & binding)
    const baseWords = plain(famMeta.baseTitle).split(/\s+/);
    const reorderedBase = baseWords.length >= 6
      ? [...baseWords.slice(3), ...baseWords.slice(0, 3)].join(' ')
      : baseWords.reverse().join(' ');
    const noisyTitle = `${reorderedBase.toUpperCase()}${famMeta.isSeries ? ' - TAP 1' : ''}${famMeta.isLangCase ? ' (TIENG VIET)' : ''} (${primary.binding})`;
    pushTransaction({
      sourceObj: sources[0],
      famMeta,
      entityIdForCluster: primary.id,
      expectedCatalogId: primary.id,
      rawCode: '',
      rawTitle: noisyTitle,
      rawVariant: primary.binding,
      rawQty: 1,
      rawPriceOrSubtotal: salePrice,
      rawStatus: 'Hoàn thành',
      rawDate: baseDate,
      targetBook: primary,
      observedQtyClean: 1,
      observedPriceClean: salePrice,
      observedStatusClean: 'Hoàn thành',
      observedDateClean: baseDate,
      mutations: ['fuzzy_noisy_title', 'missing_code'],
    });

    // 5. Hard negative: wrong volume (Tập 2 vs Catalog Tập 1) -> NO_MATCH
    if (famMeta.isSeries) {
      pushTransaction({
        sourceObj: sources[1],
        famMeta,
        entityIdForCluster: `HN-VOL-${famIdx}`,
        expectedCatalogId: null,
        rawCode: '',
        rawTitle: `${famMeta.baseTitle} - Tập 2${famMeta.langTag} (Bìa mềm)`,
        rawVariant: 'Bìa mềm',
        rawQty: 1,
        rawPriceOrSubtotal: salePrice,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: null,
        observedQtyClean: 1,
        observedPriceClean: salePrice,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['hard_negative_volume'],
      });
    }

    // 6. Hard negative: wrong binding (Bìa cứng vs single-binding Catalog Bìa mềm) -> NO_MATCH
    if (!famMeta.isDualBinding) {
      pushTransaction({
        sourceObj: sources[2],
        famMeta,
        entityIdForCluster: `HN-BIND-${famIdx}`,
        expectedCatalogId: null,
        rawCode: '',
        rawTitle: `${famMeta.coreTitle}${famMeta.langTag} (Bìa cứng)`,
        rawVariant: 'Bìa cứng',
        rawQty: 2,
        rawPriceOrSubtotal: (salePrice + 25000) * 2,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: null,
        observedQtyClean: 2,
        observedPriceClean: salePrice + 25000,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['hard_negative_binding'],
      });
    }

    // 7. Hard negative: wrong language (Tiếng Anh vs Catalog Tiếng Việt) -> NO_MATCH
    if (famMeta.isLangCase) {
      pushTransaction({
        sourceObj: sources[0],
        famMeta,
        entityIdForCluster: `HN-LANG-${famIdx}`,
        expectedCatalogId: null,
        rawCode: '',
        rawTitle: `${famMeta.coreTitle} (Tiếng Anh) (Bìa mềm)`,
        rawVariant: 'Bìa mềm',
        rawQty: 1,
        rawPriceOrSubtotal: salePrice + 40000,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: null,
        observedQtyClean: 1,
        observedPriceClean: salePrice + 40000,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['hard_negative_language'],
      });
    }

    // 8. Hard negative: Combo vs single book in Catalog -> NO_MATCH
    if (famMeta.isComboTrap) {
      pushTransaction({
        sourceObj: sources[1],
        famMeta,
        entityIdForCluster: `HN-COMBO-${famIdx}`,
        expectedCatalogId: null,
        rawCode: '',
        rawTitle: `Combo ${famMeta.coreTitle}${famMeta.langTag} (Bìa mềm)`,
        rawVariant: 'Combo',
        rawQty: 1,
        rawPriceOrSubtotal: salePrice * 2,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: null,
        observedQtyClean: 1,
        observedPriceClean: salePrice * 2,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['hard_negative_combo'],
      });
    }

    // 9. Missing binding metadata on single-binding Catalog -> triggers bookNeedsReview
    if (!famMeta.isDualBinding && famIdx % 3 === 1) {
      pushTransaction({
        sourceObj: sources[1],
        famMeta,
        entityIdForCluster: primary.id,
        expectedCatalogId: primary.id,
        rawCode: '',
        rawTitle: `${plain(famMeta.coreTitle)}${famMeta.isLangCase ? ' (Tieng Viet)' : ''}`,
        rawVariant: '',
        rawQty: 1,
        rawPriceOrSubtotal: salePrice,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: primary,
        observedQtyClean: 1,
        observedPriceClean: salePrice,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['binding_omitted'],
      });
    }

    // 10. Ambiguous sibling close to both primary and sibling ("nâng cao" -> replaced word) -> tests margin <= 5
    if (sibling) {
      pushTransaction({
        sourceObj: sources[0],
        famMeta,
        entityIdForCluster: sibling.id,
        expectedCatalogId: sibling.id,
        rawCode: '',
        rawTitle: `${famMeta.baseTitle} cap nhat${famMeta.langTag} (Bìa mềm)`,
        rawVariant: 'Bìa mềm',
        rawQty: 1,
        rawPriceOrSubtotal: sibling.price,
        rawStatus: 'Hoàn thành',
        rawDate: baseDate,
        targetBook: sibling,
        observedQtyClean: 1,
        observedPriceClean: sibling.price,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: baseDate,
        mutations: ['ambiguous_sibling_margin'],
      });
    }

    // 11. RQ1/RQ3 data quality edge cases (invalid date, fractional qty, missing price, zero price)
    if (famIdx % 4 === 3) {
      const anomMode = Math.floor(famIdx / 4) % 4;
      const anomMutation = ['invalid_date', 'fractional_quantity', 'missing_price', 'zero_price'][anomMode];
      pushTransaction({
        sourceObj: sources[2],
        famMeta,
        entityIdForCluster: primary.id,
        expectedCatalogId: primary.id,
        rawCode: primary.id,
        rawTitle: primary.title,
        rawVariant: primary.binding,
        rawQty: anomMode === 1 ? '1.5' : 1,
        rawPriceOrSubtotal: anomMode === 2 ? '' : anomMode === 3 ? 0 : salePrice,
        rawStatus: 'Hoàn thành',
        rawDate: anomMode === 0 ? '31/02/2026' : baseDate,
        targetBook: primary,
        observedQtyClean: anomMode === 1 ? null : 1,
        observedPriceClean: anomMode === 2 ? null : anomMode === 3 ? 0 : salePrice,
        observedStatusClean: 'Hoàn thành',
        observedDateClean: anomMode === 0 ? null : baseDate,
        latentQty: 1,
        latentPrice: salePrice,
        latentStatus: 'Hoàn thành',
        latentDate: baseDate,
        mutations: ['rq3_anomaly', anomMutation],
      });
    }
  }

  // Outside-catalog books (2 dev, 6 eval -> NO_MATCH)
  OUTSIDE_BOOKS.forEach((outsideTitle, idx) => {
    const split = idx < 2 ? 'development' : 'evaluation';
    const srcObj = sources[idx % 3];
    const famMeta = { famIdx: `OUT-${idx}`, split, primary: null };
    pushTransaction({
      sourceObj: srcObj,
      famMeta,
      entityIdForCluster: `OUTSIDE-${idx}`,
      expectedCatalogId: null,
      rawCode: idx % 2 === 0 ? '' : `OUT-EXT-${idx}`,
      rawTitle: `${outsideTitle} (Bìa mềm)`,
      rawVariant: 'Bìa mềm',
      rawQty: 1,
      rawPriceOrSubtotal: 95000,
      rawStatus: 'Hoàn thành',
      rawDate: `2026-08-${String(10 + idx).padStart(2, '0')}`,
      targetBook: null,
      observedQtyClean: 1,
      observedPriceClean: 95000,
      observedStatusClean: 'Hoàn thành',
      observedDateClean: `2026-08-${String(10 + idx).padStart(2, '0')}`,
      mutations: ['outside_catalog'],
    });
  });

  truth.forEach(t => t.mutations.forEach(m => { scenarioCounts[m] = (scenarioCounts[m] || 0) + 1; }));

  const tables = [
    {
      fileName: 'Catalog_challenge.xlsx',
      headers: ['ISBN-13', 'Tên sản phẩm', 'Nhà xuất bản', 'Giá chuẩn'],
      rows: catalogEntries.map(c => [c.id, c.title, c.publisher, c.price]),
    },
    ...sources.map(s => ({
      fileName: s.fileName,
      headers: headers[s.key],
      rows: rowsBySource[s.key],
    })),
    {
      fileName: 'Crosswalk_challenge.xlsx',
      headers: ['internal_code', 'standard_code', 'source'],
      rows: crosswalkRows,
    },
  ];

  return {
    tables,
    catalogEntries,
    truth,
    manifest: {
      version: 'book-challenge-v1',
      synthetic: true,
      seed: 'deterministic-challenge-v1',
      reviewStatus: 'KNOWN_BY_CONSTRUCTION',
      currency: 'VND',
      catalogCount: catalogEntries.length,
      rowCount: truth.length,
      devCount: truth.filter(r => r.split === 'development').length,
      evalCount: truth.filter(r => r.split === 'evaluation').length,
      scenarios: scenarioCounts,
    },
  };
}
