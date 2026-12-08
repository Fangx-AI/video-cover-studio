# 墨芽封面工作室｜小红书爆款封面 Skill

**爬取并整理 5,000+ 张小红书爆款封面，让 Agent 帮你找参考、做封面。**

**MOYA Video Cover Studio** 把案例检索、标题提炼和封面设计装进一个 Skill。给它文稿、提纲或已有图片，参考相关高赞案例，做出适合你内容的小红书封面。

[**开始制作 ↓**](#开始制作) · [**看完整作品集 →**](docs/SHOWCASE.md) · [English](docs/README.en.md)

![墨芽封面工作室：科技、AI工具、自媒体、家居、烹饪和职场的不同小红书封面风格](docs/images/hero.png)

**5,279 张千赞封面** · **32 个生活领域 + AI** · **完整图库随 Skill 提供**

## 同样做封面，每个行业都该有自己的表达

知识分享要把问题说清楚，生活经验要先说出用户的困惑。墨芽围绕小红书信息流中的第一眼，安排标题、人物、标注和画面。

![GitHub教程、AI工具选择、小红书起号三种大字人物封面演示](docs/images/cover-styles-01.jpg)

**科技教程 / AI 工具 / 自媒体**：黑黄大字、人物抠图、卡片与圈画，把“这条内容解决什么问题”直接放到封面上。

![家居收纳的痛点提问、做饭教程的步骤拆解、职场分享的手绘笔记封面演示](docs/images/cover-styles-02.jpg)

**家居收纳 / 做饭教程 / 职场分享**：痛点提问、三步结构、手绘笔记，用不同的标题与信息组织方式呈现内容。

## 5,000+ 高赞案例，先参考再设计

按行业、工具或人群找到相关封面，看标题怎么写、重点怎么排、人物和截图怎么放，再为你的内容重新设计。

![墨芽本地图库中不同主题的真实第三方封面参考，含原帖来源索引](docs/images/reference-library.jpg)

| 随技能提供 | 能怎么用 |
|---|---|
| **5,279 张千赞封面** | 当前主图去重，采集时点赞 ≥1,000；按主题寻找高赞参考 |
| **AI + 32 个生活领域** | 覆盖科技教程、职场、美食、家居、旅行、穿搭等内容 |
| **5,733 张完整图片库存**，含历史版本 | 参考图片随包安装，可在本地检索、打开和对照 |

## 开始制作

### 1. 安装完整 Skill

在终端运行，将完整仓库安装到 Codex 技能目录：

```sh
git clone https://github.com/Fangx-AI/video-cover-studio.git "$HOME/.codex/skills/video-cover-studio"
```

或者[下载完整安装包](https://github.com/Fangx-AI/video-cover-studio/releases/latest)。支持 `SKILL.md` 的其他 Agent 按各自的目录约定安装。请保留图库和模板等文件，完整参考图片约 149 MB，另需代码及 Git 存储空间。

### 2. 把内容交给 Agent

安装后，在新会话里附上文稿、提纲或视频素材，复制这段话：

```text
用 $video-cover-studio 把这篇知识或经验分享做成小红书 3:4 封面。
先提炼内容能兑现的一个观看理由，检索并查看 3–5 张相关案例，
给我两三个构图不同的方案，再沿选定方案制作 PNG 或 JPG 图片。
最后交付图片文件，并检查中文、人物和实际比例。
```

按需使用工具：查图库用 **Python 3.10+**；排文字模板用 **Node.js**；从视频抽帧时用 **FFmpeg / FFprobe**。人物与摄影封面需要 Agent 可用的图像工具。[命令、输入示例与验收方法 →](docs/USAGE.md)

## 文档与授权

[完整工具用法](docs/USAGE.md) · [Agent 执行入口](SKILL.md) · [设计手册](references/moya-design-playbook.md) · [验证记录](references/validation.md) · [SEO / GEO 维护说明](docs/seo-geo-notes.md)

原创技能说明、代码与模板引擎按 [MIT License](LICENSE) 使用。第三方封面、字体、照片及商标保留各自权利，参见 [NOTICE](NOTICE)；参考图随库提供不等于可以当作自己的原创作品发布。

由 [Fangx-AI](https://github.com/Fangx-AI) 维护。欢迎用 [Issues](https://github.com/Fangx-AI/video-cover-studio/issues) 分享使用反馈与成品建议。
