import fs from 'node:fs';
import crypto from 'node:crypto';
import os from 'node:os';
import { performance } from 'node:perf_hooks';
import { createServer } from 'vite';
import { createBookDataset } from './bookDataset.mjs';

const out = 'outputs/paper-pilot-2026-10-28';
const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });
try {
  const { detectFields } = await server.ssrLoadModule('/src/logic/fieldMapping.js');
  const { runPipeline } = await server.ssrLoadModule('/src/logic/pipeline.js');
  const { parseCrosswalk } = await server.ssrLoadModule('/src/logic/crosswalk.js');
  const { PAPER_METHODS, runPaperMethod, summarizePaperPredictions, pairedClusterBootstrap } = await server.ssrLoadModule('/src/research/paperBenchmark.js');
  const dataset = createBookDataset();
  const [catalog, ...tables] = dataset.tables.map(table => ({ fileName: table.fileName, headers: table.headers,
    dataRows: table.rows, mapping: detectFields(table.headers), profile: { dateLocale: 'DMY' } }));
  const crosswalk = parseCrosswalk(tables[3].headers, tables[3].dataRows);
  const pipeline = runPipeline(tables.slice(0, 3), catalog, { crosswalk });
  const truthById = new Map(dataset.truth.map(row => [JSON.stringify([row.source, row.sourceRow, null]), row]));
  // Explicit whitelist: previous match outputs and any GT never enter a method.
  const inputFields = ['recordId', 'ma_dinh_danh', 'ten_sp', 'phan_loai', 'thuong_hieu', 'sourceCodeType', '__source', '__sourceName'];
  const queries = pipeline._base.resolved.filter(row => truthById.get(row.recordId).split === 'evaluation')
    .map(row => Object.fromEntries(inputFields.map(field => [field, row[field]])));
  const labels = queries.map(row => {
    const truth = truthById.get(row.recordId);
    return { recordId: row.recordId, decision: truth.expectedCatalogId ? 'MATCH' : 'NO_MATCH',
      expectedEntityId: truth.expectedCatalogId ? `ID:${truth.expectedCatalogId}` : null, reviewStatus: 'KNOWN_BY_CONSTRUCTION' };
  });
  const familyByEntity = new Map(dataset.books.map(book => [book.id, `family:${book.family}`]));
  const clusters = new Map(queries.map(row => { const truth = truthById.get(row.recordId); return [row.recordId, familyByEntity.get(truth.entityId) || `outside:${truth.entityId}`]; }));
  const options = { crosswalk, fuzzyHighThreshold: 90, fuzzyConfirmThreshold: 70 };
  const results = {};
  for (const method of PAPER_METHODS) {
    runPaperMethod(method, queries, pipeline.synthesizedCatalog, options); // one untimed warm-up
    const elapsed = []; let run;
    for (let repeat = 0; repeat < 3; repeat++) {
      const start = performance.now();
      run = runPaperMethod(method, queries, pipeline.synthesizedCatalog, options);
      elapsed.push(performance.now() - start);
    }
    const sorted = [...elapsed].sort((a, b) => a - b);
    const metrics = summarizePaperPredictions(run.predictions, labels);
    results[method.id] = { method, metrics, comparisons: run.comparisons, predictions: run.predictions,
      timing: { milliseconds: elapsed, median: sorted[1], min: sorted[0], max: sorted[2], warmups: 1, repeats: 3,
        scope: 'resolver call including Catalog preparation; excludes pipeline normalization, evaluation, bootstrap and file IO',
        p95: null, note: 'Exploratory timing only; three runs do not estimate a reliable tail latency.' } };
  }
  // Do not attach a comparative interval to the untuned cosine diagnostic.
  const pairs = [['HYBRID', 'EXACT_GUARDED'], ['HYBRID', 'TOKEN_GUARDED'], ['HYBRID', 'TOKEN_TITLE_ONLY']];
  const strataByCluster = new Map(labels.map(label => [clusters.get(label.recordId), label.decision === 'MATCH' ? 'in_catalog' : 'outside_catalog']));
  const bootstrap = pairs.map(([a, b]) => ({ a, b, ...pairedClusterBootstrap(results[a].predictions, results[b].predictions, labels, clusters, { strataByCluster }) }));
  const hybridById = new Map(results.HYBRID.predictions.map(row => [row.recordId, row]));
  const tokenById = new Map(results.TOKEN_TITLE_ONLY.predictions.map(row => [row.recordId, row]));
  const outcome = prediction => prediction.linkedEntityId ? 'LINKED' : prediction.matchStatus === 'NEEDS_CONFIRMATION' ? 'REVIEW' : 'NO_LINK';
  // An Exact vs Fuzzy tier difference is not a different linking decision.
  const diagnosticCases = queries.filter(row => outcome(hybridById.get(row.recordId)) !== outcome(tokenById.get(row.recordId))
    || hybridById.get(row.recordId).linkedEntityId !== tokenById.get(row.recordId).linkedEntityId).map(row => ({
    recordId: row.recordId, observedTitle: row.ten_sp, mutations: truthById.get(row.recordId).mutations,
    expectedEntityId: truthById.get(row.recordId).expectedCatalogId ? `ID:${truthById.get(row.recordId).expectedCatalogId}` : null,
    latentTitle: truthById.get(row.recordId).latent.title,
    hybrid: hybridById.get(row.recordId), tokenTitleOnly: tokenById.get(row.recordId), truthStatus: 'KNOWN_BY_CONSTRUCTION',
  }));
  const artifactFiles = ['scripts/bookDataset.mjs', 'scripts/runPaperPilot.mjs', 'src/research/paperBenchmark.js', 'src/logic/entityResolution.js', 'src/logic/bookMatching.js', 'src/logic/normalize.js', 'src/logic/researchEvaluation.js', 'src/logic/fieldMapping.js', 'src/logic/pipeline.js', 'src/logic/catalogValidation.js', 'src/logic/crosswalk.js'];
  const report = { version: 'paper-exploratory-v1', status: 'EXPLORATORY_REUSED_SYNTHETIC_PILOT_NOT_CONFIRMATORY',
    datasetVersion: dataset.manifest.version, datasetHash: crypto.createHash('sha256').update(JSON.stringify(dataset)).digest('hex'),
    codeHashes: Object.fromEntries(artifactFiles.map(file => [file, crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')])),
    queryHash: crypto.createHash('sha256').update(JSON.stringify(queries)).digest('hex'),
    catalogHash: crypto.createHash('sha256').update(JSON.stringify(pipeline.synthesizedCatalog)).digest('hex'),
    environment: { node: process.version, platform: process.platform, arch: process.arch, cpu: os.cpus()[0]?.model },
    queryCount: queries.length, catalogCount: pipeline.synthesizedCatalog.length, clusterCount: new Set(clusters.values()).size,
    options, labels, clusters: Object.fromEntries(clusters), results, bootstrap, diagnosticCases,
    limitations: ['Existing synthetic pilot has already been inspected; no independent held-out confirmatory result is claimed.',
      'TF-IDF uses Catalog-only smooth IDF and whitespace tokens, with inherited 70/90 thresholds not tuned for cosine; do not infer best achievable baseline performance.',
      'Crosswalk is privileged pre-supplied side information from the generator; its provenance and no-Crosswalk ablation are explicit.',
      'No real-shop or human-reviewed edition-level accuracy, post-HITL experiment or p95 latency claim.',
      'Bootstrap preserves 20 in-catalog and six outside-catalog cluster counts; row counts can vary with cluster size. Intervals condition on this small synthetic family set, not population-level significance.'] };
  fs.mkdirSync(out, { recursive: true });
  fs.writeFileSync(`${out}/experiment.json`, JSON.stringify(report, null, 2));
  fs.writeFileSync(`${out}/diagnostic_cases.json`, JSON.stringify(diagnosticCases, null, 2));
  const rows = Object.entries(results).map(([method, result]) => {
    const m = result.metrics;
    return `| ${method} | ${m.tp} | ${m.fp} | ${m.fn} | ${m.f1 == null ? 'null' : (100 * m.f1).toFixed(2)} | ${m.autoLinks} | ${m.review} | ${m.unresolved} | ${result.comparisons} | ${result.timing.median.toFixed(2)} |`;
  });
  fs.writeFileSync(`${out}/summary.md`, '# Exploratory paper pilot — 28/10/2026\n\nReused synthetic data; not an independent test set. Cosine uses untuned inherited thresholds. Timings are three-run observations, not a speed guarantee.\n\n| Method | TP | FP | FN | F1 % | Auto links | Review | Unresolved | Similarity calls | Median ms |\n| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |\n' + rows.join('\n') + '\n');
  console.log(JSON.stringify({ queryCount: report.queryCount, catalogCount: report.catalogCount, clusterCount: report.clusterCount,
    results: Object.fromEntries(Object.entries(results).map(([id, run]) => [id, { f1: run.metrics.f1, fp: run.metrics.fp, review: run.metrics.review, autoLinks: run.metrics.autoLinks, comparisons: run.comparisons }])), bootstrap }, null, 2));
} finally { await server.close(); }
