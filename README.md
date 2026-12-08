# 墨芽封面工作室 / Video Cover Studio

把墨芽的真实封面资料、逐图分析方法和可编辑排版，迁移成一套可本地运行的 **Agent Skill**。从视频、逐字稿、文章或已有封面出发，先找相关案例、看懂构图，再做符合内容的封面，并沿用户认可的版本修改。

适用于小红书、抖音、视频号、B站等平台。图库检索与模板排版在本地运行，无需原网站登录或私人云端；人物、界面和作品海报使用当前 Agent 已有、获授权的图像工具。技能提供创作流程与工具，不训练独立模型；传播效果需要实际发布数据验证。

## 包含什么

- **内容与标题提炼**：确定给谁看、解决什么困惑，以及内容能够兑现的一个主承诺。
- **全量标题结构提取**：按5,485篇独立笔记计算六类标题词面结构，提供真实例子；数字可能是版本号，不自动当作步骤或效果承诺。
- **真实封面案例检索**：按主题、领域、工具、人群和历史可见点赞筛选，返回本地图片、原帖与匹配依据。
- **逐张视觉拆解**：新封面默认检索并实际查看 **3–5 张相关图片**，分析标题层级、构图、色彩、人物和界面证据，再提出可区分的方案。
- **12 套真实文字排版**：共 51 个默认页面，可编辑标题、眉题、正文、颜色、字体类别和版式，实际渲染 SVG、HTML 与 PNG。
- **人物与界面封面**：保留人物身份，按授权轻微美化；准确区分真实截图和生成示意。
- **认可图迭代与多比例适配**：改字、局部修图、3:4 和 4:3 分别排版，读取成品像素验收。已有认可图的局部修改不重新选风格。
- **按需配套文案**：用户提出时补平台标题、简介与话题。

## 随技能分发的真实图库

以下为本地校验于 **2026-12-08（Asia/Shanghai）** 的快照；机器统计、采集时间范围和数据口径见 [data/collections.json](data/collections.json)。

| 集合 | 当前记录 | 独立笔记 | 不同当前主图 |
|---|---:|---:|---:|
| 通用库 `general`，32 个领域 | 1,569 | 1,569 | 1,569 |
| AI 库 `ai` | 3,930 | 3,930 | 3,929 |
| 合计，笔记与图片跨库去重 | **5,499** | **5,485** | **5,490** |

记录按 collection 保存，跨库同一笔记或相同图片字节会分别去重。完整图片库存为 **5,733 张、148,808,620 字节**，其中包含历史图片；历史库存不计入当前推荐案例。

全部图片随仓库和完整 Release 包分发，安装后可离线查询和查看。AI 当前记录的采集时可见点赞均不少于 1,000；通用库覆盖广泛，其中已知点赞的记录为 1,568 条，最低为 2，不能整体称为千赞案例。互动数字是历史可见快照，保留来源口径，不是实时数据或官方全站排名。

[27 条人工视觉分析](references/moya-visual-evidence.json)与全库元数据统计分开：这些样本采用目的性选样，当前已按 noteId 和主图 SHA-256 与 catalog 精确核对，27 条全部有效。它们支持构图讨论，不能代表全库都完成了逐图分析，也不能证明某种设计导致高赞。

## 安装与调用

将完整仓库放入 Agent 的技能目录。Codex 默认目录示例：

~~~sh
git clone https://github.com/Fangx-AI/video-cover-studio.git "$HOME/.codex/skills/video-cover-studio"
~~~

