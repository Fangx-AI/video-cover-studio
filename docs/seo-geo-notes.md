# 仓库发现与引用说明

核对日期：2026-12-08。本文是维护说明，不是用户首页文案，也不代表已提交搜索引擎、已收录或已被AI引用。范围仅限本GitHub仓库，不创建网站。主定位是小红书知识分享、经验教程与图文笔记的封面设计，交付封面图片和可编辑页面；视频是输入素材之一。

## 官方依据与适用范围

Google说明，其生成式搜索功能仍以搜索排名与质量系统为基础；应提供有用、准确、可访问的内容及相关图片。专用AI文件、特殊schema并非必需，满足指南也不保证抓取、收录或展示。以下内容安排面向读者，不能描述成Google要求的“AI引用格式”。[Google官方AI Search指南](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)

这份指南仅能支持关于Google的判断，不证明豆包、ChatGPT或其他引擎采用相同的引用规则。本仓库的GEO工作落实为统一实体、明确答案、真实成品、可核查来源和限制条件；不承诺引用率。

GitHub的README用于说明项目用途、价值与上手方式，支持相对文档/图片链接。主README保持在根目录，英文页位于`docs/README.en.md`，两页互链；不要新增`.github/README.md`抢占根README的展示位置。长命令和维护细节放进独立文档。[GitHub README说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 实体与搜索意图

统一首次出现形式：**墨芽封面工作室 / MOYA Video Cover Studio**。后文中文使用“墨芽封面工作室”，英文使用“MOYA Video Cover Studio”；安装和调用标识始终为`video-cover-studio`。不把旧网站、独立模型或其他同名产品当作本仓库的等价实体。

| 用户意图 | 自然使用的中文表达 | 英文表达 | 安排位置 |
|---|---|---|---|
| 做一张小红书封面 | 小红书封面制作、小红书爆款封面设计 | Xiaohongshu / REDnote cover design | 首段、成品图说明 |
| 分享知识与经验 | 知识分享封面、经验教程封面、图文笔记封面 | knowledge-sharing covers, practical tips, photo notes | 六种小红书主展示 |
| 先找合适案例 | 封面参考图库、真实封面案例 | cover reference library | 图库介绍及示例 |
| 直接改文字排版 | 可编辑图文模板、中文排版 | editable cover templates | 真实模板预览 |
| 在Agent里调用 | Codex Skill、Agent Skill | Agent Skill for Codex | 安装和调用 |
| 改已有图或补横版 | 人物轻微美化、3:4和4:3封面 | light portrait retouching, portrait and landscape covers | 作品集与使用文档 |

本轮按这些真实意图组织标题、描述与图注，不反复粘贴关键词，不添加隐藏词、同义词堆砌、伪造对比评价或批量近似问答页。

“爆款”对应用户的搜索意图，不写成必然结果。英文主词使用Xiaohongshu / REDnote cover design，不把产品描述成视频剪辑、完整视频生成或通用广告海报工具。其他平台只作为一行补充用途。

## README的内容顺序

1. 一句话讲清“给谁做什么”，紧接真实成品图。
2. 主展示采用GitHub科技、AI工具、小红书起号、家居收纳、做饭步骤、职场手绘六种封面，突出大字、问题、经验和步骤；不把旅行电影海报、香氛广告、家居杂志放进主拼图。主图展示封面效果；人物美化、横竖版和模板细节放入作品集与使用文档。
3. 放一个可直接复制的调用提示，再给完整安装入口。
4. 用可核验规模说明参考基础，紧邻数据口径和来源。
5. 首页保留安装与调用入口；按用户要求不设置FAQ、人物修改说明或模板导出说明。
6. 将工具参数、校验过程和重建方法链接到深层文档。

图片使用仓库相对路径和描述性alt文字，描述实际画面，不把SEO词塞进alt。重要能力、数量和限制同时保留在可见正文中，不只写进海报。GitHub支持Markdown图片及替代文字。[GitHub图片语法](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#images)

## GitHub About与topics执行值

2026-12-08 已更新并回读远程 About 描述：

> 墨芽 MOYA｜爬取整理 5000+ 小红书爆款封面，含 5279 张千赞参考。按主题检索、提炼标题与构图，让 AI Agent 帮你设计小红书封面。Xiaohongshu / REDnote cover design Skill.

已写入并回读的 topics：

```text
xiaohongshu rednote xiaohongshu-covers cover-design content-creation
agent-skills codex editable-templates chinese-typography image-generation reference-library moya
```

共12个，均只用小写字母和连字符，各少于50字符。About采用中文优先；topics按GitHub规则使用英文slug，展示顺序由 GitHub 控制。GitHub topics用于按主题发现仓库；官方限制为最多20个、每个最多50字符。这里只选与实际功能相关的词，不把SEO/GEO当作产品功能topic。[GitHub topics说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics)

仓库描述可通过GitHub设置或更新仓库API修改；topics是独立配置。本轮已通过 GitHub CLI 更新并读取远程配置核验。[GitHub仓库更新API](https://docs.github.com/en/rest/repos/repos#update-a-repository)

## 社交分享预览

单独准备酒红/纸白的**1280×640**分享图，以“小红书封面 Skill”为主标题，突出实体名、知识/经验分享封面和实际成品。按GitHub官方建议使用PNG/JPG/GIF、文件小于1MB；最低推荐尺寸为640×320，1280×640效果更佳。提交图片文件和设置Social preview是两件事，需要在仓库Settings的Social preview中上传。[GitHub社交预览说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview)

**当前状态：分享图已生成，Social preview尚未上传。** 浏览器工具在选择已有标签和创建预览时连续超时；未更改现有设置。图片为1280×640、333,971字节，见[分享图](images/social-preview.png)。页面验证范围见[本轮发布验证](readme-validation.md)。

## 高赞封面数量核对

2026-12-08 对 `data/catalog.jsonl` 全量重算。筛选数值型 `likes >= 1000` 后，按 `sha256` 去重得到 **5,279 张不同当前主图**；按 `note_id` 去重为 **5,274 篇笔记**，集合记录数为 **5,288 条**（AI 3,930，通用 1,358）。另有210条低于千赞、1条未知。

首页使用“爬取整理5,000+小红书爆款封面”和“5,279张千赞封面”，指以上高赞子集；不是将完整5,733张库存全部计成千赞。点赞依据为各案例采集时的可见值。统计采用当前成功主图，不把历史版本重复计入5,279张。

复核算法：读取所有catalog行，保留`isinstance(likes, (int, float)) and likes >= 1000`，分别计算`set(sha256)`与`set(note_id)`的长度。当前catalog本身保留来源、点赞和采集时间，可逐条核查。

## 所有文案共用的事实表

| 事实 | 正确口径 | 来源 |
|---|---|---|
| 5,733张 | SHA去重后的全库存图片，包括历史素材 | `data/collections.json` |
| 5,499条 / 5,485篇 / 5,490张 | 当前集合记录 / 跨集合独立笔记 / 当前独立图片 | 同上 |
| AI 3,930条 | 采集时可见点赞均≥1,000；不是实时热榜 | 同上 |
| 通用1,569条 | 32领域；不是全部千赞 | 同上 |
| 12套、51页 | 真实可编辑文字模板；原生3:4、1080×1440 | 模板引擎及配方 |
| 4:3 | 人物、界面等由宿主图像工具另行排版 | `SKILL.md` |
| 27条视觉观察 | 有目的选样；不能称全库存都已逐图分析 | `references/moya-visual-evidence.json` |
| 图像能力 | 使用宿主已有且获授权的工具，不提供独立生图模型 | `SKILL.md` |
| MIT | 原创技能代码与文档；不覆盖第三方封面素材 | `LICENSE`、`NOTICE` |

本地核验日为2026-12-08；通用采集日为2026-10-04，AI采集范围为2026-10-04至2026-10-13。核验日期不能写成点赞刷新日期。

## 本轮发布执行与验收

| 执行项 | 本轮安排与验收责任 |
|---|---|
| 实体、事实与FAQ | 中文首页与英文页统一名称，保持上述事实表，发布前由主维护代理完成交叉核对 |
| 六种小红书封面展示 | 第一张拼图为GitHub科技/AI工具/小红书起号，第二张为家居收纳/做饭步骤/职场手绘；统一标原创生成演示，女性角色为虚构成年人，界面与收纳情境为示意，不暗示客户业绩 |
| 模板展示 | 三张原生渲染模板另列，区别于宿主生图；不把三张预览误写成全部模板数 |
| 英文图片路径 | 已替换插入标记，使用从`docs/`出发的`images/hero.png`、两张风格拼图、比例图与模板图；资产落盘后由主维护代理完成完整链接与目视验收 |
| 文档入口 | 英文页链接同目录`SHOWCASE.md`、`USAGE.md`及`../README.md`；主维护代理完成这两页及根README的最终互链 |
| About与topics | 主维护代理远程写入并回读，完成后在最终交付中记录实际状态 |
| Social preview | 尚未上传；作为单独外部设置处理，不列入已完成项 |
| 远程可用性 | 主维护代理发布后回读README及图片URL；本地存在文件不等于远程发布成功 |

所有成品图须真实存在、能打开，图注准确说明来源。生成的示意UI应明确标注，不能标成真实软件截图；不能发布占位破图或私人用户素材。

本任务没有验证Google收录、排名、Search Console权限或AI引用。将来观察自然搜索或答案引用时，记录查询词、时间、地区、实际URL和结果，避免把单次命中说成稳定排名。

当前只维护GitHub托管的仓库内容；不添加用于控制GitHub网页的假`meta`、JSON-LD、`robots.txt`或`sitemap.xml`，不为Google额外制作`llms.txt`。
