/**
 * Helper xuất / nhập file Excel (.xlsx) hỗ trợ 2 thành viên (Quốc & Huy)
 * gán nhãn độc lập bộ 266 dòng Ground Truth mà không cần sửa JSON bằng tay.
 *
 * Bảo toàn nguyên tắc:
 * - Không sửa đổi sample-data/*, Ground Truth/* hoặc chạy suy đoán từ matcher.
 * - Tra cứu khách quan đối chiếu mã nguồn trực tiếp với bảng Master 57 sách
 *   và đính kèm cảnh báo nếu dòng nguồn có nhãn biến thể Combo.
 */
import fs from 'node:fs';
import path from 'node:path';
import XLSX from 'xlsx';
import { compareIndependentReviews, computeInterAnnotatorAgreement } from '../src/research/reviewPackets.js';

const GT_DIR = 'outputs/paper-gt-2026-10-28';
const MASTER_PATH = fs.existsSync('sample-data/Danh_Muc_Sach_Chuan.xlsx')
  ? 'sample-data/Danh_Muc_Sach_Chuan.xlsx'
  : 'sample-data/Danh_Muc_Sach_Master.xlsx';
const REVIEWER_FILES = {
  A: {
    json: path.join(GT_DIR, 'reviewer-A.json'),
    excel: path.join(GT_DIR, 'Phieu_Gan_Nhan_GT_266_Dong_ReviewerA_Quoc.xlsx'),
    reviewerId: 'PhamAnhQuoc',
    displayName: 'Phạm Anh Quốc (Reviewer A)',
  },
  B: {
    json: path.join(GT_DIR, 'reviewer-B.json'),
    excel: path.join(GT_DIR, 'Phieu_Gan_Nhan_GT_266_Dong_ReviewerB_Huy.xlsx'),
    reviewerId: 'TranThanhHuy',
    displayName: 'Trần Thanh Huy (Reviewer B)',
  },
};

const VALID_DECISIONS = new Set(['MATCH', 'NO_MATCH', 'UNDETERMINED']);

function normCode(value) {
  return String(value ?? '').normalize('NFC').replace(/[\s-]/g, '').toUpperCase();
}

function normText(value) {
  return String(value ?? '').normalize('NFC').trim();
}

function loadMasterLookup() {
  const evidencePath = path.join(GT_DIR, 'catalog-evidence.json');
  const evidenceData = JSON.parse(fs.readFileSync(evidencePath, 'utf8'));
  const wb = XLSX.read(fs.readFileSync(MASTER_PATH), { type: 'buffer', cellDates: false });
  const sheet = wb.Sheets[wb.SheetNames[0]];
  const masterRows = XLSX.utils.sheet_to_json(sheet, { header: 1, defval: '', raw: true });

  const byId = new Map();
  const byIsbn = new Map();
  const byEan = new Map();

  for (const rec of evidenceData.records) {
    const obs = rec.observed || {};
    const entry = {
      canonicalEntityId: rec.canonicalEntityId,
      sourceRow: rec.sourceRow,
      isbnRaw: String(obs['ISBN-13'] ?? ''),
      eanRaw: String(obs['Barcode EAN-13'] ?? ''),
      title: String(obs['Tên sản phẩm'] ?? ''),
      price: obs['Giá bìa'] ?? '',
      publisher: String(obs['NXB cấp phép'] ?? ''),
    };
    byId.set(rec.canonicalEntityId, entry);
    const isbnNorm = normCode(entry.isbnRaw);
    const eanNorm = normCode(entry.eanRaw);
    if (isbnNorm) byIsbn.set(isbnNorm, entry);
    if (eanNorm) byEan.set(eanNorm, entry);
  }

  return { evidenceData, masterRows, byId, byIsbn, byEan };
}

