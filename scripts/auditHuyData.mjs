import XLSX from 'xlsx';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';

export const sourceDir = path.resolve('sample-data');
export const auditDir = path.resolve('outputs/audit-huy-2026-10-10');
// Explicit column semantics for this dataset, not inferred from the application's mapper.
export const schemas = {
  'Danh_Muc_Sach_Chuan.xlsx': { id: 'ISBN-13', title: 'Tên sản phẩm', publisher: 'NXB cấp phép', supplierId: 'Mã NCC chuẩn', supplier: 'Tên NCC / Đơn vị phát hành', listPrice: 'Giá bìa' },
  'Don_Hang_Lazada.xlsx': { channel: 'Lazada', order: 'orderNumber', id: 'sellerSku', title: 'itemName', qty: 'Qty', amount: 'itemSubtotal', date: 'createTime', status: 'status', variant: 'variation', supplier: 'Vendor' },
  'Hoa_Don_Cua_Hang.xlsx': { channel: 'POS', order: 'Invoice ID', id: 'Item Code', title: 'Item Name', qty: 'Quantity', price: 'Unit Price', date: 'Sale Date', status: 'Status' },
  'Don_Hang_Shopee.xlsx': { channel: 'Shopee', order: 'Mã đơn hàng', id: 'SKU sản phẩm', title: 'Tên Sản phẩm', qty: 'Số lượng', price: 'Giá ưu đãi', date: 'Thời gian đặt hàng', status: 'Trạng thái đơn hàng', refund: 'Trạng thái Trả hàng/Hoàn tiền', variant: 'Tên phân loại hàng', publisher: 'Publisher' },
  'Don_Hang_TikTok_Shop.xlsx': { channel: 'TikTok Shop', order: 'Order ID', id: 'Seller SKU', title: 'Product Name', qty: 'Quantity', amount: 'SKU Subtotal After Discount', date: 'Created Time', status: 'Order Status', refund: 'Cancelation/Return Status', variant: 'Variation', publisher: 'Publisher' },
};
export const cleanId = value => String(value ?? '').replace(/[\s-]/g, '').toUpperCase() || null;
const text = value => String(value ?? '').normalize('NFC').trim().replace(/\s+/g, ' ') || null;
export function numeric(value) {
  if (typeof value === 'number') return Number.isFinite(value) ? value : null;
  if (value === '' || value == null) return null;
  if (!/^-?\d+(?:\.\d+)?$/.test(String(value))) throw new Error(`Unexpected numeric representation: ${value}`);
  return Number(value);
}
export function valueAt(file, row, header) {
  if (!header) return '';
  const index = file.headers.indexOf(header);
  if (index < 0) throw new Error(`Missing explicit column ${header} in ${file.fileName}`);
  return row[index];
}
export function dateOracle(value) {
  if (typeof value === 'number') return { iso: new Date(Date.UTC(1899, 11, 30) + Math.floor(value) * 86400000).toISOString().slice(0, 10), ambiguous: false };
  const raw = String(value).trim();
  let y, m, d, ambiguous = false;
  let match = raw.match(/^(\d{4})[-/](\d{1,2})[-/](\d{1,2})/);
  if (match) [, y, m, d] = match.map(Number);
  else if ((match = raw.match(/^ngày (\d+) tháng (\d+) năm (\d+)/))) [, d, m, y] = match.map(Number);
  else if ((match = raw.match(/^(\d{1,2})([/.-])(\d{1,2})\2(\d{4})/))) {
    d = Number(match[1]); m = Number(match[3]); y = Number(match[4]);
    ambiguous = (match[2] === '/' || match[2] === '-') && d <= 12 && m <= 12 && d !== m;
    // Independent contract: DD/MM by default, unambiguous MM/DD only if second part > 12.
    if (match[2] === '/' && m > 12) [d, m] = [m, d];
  }
  if (!y || !m || !d) return { iso: null, ambiguous };
  const candidate = new Date(Date.UTC(y, m - 1, d));
  return { iso: candidate.getUTCFullYear() === y && candidate.getUTCMonth() === m - 1 && candidate.getUTCDate() === d ? candidate.toISOString().slice(0, 10) : null, ambiguous };
}
function statusOracle(main, refund) {
  if (refund === 'Đã hoàn tiền') return 'Trả hàng';
  if (refund === 'Cancelled') return 'Đã hủy';
  if (refund && refund !== 'Không trả hàng') throw new Error(`Unreviewed refund vocabulary: ${refund}`);
  if (['Đã giao', 'Đã Giao', 'Da giao', 'Hoàn thành', 'hoàn thành', 'Hoan thanh'].includes(main)) return 'Hoàn thành';
  if (['Đã hủy', 'Cancelled'].includes(main)) return 'Đã hủy';
  if (['Đang xử lý', 'Đang vận chuyển'].includes(main)) return 'Đang xử lý';
  // Composite return status does not establish whether a refund was completed.
  if (main === 'Trả hàng/Hoàn tiền') return 'Chờ đối soát trả hàng/hoàn tiền';
  throw new Error(`Unreviewed status vocabulary: ${main}`);
}
export function independentExpectations(files = readSources()) {
  const master = files.find(f => !schemas[f.fileName].channel);
  const catalog = master.dataRows.map(row => Object.fromEntries(Object.entries(schemas[master.fileName]).map(([k, h]) => [k, k === 'id' ? cleanId(valueAt(master, row, h)) : valueAt(master, row, h)])));
  const byId = new Map(catalog.map(c => [c.id, c]));
  const rows = files.filter(f => schemas[f.fileName].channel).flatMap(file => {
    const schema = schemas[file.fileName];
    return file.dataRows.map((raw, i) => {
      const get = field => valueAt(file, raw, schema[field]);
      const qty = numeric(get('qty')), amount = schema.amount ? numeric(get('amount')) : null;
      const price = schema.amount ? amount !== null && qty > 0 ? amount / qty : null : numeric(get('price'));
      // Retain the source line amount even when quantity is invalid; it is
      // available for reconciliation but not eligible for the sales metric.
      const lineAmount = schema.amount ? amount : price === null || qty === null ? null : price * qty;
      const status = statusOracle(get('status'), get('refund'));
      const id = cleanId(get('id')), candidate = byId.get(id) || null;
      const variant = text(get('variant'));
      const isCombo = variant === 'Combo';
      const disposition = qty === null || price === null || qty <= 0 || !Number.isInteger(qty) || price < 0
        ? 'INVALID_VALUE' : status === 'Hoàn thành' ? 'INCLUDED' : ['Đã hủy', 'Trả hàng'].includes(status) ? 'CANCELLED' : 'UNCONFIRMED_STATUS';
      const date = dateOracle(get('date'));
      return { fileName: file.fileName, sourceRow: i + 2, order: text(get('order')), id, title: text(get('title')), qty, price, lineAmount, status, rawStatus: get('status'), refund: get('refund'), variant,
        date: date.iso, rawDate: get('date'), ambiguousDate: date.ambiguous,
        disposition, eligibleAmount: disposition === 'INCLUDED' ? lineAmount : 0,
        catalogId: candidate && !isCombo ? candidate.id : null,
        catalogTitle: candidate?.title || null, expectedMatchStatus: candidate && !isCombo ? 'MATCHED_EXACT' : 'UNRESOLVED',
        linkReason: isCombo ? 'Combo is not represented in the single-book catalog' : candidate ? 'Identifier exists; edition identity still requires dataset-owner confirmation' : 'Identifier absent from catalog',
        identityNeedsOwnerReview: Boolean(variant && ['Bìa cứng', 'Bìa mềm', 'Variant A', 'Phiên bản tiêu chuẩn'].includes(variant)),
        raw,
      };
    });
  });
  const count = field => rows.reduce((r, row) => { r[row[field]] = (r[row[field]] || 0) + 1; return r; }, {});
  const channels = [...new Set(rows.map(r => r.fileName))].map(fileName => {
    const selected = rows.filter(r => r.fileName === fileName);
    return { fileName, rows: selected.length, uniqueOrders: new Set(selected.map(r => r.order)).size,
      eligible: selected.filter(r => r.disposition === 'INCLUDED').length, eligibleAmount: selected.reduce((s,r) => s+r.eligibleAmount,0) };
  });
  const grossRows = rows.filter(r => r.lineAmount !== null && r.qty > 0 && Number.isInteger(r.qty) && r.price >= 0);
  const sum = list => list.reduce((s, r) => s + (r.lineAmount ?? 0), 0);
  return { catalog, rows, summary: {
    totalRows: rows.length, catalogRows: catalog.length, dispositions: count('disposition'), matchStatuses: count('expectedMatchStatus'), channels,
    rawValue: sum(grossRows), eligibleValue: rows.reduce((s,r) => s+r.eligibleAmount,0),
    excludedValue: sum(grossRows.filter(r => r.disposition !== 'INCLUDED')),
    cancelledValue: sum(rows.filter(r => r.disposition === 'CANCELLED')),
    pendingStatusValue: sum(rows.filter(r => r.disposition === 'UNCONFIRMED_STATUS')),
    ambiguousDates: rows.filter(r => r.ambiguousDate).length, invalidDates: rows.filter(r => !r.date).length,
    identityNeedsOwnerReview: rows.filter(r => r.identityNeedsOwnerReview).length,
    checksumPolicy: 'Mock identifiers are retained; no correctness claim based on checksum.',
    limitations: 'Contract oracle only. NOT approved Ground Truth; ambiguous dates, edition granularity, duplicate identity and refund semantics await Huy/Quoc review.',
  } };
}
export function diagnoseSources(files, expected) {
  const findings = [];
  const consistency = [];
  for (const file of files.filter(f => schemas[f.fileName].channel)) {
    const schema = schemas[file.fileName];
    const channel = schema.channel;
    const checks = channel === 'Shopee' ? [
      ['product_total_equals_discounted_unit_times_qty', r => valueAt(file, r, 'Tổng giá bán (sản phẩm)'), r => valueAt(file, r, 'Giá ưu đãi') * valueAt(file, r, 'Số lượng')],
      ['discounted_unit_equals_original_less_subsidies', r => valueAt(file, r, 'Giá ưu đãi'), r => valueAt(file, r, 'Giá gốc') - valueAt(file, r, 'Người bán trợ giá') - valueAt(file, r, 'Được Shopee trợ giá')],
      ['payment_equals_product_less_shop_voucher_and_coins_plus_buyer_shipping', r => valueAt(file, r, 'Tổng số tiền người mua thanh toán'), r => valueAt(file, r, 'Tổng giá bán (sản phẩm)') - valueAt(file, r, 'Voucher của Shop') - valueAt(file, r, 'Shopee Xu đã dùng') + valueAt(file, r, 'Phí vận chuyển người mua trả')],
    ] : channel === 'Lazada' ? [
      ['subtotal_equals_unit_times_qty_less_vouchers', r => valueAt(file, r, 'itemSubtotal'), r => valueAt(file, r, 'unitPrice') * valueAt(file, r, 'Qty') - valueAt(file, r, 'voucherPlatform') - valueAt(file, r, 'voucherSeller')],
      ['paid_price_equals_unit_price', r => valueAt(file, r, 'paidPrice'), r => valueAt(file, r, 'unitPrice')],
    ] : channel === 'TikTok Shop' ? [
      ['subtotal_equals_original_unit_times_qty_less_discounts', r => valueAt(file, r, 'SKU Subtotal After Discount'), r => valueAt(file, r, 'SKU Unit Original Price') * valueAt(file, r, 'Quantity') - valueAt(file, r, 'Seller Discount') - valueAt(file, r, 'Platform Discount')],
      ['order_amount_equals_product_plus_original_shipping_plus_tax', r => valueAt(file, r, 'Order Amount'), r => valueAt(file, r, 'SKU Subtotal After Discount') + valueAt(file, r, 'Original Shipping Fee') + valueAt(file, r, 'Taxes')],
    ] : [];
    for (const [check, lhs, rhs] of checks) {
      const failures = file.dataRows.flatMap((r,i) => Math.abs(lhs(r)-rhs(r)) > 0.01 ? [{ sourceRow: i+2, actual: lhs(r), formulaValue: rhs(r), delta: lhs(r)-rhs(r) }] : []);
      consistency.push({ fileName: file.fileName, check, checkedRows: file.dataRows.length, failures });
    }
    const primary = schema.id, alternate = channel === 'Lazada' ? 'lazadaSku' : channel === 'TikTok Shop' ? 'TikTok Shop SKU ID' : null;
    if (alternate) for (const [i,row] of file.dataRows.entries()) {
      if (cleanId(valueAt(file,row,primary)) !== cleanId(valueAt(file,row,alternate))) findings.push({ kind:'different_identifier_namespaces', fileName:file.fileName, sourceRow:i+2, primary:valueAt(file,row,primary), alternate:valueAt(file,row,alternate) });
    }
  }
  const byId = new Map(expected.catalog.map(c => [c.id,c]));
  const used = new Set(expected.rows.map(r=>r.id));
  const nameKey = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/đ/g,'d').toLowerCase().replace(/\s+/g,' ').trim();
  const seen = new Map(), duplicateSignatures = [];
  for (const r of expected.rows) {
    if (r.catalogTitle && nameKey(r.title) !== nameKey(r.catalogTitle)) findings.push({kind:'source_title_differs_from_master', fileName:r.fileName,sourceRow:r.sourceRow,id:r.id,title:r.title,masterTitle:r.catalogTitle});
    if (r.ambiguousDate) findings.push({kind:'ambiguous_date',fileName:r.fileName,sourceRow:r.sourceRow,raw:r.rawDate,assumedDate:r.date});
    if (!r.date) findings.push({kind:'invalid_date',fileName:r.fileName,sourceRow:r.sourceRow,raw:r.rawDate,disposition:r.disposition,value:r.lineAmount});
    if (r.rawStatus === 'Trả hàng/Hoàn tiền') findings.push({kind:'return_stage_not_specified',fileName:r.fileName,sourceRow:r.sourceRow,status:r.rawStatus,refund:r.refund,disposition:r.disposition,value:r.lineAmount});
    if (r.price === 0) findings.push({kind:'zero_price',fileName:r.fileName,sourceRow:r.sourceRow,disposition:r.disposition});
    const key=JSON.stringify([r.fileName,r.order,r.id,r.date || r.rawDate,r.qty,r.price,r.status]);
    if (seen.has(key)) duplicateSignatures.push({fileName:r.fileName,sourceRow:r.sourceRow,firstRow:seen.get(key).sourceRow,variant:r.variant,firstVariant:seen.get(key).variant,value:r.eligibleAmount,rawRowsEqual:JSON.stringify(r.raw)===JSON.stringify(seen.get(key).raw)});
    else seen.set(key,r);
  }
  const variantById = new Map();
  expected.rows.forEach(r=>{if(!variantById.has(r.id))variantById.set(r.id,new Set());if(r.variant)variantById.get(r.id).add(r.variant);});
  const totals = {};
  findings.forEach(f=>{totals[f.kind]=(totals[f.kind]||0)+1;});
  return { financialConsistency:consistency, findings, findingCounts:totals, duplicateSignatures,
    duplicateCandidateValue:duplicateSignatures.reduce((s,r)=>s+r.value,0),
    unusedCatalogIds:expected.catalog.filter(c=>!used.has(c.id)).map(c=>c.id),
    identifiersWithMultipleBindingVariants:[...variantById].filter(([,v])=>v.has('Bìa cứng')&&v.has('Bìa mềm')).map(([id,variants])=>({id,title:byId.get(id)?.title,variants:[...variants]})),
    invalidDateIncludedValue:expected.rows.filter(r=>!r.date&&r.disposition==='INCLUDED').reduce((s,r)=>s+r.lineAmount,0),
    unlinkedIncludedValue:expected.rows.filter(r=>!r.catalogId&&r.disposition==='INCLUDED').reduce((s,r)=>s+r.lineAmount,0),
  };
}
export function isValidIsbn13(code) {
  const digits = String(code ?? '').replace(/[\s-]/g, '');
  if (!/^\d{13}$/.test(digits)) return false;
  let sum = 0;
  for (let i = 0; i < 12; i++) sum += Number(digits[i]) * (i % 2 === 0 ? 1 : 3);
  return (10 - (sum % 10)) % 10 === Number(digits[12]);
}

