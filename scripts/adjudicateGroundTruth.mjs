import fs from 'node:fs';
import path from 'node:path';
import { createServer } from 'vite';

function parseArgs(argv) {
  let dir = 'outputs/paper-gt-2026-10-28';
  let force = false;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--dir' && argv[i + 1]) {
      dir = argv[i + 1];
      i++;
    } else if (argv[i] === '--force') {
      force = true;
    }
  }
  return { dir, force };
}

function countCompleted(packet) {
  const rows = packet?.rows || [];
  return rows.filter(row => Boolean(
    row.decision
    && row.reviewedAt
    && !Number.isNaN(Date.parse(row.reviewedAt))
    && (row.decision === 'UNDETERMINED' ? row.notes?.trim() : Array.isArray(row.evidence) && row.evidence.length > 0)
  )).length;
}

const { dir, force } = parseArgs(process.argv.slice(2));
const packetAPath = path.join(dir, 'reviewer-A.json');
const packetBPath = path.join(dir, 'reviewer-B.json');

if (!fs.existsSync(packetAPath) || !fs.existsSync(packetBPath)) {
  console.error(JSON.stringify({ status: 'MISSING_PACKETS', directory: dir }, null, 2));
  process.exit(1);
}

const packetA = JSON.parse(fs.readFileSync(packetAPath, 'utf8'));
const packetB = JSON.parse(fs.readFileSync(packetBPath, 'utf8'));

if (!packetA?.reviewerId?.trim() || !packetB?.reviewerId?.trim()) {
  console.log(JSON.stringify({
    status: 'PENDING_ANNOTATOR_INPUT',
    directory: dir,
    totalRows: Math.max(packetA?.rows?.length || 0, packetB?.rows?.length || 0),
    completedA: countCompleted(packetA),
    completedB: countCompleted(packetB),
    reviewerIdA: packetA?.reviewerId || null,
    reviewerIdB: packetB?.reviewerId || null,
    message: 'Chưa có đủ thông tin gán nhãn (reviewerId đang trống). Vui lòng hoàn thành nhãn độc lập trước khi sinh hàng đợi phân xử.',
  }, null, 2));
  process.exit(0);
}

const outPath = path.join(dir, 'adjudication_queue.json');
if (fs.existsSync(outPath) && !force) {
  console.error(`Tệp ${outPath} đã tồn tại; dùng --force nếu thực sự muốn ghi đè hàng đợi phân xử.`);
  process.exit(1);
}

const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });
try {
  const { compareIndependentReviews, computeInterAnnotatorAgreement } = await server.ssrLoadModule('/src/research/reviewPackets.js');
  const comparisons = compareIndependentReviews(packetA, packetB);
  const agreementSummary = computeInterAnnotatorAgreement(packetA, packetB);

  const mapA = new Map(packetA.rows.map(r => [r.recordId, r]));
  const mapB = new Map(packetB.rows.map(r => [r.recordId, r]));

  const enrich = item => {
    const a = mapA.get(item.recordId);
    const b = mapB.get(item.recordId);
    return {
      recordId: item.recordId,
      sourceFile: a?.sourceFile || null,
      sourceRow: a?.sourceRow || null,
      observed: a?.observed || null,
      status: item.status,
      reviewStatus: 'PENDING',
      reviewerA: {
        reviewerId: packetA.reviewerId,
        decision: a?.decision ?? null,
        expectedEntityId: a?.expectedEntityId ?? null,
        evidence: a?.evidence ?? [],
        notes: a?.notes ?? '',
        reviewedAt: a?.reviewedAt ?? null,
      },
      reviewerB: {
        reviewerId: packetB.reviewerId,
        decision: b?.decision ?? null,
        expectedEntityId: b?.expectedEntityId ?? null,
        evidence: b?.evidence ?? [],
        notes: b?.notes ?? '',
        reviewedAt: b?.reviewedAt ?? null,
      },
      adjudication: {
        finalDecision: null,
        finalExpectedEntityId: null,
        adjudicatedBy: null,
        adjudicationEvidence: [],
        adjudicationNotes: '',
        adjudicatedAt: null,
      },
    };
  };

  const disagreements = comparisons.filter(c => c.status === 'DISAGREEMENT').map(enrich);
  const agreedNeedsAdjudication = comparisons.filter(c => c.status === 'AGREED_NEEDS_ADJUDICATION').map(enrich);
  const pendingReview = comparisons.filter(c => c.status === 'PENDING_REVIEW').map(enrich);

  const output = {
    schemaVersion: 'adjudication-queue-v1',
    generatedAt: new Date().toISOString(),
    directory: dir,
    reviewStatus: 'PENDING',
    reviewerAId: packetA.reviewerId,
    reviewerBId: packetB.reviewerId,
    agreementSummary,
    disagreements,
    agreedNeedsAdjudication,
    pendingReview,
  };

  fs.writeFileSync(outPath, JSON.stringify(output, null, 2), force ? undefined : { flag: 'wx' });
  console.log(JSON.stringify({
    status: 'ADJUDICATION_QUEUE_GENERATED',
    outputPath: outPath,
    reviewStatus: 'PENDING',
    agreementSummary,
  }, null, 2));
} finally {
  await server.close();
}

