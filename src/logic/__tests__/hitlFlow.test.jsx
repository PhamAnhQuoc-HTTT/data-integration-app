import { describe, it, expect } from 'vitest';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { runPipeline, applyManualDecisions } from '../pipeline';
import { detectFields } from '../fieldMapping';
import * as XLSX from 'xlsx';
import { buildHitlSessionAudit, buildLearnedCrosswalkEntries, getReviewCandidate, reconciliationCounts } from '../reconciliation';
import { parseCrosswalk } from '../crosswalk';
import { getExportData } from '../exportData';
import { HitlWorkbenchTab } from '../../components/tabs/HitlWorkbenchTab';

// Synthetic inputs deliberately cover uncertain proposals and genuinely unlinked books.
// These are functional test cases, not a real-data accuracy benchmark.
const catalogHeaders = ['ISBN', 'Tên sản phẩm', 'Giá chuẩn'];
const catalog = {
  fileName: 'Danh_muc_HITL_test.xlsx',
  mapping: detectFields(catalogHeaders),
  dataRows: [
    ['9780306406157', 'Nhà Giả Kim', 100000],
    ['9786040000001', 'Doraemon - Tập 1', 25000],
    ['9786040000002', 'Những Bài Học Kỹ Năng Sống Và Làm Việc Hiệu Quả A', 80000],
    ['9786040000003', 'Những Bài Học Kỹ Năng Sống Và Làm Việc Hiệu Quả B', 80000],
  ],
};
const headers = ['Order ID', 'Product Name', 'Seller SKU', 'Quantity', 'Unit Price', 'Status', 'Variation'];
const row = (order, title, sku = '', status = 'Completed', variant = '') =>
  [order, title, sku, 1, 100000, status, variant];
const source = {
  fileName: 'Don_hang_HITL_test.xlsx',
  mapping: detectFields(headers),
  dataRows: [
    row('EXACT', 'Nhà Giả Kim', '9780306406157'),
    row('HIGH', 'Nha Gia Kim'),
    row('REVIEW', 'Nhà Giả K', 'LOCAL-REVIEW'),
    row('CANCELLED-REVIEW', 'Nhà Giả K', 'LOCAL-CANCELLED', 'Cancelled'),
    row('UNKNOWN', 'Cẩm nang nuôi ong trên sao Hỏa', 'LOCAL-UNKNOWN'),
    row('ISBN-CONFLICT', 'Nhà Giả Kim', '9780306406164'),
    row('VOLUME-CONFLICT', 'Doraemon - Tập 2', 'LOCAL-VOLUME'),
    row('COMBO-CONFLICT', 'Nhà Giả Kim', 'LOCAL-COMBO', 'Completed', 'Combo'),
    row('TIE', 'Những Bài Học Kỹ Năng Sống Và Làm Việc Hiệu Quả C', 'LOCAL-TIE'),
  ],
};
const run = () => runPipeline([source], catalog);
const decide = (r, decision) => applyManualDecisions(r, new Map([[2, { decision }], [3, { decision }]]));
const html = (result, decisions = new Map()) => renderToStaticMarkup(
  <HitlWorkbenchTab pendingConfirmations={result.pendingConfirmations}
    manualConfirmations={decisions} onManualDecision={() => {}} config={result.runConfig} />,
);

