import { normalizeIdCode } from './normalize';
import { sourceKey } from './crosswalk';
import { csvCell } from './exportData';

// A source-exclusive catalog entry is a retained source record, not a match proposal.
export function getReviewCandidate(row) {
  const original = row.original || row;
  return original.matchStatus === 'NEEDS_CONFIRMATION' ? original.matched || null : null;
}

export function reconciliationCounts(rows, decisions) {
  const proposals = rows.filter(getReviewCandidate);
  return {
    pending: proposals.filter(row => !decisions.has(row.rowIndex)).length,
    reviewed: proposals.filter(row => decisions.has(row.rowIndex)).length,
    unlinked: rows.length - proposals.length,
  };
}

/** Build a structured JSON audit log for a HITL verification session. */
export function buildHitlSessionAudit(pendingConfirmations = [], decisions = new Map(), config = {}, meta = {}) {
  const proposals = (pendingConfirmations || []).filter(getReviewCandidate);
  const counts = reconciliationCounts(pendingConfirmations || [], decisions || new Map());
  const exportedAtMs = Number.isFinite(meta.exportedAtMs) ? meta.exportedAtMs : Date.now();
  const decisionRecords = [];

  for (const item of proposals) {
    const entry = decisions?.get?.(item.rowIndex);
    if (!entry) continue;
    const original = item.original || item;
    const candidate = getReviewCandidate(item);
    decisionRecords.push({
      rowIndex: item.rowIndex,
      recordId: item.recordId || original.recordId || null,
      sourceRow: item.__sourceRow ?? original.__sourceRow ?? null,
      sourceName: item.nguon || original.__sourceName || null,
      orderId: item.ma_don || null,
      sourceCode: original.__raw_ma_dinh_danh || original.ma_dinh_danh || null,
      sourceTitle: original.__raw_ten_sp || original.ten_sp || null,
      sourceVariant: original.phan_loai || null,
      candidateEntityId: candidate?.canonicalEntityId || null,
      candidateCode: candidate?.ma_dinh_danh || null,
      candidateTitle: candidate?.ten_sp || null,
      candidateVariant: candidate?.phan_loai || null,
      matchScore: Number.isFinite(item.matchScore) ? item.matchScore : null,
      matchReason: item.matchReason || null,
      decision: entry.decision,
      revisionCount: Number.isFinite(entry.revisionCount) ? entry.revisionCount : 1,
      decidedAt: entry.decidedAt || null,
      decidedAtMs: Number.isFinite(entry.decidedAtMs) ? entry.decidedAtMs : null,
    });
  }

  const timestamps = decisionRecords.map(r => r.decidedAtMs).filter(Number.isFinite);
  const startMs = Number.isFinite(meta.sessionStartedAtMs)
    ? meta.sessionStartedAtMs
    : timestamps.length > 0
      ? Math.min(...timestamps)
      : null;
  const endMs = Number.isFinite(meta.exportedAtMs)
    ? meta.exportedAtMs
    : timestamps.length > 0
      ? Math.max(...timestamps)
      : null;
  const elapsedSeconds = Number.isFinite(startMs) && Number.isFinite(endMs)
    ? Number((Math.max(0, endMs - startMs) / 1000).toFixed(2))
    : null;
  const avgSecondsPerDecision = elapsedSeconds !== null && decisionRecords.length > 0
    ? Number((elapsedSeconds / decisionRecords.length).toFixed(2))
    : null;

  return {
    schemaVersion: 'hitl-session-audit-v1',
    methodologyNote: 'Biên bản quyết định vận hành sau HITL (Post-HITL operational log); chỉ bao gồm các dòng NEEDS_CONFIRMATION có ứng viên đề xuất, không thay thế bộ nhãn Ground Truth mù độc lập.',
    exportedAt: new Date(exportedAtMs).toISOString(),
    thresholds: {
      fuzzyConfirmThreshold: config?.fuzzyConfirmThreshold ?? null,
      fuzzyHighThreshold: config?.fuzzyHighThreshold ?? null,
    },
    summary: {
      totalProposals: proposals.length,
      pendingCount: counts.pending,
      reviewedCount: counts.reviewed,
      acceptedCount: decisionRecords.filter(r => r.decision === 'ACCEPT').length,
      rejectedCount: decisionRecords.filter(r => r.decision === 'REJECT').length,
      unlinkedRetainedCount: counts.unlinked,
      elapsedSeconds,
      avgSecondsPerDecision,
    },
    decisions: decisionRecords,
  };
}

