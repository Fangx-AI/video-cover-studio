# 小红书知识口播封面：AI 工具与起号演示

本组按“小红书点击型封面”制作：巨大粗体标题先读到，人物作辅助，工具卡片、圈线和箭头用于解释重点。两张均为本次实际生成的全新封面演示，使用内置 `image_gen`，每张独立调用；未传入图片，不使用用户照片，人物为虚构成年人。

## 成品与验收

| 文件 | 实际像素 | 宽:高 | 目视检查 |
|---|---|---|---|
| [xhs-ai-tools.png](xhs-ai-tools.png) | 1086×1448 | 精确 3:4 | 三行主标题、三问卡片与“选工具 / 演示”逐行正确；主标题强于人物；男性圆框眼镜和停一下手势可辨 |
| [xhs-creator.png](xhs-creator.png) | 1086×1448 | 精确 3:4 | 三组指定文字完整正确；粉黑白强对比；左侧概念卡片圈线/箭头和右侧女性持手机构图明确 |

已读取 PNG 文件头，以 `width × 4 = height × 3` 核实实际比例。两张首次输出通过中文、构图、人物与手势目视检查，未追加改图。图中的界面和卡片为自制概念示意，没有假粉丝、点赞、收入或点击率数字；演示标题不构成起号或传播效果保证。

## 已实际查看的结构参考

生成前从本地有效图库按主题只读查询，并分别打开 3 张实际图片。只提取大字层级、人物抠图、卡片分组与箭头的可见结构；没有把第三方封面传入模型，也不沿用其免费、涨粉、效率或功能主张。

AI 工具组：

- `ai:68ff75f2000000000700c924`：[原帖](https://www.xiaohongshu.com/explore/68ff75f2000000000700c924)。观察工具卡片与连线、主标题、辅助人物的层次。
- `ai:68402159000000000f038f5f`：[原帖](https://www.xiaohongshu.com/explore/68402159000000000f038f5f)。观察大标题与白色抠图轮廓；不借用免费或平替主张。
- `ai:6927df55000000001e004fb8`：[原帖](https://www.xiaohongshu.com/explore/6927df55000000001e004fb8)。观察荧光绿/黑对比和工具条目；不复制工具品牌和版式。

小红书内容创作组：

- `ai:67d02328000000000b015e2e`：[原帖](https://www.xiaohongshu.com/explore/67d02328000000000b015e2e)。观察超大中文、人物与局部强调；不借用涨粉数字或效果主张。
- `ai:67ad91b200000000290241e7`：[原帖](https://www.xiaohongshu.com/explore/67ad91b200000000290241e7)。观察多张内容卡片与突出标题的关系；不借用自动出图数量。
- `ai:697ca48f000000000a02bba6`：[原帖](https://www.xiaohongshu.com/explore/697ca48f000000000a02bba6)。观察黑底高对比大字、人物抠图与手机示意；不借用官方身份或速度承诺。

以上参考均是历史采集来源；其存在不证明新封面的点击效果。

## 1. AI 工具选择

指定主标题：

- AI工具
- 别再乱装了
- 先看这3个问题

辅助文字：需求？ / 门槛？ / 成本？；选工具 / 演示。

完整提示词：

~~~text
Use case: ads-marketing. Asset type: one finished Xiaohongshu knowledge-creator click-oriented COVER THUMBNAIL, portrait width:height exactly 3:4. This is a practical Chinese talking-head tutorial cover, not a luxury magazine, not a cinematic poster, not a lifestyle ad.
Main design: tight compact hierarchy, huge extra-bold black Chinese sans-serif type, cream-white background, fluorescent lime green blocks and thick black shapes. The title must dominate the thumbnail and stay readable at a mobile feed width of 270 pixels. Strong clear graphic contrast. No spacious art-gallery layout.
Render these three main lines VERBATIM with accurate Chinese characters, exceptionally large and bold:
“AI工具”
“别再乱装了”
“先看这3个问题”
Use a lime highlight strip behind the strongest line or the number 3. All main text must be comfortably inside the canvas, without clipping. Title is the first thing noticed, the person is secondary.
Supporting visual: a newly invented fictional adult Chinese male knowledge creator in his early thirties, round-frame glasses, casual black top, clean friendly natural face, half-body cutout in the lower right. He raises ONE anatomically natural open palm toward the viewer in a gentle ‘stop for a moment’ gesture. Five natural fingers, believable hand size; head and hand do not cover the headline. He must not resemble the user or any known public person; no image references are used. Add a thick white cutout keyline and a restrained black graphic shadow.
Lower-left support: three compact generic fictional AI-tool cards with simple icon shapes, numbered 01/02/03, connected with bold arrows; only short labels “需求？” “门槛？” “成本？”. No actual brand logos, no claimed tool functionality, no busy real screenshot. Cards support the three-question idea and are less prominent than the big title. Small bottom editorial text VERBATIM: “选工具 / 演示”.
Keep the whole cover punchy, contemporary, clear, and built specifically for Xiaohongshu mobile thumbnails. No extra wording, no fake follower/like counts, no prices, no platform UI, no watermark, no neon city, no cinematic lighting, no thin serif typography. Opaque background.
~~~

文件 SHA-256：`bccc571fdb0df91b23fe3871c68a3fe8d7e3c5991ce0528a605053ab977bf717`。

## 2. 小红书封面诊断

指定文字：

- 小红书起号
- 先改这张封面
- 标题太散？信息太满？

完整提示词：

~~~text
Use case: ads-marketing. Asset type: one finished Xiaohongshu self-media knowledge-creator COVER THUMBNAIL, portrait width:height exactly 3:4. Practical talking-head educational cover, strong mobile-feed readability. Not a fashion ad, not an elegant magazine spread, not a movie poster.
Main design: punchy hot pink / black / white graphic contrast, tightly composed, very large extra-bold Chinese sans-serif headline occupying the upper half. Clear wide stroke type, high contrast, energetic hand-drawn circles and arrows used to explain one idea. At a 270-pixel-wide thumbnail the title must remain immediately readable. Person is a supporting cue, not the main focus.
Text (verbatim, exact Chinese and punctuation, no substitutions):
“小红书起号”
“先改这张封面”
“标题太散？信息太满？”
The second line is the strongest hero headline. Put the final question in a compact high-contrast strip or clearly separated smaller bold line, still easy to read. Do not crop a character or place the face over any headline.
Supporting person: a newly invented fictional adult Chinese female content creator, late twenties to thirties, short dark hair, casual white/black clothing, holding a smartphone naturally, half-body cutout on the lower right. Believable natural expression and anatomy, thick white cutout edge. She must not resemble any supplied user photo or public person. No reference images are used. Keep the face visually smaller than the headline.
Lower-left conceptual visual: a self-designed messy cover mock-card, with several competing small blocks and scattered black/gray placeholder bars, intentionally too many elements; visibly a simple conceptual thumbnail diagram, NOT an actual app or screenshot. Use a thick pink or black hand-drawn circle around the messy title area and one clear arrow pointing to it. The card contains only abstract bars/shapes, no invented readable text, no profile, no follower/like/comment metrics, no false performance before/after. Phone screen may show the same abstract card, no app branding. A tiny discreet corner label may read only “演示”.
No other text, no fake earnings or growth promises, no screenshots of social statistics, no logos, no watermarks, no glossy showroom light, no luxurious serif typography, no cinematic background. Strong flat graphic background, minimal clutter outside the deliberately messy demonstration card. Opaque background.
~~~

文件 SHA-256：`5b554f9b81faccc883cc84d898758fab39c7f675f95526299ba7d9f744c842f2`。
