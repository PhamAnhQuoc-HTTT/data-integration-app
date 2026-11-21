// Keep matcher predictions and owner scenario answers out of blind packets.
export function createBlindReviewRows(sourceRows) {
  const ids = new Set();
  return sourceRows.map(row => {
    if (!row.recordId || ids.has(row.recordId)) throw new Error('Nguồn cần recordId duy nhất.');
    ids.add(row.recordId);
    return { recordId: row.recordId, sourceFile: row.sourceFile, sourceRow: row.sourceRow,
      orderIdForTraceOnly: row.orderId, observed: { ...row.raw },
      decision: null, expectedEntityId: null, evidence: [], notes: '', reviewedAt: null };
  });
}

const CLASSES = ['MATCH', 'NO_MATCH', 'UNDETERMINED'];

function indexPacket(packet) {
  const rows = new Map();
  for (const row of packet.rows || []) {
    if (!row.recordId || rows.has(row.recordId)) throw new Error('Review cần recordId duy nhất.');
    if (row.decision != null && !CLASSES.includes(row.decision)) throw new Error('Quyết định review không hợp lệ.');
    if (row.decision === 'MATCH' && !row.expectedEntityId) throw new Error('MATCH cần ID đích.');
    if (['NO_MATCH', 'UNDETERMINED'].includes(row.decision) && row.expectedEntityId != null) throw new Error('NO_MATCH/UNDETERMINED không có ID đích.');
    rows.set(row.recordId, row);
  }
  return rows;
}

function indexReviewPackets(a, b) {
  if (!a?.reviewerId?.trim() || !b?.reviewerId?.trim() || a.reviewerId.trim() === b.reviewerId.trim()) {
    throw new Error('Cần hai mã người duyệt khác nhau.');
  }
  const left = indexPacket(a), right = indexPacket(b);
  if (left.size !== right.size || [...left.keys()].some(key => !right.has(key))) {
    throw new Error('Hai người cần duyệt cùng tập recordId.');
  }
  return { left, right };
}

function isReviewReady(row) {
  return Boolean(
    row.decision
    && row.reviewedAt
    && !Number.isNaN(Date.parse(row.reviewedAt))
    && (row.decision === 'UNDETERMINED' ? row.notes?.trim() : Array.isArray(row.evidence) && row.evidence.length > 0)
  );
}

/** Agreement is a work queue, never automatic approval or proof of truth. */
export function compareIndependentReviews(a, b) {
  const { left, right } = indexReviewPackets(a, b);
  return [...left].map(([recordId, first]) => {
    const second = right.get(recordId);
    const completed = isReviewReady(first) && isReviewReady(second);
    const same = first.decision === second.decision && first.expectedEntityId === second.expectedEntityId;
    return {
      recordId,
      status: !completed ? 'PENDING_REVIEW' : same ? 'AGREED_NEEDS_ADJUDICATION' : 'DISAGREEMENT',
      reviewStatus: 'PENDING',
      a: first.decision,
      b: second.decision,
    };
  });
}

/** Compute inter-annotator agreement across completed independent reviews. */
export function computeInterAnnotatorAgreement(a, b) {
  const { left, right } = indexReviewPackets(a, b);
  const confusionMatrix = Object.fromEntries(
    CLASSES.map(r => [r, Object.fromEntries(CLASSES.map(c => [c, 0]))])
  );
  const countA = Object.fromEntries(CLASSES.map(c => [c, 0]));
  const countB = Object.fromEntries(CLASSES.map(c => [c, 0]));

  let completedBoth = 0;
  let decisionAgreedCount = 0;
  let agreedExactCount = 0;

  for (const [recordId, first] of left) {
    const second = right.get(recordId);
    if (!isReviewReady(first) || !isReviewReady(second)) continue;
    completedBoth++;
    confusionMatrix[first.decision][second.decision]++;
    countA[first.decision]++;
    countB[second.decision]++;
    if (first.decision === second.decision) {
      decisionAgreedCount++;
      if (first.expectedEntityId === second.expectedEntityId) agreedExactCount++;
    }
  }

  const totalRows = left.size;
  const pendingCount = totalRows - completedBoth;
  const disagreementCount = completedBoth - agreedExactCount;
  const decisionRawAgreement = completedBoth > 0 ? decisionAgreedCount / completedBoth : null;
  const exactEntityAgreement = completedBoth > 0 ? agreedExactCount / completedBoth : null;

  let cohensKappa = null;
  if (completedBoth > 0) {
    const po = decisionAgreedCount / completedBoth;
    const pe = CLASSES.reduce((sum, cls) => sum + (countA[cls] / completedBoth) * (countB[cls] / completedBoth), 0);
    if (Math.abs(1 - pe) >= 1e-12) cohensKappa = (po - pe) / (1 - pe);
  }

  return {
    totalRows,
    completedBoth,
    pendingCount,
    agreedExactCount,
    disagreementCount,
    decisionRawAgreement,
    exactEntityAgreement,
    cohensKappa,
    confusionMatrix,
  };
}
