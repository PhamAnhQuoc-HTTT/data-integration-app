// Research runner: labels are used for evaluation, never passed to matchers.
import { resolveEntities } from '../logic/entityResolution';
import { normalizeTextForMatching } from '../logic/normalize';
import { validateCatalog } from '../logic/catalogValidation';
import { evaluateEntityLinks } from '../logic/researchEvaluation';

const accepted = row => ['MATCHED_EXACT', 'MATCHED_FUZZY_HIGH', 'MATCHED_CONFIRMED_USER'].includes(row.matchStatus);
const approved = label => ['APPROVED', 'KNOWN_BY_CONSTRUCTION'].includes(label.reviewStatus) && label.decision !== 'UNDETERMINED';
const ratio = (n, d) => d ? n / d : null;
export const PAPER_METHODS = [
  { id: 'EXACT_GUARDED', matchingMode: 'EXACT_ONLY', crosswalk: false },
  { id: 'TOKEN_TITLE_ONLY', matchingMode: 'FUZZY_ONLY', crosswalk: false, researchAblation: { disableBookGuards: true, disableIdentityReview: true } },
  { id: 'TOKEN_GUARDED', matchingMode: 'FUZZY_ONLY', crosswalk: false },
  { id: 'TFIDF_TITLE_ONLY', metric: 'TFIDF', crosswalk: false },
  { id: 'HYBRID', matchingMode: 'MULTI_TIER', crosswalk: true },
  { id: 'HYBRID_NO_CROSSWALK', matchingMode: 'MULTI_TIER', crosswalk: false },
  { id: 'HYBRID_NO_BOOK_GUARDS', matchingMode: 'MULTI_TIER', crosswalk: true, researchAblation: { disableBookGuards: true } },
  { id: 'HYBRID_NO_IDENTITY_REVIEW', matchingMode: 'MULTI_TIER', crosswalk: true, researchAblation: { disableIdentityReview: true } },
  { id: 'HYBRID_NO_MARGIN', matchingMode: 'MULTI_TIER', crosswalk: true, researchAblation: { ignoreRunnerUp: true } },
];

/** Word TF-IDF: raw TF, smooth IDF log((1+n)/(1+df))+1, L2 norm.
 * Vocabulary/IDF fit on inference Catalog only, never queries or labels.
 * Whitespace tokens of normalized titles retain one-character numbers.
 * This is a JS reference implementation, not sklearn's default tokenizer. */
export function createTfidfScorer(titles) {
  const tokens = value => normalizeTextForMatching(value).split(/\s+/).filter(Boolean);
  const df = new Map();
  for (const title of titles) for (const token of new Set(tokens(title))) df.set(token, (df.get(token) || 0) + 1);
  const idf = new Map([...df].map(([token, count]) => [token, Math.log((1 + titles.length) / (1 + count)) + 1]));
  const vector = title => {
    const values = new Map();
    for (const token of tokens(title)) if (idf.has(token)) values.set(token, (values.get(token) || 0) + idf.get(token));
    const norm = Math.sqrt([...values.values()].reduce((sum, value) => sum + value * value, 0));
    return new Map([...values].map(([token, value]) => [token, norm ? value / norm : 0]));
  };
  const catalogVectors = titles.map(vector);
  const compare = (query, index) => {
    const candidate = catalogVectors[index];
    return Math.max(0, Math.min(100, 100 * [...query].reduce((sum, [token, value]) => sum + value * (candidate.get(token) || 0), 0)));
  };
  return { vocabulary: [...idf.keys()], score: (title, index) => compare(vector(title), index),
    forQuery: title => { const query = vector(title); return index => compare(query, index); } };
}

export function resolveTfidf(rows, catalog, { fuzzyHighThreshold = 90, fuzzyConfirmThreshold = 70 } = {}) {
  if (![fuzzyHighThreshold, fuzzyConfirmThreshold].every(Number.isFinite) || fuzzyConfirmThreshold < 0
    || fuzzyHighThreshold > 100 || fuzzyConfirmThreshold > fuzzyHighThreshold) throw new Error('Ngưỡng TF-IDF cần 0 <= confirm <= high <= 100.');
  catalog = validateCatalog(catalog);
  const scorer = createTfidfScorer(catalog.map(row => row.ten_sp));
  let comparisons = 0;
  const resolved = rows.map(row => {
    let best = null, bestScore = 0, runnerUp = -Infinity;
    const compare = scorer.forQuery(row.ten_sp);
    for (let i = 0; i < catalog.length; i++) {
      comparisons++;
      const score = compare(i);
      if (score > bestScore) { runnerUp = bestScore; bestScore = score; best = catalog[i]; }
      else if (score > runnerUp) runnerUp = score;
    }
    const proposed = Boolean(best && bestScore > 0 && bestScore >= fuzzyConfirmThreshold);
    return { ...row, matched: proposed ? best : null,
      matchStatus: !proposed ? 'UNRESOLVED' : bestScore >= fuzzyHighThreshold && bestScore - runnerUp > 5 ? 'MATCHED_FUZZY_HIGH' : 'NEEDS_CONFIRMATION',
      matchScore: bestScore, matchTier: proposed ? 'research_tfidf' : null };
  });
  resolved.stats = { fuzzyComparisons: comparisons };
  return resolved;
}

