// Rebuild README boards from actual generated examples; no image service is called.
// Run with an installed `sharp`: node docs/images/build-showcase.cjs
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const sharp = require('sharp');
const base = __dirname;
const ex = name => path.join(base, 'examples', name);
const bg = '#F7F3EC', wine = '#732B3A', ink = '#292526', muted = '#766C68';
const xml = s => String(s).replaceAll('&', '&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const text = (x,y,s,size=34,color=ink,weight=400) => `<text x="${x}" y="${y}" fill="${color}" font-size="${size}" font-weight="${weight}" font-family="Microsoft YaHei,Arial,sans-serif">${xml(s)}</text>`;
const rect = (x,y,w,h,c,r=0) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}"/>`;
const canvas = (w,h,body,color=bg) => Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${rect(0,0,w,h,color)}${body}</svg>`);
async function img(file,w,h) { return sharp(file).resize(w,h,{fit:'contain',background:bg}).toBuffer(); }
async function board(file,title,sub,items) {
  const body = text(60,72,title,44,wine,700)+text(60,121,sub,24,muted)+items.map((it,i)=>text(60+i*572,950,it[1],30,ink,700)+text(60+i*572,995,it[2],22,muted)).join('');
  const layers = await Promise.all(items.map(async (it,i)=>({input:await img(ex(it[0]),536,715),left:60+i*572,top:170})));
  await sharp(canvas(1800,1030,body)).composite(layers).jpeg({quality:92,mozjpeg:true}).toFile(path.join(base,file));
}
async function main() {
  await board('cover-styles-01.jpg','让知识分享，先被看见','小红书封面原创演示 · 大标题 / 人物抠图 / 视觉指引',[
    ['github-portrait-retouched.png','科技教程 · 黑黄强对比','一个问题，配一个明确的视觉重点'],
    ['xhs-ai-tools.png','AI 工具 · 卡片与人物','把选择困难，变成封面的第一句话'],
    ['xhs-creator.png','自媒体 · 痛点与标注','用圈画和箭头，带出想看的细节']]);
  await board('cover-styles-02.jpg','生活经验，也能一眼讲清','小红书封面原创演示 · 痛点提问 / 步骤拆解 / 手绘笔记',[
    ['xhs-home-tips.png','家居收纳 · 痛点提问','标题先说出用户遇到的困惑'],
    ['xhs-cooking-tips.png','做饭教程 · 三步结构','让图片与步骤一起解释内容'],
    ['career-notes.png','职场经验 · 手绘笔记','用笔记感，让知识结构直接可见']]);
  const heroBody = text(66,83,'MOYA  /  墨芽封面工作室',32,wine,700)+text(66,205,'5,000+',104,ink,700)+text(66,295,'小红书爆款封面',63,ink,700)+text(70,373,'爬取整理 · 5,279 张千赞封面参考',28,muted)+text(70,445,'VIDEO COVER STUDIO  /  AGENT SKILL',20,wine,700);
  const heroFiles=['github-portrait-retouched.png','xhs-ai-tools.png','xhs-creator.png','career-notes.png'];
  const heroLayers=await Promise.all(heroFiles.map(async(f,i)=>({input:await img(ex(f),190,254),left:940+(i%2)*232,top:45+Math.floor(i/2)*0+(i%2)*65})));
  // Four upright original thumbnails form a small, staggered proof strip.
  heroLayers[0].left=890;heroLayers[0].top=100;
  heroLayers[1].left=1110;heroLayers[1].top=170;
  heroLayers[2].left=1330;heroLayers[2].top=100;
  heroLayers[3].left=1550;heroLayers[3].top=170;
  await sharp(canvas(1800,500,heroBody)).composite(heroLayers).png().toFile(path.join(base,'hero.png'));
  const ratioBody=text(65,80,'同一版封面，分别安排横竖构图',44,wine,700)+text(65,130,'宿主图像工具实际改图 · 同一虚构人物 / 同一标题 / 独立排版',25,muted)+text(90,1040,'3:4 竖版  ·  1086 × 1448',30,ink,700)+text(740,1040,'4:3 横版  ·  1448 × 1086',30,ink,700);
  await sharp(canvas(1800,1100,ratioBody)).composite([
    {input:await img(ex('github-portrait-retouched.png'),585,780),left:90,top:185},
    {input:await img(ex('github-landscape.png'),1000,750),left:740,top:200}
  ]).jpeg({quality:93,mozjpeg:true}).toFile(path.join(base,'ratio-adaptation.jpg'));
  const crop={left:667,top:550,width:410,height:510};
  const before=await sharp(ex('github-portrait-original.png')).extract(crop).resize(520,647).toBuffer();
  const after=await sharp(ex('github-portrait-retouched.png')).extract(crop).resize(520,647).toBuffer();
  const retouchBody=text(65,75,'只改你想改的地方',44,wine,700)+text(65,125,'虚构人物演示 · 原始输出与轻微美化后的同区域对照',25,muted)+text(230,855,'原始版本',30,ink,700)+text(1050,855,'轻微美化后',30,ink,700)+text(230,900,'保留人物特征与自然肤质；整张原图见作品集',24,muted);
  await sharp(canvas(1800,950,retouchBody)).composite([{input:before,left:230,top:170},{input:after,left:1050,top:170}]).jpeg({quality:94,mozjpeg:true}).toFile(path.join(base,'portrait-retouch.jpg'));
  const socialBody=text(55,85,'MOYA',55,wine,700)+text(55,140,'墨芽封面工作室',35,wine,700)+text(55,280,'5,000+',88,ink,700)+text(55,365,'小红书爆款封面',44,ink,700)+text(55,438,'5,279 张千赞参考 · 标题提炼 · 封面设计',22,muted)+text(55,550,'Fangx-AI / video-cover-studio',22,wine,700);
  await sharp(canvas(1280,640,socialBody)).composite([{input:await img(ex('github-portrait-retouched.png'),225,300),left:690,top:90},{input:await img(ex('career-notes.png'),225,300),left:975,top:230}]).png({compressionLevel:9}).toFile(path.join(base,'social-preview.png'));
  const files=fs.readdirSync(path.join(base,'examples')).filter(f=>f.endsWith('.png'));
  const manifest=[];
  for(const f of files){ const bytes=fs.readFileSync(ex(f));const m=await sharp(bytes).metadata();manifest.push({file:'examples/'+f,width:m.width,height:m.height,bytes:bytes.length,sha256:crypto.createHash('sha256').update(bytes).digest('hex')}); }
  fs.writeFileSync(path.join(base,'examples','manifest.json'),JSON.stringify({note:'Original public demos made with host image tools. Fictional people and schematic interfaces.',images:manifest},null,2)+'\n');
  console.log(JSON.stringify({boards:6,examples:manifest.length,socialBytes:fs.statSync(path.join(base,'social-preview.png')).size}));
}
main().catch(e=>{console.error(e);process.exit(1);});
