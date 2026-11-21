import { describe, expect, it } from 'vitest';
import { createChallengeDataset } from '../../../scripts/challengeDataset.mjs';
import { detectFields } from '../../logic/fieldMapping';
import { parseCrosswalk } from '../../logic/crosswalk';
import { runPipeline } from '../../logic/pipeline';
import { PAPER_METHODS, runPaperMethod, summarizePaperPredictions } from '../paperBenchmark';

describe('controlled challenge benchmark dataset (book-challenge-v1)', () => {
  it('is deterministic and isolates development vs evaluation title families without leakage', () => {
    const first = createChallengeDataset();
    const second = createChallengeDataset();
    expect(first).toEqual(second);

    const devFamilies = new Set(first.truth.filter(r => r.split === 'development').map(r => r.familyCluster));
    const evalFamilies = new Set(first.truth.filter(r => r.split === 'evaluation').map(r => r.familyCluster));
    for (const fam of devFamilies) {
      expect(evalFamilies.has(fam)).toBe(false);
    }

    const devTargets = new Set(first.truth.filter(r => r.split === 'development' && r.expectedCatalogId).map(r => r.expectedCatalogId));
    const evalTargets = new Set(first.truth.filter(r => r.split === 'evaluation' && r.expectedCatalogId).map(r => r.expectedCatalogId));
    for (const id of devTargets) {
      expect(evalTargets.has(id)).toBe(false);
    }

    const requiredScenarios = [
      'crosswalk_short_title',
      'crosswalk_source_scoped',
      'hard_negative_volume',
      'hard_negative_binding',
      'hard_negative_language',
      'hard_negative_combo',
      'binding_omitted',
      'ambiguous_sibling_margin',
      'outside_catalog',
    ];
    for (const sc of requiredScenarios) {
      expect(first.manifest.scenarios[sc]).toBeGreaterThan(0);
    }
  });

  it('distinguishes HYBRID from EXACT, NO_CROSSWALK, and unguarded baselines on evaluation queries', () => {
    const dataset = createChallengeDataset();
    const [catalogTable, posTable, shopeeTable, lazadaTable, crosswalkTable] = dataset.tables;
    const sourceProfiles = {
      'POS_challenge.xlsx': { sourceSystem: 'POS', shopId: 'POS-STORE-01', sourceCodeType: 'ISBN', dateLocale: 'DMY' },
      'Shopee_challenge.xlsx': { sourceSystem: 'Shopee', shopId: 'SHP-MALL-01', sourceCodeType: 'INTERNAL', dateLocale: 'DMY' },
      'Lazada_challenge.xlsx': { sourceSystem: 'Lazada', shopId: 'LZD-BOOK-01', sourceCodeType: 'INTERNAL', dateLocale: 'DMY' },
    };
    const toFileState = t => ({
      fileName: t.fileName,
      headers: t.headers,
      dataRows: t.rows,
      mapping: detectFields(t.headers),
      profile: sourceProfiles[t.fileName] || {},
    });

    const catalog = toFileState(catalogTable);
    const orders = [posTable, shopeeTable, lazadaTable].map(toFileState);
    const crosswalk = parseCrosswalk(crosswalkTable.headers, crosswalkTable.rows);
    const pipeline = runPipeline(orders, catalog, { crosswalk, sourceProfiles });

    const truthById = new Map(dataset.truth.map(r => [JSON.stringify([r.source, r.sourceRow, null]), r]));
    const inputFields = ['recordId', 'ma_dinh_danh', 'ten_sp', 'phan_loai', 'thuong_hieu', 'sourceCodeType', '__source', '__sourceName'];
    const evalQueries = pipeline._base.resolved
      .filter(r => truthById.get(r.recordId)?.split === 'evaluation')
      .map(r => Object.fromEntries(inputFields.map(f => [f, r[f]])));
    const evalLabels = evalQueries.map(r => {
      const t = truthById.get(r.recordId);
      return {
        recordId: r.recordId,
        decision: t.expectedCatalogId ? 'MATCH' : 'NO_MATCH',
        expectedEntityId: t.expectedCatalogId ? `ID:${t.expectedCatalogId}` : null,
        reviewStatus: 'KNOWN_BY_CONSTRUCTION',
      };
    });

    const opts = { crosswalk, fuzzyHighThreshold: 90, fuzzyConfirmThreshold: 70 };
    const evalMethod = id => summarizePaperPredictions(
      runPaperMethod(PAPER_METHODS.find(m => m.id === id), evalQueries, pipeline.synthesizedCatalog, opts).predictions,
      evalLabels
    );

    const exact = evalMethod('EXACT_GUARDED');
    const tokenOnly = evalMethod('TOKEN_TITLE_ONLY');
    const noCrosswalk = evalMethod('HYBRID_NO_CROSSWALK');
    const noGuards = evalMethod('HYBRID_NO_BOOK_GUARDS');
    const hybrid = evalMethod('HYBRID');

    expect(tokenOnly.fp).toBeGreaterThan(0);
    expect(noGuards.fp).toBeGreaterThan(0);
    expect(hybrid.fp).toBe(0);
    expect(hybrid.f1).toBeGreaterThan(exact.f1);
    expect(hybrid.f1).toBeGreaterThan(noCrosswalk.f1);
    expect(hybrid.f1).toBeGreaterThan(noGuards.f1);
    expect(hybrid.f1).toBeGreaterThan(tokenOnly.f1);
  }, 20000);
});

