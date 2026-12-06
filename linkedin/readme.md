# 🗞️ LinkedIn trending topics (auto-generated)

![n8n](https://img.shields.io/badge/n8n-daily%2007%3A00-ea4b71) ![images](https://img.shields.io/badge/images-GitHub%20Action-22d3ee) ![site](https://img.shields.io/badge/review%20site-GitHub%20Pages-22c55e)

Every morning an n8n flow picks the **top 5 trending IT topics** (InfraSec, data security, DevOps, cloud, AI) and commits them here. This repo's Action then draws an image for each one, publishes a review site, and n8n posts the topics to Discord with their images.

🌐 **Review site:** <https://amolsp777.github.io/apshellupdate/linkedin/>

## 📑 Contents

- [📂 Layout](#-layout)
- [⚙️ What the Action does](#️-what-the-action-does)
- [🖼️ Images](#️-images)
- [✅ Review workflow](#-review-workflow)
- [🛠️ One-time setup](#️-one-time-setup)

## 📂 Layout

```text
.github/workflows/linkedin-render-images.yml   # (repo root) images + review site
linkedin/
  daily/
    2026-12-06/
      README.md                 # the day's 5 topics + all candidates
      01_<slug>/
        post.md                 # story, sources, claude.ai prompt (or a full draft), checklist
        topic.json              # the same data for the site
        image.json              # image content: auto "story" card, or Claude's IMAGE JSON
        image.svg / image.png   # rendered by the Action
  data/history.json             # topics already sent (avoids repeats)
  tools/build_site.py           # image specs from topic.json + the static review site
  tools/render_images.py        # image renderer (Python standard library + headless Chrome)
  tools/dark_style.py           # dark tech style primitives
```

## ⚙️ What the Action does

| Step | Command | Result |
|---|---|---|
| 1️⃣ Specs | `build_site.py specs` | a **story** `image.json` for each topic that has none |
| 2️⃣ Render | `render_images.py --changed-since <before>` | `image.png` for new **and changed** specs |
| 3️⃣ Commit | `git push` | n8n sees the PNGs and posts to Discord |
| 4️⃣ Site | `build_site.py site` | static pages, deployed to GitHub Pages |

## 🖼️ Images

- 🗞️ **story** (automatic): headline, trend score, sources, CVE, the story, "your move" and a takeaway.
- ✍️ **Claude layouts** (from the IMAGE JSON in the prompt's answer): `hero_number`, `checklist`, `versus`, `flow`, `timeline`.
- **Change an image:** open the topic's `image.json` on GitHub, replace it with Claude's IMAGE JSON, commit. The image and site update in about two minutes.
- **Re-render everything** (after changing `tools/`): **Actions → LinkedIn - render images → Run workflow → all**.
- **Locally** (Windows, uses Edge):

```bash
python linkedin/tools/build_site.py specs
python linkedin/tools/render_images.py
python linkedin/tools/build_site.py site --out _site    # open _site/linkedin/index.html
```

## ✅ Review workflow

1. Look at the 5 topics in Discord, or on the review site.
2. Open the topic you like and click **📋 Copy** on the prompt, then paste it into claude.ai.
3. **Optional:** put Claude's IMAGE JSON in that topic's `image.json` for a custom image.
4. **⬇️ Download image**, work through **Before you post**, then post on LinkedIn with the sources in the first comment.

> [!WARNING]
> Topics and drafts come from news summaries. Never post one without checking it.

> [!NOTE]
> This repo and its Pages site are public, so the daily topics are visible to anyone before you post them.

## 🛠️ One-time setup

- **Settings → Actions → General → Workflow permissions:** Read and write.
- **Settings → Pages → Build and deployment → Source:** GitHub Actions.
