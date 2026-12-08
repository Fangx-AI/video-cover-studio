# MOYA Video Cover Studio

[简体中文](../README.md) · [Showcase](SHOWCASE.md) · [Usage guide](USAGE.md) · Agent Skill: `video-cover-studio`

**Make your next Xiaohongshu cover clear at a glance.**

MOYA Video Cover Studio (墨芽封面工作室) is an Agent Skill for **Xiaohongshu / REDnote cover design**: knowledge-sharing posts, practical tips, and photo notes. Bring a video, article, transcript, or approved cover. Your agent finds relevant examples, turns the useful idea into a readable headline, and creates or refines the cover image.

**5,733 archived reference images · 12 editable template sets · Portrait and landscape workflows**

![MOYA Video Cover Studio with original finished cover examples](images/hero.png)

## See what you can make

**Six Xiaohongshu cover approaches.** Explore GitHub explainers, AI tools, starting an account, home organization, cooking steps, and handwritten career notes. Each puts the reader's question, takeaway, or steps where they can be read in a small phone feed.

![Xiaohongshu covers for GitHub explainers, AI tools, and account-starting tips](images/cover-styles-01.jpg)

![Xiaohongshu covers for home organization, cooking steps, and career notes](images/cover-styles-02.jpg)

*Original showcase demos created through the host's image-generation tool. All presenters are fictional adults; repository and app interfaces are schematic. Storage comparison cards are staged scenarios. These are finished cover demonstrations, not live customer results or published engagement case studies. See the [showcase](SHOWCASE.md) for individual examples and their provenance.*

**Editable pages for your next post.** Start with 12 text template sets containing 51 default pages. Change the title, copy, colors, and type style; export SVG or HTML, then download a 1080×1440 PNG from the browser.

![Three text-template pages rendered by the bundled editable template engine](images/template-gallery.png)

*Three native template renders, shown separately from the image-generated demos. The full library contains 12 template sets and 51 default pages.*

**Keep working from the version you chose.** Ask for a small portrait touch-up, a wording change, or a separate landscape composition. The workflow keeps your approved image as the reference for the next edit.

![A portrait and landscape cover pair with composition adapted for each ratio](images/ratio-adaptation.jpg)

*3:4 and 4:3 are composed separately. Portrait editing examples use a fictional woman; view the [showcase](SHOWCASE.md) for the comparison and actual image dimensions.*

## Try it with your agent

```text
Use $video-cover-studio to make a Xiaohongshu cover for this video.
Find relevant examples and inspect 3–5 actual images first.
Choose one promise the video supports, then propose distinct compositions.
Create the selected cover and check the saved image dimensions.
```

Already have a cover you like?

```text
Keep this approved cover. Retouch the person very lightly while preserving
their appearance, expression, text, and layout. Then make a separate 4:3 version.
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

## A reference library you can inspect

The current catalog contains **5,499 collection records from 5,485 distinct notes, referencing 5,490 distinct current images**. The full archive includes **5,733 distinct images**, including history kept outside current recommendations.

| Collection | Current records | Distinct current images |
|---|---:|---:|
| General: 32 subject areas | 1,569 | 1,569 |
| AI | 3,930 | 3,929 |

The AI records each showed at least 1,000 likes when captured. The general collection includes lower-like examples. These are historical observations, not live rankings or proof that a design caused engagement.

Files were locally verified on **December 8, 2026**. The general captures are from October 4, 2026; AI captures span October 4–13, 2026. See the [exact counts and dates](../data/collections.json), [27 documented visual observations](../references/moya-visual-evidence.json), and [validation notes](../references/validation.md).

## Questions before you start

### Does MOYA include an image-generation model?

MOYA provides the reference library, editable templates, and design workflow. The outputs are cover images and editable text pages; a video can supply the subject, transcript, and source frames. Image creation and editing use the authorized tools available in your host agent. Local library search and text template rendering need no image-generation API.

### Can it make both 3:4 and 4:3 covers?

Yes: portrait and landscape covers are composed separately. The built-in text templates are native **3:4, 1080×1440**. Presenter, interface, and 4:3 compositions use the host agent's image tools, followed by a check of the actual saved dimensions.

### Can I use the reference covers as my own work?

Third-party covers retain their original rights. Use them to study structure, and create your cover with your own or licensed assets. The [MIT license](../LICENSE) covers the original skill code and documentation; read [NOTICE](../NOTICE) for third-party material.

## Explore the tools

[Showcase](SHOWCASE.md) · [Full usage guide](USAGE.md) · [Design playbook](../references/moya-design-playbook.md) · [Template recipes](../references/moya-layout-recipes.json) · [Agent instructions](../SKILL.md)

```sh
python scripts/moya_library.py search --query "GitHub" --collection ai --min-likes 1000 --limit 8
node scripts/moya_templates.mjs list
```

Run commands from the skill root. To report a problem, include the command, expected result, and a non-private sample in [Issues](https://github.com/Fangx-AI/video-cover-studio/issues).

The same cover workflow can also be adapted to Douyin, WeChat Channels, and Bilibili.
