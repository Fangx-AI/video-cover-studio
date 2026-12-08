# MOYA Video Cover Studio

[简体中文](../README.md) · [Showcase](SHOWCASE.md) · [Usage guide](USAGE.md) · Agent Skill: `video-cover-studio`

**5,000+ high-like Xiaohongshu covers, collected for your next design.**

MOYA Video Cover Studio (墨芽封面工作室) is an Agent Skill for **Xiaohongshu / REDnote cover design**: knowledge-sharing posts, practical tips, and photo notes. Bring a video, article, transcript, or approved cover. Your agent finds relevant examples, turns the useful idea into a readable headline, and creates or refines the cover image.

**5,279 covers with 1,000+ captured likes · 32 lifestyle categories + AI · Bundled local images**

![MOYA Video Cover Studio with original finished cover examples](images/hero.png)

## See what you can make

**Six Xiaohongshu cover approaches.** Explore GitHub explainers, AI tools, starting an account, home organization, cooking steps, and handwritten career notes. Each puts the reader's question, takeaway, or steps where they can be read in a small phone feed.

![Xiaohongshu covers for GitHub explainers, AI tools, and account-starting tips](images/cover-styles-01.jpg)

![Xiaohongshu covers for home organization, cooking steps, and career notes](images/cover-styles-02.jpg)

## Try it with your agent

```text
Use $video-cover-studio to make a Xiaohongshu cover for this video.
Find relevant examples and inspect 3–5 actual images first.
Choose one promise the video supports, then propose distinct compositions.
Create the selected cover and check the saved image dimensions.
```

## Install the complete skill

For Codex:

```sh
git clone https://github.com/Fangx-AI/video-cover-studio.git "$HOME/.codex/skills/video-cover-studio"
```

Or download a [complete release](https://github.com/Fangx-AI/video-cover-studio/releases). Keep `assets/`, `data/`, `scripts/`, and `references/` together, then start a new agent session. Other agents that support `SKILL.md` use their own skill directory conventions.

| What you want to do | What it uses |
|---|---|
| Search and inspect the bundled reference library | Python 3.10+; local files |
| Render editable text templates | Node.js; browser PNG export, or optional `sharp` |
| Create presenter, interface, or scene covers | Image tools supplied by your host agent |
| Inspect a video or extract frames | FFmpeg / FFprobe |

## 5,000+ high-like references, ready to explore

Search by subject, tool, or audience. Open the matching covers, study their headlines and composition, then create a design for your own content.

| Included | What you can do |
|---|---|
| **5,279 distinct current covers with 1,000+ captured likes** | Find high-like references relevant to your subject |
| **AI + 32 lifestyle categories** | Explore technology, careers, food, home, travel, fashion, and more |
| **5,733 archived images**, including history | Install, search, and open the complete local image library |

## Explore the tools

[Showcase](SHOWCASE.md) · [Full usage guide](USAGE.md) · [Design playbook](../references/moya-design-playbook.md) · [Template recipes](../references/moya-layout-recipes.json) · [Agent instructions](../SKILL.md)

```sh
python scripts/moya_library.py search --query "GitHub" --collection ai --min-likes 1000 --limit 8
node scripts/moya_templates.mjs list
```

Run commands from the skill root. To report a problem, include the command, expected result, and a non-private sample in [Issues](https://github.com/Fangx-AI/video-cover-studio/issues).

Original skill code and documentation use the [MIT license](../LICENSE). See [NOTICE](../NOTICE) for third-party reference material.

The same cover workflow can also be adapted to Douyin, WeChat Channels, and Bilibili.