function buildObjectiveLookupNote(observed, master) {
  const codes = [observed.productCode, observed.platformProductCode].map(normCode).filter(Boolean);
  let matched = null;
  let matchedField = '';
  for (const c of codes) {
    if (master.byIsbn.has(c)) {
      matched = master.byIsbn.get(c);
      matchedField = 'ISBN-13';
      break;
    }
    if (master.byEan.has(c)) {
      matched = master.byEan.get(c);
      matchedField = 'Barcode EAN-13';
      break;
    }
  }
  const variant = normText(observed.variant);
  const isCombo = /combo|trọn bộ|boxset/i.test(variant);
  const comboWarn = isCombo
    ? ' [CẢNH BÁO: Dòng nguồn ghi Combo — theo mục A.4.5 gán NO_MATCH nếu Master chỉ có sách lẻ]'
    : '';

  if (matched) {
    return `Mã nguồn trùng ${matchedField} dòng ${matched.sourceRow} | ${matched.canonicalEntityId} | "${matched.title}" | Giá bìa: ${matched.price}${comboWarn}`;
  }
  return `Mã nguồn không khớp trực tiếp ISBN-13 / EAN-13 trong Master 57 sách (cần tra tên/ấn bản trong sheet Danh_Muc_57_Sach_Master)${comboWarn}`;
}

function hasFilledLabelsInExcel(excelPath) {
  if (!fs.existsSync(excelPath)) return false;
  const wb = XLSX.read(fs.readFileSync(excelPath), { type: 'buffer', cellDates: false });
  const sheet = wb.Sheets.Gan_Nhan_266_Dong;
  if (!sheet) return false;
  const rows = XLSX.utils.sheet_to_json(sheet, { defval: '', raw: true });
  return rows.some(r => normText(r.Quyet_Dinh) !== '');
}

function buildInstructionSheet() {
  return XLSX.utils.aoa_to_sheet([
    ['HƯỚNG DẪN GÁN NHÃN ĐỘC LẬP GROUND TRUTH — KLTN UIT (266 DÒNG ĐƠN HÀNG)'],
    [''],
    ['1. Mục đích của 2 file Excel này là gì?'],
    ['   - Hệ thống nghiên cứu yêu cầu 2 thành viên (Phạm Anh Quốc và Trần Thanh Huy) đánh giá ĐỘC LẬP 266 dòng đơn hàng đối chiếu với Danh mục chuẩn 57 sách.'],
    ['   - Kết quả của 2 người được dùng để đo tỷ lệ đồng thuận (Percent Agreement kèm khoảng tin cậy Wilson 95%) và tạo Ground Truth chuẩn (approvedLabels = 266) cho Chương 5, tuyệt đối không lấy kết quả tự động của web để làm nhãn đúng.'],
    ['   - Hai file Excel này chuyển toàn bộ dữ liệu từ reviewer-A.json và reviewer-B.json sang dạng bảng trực quan để dễ tra cứu, lọc và điền nhãn.'],
    [''],
    ['2. Nguyên tắc làm việc độc lập (Blind Annotation):'],
    ['   - Quốc chỉ mở và điền file Phieu_Gan_Nhan_GT_266_Dong_ReviewerA_Quoc.xlsx.'],
    ['   - Huy chỉ mở và điền file Phieu_Gan_Nhan_GT_266_Dong_ReviewerB_Huy.xlsx.'],
    ['   - Không trao đổi đáp án với nhau trước khi chạy đối chiếu, và không mở giao diện web để xem gợi ý matcher trong lúc gán nhãn.'],
    [''],
    ['3. Cách điền 3 cột cuối cùng trong sheet Gan_Nhan_266_Dong:'],
    ['   - Cột Quyet_Dinh: chỉ điền đúng 1 trong 3 giá trị:'],
    ['       + MATCH        : Khớp duy nhất 1 cuốn sách trong sheet Danh_Muc_57_Sach_Master (khớp cả tên, tập, kiểu bìa/phiên bản, ngôn ngữ, không phải Combo).'],
    ['       + NO_MATCH     : Sách ngoài danh mục 57 cuốn, hoặc khác tập / khác bìa / khác ngôn ngữ / là Combo bán bộ (khi Master chỉ có sách lẻ).'],
    ['       + UNDETERMINED : Dòng đơn hàng thiếu thông tin phân biệt đến mức không thể kết luận chắc chắn giữa 2 ấn bản khác nhau trong Master.'],
    ['   - Cột ID_Sach_Master:'],
    ['       + Nếu MATCH: copy mã tại cột ID_Chuan_De_Copy trong sheet Danh_Muc_57_Sach_Master (dạng ID:978604...) hoặc gõ mã ISBN tương ứng.'],
    ['       + Nếu NO_MATCH hoặc UNDETERMINED: để trống.'],
    ['   - Cột Can_Cu_Ghi_Chu (bắt buộc không để trống):'],
    ['       + Nếu MATCH / NO_MATCH: ghi rõ căn cứ (ví dụ: "Khớp ISBN và tên Tập 1 dòng 15 Master" hoặc "Biến thể ghi Combo, Master chỉ bán sách lẻ").'],
    ['       + Nếu UNDETERMINED: ghi rõ dòng giao dịch đang thiếu thông tin gì.'],
    [''],
    ['4. Sau khi cả Quốc và Huy điền xong & lưu file Excel:'],
    ['   - Chạy lần lượt 2 lệnh tại thư mục data-integration-app:'],
    ['       npm run gt:import-excel'],
    ['       npm run gt:compare'],
    ['   - Hệ thống sẽ tự động cập nhật reviewer-A.json / reviewer-B.json, tính tỷ lệ đồng thuận liên người đánh giá và xuất danh sách các ca 2 bạn chọn khác nhau để họp phân xử.'],
  ]);
}

