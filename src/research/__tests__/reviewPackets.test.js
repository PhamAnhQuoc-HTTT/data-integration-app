import { describe, expect, it } from 'vitest';
import { createBlindReviewRows, compareIndependentReviews, computeInterAnnotatorAgreement } from '../reviewPackets';

describe('independent human annotation packets', () => {
  it('removes suggestions/annotations and never prefills an answer from the audit', () => {
    const [row] = createBlindReviewRows([{ recordId: 'Q1', sourceFile: 'orders.xlsx', sourceRow: 2, raw: { title: 'Book' },
      annotations: [{ scenario: 'no_match' }], matched: { id: 'C1' }, expected: { canonicalEntityId: 'C1' } }]);
    expect(row).toMatchObject({ observed: { title: 'Book' }, decision: null, expectedEntityId: null, evidence: [] });
    expect(row).not.toHaveProperty('annotations');
    expect(row).not.toHaveProperty('matched');
  });
  it('requires independent reviewer IDs and matching record sets, and does not approve agreement', () => {
    const rows = [{ recordId: 'Q1', decision: 'MATCH', expectedEntityId: 'C1', evidence: ['publisher snapshot'], reviewedAt: '2026-10-28T10:00:00+07:00' }];
    const a = { reviewerId: 'A', rows }, b = { reviewerId: 'B', rows };
    expect(compareIndependentReviews(a, b)).toEqual([{ recordId: 'Q1', status: 'AGREED_NEEDS_ADJUDICATION', reviewStatus: 'PENDING', a: 'MATCH', b: 'MATCH' }]);
    expect(() => compareIndependentReviews(a, a)).toThrow();
    expect(() => compareIndependentReviews(a, { reviewerId: 'B', rows: [] })).toThrow('cùng tập');
    expect(compareIndependentReviews(a, { reviewerId: 'B', rows: [{ ...rows[0], evidence: [] }] })[0].status).toBe('PENDING_REVIEW');
    expect(compareIndependentReviews(a, { reviewerId: 'B', rows: [{ ...rows[0], decision: 'NO_MATCH', expectedEntityId: null }] })[0].status).toBe('DISAGREEMENT');
  });

  it('computes multi-class Cohen kappa and distinguishes single-class null, entity mismatch, and pending rows', () => {
    const t = '2026-10-28T10:00:00+07:00';
    const ev = [{ source: 'catalog', location: 'r2', reason: 'checked' }];

    // 1. Single-class 100% agreement -> cohensKappa is null (avoids 0/0 NaN)
    const singleRows = [{ recordId: 'Q1', decision: 'MATCH', expectedEntityId: 'C1', evidence: ev, reviewedAt: t }];
    expect(computeInterAnnotatorAgreement({ reviewerId: 'A', rows: singleRows }, { reviewerId: 'B', rows: singleRows })).toMatchObject({
      totalRows: 1,
      completedBoth: 1,
      pendingCount: 0,
      agreedExactCount: 1,
      disagreementCount: 0,
      decisionRawAgreement: 1,
      exactEntityAgreement: 1,
      cohensKappa: null,
    });

    // 2. Multi-class with pending row (kappa = 5/9)
    const packetA = {
      reviewerId: 'Quoc',
      rows: [
        { recordId: 'R1', decision: 'MATCH', expectedEntityId: 'C1', evidence: ev, reviewedAt: t },
        { recordId: 'R2', decision: 'MATCH', expectedEntityId: 'C2', evidence: ev, reviewedAt: t },
        { recordId: 'R3', decision: 'NO_MATCH', expectedEntityId: null, evidence: ev, reviewedAt: t },
        { recordId: 'R4', decision: 'MATCH', expectedEntityId: 'C3', evidence: ev, reviewedAt: t },
        { recordId: 'R5', decision: null, expectedEntityId: null, evidence: [], reviewedAt: null },
      ],
    };
    const packetB = {
      reviewerId: 'Huy',
      rows: [
        { recordId: 'R1', decision: 'MATCH', expectedEntityId: 'C1', evidence: ev, reviewedAt: t },
        { recordId: 'R2', decision: 'MATCH', expectedEntityId: 'C2', evidence: ev, reviewedAt: t },
        { recordId: 'R3', decision: 'NO_MATCH', expectedEntityId: null, evidence: ev, reviewedAt: t },
        { recordId: 'R4', decision: 'UNDETERMINED', expectedEntityId: null, evidence: [], notes: 'missing binding', reviewedAt: t },
        { recordId: 'R5', decision: 'NO_MATCH', expectedEntityId: null, evidence: ev, reviewedAt: t },
      ],
    };
    const stats = computeInterAnnotatorAgreement(packetA, packetB);
    expect(stats.totalRows).toBe(5);
    expect(stats.completedBoth).toBe(4);
    expect(stats.pendingCount).toBe(1);
    expect(stats.agreedExactCount).toBe(3);
    expect(stats.disagreementCount).toBe(1);
    expect(stats.decisionRawAgreement).toBeCloseTo(0.75, 8);
    expect(stats.exactEntityAgreement).toBeCloseTo(0.75, 8);
    expect(stats.cohensKappa).toBeCloseTo(5 / 9, 8);
    expect(stats.confusionMatrix.MATCH.UNDETERMINED).toBe(1);

    // 3. Same decision MATCH but different expectedEntityId -> decisionRawAgreement=1, exactEntityAgreement=0.5
    const diffEntity = computeInterAnnotatorAgreement(
      {
        reviewerId: 'Quoc',
        rows: [
          { recordId: 'X1', decision: 'MATCH', expectedEntityId: 'C1', evidence: ev, reviewedAt: t },
          { recordId: 'X2', decision: 'NO_MATCH', expectedEntityId: null, evidence: ev, reviewedAt: t },
        ],
      },
      {
        reviewerId: 'Huy',
        rows: [
          { recordId: 'X1', decision: 'MATCH', expectedEntityId: 'C2', evidence: ev, reviewedAt: t },
          { recordId: 'X2', decision: 'NO_MATCH', expectedEntityId: null, evidence: ev, reviewedAt: t },
        ],
      }
    );
    expect(diffEntity.decisionRawAgreement).toBe(1);
    expect(diffEntity.exactEntityAgreement).toBe(0.5);
    expect(diffEntity.disagreementCount).toBe(1);
    expect(diffEntity.cohensKappa).toBe(1);
  });
});
