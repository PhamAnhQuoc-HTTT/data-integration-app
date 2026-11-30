import { describe, expect, it } from 'vitest';
import { resolveEntities } from '../../logic/entityResolution';
import { createTfidfScorer, resolveTfidf, summarizePaperPredictions, pairedClusterBootstrap } from '../paperBenchmark';

describe('paper baselines and experimental controls', () => {
  const title = 'Những cuộc phiêu lưu kỳ thú của bạn nhỏ trong thành phố';
  it('preserves default matching and isolates conflict, missing-metadata and tie ablations', () => {
    const query = [{ ten_sp: title + ' Tập 2' }], catalog = [{ ma_dinh_danh: 'C1', ten_sp: title + ' Tập 1' }];
    const defaults = resolveEntities(query, catalog);
    expect(defaults[0].matchStatus).toBe('UNRESOLVED');
    expect(resolveEntities(query, catalog, { researchAblation: { disableBookGuards: false, disableIdentityReview: false, ignoreRunnerUp: false } })[0]).toEqual(defaults[0]);
    expect(resolveEntities(query, catalog, { researchAblation: { disableBookGuards: true } })[0].matchStatus).toBe('MATCHED_FUZZY_HIGH');
    const partial = [{ ten_sp: title }], bound = [{ ma_dinh_danh: 'C1', ten_sp: title + ' (Bìa mềm)' }];
    const thresholds = { fuzzyHighThreshold: 70, fuzzyConfirmThreshold: 70 };
    expect(resolveEntities(partial, bound, thresholds)[0].matchStatus).toBe('NEEDS_CONFIRMATION');
    expect(resolveEntities(partial, bound, { ...thresholds, researchAblation: { disableIdentityReview: true } })[0].matchStatus).toBe('MATCHED_FUZZY_HIGH');
    const ties = [{ ma_dinh_danh: 'C1', ten_sp: title }, { ma_dinh_danh: 'C2', ten_sp: title }];
    expect(resolveEntities(partial, ties)[0].matchStatus).toBe('NEEDS_CONFIRMATION');
    const unguardedTie = resolveEntities(partial, ties, { researchAblation: { ignoreRunnerUp: true } });
    expect(unguardedTie[0].matchStatus).toBe('MATCHED_FUZZY_HIGH');
    expect(unguardedTie.stats.fuzzyComparisons).toBe(2);
    expect(() => resolveEntities(partial, ties, { researchAblation: { unknownSwitch: true } })).toThrow();
  });
  it('uses catalog-only smooth IDF, L2 cosine and no match for unseen/empty query tokens', () => {
    const scorer = createTfidfScorer(['a b', 'a c']);
    const rareWeight = Math.log(3 / 2) + 1;
    expect(scorer.score('a', 0)).toBeCloseTo(100 / Math.sqrt(1 + rareWeight ** 2), 10);
    expect(scorer.score('a b', 0)).toBeCloseTo(100, 10);
    expect(scorer.score('unseen', 0)).toBe(0);
    expect(scorer.vocabulary).not.toContain('unseen');
    expect(scorer.score('', 0)).toBe(0);
    const rows = resolveTfidf([{ recordId: 'a', ten_sp: 'Truyện Tập 2' }], [{ ma_dinh_danh: 'C2', ten_sp: 'Truyện Tập 2' }]);
    expect(rows[0].matched.canonicalEntityId).toBe('ID:C2');
    expect(rows[0].matchStatus).toBe('MATCHED_FUZZY_HIGH');
    expect(rows.stats.fuzzyComparisons).toBe(1);
    const noVocabulary = resolveTfidf([{ ten_sp: 'unknown' }], [{ ma_dinh_danh: 'C1', ten_sp: 'known' }], { fuzzyConfirmThreshold: 0, fuzzyHighThreshold: 0 });
    expect(noVocabulary[0]).toMatchObject({ matchStatus: 'UNRESOLVED', matched: null, matchScore: 0 });
    const tied = resolveTfidf([{ ten_sp: 'known' }], [{ ma_dinh_danh: 'C1', ten_sp: 'known' }, { ma_dinh_danh: 'C2', ten_sp: 'known' }]);
    expect(tied[0].matchStatus).toBe('NEEDS_CONFIRMATION');
    expect(() => resolveTfidf([], [], { fuzzyHighThreshold: 50, fuzzyConfirmThreshold: 70 })).toThrow('Ngưỡng');
  });
  it('separates automatic coverage, review and unresolved while excluding undetermined labels', () => {
    const labels = ['a', 'b', 'c'].map(recordId => ({ recordId, decision: 'MATCH', expectedEntityId: 'C', reviewStatus: 'APPROVED' }));
    labels.push({ recordId: 'u', decision: 'UNDETERMINED', reviewStatus: 'APPROVED' });
    const predictions = [
      { recordId: 'a', matchStatus: 'MATCHED_EXACT', linkedEntityId: 'WRONG' },
      { recordId: 'b', matchStatus: 'NEEDS_CONFIRMATION', linkedEntityId: null },
      { recordId: 'c', matchStatus: 'UNRESOLVED', linkedEntityId: null },
      { recordId: 'u', matchStatus: 'UNRESOLVED', linkedEntityId: null },
    ];
    expect(summarizePaperPredictions(predictions, labels)).toMatchObject({ evaluated: 3, autoLinkCoverage: 1 / 3, reviewRate: 1 / 3, unresolvedRate: 1 / 3, falseAutoLinkRate: 1 });
    expect(() => summarizePaperPredictions([{ ...predictions[0], matchStatus: 'MATCHED_CONFIRMED_USER' }], labels)).toThrow('trước HITL');
  });
  it('resamples whole families in pairs, is reproducible, and leaves undefined F1 intervals null', () => {
    const labels = ['a', 'b', 'c'].map(recordId => ({ recordId, decision: 'MATCH', expectedEntityId: 'C', reviewStatus: 'APPROVED' }));
    const predictions = labels.map(label => ({ recordId: label.recordId, matchStatus: 'MATCHED_EXACT', linkedEntityId: 'C' }));
    const clusters = new Map([['a', 'family-1'], ['b', 'family-1'], ['c', 'family-2']]);
    const run = () => pairedClusterBootstrap(predictions, predictions, labels, clusters, { iterations: 20, seed: 1 });
    expect(run()).toEqual(run());
    expect(run()).toMatchObject({ point: 0, interval: [0, 0], clusters: 2, validSamples: 20 });
    const stratified = pairedClusterBootstrap(predictions, predictions, labels, clusters, { iterations: 20,
      strataByCluster: new Map([['family-1', 'inside'], ['family-2', 'outside']]) });
    expect(stratified).toMatchObject({ interval: [0, 0], strata: { inside: 1, outside: 1 } });
    expect(() => pairedClusterBootstrap(predictions, predictions, labels, new Map())).toThrow('Thiếu cluster');
    const noMatchLabels = labels.map(label => ({ ...label, decision: 'NO_MATCH', expectedEntityId: null }));
    const noMatchPredictions = predictions.map(row => ({ ...row, matchStatus: 'UNRESOLVED', linkedEntityId: null }));
    expect(pairedClusterBootstrap(noMatchPredictions, noMatchPredictions, noMatchLabels, clusters, { iterations: 20 })).toMatchObject({ point: null, interval: null, validSamples: 0 });
  });
});
