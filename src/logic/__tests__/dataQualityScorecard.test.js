import { describe, it, expect } from 'vitest';
import { buildDataQualityScorecard } from '../dataQualityScorecard';
import { runPipeline, applyManualDecisions } from '../pipeline';
import { detectFields } from '../fieldMapping';
import { getReportTables } from '../reportExport';

describe('5-Dimension Data Quality Scorecard', () => {
  it('handles empty datasets and minimal mock rows without failing', () => {
    const empty = buildDataQualityScorecard([]);
    expect(empty.totalRows).toBe(0);
    expect(empty.overallScore).toBe(100);
    expect(empty.dimensions).toHaveLength(5);
    expect(empty.triage).toEqual({
      autoFixedCount: 0,
      needsConfirmationCount: 0,
      flaggedOnlyCount: 0,
      totalIssues: 0,
      affectedRowCount: 0,
      cleanIncludedRowCount: 0,
    });

    const minimal = buildDataQualityScorecard([
      {
        id: 'row-1',
        issues: [
          { severity: 'AUTO_FIXED' },
          { severity: 'FLAGGED_ONLY' },
          { severity: 'FLAGGED_ONLY' },
        ],
      },
    ]);
    expect(minimal.totalRows).toBe(1);
    expect(Number.isFinite(minimal.overallScore)).toBe(true);
    expect(minimal.triage.autoFixedCount).toBe(1);
    expect(minimal.triage.flaggedOnlyCount).toBe(2);
    expect(minimal.triage.totalIssues).toBe(3);
  });

  it('computes exact 5-dimension scores, 3-bucket triage sums, live Post-HITL uplift, and Doi_Soat_Bao_Cao export rows', () => {
    const catalog = {
      fileName: 'Master.xlsx',
      mapping: detectFields(['ISBN', 'Tên sản phẩm', 'Giá chuẩn']),
      dataRows: [['9780306406157', 'Nhà Giả Kim', 100000]],
    };
    const orders = {
      fileName: 'POS.xlsx',
      mapping: detectFields(['Order ID', 'Sale Date', 'Product Name', 'Seller SKU', 'Quantity', 'Unit Price', 'Channel', 'Status']),
      dataRows: [
        ['ORD-1', '2025-07-10 08:30:00', 'Nhà Giả Kim', '9780306406157', 1, '100.000 đ', 'pos', 'Đã giao'],
        ['ORD-2', '10/07/2025', 'Nhà Giả K', 'LOCAL-2', 1, 100000, 'POS', 'Completed'],
        ['ORD-3', '31/02/2026', 'Nhà Giả Kim', '9780306406157', 1, 100000, 'POS', 'Hoàn thành'],
      ],
    };

    const pre = runPipeline([orders], catalog);
    const scPre = pre.qualityScorecard;
    const byKeyPre = Object.fromEntries(scPre.dimensions.map(d => [d.key, d]));

    expect(scPre.totalRows).toBe(3);
    expect(byKeyPre.validity.score).toBe(100);
    expect(byKeyPre.temporal.score).toBe(33.3);
    expect(byKeyPre.consistency.score).toBe(100);
    expect(byKeyPre.uniqueness.score).toBe(100);
    expect(byKeyPre.readiness.score).toBe(66.7);
    expect(byKeyPre.readiness.rawScore).toBe(66.7);
    expect(scPre.rawOverallScore).toBeLessThan(scPre.overallScore);
    expect(
      scPre.triage.autoFixedCount + scPre.triage.needsConfirmationCount + scPre.triage.flaggedOnlyCount,
    ).toBe(pre.issues.length);

    // Accepting the HITL proposal on rowIndex 1 raises entity allocation readiness to 100%.
    const post = applyManualDecisions(pre, new Map([[1, { decision: 'ACCEPT' }]]));
    const scPost = post.qualityScorecard;
    const byKeyPost = Object.fromEntries(scPost.dimensions.map(d => [d.key, d]));

    expect(byKeyPost.readiness.score).toBe(100);
    expect(scPost.overallScore).toBeGreaterThan(scPre.overallScore);
    expect(scPost.triage.needsConfirmationCount).toBeLessThan(scPre.triage.needsConfirmationCount);

    const reconTable = getReportTables(post).find(t => t.name === 'Doi_Soat_Bao_Cao');
    expect(reconTable).toBeTruthy();
    const dqLabels = reconTable.rows.filter(r => String(r[0]).startsWith('[DQ]')).map(r => r[0]);
    expect(dqLabels).toHaveLength(7);
    expect(dqLabels).toContain('[DQ] Điểm chất lượng đầu ra tổng hợp (5 chiều)');
  });
});
