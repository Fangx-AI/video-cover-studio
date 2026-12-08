# 墨芽作品集：小红书封面

[返回首页](../README.md) · [安装与工具用法](USAGE.md)

这里展示的是实际制作并保存的封面图片。以小红书知识、经验和教程内容为主：一句能读懂的标题、清楚的信息层级，以及帮助理解内容的人物、卡片或标注。

这些是公开虚构演示，由宿主的内置 `image_gen` 实际生成，不代表客户项目或点击率成果。人物是虚构成人，界面是结构示意。第三方参考案例另见[来源记录](reference-showcase.md)。

## 六种内容，六种封面表达

| 科技教程：黑黄大字 | AI 工具：卡片与人物 | 自媒体：圈画与痛点 |
|---|---|---|
| ![GitHub零基础教程封面，黑黄大字、虚构人物及仓库结构示意](images/examples/github-portrait-retouched.png) | ![AI工具选择封面，荧光绿卡片和虚构博主](images/examples/xhs-ai-tools.png) | ![小红书起号封面，粉黑大字、手机和圈画标注](images/examples/xhs-creator.png) |
| “新手怎么用？”先提一个明确问题 | “别再乱装了”点出选择困难 | “先改这张封面”把建议落到一个动作 |

| 家居收纳：痛点提问 | 做饭教程：步骤拆解 | 职场经验：手绘笔记 |
|---|---|---|
| ![家居收纳封面，先别买收纳盒的大字标题与情境示意](images/examples/xhs-home-tips.png) | ![做饭教程封面，用三步卡片呈现火候、调味和出锅顺序](images/examples/xhs-cooking-tips.png) | ![汇报工作手绘笔记，结论、依据、下一步的三卡片结构](images/examples/career-notes.png) |
| 用日常困惑引出内容 | 把三步结构提前放到封面 | 图形与箭头呈现知识关系 |

六张原图实际均为 **1086×1448，精确 3:4**。点击图片可查看仓库原文件。

## 选定之后，继续修改

![虚构人物轻微美化前后对照，保持人物身份和自然肤质](images/portrait-retouch.jpg)

[修改前原图](images/examples/github-portrait-original.png) · [轻微美化后](images/examples/github-portrait-retouched.png)

![同一GitHub封面的竖版与横版分别构图](images/ratio-adaptation.jpg)

[3:4 竖版：1086×1448](images/examples/github-portrait-retouched.png) · [4:3 横版：1448×1086](images/examples/github-landscape.png)

横版由图像编辑工具重新排版。检查文字、人物和实际尺寸后保存，没有将竖图拉伸。

## 原生模板的真实输出

![三张可编辑文字模板的实际PNG渲染](images/template-gallery.png)

| 模板 | PNG 成品 | 可编辑输入 | SVG |
|---|---|---|---|
| 咖啡记录 | [1080×1440](images/templates/coffee-log.png) | [JSON](images/templates/coffee-log.input.json) | [矢量图](images/templates/coffee-log.svg) |
| 读书笔记 | [1080×1440](images/templates/reading-journal.png) | [JSON](images/templates/reading-journal.input.json) | [矢量图](images/templates/reading-journal.svg) |
| 专注计划 | [1080×1440](images/templates/focus-session.png) | [JSON](images/templates/focus-session.input.json) | [矢量图](images/templates/focus-session.svg) |

以上三张使用现有模板 CLI 与 `sharp` 实际渲染；模板是纯文字排版，原生 3:4。完整 12 套模板的使用方式见[工具文档](USAGE.md#使用可编辑文字模板)。

## 提示词与文件核验

- [科技人物、轻微美化与横竖版](images/examples/github-prompts.md)
- [AI 工具与自媒体封面](images/examples/xhs-ai-creator-prompts.md)
- [家居收纳与做饭教程封面](images/examples/xhs-home-cooking-prompts.md)
- [职场手绘封面](images/examples/career-prompts.md)
- [实际文件尺寸、字节数与 SHA-256](images/examples/manifest.json)

拼板使用实际成品等比缩放，人物对照使用同区域裁切；不会把拼板尺寸当作封面原图尺寸。[拼板重建脚本](images/build-showcase.cjs)仅组合已有图片，不调用生图服务。