export function runPaperMethod(method, rows, catalog, { crosswalk = [], ...options } = {}) {
  const resolved = method.metric === 'TFIDF' ? resolveTfidf(rows, catalog, options)
    : resolveEntities(rows, catalog, { ...options, crosswalk: method.crosswalk ? crosswalk : [],
      matchingMode: method.matchingMode, researchAblation: method.researchAblation || {} });
  return { predictions: resolved.map(row => ({ recordId: row.recordId, matchStatus: row.matchStatus,
    linkedEntityId: accepted(row) ? row.matched.canonicalEntityId : null })),
    comparisons: resolved.stats.fuzzyComparisons };
}

export function summarizePaperPredictions(predictions, labels) {
  if (predictions.some(row => ['MATCHED_CONFIRMED_USER', 'REJECTED_USER'].includes(row.matchStatus))) throw new Error('Chỉ chấm dự đoán trước HITL ở bảng tự động.');
  const metrics = evaluateEntityLinks(predictions, labels);
  const included = new Set(labels.filter(approved).map(label => label.recordId));
  const determinate = predictions.filter(row => included.has(row.recordId));
  const autoLinks = determinate.filter(accepted).length;
  const review = determinate.filter(row => row.matchStatus === 'NEEDS_CONFIRMATION').length;
  const unresolved = determinate.filter(row => row.matchStatus === 'UNRESOLVED').length;
  return { ...metrics, autoLinks, review, unresolved, autoLinkCoverage: ratio(autoLinks, metrics.evaluated),
    reviewRate: ratio(review, metrics.evaluated), unresolvedRate: ratio(unresolved, metrics.evaluated),
    falseAutoLinkRate: ratio(metrics.fp, autoLinks) };
}

/** Paired percentile bootstrap at family/cluster level; no significance claim.
 * Aggregate counts within cluster before resampling, so repeated IDs are not
 * mistaken for independent rows and the same draw weights both methods. */
export function pairedClusterBootstrap(a, b, labels, clusterById, { iterations = 1000, seed = 28102026, strataByCluster = null } = {}) {
  if (!Number.isInteger(iterations) || iterations < 2) throw new Error('Bootstrap cần ít nhất hai lần lấy mẫu.');
  const aMetrics = evaluateEntityLinks(a, labels), bMetrics = evaluateEntityLinks(b, labels);
  const groups = new Map();
  for (const label of labels.filter(approved)) {
    const cluster = clusterById.get(label.recordId);
    if (cluster == null || cluster === '') throw new Error('Thiếu cluster độc lập cho nhãn đánh giá.');
    if (!groups.has(cluster)) groups.set(cluster, []);
    groups.get(cluster).push(label);
  }
  const ids = [...groups.keys()];
  const point = aMetrics.f1 == null || bMetrics.f1 == null ? null : aMetrics.f1 - bMetrics.f1;
  if (ids.length < 2) return { point, interval: null, clusters: ids.length, iterations: 0, seed };
  const perCluster = ids.map(id => {
    const truth = groups.get(id), keys = new Set(truth.map(label => label.recordId));
    return [a, b].map(predictions => evaluateEntityLinks(predictions.filter(row => keys.has(row.recordId)), truth));
  });
  const strata = new Map();
  ids.forEach((id, index) => {
    const stratum = strataByCluster ? strataByCluster.get(id) : 'all';
    if (stratum == null || stratum === '') throw new Error('Thiếu tầng bootstrap cho cluster.');
    if (!strata.has(stratum)) strata.set(stratum, []);
    strata.get(stratum).push(index);
  });
  let state = seed >>> 0;
  const random = () => { state = (Math.imul(1664525, state) + 1013904223) >>> 0; return state / 4294967296; };
  const samples = [];
  for (let n = 0; n < iterations; n++) {
    const sums = [{ tp: 0, fp: 0, fn: 0 }, { tp: 0, fp: 0, fn: 0 }];
    for (const pool of strata.values()) for (let j = 0; j < pool.length; j++) {
      const counts = perCluster[pool[Math.floor(random() * pool.length)]];
      sums.forEach((sum, index) => ['tp', 'fp', 'fn'].forEach(key => { sum[key] += counts[index][key]; }));
    }
    const f1 = sums.map(({ tp, fp, fn }) => ratio(2 * tp, 2 * tp + fp + fn));
    if (f1.every(value => value != null)) samples.push(f1[0] - f1[1]);
  }
  samples.sort((x, y) => x - y);
  const percentile = p => {
    const position = p * (samples.length - 1), lower = Math.floor(position), fraction = position - lower;
    return samples[lower] + (samples[Math.ceil(position)] - samples[lower]) * fraction;
  };
  return { point, interval: samples.length ? [percentile(.025), percentile(.975)] : null,
    clusters: ids.length, iterations, validSamples: samples.length, seed,
    strata: Object.fromEntries([...strata].map(([key, pool]) => [key, pool.length])),
    method: 'paired cluster bootstrap, optional fixed cluster-count strata, linearly interpolated percentile 95%, exploratory' };
}