function exportExcelWorkbooks(forceOverwrite = false) {
  const master = loadMasterLookup();
  const basePacket = JSON.parse(fs.readFileSync(REVIEWER_FILES.A.json, 'utf8'));

  const ganNhanHeaders = [
    'STT',
    'recordId',
    'File_Nguon',
    'Dong_Nguon',
    'Ma_Don',
    'Ma_SP_Nguon',
    'Ma_SP_San',
    'Ten_Sach_Nguon',
    'Bien_The_Nguon',
    'So_Luong',
    'Don_Gia_Tien_Dong',
    'Ngay_Nguon',
    'Trang_Thai_Nguon',
    'Tra_Cuu_Khach_Quan_Master_57_Sach',
    'Quyet_Dinh',
    'ID_Sach_Master',
    'Can_Cu_Ghi_Chu',
  ];

  const ganNhanRows = basePacket.rows.map((row, idx) => {
    const obs = row.observed || {};
    const statusCombined = obs.returnStatus ? `${obs.status} | Hoàn/Hủy: ${obs.returnStatus}` : String(obs.status ?? '');
    const priceVal = obs.unitPrice ?? obs.lineAmount ?? '';
    return [
      idx + 1,
      row.recordId,
      row.sourceFile,
      row.sourceRow,
      String(row.orderIdForTraceOnly ?? ''),
      String(obs.productCode ?? ''),
      String(obs.platformProductCode ?? ''),
      String(obs.title ?? ''),
      String(obs.variant ?? ''),
      obs.quantity ?? '',
      priceVal,
      String(obs.date ?? ''),
      statusCombined,
      buildObjectiveLookupNote(obs, master),
      row.decision ?? '',
      row.expectedEntityId ?? '',
      row.notes || '',
    ];
  });

  const [rawMasterHeaders, ...rawMasterData] = master.masterRows;
  const masterSheetData = [
    ['Dong_Excel_Master', 'ID_Chuan_De_Copy', ...rawMasterHeaders],
    ...master.evidenceData.records.map((rec, i) => [
      rec.sourceRow,
      rec.canonicalEntityId,
      ...(rawMasterData[i] || []),
    ]),
  ];

  const createdFiles = [];
  for (const role of ['A', 'B']) {
    const info = REVIEWER_FILES[role];
    if (!forceOverwrite && hasFilledLabelsInExcel(info.excel)) {
      throw new Error(`Tệp ${info.excel} đã có dữ liệu gán nhãn; dừng để tránh ghi đè. Truyền --force nếu thực sự muốn tạo lại.`);
    }
    const wb = XLSX.utils.book_new();
    const sGuide = buildInstructionSheet();
    sGuide['!cols'] = [{ wch: 115 }];

    const sRows = XLSX.utils.aoa_to_sheet([ganNhanHeaders, ...ganNhanRows]);
    sRows['!cols'] = [
      { wch: 6 }, { wch: 30 }, { wch: 24 }, { wch: 10 }, { wch: 20 },
      { wch: 16 }, { wch: 16 }, { wch: 36 }, { wch: 20 }, { wch: 9 },
      { wch: 14 }, { wch: 18 }, { wch: 24 }, { wch: 52 }, { wch: 16 },
      { wch: 18 }, { wch: 42 },
    ];
    sRows['!autofilter'] = { ref: XLSX.utils.encode_range({ r: 0, c: 0 }, { r: ganNhanRows.length, c: ganNhanHeaders.length - 1 }) };

    const sMaster = XLSX.utils.aoa_to_sheet(masterSheetData);
    sMaster['!cols'] = [
      { wch: 16 }, { wch: 18 }, { wch: 6 }, { wch: 16 }, { wch: 20 },
      { wch: 40 }, { wch: 12 }, { wch: 34 }, { wch: 24 }, { wch: 12 }, { wch: 8 },
    ];
    sMaster['!autofilter'] = { ref: XLSX.utils.encode_range({ r: 0, c: 0 }, { r: masterSheetData.length - 1, c: masterSheetData[0].length - 1 }) };

    XLSX.utils.book_append_sheet(wb, sGuide, 'Huong_Dan_Nhanh');
    XLSX.utils.book_append_sheet(wb, sRows, 'Gan_Nhan_266_Dong');
    XLSX.utils.book_append_sheet(wb, sMaster, 'Danh_Muc_57_Sach_Master');

    const buf = XLSX.write(wb, { type: 'buffer', bookType: 'xlsx' });
    fs.writeFileSync(info.excel, buf);
    createdFiles.push({ role, reviewerId: info.reviewerId, file: info.excel, rows: ganNhanRows.length, catalogRows: masterSheetData.length - 1 });
  }

  console.log(JSON.stringify({ status: 'GT_EXCEL_EXPORTED', files: createdFiles }, null, 2));
}

