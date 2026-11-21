/**
 * Chuẩn hóa giá trị: văn bản, số, ngày tháng, mã định danh.
 * Dùng chung cho mọi ngành hàng — không gắn cứng theo 1 loại sản phẩm cụ thể.
 */

export function removeDiacritics(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d")
    .replace(/Đ/g, "D");
}

/** Trim + gộp khoảng trắng thừa, GIỮ NGUYÊN dấu tiếng Việt (dùng để hiển thị). */
export function normalizeText(value) {
  if (value === null || value === undefined) return null;
  const text = String(value).normalize("NFC").trim().replace(/\s+/g, " ");
  return text === "" ? null : text;
}

/** Khóa SO KHỚP bỏ dấu và dấu câu, giữ thông tin trong ngoặc. */
export function normalizeTextForMatching(value) {
  if (value === null || value === undefined) return "";
  let text = String(value).trim().toLowerCase();
  // Parentheses may contain edition, volume or language evidence. Preserve
  // their content; only punctuation is removed below.
  text = removeDiacritics(text).toLowerCase();
  text = text.replace(/[^a-z0-9\s]/g, " ");
  text = text.replace(/\s+/g, " ").trim();
  return text;
}

/** Chuẩn hóa mã định danh: bỏ khoảng trắng/gạch nối, viết hoa toàn bộ. */
export function normalizeIdCode(value) {
  if (value === null || value === undefined) return null;
  const text = String(value).replace(/[\s-]/g, "").toUpperCase();
  return text === "" ? null : text;
}

/**
 * Chuẩn hóa số: loại bỏ ký hiệu tiền tệ, xử lý dấu phân cách hàng nghìn/thập phân.
 * Trả về Number hoặc null nếu không parse được.
 */
export function normalizeNumber(value) {
  if (value === null || value === undefined) return null;
  if (typeof value === "number") return Number.isFinite(value) ? value : null;
  let text = String(value).trim();
  if (text === "") return null;
  text = text.replace(/(?:vnd|vnđ|đ|₫|\$)/gi, "").trim();
  if (!/^-?\d+(?:[.,]\d+)*$/.test(text)) return null;
  if (text === "") return null;

  const lastComma = text.lastIndexOf(",");
  const lastDot = text.lastIndexOf(".");
  if (lastComma !== -1 && lastDot !== -1) {
    if (!/^-?(?:\d{1,3}(?:\.\d{3})+|\d+),\d+$/.test(text) && !/^-?(?:\d{1,3}(?:,\d{3})+|\d+)\.\d+$/.test(text)) return null;
    if (lastComma > lastDot) {
      text = text.replace(/\./g, "").replace(",", ".");
    } else {
      text = text.replace(/,/g, "");
    }
  } else if (lastComma !== -1) {
    if ((text.match(/,/g) || []).length > 1 && !/^-?\d{1,3}(,\d{3})+$/.test(text)) return null;
    const decimals = text.length - lastComma - 1;
    text = decimals === 3 ? text.replace(/,/g, "") : text.replace(",", ".");
  } else if (lastDot !== -1) {
    if ((text.match(/\./g) || []).length > 1 && !/^-?\d{1,3}(\.\d{3})+$/.test(text)) return null;
    const decimals = text.length - lastDot - 1;
    if (decimals === 3) text = text.replace(/\./g, "");
  }
  const n = Number(text);
  return Number.isFinite(n) ? n : null;
}

function validCalendarDate(y, m, d) {
  return y >= 1000 && m >= 1 && m <= 12 && d >= 1 && d <= new Date(Date.UTC(y, m, 0)).getUTCDate();
}

const DATE_PATTERNS = [
  { re: /^(\d{1,2})\/(\d{1,2})\/(\d{4})$/, order: ["d", "m", "y"] }, // dd/mm/yyyy
  { re: /^(\d{4})-(\d{1,2})-(\d{1,2})$/, order: ["y", "m", "d"] }, // yyyy-mm-dd
  { re: /^(\d{1,2})-(\d{1,2})-(\d{4})$/, order: ["d", "m", "y"] }, // dd-mm-yyyy
  { re: /^(\d{1,2})\.(\d{1,2})\.(\d{4})$/, order: ["d", "m", "y"] }, // dd.mm.yyyy
  { re: /^(\d{4})\/(\d{1,2})\/(\d{1,2})$/, order: ["y", "m", "d"] }, // yyyy/mm/dd
];