/**
 * Extract unambiguous, catalog-verified Crosswalk entries from accepted HITL
 * decisions so SME operators can reuse them in the next reconciliation period.
 */
export function buildLearnedCrosswalkEntries(
  pendingConfirmations = [],
  decisions = new Map(),
  existingCrosswalk = [],
  catalog = [],
) {
  const rawCatalogIds = new Set(
    (catalog || [])
      .map(c => normalizeIdCode(c?.ma_dinh_danh))
      .filter(Boolean),
  );
  const catalogIds = rawCatalogIds.size > 0 ? rawCatalogIds : null;

  const existingList = Array.isArray(existingCrosswalk) ? existingCrosswalk : [];
  const merged = new Map();
  const globalMap = new Map();

  for (const entry of existingList) {
    const internal_code = normalizeIdCode(entry?.internal_code);
    const standard_code = normalizeIdCode(entry?.standard_code || entry?.isbn);
    if (!internal_code || !standard_code) continue;
    const source = entry?.source ? String(entry.source).trim() : '';
    const key = JSON.stringify([sourceKey(source), internal_code]);
    merged.set(key, { internal_code, standard_code, ...(source ? { source } : {}) });
    if (!source) globalMap.set(internal_code, standard_code);
  }

  const candidateBuckets = new Map();
  const proposals = (pendingConfirmations || []).filter(getReviewCandidate);

  for (const item of proposals) {
    if (decisions?.get?.(item.rowIndex)?.decision !== 'ACCEPT') continue;
    const original = item.original || item;
    const candidate = getReviewCandidate(item);
    const internal_code = normalizeIdCode(original.__raw_ma_dinh_danh || original.ma_dinh_danh);
    const standard_code = normalizeIdCode(candidate?.ma_dinh_danh);
    if (!internal_code || !standard_code || internal_code === standard_code) continue;
    if (catalogIds && !catalogIds.has(standard_code)) continue;

    const source = String(item.nguon || original.__sourceName || '').trim();
    const key = JSON.stringify([sourceKey(source), internal_code]);
    if (!candidateBuckets.has(key)) {
      candidateBuckets.set(key, { internal_code, source, targets: new Set() });
    }
    candidateBuckets.get(key).targets.add(standard_code);
  }

  let newCount = 0;
  let conflictCount = 0;

  for (const [key, bucket] of candidateBuckets.entries()) {
    if (bucket.targets.size !== 1) {
      conflictCount++;
      continue;
    }
    const [targetCode] = bucket.targets;
    const existing = merged.get(key);
    const globalTarget = globalMap.get(bucket.internal_code);
    if ((existing && existing.standard_code !== targetCode) || (globalTarget && globalTarget !== targetCode)) {
      conflictCount++;
      continue;
    }
    if (existing && existing.standard_code === targetCode) continue;

    merged.set(key, {
      internal_code: bucket.internal_code,
      standard_code: targetCode,
      ...(bucket.source ? { source: bucket.source } : {}),
    });
    newCount++;
  }

  const entries = [...merged.values()];
  const headerLine = ['internal_code', 'standard_code', 'source'].map(csvCell).join(',');
  const dataLines = entries.map(e => [e.internal_code, e.standard_code, e.source || ''].map(csvCell).join(','));
  const csvText = [headerLine, ...dataLines].join('\r\n');

  return {
    entries,
    newCount,
    existingCount: existingList.length,
    conflictCount,
    csvText,
  };
}
