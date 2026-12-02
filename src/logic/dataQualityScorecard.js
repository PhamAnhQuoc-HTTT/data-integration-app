/**
 * 5-Dimension Output Data Quality Scorecard & 3-Bucket Action Triage.
 *
 * Implements quantitative quality scoring grounded in Wang & Strong (1996) and
 * ISO/IEC 25012 across five orthogonal dimensions plus operational action triage.
 */

const VALID_CHANNELS = new Set([
  'Shopee',
  'Lazada',
  'TikTok Shop',
  'POS',
  'FAHASA',
  'Tiki',
  'Website',
]);

const VALID_STATUSES = new Set([
  'Hoàn thành',
  'Đã hủy',
  'Đang xử lý',
  'Trả hàng',
  'Chờ đối soát trả hàng/hoàn tiền',
]);

const LINKED_STATUSES = new Set([
  'MATCHED_EXACT',
  'MATCHED_FUZZY_HIGH',
  'MATCHED_CONFIRMED_USER',
]);

const TIER1_EXACT_TIERS = new Set([
  'tier1_id_exact',
  'tier1_exact_id',
  'tier1_exact',
]);

const present = (value) => value != null && String(value).trim() !== '';

const pct = (numerator, denominator) =>
  denominator > 0 ? Number(((numerator / denominator) * 100).toFixed(1)) : 100;

function isPlainPositiveInt(value) {
  if (typeof value === 'number') return Number.isSafeInteger(value) && value > 0;
  if (typeof value !== 'string') return false;
  const trimmed = value.trim();
  if (!/^\d+$/.test(trimmed)) return false;
  const num = Number(trimmed);
  return Number.isSafeInteger(num) && num > 0;
}

function isPlainNonNegativeNumber(value) {
  if (typeof value === 'number') return Number.isFinite(value) && value >= 0;
  if (typeof value !== 'string') return false;
  const trimmed = value.trim();
  if (!/^\d+(?:\.\d+)?$/.test(trimmed)) return false;
  const num = Number(trimmed);
  return Number.isFinite(num) && num >= 0;
}

function summarizeIncludedReports(integratedRows, businessReports) {
  if (
    businessReports &&
    Number.isFinite(businessReports.total) &&
    Number.isFinite(businessReports.unallocatedProduct)
  ) {
    return {
      total: businessReports.total,
      unallocatedProduct: businessReports.unallocatedProduct,
    };
  }
  let total = 0;
  let unallocatedProduct = 0;
  for (const row of integratedRows) {
    if (row.revenueDisposition !== 'INCLUDED' || !Number.isFinite(row.thanh_tien)) continue;
    total += row.thanh_tien;
    if (!(LINKED_STATUSES.has(row.matchStatus) && row.canonicalEntityId)) {
      unallocatedProduct += row.thanh_tien;
    }
  }
  return { total, unallocatedProduct };
}

/**
 * Compute the 5-dimension Data Quality Scorecard and 3-bucket issue triage
 * for an integrated dataset snapshot.
 */
