import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,writeFileSync,readFileSync,readdirSync,existsSync,rmSync} from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';

const require=createRequire(import.meta.url);
const script=path.join(path.dirname(fileURLToPath(import.meta.url)),'moya_templates.mjs');
let haveSharp=false;
try {require.resolve('sharp');haveSharp=true;} catch {}
function run(args) {return spawnSync(process.execPath,[script,...args],{encoding:'utf8',timeout:30000});}
function fixture(fn) {const dir=mkdtempSync(path.join(os.tmpdir(),'moya-template-test-'));try {return fn(dir);} finally {rmSync(dir,{recursive:true,force:true});}}
function input(dir,edits) {const f=path.join(dir,'edits.json');writeFileSync(f,JSON.stringify(edits));return f;}
test('all 12 templates and 51 pages pass actual layout validation',()=>{
 const r=run(['validate']);assert.equal(r.status,0,r.stderr);
 const v=JSON.parse(r.stdout);assert.equal(v.template_count,12);assert.equal(v.page_count,51);assert.equal(v.valid,true);assert.deepEqual(v.failures,[]);
});
test('edits alter exact title, body, colors and original fixed labels',()=>fixture(dir=>{
 const f=input(dir,{page:{title:'我的新标题',content:'说明：这是实际编辑的正文。'},theme:{accent:'#123456',footer:'我的栏目',editorialLabel:'教\n程'}});
 const out=path.join(dir,'result');const r=run(['render','--template','daily-space','--input',f,'--output-dir',out]);assert.equal(r.status,0,r.stderr);
 const svg=readFileSync(path.join(out,'page-01.svg'),'utf8');
 assert.ok(svg.includes('<title id="template-title">我的新标题</title>'));
 assert.ok(svg.includes('#123456'));assert.ok(svg.includes('我的栏目'));assert.ok(!svg.includes('墨芽 MOYA'));
 assert.ok(svg.includes('实际编辑的正文'));assert.ok(!svg.includes('把今天过得慢一点'));
 assert.ok(svg.includes('width="1080" height="1440"'));
}));
test('all selected template pages export separate SVG and browser PNG-export HTML',()=>fixture(dir=>{
 const out=path.join(dir,'result');const r=run(['render','--template','coffee-log','--all','--output-dir',out]);assert.equal(r.status,0,r.stderr);
 const result=JSON.parse(r.stdout);assert.equal(result.pages.length,4);assert.equal(readdirSync(out).length,8);
 assert.ok(readFileSync(path.join(out,'page-01.html'),'utf8').includes('c.toBlob'));
}));
test('existing output directory and marker are untouched',()=>fixture(dir=>{
 const marker=path.join(dir,'keep.txt');writeFileSync(marker,'keep');
 const r=run(['render','--template','coffee-log','--output-dir',dir]);
 assert.equal(r.status,2);assert.equal(readFileSync(marker,'utf8'),'keep');assert.deepEqual(readdirSync(dir),['keep.txt']);
}));
test('untrusted title is escaped in SVG and HTML',()=>fixture(dir=>{
 const f=input(dir,{page:{title:'<script>alert(1)</script>',content:'内容：正常正文。'}});
 const out=path.join(dir,'result');const r=run(['render','--template','coffee-log','--input',f,'--output-dir',out]);assert.equal(r.status,0,r.stderr);
 const svg=readFileSync(path.join(out,'page-01.svg'),'utf8'),html=readFileSync(path.join(out,'page-01.html'),'utf8');
 assert.ok(!svg.includes('<script>'));assert.ok(svg.includes('&lt;script&gt;'));
 assert.ok(!html.includes('<script>alert(1)</script>'));
}));
test('invalid layout and overlong title fail before any output is written',()=>fixture(dir=>{
 for(const [name,patch] of [['bad-layout',{layout:'missing'}],['long-title',{title:'字'.repeat(81)}]]) {
  const f=input(dir,{page:patch}),out=path.join(dir,name);
  const r=run(['render','--template','coffee-log','--input',f,'--output-dir',out]);
  assert.equal(r.status,2);assert.equal(existsSync(out),false);
 }
}));
test('optional PNG is real 1080x1440 and changed text changes PNG bytes',{skip:!haveSharp},()=>fixture(dir=>{
 const hashes=[];
 for(const [i,title] of ['First title','Second title'].entries()) {
  const f=input(dir,{page:{title}}),out=path.join(dir,'out'+i);
  const r=run(['render','--template','coffee-log','--input',f,'--output-dir',out,'--png']);assert.equal(r.status,0,r.stderr);
  const bytes=readFileSync(path.join(out,'page-01.png'));
  assert.equal(bytes.subarray(1,4).toString(),'PNG');assert.equal(bytes.readUInt32BE(16),1080);assert.equal(bytes.readUInt32BE(20),1440);
  hashes.push(createHash('sha256').update(bytes).digest('hex'));
 }
 assert.notEqual(hashes[0],hashes[1]);
}));
