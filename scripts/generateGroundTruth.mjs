/**
 * Independent Ground Truth Scenario & Contract Expectation Generator.
 *
 * Anti-circularity invariant:
 * - Workbooks under "Ground Truth/" NEVER execute runPipeline() and NEVER embed
 *   system output sheets (Ket_Qua_Tich_Hop, Bao_Cao_*, Master_Sau_Ban).
 * - All scenario annotations and expected contract fields in "Ground Truth/" are
 *   computed purely from raw workbook cells + independent contract rules in
 *   scripts/auditHuyData.mjs (BR-01..BR-15).
 * - Pass --export-system-reference to separately save the 8-sheet pipeline output
 *   under outputs/audit-huy-2026-10-10/Tham_Chieu_Dau_Ra_He_Thong_266_Dong.xlsx.
 */
import fs from 'node:fs';
import path from 'node:path';
import XLSX from 'xlsx';
import {
  readSources,
  schemas,
  independentExpectations,
  diagnoseSources,
  extractIndependentScenarios,
} from './auditHuyData.mjs';

const GT_DIR = 'Ground Truth';
const REF_OUT = 'outputs/audit-huy-2026-10-10/Tham_Chieu_Dau_Ra_He_Thong_266_Dong.xlsx';

const CHANNEL_FILES = [
  { fileName: 'Hoa_Don_Cua_Hang.xlsx', channel: 'POS', gtFile: 'Ground_Truth_POS.xlsx' },
  { fileName: 'Don_Hang_Shopee.xlsx', channel: 'Shopee', gtFile: 'Ground_Truth_Shopee.xlsx' },
  { fileName: 'Don_Hang_Lazada.xlsx', channel: 'Lazada', gtFile: 'Ground_Truth_Lazada.xlsx' },
  { fileName: 'Don_Hang_TikTok_Shop.xlsx', channel: 'TikTok Shop', gtFile: 'Ground_Truth_TikTok.xlsx' },
];

function makeSheet(aoa, { textCols = [] } = {}) {
  const sheet = XLSX.utils.aoa_to_sheet(aoa);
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
    wch: Math.min(
      62,
      Math.max(
        14,
        String(header ?? '').length + 2,
        ...aoa.slice(1, 80).map(row => Math.min(62, String(row[i] ?? '').length + 2))
      )
    ),
  }));
  if (aoa.length > 1 && (aoa[0] || []).length > 0) {
    sheet['!autofilter'] = {
      ref: XLSX.utils.encode_range({ r: 0, c: 0 }, { r: aoa.length - 1, c: aoa[0].length - 1 }),
    };
  }
  return sheet;
}

function buildScopeSheet(channelLabel, rowCount, scenarioCount) {
  return [
    ['Mục', 'Giá trị / Quy ước'],
    ['Phạm vi tệp', channelLabel],
    ['Số dòng nguồn được kiểm toán', rowCount],
    ['Số kịch bản đối chứng độc lập (Sheet1)', scenarioCount],
    ['Nguồn gốc tính toán', 'Độc lập hoàn toàn từ ô Excel thô và hợp đồng nghiệp vụ BR-01..BR-15 (auditHuyData.mjs), KHÔNG gọi runPipeline().'],
    ['Chống tự chấm chính mình (Anti-circularity)', 'Workbook trong Ground Truth/ KHÔNG chứa các sheet đầu ra của phần mềm (Ket_Qua_Tich_Hop, Bao_Cao_*, Master_Sau_Ban).'],
    ['Giới hạn phương pháp luận', 'Đây là kỳ vọng hợp đồng độc lập (contract oracle), phục vụ kiểm toán đúng/sai quy tắc; không thay thế bộ thử thách tách cụm book-challenge-v1 cho F1 so khớp mờ.'],
  ];
}

const files = readSources();
const expected = independentExpectations(files);
const diagnosis = diagnoseSources(files, expected);
const annotations = extractIndependentScenarios(files, expected, diagnosis);

fs.mkdirSync(GT_DIR, { recursive: true });

const oracleHeaders = [
  'Kênh',
  'Tệp nguồn',
  'Dòng nguồn',
  'Mã đơn hàng',
  'Mã SP chuẩn hóa',
  'Tên sản phẩm nguồn',
  'Biến thể nguồn',
  'Số lượng',
  'Đơn giá',
  'Thành tiền dòng',
  'Trạng thái chuẩn',
  'Ngày ISO',
  'Ngày mơ hồ',
  'Phân loại hạch toán',
  'Giá trị đủ điều kiện',
  'Trạng thái khớp kỳ vọng',
  'Mã sách Danh mục',
];

const channelByFile = Object.fromEntries(
  Object.entries(schemas).filter(([, s]) => s.channel).map(([fn, s]) => [fn, s.channel])
);

const toOracleRow = r => [
  channelByFile[r.fileName],
  r.fileName,
  r.sourceRow,
  String(r.order ?? ''),
  String(r.id ?? ''),
  String(r.title ?? ''),
  String(r.variant ?? ''),
  r.qty ?? '',
  r.price ?? '',
  r.lineAmount ?? '',
  String(r.status ?? ''),
  String(r.date ?? ''),
  r.ambiguousDate ? 'CÓ' : 'KHÔNG',
  String(r.disposition ?? ''),
  r.eligibleAmount ?? 0,
  String(r.expectedMatchStatus ?? ''),
  String(r.catalogId ?? ''),
];