function normalizeEntityIdInput(rawId, master) {
  const clean = normText(rawId);
  if (!clean) return null;
  if (master.byId.has(clean)) return clean;
  const code = normCode(clean.replace(/^ID:/i, ''));
  const candidate = `ID:${code}`;
  if (master.byId.has(candidate)) return candidate;
  if (master.byEan.has(code)) return master.byEan.get(code).canonicalEntityId;
  return candidate;
}

function readExcelIntoPacket(role, master) {
  const info = REVIEWER_FILES[role];
  const basePacket = JSON.parse(fs.readFileSync(info.json, 'utf8'));
  if (!fs.existsSync(info.excel)) {
    return { packet: basePacket, completed: 0, errors: [`Chưa tìm thấy tệp Excel ${info.excel}`] };
  }

  const wb = XLSX.read(fs.readFileSync(info.excel), { type: 'buffer', cellDates: false });
  const sheet = wb.Sheets.Gan_Nhan_266_Dong;
  if (!sheet) throw new Error(`Thiếu sheet Gan_Nhan_266_Dong trong ${info.excel}`);

  const excelRows = XLSX.utils.sheet_to_json(sheet, { defval: '', raw: true });
  const byRecordId = new Map(excelRows.map(r => [String(r.recordId ?? ''), r]));

  const errors = [];
  const nowIso = new Date().toISOString();
  let completed = 0;

  const updatedRows = basePacket.rows.map((orig) => {
    const er = byRecordId.get(orig.recordId);
    if (!er) return orig;
    const rawDecision = normText(er.Quyet_Dinh).toUpperCase();
    if (!rawDecision) {
      return { ...orig, decision: null, expectedEntityId: null, evidence: [], notes: normText(er.Can_Cu_Ghi_Chu), reviewedAt: null };
    }
    if (!VALID_DECISIONS.has(rawDecision)) {
      errors.push(`[${info.displayName}] recordId ${orig.recordId}: Quyet_Dinh "${rawDecision}" không hợp lệ (chỉ chấp nhận MATCH / NO_MATCH / UNDETERMINED).`);
      return orig;
    }

    const note = normText(er.Can_Cu_Ghi_Chu);
    if (!note) {
      errors.push(`[${info.displayName}] recordId ${orig.recordId}: Thiếu nội dung ở cột Can_Cu_Ghi_Chu.`);
      return orig;
    }

    let expectedEntityId = null;
    if (rawDecision === 'MATCH') {
      expectedEntityId = normalizeEntityIdInput(er.ID_Sach_Master, master);
      if (!expectedEntityId || !master.byId.has(expectedEntityId)) {
        errors.push(`[${info.displayName}] recordId ${orig.recordId}: ID_Sach_Master "${er.ID_Sach_Master}" không tồn tại trong Master 57 sách.`);
        return orig;
      }
    }

    completed++;
    const reviewedAt = orig.reviewedAt || nowIso;
    if (rawDecision === 'UNDETERMINED') {
      return { ...orig, decision: rawDecision, expectedEntityId: null, evidence: [], notes: note, reviewedAt };
    }
    return {
      ...orig,
      decision: rawDecision,
      expectedEntityId,
      evidence: [{ source: path.basename(info.excel), location: `Dòng ${er.STT ?? '?'} / ${orig.sourceFile}:${orig.sourceRow}`, reason: note }],
      notes: note,
      reviewedAt,
    };
  });

  const nextPacket = {
    ...basePacket,
    reviewerId: completed > 0 ? info.reviewerId : basePacket.reviewerId,
    rows: updatedRows,
  };
  return { packet: nextPacket, completed, errors };
}

