import fs from 'node:fs';
import XLSX from 'xlsx';
import { createServer } from 'vite';
import { readSources, schemas } from './auditHuyData.mjs';

const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });
try {
  const { detectFields } = await server.ssrLoadModule('/src/logic/fieldMapping.js');
  const { runPipeline } = await server.ssrLoadModule('/src/logic/pipeline.js');
  const { buildInventoryProposal } = await server.ssrLoadModule('/src/logic/inventory.js');
  const { getExportData } = await server.ssrLoadModule('/src/logic/exportData.js');
  const { getReportTables } = await server.ssrLoadModule('/src/logic/reportExport.js');
  const files = readSources().map(f => ({ ...f, mapping: detectFields(f.headers), channelLabel: schemas[f.fileName].channel }));
  const catalog = files.find(f => !f.channelLabel), orders = files.filter(f => f.channelLabel);
  const result = runPipeline(orders, catalog);
  const stockColumn = catalog.headers.indexOf('SL'); // Owner specified this as opening stock.
  const inventory = buildInventoryProposal(result, catalog, stockColumn);
  const data = getExportData(result), tables = getReportTables(result);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, XLSX.utils.aoa_to_sheet([data.headers, ...data.rows]), 'Ket_Qua_Tich_Hop');
  for (const table of tables) XLSX.utils.book_append_sheet(wb, XLSX.utils.aoa_to_sheet([table.headers, ...table.rows]), table.name);
  const reread = XLSX.read(XLSX.write(wb, { type: 'buffer', bookType: 'xlsx' }), { type: 'buffer' });
  const exportedRows = XLSX.utils.sheet_to_json(reread.Sheets.Ket_Qua_Tich_Hop, { header: 1, defval: '' });
  if (exportedRows.length !== result.integrated.length + 1) throw new Error('Export dropped rows.');
  if (!exportedRows.slice(1).every((row, i) => row[1] === result.integrated[i].ma_don)) throw new Error('Export changed order IDs.');
  const close = (a, b) => Math.abs(a - b) < 1e-6;
  const reports = result.businessReports;
  if (!close(reports.total, result.revenueTotal)
    || !close(reports.byProduct.reduce((s, r) => s + r.amount, 0) + reports.unallocatedProduct, reports.total)
    || !close(reports.byMonth.reduce((s, r) => s + r.amount, 0) + reports.unallocatedPeriod, reports.total)) throw new Error('Report reconciliation failed.');
  const summary = { policyVersion: result.runConfig.policyVersion, sourceHashes: files.map(f => ({ file: f.fileName, sha256: f.sha256 })),
    rows: result.integrated.length, linked: result.stats.matchedCount, pending: result.integrated.filter(r => r.matchStatus === 'NEEDS_CONFIRMATION').length,
    unlinked: result.integrated.filter(r => r.matchStatus === 'UNRESOLVED').length,
    revenueTotal: result.revenueTotal, businessReports: reports, governanceAudit: result.governanceAudit,
    dateValidity: result.integrated.reduce((counts, r) => { counts[r.dateValidity] = (counts[r.dateValidity] || 0) + 1; return counts; }, {}),
    inventory: inventory.summary, export: { columns: data.headers.length, rows: data.rows.length, sheetNames: reread.SheetNames, orderIdsPreserved: true },
    limitation: 'Functional and contract reconciliation only. Owner scenario annotations are not approved row-level Ground Truth; no real-data matching precision claimed.' };
  fs.mkdirSync('outputs/research-2026-10-26', { recursive: true });
  fs.writeFileSync('outputs/research-2026-10-26/huy_pipeline_verification.json', JSON.stringify(summary, null, 2));
  console.log(JSON.stringify({ rows: summary.rows, linked: summary.linked, pending: summary.pending, unlinked: summary.unlinked,
    revenueTotal: summary.revenueTotal, dateValidity: summary.dateValidity, unallocatedProduct: reports.unallocatedProduct,
    unallocatedPeriod: reports.unallocatedPeriod, inventory: summary.inventory, export: summary.export }, null, 2));
} finally { await server.close(); }
