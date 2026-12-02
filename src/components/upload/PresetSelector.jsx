import React from "react";
import { Target, Shield, Zap, CheckCircle2 } from "lucide-react";
import { HelpTip } from "../common/HelpTip";

// oxlint-disable-next-line react/only-export-components
export const PRESETS = {
  balanced: {
    id: "balanced",
    icon: Target,
    name: "Tiêu Chuẩn",
    badge: "Khuyên dùng",
    color: "indigo",
    shortDesc: "Tự ghép hợp lý, cân bằng tốc độ và độ chính xác.",
    detail:
      "Phù hợp bán hàng hằng ngày: gợi ý duyệt từ 70%, tự ghép từ 90% (khi đủ điều kiện ấn bản và biên điểm), báo lệch giá >30%.",
    config: {
      fuzzyConfirmThreshold: 70,
      fuzzyHighThreshold: 90,
      priceDeviationThreshold: 30,
      autoNormalizeChannels: true,
      autoNormalizeStatus: true,
    },
  },
  strict: {
    id: "strict",
    icon: Shield,
    name: "Nghiêm Ngặt",
    badge: "Chặt chẽ",
    color: "emerald",
    shortDesc: "Kiểm tra kỹ hơn, hạn chế tối đa ghép nhầm.",
    detail:
      "Phù hợp đối soát kế toán: gợi ý duyệt từ 85%, tự ghép từ 95% (khi đủ điều kiện ấn bản và biên điểm), báo lệch giá >15%.",
    config: {
      fuzzyConfirmThreshold: 85,
      fuzzyHighThreshold: 95,
      priceDeviationThreshold: 15,
      autoNormalizeChannels: true,
      autoNormalizeStatus: true,
    },
  },
  relaxed: {
    id: "relaxed",
    icon: Zap,
    name: "Tự Động Hóa Cao",
    badge: "Nhanh",
    color: "amber",
    shortDesc: "Tự ghép nhiều hơn để xử lý nhanh số lượng lớn.",
    detail:
      "Phù hợp xử lý nhanh đơn trực tuyến: gợi ý duyệt từ 55%, tự ghép từ 80% (vẫn chặn lệch ấn bản và Combo), báo lệch giá >50%.",
    config: {
      fuzzyConfirmThreshold: 55,
      fuzzyHighThreshold: 80,
      priceDeviationThreshold: 50,
      autoNormalizeChannels: true,
      autoNormalizeStatus: true,
    },
  },
};

export function PresetSelector({ activePresetId, onSelectPreset }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-3" role="group" aria-label="Chọn gói cấu hình">
      {Object.entries(PRESETS).map(([key, p]) => {
        const isSelected = activePresetId === key;
        const Icon = p.icon;

        return (
          <button
            key={key}
            type="button"
            aria-pressed={isSelected}
            aria-label={p.name}
            onClick={() => onSelectPreset(key)}
            className={`p-3.5 rounded-xl border-2 cursor-pointer transition-all flex flex-col justify-between text-left ${
              isSelected
                ? "border-indigo-600 bg-indigo-50/50 shadow-xs ring-1 ring-indigo-500/20"
                : "border-slate-200 hover:border-indigo-300 bg-white hover:bg-slate-50/70"
            }`}
          >
            <span className="block w-full">
              <span className="flex items-center justify-between gap-2 mb-2">
                <span
                  className={`w-8 h-8 shrink-0 rounded-lg flex items-center justify-center ${
                    isSelected
                      ? "bg-indigo-600 text-white"
                      : "bg-slate-100 text-slate-600"
                  }`}
                >
                  <Icon size={17} />
                </span>
                <span
                  className={`text-[11px] px-2 py-0.5 rounded-full font-semibold ${
                    isSelected
                      ? "bg-indigo-100 text-indigo-800"
                      : "bg-slate-100 text-slate-600"
                  }`}
                >
                  {p.badge}
                </span>
              </span>
              <span className="font-bold text-sm text-slate-900 flex items-center gap-1.5">
                <span>{p.name}</span>
                <HelpTip asSpan text={p.detail} />
              </span>
              <span className="block text-xs text-slate-600 mt-1 leading-snug">
                {p.shortDesc}
              </span>
            </span>

            <span
              className={`mt-3 pt-2 border-t flex items-center gap-1.5 text-xs font-semibold ${
                isSelected
                  ? "border-indigo-100 text-indigo-700"
                  : "border-slate-100 text-slate-400"
              }`}
            >
              <CheckCircle2 size={13} />
              <span>{isSelected ? "Đang chọn" : "Chọn gói này"}</span>
            </span>
          </button>
        );
      })}
    </div>
  );
}
