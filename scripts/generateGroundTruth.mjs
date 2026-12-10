import fs from 'node:fs';
import path from 'node:path';
import XLSX from 'xlsx';
import { createServer } from 'vite';

const SAMPLE_DIR = 'sample-data';
const GT_DIR = 'Ground Truth';

const FILES_CFG = [
  { fileName: 'Danh_Muc_Sach_Chuan.xlsx', channel: null },
  { fileName: 'Hoa_Don_Cua_Hang.xlsx', channel: 'POS', gtFile: 'Ground_Truth_POS.xlsx' },
  { fileName: 'Don_Hang_Shopee.xlsx', channel: 'Shopee', gtFile: 'Ground_Truth_Shopee.xlsx' },
  { fileName: 'Don_Hang_Lazada.xlsx', channel: 'Lazada', gtFile: 'Ground_Truth_Lazada.xlsx' },
  { fileName: 'Don_Hang_TikTok_Shop.xlsx', channel: 'TikTok Shop', gtFile: 'Ground_Truth_TikTok.xlsx' },
];

function readExcel(fileName) {
  const buf = fs.readFileSync(path.join(SAMPLE_DIR, fileName));
  const wb = XLSX.read(buf, { type: 'buffer', cellDates: true });
  const sheet = wb.Sheets[wb.SheetNames[0]];
  const rows = XLSX.utils.sheet_to_json(sheet, { header: 1, defval: '', raw: true });
  return { fileName, headers: rows[0], dataRows: rows.slice(1) };
}

function makeSheet(aoa, { textCols = [] } = {}) {
  const sheet = XLSX.utils.aoa_to_sheet(aoa);
  // Ensure long numeric-looking IDs are stored as text strings without scientific notation / precision loss
  for (let r = 1; r < aoa.length; r++) {
    for (const c of textCols) {
      const val = aoa[r]?.[c];
      if (val !== undefined && val !== null && val !== '') {
        const addr = XLSX.utils.encode_cell({ r, c });
        sheet[addr] = { t: 's', v: String(val) };
      }
    }
  }
  sheet['!cols'] = (aoa[0] || []).map((header, i) => ({
    wch: Math.min(60, Math.max(14, String(header ?? '').length + 2,
      ...aoa.slice(1, 80).map(row => Math.min(60, String(row[i] ?? '').length + 2)))),
  }));
  if (aoa.length > 1 && (aoa[0] || []).length > 0) {
    sheet['!autofilter'] = { ref: XLSX.utils.encode_range({ r: 0, c: 0 }, { r: aoa.length - 1, c: aoa[0].length - 1 }) };
  }
  return sheet;
}

function extractScenarios(integrated) {
  const orderCounts = new Map();
  for (const r of integrated) {
    const key = `${r.kenh}::${r.ma_don}`;
    orderCounts.set(key, (orderCounts.get(key) || 0) + 1);
  }

  const annotations = [];
  const seen = new Set();
  const pushAnn = (kenh, maDon, sourceRow, code, category, detail) => {
    const k = `${kenh}::${maDon}::${code}`;
    if (seen.has(k)) return;
    seen.add(k);
    annotations.push({ kenh, maDon: String(maDon), sourceRow, code, category, detail });
  };

  for (const r of integrated) {
    const orderKey = `${r.kenh}::${r.ma_don}`;
    if ((orderCounts.get(orderKey) || 0) > 1) {
      pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'duplicate_order_id',
        'Đơn nhiều dòng / lặp mã đơn',
        `Mã đơn xuất hiện ${orderCounts.get(orderKey)} dòng trong nguồn ${r.kenh}`);
    }
    if (r.duplicateStatus === 'POSSIBLE_DUPLICATE') {
      pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'possible_duplicate',
        'Nghi trùng lặp khóa yếu',
        'Hệ thống gắn cờ nghi trùng khóa yếu (POSSIBLE_DUPLICATE), giữ nguyên chờ đối soát');
    }
    if (r.matchStatus === 'UNRESOLVED') {
      pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'combo_variant_unresolved',
        'Biến thể Combo chưa liên kết',
        'Mã có trong danh mục sách lẻ nhưng biến thể Combo không tương thích; giữ UNRESOLVED');
    }
    if (r.revenueDisposition === 'CANCELLED' || r.revenueDisposition === 'UNCONFIRMED_STATUS') {
      pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'special_order_status',
        'Nghiệp vụ trạng thái đơn hàng',
        `Trạng thái "${r.trang_thai}" (${r.revenueDisposition}), không cộng vào giá trị bán đủ điều kiện`);
    }
    if (r.dateValidity === 'AMBIGUOUS_LOCALE') {
      pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'ambiguous_date',
        'Ngày mơ hồ định dạng DD/MM vs MM/DD',
        `Ngày nguồn "${r.__raw_ngay}" có ngày <= 12 và tháng <= 12, khác nhau; gắn cờ AMBIGUOUS_LOCALE`);
    }
    for (const iss of r.issues) {
      if (iss.detail.startsWith('ISBN-13 sai checksum')) {
        pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'invalid_isbn_checksum',
          'Mã định danh sai checksum',
          iss.detail);
      } else if (iss.detail.startsWith('Giá lệch ') || iss.detail.startsWith('Giá bán ')) {
        pushAnn(r.kenh, r.ma_don, r.__sourceRow, 'price_anomaly',
          'Bất thường giá bán / chênh giá kênh',
          iss.detail);
      }
    }
  }
  return annotations;
}

