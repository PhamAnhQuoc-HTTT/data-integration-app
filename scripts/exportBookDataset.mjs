import fs from 'node:fs/promises';
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import {createBookDataset} from './bookDataset.mjs';

// Point this argument at the bundled runtime's node_modules directory.
const runtimeModules=process.argv[2];
if(!runtimeModules) throw new Error('Provide bundled runtime node_modules path.');
const runtimeRequire=createRequire(path.join(path.resolve(runtimeModules),'../package.json'));
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(runtimeRequire.resolve('@oai/artifact-tool')).href);
const output=path.resolve('outputs/book-pilot-v1');
await fs.mkdir(output,{recursive:true});
const dataset=createBookDataset();
for(const table of dataset.tables){
  const wb=Workbook.create(), sheet=wb.worksheets.add('Data');
  const values=[table.headers,...table.rows], cols=table.headers.length;
  const range=sheet.getRangeByIndexes(0,0,values.length,cols);
  range.values=values;
  range.format.font={name:'Arial',size:11};
  range.format.rowHeight=30;
  range.format.columnWidth=23;
  range.format.wrapText=true;
  sheet.getRangeByIndexes(0,0,1,cols).format={fill:'#253858',font:{bold:true,color:'#FFFFFF'},rowHeight:36};
  sheet.getRangeByIndexes(0,1,values.length,1).format.columnWidth=52;
  sheet.freezePanes.freezeRows(1);
  console.log(table.fileName,(await wb.inspect({kind:'table',range:'Data!A1:D3',tableMaxRows:3,tableMaxCols:4,maxChars:600})).ndjson);
  const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!',options:{useRegex:true,maxResults:10},maxChars:300});
  console.log(errors.ndjson);
  const preview=await wb.render({sheetName:'Data',range:`A1:${String.fromCharCode(64+cols)}7`,scale:1,format:'png'});
  await fs.writeFile(path.join(output,table.fileName+'.png'),new Uint8Array(await preview.arrayBuffer()));
  await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(output,table.fileName));
}
await fs.writeFile(path.join(output,'ground_truth.json'),JSON.stringify({books:dataset.books,rows:dataset.truth},null,2));
await fs.writeFile(path.join(output,'manifest.json'),JSON.stringify(dataset.manifest,null,2));
console.log(JSON.stringify(dataset.manifest,null,2));
