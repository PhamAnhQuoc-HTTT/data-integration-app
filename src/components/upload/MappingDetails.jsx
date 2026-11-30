import React from 'react';
import { FIELD_LABELS } from '../../logic/fieldMapping';
import { HelpTip } from '../common/HelpTip';

export function MappingDetails({ fileState, catalog = false }) {
  const { mapping = {}, headers = [] } = fileState;
  const fields = Object.entries(mapping).filter(([field, index]) => field !== 'branchColumns' && Number.isInteger(index) && index >= 0);
  const required = catalog ? ['ma_dinh_danh', 'ten_sp'] : ['ma_don', 'ngay', 'so_luong', 'trang_thai'];
  const missing = required.filter(field => !(mapping[field] >= 0));
  if (!catalog && !(mapping.gia >= 0) && !(mapping.gia_dong >= 0)) missing.push('gia');
  const priceNote = mapping.gia_dong >= 0
    ? 'Giá trị dòng sản phẩm sau giảm giá; không nhân tổng tiền dòng với số lượng lần nữa.'
    : mapping.gia >= 0
      ? 'Giá bán theo đơn vị × số lượng. Giá bìa chỉ để tham khảo.'
      : 'Chưa có cột giá bán để tính giá trị giao dịch.';
  return <details className="mt-3 text-xs">
    <summary className="cursor-pointer font-semibold text-indigo-700 inline-flex items-center gap-1.5">
      <span>Xem ánh xạ cột ({fields.length} trường)</span>
      {!catalog && <HelpTip asSpan text={priceNote} />}
    </summary>
    <div className="mt-2 overflow-x-auto rounded-lg border border-slate-200">
      <table className="w-full text-left text-[11px]">
        <thead className="bg-slate-100"><tr><th className="p-2">Trường hệ thống</th><th className="p-2">Cột nguồn</th></tr></thead>
        <tbody>{fields.map(([field, index]) => <tr key={field} className="border-t border-slate-100"><td className="p-2 font-medium">{FIELD_LABELS[field] || field}</td><td className="p-2 break-words">{headers[index]} <span className="text-slate-400">(cột {index + 1})</span></td></tr>)}</tbody>
      </table>
    </div>
    {missing.length > 0 && <p className="mt-2 text-amber-800 inline-flex items-center gap-1">Chưa ánh xạ: {missing.map(field => FIELD_LABELS[field] || field).join(', ')} <HelpTip text="Cần kiểm tra tệp nguồn; hệ thống không tự điền giá trị thiếu." /></p>}
    {mapping.branchColumns?.length > 0 && <p className="mt-2 text-amber-800 inline-flex items-center gap-1">Cột chi nhánh: {mapping.branchColumns.map(branch => headers[branch.colIndex ?? branch.index] || branch.branchName).join(', ')} <HelpTip text="Chưa tính vào doanh số hay tồn kho." /></p>}
  </details>;
}