export function extractIndependentScenarios(files, expected, diagnosis) {
  const channelByFile = Object.fromEntries(
    Object.entries(schemas).filter(([, s]) => s.channel).map(([fn, s]) => [fn, s.channel])
  );
  const catalogById = new Map(expected.catalog.map(c => [c.id, c]));
  const orderCounts = new Map();
  for (const r of expected.rows) {
    const ch = channelByFile[r.fileName];
    const key = `${ch}::${r.order}`;
    orderCounts.set(key, (orderCounts.get(key) || 0) + 1);
  }
  const dupSet = new Set();
  for (const d of diagnosis.duplicateSignatures) {
    dupSet.add(`${d.fileName}:${d.firstRow}`);
    dupSet.add(`${d.fileName}:${d.sourceRow}`);
  }
  const annotations = [];
  const seen = new Set();
  const pushAnn = (kenh, sourceFile, maDon, sourceRow, code, category, detail) => {
    const k = `${kenh}::${maDon}::${sourceRow}::${code}`;
    if (seen.has(k)) return;
    seen.add(k);
    annotations.push({ kenh, sourceFile, maDon: String(maDon), sourceRow, code, category, detail });
  };
  for (const r of expected.rows) {
    const ch = channelByFile[r.fileName];
    if (/^\d{16,}$/.test(r.order) && !Number.isSafeInteger(Number(r.order))) {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'unsafe_numeric_order_id',
        'Mã đơn dài vượt 53-bit IEEE 754',
        `Mã đơn ${r.order} (${r.order.length} chữ số) phải giữ dạng chuỗi văn bản để tránh mất chữ số cuối`);
    }
    if ((orderCounts.get(`${ch}::${r.order}`) || 0) > 1) {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'duplicate_order_id',
        'Đơn nhiều dòng / lặp mã đơn',
        `Mã đơn xuất hiện ${orderCounts.get(`${ch}::${r.order}`)} dòng trong nguồn ${ch}`);
    }
    if (dupSet.has(`${r.fileName}:${r.sourceRow}`)) {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'possible_duplicate',
        'Nghi trùng lặp khóa yếu',
        'Trùng chữ ký (Mã đơn, Sản phẩm, Ngày, SL, Đơn giá, Trạng thái) khi thiếu khóa dòng mạnh');
    }
    if (r.expectedMatchStatus === 'UNRESOLVED') {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'combo_variant_unresolved',
        'Biến thể Combo chưa liên kết',
        'Biến thể Combo không tương thích danh mục sách lẻ; giữ UNRESOLVED theo quy tắc hợp đồng');
    }
    if (r.disposition === 'CANCELLED' || r.disposition === 'UNCONFIRMED_STATUS') {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'special_order_status',
        'Nghiệp vụ trạng thái đơn hàng',
        `Trạng thái "${r.status}" (${r.disposition}), không cộng vào giá trị bán đủ điều kiện`);
    }
    if (r.ambiguousDate) {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'ambiguous_date',
        'Ngày mơ hồ định dạng DD/MM vs MM/DD',
        `Ngày nguồn "${r.rawDate}" có ngày <= 12 và tháng <= 12, khác nhau`);
    }
    if (r.id && /^\d{13}$/.test(r.id) && !isValidIsbn13(r.id)) {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'invalid_isbn_checksum',
        'Mã định danh sai checksum',
        `ISBN-13 "${r.id}" không thỏa mãn chữ số kiểm tra mod-10`);
    }
    const cat = r.catalogId ? catalogById.get(r.catalogId) : null;
    const listPrice = cat ? numeric(cat.listPrice) : null;
    if (r.price === 0) {
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'price_anomaly',
        'Bất thường giá bán (0 đồng)',
        listPrice ? `Đơn giá 0 đ so với giá bìa ${listPrice.toLocaleString('en-US')} đ` : 'Đơn giá bằng 0');
    } else if (listPrice > 0 && r.price !== null && Math.abs(r.price - listPrice) / listPrice > 0.3) {
      const pct = Math.round(((r.price - listPrice) / listPrice) * 100);
      pushAnn(ch, r.fileName, r.order, r.sourceRow, 'price_anomaly',
        'Chênh lệch giá so với giá bìa',
        `Giá bán ${r.price.toLocaleString('en-US')} đ lệch ${pct > 0 ? '+' : ''}${pct}% so với giá bìa ${listPrice.toLocaleString('en-US')} đ`);
    }
  }
  return annotations;
}

