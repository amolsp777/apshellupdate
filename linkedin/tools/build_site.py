"""Topic data -> image specs + a static review site (GitHub Pages).

Each topic folder  daily/<date>/<NN>_<slug>/  holds topic.json (written by n8n) and/or post.md.
Older folders that only have post.md are parsed from it.

  python tools/build_site.py specs              # write a "story" image.json where a topic has none
  python tools/build_site.py site --out _site   # build the site into _site/linkedin/

The GitHub Action runs: specs -> render_images.py -> commit PNGs -> site -> deploy to Pages.
"""
import argparse
import html
import json
import re
import shutil
from datetime import date as Date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # .../linkedin
DAILY = ROOT / "daily"
PILLARS = {"infrasec": ("InfraSec", "#22d3ee"), "data security": ("Data security", "#34d399"),
           "devops": ("DevOps", "#a78bfa"), "cloud": ("Cloud", "#818cf8"), "ai": ("AI", "#fb923c")}
TAKEAWAY = {
    "InfraSec": "Patch first, then check your logs for signs it was already used.",
    "Data security": "Know where the data lives before someone else finds it.",
    "DevOps": "Automate the boring fix so it never depends on memory.",
    "Cloud": "Set the guardrail before the bill or the breach arrives.",
    "AI": "Treat AI output like any untrusted input: verify it.",
}


MOVES = {  # generic, safe next steps per pillar for the auto image
    "kev": [("Find it", "list where the product runs"), ("Patch it", "before the CISA deadline"), ("Hunt", "check logs for past use")],
    "InfraSec": [("Find it", "know if you run the affected version"), ("Fix it", "patch or apply the mitigation"), ("Check it", "look for signs of use")],
    "Data security": [("Map it", "know where the data lives"), ("Limit it", "least access, short retention"), ("Watch it", "alert on unusual reads")],
    "DevOps": [("Pin it", "versions, actions and images"), ("Gate it", "checks in the pipeline"), ("Automate it", "remove the manual step")],
    "Cloud": [("Cap it", "budgets with hard limits"), ("Alert on it", "test how fast alerts fire"), ("Review it", "IAM and spend each month")],
    "AI": [("Scope it", "what the AI tool can reach"), ("Verify it", "never trust output blindly"), ("Log it", "prompts, actions and access")],
}


def pillar(name):
    return PILLARS.get(str(name or "").strip().lower(), (str(name or "InfraSec"), "#22d3ee"))


def host(url):
    return re.sub(r"^https?://(www\.)?", "", str(url)).split("/")[0]


def short_date(d):
    try:
        x = Date.fromisoformat(d)
        return f"{x.day} {x.strftime('%b %Y')}"
    except ValueError:
        return d


# ------------------------------------------------------------------ load topics
def section(md, heading):
    """Text under a '## ...heading' line, up to the next '## '."""
    m = re.search(rf"^## [^\n]*{re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", md, re.M | re.S)
    return m.group(1).strip() if m else ""


def from_post_md(folder):
    md = (folder / "post.md").read_text(encoding="utf-8")
    title = re.search(r"^# (?:\S+ )?(.+)$", md, re.M)
    meta = dict(re.findall(r"^\| \S+ (Pillar|Why trending|CVEs) \| (.+?) \|$", md, re.M))
    score = re.search(r"trend%20score-([\d.]+)", md)
    story = re.sub(r"^> ?", "", section(md, "The story"), flags=re.M).strip()
    sources = [{"title": t, "url": u} for t, u in re.findall(r"^- \[(.+?)\]\((https?://[^)]+)\)", section(md, "Sources"), re.M)]
    blocks = lambda h: re.findall(r"```text\n(.*?)\n```", section(md, h), re.S)
    prompt = (blocks("Write it with Claude") or [""])[0]
    post = (blocks("Post") or [""])[0]
    first = (blocks("First comment") or [""])[0]
    nn, _, slug = folder.name.partition("_")
    return {
        "date": folder.parent.name, "rank": int(nn) if nn.isdigit() else 0, "slug": slug, "folder": folder.name,
        "title": title.group(1).strip() if title else slug, "pillar": meta.get("Pillar", "InfraSec"),
        "score": float(score.group(1)) if score else None, "why_trending": meta.get("Why trending", ""),
        "summary": "" if story.startswith("(no summary") else story,
        "cves": [c.strip() for c in meta.get("CVEs", "").split(",") if c.strip()],
        "sources": sources, "mentions": len(sources), "post_text": post, "first_comment": first,
        "prompt": prompt, "verify": [], "mode": "claude" if post else "none",
    }


