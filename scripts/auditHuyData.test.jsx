import { describe, it, expect } from 'vitest';
import fs from 'node:fs';
import path from 'node:path';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import XLSX from 'xlsx';
import { readSources, independentExpectations, diagnoseSources, schemas, auditDir } from './auditHuyData.mjs';
import { detectFields } from '../src/logic/fieldMapping';
import { runPipeline, applyManualDecisions } from '../src/logic/pipeline';
import { getExportData } from '../src/logic/exportData';
import { reconciliationCounts } from '../src/logic/reconciliation';
import { ScientificReportTab } from '../src/components/tabs/ScientificReportTab';
import { HitlWorkbenchTab } from '../src/components/tabs/HitlWorkbenchTab';

const files = readSources();
const groundTruthPath = path.join(auditDir, 'ground_truth_review.json');
const groundTruthBefore = fs.existsSync(groundTruthPath) ? fs.readFileSync(groundTruthPath) : null;
const expected = independentExpectations(files);
const diagnosis = diagnoseSources(files, expected);
// Reproduce App.parseToFileState: array bytes, cellDates:true, first sheet, header row.
const prepared = files.map(f=>{
  const bytes=fs.readFileSync(f.resolvedPath);
  const wb=XLSX.read(new Uint8Array(bytes),{type:'array',cellDates:true});
  const [headers,...dataRows]=XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]],{header:1,defval:''});
  return {...f,headers,dataRows,mapping:detectFields(headers),channelLabel:schemas[f.fileName].channel};
});
const catalog = prepared.find(f=>!f.channelLabel), orders = prepared.filter(f=>f.channelLabel);
const result = runPipeline(orders, catalog);
const fieldPairs = {order:'ma_don',id:'ma_dinh_danh',title:'ten_sp',date:'ngay',status:'trang_thai',refund:'hoan_tra',variant:'phan_loai',qty:'so_luong',price:'gia',amount:'gia_dong',publisher:'thuong_hieu',supplier:'ten_ncc',supplierId:'ma_ncc',listPrice:'gia_chuan'};
const mappings=prepared.map(f=>({fileName:f.fileName, columns:f.headers.length, mapping:Object.fromEntries(Object.entries(f.mapping).filter(([k])=>k!=='branchColumns').map(([key,i])=>[key,i>=0?f.headers[i]:null]))}));
const mismatches=[];
function compare(field,actual,wanted,reference) {
  const same=typeof actual==='number'&&typeof wanted==='number'?Math.abs(actual-wanted)<0.000001:actual===wanted;
  if(!same)mismatches.push({reference,field,actual,expected:wanted});
}
expected.rows.forEach((e,i)=>{
  const r=result.integrated[i], reference=`${e.fileName}:${e.sourceRow}`;
  for(const [field,wanted] of Object.entries({nguon:e.fileName,__sourceRow:e.sourceRow,ma_don:e.order,so_luong:e.qty,gia:e.price,thanh_tien:e.lineAmount,trang_thai:e.status,revenueDisposition:e.disposition,matchStatus:e.expectedMatchStatus}))compare(field,r[field],wanted,reference);
  compare('catalogId',r.matched?.ma_dinh_danh||null,e.catalogId,reference);
  if(e.date)compare('date',r.ngay,e.date,reference);
  else compare('date_not_invented',r.ngay,e.rawDate,reference);
});
const staticReport=renderToStaticMarkup(<ScientificReportTab result={result} config={result.runConfig} liveMatchRate={96}/>);
const staticHitl=renderToStaticMarkup(<HitlWorkbenchTab pendingConfirmations={result.pendingConfirmations} manualConfirmations={new Map()} onManualDecision={()=>{}} config={result.runConfig}/>);
const alternateRuns=[];
for(const resolutionStrategy of ['BIPARTITE','CLUSTERING','MASTER_SOURCE']) {
  for(const masterSourceIndex of resolutionStrategy==='MASTER_SOURCE'?[0,1,2,3]:[0]) {
    try {
      const r=runPipeline(orders,null,{resolutionStrategy,masterSourceIndex});
      alternateRuns.push({resolutionStrategy,masterSourceIndex,masterFile:orders[masterSourceIndex].fileName,rows:r.stats.totalRows,matched:r.stats.matchedCount,revenue:r.revenueTotal,hitl:reconciliationCounts(r.pendingConfirmations,new Map()),invalidProductKey:r.integrated.some(row=>row.productKey==='CAT:-1'),proposalSamples:r.pendingConfirmations.filter(row=>row.matchStatus==='NEEDS_CONFIRMATION').slice(0,3).map(row=>({source:row.nguon,sourceRow:row.__sourceRow,order:row.ma_don,title:row.original.ten_sp,variant:row.phan_loai,score:row.matchScore,candidateTitle:row.matched?.ten_sp,candidateVariant:row.matched?.phan_loai}))});
    } catch(error) { alternateRuns.push({resolutionStrategy,masterSourceIndex,error:error.message}); }
  }
}
const qualityMessages=result.issues.reduce((totals,issue)=>{const key=issue.detail.startsWith('ISBN-13 sai checksum:')?'mock_isbn_checksum':issue.detail.replace(/\d+/g,'#');totals[key]=(totals[key]||0)+1;return totals;},{});
fs.mkdirSync(auditDir,{recursive:true});
fs.writeFileSync(path.join(auditDir,'audit.json'),JSON.stringify({asOf:'2026-10-10',sourceHashes:files.map(f=>({fileName:f.fileName,sha256:f.sha256,rows:f.dataRows.length,columns:f.headers.length})),expected:expected.summary,actual:{stats:result.stats,revenueTotal:result.revenueTotal,revenueByChannel:result.revenueByChannel,resolutionStats:result.resolutionStats,governanceAudit:result.governanceAudit,normStats:result.normStats,issuesSummary:result.issuesSummary,issuesCount:result.issues.length,hitl:reconciliationCounts(result.pendingConfirmations,new Map())},mappings,mismatches,diagnosis,alternateRuns,qualityMessages,normalizationLabelDiagnostic:{orderIdChanges:expected.rows.filter(r=>r.raw[files.find(f=>f.fileName===r.fileName).headers.indexOf(schemas[r.fileName].order)]!==r.order).length,productIdChanges:expected.rows.filter(r=>r.raw[files.find(f=>f.fileName===r.fileName).headers.indexOf(schemas[r.fileName].id)]!==r.id).length},unlinked:expected.rows.filter(r=>!r.catalogId).map(({raw:_raw,...r})=>r),metadataGaps:{catalogSuppliersRetained:result.synthesizedCatalog.filter(c=>c.ma_ncc||c.ten_ncc).length,exportedSuppliersPresent:result.integrated.filter(r=>r.ma_ncc||r.ten_ncc).length,catalogPriceCopiedToExport:result.integrated.filter(r=>r.gia_bia!==''&&r.gia_bia!=null).length},labelDiagnostics:{falseMissingCatalogMessages:result.issues.filter(i=>i.detail.includes('không tồn tại trong danh mục')).length,falseRevenueRecordedMessages:result.issues.filter(i=>i.detail.includes('vẫn ghi nhận doanh thu')).length,crossChannelPriceRowsOnCombo:result.issues.filter(i=>i.detail.startsWith('Giá bán')&&i.detail.includes('ở kênh')&&result.integrated[i.rowIndex].phan_loai==='Combo').length}},null,2));
fs.writeFileSync(path.join(auditDir,'row_expectations.json'),JSON.stringify(expected.rows.map(({raw:_raw,...r})=>r),null,2));
// Ground Truth is reviewer-owned. Tests must never create or overwrite its labels.