describe('HITL end-to-end logic and rendered controls', () => {
  it('separates certain matches, uncertain proposals and unlinked records at default thresholds', () => {
    const result = run();
    expect(result.integrated.map(r => r.matchStatus)).toEqual([
      'MATCHED_EXACT', 'MATCHED_FUZZY_HIGH', 'NEEDS_CONFIRMATION', 'NEEDS_CONFIRMATION',
      'UNRESOLVED', 'UNRESOLVED', 'UNRESOLVED', 'UNRESOLVED', 'NEEDS_CONFIRMATION',
    ]);
    expect(result.integrated[2].matchScore).toBeGreaterThanOrEqual(70);
    expect(result.integrated[2].matchScore).toBeLessThan(90);
    expect(result.integrated[8].matchScore).toBeGreaterThanOrEqual(90);
    expect(reconciliationCounts(result.pendingConfirmations, new Map())).toEqual({ pending: 3, reviewed: 0, unlinked: 4 });
    console.info('HITL cases:', result.integrated.map(r => ({ order: r.ma_don, status: r.matchStatus, score: r.matchScore })));
  });

  it('does not invent a candidate or allow ACCEPT to link a genuinely unresolved row', () => {
    const initial = run();
    const attempted = applyManualDecisions(initial, new Map([[4, { decision: 'ACCEPT' }]]));
    for (const r of [initial, attempted]) {
      expect(r.integrated[4].matchStatus).toBe('UNRESOLVED');
      expect(r.integrated[4].matched).toBeNull();
      expect(getReviewCandidate(r.integrated[4])).toBeNull();
      expect(r.integrated[4].productKey).toContain('SOURCE:');
      expect(r.integrated[4].ten_sp).toBe(source.dataRows[4][1]);
    }
  });

  it('accepts proposals, updates links and exports, but never includes a cancelled sale', () => {
    const initial = run();
    const yes = decide(initial, 'ACCEPT');
    expect(yes.stats.matchedCount).toBe(4);
    expect(yes.integrated[2]).toMatchObject({ matchStatus: 'MATCHED_CONFIRMED_USER', ten_sp: 'Nhà Giả Kim', ma_dinh_danh: '9780306406157' });
    expect(yes.integrated[2].productKey).toBe(yes.integrated[0].productKey);
    expect(yes.integrated[3].revenueDisposition).toBe('CANCELLED');
    expect(yes.revenueTotal).toBe(800000);
    expect(initial.integrated[2].matchStatus).toBe('NEEDS_CONFIRMATION');
    const exported = getExportData(yes);
    expect(exported.rows[2][11]).toBe('MATCHED_CONFIRMED_USER');
    expect(exported.rows[2][14]).toBe('Nhà Giả K');
    expect(exported.rows[2][15]).toBe('LOCAL-REVIEW');
  });

  it('rejects and reverses decisions without losing the original candidate or changing revenue', () => {
    const initial = run();
    const yes = decide(initial, 'ACCEPT');
    const no = decide(yes, 'REJECT');
    expect(no.integrated[2]).toMatchObject({ matchStatus: 'REJECTED_USER', ten_sp: 'Nhà Giả K', ma_dinh_danh: 'LOCALREVIEW', matched: null });
    expect(getReviewCandidate(no.integrated[2]).ten_sp).toBe('Nhà Giả Kim');
    expect(no.stats.matchedCount).toBe(2);
    expect(getExportData(no).rows[2][11]).toBe('REJECTED_USER');
    const again = decide(no, 'ACCEPT');
    const cleared = applyManualDecisions(again, new Map());
    for (const r of [initial, yes, no, again, cleared]) expect(r.revenueTotal).toBe(800000);
    expect(cleared.integrated[2].matchStatus).toBe('NEEDS_CONFIRMATION');
    expect(reconciliationCounts(no.pendingConfirmations, new Map([[2, { decision: 'REJECT' }], [3, { decision: 'REJECT' }]])))
      .toEqual({ pending: 1, reviewed: 2, unlinked: 4 });
  });

  it('renders both actions only for proposals, with separate unlinked records and reviewed feedback', () => {
    const initial = run();
    const markup = html(initial);
    expect(markup.match(/Chấp thuận ghép/g)).toHaveLength(3);
    expect(markup.match(/Từ chối ghép/g)).toHaveLength(3);
    expect(markup).toContain('3 dòng cần duyệt');
    expect(markup).toContain('4 dòng chưa có liên kết');
    const decisions = new Map([[2, { decision: 'REJECT' }], [3, { decision: 'ACCEPT' }]]);
    const reviewed = html(applyManualDecisions(initial, decisions), decisions);
    expect(reviewed).toContain('1 dòng cần duyệt');
    expect(reviewed).toContain('2 dòng đã duyệt');
    expect(reviewed).toContain('Đã từ chối');
    expect(reviewed).toContain('Đã chấp thuận');
  });

  it('builds structured HITL session audit log and controls export button state', () => {
    const initial = run();
    const initialMarkup = renderToStaticMarkup(
      <HitlWorkbenchTab
        pendingConfirmations={initial.pendingConfirmations}
        manualConfirmations={new Map()}
        onManualDecision={() => {}}
        onExportAuditLog={() => {}}
        config={initial.runConfig}
      />,
    );
    expect(initialMarkup).toContain('Xuất biên bản phiên HITL (JSON)');
    expect(initialMarkup).toMatch(/disabled=""[^>]*>.*?Xuất biên bản phiên HITL \(JSON\)/);

    const t0 = 1_700_000_000_000;
    const decisions = new Map([
      [2, { decision: 'ACCEPT', revisionCount: 2, decidedAtMs: t0 + 3000, decidedAt: new Date(t0 + 3000).toISOString() }],
      [3, { decision: 'REJECT', revisionCount: 1, decidedAtMs: t0 + 7000, decidedAt: new Date(t0 + 7000).toISOString() }],
    ]);
    const reviewed = applyManualDecisions(initial, decisions);
    const audit = buildHitlSessionAudit(
      reviewed.pendingConfirmations,
      decisions,
      reviewed.runConfig,
      { sessionStartedAtMs: t0 },
    );

    expect(audit.schemaVersion).toBe('hitl-session-audit-v1');
    expect(audit.methodologyNote).toContain('không thay thế bộ nhãn Ground Truth');
    expect(audit.summary).toEqual({
      totalProposals: 3,
      pendingCount: 1,
      reviewedCount: 2,
      acceptedCount: 1,
      rejectedCount: 1,
      unlinkedRetainedCount: 4,
      elapsedSeconds: 7,
      avgSecondsPerDecision: 3.5,
    });
    expect(audit.decisions).toHaveLength(2);
    expect(audit.decisions[0]).toMatchObject({
      rowIndex: 2,
      recordId: reviewed.pendingConfirmations[0].recordId,
      sourceRow: reviewed.pendingConfirmations[0].__sourceRow,
      orderId: 'REVIEW',
      sourceTitle: 'Nhà Giả K',
      candidateTitle: 'Nhà Giả Kim',
      decision: 'ACCEPT',
      revisionCount: 2,
    });
    expect(audit.decisions[1]).toMatchObject({
      rowIndex: 3,
      recordId: reviewed.pendingConfirmations[1].recordId,
      sourceRow: reviewed.pendingConfirmations[1].__sourceRow,
      orderId: 'CANCELLED-REVIEW',
      decision: 'REJECT',
      revisionCount: 1,
    });

    const enabledMarkup = renderToStaticMarkup(
      <HitlWorkbenchTab
        pendingConfirmations={reviewed.pendingConfirmations}
        manualConfirmations={decisions}
        onManualDecision={() => {}}
        onExportAuditLog={() => {}}
        config={reviewed.runConfig}
      />,
    );
    expect(enabledMarkup).not.toMatch(/disabled=""[^>]*>.*?Xuất biên bản phiên HITL \(JSON\)/);
  });

  it('exports guarded closed-loop Crosswalk entries from accepted HITL proposals and resolves them at Tier 2 next run', () => {
    const initial = run();
    // Accept row 2 (LOCAL-REVIEW -> 9780306406157) and also simulate an extra row missing internal code (ignored).
    const decisions = new Map([[2, { decision: 'ACCEPT', revisionCount: 1 }]]);
    const extraNoCode = {
      rowIndex: 99,
      matchStatus: 'NEEDS_CONFIRMATION',
      nguon: source.fileName,
      original: { matchStatus: 'NEEDS_CONFIRMATION', __raw_ma_dinh_danh: '', matched: { ma_dinh_danh: '9780306406157' } },
      matched: { ma_dinh_danh: '9780306406157' },
    };
    const learned = buildLearnedCrosswalkEntries(
      [...initial.pendingConfirmations, extraNoCode],
      decisions,
      [],
      initial.synthesizedCatalog,
    );

    expect(learned.newCount).toBe(1);
    expect(learned.conflictCount).toBe(0);
    expect(learned.entries).toEqual([
      { internal_code: 'LOCALREVIEW', standard_code: '9780306406157', source: 'Don_hang_HITL_test.xlsx' },
    ]);

    // Round-trip CSV through XLSX + parseCrosswalk into the next pipeline run.
    const wb = XLSX.read(learned.csvText, { type: 'string' });
    const rows = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, defval: '' });
    const parsedCrosswalk = parseCrosswalk(rows[0], rows.slice(1));
    const nextRun = runPipeline([source], catalog, { crosswalk: parsedCrosswalk });

    expect(nextRun.integrated[2].matchStatus).toBe('MATCHED_EXACT');
    expect(nextRun.integrated[2].matchTier).toBe('tier2_crosswalk');
    expect(nextRun.resolutionStats.breakdown.tier2_crosswalk).toBe(1);

    // Reject 1-to-many conflicts within the same source cleanly without throwing.
    const conflictingRow = {
      rowIndex: 100,
      matchStatus: 'NEEDS_CONFIRMATION',
      nguon: source.fileName,
      original: { matchStatus: 'NEEDS_CONFIRMATION', __raw_ma_dinh_danh: 'LOCAL-REVIEW', matched: { ma_dinh_danh: '9786040000001' } },
      matched: { ma_dinh_danh: '9786040000001' },
    };
    const conflictCheck = buildLearnedCrosswalkEntries(
      [...initial.pendingConfirmations, conflictingRow],
      new Map([[2, { decision: 'ACCEPT' }], [100, { decision: 'ACCEPT' }]]),
      [],
      initial.synthesizedCatalog,
    );
    expect(conflictCheck.newCount).toBe(0);
    expect(conflictCheck.conflictCount).toBe(1);
  });
});
