import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const runtimeModules = process.argv[2];
const runtimeRequire = createRequire(path.join(path.resolve(runtimeModules), '../package.json'));
const { Workbook, SpreadsheetFile } = await import(pathToFileURL(runtimeRequire.resolve('@oai/artifact-tool')).href);
const out = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const line = (order, title, sku = '', status = 'Hoàn thành', variant = '') =>
  [order, '2026-10-09', title, sku, 1, 100000, status, 'POS', variant];
export const tables = [
  {
    name: 'Danh_Muc_HITL_Demo.xlsx',
    headers: ['ISBN', 'Tên sản phẩm', 'Giá chuẩn'],
    rows: [
      ['9780306406157', 'Nhà Giả Kim', 100000],
      ['9786040000001', 'Doraemon - Tập 1', 25000],
      ['9786040000002', 'Những Bài Học Kỹ Năng Sống Và Làm Việc Hiệu Quả A', 80000],
      ['9786040000003', 'Những Bài Học Kỹ Năng Sống Và Làm Việc Hiệu Quả B', 80000],
    ],
    widths: [24, 66, 20],
  },
  {
    name: 'Don_Hang_HITL_Demo.xlsx',
    headers: ['Mã đơn hàng', 'Ngày', 'Tên sản phẩm', 'Seller SKU', 'Số lượng', 'Đơn giá', 'Trạng thái', 'Kênh', 'Variation'],
    rows: [
      line('EXACT', 'Nhà Giả Kim', '9780306406157'),
      line('HIGH', 'Nha Gia Kim'),
      line('REVIEW', 'Nhà Giả K', 'LOCAL-REVIEW'),
      line('CANCELLED-REVIEW', 'Nhà Giả K', 'LOCAL-CANCELLED', 'Đã hủy'),
      line('UNKNOWN', 'Cẩm nang nuôi ong trên sao Hỏa', 'LOCAL-UNKNOWN'),
      line('ISBN-CONFLICT', 'Nhà Giả Kim', '9780306406164'),
      line('VOLUME-CONFLICT', 'Doraemon - Tập 2', 'LOCAL-VOLUME'),
      line('COMBO-CONFLICT', 'Nhà Giả Kim', 'LOCAL-COMBO', 'Hoàn thành', 'Combo'),
      line('TIE', 'Những Bài Học Kỹ Năng Sống Và Làm Việc Hiệu Quả C', 'LOCAL-TIE'),
    ],
    widths: [27, 17, 66, 24, 12, 18, 18, 12, 18],
  },
];
for (const table of tables) {
  const wb = Workbook.create();
  const sheet = wb.worksheets.add('Data');
  sheet.showGridLines = false;
  const values = [table.headers, ...table.rows];
  const range = sheet.getRangeByIndexes(0, 0, values.length, table.headers.length);
  range.values = values;
  range.format.font = { name: 'Arial', size: 11 };
  range.format.verticalAlignment = 'center';
  range.format.rowHeight = 40;
  range.format.wrapText = true;
  table.widths.forEach((width, i) => { sheet.getRangeByIndexes(0, i, values.length, 1).format.columnWidth = width; });
  sheet.getRangeByIndexes(0, 0, 1, table.headers.length).format = {
    fill: '#253858', font: { name: 'Arial', size: 11, bold: true, color: '#FFFFFF' },
    rowHeight: 32, horizontalAlignment: 'center', verticalAlignment: 'center',
  };
  const numericColumns = table.headers.length === 3 ? [2] : [4, 5];
  for (const c of numericColumns) sheet.getRangeByIndexes(1, c, table.rows.length, 1).setNumberFormat('#,##0');
  const idColumn = table.headers.length === 3 ? 0 : 3;
  // Values remain strings; explicit digit display also avoids scientific notation in previews.
  sheet.getRangeByIndexes(1, idColumn, table.rows.length, 1).setNumberFormat('0');
  sheet.getRangeByIndexes(1, idColumn, table.rows.length, 1).format.horizontalAlignment = 'left';
  sheet.getRangeByIndexes(1, 0, table.rows.length, 1).format.horizontalAlignment = 'left';
  wb.recalculate();
  console.log(table.name, (await wb.inspect({ kind: 'table', range: `Data!A1:${String.fromCharCode(64 + table.headers.length)}${values.length}`, tableMaxRows: 10, tableMaxCols: 9, maxChars: 1500 })).ndjson);
  console.log((await wb.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!', options: { useRegex: true, maxResults: 10 }, maxChars: 300 })).ndjson);
  const image = await wb.render({ sheetName: 'Data', autoCrop: 'all', scale: 1, format: 'png' });
  await fs.writeFile(path.join(out, table.name + '.png'), new Uint8Array(await image.arrayBuffer()));
  await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(out, table.name));
}
