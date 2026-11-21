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
