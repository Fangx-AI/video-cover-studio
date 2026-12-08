# Video Cover Studio

把视频做成清楚、具体的视频封面，并沿着你认可的版本继续修改。

适用于小红书、抖音、视频号、B站等视频封面的 **内容提炼、参考分析、人物轻微美化和横竖版适配**。它是给 AI Agent 使用的 Skill，不是一个独立生图模型，也不承诺发布后一定成为爆款。

## 能做什么

- **先看内容再写标题**：从视频或逐字稿确定能兑现的承诺。
- **参考高赞封面**：学习信息层级和构图，区分截图数字与实时数据。
- **人物轻微美化**：保留同一个人的五官、眼镜、表情和姿态，只轻微改善肤色与光影。
- **接着认可图修改**：保留主标题与风格，避免每轮推倒重做。
- **3:4 与 4:3 分别排版**：竖版、横版各自组织标题与人物，读取真实文件尺寸验收。
- **按需配套文案**：只有你提出时，补平台标题、简介和话题。

这套流程来自一轮真实的视频封面制作：选定黑黄人物方案 → 轻微人物美化 → 3:4竖版 → 4:3横版 → 四平台文案。仓库用通用示例说明方法，公开内容不包含原始视频、私人聊天文件或真人照片。

## 安装

将整个仓库放进你的 Agent 技能目录。Codex 默认目录示例：

~~~sh
git clone https://github.com/Fangx-AI/video-cover-studio.git "$HOME/.codex/skills/video-cover-studio"
~~~

如果你配置了其他技能目录，请使用对应路径。其他支持 `SKILL.md` 的 Agent 可按其约定安装整个目录。

安装后在新会话中调用：

~~~text
用 $video-cover-studio，根据这个视频做一张小红书封面。
~~~

## 三个常用请求

**第一次做封面**

~~~text
用 $video-cover-studio，先看这个视频，再做封面。
主题和标题请根据内容提炼，给我一个主方案。
~~~

**只轻微美化人物**

~~~text
这张封面我已经选好了。用 $video-cover-studio，
只把人物稍微美化一点点，五官、文字和排版保持原样。
~~~

**补齐横竖版**

~~~text
以这张认可图为基准，给我3:4和4:3两个比例。
保留人物的轻微美化效果，横版重新排版。
~~~

新封面调用当前 Agent 的图像生成能力；局部修改需要图像编辑和参考图输入能力。Codex 优先使用内置图像工具。其他环境使用已有、获授权的图像工具；只有文本能力时交付提示词并明确状态。

## 本地视频辅助脚本

需要 Python 3.10+，以及 FFmpeg / FFprobe。脚本只使用 Python 标准库，不需要生图 API 密钥。

~~~sh
python scripts/cover_media.py probe --input "/path/video.mp4"

python scripts/cover_media.py sample --video "/path/video.mp4" --output-dir "/path/task/samples" --count 20 --columns 4 --thumb-width 480

python scripts/cover_media.py frame --video "/path/video.mp4" --timestamp 18 --output "/path/task/presenter.png"

python scripts/cover_media.py check --image "/path/portrait.png" --ratio 3:4
python scripts/cover_media.py check --image "/path/landscape.png" --ratio 4:3
~~~

程序不在 PATH 时，通过 `--ffmpeg`、`--ffprobe` 传入其位置；参数帮助见 `--help` 和各子命令。已有非空输出目录或已存在的单帧文件会被拒绝，换用新的输出路径即可。比例不匹配时 `check` 返回退出码1。

例如使用自定义程序位置：

~~~sh
python scripts/cover_media.py --ffmpeg "/tools/ffmpeg" --ffprobe "/tools/ffprobe" sample --video "/path/video.mp4" --output-dir "/path/task/samples"
~~~

| 比例 | 方向 | 尺寸例子 |
|---|---|---|
| 3:4 | 竖版 | 1080×1440、1086×1448 |
| 4:3 | 横版 | 1440×1080、1448×1086 |

文件名或生图提示词写着“4:3”不代表实际比例正确；脚本读取文件尺寸，用整数交叉乘积校验。

## 验证

回归测试使用临时生成的小视频和图片，覆盖媒体读取、抽帧、联系表、正确/错误比例、错误参数和覆盖保护：

~~~sh
python -m unittest discover -s scripts -p "test_cover_media.py" -v
~~~

FFmpeg 不在 PATH 时，可以用 `FFMPEG` 和 `FFPROBE` 环境变量指定测试程序位置。未找到工具时测试会明确跳过；跳过不算执行通过。实际封面仍需目视核对人物、文字和构图。

## 文件

| 文件 | 用途 |
|---|---|
| [SKILL.md](SKILL.md) | Agent 的执行入口 |
| [agents/openai.yaml](agents/openai.yaml) | Codex 显示名称和默认调用提示 |
| [references/prompt-templates.md](references/prompt-templates.md) | 新封面、轻微美化、比例适配提示词 |
| [references/copy-and-evidence.md](references/copy-and-evidence.md) | 配套文案、参考证据和界面真实性 |
| [scripts/cover_media.py](scripts/cover_media.py) | 视频探测、抽帧、联系表和比例检查 |
| [scripts/test_cover_media.py](scripts/test_cover_media.py) | 使用临时合成素材的7项集成回归测试 |

## 质量与边界

验收包含内容准确性、缩略图可读性、人物身份、文字完整性和实际宽高比。生成界面属于示意，不能标成原始截图。创作封面不会自动发布视频或操作平台账号。

MIT License。说明和脚本可复用；你另行使用的照片、视频、截图和品牌素材仍按各自授权使用。