for (const cfg of CHANNEL_FILES) {
  const chAnns = annotations.filter(a => a.kenh === cfg.channel);
  const chSheet1 = [
    ['Mã đơn hàng', 'Mã lỗi / Edge Case', 'Phân loại lỗi', 'Dòng nguồn', 'Mô tả chi tiết kịch bản kiểm thử (Độc lập)'],
    ...chAnns.map(a => [a.maDon, a.code, a.category, a.sourceRow, a.detail]),
  ];
  const chOracleRows = expected.rows.filter(r => r.fileName === cfg.fileName).map(toOracleRow);
  const chScope = buildScopeSheet(`${cfg.channel} (${cfg.fileName})`, chOracleRows.length, chAnns.length);

  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, makeSheet(chSheet1, { textCols: [0] }), 'Sheet1');
  XLSX.utils.book_append_sheet(
    wb,
    makeSheet([oracleHeaders, ...chOracleRows], { textCols: [3, 4, 16] }),
    'Ky_Vong_Hop_Dong_Doc_Lap'
  );
  XLSX.utils.book_append_sheet(wb, makeSheet(chScope), 'Pham_Vi_Phuong_Phap');
  XLSX.writeFile(wb, path.join(GT_DIR, cfg.gtFile));
}

const masterWb = XLSX.utils.book_new();
const masterSheet1 = [
  ['Kênh', 'Mã đơn hàng', 'Mã lỗi / Edge Case', 'Phân loại lỗi', 'Dòng nguồn', 'Mô tả chi tiết kịch bản kiểm thử (Độc lập)'],
  ...annotations.map(a => [a.kenh, a.maDon, a.code, a.category, a.sourceRow, a.detail]),
];
const masterOracleRows = expected.rows.map(toOracleRow);
const masterScope = buildScopeSheet('Tất cả 4 kênh (266 dòng)', masterOracleRows.length, annotations.length);

XLSX.utils.book_append_sheet(masterWb, makeSheet(masterSheet1, { textCols: [1] }), 'Sheet1');
XLSX.utils.book_append_sheet(
  masterWb,
  makeSheet([oracleHeaders, ...masterOracleRows], { textCols: [3, 4, 16] }),
  'Ky_Vong_Hop_Dong_Doc_Lap'
);
XLSX.utils.book_append_sheet(masterWb, makeSheet(masterScope), 'Pham_Vi_Phuong_Phap');
XLSX.writeFile(masterWb, path.join(GT_DIR, 'Ground_Truth_Master_All_Channels.xlsx'));

let referenceExported = null;
if (process.argv.includes('--export-system-reference')) {
  const { createServer } = await import('vite');
  const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });
  try {
    const { detectFields } = await server.ssrLoadModule('/src/logic/fieldMapping.js');
    const { runPipeline } = await server.ssrLoadModule('/src/logic/pipeline.js');
    const { buildInventoryProposal } = await server.ssrLoadModule('/src/logic/inventory.js');
    const { getExportData } = await server.ssrLoadModule('/src/logic/exportData.js');
    const { getReportTables } = await server.ssrLoadModule('/src/logic/reportExport.js');
    const { inventoryWorkbook } = await server.ssrLoadModule('/src/logic/inventoryExport.js');

    const prepared = files.map(f => {
      const buf = fs.readFileSync(f.resolvedPath);
      const wb = XLSX.read(new Uint8Array(buf), { type: 'array', cellDates: true });
      const [headers, ...dataRows] = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, defval: '' });
      return { fileName: f.fileName, headers, dataRows, mapping: detectFields(headers), channelLabel: schemas[f.fileName].channel || null };
    });
    const catalog = prepared.find(f => !f.channelLabel);
    const orders = prepared.filter(f => f.channelLabel);
    const result = runPipeline(orders, catalog);
    const stockCol = catalog.headers.indexOf('SL');
    const proposal = buildInventoryProposal(result, catalog, stockCol);
    const exportData = getExportData(result);
    const reportTables = getReportTables(result);
    const invWb = inventoryWorkbook(proposal);

    const refWb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(
      refWb,
      makeSheet([exportData.headers, ...exportData.rows], { textCols: [1, 4, 15, 35] }),
      'Ket_Qua_Tich_Hop'
    );
    for (const table of reportTables) {
      XLSX.utils.book_append_sheet(refWb, makeSheet([table.headers, ...table.rows]), table.name);
    }
    for (const invSheetName of invWb.SheetNames) {
      const invAoa = XLSX.utils.sheet_to_json(invWb.Sheets[invSheetName], { header: 1, defval: '', raw: true });
      const textCols = invSheetName === 'Master_Sau_Ban' ? [1, 2] : invSheetName === 'Doi_Soat_Ton' ? [1, 3] : [];
      XLSX.utils.book_append_sheet(refWb, makeSheet(invAoa, { textCols }), invSheetName);
    }
    fs.mkdirSync(path.dirname(REF_OUT), { recursive: true });
    XLSX.writeFile(refWb, REF_OUT);
    referenceExported = { file: REF_OUT, sheets: refWb.SheetNames, revenueTotal: result.revenueTotal };
  } finally {
    await server.close();
  }
}

console.log(
  JSON.stringify(
    {
      status: 'INDEPENDENT_GROUND_TRUTH_GENERATED',
      totalAnnotations: annotations.length,
      byChannel: CHANNEL_FILES.map(c => ({
        channel: c.channel,
        gtFile: c.gtFile,
        annotations: annotations.filter(a => a.kenh === c.channel).length,
        rows: expected.rows.filter(r => r.fileName === c.fileName).length,
      })),
      masterSheets: masterWb.SheetNames,
      eligibleValue: expected.summary.eligibleValue,
      referenceExported,
    },
    null,
    2
  )
);