def load_topic(folder):
    p = folder / "topic.json"
    if p.exists():
        t = json.loads(p.read_text(encoding="utf-8"))
    elif (folder / "post.md").exists():
        t = from_post_md(folder)
    else:
        return None
    nn, _, slug = folder.name.partition("_")
    t.setdefault("date", folder.parent.name)
    t.setdefault("rank", int(nn) if nn.isdigit() else 0)
    t.setdefault("slug", slug)
    t["folder"] = folder.name
    t["pillar"] = pillar(t.get("pillar"))[0]
    return t


def all_days():
    days = {}
    for d in sorted(DAILY.glob("????-??-??"), reverse=True):
        ts = [t for t in (load_topic(f) for f in sorted(d.iterdir()) if f.is_dir()) if t]
        if ts:
            days[d.name] = sorted(ts, key=lambda t: t.get("rank") or 99)
    return days


# ------------------------------------------------------------------ image specs
def headline(title):
    t = re.sub(r"\s*\(added to CISA KEV\)\s*$", "", title)
    m = re.match(r"^(CVE-\d{4}-\d+):\s*(.+?)\s+[–-]\s+(.+)$", t)
    return m.group(3) if m else t


def story_spec(t):
    kev = "CISA KEV" in t.get("title", "") or "CISA KEV" in t.get("why_trending", "")
    hosts = list(dict.fromkeys(host(s["url"]) for s in t.get("sources", []) if s.get("url")))
    facts = []
    if t.get("score") is not None:
        facts.append({"label": "trend score", "value": f'{float(t["score"]):.1f}'})
    facts.append({"label": "sources", "value": str(t.get("mentions") or len(hosts) or 1)})
    if t.get("cves"):
        facts.append({"label": "CVE", "value": t["cves"][0], "color": "red"})
    facts.append({"label": "found", "value": short_date(t.get("date", "")).rsplit(" ", 1)[0]})
    summary = re.sub(r"\s+", " ", t.get("summary") or "").strip()
    if len(summary) > 520:
        summary = summary[:520].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
    return {
        "layout": "story", "auto": True, "rank": t.get("rank", 1), "pillar": t["pillar"],
        "tag": "CISA KEV · EXPLOITED NOW" if kev else f'{t["pillar"].upper()} · TRENDING',
        "items": [{"label": a, "detail": b} for a, b in MOVES.get("kev" if kev else t["pillar"], MOVES["InfraSec"])],
        "headline": headline(t.get("title", "")), "summary": summary, "facts": facts[:4], "sources": hosts[:4],
        "takeaway": ("On CISA's exploited list: patch before the deadline, then hunt." if kev
                     else TAKEAWAY.get(t["pillar"], TAKEAWAY["InfraSec"])),
    }