export function buildDataQualityScorecard(integratedRows = [], businessReports = null) {
  const rows = Array.isArray(integratedRows) ? integratedRows : [];
  const totalRows = rows.length;
  const reports = summarizeIncludedReports(rows, businessReports);

  let validRows = 0;
  let rawValidRows = 0;
  let confirmedDateRows = 0;
  let rawIsoRows = 0;
  let consistentRows = 0;
  let rawConsistentRows = 0;
  let uniqueSafeRows = 0;
  let weakDuplicateRows = 0;
  let linkedRows = 0;
  let exactLinkedRows = 0;
  let exactAllocatedAmount = 0;

  let autoFixedCount = 0;
  let needsConfirmationCount = 0;
  let flaggedOnlyCount = 0;
  let affectedRowCount = 0;
  let cleanIncludedRowCount = 0;

  for (const row of rows) {
    const orig = row.original || row;
    const isUnpivoted = Boolean(row._isUnpivoted);
    const hasOrderId = present(row.ma_don);
    const isValidDisp =
      !isUnpivoted &&
      hasOrderId &&
      row.revenueDisposition !== 'INVALID_VALUE' &&
      row.revenueDisposition !== 'UNKNOWN_DATA_TYPE';
    if (isValidDisp) validRows++;

    const rawOrderId = orig.__raw_ma_don ?? row.__raw_ma_don ?? row.ma_don;
    const rawQty = orig.so_luong;
    const rawPriceOrLine =
      row.__priceBasis === 'PRODUCT_LINE_AFTER_DISCOUNT' ? orig.gia_dong : orig.gia;
    if (
      !isUnpivoted &&
      present(rawOrderId) &&
      String(rawOrderId) === String(row.ma_don ?? '') &&
      isPlainPositiveInt(rawQty) &&
      isPlainNonNegativeNumber(rawPriceOrLine)
    ) {
      rawValidRows++;
    }

    if (row.dateValidity === 'VALID_CONFIRMED') {
      confirmedDateRows++;
      if (/^\d{4}-\d{2}-\d{2}$/.test(String(orig.__raw_ngay ?? row.__raw_ngay ?? '').trim())) {
        rawIsoRows++;
      }
    }

    if (VALID_CHANNELS.has(row.kenh) && VALID_STATUSES.has(row.trang_thai)) {
      consistentRows++;
    }
    const rawKenh = String(orig.__raw_kenh ?? row.__raw_kenh ?? '').trim();
    const rawStatus = String(orig.__raw_trang_thai ?? row.__raw_trang_thai ?? '').trim();
    if (VALID_CHANNELS.has(rawKenh) && VALID_STATUSES.has(rawStatus) && !present(orig.hoan_tra)) {
      rawConsistentRows++;
    }

    if (row.duplicateStatus !== 'REVIEW_REQUIRED') uniqueSafeRows++;
    if (row.duplicateStatus === 'POSSIBLE_DUPLICATE' && !row.duplicateFirst) {
      weakDuplicateRows++;
    }

    const isLinked = LINKED_STATUSES.has(row.matchStatus);
    if (isLinked) linkedRows++;
    if (TIER1_EXACT_TIERS.has(row.matchTier)) {
      exactLinkedRows++;
      if (row.revenueDisposition === 'INCLUDED' && Number.isFinite(row.thanh_tien) && row.canonicalEntityId) {
        exactAllocatedAmount += row.thanh_tien;
      }
    }

    if (row.revenueDisposition === 'INCLUDED') cleanIncludedRowCount++;

    const rowIssues = Array.isArray(row.issues) ? row.issues : [];
    if (rowIssues.length > 0) affectedRowCount++;
    for (const iss of rowIssues) {
      if (iss.severity === 'AUTO_FIXED') autoFixedCount++;
      else if (iss.severity === 'NEEDS_CONFIRMATION') needsConfirmationCount++;
      else if (iss.severity === 'FLAGGED_ONLY') flaggedOnlyCount++;
    }
  }

  const allocatedAmount =
    reports.total > 0 ? Math.max(0, reports.total - (reports.unallocatedProduct || 0)) : 0;

  const readinessScore =
    reports.total > 0 ? pct(allocatedAmount, reports.total) : pct(linkedRows, totalRows);
  const rawReadinessScore =
    reports.total > 0 ? pct(exactAllocatedAmount, reports.total) : pct(exactLinkedRows, totalRows);

  const dimensions = [
    {
      key: 'validity',
      code: 'Q_val',
      label: 'Hợp lệ miền giá trị',
      standardRef: 'ISO 25012 Accuracy (syntactic)',
      passedCount: validRows,
      totalCount: totalRows,
      score: pct(validRows, totalRows),
      rawScore: pct(rawValidRows, totalRows),
      detail: `${validRows}/${totalRows} dòng có mã đơn, SL và giá hợp lệ`,
    },
    {
      key: 'temporal',
      code: 'Q_temp',
      label: 'Xác thực thời gian',
      standardRef: 'Wang & Strong Timeliness / ISO 25012 Currentness',
      passedCount: confirmedDateRows,
      totalCount: totalRows,
      score: pct(confirmedDateRows, totalRows),
      rawScore: pct(rawIsoRows, totalRows),
      detail: `${confirmedDateRows}/${totalRows} dòng đạt chuẩn ngày VALID_CONFIRMED`,
    },
    {
      key: 'consistency',
      code: 'Q_sem',
      label: 'Nhất quán ngữ nghĩa',
      standardRef: 'ISO 25012 Consistency',
      passedCount: consistentRows,
      totalCount: totalRows,
      score: pct(consistentRows, totalRows),
      rawScore: pct(rawConsistentRows, totalRows),
      detail: `${consistentRows}/${totalRows} dòng chuẩn hóa kênh & trạng thái`,
    },
    {
      key: 'uniqueness',
      code: 'Q_uniq',
      label: 'Duy nhất giao dịch',
      standardRef: 'ISO 25012 Consistency',
      passedCount: uniqueSafeRows,
      totalCount: totalRows,
      score: pct(uniqueSafeRows, totalRows),
      rawScore: pct(uniqueSafeRows, totalRows),
      detail: `${uniqueSafeRows}/${totalRows} dòng không kẹt lặp khóa mạnh (${weakDuplicateRows} nghi trùng khóa yếu)`,
    },
    {
      key: 'readiness',
      code: 'Q_ready',
      label: 'Sẵn sàng phân bổ SP',
      standardRef: 'Wang & Strong Completeness',
      passedCount: linkedRows,
      totalCount: totalRows,
      score: readinessScore,
      rawScore: rawReadinessScore,
      detail:
        reports.total > 0
          ? `${allocatedAmount.toLocaleString('vi-VN')}/${reports.total.toLocaleString('vi-VN')} ₫ đã phân bổ mã SP`
          : `${linkedRows}/${totalRows} dòng đã liên kết thực thể`,
    },
  ];

  const overallScore =
    totalRows > 0
      ? Number((dimensions.reduce((sum, d) => sum + d.score, 0) / dimensions.length).toFixed(1))
      : 100;
  const rawOverallScore =
    totalRows > 0
      ? Number((dimensions.reduce((sum, d) => sum + d.rawScore, 0) / dimensions.length).toFixed(1))
      : 100;

  return {
    totalRows,
    overallScore,
    rawOverallScore,
    dimensions,
    triage: {
      autoFixedCount,
      needsConfirmationCount,
      flaggedOnlyCount,
      totalIssues: autoFixedCount + needsConfirmationCount + flaggedOnlyCount,
      affectedRowCount,
      cleanIncludedRowCount,
    },
  };
}