export function readSources(customDir = sourceDir) {
  return Object.keys(schemas).sort().map(fileName => {
    const resolvedPath = path.resolve(customDir, fileName);
    const data = fs.readFileSync(resolvedPath);
    const wb = XLSX.read(data, { type: 'buffer', cellDates: false });
    const sheet = wb.Sheets[wb.SheetNames[0]];
    const [headers, ...dataRows] = XLSX.utils.sheet_to_json(sheet, { header: 1, defval: '', raw: true });
    return { fileName, resolvedPath, sha256: crypto.createHash('sha256').update(data).digest('hex'),
      sheets: wb.SheetNames.map(name => ({ name, range: wb.Sheets[name]['!ref'] })), headers, dataRows };
  });
}
if (process.argv.includes('--inspect')) {
  console.log(JSON.stringify(readSources().map(f => ({ ...f, dataRows: f.dataRows.slice(0, 3), rowCount: f.dataRows.length })), null, 2));
}
if (process.argv.includes('--profile')) {
  for (const f of readSources()) {
    const fields = f.headers.map((header, i) => {
      const values = f.dataRows.map(r => r[i]);
      const filled = values.filter(v => v !== '' && v != null);
      const histogram = {};
      filled.forEach(v => { const key = typeof v === 'number' ? 'number' : typeof v; histogram[key] = (histogram[key] || 0) + 1; });
      const distinct = [...new Set(filled.map(String))];
      return { header, filled: filled.length, types: histogram, distinct: distinct.length,
        sample: /status|trạng thái|variation|phân loại|unit price|ưu đãi|subtotal|ngày|date|time/i.test(header) ? distinct.slice(0, 18) : distinct.slice(0, 2) };
    });
    console.log(JSON.stringify({ file: f.fileName, fields }, null, 2));
  }
}