def write_specs():
    n = 0
    for d in sorted(DAILY.glob("????-??-??")):
        for f in sorted(x for x in d.iterdir() if x.is_dir()):
            if (f / "image.json").exists():
                continue
            t = load_topic(f)
            if not t:
                continue
            (f / "image.json").write_text(json.dumps(story_spec(t), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print("spec", f.relative_to(ROOT))
            n += 1
    print(f"{n} new image spec(s)")


# ------------------------------------------------------------------ site
CSS = """
:root{--bg:#0b1020;--card:#111a2e;--line:#1f2b47;--text:#e6edf7;--muted:#8b9bb4;--cyan:#22d3ee}
*{box-sizing:border-box}body{margin:0;background:var(--bg) radial-gradient(1200px 600px at 90% -10%,#1e3a8a55,transparent) no-repeat;
color:var(--text);font:16px/1.6 Inter,'Segoe UI',system-ui,sans-serif}
a{color:var(--cyan);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:28px 22px 60px}
header.top{display:flex;align-items:center;gap:14px;margin-bottom:26px}
.logo{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,#22d3ee,#6366f1);display:grid;place-items:center;font-weight:900;color:#0b1020}
.brand{font-weight:800;font-size:20px}.brand small{display:block;color:var(--muted);font-weight:500;font-size:13px}
.crumbs{color:var(--muted);font-size:14px;margin-bottom:14px}
h1{font-size:34px;line-height:1.2;margin:6px 0 10px}h2{font-size:15px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin:30px 0 12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;display:flex;flex-direction:column;transition:.15s}
.card:hover{transform:translateY(-3px);border-color:#334466;text-decoration:none}
.thumb{aspect-ratio:4/5;background:#0e1628 center/cover no-repeat;display:grid;place-items:center;color:var(--muted);font-size:13px}
.card .body{padding:14px 16px 16px;color:var(--text)}.card .title{font-weight:700;line-height:1.35;margin:8px 0 6px}
.chip{display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:700;letter-spacing:.04em;border:1px solid}
.meta{color:var(--muted);font-size:13px}
.topic{display:grid;grid-template-columns:minmax(0,440px) minmax(0,1fr);gap:30px;align-items:start}
@media(max-width:880px){.topic{grid-template-columns:1fr}}
.img img{width:100%;border-radius:18px;border:1px solid var(--line);display:block}
.img .ph{aspect-ratio:4/5;border-radius:18px;border:1px dashed var(--line);display:grid;place-items:center;color:var(--muted)}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}
.btn{background:#16223b;border:1px solid #2b3a5c;color:var(--text);padding:9px 16px;border-radius:12px;font-weight:700;font-size:14px;cursor:pointer;font-family:inherit}
.btn:hover{border-color:var(--cyan);text-decoration:none}.btn.primary{background:linear-gradient(135deg,#22d3ee,#6366f1);color:#0b1020;border:0}
.panel{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:12px 0}
.panel p{margin:0}.panel ul{margin:0;padding-left:20px}
pre{background:#0a1222;border:1px solid var(--line);border-radius:14px;padding:14px 16px;white-space:pre-wrap;word-wrap:break-word;
font:13.5px/1.55 'Cascadia Code',Consolas,monospace;color:#cbd5e1;max-height:420px;overflow:auto;margin:0}
.copyhead{display:flex;justify-content:space-between;align-items:center;margin:30px 0 10px}.copyhead h2{margin:0}
.days a{display:flex;justify-content:space-between;padding:12px 16px;border-bottom:1px solid var(--line);color:var(--text)}
.days a:hover{background:#111a2e;text-decoration:none}
.steps{margin:0;padding-left:20px;color:var(--muted)}.steps b{color:var(--text)}
footer{color:var(--muted);font-size:13px;margin-top:50px}
"""

JS = """
document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{
 const t=document.getElementById(b.dataset.copy).innerText;
 try{await navigator.clipboard.writeText(t)}catch(e){const r=document.createRange();r.selectNodeContents(document.getElementById(b.dataset.copy));
 getSelection().removeAllRanges();getSelection().addRange(r);document.execCommand('copy')}
 const o=b.textContent;b.textContent='✅ Copied';setTimeout(()=>b.textContent=o,1600)}));
"""

e = lambda s: html.escape(str(s or ""), quote=True)


def chip(p):
    name, col = pillar(p)
    return f'<span class="chip" style="color:{col};border-color:{col}55;background:{col}18">{e(name)}</span>'


def shell(title, body, depth, repo_url):
    up = "../" * depth
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title>
<meta name="robots" content="noindex"><link rel="stylesheet" href="{up}style.css"></head><body><div class="wrap">
<header class="top"><div class="logo">TS</div><div class="brand"><a href="{up}index.html" style="color:inherit">Trend Scout</a>
<small>Daily trending IT topics for LinkedIn</small></div></header>
{body}
<footer>Built from <a href="{e(repo_url)}">the repo</a>. Drafts are written from news summaries: check every fact before posting.</footer>
</div><script>{JS}</script></body></html>"""


def card(t, href, img):
    bg = f' style="background-image:url(\'{e(img)}\')"' if img else ""
    score = f' · score {t["score"]}' if t.get("score") is not None else ""
    status = "✍️ draft ready" if t.get("post_text") else "📝 to write"
    return (f'<a class="card" href="{e(href)}"><div class="thumb"{bg}>{"" if img else "image coming…"}</div>'
            f'<div class="body">{chip(t["pillar"])} <span class="meta">#{t["rank"]}{score}</span>'
            f'<div class="title">{e(t["title"])}</div><div class="meta">{status}</div></div></a>')


def copy_block(i, heading, text, extra=""):
    return (f'<div class="copyhead"><h2>{heading}</h2><div>{extra}<button class="btn" data-copy="{i}">📋 Copy</button></div></div>'
            f'<pre id="{i}">{e(text)}</pre>')


def topic_page(t, has_img, repo_url, folder_url):
    sources = "".join(f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s.get("title") or host(s["url"]))}</a> '
                      f'<span class="meta">{e(re.sub(r"^https?://(www\.)?", "", s["url"])[:70])}</span></li>' for s in t.get("sources", []))
    img = ('<img src="image.png" alt="post image">' if has_img else '<div class="ph">Image is still rendering. Refresh in a minute.</div>')
    parts = [f'<div class="crumbs"><a href="../../index.html">All days</a> › <a href="../index.html">{e(short_date(t["date"]))}</a> › #{t["rank"]}</div>',
             '<div class="topic"><div class="img">', img, '<div class="btns">']
    if has_img:
        parts.append(f'<a class="btn primary" href="image.png" download="{e(t["date"])}_{e(t["slug"])}.png">⬇️ Download image</a>')
    parts.append(f'<a class="btn" href="{e(folder_url)}" target="_blank" rel="noopener">🐙 Open on GitHub</a></div>')
    if t.get("mode") != "claude":
        parts.append('<div class="panel"><b>🖼️ Want a different image?</b><p class="meta" style="margin-top:6px">Paste the prompt into '
                     'claude.ai, then on GitHub replace <code>image.json</code> in this folder with the IMAGE JSON it gives you. '
                     'The Action re-renders the image and this page in about two minutes.</p></div>')
    parts.append('</div><div>')
    parts.append(f'{chip(t["pillar"])} <span class="meta">#{t["rank"]} of the day · found {e(short_date(t["date"]))}'
                 + (f' · trend score {t["score"]}' if t.get("score") is not None else "") + '</span>')
    parts.append(f'<h1>{e(t["title"])}</h1>')
    if t.get("why_trending"):
        parts.append(f'<p class="meta">📈 {e(t["why_trending"])}</p>')
    if t.get("cves"):
        parts.append('<p>' + " ".join(f'<a class="chip" style="color:#f87171;border-color:#f8717155" target="_blank" rel="noopener" '
                                      f'href="https://nvd.nist.gov/vuln/detail/{e(c)}">{e(c)}</a>' for c in t["cves"]) + '</p>')
    parts.append(f'<h2>📰 The story</h2><div class="panel"><p>{e(t.get("summary") or "No summary in the feed: open the sources.")}</p></div>')
    parts.append(f'<h2>🔗 Sources</h2><div class="panel"><ul>{sources or "<li>none</li>"}</ul></div>')
    if t.get("post_text"):
        parts.append(copy_block("post", "📝 Post", t["post_text"]))
        if t.get("first_comment"):
            parts.append(copy_block("fc", "💬 First comment", t["first_comment"]))
        if t.get("verify"):
            parts.append('<h2>✅ Check before posting</h2><div class="panel"><ul>'
                         + "".join(f'<li>{e(v)}</li>' for v in t["verify"]) + '</ul></div>')
    if t.get("prompt"):
        parts.append('<h2>✍️ Write it with Claude</h2><ol class="steps"><li><b>Copy</b> the prompt below.</li>'
                     '<li><b>Paste</b> it into claude.ai: you get the post, first comment, facts to check and an image JSON.</li>'
                     '<li><b>Optional:</b> put the image JSON in <code>image.json</code> on GitHub for a custom image.</li></ol>')
        parts.append(copy_block("prompt", "Prompt", t["prompt"],
                                '<a class="btn" href="https://claude.ai/new" target="_blank" rel="noopener">Open claude.ai ↗</a> '))
    parts.append('<h2>☑️ Before you post</h2><div class="panel"><ul><li>Every fact checked against the sources</li>'
                 '<li>Image text matches the final post</li><li>No employer, customer or internal details</li>'
                 '<li>Links go in the first comment</li><li>Reply to comments in the first hour</li></ul></div>')
    parts.append('</div></div>')
    return shell(t["title"], "\n".join(parts), 2, repo_url)


def build_site(out, repo_url, branch):
    site = Path(out) / "linkedin"
    if Path(out).exists():
        shutil.rmtree(out)
    site.mkdir(parents=True)
    (site / "style.css").write_text(CSS, encoding="utf-8")
    (Path(out) / "index.html").write_text('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=linkedin/">'
                                          '<a href="linkedin/">Trend Scout</a>', encoding="utf-8")
    days = all_days()
    for d, ts in days.items():
        for t in ts:
            src = DAILY / d / t["folder"]
            dst = site / d / t["folder"]
            dst.mkdir(parents=True)
            has_img = (src / "image.png").exists()
            if has_img:
                shutil.copy2(src / "image.png", dst / "image.png")
            folder_url = f"{repo_url}/tree/{branch}/linkedin/daily/{d}/{t['folder']}"
            (dst / "index.html").write_text(topic_page(t, has_img, repo_url, folder_url), encoding="utf-8")
            t["_img"] = has_img
        cards = "".join(card(t, f'{t["folder"]}/index.html', f'{t["folder"]}/image.png' if t["_img"] else "") for t in ts)
        body = (f'<div class="crumbs"><a href="../index.html">All days</a> › {e(short_date(d))}</div>'
                f'<h1>🗞️ {len(ts)} trending topics · {e(short_date(d))}</h1><div class="grid">{cards}</div>')
        (site / d / "index.html").write_text(shell(f"Trend Scout · {d}", body, 1, repo_url), encoding="utf-8")
    if days:
        latest, ts = next(iter(days.items()))
        cards = "".join(card(t, f'{latest}/{t["folder"]}/index.html', f'{latest}/{t["folder"]}/image.png' if t["_img"] else "") for t in ts)
        archive = "".join(f'<a href="{d}/index.html"><span>🗓️ {e(short_date(d))}</span><span class="meta">{len(x)} topics ›</span></a>'
                          for d, x in days.items())
        body = (f'<h2>Latest · {e(short_date(latest))}</h2><h1>Pick a topic for this week\'s post</h1>'
                f'<div class="grid">{cards}</div><h2>🗂️ All days</h2><div class="panel days" style="padding:0">{archive}</div>')
    else:
        body = '<h1>No topics yet</h1><p class="meta">The n8n flow adds them every morning.</p>'
    (site / "index.html").write_text(shell("Trend Scout", body, 0, repo_url), encoding="utf-8")
    print(f"site: {sum(len(x) for x in days.values())} topic pages over {len(days)} day(s) in {site}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["specs", "site"])
    ap.add_argument("--out", default="_site")
    ap.add_argument("--repo-url", default="https://github.com/amolsp777/apshellupdate")
    ap.add_argument("--branch", default="main")
    a = ap.parse_args()
    if a.cmd == "specs":
        write_specs()
    else:
        build_site(a.out, a.repo_url.rstrip("/"), a.branch)


if __name__ == "__main__":
    main()
