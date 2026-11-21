import { it, expect } from 'vitest';
import XLSX from 'xlsx';
import { runPipeline, applyManualDecisions } from '../../src/logic/pipeline';
import { detectFields } from '../../src/logic/fieldMapping';
import { reconciliationCounts } from '../../src/logic/reconciliation';

function read(name) {
  const wb = XLSX.readFile(new URL(name, import.meta.url), { cellDates: true });
  const [headers, ...dataRows] = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { header: 1, defval: '' });
  return { fileName: name, headers, dataRows, mapping: detectFields(headers) };
}
it('verifies the actual saved Excel files through the upload pipeline', () => {
  const result = runPipeline([read('Don_Hang_HITL_Demo.xlsx')], read('Danh_Muc_HITL_Demo.xlsx'));
  expect(result.integrated).toHaveLength(9);
  expect(result.stats.matchedCount).toBe(2);
  expect(reconciliationCounts(result.pendingConfirmations, new Map())).toEqual({ pending: 3, reviewed: 0, unlinked: 4 });
  expect(result.integrated.map(r => r.matchStatus)).toEqual([
    'MATCHED_EXACT', 'MATCHED_FUZZY_HIGH', 'NEEDS_CONFIRMATION', 'NEEDS_CONFIRMATION',
    'UNRESOLVED', 'UNRESOLVED', 'UNRESOLVED', 'UNRESOLVED', 'NEEDS_CONFIRMATION',
  ]);
  expect(result.revenueTotal).toBe(800000);
  const decisions = new Map([[2, { decision: 'ACCEPT' }], [3, { decision: 'REJECT' }], [8, { decision: 'ACCEPT' }]]);
  const reviewed = applyManualDecisions(result, decisions);
  expect(reconciliationCounts(reviewed.pendingConfirmations, decisions)).toEqual({ pending: 0, reviewed: 3, unlinked: 4 });
  expect(reviewed.revenueTotal).toBe(800000);
});