function importExcelWorkbooks() {
  const master = loadMasterLookup();
  const resA = readExcelIntoPacket('A', master);
  const resB = readExcelIntoPacket('B', master);

  if (resA.errors.length || resB.errors.length) {
    console.error(JSON.stringify({
      status: 'VALIDATION_ERRORS',
      errors: [...resA.errors, ...resB.errors].slice(0, 30),
      totalErrors: resA.errors.length + resB.errors.length,
    }, null, 2));
    process.exitCode = 1;
    return;
  }

  if (resA.completed === 0 && resB.completed === 0) {
    console.log(JSON.stringify({
      status: 'WAITING_FOR_EXCEL_INPUT',
      directory: GT_DIR,
      totalRows: resA.packet.rows.length,
      completedA: 0,
      completedB: 0,
      message: 'Cả 2 file Excel gán nhãn vẫn đang trống cột Quyet_Dinh. Quốc và Huy cần điền trực tiếp vào 2 file .xlsx trước khi nhập lại vào JSON.',
    }, null, 2));
    return;
  }

  if (resA.completed > 0) {
    fs.writeFileSync(REVIEWER_FILES.A.json, JSON.stringify(resA.packet, null, 2));
  }
  if (resB.completed > 0) {
    fs.writeFileSync(REVIEWER_FILES.B.json, JSON.stringify(resB.packet, null, 2));
  }

  let agreement = null;
  if (resA.completed > 0 && resB.completed > 0) {
    agreement = computeInterAnnotatorAgreement(resA.packet, resB.packet);
    const comparison = compareIndependentReviews(resA.packet, resB.packet);
    fs.writeFileSync(
      path.join(GT_DIR, 'adjudication_queue.json'),
      JSON.stringify({ generatedAt: new Date().toISOString(), status: 'PENDING_HUMAN_ADJUDICATION', agreement, items: comparison }, null, 2)
    );
  }

  console.log(JSON.stringify({
    status: 'GT_EXCEL_IMPORTED',
    completedA: resA.completed,
    completedB: resB.completed,
    agreement,
  }, null, 2));
}

const cmd = process.argv[2] || 'export';
const force = process.argv.includes('--force');

if (cmd === 'export') {
  exportExcelWorkbooks(force);
} else if (cmd === 'import') {
  importExcelWorkbooks();
} else {
  console.error('Cách dùng: node scripts/gtExcelHelper.mjs [export|import] [--force]');
  process.exit(1);
}
