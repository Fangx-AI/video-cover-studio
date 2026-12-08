export const TEMPLATE_WIDTH = 1080;
export const TEMPLATE_HEIGHT = 1440;
export const TEMPLATE_LIMITS = Object.freeze({ title: 80, kicker: 40, content: 1200, items: 8 });
export const LAYOUTS = Object.freeze([
  { id: 'editorial', name: '日常刊物' }, { id: 'route', name: '路线节点' },
  { id: 'recipe', name: '食谱卡片' }, { id: 'coffee', name: '咖啡菜单' },
  { id: 'split', name: '分栏搭配' }, { id: 'checklist', name: '整理清单' },
  { id: 'planner', name: '学习计划' }, { id: 'quote', name: '读书摘记' },
  { id: 'steps', name: '行动步骤' }, { id: 'scrapbook', name: '日常手账' },
  { id: 'matrix', name: '任务象限' }, { id: 'brand', name: '品牌档案' },
]);
const layoutIds = new Set(LAYOUTS.map(layout => layout.id));
const escape = value => String(value ?? '').replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' })[char]);
const graphemes = value => typeof Intl.Segmenter === 'function' ? [...new Intl.Segmenter('zh-CN', { granularity: 'grapheme' }).segment(String(value))].map(item => item.segment) : Array.from(String(value));
const units = char => /[\u2e80-\uffef]/u.test(char) ? 1 : /\s/u.test(char) ? .34 : /[A-Z0-9]/.test(char) ? .65 : /[a-z]/.test(char) ? .55 : .75;

export function wrapTemplateText(value, width, size) {
  const lines = [];
  for (const paragraph of String(value ?? '').replace(/\r\n/g, '\n').split('\n')) {
    let line = '', used = 0;
    for (const char of graphemes(paragraph)) {
      const next = units(char) * size;
      if (used + next > width && line) { lines.push(line); line = ''; used = 0; }
      line += char; used += next;
    }
    lines.push(line);
  }
  return lines;
}

