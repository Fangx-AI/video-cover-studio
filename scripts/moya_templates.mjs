#!/usr/bin/env node
/** Portable MOYA text-layout renderer. SVG/HTML use Node builtins only.
 * Optional --png uses an installed sharp package. Source media are never modified.
 */
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
import {TEMPLATES, LAYOUTS, renderTemplateSvg, validateTemplatePage} from '../assets/template-engine/templates.mjs';

const require = createRequire(import.meta.url);
const COLORS = ['paper','ink','accent','muted','soft','line'];
const PAGE_FIELDS = new Set(['title','content','kicker','layout']);
const THEME_FIELDS = new Set([...COLORS,'font','label','coverLayout','footer','editorialLabel','splitLabel','plannerLabel']);
const help = [
 'MOYA editable text templates (native 1080x1440, 3:4)',
 '  node scripts/moya_templates.mjs list',
 '  node scripts/moya_templates.mjs validate [--template ID]',
 '  node scripts/moya_templates.mjs render --template ID --output-dir DIR [--input FILE.json] [--page 1] [--all] [--png]',
 'Input JSON: {page:{title,content,kicker,layout},theme:{accent:"#91263F",footer:"..."}}',
 'Or use pages:[{...},...] for per-page changes. Existing non-empty output directories are refused.',
].join('\n');
const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
function argsOf(argv) {
 const options={command:argv.shift()||'help',page:1};
 while(argv.length) {
  const flag=argv.shift();
  if(['--all','--png'].includes(flag)) {options[flag.slice(2)]=true;continue;}
  if(flag==='--help'||flag==='-h') {options.command='help';continue;}
  const key={'--template':'template','--input':'input','--output-dir':'output','--page':'page'}[flag];
  if(!key||!argv.length||argv[0].startsWith('--')) throw new Error('Unknown or incomplete option: '+flag);
  options[key]=argv.shift();
 }
 if(!Number.isInteger(Number(options.page))||Number(options.page)<1) throw new Error('--page must be a positive 1-based integer.');
 options.page=Number(options.page);
 return options;
}
function patchPage(page,patch={}) {
 if(!patch||Array.isArray(patch)||typeof patch!=='object') throw new Error('Page edits must be an object.');
 for(const [key,value] of Object.entries(patch)) {
  if(!PAGE_FIELDS.has(key)) throw new Error('Unsupported page field: '+key);
  if(typeof value!=='string') throw new Error('Page fields must be strings: '+key);
  page[key]=value;
 }
}
function editedTemplate(id, edits, pageIndex) {
 const found=TEMPLATES.find(t=>t.id===id);
 if(!found) throw new Error('Unknown template. Run list to see template IDs.');
 const {image,...source}=found;
 const template=JSON.parse(JSON.stringify(source));
 if(!edits||Array.isArray(edits)||typeof edits!=='object') throw new Error('Input JSON must be an object.');
 for(const key of Object.keys(edits)) if(!['page','pages','theme'].includes(key)) throw new Error('Unsupported input field: '+key);
 if(edits.theme!==undefined) {
  if(!edits.theme||Array.isArray(edits.theme)||typeof edits.theme!=='object') throw new Error('theme must be an object.');
  for(const [key,value] of Object.entries(edits.theme)) {
   if(!THEME_FIELDS.has(key)||typeof value!=='string') throw new Error('Unsupported theme field or value: '+key);
   if(COLORS.includes(key)&&!/^#[0-9a-f]{6}$/i.test(value)) throw new Error('Colors must be #RRGGBB: '+key);
   if(key==='font'&&!['serif','sans'].includes(value)) throw new Error('font must be serif or sans.');
   if(key==='coverLayout'&&!LAYOUTS.some(x=>x.id===value)) throw new Error('Unknown coverLayout.');
   if(['label','footer','editorialLabel','splitLabel','plannerLabel'].includes(key)&&Array.from(value).length>40) throw new Error('Theme text is limited to 40 characters: '+key);
   template.theme[key]=value;
  }
 }
 if(edits.pages!==undefined) {
  if(!Array.isArray(edits.pages)||edits.pages.length>template.pages.length) throw new Error('pages must be an array no longer than the template.');
  edits.pages.forEach((p,i)=>patchPage(template.pages[i],p));
 }
 if(edits.page!==undefined) patchPage(template.pages[pageIndex],edits.page);
 return template;
}
function htmlFor(svg,title) {
 const uri='data:image/svg+xml;base64,'+Buffer.from(svg).toString('base64');
 return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+esc(title)+'</title>'+
 '<style>body{margin:0;padding:24px;background:#eceae5;text-align:center;font:16px sans-serif}img{display:block;width:min(540px,100%);height:auto;margin:16px auto;box-shadow:0 4px 24px #0002}button,a{display:inline-block;margin:8px;padding:10px 18px}#state{min-height:24px}</style>'+
 '<button id="download">下载 1080×1440 PNG</button><div id="state"></div><img id="preview" alt="'+esc(title)+'" src="'+uri+'">'+
 '<script>document.getElementById("download").onclick=async()=>{const s=document.getElementById("state");try{const i=document.getElementById("preview");await i.decode();const c=document.createElement("canvas");c.width=1080;c.height=1440;c.getContext("2d").drawImage(i,0,0,1080,1440);const b=await new Promise((r,j)=>c.toBlob(x=>x?r(x):j(Error("PNG export failed")),"image/png"));const u=URL.createObjectURL(b);const a=document.createElement("a");a.href=u;a.download="moya-cover.png";a.click();setTimeout(()=>URL.revokeObjectURL(u),5000);s.textContent="已生成PNG下载";}catch(e){s.textContent="导出失败："+e.message;}};</script></html>';
}
async function main(argv) {
 const o=argsOf(argv);
 if(o.command==='help') {console.log(help);return;}
 if(o.command==='list') {
  console.log(JSON.stringify({templates:TEMPLATES.map(({id,title,category,count,width,height})=>({id,title,category,pages:count,width,height})),layouts:LAYOUTS,total_pages:TEMPLATES.reduce((n,t)=>n+t.pages.length,0)},null,2));return;
 }
 if(o.command==='validate') {
  const templates=o.template?TEMPLATES.filter(t=>t.id===o.template):TEMPLATES;
  if(!templates.length) throw new Error('Unknown template.');
  const results=templates.flatMap(t=>t.pages.map((_,i)=>({template:t.id,page:i+1,...validateTemplatePage(t,i)})));
  console.log(JSON.stringify({valid:results.every(r=>r.valid),template_count:templates.length,page_count:results.length,failures:results.filter(r=>!r.valid)},null,2));
  if(results.some(r=>!r.valid)) process.exitCode=1;
  return;
 }
 if(o.command!=='render') throw new Error('Unknown command: '+o.command);
 if(!o.template||!o.output) throw new Error('render requires --template and --output-dir.');
 const base=TEMPLATES.find(t=>t.id===o.template);
 if(!base||o.page>base.pages.length) throw new Error('Unknown template or page out of range.');
 const edits=o.input?JSON.parse(fs.readFileSync(path.resolve(o.input),'utf8')):{};
 const template=editedTemplate(o.template,edits,o.page-1);
 const pages=o.all?template.pages.map((_,i)=>i):[o.page-1];
 const rendered=pages.map(i=>({index:i,svg:renderTemplateSvg(template,i),title:template.pages[i].title}));
 let sharp;
 if(o.png) {
  try {sharp=require('sharp');}
  catch {throw new Error('--png requires an installed sharp package. SVG/HTML need no package; open HTML to download PNG in a browser.');}
 }
 const output=path.resolve(o.output);
 if(fs.existsSync(output)&&(!fs.statSync(output).isDirectory()||fs.readdirSync(output).length)) throw new Error('Output directory must be new or empty.');
 fs.mkdirSync(output,{recursive:true});
 const result=[];
 for(const row of rendered) {
  const prefix='page-'+String(row.index+1).padStart(2,'0');
  const svg=path.join(output,prefix+'.svg'),html=path.join(output,prefix+'.html');
  fs.writeFileSync(svg,row.svg,{encoding:'utf8',flag:'wx'});
  fs.writeFileSync(html,htmlFor(row.svg,row.title),{encoding:'utf8',flag:'wx'});
  const record={page:row.index+1,title:row.title,svg,html,width:1080,height:1440};
  if(sharp) {
   const png=path.join(output,prefix+'.png');
   await sharp(Buffer.from(row.svg)).png().toFile(png);
   const info=await sharp(png).metadata();
   if(info.width!==1080||info.height!==1440) throw new Error('PNG dimension verification failed.');
   record.png=png;
  }
  result.push(record);
 }
 console.log(JSON.stringify({template:template.id,pages:result},null,2));
}
main(process.argv.slice(2)).catch(error=>{console.error('error: '+error.message);process.exitCode=2;});
