import fs from 'node:fs';
import path from 'node:path';
import XLSX from 'xlsx';
import { createServer } from 'vite';
import { auditGroundTruth } from './auditGroundTruth.mjs';

const out = 'outputs/paper-gt-2026-10-28';
const targets = ['reviewer-A.json', 'reviewer-B.json', 'catalog-evidence.json', 'manifest.json'];
if (targets.some(file => fs.existsSync(path.join(out, file)))) throw new Error('Gói review đã tồn tại; không ghi đè nhãn của người duyệt. Chọn thư mục phiên bản mới trong script trước khi tạo lại.');
const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });
try {
  const { createBlindReviewRows } = await server.ssrLoadModule('/src/research/reviewPackets.js');
  const audit = auditGroundTruth({ sourceDir: 'sample-data' });
  const masterFile = audit.sourceHashes.at(-1).file;
  const workbook = XLSX.read(fs.readFileSync(masterFile), { type: 'buffer' });
  const [headers, ...data] = XLSX.utils.sheet_to_json(workbook.Sheets[workbook.SheetNames[0]], { header: 1, defval: '' });
  const codeColumn = headers.indexOf('ISBN-13');
  if (codeColumn < 0) throw new Error('Cần khai báo cột mã Catalog.');
  const catalog = data.map((row, i) => ({ canonicalEntityId: `ID:${String(row[codeColumn]).replace(/[\s-]/g, '').toUpperCase()}`,
    sourceRow: i + 2, observed: Object.fromEntries(headers.map((header, column) => [header, row[column]])),
    identityEvidenceStatus: 'CATALOG_RECORD_UNVERIFIED_EDITION', references: [] }));
  const packet = { schemaVersion: 'paper-blind-review-v1', protocol: 'paper-protocol-v1-DRAFT-2026-10-28',
    identityLevel: 'CATALOG_RECORD_UNTIL_EDITION_EVIDENCE_IS_ADJUDICATED', reviewStatus: 'DRAFT', reviewerId: null,
    sourceHashes: audit.sourceHashes, rows: createBlindReviewRows(audit.reviewRows) };
  fs.mkdirSync(out, { recursive: true });
  for (const role of ['A', 'B']) fs.writeFileSync(path.join(out, `reviewer-${role}.json`), JSON.stringify({ ...packet, reviewerRole: role }, null, 2), { flag: 'wx' });
  fs.writeFileSync(path.join(out, 'catalog-evidence.json'), JSON.stringify({ sourceFile: masterFile, records: catalog }, null, 2), { flag: 'wx' });
  fs.writeFileSync(path.join(out, 'manifest.json'), JSON.stringify({ schemaVersion: packet.schemaVersion, protocol: packet.protocol,
    queryCount: packet.rows.length, catalogCount: catalog.length, approvedLabels: 0, sourceHashes: audit.sourceHashes,
    note: 'Both packets intentionally omit scenario annotations, predictions and expected links. Human identities/evidence/adjudication remain required.' }, null, 2), { flag: 'wx' });
  console.log(JSON.stringify({ directory: out, queriesPerReviewer: packet.rows.length, catalogRecords: catalog.length, approvedLabels: 0 }, null, 2));
} finally { await server.close(); }
