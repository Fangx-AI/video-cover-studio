# 墨芽封面工作室：工具与进阶用法

[返回首页](../README.md) · [成品作品集](SHOWCASE.md)

以下命令在技能根目录运行。完整安装与首次调用见首页。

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

[scripts/cover_media.py](../scripts/cover_media.py) 提供视频探测、抽样联系表、高清帧提取及图片比例检查，需要 FFmpeg / FFprobe：

~~~sh
python scripts/cover_media.py --help
python scripts/cover_media.py probe --input "/path/video.mp4"
python scripts/cover_media.py check --image "/path/task/portrait.png" --ratio 3:4
python scripts/cover_media.py check --image "/path/task/landscape.png" --ratio 4:3
~~~

抽帧与程序位置参数见各子命令 `--help`。已有合格竖版时保留它，为缺失比例重新排版。验收读取真实文件尺寸，并目视检查标题逐字准确、人物身份、手势、界面真实性和小图可读性；文件名或提示词写了比例不等于成品符合。

## 验证与重建

本次迁移的文件完整性、独立任务演练及工具验证记录见 [v0.2.0验证说明](../references/validation.md)。

~~~sh
python -m unittest discover -s scripts -p 'test_*.py' -v
node --test scripts/test_moya_templates.mjs
~~~

媒体测试需要 FFmpeg / FFprobe；可用 `FFMPEG`、`FFPROBE` 环境变量指定位置。工具缺失导致的跳过不能算执行通过。测试覆盖本地检索、去重、素材校验、输出保护、模板排版及媒体辅助功能，实际封面仍需视觉验收。

[scripts/build_moya_corpus.py](../scripts/build_moya_corpus.py) 供持有原始墨芽源资料的用户重建图库；日常查询与设计直接使用随仓库提供的完整数据即可。重建参数见脚本 `--help`。

## 设计资料与授权

| 入口 | 内容 |
|---|---|
| [SKILL.md](../SKILL.md) | Agent 的执行入口与完整流程 |
| [墨芽设计能力手册](../references/moya-design-playbook.md) | 内容、人群、逐图观察、方案选择与两路制作 |
| [12 套布局参数](../references/moya-layout-recipes.json) | 原模板 ID、结构、适用场景、可编辑字段与限制 |
| [27 条视觉证据](../references/moya-visual-evidence.json) | 既有人工观察、noteId、主图 SHA 与当前案例映射 |
| [全量标题结构画像](../references/moya-title-patterns.json) | 5,485篇独立笔记的六类可见文字结构、统计口径和真实例子 |
| [提示词模板](../references/prompt-templates.md) | 新封面、人物轻微美化和比例适配 |
| [文案与来源规则](../references/copy-and-evidence.md) | 平台标题、简介、参考证据和界面真实性 |
| [图库统计](../data/collections.json) | 当前记录、笔记、图片与历史库存的独立口径 |

原创技能说明、代码与脚本按 [LICENSE](../LICENSE) 使用；第三方封面、照片、截图、字体和商标保留各自权利，详见 [NOTICE](../NOTICE)。素材随库提供用于参考分析，不因此获得把原封面作为原创作品发布的授权。设计应借鉴结构，使用用户自有或获授权的主体素材。

本次任务的私人视频、聊天文件和人物原图不在公开包中。封面创作不自动授权平台发帖或账号操作。