/** Thử các định dạng ngày phổ biến ở VN, trả về chuẩn ISO (yyyy-mm-dd) hoặc null. */
export function normalizeDate(value) {
  if (value === null || value === undefined) return null;
  if (value instanceof Date) {
    if (isNaN(value.getTime())) return null;
    const y = value.getFullYear();
    const m = String(value.getMonth() + 1).padStart(2, "0");
    const d = String(value.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }
  const text = String(value).trim();
  if (text === "") return null;

  // Hỗ trợ số serial ngày của Excel (ví dụ 45868)
  if (/^\d{5}(?:\.\d+)?$/.test(text)) {
    const serial = Math.floor(Number(text));
    const date = new Date((serial - 25569) * 86400 * 1000);
    if (!isNaN(date.getTime())) {
      const y = date.getUTCFullYear();
      const m = String(date.getUTCMonth() + 1).padStart(2, "0");
      const d = String(date.getUTCDate()).padStart(2, "0");
      return `${y}-${m}-${d}`;
    }
  }

  // 1. Khớp dạng chữ tiếng Việt: ngày DD tháng MM năm YYYY
  const vnMatch = text.match(/ngày\s*(\d{1,2})\s*tháng\s*(\d{1,2})\s*năm\s*(\d{4})/i);
  if (vnMatch) {
    const d = parseInt(vnMatch[1], 10);
    const m = parseInt(vnMatch[2], 10);
    const y = parseInt(vnMatch[3], 10);
    if (validCalendarDate(y, m, d)) {
      return `${y}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    }
    return null;
  }

  // 2. Bỏ phần giờ nếu có ở đuôi (VD: "29-07-2025 11:41:00" -> "29-07-2025")
  const cleanDateText = text.replace(/[T\s]+\d{1,2}:\d{2}(?::\d{2})?.*$/, "").trim();
  // Unambiguous US slash dates; ambiguous dates retain the VN day-first convention.
  const us = cleanDateText.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (us && Number(us[2]) > 12 && validCalendarDate(Number(us[3]), Number(us[1]), Number(us[2]))) {
    return `${us[3]}-${us[1].padStart(2, '0')}-${us[2].padStart(2, '0')}`;
  }

  for (const { re, order } of DATE_PATTERNS) {
    const m = cleanDateText.match(re);
    if (m) {
      const parts = {};
      order.forEach((key, i) => { parts[key] = parseInt(m[i + 1], 10); });
      const { y, m: mo, d } = parts;
      if (validCalendarDate(y, mo, d)) {
        return `${y}-${String(mo).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
      }
      return null;
    }
  }
  return null;
}

export function isValidDate(value) {
  return normalizeDate(value) !== null;
}

export function normalizeTransactionStatus(status, returnStatus, { noReturnMarkers = [] } = {}) {
  const value = removeDiacritics(returnStatus || '').toLowerCase().trim();
  // Main cancellation/refund evidence must not be hidden by an auxiliary
  // request, rejected request or an empty marker.
  const main = normalizeOrderStatus(status);
  if (/^(da hoan tien|refunded|refund completed|da tra hang|returned)$/.test(value)) return 'Trả hàng';
  if (main === 'Đã hủy' || main === 'Trả hàng') return main;
  if (/^(cancelled|canceled|da huy)$/.test(value)) return 'Đã hủy';
  if (/^(return rejected|refund rejected|return request rejected|refund request rejected|yeu cau (tra hang|hoan tien) bi tu choi|tu choi (tra hang|hoan tien))$/.test(value)) return main;
  const markers = noReturnMarkers.map(v => removeDiacritics(String(v)).toLowerCase().trim());
  if (markers.includes(value)) return main;
  if (value && !/^(khong tra hang|no return|none|not requested)$/.test(value)) return 'Chờ đối soát trả hàng/hoàn tiền';
  return main;
}

/** Preserve the operational date alongside its evidential status. */
export function dateEvidence(value, locale = null) {
  const raw = String(value ?? '').trim();
  if (!raw) return { canonicalDate: null, dateValidity: 'MISSING' };
  const parts = raw.match(/^(\d{1,2})([/.-])(\d{1,2})\2(\d{4})(?:$|[T\s])/);
  if (parts) {
    const first = Number(parts[1]), second = Number(parts[3]), year = Number(parts[4]);
    const ambiguous = first <= 12 && second <= 12 && first !== second;
    if (ambiguous && !['DMY', 'MDY'].includes(locale)) return { canonicalDate: null, dateValidity: 'AMBIGUOUS_LOCALE' };
    const monthFirst = locale === 'MDY' || (!locale && second > 12);
    const day = monthFirst ? second : first, month = monthFirst ? first : second;
    return validCalendarDate(year, month, day)
      ? { canonicalDate: `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`, dateValidity: 'VALID_CONFIRMED' }
      : { canonicalDate: null, dateValidity: 'INVALID' };
  }
  const iso = normalizeDate(value);
  return { canonicalDate: iso, dateValidity: iso ? 'VALID_CONFIRMED' : 'INVALID' };
}

// ----------------------------------------------------------------------
// CÁC HÀM BỔ SUNG
// ----------------------------------------------------------------------

/** 
 * Chuẩn hóa mã đơn hàng: Trim, xóa các ký tự ẩn/không in được, chuẩn hóa khoảng trắng.
 * Trả về chuỗi đã dọn dẹp hoặc null.
 */
export function normalizeOrderId(value) {
  if (value === null || value === undefined) return null;
  // oxlint-disable-next-line no-control-regex
  let text = String(value).replace(/[\x00-\x1F\x7F-\x9F\u200B-\u200D\uFEFF]/g, "").trim().replace(/\s+/g, " ");
  return text === "" ? null : text;
}

/**
 * Kiểm tra mã ISBN-13 (thuật toán checksum modulo 10).
 * Input đã được chuẩn hóa (chỉ gồm 13 chữ số).
 * @param {string} code - Mã cần kiểm tra
 * @returns {{valid: boolean, cleaned: string}} Kết quả kiểm tra và mã đã chuẩn hóa
 */
export function validateISBN13(code) {
  if (!code || typeof code !== "string" || code.length !== 13 || !/^\d{13}$/.test(code)) {
    return { valid: false, cleaned: code || "" };
  }
  let sum = 0;
  for (let i = 0; i < 12; i++) {
    const digit = parseInt(code[i], 10);
    sum += (i % 2 === 0) ? digit : digit * 3;
  }
  const checkDigit = (10 - (sum % 10)) % 10;
  return {
    valid: checkDigit === parseInt(code[12], 10),
    cleaned: code
  };
}

/**
 * Kiểm tra mã EAN-13 (Cùng thuật toán checksum với ISBN-13).
 * @param {string} code - Mã cần kiểm tra
 * @returns {{valid: boolean, cleaned: string}} Kết quả kiểm tra và mã đã chuẩn hóa
 */
export function validateEAN13(code) {
  return validateISBN13(code);
}

/**
 * Chuẩn hóa kênh bán hàng: Ánh xạ các biến thể về dạng chuẩn.
 * @param {string|null|undefined} value - Giá trị cần chuẩn hóa
 * @returns {string|null} Tên kênh đã chuẩn hóa
 */
export function normalizeChannel(value) {
  if (value === null || value === undefined) return null;
  const original = String(value).trim();
  if (original === "") return null;
  
  const matchStr = removeDiacritics(original).toLowerCase().replace(/[_\-.]+/g, " ").replace(/\s+/g, " ").trim();
  
  const map = {
    'shopee': 'Shopee',
    'shopee vn': 'Shopee',
    'shopee mall': 'Shopee',
    'lazada': 'Lazada',
    'lazada vn': 'Lazada',
    'lazada mall': 'Lazada',
    'tiktok': 'TikTok Shop',
    'tiktok shop': 'TikTok Shop',
    'tik tok': 'TikTok Shop',
    'tik tok shop': 'TikTok Shop',
    'tiktokshop': 'TikTok Shop',
    'pos': 'POS',
    'tai quay': 'POS',
    'cua hang': 'POS',
    'offline': 'POS',
    'tai cua hang': 'POS'
  };
  
  return Object.hasOwn(map, matchStr) ? map[matchStr] : original;
}

/**
 * Chuẩn hóa trạng thái đơn hàng: Ánh xạ các biến thể về dạng chuẩn.
 * @param {string|null|undefined} value - Giá trị cần chuẩn hóa
 * @returns {string|null} Trạng thái đã chuẩn hóa
 */
export function normalizeOrderStatus(value) {
  if (value === null || value === undefined) return null;
  const original = String(value).trim();
  if (original === "") return null;
  
  const matchStr = removeDiacritics(original).toLowerCase().replace(/\s+/g, " ").trim();
  
  const map = {
    'da giao': 'Hoàn thành',
    'hoan thanh': 'Hoàn thành',
    'completed': 'Hoàn thành',
    'giao thanh cong': 'Hoàn thành',
    'thanh cong': 'Hoàn thành',
    'delivered': 'Hoàn thành',
    'da huy': 'Đã hủy',
    'cancelled': 'Đã hủy',
    'canceled': 'Đã hủy',
    'huy': 'Đã hủy',
    'huy don': 'Đã hủy',
    'dang xu ly': 'Đang xử lý',
    'processing': 'Đang xử lý',
    'cho xac nhan': 'Đang xử lý',
    'pending': 'Đang xử lý',
    'dang giao': 'Đang xử lý',
    'shipping': 'Đang xử lý',
    'dang van chuyen': 'Đang xử lý',
    'tra hang/hoan tien': 'Chờ đối soát trả hàng/hoàn tiền',
    'cho doi soat tra hang/hoan tien': 'Chờ đối soát trả hàng/hoàn tiền',
    'tra hang': 'Trả hàng',
    'returned': 'Trả hàng',
    'hoan tra': 'Trả hàng',
    'refund': 'Chờ đối soát trả hàng/hoàn tiền',
    'hoan tien': 'Chờ đối soát trả hàng/hoàn tiền',
    'da hoan tien': 'Trả hàng',
    'refund completed': 'Trả hàng',
    'da tra hang': 'Trả hàng',
    'refunded': 'Trả hàng'
  };
  
  return Object.hasOwn(map, matchStr) ? map[matchStr] : original;
}

/**
 * Chuẩn hóa thương hiệu/nhà xuất bản: Gộp khoảng trắng, áp dụng alias.
 * @param {string|null|undefined} value - Giá trị cần chuẩn hóa
 * @returns {string|null} Thương hiệu đã chuẩn hóa
 */
export function normalizeBrand(value) {
  const normValue = normalizeText(value);
  if (!normValue) return null;
  
  const matchStr = removeDiacritics(normValue).toLowerCase().replace(/\s+/g, " ").trim();
  
  // 1. Sách & NXB
  if (matchStr.includes("kim dong")) return "NXB Kim Đồng";
  if (matchStr.includes("nha xuat ban tre") || matchStr.includes("nxb tre") || matchStr === "tre") return "NXB Trẻ";
  if (matchStr.includes("nha nam")) return "Nhã Nam";
  if (matchStr.includes("hoi nha van")) return "NXB Hội Nhà Văn";
  if (matchStr.includes("the gioi")) return "NXB Thế Giới";
  if (matchStr.includes("tong hop")) return "NXB Tổng Hợp TP.HCM";
  if (matchStr.includes("giao duc")) return "NXB Giáo Dục";
  if (matchStr.includes("van hoc")) return "NXB Văn Học";
  
  // 2. Thời trang & May mặc
  if (matchStr.includes("coolmate") || matchStr.includes("cool mate")) return "Coolmate";
  if (matchStr.includes("canifa")) return "Canifa";
  if (matchStr.includes("uniqlo")) return "Uniqlo";
  if (matchStr.includes("zara")) return "Zara";
  if (matchStr.includes("bitis") || matchStr.includes("biti's")) return "Biti's";
  if (matchStr.includes("nike")) return "Nike";
  if (matchStr.includes("adidas")) return "Adidas";

  // 3. Điện máy & Gia dụng
  if (matchStr.includes("sunhouse")) return "Sunhouse";
  if (matchStr.includes("philips")) return "Philips";
  if (matchStr.includes("lock&lock") || matchStr.includes("lock and lock") || matchStr.includes("locknlock")) return "Lock&Lock";
  if (matchStr.includes("xiaomi")) return "Xiaomi";
  if (matchStr.includes("panasonic")) return "Panasonic";
  if (matchStr.includes("samsung")) return "Samsung";

  // 4. Mỹ phẩm & Làm đẹp
  if (matchStr.includes("cocoon")) return "Cocoon";
  if (matchStr.includes("la roche") || matchStr.includes("laroche")) return "La Roche-Posay";
  if (matchStr.includes("cerave")) return "CeraVe";
  if (matchStr.includes("loreal") || matchStr.includes("l'oreal")) return "L'Oréal";
  if (matchStr.includes("innisfree")) return "Innisfree";
  if (matchStr.includes("simple")) return "Simple";
  
  return normValue;
}