describe('Huy data audit against an independent contract oracle (not Ground Truth accuracy)',()=>{
  it('maps the exact source columns in all five files',()=>{
    for(const f of prepared)for(const [field,header] of Object.entries(schemas[f.fileName])) {
      if(field==='channel')continue;
      expect(f.headers[f.mapping[fieldPairs[field]]],`${f.fileName}:${field}`).toBe(header);
    }
  });
  it('reconciles every row with independently computed quantities, money, status, dates and links',()=>{
    expect(result.integrated).toHaveLength(266);
    expect(mismatches).toEqual([]);
    expect(result.revenueTotal).toBe(expected.summary.eligibleValue);
    expect(result.governanceAudit.rawRevenueTotal).toBe(expected.summary.rawValue);
    expect(result.governanceAudit.cancelledRevenuePrevented).toBe(expected.summary.cancelledValue);
    expect(result.governanceAudit.unconfirmedRevenue).toBe(expected.summary.pendingStatusValue);
    expect(result.governanceAudit.duplicateRevenueDiscrepancy).toBe(diagnosis.duplicateCandidateValue);
    expect(result.revenueByChannel.map(r=>r.doanhThu).sort((a,b)=>a-b)).toEqual(expected.summary.channels.map(r=>r.eligibleAmount).sort((a,b)=>a-b));
  });
  it('keeps eleven combo records unlinked with no artificial HITL proposals',()=>{
    expect(reconciliationCounts(result.pendingConfirmations,new Map())).toEqual({pending:0,reviewed:0,unlinked:11});
    expect(expected.rows.filter(r=>!r.catalogId).every(r=>r.variant==='Combo')).toBe(true);
    expect(staticHitl).not.toContain('Chấp thuận ghép');
    expect(staticHitl).toContain('11 dòng chưa có liên kết');
    const attempted=applyManualDecisions(result,new Map(result.pendingConfirmations.map(r=>[r.rowIndex,{decision:'ACCEPT'}])));
    expect(attempted.stats.matchedCount).toBe(255);
    expect(attempted.revenueTotal).toBe(result.revenueTotal);
  });
  it('shows pre-review academic counts without claiming precision or revenue-error reduction',()=>{
    expect(result.resolutionStats.breakdown).toEqual({tier1_exact:255,tier2_crosswalk:0,tier3_fuzzy_high:0,tier3_fuzzy_confirm:0,unresolved:11});
    expect(result.resolutionStats.improvementRate).toBe(0);
    expect(staticReport).toContain('không phải độ chính xác');
    expect(staticReport).toContain('chưa chứng minh mức giảm sai lệch so với Ground Truth');
  });
  it('exports every row and original identifiers, and does not turn long order IDs into numbers',()=>{
    const {headers,rows}=getExportData(result);
    expect(headers).toHaveLength(41);
    expect(rows).toHaveLength(266);
    rows.forEach((r,i)=>{
      const e=expected.rows[i];
      expect(r[0]).toBe(e.fileName);expect(r[1]).toBe(e.order);expect(typeof r[1]).toBe('string');
      expect(r[10]).toBe(e.lineAmount);expect(r[13]).toBe(e.sourceRow);expect(r[20]).toBe(e.disposition);expect(r[21]).toBe(e.variant);
    });
  });
  it('does not change the eligible value or drop rows in any currently supported integration strategy',()=>{
    expect(alternateRuns).toHaveLength(6);
    for(const run of alternateRuns){expect(run.error).toBeUndefined();expect(run.rows).toBe(266);expect(run.revenue).toBe(expected.summary.eligibleValue);expect(run.invalidProductKey).toBe(false);}
  });
  it('supports actual Huy-data HITL proposals when Shopee is the master without a separate catalog',()=>{
    const sho=orders.findIndex(f=>f.fileName==='Don_Hang_Shopee.xlsx');
    const initial=runPipeline(orders,null,{resolutionStrategy:'MASTER_SOURCE',masterSourceIndex:sho});
    expect(reconciliationCounts(initial.pendingConfirmations,new Map()).pending).toBe(71);
    const candidate=initial.integrated.find(r=>r.matchStatus==='NEEDS_CONFIRMATION');
    const decisions=new Map([[candidate.rowIndex,{decision:'ACCEPT'}]]);
    const yes=applyManualDecisions(initial,decisions);
    expect(yes.integrated[candidate.rowIndex].matchStatus).toBe('MATCHED_CONFIRMED_USER');
    expect(yes.stats.matchedCount).toBe(initial.stats.matchedCount+1);
    expect(reconciliationCounts(yes.pendingConfirmations,decisions)).toMatchObject({pending:70,reviewed:1});
    const no=applyManualDecisions(yes,new Map([[candidate.rowIndex,{decision:'REJECT'}]]));
    expect(no.integrated[candidate.rowIndex].matchStatus).toBe('REJECTED_USER');
    expect(no.stats.matchedCount).toBe(initial.stats.matchedCount);
    for(const r of [yes,no])expect(r.revenueTotal).toBe(29240860);
  });
  it('retains catalog metadata and separates source original prices from catalog list prices',()=>{
    expect(result.synthesizedCatalog.filter(c=>c.ma_ncc&&c.ten_ncc)).toHaveLength(57);
    const linked=result.integrated.filter(r=>r.matchStatus==='MATCHED_EXACT');
    expect(linked.every(r=>r.ma_ncc&&r.ten_ncc&&r.gia_bia!==''&&r.gia_tham_chieu!=null)).toBe(true);
    expect(result.issues.filter(i=>i.detail.includes('không tồn tại trong danh mục'))).toHaveLength(0);
    expect(result.issues.filter(i=>i.detail.includes('vẫn ghi nhận doanh thu'))).toHaveLength(0);
    expect(result.issues.filter(i=>i.detail.startsWith('Giá bán')&&i.detail.includes('ở kênh')&&result.integrated[i.rowIndex].phan_loai==='Combo')).toHaveLength(0);
    expect(result.normStats).toMatchObject({idCount:0,orderIdCount:0,productIdCount:0,textCount:86,dateCount:266,statusCount:84});
    const sho=prepared.find(f=>f.fileName==='Don_Hang_Shopee.xlsx');
    expect(sho.headers[sho.mapping.gia_goc]).toBe('Giá gốc');
    expect(sho.mapping.gia_bia).toBe(-1);
    expect(result.integrated.filter(r=>r.phan_loai==='Combo').every(r=>r.matchReason==='VARIANT_CONFLICT')).toBe(true);
  });
  it.runIf(Boolean(groundTruthBefore))('does not overwrite reviewer-owned Ground Truth when auditing',()=>{
    expect(fs.readFileSync(groundTruthPath).equals(groundTruthBefore)).toBe(true);
  });
  it.runIf(Boolean(groundTruthBefore))('keeps the Ground Truth review snapshot aligned with source hashes and stable record IDs',()=>{
    const gt=JSON.parse(groundTruthBefore.toString('utf8'));
    expect(gt.rows).toHaveLength(266);
    expect(new Set(gt.rows.map(r=>r.recordId)).size).toBe(266);
    expect(gt.sourceHashes).toEqual(files.map(f=>({fileName:f.fileName,sha256:f.sha256})));
    expect(gt.policies.date.defaultInputOrder).toBe('DD/MM/YYYY');
    for(const row of gt.rows){
      expect(row.recordId).toBe(`${row.source}:${row.sourceRow}`);
      const oracle=expected.rows.find(r=>r.fileName===row.source&&r.sourceRow===row.sourceRow);
      expect(row.suggestions.status).toBe(oracle.status);
      expect(row.suggestions.rawStatus).toBe(oracle.rawStatus);
      expect(row.suggestions.rawDate).toBe(oracle.rawDate);
      // Do not approve labels, erase notes or assert that user labels must stay null.
    }
  });
});
