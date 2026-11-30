import fs from 'node:fs';
import crypto from 'node:crypto';
import os from 'node:os';
import { performance } from 'node:perf_hooks';
import { createServer } from 'vite';
import { createChallengeDataset } from './challengeDataset.mjs';

const OUT_DIR = 'outputs/challenge-benchmark-2026-11-19';
const server = await createServer({ configFile: false, server: { middlewareMode: true }, appType: 'custom' });

try {
  const { detectFields } = await server.ssrLoadModule('/src/logic/fieldMapping.js');
  const { runPipeline } = await server.ssrLoadModule('/src/logic/pipeline.js');
  const { parseCrosswalk } = await server.ssrLoadModule('/src/logic/crosswalk.js');
  const { buildBusinessReports } = await server.ssrLoadModule('/src/logic/businessReports.js');
  const { evaluateMappings, evaluateNormalizedCells, evaluateReportGroups } = await server.ssrLoadModule('/src/logic/researchEvaluation.js');
  const { PAPER_METHODS, runPaperMethod, resolveTfidf, summarizePaperPredictions, pairedClusterBootstrap } = await server.ssrLoadModule('/src/research/paperBenchmark.js');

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

  const truthById = new Map(dataset.truth.map(row => [JSON.stringify([row.source, row.sourceRow, null]), row]));
  const inputFields = ['recordId', 'ma_dinh_danh', 'ten_sp', 'phan_loai', 'thuong_hieu', 'sourceCodeType', '__source', '__sourceName'];

  const buildSplit = splitName => {
    const resolvedSubset = pipeline._base.resolved.filter(row => truthById.get(row.recordId)?.split === splitName);
    const queries = resolvedSubset.map(row => Object.fromEntries(inputFields.map(field => [field, row[field]])));
    const labels = queries.map(row => {
      const truth = truthById.get(row.recordId);
      return {
        recordId: row.recordId,
        decision: truth.expectedCatalogId ? 'MATCH' : 'NO_MATCH',
        expectedEntityId: truth.expectedCatalogId ? `ID:${truth.expectedCatalogId}` : null,
        reviewStatus: 'KNOWN_BY_CONSTRUCTION',
      };
    });
    const clusters = new Map(queries.map(row => [row.recordId, truthById.get(row.recordId).familyCluster]));
    return { resolvedSubset, queries, labels, clusters };
  };

  const dev = buildSplit('development');
  const evalSet = buildSplit('evaluation');

  // Step 1: Tune TF-IDF thresholds strictly on Development families (never touch Evaluation)
  const devGrid = [];
  for (let high = 45; high <= 95; high += 5) {
    for (let confirm = 25; confirm <= high; confirm += 5) {
      const resolved = resolveTfidf(dev.queries, pipeline.synthesizedCatalog, { fuzzyHighThreshold: high, fuzzyConfirmThreshold: confirm });
      const predictions = resolved.map(row => ({
        recordId: row.recordId,
        matchStatus: row.matchStatus,
        linkedEntityId: ['MATCHED_EXACT', 'MATCHED_FUZZY_HIGH'].includes(row.matchStatus) ? row.matched.canonicalEntityId : null,
      }));
      const metrics = summarizePaperPredictions(predictions, dev.labels);
      devGrid.push({
        fuzzyHighThreshold: high,
        fuzzyConfirmThreshold: confirm,
        f1: metrics.f1 ?? 0,
        fp: metrics.fp,
        recall: metrics.recall ?? 0,
        review: metrics.review,
      });
    }
  }
  const zeroFpDev = devGrid.filter(g => g.fp === 0);
  const devPool = zeroFpDev.length ? zeroFpDev : devGrid;
  devPool.sort((a, b) => (
    (b.f1 - a.f1)
    || (b.recall - a.recall)
    || (a.review - b.review)
    || (b.fuzzyHighThreshold - a.fuzzyHighThreshold)
  ));
  const bestTfidfDev = devPool[0];

  // Step 2: Evaluate all 10 RQ2 configurations on held-out Evaluation families
  const defaultOptions = { crosswalk, fuzzyHighThreshold: 90, fuzzyConfirmThreshold: 70 };
  const allMethods = [
    ...PAPER_METHODS,
    { id: 'TFIDF_DEV_TUNED', metric: 'TFIDF', crosswalk: false, tunedOnDev: true },
  ];

  const rq2Results = {};
  for (const method of allMethods) {
    const opts = method.id === 'TFIDF_DEV_TUNED'
      ? { crosswalk: [], fuzzyHighThreshold: bestTfidfDev.fuzzyHighThreshold, fuzzyConfirmThreshold: bestTfidfDev.fuzzyConfirmThreshold }
      : defaultOptions;
    runPaperMethod(method, evalSet.queries, pipeline.synthesizedCatalog, opts); // warm-up
    const elapsed = [];
    let run;
    for (let r = 0; r < 3; r++) {
      const t0 = performance.now();
      run = runPaperMethod(method, evalSet.queries, pipeline.synthesizedCatalog, opts);
      elapsed.push(performance.now() - t0);
    }
    const sorted = [...elapsed].sort((a, b) => a - b);
    const metrics = summarizePaperPredictions(run.predictions, evalSet.labels);
    rq2Results[method.id] = {
      method,
      optionsUsed: opts,
      metrics,
      comparisons: run.comparisons,
      predictions: run.predictions,
      timing: {
        milliseconds: elapsed,
        median: sorted[1],
        scope: 'resolver call including catalog preparation; 1 warmup + 3 runs',
      },
    };
  }

  // Paired cluster bootstrap on Evaluation split
  const strataByCluster = new Map(evalSet.labels.map(label => [
    evalSet.clusters.get(label.recordId),
    label.decision === 'MATCH' ? 'in_catalog' : 'outside_catalog',
  ]));
  const bootstrapPairs = [
    ['HYBRID', 'EXACT_GUARDED'],
    ['HYBRID', 'TOKEN_TITLE_ONLY'],
    ['HYBRID', 'TOKEN_GUARDED'],
    ['HYBRID', 'TFIDF_DEV_TUNED'],
    ['HYBRID', 'HYBRID_NO_CROSSWALK'],
    ['HYBRID', 'HYBRID_NO_BOOK_GUARDS'],
    ['HYBRID', 'HYBRID_NO_IDENTITY_REVIEW'],
    ['HYBRID', 'HYBRID_NO_MARGIN'],
  ];
  const bootstrap = bootstrapPairs.map(([a, b]) => ({
    a,
    b,
    ...pairedClusterBootstrap(rq2Results[a].predictions, rq2Results[b].predictions, evalSet.labels, evalSet.clusters, { strataByCluster }),
  }));

  // Per-scenario breakdown for key methods on Evaluation split
  const trackedScenarios = [
    'exact_clean',
    'exact_formatted_id',
    'crosswalk_short_title',
    'crosswalk_source_scoped',
    'fuzzy_noisy_title',
    'binding_omitted',
    'ambiguous_sibling_margin',
    'hard_negative_volume',
    'hard_negative_binding',
    'hard_negative_language',
    'hard_negative_combo',
    'outside_catalog',
  ];
  const scenarioBreakdown = {};
  for (const scenario of trackedScenarios) {
    const scenarioRows = evalSet.queries.filter(q => truthById.get(q.recordId).mutations.includes(scenario));
    const scenarioIds = new Set(scenarioRows.map(r => r.recordId));
    const scenarioLabels = evalSet.labels.filter(l => scenarioIds.has(l.recordId));
    scenarioBreakdown[scenario] = { count: scenarioRows.length, methods: {} };
    for (const methodId of ['EXACT_GUARDED', 'TOKEN_TITLE_ONLY', 'TOKEN_GUARDED', 'TFIDF_DEV_TUNED', 'HYBRID', 'HYBRID_NO_CROSSWALK', 'HYBRID_NO_BOOK_GUARDS', 'HYBRID_NO_IDENTITY_REVIEW', 'HYBRID_NO_MARGIN']) {
      const m = summarizePaperPredictions(
        rq2Results[methodId].predictions.filter(p => scenarioIds.has(p.recordId)),
        scenarioLabels
      );
      scenarioBreakdown[scenario].methods[methodId] = {
        tp: m.tp, fp: m.fp, fn: m.fn, tn: m.tn, review: m.review, unresolved: m.unresolved, f1: m.f1,
      };
    }
  }

  // Step 3: RQ1 (Schema mapping across 42 columns + Cell normalization on Evaluation split)
  const expectedMappingFields = {
    'POS_challenge.xlsx': ['ma_don', 'sourceSystem', 'shopId', 'sourceOrderLineId', 'sourceCodeType', 'ma_dinh_danh', 'ten_sp', 'phan_loai', 'so_luong', 'gia', 'trang_thai', 'ngay', 'thuong_hieu', 'kenh'],
    'Shopee_challenge.xlsx': ['ma_don', 'sourceSystem', 'shopId', 'sourceOrderLineId', 'sourceCodeType', 'ma_dinh_danh', 'ten_sp', 'phan_loai', 'so_luong', 'gia', 'trang_thai', 'ngay', 'thuong_hieu', 'kenh'],
    'Lazada_challenge.xlsx': ['ma_don', 'sourceSystem', 'shopId', 'sourceOrderLineId', 'sourceCodeType', 'ma_dinh_danh', 'ten_sp', 'phan_loai', 'so_luong', 'gia_dong', 'trang_thai', 'ngay', 'thuong_hieu', 'kenh'],
  };
  const mappingLabels = orders.flatMap(f => expectedMappingFields[f.fileName].map((field, col) => ({
    recordId: `${f.fileName}:${field}`, sourceColumn: col, reviewStatus: 'KNOWN_BY_CONSTRUCTION',
  })));
  const mappingPredictions = orders.flatMap(f => expectedMappingFields[f.fileName].map(field => ({
    recordId: `${f.fileName}:${field}`, sourceColumn: f.mapping[field] >= 0 ? f.mapping[field] : null,
  })));

  const buildCellEval = (suffix, getRaw, getExpected, getActual) => {
    const labels = [], predictions = [];
    for (const row of evalSet.resolvedSubset) {
      const t = truthById.get(row.recordId);
      const id = `${row.recordId}:${suffix}`;
      labels.push({ recordId: id, rawValue: getRaw(row, t), expectedValue: getExpected(row, t), reviewStatus: 'KNOWN_BY_CONSTRUCTION' });
      predictions.push({ recordId: id, value: getActual(row, t) });
    }
    return evaluateNormalizedCells(predictions, labels);
  };

  const rq1 = {
    mapping: evaluateMappings(mappingPredictions, mappingLabels),
    orderId: buildCellEval('orderId', r => r.__raw[0] ?? r.ma_don, (r, t) => t.orderId, r => r.ma_don),
    date: buildCellEval('date', r => r.__raw_ngay, (r, t) => t.mutations.includes('invalid_date') ? null : t.latent.date, r => r.canonicalDate),
    channel: buildCellEval('channel', r => r.__raw_kenh, (r, t) => t.latent.channel, r => r.kenh),
    status: buildCellEval(
      'status',
      r => r.__raw_trang_thai,
      (r, t) => t.mutations.includes('refund_pending') ? 'Chờ đối soát trả hàng/hoàn tiền' : t.latent.status,
      r => r.trang_thai
    ),
  };

  // Step 4: RQ3 (Governance & Report MAE on Evaluation split)
  const evalTruth = dataset.truth.filter(t => t.split === 'evaluation');
  const evalIntegrated = pipeline.integrated.filter(r => truthById.get(r.recordId)?.split === 'evaluation');
  const sumGroups = (rows, keyFn, valFn) => {
    const m = new Map();
    for (const r of rows) {
      const k = keyFn(r);
      m.set(k, (m.get(k) || 0) + valFn(r));
    }
    return [...m].map(([recordId, amount]) => ({ recordId, amount }));
  };
  const asLabels = groups => groups.map(g => ({ recordId: g.recordId, expectedAmount: g.amount, reviewStatus: 'KNOWN_BY_CONSTRUCTION' }));
  const cleanUniqueVal = t => (!t.duplicateOf && t.latent.status === 'Hoàn thành' ? t.latent.quantity * t.latent.price : 0);

  const expectedContract = asLabels(sumGroups(evalTruth, t => t.source, t => t.expectedEligibleRevenue));
  const actualContract = sumGroups(evalIntegrated, r => r.__sourceName, r => (r.revenueDisposition === 'INCLUDED' ? r.thanh_tien : 0));
  const naiveChannelBaseline = sumGroups(evalIntegrated, r => r.__sourceName, r => (Number.isFinite(r.thanh_tien) ? r.thanh_tien : 0));
  const expectedUniqueBySource = asLabels(sumGroups(evalTruth, t => t.source, cleanUniqueVal));

  const actualReports = buildBusinessReports(evalIntegrated);
  const expectedUniqueByProduct = asLabels(sumGroups(evalTruth, t => (t.expectedCatalogId ? `ID:${t.expectedCatalogId}` : 'UNALLOCATED'), cleanUniqueVal));
  const actualByProduct = [...actualReports.byProduct.map(r => ({ recordId: r.canonicalEntityId, amount: r.amount })), { recordId: 'UNALLOCATED', amount: actualReports.unallocatedProduct }];
  const expectedUniqueByMonth = asLabels(sumGroups(evalTruth, t => t.latent.date.slice(0, 7), cleanUniqueVal));
  const actualByMonth = [...actualReports.byMonth.map(r => ({ recordId: r.month, amount: r.amount })), { recordId: 'UNALLOCATED', amount: actualReports.unallocatedPeriod }];

  // Also compute naïve baseline by Product using unguarded exact/title raw aggregation vs post-pipeline
  const rawProductBaseline = sumGroups(
    evalIntegrated,
    r => (r.original?.ma_dinh_danh && !['INTERNAL'].includes(r.sourceCodeType) ? `ID:${r.original.ma_dinh_danh}` : 'UNALLOCATED'),
    r => (Number.isFinite(r.thanh_tien) ? r.thanh_tien : 0)
  );

  const rq3 = {
    observedContractBySource: evaluateReportGroups(actualContract, expectedContract, { completeDomain: true }),
    latentUniqueChannelBaseline: evaluateReportGroups(naiveChannelBaseline, expectedUniqueBySource, { completeDomain: true }),
    latentUniqueChannelAfterProcessing: evaluateReportGroups(actualContract, expectedUniqueBySource, { completeDomain: true }),
    latentUniqueProductBaseline: evaluateReportGroups(rawProductBaseline, expectedUniqueByProduct, { completeDomain: true }),
    latentUniqueProductAfterProcessing: evaluateReportGroups(actualByProduct, expectedUniqueByProduct, { completeDomain: true }),
    latentUniqueMonthAfterProcessing: evaluateReportGroups(actualByMonth, expectedUniqueByMonth, { completeDomain: true }),
  };

  // Assemble report without leaking raw prediction arrays if huge, keep concise metrics + hashes
  const artifactFiles = [
    'scripts/challengeDataset.mjs',
    'scripts/runChallengeBenchmark.mjs',
    'src/research/paperBenchmark.js',
    'src/logic/entityResolution.js',
    'src/logic/bookMatching.js',
    'src/logic/normalize.js',
    'src/logic/researchEvaluation.js',
    'src/logic/fieldMapping.js',
    'src/logic/pipeline.js',
    'src/logic/qualityRules.js',
  ];

  const report = {
    version: 'challenge-benchmark-v1',
    status: 'CONFIRMATORY_SYNTHETIC_HELD_OUT_FAMILIES_KNOWN_BY_CONSTRUCTION',
    generatedAt: new Date().toISOString(),
    datasetManifest: dataset.manifest,
    datasetHash: crypto.createHash('sha256').update(JSON.stringify(dataset)).digest('hex'),
    codeHashes: Object.fromEntries(artifactFiles.map(f => [f, crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex')])),
    environment: { node: process.version, platform: process.platform, arch: process.arch, cpu: os.cpus()[0]?.model },
    splits: {
      developmentQueries: dev.queries.length,
      evaluationQueries: evalSet.queries.length,
      evaluationClusters: new Set(evalSet.clusters.values()).size,
    },
    tfidfDevTuning: {
      bestParams: bestTfidfDev,
      gridEvaluatedCount: devGrid.length,
    },
    rq1,
    rq2: Object.fromEntries(Object.entries(rq2Results).map(([id, r]) => [id, {
      optionsUsed: r.optionsUsed,
      metrics: r.metrics,
      comparisons: r.comparisons,
      timing: r.timing,
    }])),
    bootstrap,
    scenarioBreakdown,
    rq3,
    limitations: [
      'Dữ liệu book-challenge-v1 là dữ liệu tổng hợp có kiểm soát (KNOWN_BY_CONSTRUCTION), không phải giao dịch thực của doanh nghiệp.',
      'Mặc dù các họ sách giữa tập phát triển và tập đánh giá được tách hoàn toàn, bộ luật regex trong bookMatching.js được thiết kế theo đặc tả tiếng Việt chuẩn của nhóm.',
      'Các chỉ số RQ2 trên đây là kết quả tự động trước duyệt HITL (pre-HITL); đánh giá sau duyệt cần thí nghiệm người duyệt độc lập không nhìn đáp án.',
    ],
  };

  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(`${OUT_DIR}/report.json`, JSON.stringify(report, null, 2));

  const pct = v => (v == null ? 'null' : (100 * v).toFixed(2));
  const rq2Rows = Object.entries(rq2Results).map(([id, r]) => {
    const m = r.metrics;
    return `| ${id} | ${m.tp} | ${m.fp} | ${m.fn} | ${m.tn} | ${pct(m.precision)} | ${pct(m.recall)} | ${pct(m.f1)} | ${m.autoLinks} | ${m.review} | ${m.unresolved} | ${r.comparisons} | ${r.timing.median.toFixed(2)} |`;
  });

  const bootRows = bootstrap.map(b => (
    `| ${b.a} vs ${b.b} | ${b.point == null ? 'null' : (100 * b.point).toFixed(2)} pp | ${b.interval ? `[${(100 * b.interval[0]).toFixed(2)}, ${(100 * b.interval[1]).toFixed(2)}] pp` : 'null'} | ${b.clusters} |`
  ));

  const scenRows = trackedScenarios.map(sc => {
    const sb = scenarioBreakdown[sc];
    const fmt = m => `${m.tp}/${m.fp}/${m.fn}/${m.review}`;
    return `| ${sc} | ${sb.count} | ${fmt(sb.methods.EXACT_GUARDED)} | ${fmt(sb.methods.TOKEN_TITLE_ONLY)} | ${fmt(sb.methods.HYBRID_NO_CROSSWALK)} | ${fmt(sb.methods.HYBRID_NO_BOOK_GUARDS)} | ${fmt(sb.methods.HYBRID)} |`;
  });

  const summaryMd = `# Benchmark Độc lập \`book-challenge-v1\` — 19/11/2026

> **Trạng thái dữ liệu:** Dữ liệu tổng hợp có kiểm soát (\`KNOWN_BY_CONSTRUCTION\`), tách tuyệt đối 12 họ \`development\` (${dev.queries.length} dòng) và 24 họ \`evaluation\` + 6 sách ngoài Catalog (${evalSet.queries.length} dòng, ${new Set(evalSet.clusters.values()).size} clusters). Không phải giao dịch doanh nghiệp thật.

## 1. RQ1 — Ánh xạ cột & Chuẩn hóa (Evaluation Split: ${evalSet.queries.length} dòng)

| Hạng mục RQ1 | Mẫu số | Chính xác / F1 | Sửa sai ô vốn đúng | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| Ánh xạ lược đồ đầu vào (42 cột nguồn / 3 nguồn, 14 cột/nguồn) | ${rq1.mapping.evaluated} | F1 ${pct(rq1.mapping.f1)}% (P=${pct(rq1.mapping.precision)}%, R=${pct(rq1.mapping.recall)}%) | — | Bao gồm \`gia_dong\`, \`kenh\`, \`sourceSystem\`, \`shopId\`, \`sourceOrderLineId\`, \`sourceCodeType\` |
| Chuẩn hóa \`orderId\` | ${rq1.orderId.evaluated} | ${pct(rq1.orderId.accuracy)}% (${rq1.orderId.correct}/${rq1.orderId.evaluated}) | ${pct(rq1.orderId.falseCorrectionRate)}% (${rq1.orderId.falseCorrections}) | Trim + loại ký tự ẩn \`\\u200B\` |
| Chuẩn hóa \`date\` (\`canonicalDate\`) | ${rq1.date.evaluated} | ${pct(rq1.date.accuracy)}% (${rq1.date.correct}/${rq1.date.evaluated}) | ${pct(rq1.date.falseCorrectionRate)}% (${rq1.date.falseCorrections}) | Slash DMY, ngày kèm giờ, chữ VN, giữ \`null\` với ngày \`31/02/2026\` |
| Chuẩn hóa \`channel\` | ${rq1.channel.evaluated} | ${pct(rq1.channel.accuracy)}% (${rq1.channel.correct}/${rq1.channel.evaluated}) | ${pct(rq1.channel.falseCorrectionRate)}% (${rq1.channel.falseCorrections}) | POS, Shopee, Lazada |
| Chuẩn hóa \`status\` | ${rq1.status.evaluated} | ${pct(rq1.status.accuracy)}% (${rq1.status.correct}/${rq1.status.evaluated}) | ${pct(rq1.status.falseCorrectionRate)}% (${rq1.status.falseCorrections}) | Gồm alias \`Đã giao\` và giữ chờ \`Trả hàng/Hoàn tiền\` |

## 2. RQ2 — So sánh Baseline, Hybrid & Ablation (Pre-HITL, ${evalSet.queries.length} queries)

*Tham số \`TFIDF_DEV_TUNED\` chọn riêng trên \`development\` split (${dev.queries.length} queries): \`fuzzyHighThreshold = ${bestTfidfDev.fuzzyHighThreshold}\`, \`fuzzyConfirmThreshold = ${bestTfidfDev.fuzzyConfirmThreshold}\` (Dev F1 = ${pct(bestTfidfDev.f1)}%, Dev FP = ${bestTfidfDev.fp}).*

| Method | TP | FP | FN | TN | Precision % | Recall % | F1 % | Auto-link | Review | Unresolved | Similarity calls | Median ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
${rq2Rows.join('\n')}

### Paired Cluster Bootstrap (1.000 iterations, phân tầng trong/ngoài Catalog)

| Cặp so sánh | Chênh lệch điểm F1 | Khoảng tin cậy 95% | Số clusters |
| --- | ---: | ---: | ---: |
${bootRows.join('\n')}

### Phân tích chi tiết theo kịch bản khó (TP / FP / FN / Review)

| Kịch bản | Số dòng | Exact | Token-Only | No-Crosswalk | No-BookGuards | Hybrid (Full) |
| --- | ---: | :---: | :---: | :---: | :---: | :---: |
${scenRows.join('\n')}

## 3. RQ3 — Sai lệch báo cáo quản trị (Evaluation Split)

| Phép đối chiếu (so với thế giới sạch duy nhất trước lỗi) | MAE trước xử lý | MAE sau xử lý | Số nhóm |
| --- | ---: | ---: | ---: |
| Tổng hợp theo Kênh (\`Bao_Cao_Kenh\`) | ${rq3.latentUniqueChannelBaseline.mae.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ₫ | ${rq3.latentUniqueChannelAfterProcessing.mae.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ₫ | ${rq3.latentUniqueChannelAfterProcessing.evaluated} |
| Phân bổ theo Sản phẩm (\`Bao_Cao_San_Pham\`) | ${rq3.latentUniqueProductBaseline.mae.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ₫ | ${rq3.latentUniqueProductAfterProcessing.mae.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ₫ | ${rq3.latentUniqueProductAfterProcessing.evaluated} |
| Đối soát hợp đồng trên dữ liệu quan sát (\`observedContract\`) | — | ${rq3.observedContractBySource.mae.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ₫ | ${rq3.observedContractBySource.evaluated} |
| Phân bổ theo Tháng (\`Bao_Cao_Thang\`, tính phần chưa phân bổ) | — | ${rq3.latentUniqueMonthAfterProcessing.mae.toLocaleString('vi-VN', { maximumFractionDigits: 2 })} ₫ | ${rq3.latentUniqueMonthAfterProcessing.evaluated} |
`;

  fs.writeFileSync(`${OUT_DIR}/summary.md`, summaryMd);
  console.log(JSON.stringify({
    status: 'CHALLENGE_BENCHMARK_COMPLETED',
    outputDir: OUT_DIR,
    developmentQueries: dev.queries.length,
    evaluationQueries: evalSet.queries.length,
    tfidfDevTunedParams: bestTfidfDev,
    rq2Summary: Object.fromEntries(Object.entries(rq2Results).map(([k, v]) => [k, {
      tp: v.metrics.tp, fp: v.metrics.fp, fn: v.metrics.fn, tn: v.metrics.tn,
      f1: v.metrics.f1, precision: v.metrics.precision, recall: v.metrics.recall,
      review: v.metrics.review, comparisons: v.comparisons,
    }])),
  }, null, 2));
} finally {
  await server.close();
}