const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });
try {
  const { detectFields } = await server.ssrLoadModule('/src/logic/fieldMapping.js');
  const { runPipeline } = await server.ssrLoadModule('/src/logic/pipeline.js');
  const { buildInventoryProposal } = await server.ssrLoadModule('/src/logic/inventory.js');
  const { getExportData } = await server.ssrLoadModule('/src/logic/exportData.js');
  const { getReportTables } = await server.ssrLoadModule('/src/logic/reportExport.js');
  const { inventoryWorkbook } = await server.ssrLoadModule('/src/logic/inventoryExport.js');

  const files = FILES_CFG.map(c => {
    const f = readExcel(c.fileName);
    return { ...f, mapping: detectFields(f.headers), channelLabel: c.channel };
  });
  const catalog = files.find(f => !f.channelLabel);
  const orders = files.filter(f => f.channelLabel);
  const result = runPipeline(orders, catalog);
  const stockCol = catalog.headers.indexOf('SL');
  const proposal = buildInventoryProposal(result, catalog, stockCol);

  const exportData = getExportData(result);
  const reportTables = getReportTables(result);
  const invWb = inventoryWorkbook(proposal);

  const annotations = extractScenarios(result.integrated);
  fs.mkdirSync(GT_DIR, { recursive: true });

  // 1. Write 4 per-channel Ground Truth workbooks
  for (const cfg of FILES_CFG.filter(c => c.channel)) {
    const chAnns = annotations.filter(a => a.kenh === cfg.channel);
    const chSheet1 = [
      ['Mã đơn hàng', 'Mã lỗi / Edge Case', 'Phân loại lỗi', 'Dòng nguồn', 'Mô tả chi tiết kịch bản Test'],
      ...chAnns.map(a => [a.maDon, a.code, a.category, a.sourceRow, a.detail]),
    ];

    const chRows = exportData.rows.filter(row => row[6] === cfg.channel);
    const chExportAoa = [exportData.headers, ...chRows];

    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, makeSheet(chSheet1, { textCols: [0] }), 'Sheet1');
    XLSX.utils.book_append_sheet(wb, makeSheet(chExportAoa, { textCols: [1, 4, 15, 35] }), 'Ket_Qua_Tich_Hop');
    XLSX.writeFile(wb, path.join(GT_DIR, cfg.gtFile));
  }

  // 2. Write Ground_Truth_Master_All_Channels.xlsx with scenarios + ALL system output sheets
  const masterWb = XLSX.utils.book_new();
  const masterSheet1 = [
    ['Kênh', 'Mã đơn hàng', 'Mã lỗi / Edge Case', 'Phân loại lỗi', 'Dòng nguồn', 'Mô tả chi tiết kịch bản Test'],
    ...annotations.map(a => [a.kenh, a.maDon, a.code, a.category, a.sourceRow, a.detail]),
  ];
  XLSX.utils.book_append_sheet(masterWb, makeSheet(masterSheet1, { textCols: [1] }), 'Sheet1');
  XLSX.utils.book_append_sheet(
    masterWb,
    makeSheet([exportData.headers, ...exportData.rows], { textCols: [1, 4, 15, 35] }),
    'Ket_Qua_Tich_Hop'
  );
  for (const table of reportTables) {
    XLSX.utils.book_append_sheet(masterWb, makeSheet([table.headers, ...table.rows]), table.name);
  }
  for (const invSheetName of invWb.SheetNames) {
    const invAoa = XLSX.utils.sheet_to_json(invWb.Sheets[invSheetName], { header: 1, defval: '', raw: true });
    const textCols = invSheetName === 'Master_Sau_Ban' ? [1, 2] : invSheetName === 'Doi_Soat_Ton' ? [1, 3] : [];
    XLSX.utils.book_append_sheet(masterWb, makeSheet(invAoa, { textCols }), invSheetName);
  }
  XLSX.writeFile(masterWb, path.join(GT_DIR, 'Ground_Truth_Master_All_Channels.xlsx'));

  console.log(JSON.stringify({
    totalAnnotations: annotations.length,
    byChannel: FILES_CFG.filter(c => c.channel).map(c => ({
      channel: c.channel,
      gtFile: c.gtFile,
      annotations: annotations.filter(a => a.kenh === c.channel).length,
      rows: exportData.rows.filter(r => r[6] === c.channel).length,
    })),
    masterSheets: masterWb.SheetNames,
    totalExportRows: exportData.rows.length,
    revenueTotal: result.revenueTotal,
    inventorySummary: proposal.summary,
  }, null, 2));
} finally {
  await server.close();
}