也可下载[完整 Release 包](https://github.com/Fangx-AI/video-cover-studio/releases)，解压到技能目录。请保留 `data/`、`assets/`、`scripts/` 和 `references/`；只复制 `SKILL.md` 会缺少图库和模板。其他支持 `SKILL.md` 的 Agent 按其目录约定安装。

安装后在新会话中调用：

~~~text
用 $video-cover-studio，根据这个视频做小红书封面。
先查相关案例并看3–5张实际图片，提炼视频能兑现的标题，
给我两三个构图不同的方案，再沿选定方案制作。
~~~

已有认可图时可直接说：

~~~text
这张封面已经选好了，只把人物稍微美化一点点。
保留身份、五官、文字和排版，再补一张4:3横版。
~~~

## 查询图库与制作参考画廊

需要 Python 3.10+，仅使用标准库。以下命令在技能根目录运行：

~~~sh
python scripts/moya_library.py stats

python scripts/moya_library.py search --query "GitHub" --collection ai --min-likes 1000 --limit 12 --order relevance

python scripts/moya_library.py search --query "咖啡" --collection general --category "咖啡探店" --limit 8 --order likes

python scripts/moya_library.py gallery --query "AI 教程" --collection ai --limit 6 --output "/path/task/references.html"

python scripts/moya_library.py verify --hashes
~~~

`search` 和 `gallery` 支持 `--query`、`--collection ai|general|all`、`--category`、`--min-likes`、`--limit` 和 `--order relevance|likes`。查询先考虑主题覆盖，再按相关性或历史点赞排列，并对同笔记、同图片去重；这是关键词匹配，不是图像语义搜索。

建议先用具体工具名或主题检索。多个关键词允许部分命中；例如“GitHub 下载”也可能出现只含“下载”的结果，需要根据匹配依据筛选，不能直接当作同题案例。

打开生成的 HTML 可并排看实际图片、作者、原帖和匹配理由。画廊引用安装目录中的本地图片，移动图库后可重新生成。输出 HTML 必须使用新路径。`verify --hashes` 检查当前引用与完整库存的文件、尺寸和真实 SHA-256。

检索出结果后仍须看图：工具 logo、真实界面截图、物理显示器照片和示例拼贴承担不同证据，不能只根据标题或点赞选构图。

## 使用可编辑文字模板

需要 Node.js。默认仅用内置模块即可输出 SVG 与 HTML，不需要生图 API：

~~~sh
node scripts/moya_templates.mjs list
node scripts/moya_templates.mjs validate
node scripts/moya_templates.mjs render --template coffee-log --input "/path/page.json" --output-dir "/path/task/coffee-cover"
~~~

`page.json` 示例，字段可按需省略，未提供的值沿用模板：

~~~json
{
  "page": {
    "title": "一杯咖啡，先记这三点",
    "content": "信息：名称与制作方式。\n口味：自己的真实感受。\n下次：想调整的一处。",
    "kicker": "我的咖啡日记",
    "layout": "coffee"
  },
  "theme": {
    "paper": "#FBF8F2",
    "ink": "#43332C",
    "accent": "#735246",
    "muted": "#8B766C",
    "soft": "#ECE2D7",
    "line": "#D8C8B9",
    "font": "serif",
    "label": "咖啡记录 / COFFEE LOG",
    "footer": "我的咖啡记录",
    "editorialLabel": "日\n常\n笔\n记",
    "splitLabel": "搭配\n笔记",
    "plannerLabel": "按自己的节奏完成"
  }
}
~~~

`page` 修改选定页面，也可用 `pages: [{...}, {...}]` 分别修改各页。`--page 2` 选择第 2 页；`--all` 导出整套默认页面。输出目录必须新建或为空，文字放不下时会报错，需缩短内容、拆页或换版式。

默认输出 `page-01.svg` 和 `page-01.html`。在浏览器打开 HTML，点击按钮可下载 **1080×1440 PNG**；只生成 HTML 不等于已经导出 PNG。已安装 `sharp` 时可直接加 `--png`：

~~~sh
node scripts/moya_templates.mjs render --template coffee-log --input "/path/page.json" --output-dir "/path/task/coffee-pages" --all --png
~~~

中文显示取决于实际字体与渲染环境，成品仍需检查文字与构图。`footer`、`editorialLabel`、`splitLabel`、`plannerLabel` 是本次技能迁移新增的可编辑装饰文字，默认保留墨芽原值。

这 12 套模板原生为 **3:4、1080×1440、纯文字排版，没有照片槽位**。51 页是默认总页数；旧“30 个选题 × 2 个预设”不计作 60 套模板。人物、界面或作品海报，以及 4:3 等其他比例，使用宿主图像工具独立排版；不能将模板拉伸成横版。

## 视频素材与成品检查

[scripts/cover_media.py](scripts/cover_media.py) 提供视频探测、抽样联系表、高清帧提取及图片比例检查，需要 FFmpeg / FFprobe：

~~~sh
python scripts/cover_media.py --help
python scripts/cover_media.py probe --input "/path/video.mp4"
python scripts/cover_media.py check --image "/path/task/portrait.png" --ratio 3:4
python scripts/cover_media.py check --image "/path/task/landscape.png" --ratio 4:3
~~~

抽帧与程序位置参数见各子命令 `--help`。已有合格竖版时保留它，为缺失比例重新排版。验收读取真实文件尺寸，并目视检查标题逐字准确、人物身份、手势、界面真实性和小图可读性；文件名或提示词写了比例不等于成品符合。

## 验证与重建

本次迁移的文件完整性、独立任务演练及工具验证记录见 [v0.2.0验证说明](references/validation.md)。

~~~sh
python -m unittest discover -s scripts -p 'test_*.py' -v
node --test scripts/test_moya_templates.mjs
~~~

媒体测试需要 FFmpeg / FFprobe；可用 `FFMPEG`、`FFPROBE` 环境变量指定位置。工具缺失导致的跳过不能算执行通过。测试覆盖本地检索、去重、素材校验、输出保护、模板排版及媒体辅助功能，实际封面仍需视觉验收。

[scripts/build_moya_corpus.py](scripts/build_moya_corpus.py) 供持有原始墨芽源资料的用户重建图库；日常查询与设计直接使用随仓库提供的完整数据即可。重建参数见脚本 `--help`。

## 设计资料与授权

| 入口 | 内容 |
|---|---|
| [SKILL.md](SKILL.md) | Agent 的执行入口与完整流程 |
| [墨芽设计能力手册](references/moya-design-playbook.md) | 内容、人群、逐图观察、方案选择与两路制作 |
| [12 套布局参数](references/moya-layout-recipes.json) | 原模板 ID、结构、适用场景、可编辑字段与限制 |
| [27 条视觉证据](references/moya-visual-evidence.json) | 既有人工观察、noteId、主图 SHA 与当前案例映射 |
| [全量标题结构画像](references/moya-title-patterns.json) | 5,485篇独立笔记的六类可见文字结构、统计口径和真实例子 |
| [提示词模板](references/prompt-templates.md) | 新封面、人物轻微美化和比例适配 |
| [文案与来源规则](references/copy-and-evidence.md) | 平台标题、简介、参考证据和界面真实性 |
| [图库统计](data/collections.json) | 当前记录、笔记、图片与历史库存的独立口径 |

原创技能说明、代码与脚本按 [LICENSE](LICENSE) 使用；第三方封面、照片、截图、字体和商标保留各自权利，详见 [NOTICE](NOTICE)。素材随库提供用于参考分析，不因此获得把原封面作为原创作品发布的授权。设计应借鉴结构，使用用户自有或获授权的主体素材。

本次任务的私人视频、聊天文件和人物原图不在公开包中。封面创作不自动授权平台发帖或账号操作。