function textBox(value, x, y, width, height, color, options = {}) {
  const { size = 34, min = 24, weight = 400, leading = 1.45, anchor = 'start' } = options;
  let fitted = size, lines;
  do { lines = wrapTemplateText(value, width, fitted); if (lines.length * fitted * leading <= height) break; fitted -= 2; } while (fitted >= min);
  if (fitted < min) throw new Error('当前版式放不下这段文字，请减少内容、分成更多页面，或更换版式。');
  return lines.map((line, i) => `<text x="${x}" y="${y + fitted + i * fitted * leading}" font-size="${fitted}" font-weight="${weight}" fill="${color}" text-anchor="${anchor}">${escape(line)}</text>`).join('');
}
const rect = (x, y, width, height, fill, radius = 0, stroke = '') => `<rect x="${x}" y="${y}" width="${width}" height="${height}" rx="${radius}" fill="${fill}"${stroke ? ` stroke="${stroke}" stroke-width="2"` : ''}/>`;
const line = (x1, y1, x2, y2, color, width = 2) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}"/>`;
const circle = (x, y, r, fill, stroke = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"${stroke ? ` stroke="${stroke}" stroke-width="2"` : ''}/>`;
function themeOf(template) {
  const defaults = { paper: '#FDFBF8', ink: '#351B25', accent: '#91263F', muted: '#766A6C', soft: '#F4E8EB', line: '#DFCDD2' };
  const theme = template.theme || template.design || {};
  return { ...defaults, ...Object.fromEntries(Object.keys(defaults).map(key => [key, /^#[0-9a-f]{6}$/i.test(theme[key] || '') ? theme[key] : defaults[key]])), font: theme.font === 'serif' ? 'serif' : 'sans', label: String(theme.label || template.category || '创作笔记').slice(0, 40), coverLayout: layoutIds.has(theme.coverLayout) ? theme.coverLayout : 'editorial', footer: String(theme.footer ?? '墨芽 MOYA').slice(0, 40), editorialLabel: String(theme.editorialLabel ?? '日\n常\n笔\n记').slice(0, 40), splitLabel: String(theme.splitLabel ?? '搭配\n笔记').slice(0, 40), plannerLabel: String(theme.plannerLabel ?? '计划留白  /  按自己的节奏完成').slice(0, 40) };
}
function resolvePage(template, pageOrIndex) {
  const page = typeof pageOrIndex === 'number' || pageOrIndex == null ? template.pages?.[pageOrIndex || 0] : pageOrIndex;
  if (!page) throw new Error('模板页面不存在。');
  return page;
}
function fieldErrors(page) {
  const errors = [];
  if (!String(page.title || '').trim()) errors.push('请填写页面标题。');
  if (graphemes(page.title || '').length > TEMPLATE_LIMITS.title) errors.push(`标题最多 ${TEMPLATE_LIMITS.title} 个字符。`);
  if (graphemes(page.kicker || '').length > TEMPLATE_LIMITS.kicker) errors.push(`眉题最多 ${TEMPLATE_LIMITS.kicker} 个字符。`);
  if (!String(page.content || '').trim()) errors.push('请填写页面内容。');
  if (graphemes(page.content || '').length > TEMPLATE_LIMITS.content) errors.push(`内容最多 ${TEMPLATE_LIMITS.content} 个字符；版式适配仍需通过。`);
  if (String(page.content || '').split(/\r?\n/).filter(value => value.trim()).length > TEMPLATE_LIMITS.items) errors.push(`一页最多 ${TEMPLATE_LIMITS.items} 条内容，请分成更多页面。`);
  if (page.layout && !layoutIds.has(page.layout)) errors.push('此版式不存在，请选择已有版式。');
  return errors;
}
function parts(value, index) {
  const match = value.match(/^([^：:]{1,18})[：:]\s*([\s\S]+)$/);
  return match ? { heading: match[1], body: match[2] } : { heading: String(index + 1).padStart(2, '0'), body: value };
}
function heading(page, theme, options = {}) {
  const { x = 80, y = 145, width = 920, height = 250, size = 82, color = theme.ink, min = 38 } = options;
  const kickerColor = color === theme.paper ? theme.paper : theme.accent;
  return textBox(page.kicker || theme.label, x, y - 55, width, 44, kickerColor, { size: 23, min: 18, weight: 500 }) + textBox(page.title, x, y, width, height, color, { size, min, weight: 700, leading: 1.18 });
}
function itemCard(item, index, x, y, width, height, theme, options = {}) {
  const { fill = theme.soft, border = '', number = false, size = 34, min = 24, radius = 18 } = options;
  const part = parts(item, index), pad = 28;
  return rect(x, y, width, height, fill, radius, border) +
    (number ? textBox(String(index + 1).padStart(2, '0'), x + pad, y + 18, 75, 55, theme.accent, { size: 30, min: 26, weight: 600 }) : '') +
    textBox(part.heading, x + pad + (number ? 85 : 0), y + 22, width - pad * 2 - (number ? 85 : 0), 58, theme.accent, { size: 30, min: 22, weight: 600 }) +
    textBox(part.body, x + pad, y + 90, width - pad * 2, height - 114, theme.ink, { size, min, leading: 1.5 });
}
function renderLayout(layout, page, theme, items) {
  const count = items.length, gap = 22;
  if (layout === 'editorial') {
    const rowHeight = Math.min(246, (730 - gap * (count - 1)) / count);
    return rect(0, 0, 24, 1440, theme.accent) + heading(page, theme, { width: 785, height: 270, size: 92 }) +
      rect(905, 145, 96, 230, theme.soft, 48) + textBox(theme.editorialLabel, 953, 165, 70, 195, theme.accent, { size: 31, min: 28, anchor: 'middle', leading: 1.3 }) +
      items.map((item, i) => itemCard(item, i, 80, 500 + i * (rowHeight + gap), 920, rowHeight, theme, { fill: i % 2 ? theme.soft : theme.paper, border: theme.line, number: true, min: 20 })).join('');
  }
  if (layout === 'route') {
    const h = 755 / count;
    return heading(page, theme) + `<path d="M139 470 V1230" stroke="${theme.line}" stroke-width="5" stroke-dasharray="10 10" fill="none"/>` +
      items.map((item, i) => { const p = parts(item, i), y = 475 + i * h; return circle(139, y + 35, 33, theme.accent) + textBox(String(i + 1), 139, y + 11, 50, 40, theme.paper, { size: 28, min: 24, weight: 600, anchor: 'middle' }) + textBox(p.heading, 210, y, 750, 65, theme.accent, { size: 35, min: 24, weight: 600 }) + textBox(p.body, 210, y + 75, 750, h - 95, theme.ink, { size: 34, min: 20 }); }).join('');
  }
  if (layout === 'recipe') {
    const rowHeight = (760 - gap * (count - 1)) / count;
    return rect(45, 110, 990, 1180, theme.soft, 35) + heading(page, theme, { x: 83, width: 914, y: 165 }) +
      items.map((item, i) => itemCard(item, i, 83, 470 + i * (rowHeight + gap), 914, rowHeight, theme, { fill: theme.paper, radius: 24, number: true, min: 20 })).join('');
  }
  if (layout === 'coffee') {
    const h = (790 - gap * (count - 1)) / count;
    return rect(0, 100, 1080, 360, theme.accent) + heading(page, theme, { y: 168, color: theme.paper }) +
      items.map((item, i) => { const p = parts(item, i), y = 510 + i * (h + gap); return rect(80, y, 920, h, theme.paper, 0, theme.line) + textBox(p.heading, 105, y + 18, 320, h - 35, theme.accent, { size: 34, min: 20, weight: 600 }) + line(442, y + 24, 442, y + h - 24, theme.line) + textBox(p.body, 470, y + 18, 498, h - 35, theme.ink, { size: 31, min: 20 }); }).join('');
  }
  if (layout === 'split') {
    const rows = Math.ceil(count / 2), h = (760 - gap * (rows - 1)) / rows;
    return heading(page, theme, { width: 660 }) + rect(795, 155, 205, 240, theme.accent, 100) + textBox(theme.splitLabel, 897, 215, 140, 130, theme.paper, { size: 42, min: 36, weight: 600, anchor: 'middle' }) +
      items.map((item, i) => itemCard(item, i, 80 + i % 2 * 474, 480 + Math.floor(i / 2) * (h + gap), 446, h, theme, { fill: i % 2 ? theme.paper : theme.soft, border: theme.line, min: 20 })).join('');
  }
  if (layout === 'checklist') {
    const h = (770 - gap * (count - 1)) / count;
    return heading(page, theme, { width: 775 }) + rect(892, 162, 108, 108, theme.soft, 18, theme.accent) + `<path d="M914 214 L938 238 L978 190" stroke="${theme.accent}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>` +
      items.map((item, i) => { const p = parts(item, i), y = 485 + i * (h + gap); return rect(80, y, 920, h, theme.paper, 15, theme.line) + rect(110, y + 30, 38, 38, theme.soft, 8, theme.accent) + textBox(p.heading, 177, y + 18, 785, 55, theme.accent, { size: 32, min: 22, weight: 600 }) + textBox(p.body, 177, y + 79, 785, h - 101, theme.ink, { size: 31, min: 20 }); }).join('');
  }
  if (layout === 'planner' || layout === 'matrix') {
    const columns = count === 1 ? 1 : 2, rows = Math.ceil(count / columns), width = (920 - gap * (columns - 1)) / columns, h = (800 - gap * (rows - 1)) / rows;
    const top = layout === 'planner' ? rect(80, 396, 920, 42, theme.accent, 7) + textBox(theme.plannerLabel, 98, 399, 850, 34, theme.paper, { size: 21, min: 18 }) : line(80, 420, 1000, 420, theme.accent, 6);
    return heading(page, theme, { y: 145, height: 225 }) + top + items.map((item, i) => itemCard(item, i, 80 + i % columns * (width + gap), 475 + Math.floor(i / columns) * (h + gap), width, h, theme, { fill: layout === 'matrix' && i === 0 ? theme.soft : theme.paper, border: theme.line, number: layout === 'planner', min: 20 })).join('');
  }
  if (layout === 'quote') {
    const rest = items.slice(1), h = rest.length ? (455 - gap * (rest.length - 1)) / rest.length : 0;
    return heading(page, theme, { size: 69, height: 195 }) + textBox('「', 62, 387, 150, 155, theme.accent, { size: 135, min: 120, weight: 700, leading: 1 }) +
      textBox(items[0], 150, 505, 820, rest.length ? 365 : 680, theme.ink, { size: 55, min: 24, weight: 500, leading: 1.5 }) +
      (rest.length ? line(80, 896, 1000, 896, theme.line) : '') + rest.map((item, i) => textBox(item, 90, 925 + i * (h + gap), 890, h, theme.muted, { size: 30, min: 20 })).join('');
  }
  if (layout === 'steps') {
    const h = (800 - gap * (count - 1)) / count;
    return heading(page, theme) + items.map((item, i) => { const p = parts(item, i), x = 80 + i % 2 * 35, y = 470 + i * (h + gap); return rect(x, y, 885, h, i % 2 ? theme.paper : theme.soft, 20, theme.line) + textBox(String(i + 1).padStart(2, '0'), x + 20, y + 12, 108, h - 26, theme.accent, { size: 60, min: 30, weight: 700 }) + textBox(p.heading, x + 153, y + 16, 695, 60, theme.accent, { size: 34, min: 24, weight: 600 }) + textBox(p.body, x + 153, y + 83, 695, h - 105, theme.ink, { size: 31, min: 20 }); }).join('');
  }
  if (layout === 'scrapbook') {
    const h = (805 - gap * (count - 1)) / count;
    return rect(60, 127, 960, 1180, theme.soft, 28) + heading(page, theme, { x: 95, width: 880, y: 160 }) +
      items.map((item, i) => { const x = 93 + i % 2 * 18, y = 475 + i * (h + gap); return rect(x + 5, y + 7, 874, h, theme.line, 12) + itemCard(item, i, x, y, 874, h, theme, { fill: theme.paper, radius: 12, min: 20 }) + rect(x + 353, y - 9, 170, 24, theme.line, 3); }).join('');
  }
  if (layout === 'brand') {
    const h = (735 - gap * (count - 1)) / count;
    return rect(0, 102, 1080, 310, theme.soft) + heading(page, theme, { y: 157, height: 220, size: 81 }) + line(80, 442, 1000, 442, theme.accent, 7) +
      items.map((item, i) => { const p = parts(item, i), y = 489 + i * (h + gap); return textBox(p.heading, 80, y, 235, h, theme.accent, { size: 32, min: 22, weight: 600 }) + textBox(p.body, 365, y, 625, h, theme.ink, { size: 32, min: 22 }) + (i < count - 1 ? line(80, y + h + 10, 1000, y + h + 10, theme.line) : ''); }).join('');
  }
  throw new Error('此版式尚未实现。');
}

export function renderTemplateSvg(template, pageOrIndex = 0) {
  const page = resolvePage(template, pageOrIndex), errors = fieldErrors(page);
  if (errors.length) throw new Error(errors.join(' '));
  const theme = themeOf(template), layout = page.layout || theme.coverLayout, items = String(page.content).split(/\r?\n/).map(value => value.trim()).filter(Boolean);
  const index = Math.max(0, template.pages?.findIndex(item => item.id === page.id) ?? 0), pageNumber = String(index + 1).padStart(2, '0');
  const family = theme.font === 'serif' ? "'Noto Serif SC','Songti SC','SimSun',serif" : "'Noto Sans SC','Microsoft YaHei','PingFang SC',sans-serif";
  const art = renderLayout(layout, page, theme, items);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440" role="img" aria-labelledby="template-title" data-layout="${layout}"><title id="template-title">${escape(page.title)}</title><desc>墨芽可编辑排版模板，标题与内容为当前编辑值。</desc><style>text{font-family:${family};font-kerning:normal}</style>${rect(0, 0, 1080, 1440, theme.paper)}<g id="template-header">${textBox(theme.label, 80, 50, 805, 42, theme.muted, { size: 24, min: 18, weight: 500 })}${textBox(pageNumber, 1000, 50, 95, 42, theme.accent, { size: 25, min: 22, weight: 600, anchor: 'end' })}</g><g id="layout-${layout}">${art}</g>${line(80, 1350, 1000, 1350, theme.line)}${textBox(theme.footer, 80, 1368, 420, 36, theme.muted, { size: 21, min: 18 })}${textBox(template.id === 'brand-profile' ? '请填写真实信息后发布' : `${template.category || '创作笔记'} · ${pageNumber}`, 1000, 1368, 465, 36, theme.muted, { size: 21, min: 18, anchor: 'end' })}</svg>`;
}

export function validateTemplatePage(template, pageOrIndex = 0) {
  try { renderTemplateSvg(template, pageOrIndex); return { valid: true, errors: [] }; }
  catch (failure) { return { valid: false, errors: [failure.message || '页面未能完成排版。'] }; }
}
export const templatePreviewUrl = (template, pageOrIndex = 0) => {
  let svg;
  try { svg = renderTemplateSvg(template, pageOrIndex); }
  catch (failure) { svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1440" viewBox="0 0 1080 1440"><rect width="1080" height="1440" fill="#FDFBF8"/><style>text{font-family:'Microsoft YaHei','PingFang SC',sans-serif}</style>${textBox('请调整这一页的文字',80,480,920,140,'#91263F',{size:56,min:36,weight:700})}${textBox(failure.message||'当前页面未能完成排版。',80,665,920,280,'#706269',{size:34,min:24})}${textBox('当前预览为排版错误提示，无法导出图片。',80,1120,920,100,'#706269',{size:27,min:24})}</svg>`; }
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
};

export async function renderTemplatePng(template, pageOrIndex = 0) {
  const svg = renderTemplateSvg(template, pageOrIndex);
  if (typeof document === 'undefined') throw new Error('PNG 导出需要在浏览器中运行。');
  if (document.fonts?.ready) await document.fonts.ready;
  const url = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml;charset=utf-8' }));
  try {
    const image = new Image();
    await new Promise((resolve, reject) => { image.onload = resolve; image.onerror = () => reject(new Error('模板图片未能载入，请重试导出。')); image.src = url; });
    const canvas = document.createElement('canvas'); canvas.width = TEMPLATE_WIDTH; canvas.height = TEMPLATE_HEIGHT;
    const context = canvas.getContext('2d');
    if (!context) throw new Error('浏览器无法创建图片，请换一个浏览器导出。');
    context.drawImage(image, 0, 0, TEMPLATE_WIDTH, TEMPLATE_HEIGHT);
    return await new Promise((resolve, reject) => canvas.toBlob(blob => blob ? resolve(blob) : reject(new Error('PNG 导出失败。')), 'image/png'));
  } finally { URL.revokeObjectURL(url); }
}
