"""Render LinkedIn post images from image.json specs (dark tech style, 5 layouts).

n8n writes   daily/<date>/<NN>_<slug>/image.json  (or build_site.py specs writes a "story" one)
this writes  daily/<date>/<NN>_<slug>/image.svg + image.png  (1080x1350 canvas, PNG at 2x)

Layouts (Claude picks one per topic, the n8n flow makes sure the 5 daily topics differ):
  hero_number  giant number + 2x2 tiles
  checklist    readiness checklist with boxes
  versus       risky vs. safe columns
  flow         numbered vertical steps
  timeline     dated events on a rail
  story        auto card from the news item (no-AI mode): headline, facts, story, sources

Usage:
  python tools/render_images.py                 # every image.json that has no image.png yet
  python tools/render_images.py --all           # re-render everything
  python tools/render_images.py path/to/image.json [...]
  python tools/render_images.py --svg-only      # skip the browser step
  python tools/render_images.py --changed-since <sha>   # also re-render image.json changed since <sha>
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dark_style import (Svg, W, H, BG, CYAN, INDIGO, ORANGE, PURPLE, GREEN, RED, AMBER, TEAL,  # noqa: E402
                        TEXT, MUTED, CARD, CARD_STROKE, MONO, SANS)

ROOT = Path(__file__).resolve().parents[1]
PILLAR_COLOR = {"infrasec": CYAN, "data security": TEAL, "devops": PURPLE, "cloud": INDIGO, "ai": ORANGE}
LAYOUT_GLOWS = {  # (cx, cy, r, colour, opacity) - each layout gets its own light
    "hero_number": [(0.15, 0.30, 0.65, "#7f1d1d", 0.55), (0.95, 0.00, 0.60, "#1e3a8a", 0.70)],
    "checklist": [(0.90, 0.10, 0.70, "#065f46", 0.55), (0.05, 0.95, 0.50, "#1e3a8a", 0.45)],
    "versus": [(0.00, 0.50, 0.55, "#7f1d1d", 0.45), (1.00, 0.50, 0.55, "#14532d", 0.50)],
    "flow": [(0.80, 0.05, 0.65, "#4c1d95", 0.60), (0.10, 0.85, 0.55, "#0e7490", 0.40)],
    "timeline": [(0.50, 0.00, 0.70, "#1e3a8a", 0.70), (0.95, 0.90, 0.50, "#7c2d12", 0.45)],
}
EXTRA = f"""
<linearGradient id="hot" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{RED}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>
<linearGradient id="cool" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{INDIGO}"/></linearGradient>"""


# ------------------------------------------------------------------ text fitting
def text_w(s, size, bold=True):
    """Rough rendered width: Segoe UI / Inter average glyph width."""
    k = 0.58 if bold else 0.52
    return sum(size * (0.32 if ch in " .,:;'!|il1" else 0.75 if ch in "MW@%" else k) for ch in s)


def wrap(s, size, maxw, bold=True, max_lines=3):
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        if text_w(t, size, bold) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;: ") + "…"
    return lines


def fit(s, maxw, start, smallest, bold=True):
    size = start
    while size > smallest and text_w(s, size, bold) > maxw:
        size -= 2
    return size


def para(svg, x, y, s, size, maxw, color=TEXT, weight=600, max_lines=2, gap=None, anchor="start"):
    """Wrapped text block; returns the y after the last line."""
    gap = gap or round(size * 1.3)
    lines = wrap(s, size, maxw, weight >= 600, max_lines)
    for i, ln in enumerate(lines):
        svg.text(x, y + i * gap, ln, size, weight, color, anchor)
    return y + (len(lines) - 1) * gap


# ------------------------------------------------------------------ page parts
def page(spec):
    layout = spec.get("layout", "checklist")
    c = PILLAR_COLOR.get(str(spec.get("pillar", "")).lower(), CYAN)
    s = Svg()
    s.defs()
    glows = LAYOUT_GLOWS.get(layout, LAYOUT_GLOWS["checklist"])
    g = "".join(
        f'<radialGradient id="g{i}" cx="{cx}" cy="{cy}" r="{r}"><stop offset="0" stop-color="{col}" '
        f'stop-opacity="{op}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>'
        for i, (cx, cy, r, col, op) in enumerate(glows))
    s.add(f"<defs>{g}{EXTRA}</defs>")
    s.rect(0, 0, W, H, 0, BG)
    s.rect(0, 0, W, H, 0, "url(#dots)")
    for i in range(len(glows)):
        s.rect(0, 0, W, H, 0, f"url(#g{i})")
    s.add('<g transform="translate(0,30)">')  # closed by Svg.save()

    tag = str(spec.get("tag") or spec.get("pillar", "")).upper()[:42]
    tw = text_w(tag, 22) + 2 * len(tag) + 80  # + letter-spacing
    s.rect(60, 50, tw, 52, 26, "#0e1a2b", c, 2)
    s.add(f'<circle cx="88" cy="76" r="7" fill="{RED}"/>')
    s.text(106, 85, tag, 22, 700, c, ls=2)

    t1, t2 = spec.get("title_line1", ""), spec.get("title_line2", "")
    size = min(fit(t1, 960, 70, 44), fit(t2, 960, 70, 44))
    s.text(60, 120 + size * 1.1, t1, size, 800, TEXT, ls=-1)
    s.text(60, 120 + size * 2.25, t2, size, 800, c, ls=-1)
    y = 120 + size * 2.25 + 52
    if spec.get("subtitle"):
        y = para(s, 60, y, spec["subtitle"], 27, 960, MUTED, 500, 2) + 30
    return s, c, y + 20


def takeaway(s, txt, c, y=1170):
    if not txt:
        return
    s.rect(60, y, 960, 112, 26, "#0e1a2b", c, 2.5, shadow=True)
    s.chip_icon(88, y + 24, 64, "target", c)
    lines = wrap(txt, 27, 830, True, 2)
    yy = y + (64 if len(lines) == 1 else 48)
    for i, ln in enumerate(lines):
        s.text(176, yy + i * 36, ln, 27, 800, TEXT)


def items(spec, n):
    out = []
    for it in (spec.get("items") or [])[:n]:
        if isinstance(it, str):
            out.append((it, ""))
        else:
            out.append((it.get("label", ""), it.get("detail", "")))
    return out


# ------------------------------------------------------------------ layouts
def hero_number(spec):
    s, c, y = page(spec)
    y = max(y, 330)
    s.rect(60, y, 960, 300, 30, CARD, CARD_STROKE, 2, shadow=True)
    val = str(spec.get("big_value", "!"))
    vs = fit(val, 880, 180, 80)
    s.text(540, y + 70 + vs * 0.72, val, vs, 900, "url(#hot)", "middle", ls=-4)
    para(s, 540, y + 262, spec.get("big_label", ""), 26, 880, MUTED, 600, 1, anchor="middle")
    y += 330
    its = items(spec, 4)
    th = min(220, (1150 - y - 20) // 2 - 10)
    for i, (a, b) in enumerate(its):
        x, yy = 60 + (i % 2) * 490, y + (i // 2) * (th + 20)
        s.rect(x, yy, 470, th, 24, CARD, CARD_STROKE, 2)
        s.num(x + 44, yy + 46, i + 1, c)
        end = para(s, x + 82, yy + 55, a, 25, 360, TEXT, 800, 2)
        para(s, x + 30, end + 44, b, 19, 410, MUTED, 500, 3, gap=26)
    takeaway(s, spec.get("takeaway"), c)
    return s


def checklist(spec):
    s, c, y = page(spec)
    y = max(y, 330)
    its = items(spec, 6)
    row = min(128, (1130 - y - 90) // max(1, len(its)))
    s.rect(60, y, 960, 90 + row * len(its), 30, CARD, CARD_STROKE, 2, shadow=True)
    s.icon("check", 100, y + 28, 30, GREEN)
    s.text(144, y + 54, str(spec.get("big_label") or "SCORE YOURSELF").upper()[:40], 22, 800, GREEN, ls=2)
    s.text(980, y + 54, f"0 / {len(its)}", 24, 800, MUTED, "end", MONO)
    for i, (a, b) in enumerate(its):
        yy = y + 90 + i * row
        if i:
            s.add(f'<line x1="100" y1="{yy}" x2="980" y2="{yy}" stroke="{CARD_STROKE}" stroke-width="1.5"/>')
        s.rect(100, yy + 26, 38, 38, 9, "none", c, 3)
        end = para(s, 166, yy + 56, a, 26, 790, TEXT, 700, 1)
        para(s, 166, end + 34, b, 19, 790, MUTED, 500, 2, gap=25)
    takeaway(s, spec.get("takeaway"), c)
    return s


def versus(spec):
    s, c, y = page(spec)
    y = max(y, 330)
    n = max(len((spec.get("left_items") or [])[:5]), len((spec.get("right_items") or [])[:5]), 1)
    step = min(165, (1130 - y - 110) // n)
    h = 110 + step * n
    cols = [(60, RED, "alert", spec.get("left_title") or "RISKY", spec.get("left_items") or [], "bad"),
            (560, GREEN, "shield", spec.get("right_title") or "SAFER", spec.get("right_items") or [], "ok")]
    for x, col, ic, ttl, its, kind in cols:
        s.rect(x, y, 460, h, 28, CARD, col, 2.5, shadow=True)
        s.rect(x, y, 460, 84, 28, col, op=0.14)
        s.icon(ic, x + 30, y + 26, 32, col)
        s.text(x + 76, y + 54, str(ttl).upper()[:22], 22, 800, col, ls=2)
        its = its[:5]
        for i, it in enumerate(its):
            yy = y + 130 + i * step
            s.badge(x + 46, yy - 8, kind, 17)
            para(s, x + 80, yy, it, 22, 350, TEXT, 600, 3, gap=29)
    s.add(f'<circle cx="540" cy="{y + h / 2}" r="34" fill="{BG}" stroke="{MUTED}" stroke-width="2"/>')
    s.text(540, y + h / 2 + 9, "VS", 24, 900, MUTED, "middle")
    takeaway(s, spec.get("takeaway"), c)
    return s


def flow(spec):
    s, c, y = page(spec)
    y = max(y, 330)
    its = items(spec, 5)
    step = min(165, (1140 - y) // max(1, len(its)))
    s.add(f'<line x1="104" y1="{y + 50}" x2="104" y2="{y + (len(its) - 1) * step + 50}" stroke="{c}" '
          f'stroke-width="4" stroke-dasharray="2 12" stroke-linecap="round"/>')
    for i, (a, b) in enumerate(its):
        yy = y + i * step
        s.add(f'<circle cx="104" cy="{yy + 50}" r="34" fill="{BG}" stroke="{c}" stroke-width="3"/>')
        s.text(104, yy + 61, str(i + 1), 30, 900, c, "middle")
        s.rect(168, yy, 852, step - 22, 22, CARD, CARD_STROKE, 2, shadow=True)
        end = para(s, 200, yy + 46, a, 26, 790, TEXT, 800, 1)
        para(s, 200, end + 34, b, 19, 790, MUTED, 500, 2, gap=25)
    takeaway(s, spec.get("takeaway"), c)
    return s


def timeline(spec):
    s, c, y = page(spec)
    y = max(y, 330)
    if spec.get("big_value"):
        s.rect(60, y, 960, 96, 24, "#0e1a2b", AMBER, 2)
        s.icon("clock", 92, y + 30, 36, AMBER)
        s.text(146, y + 62, str(spec["big_value"])[:20], 34, 900, AMBER, ls=-1)
        para(s, 146 + text_w(str(spec["big_value"])[:20], 34) + 24, y + 60, spec.get("big_label", ""),
             22, 960 - 150 - text_w(str(spec["big_value"])[:20], 34), MUTED, 600, 1)
        y += 126
    its = items(spec, 5)
    step = min(160, (1140 - y) // max(1, len(its)))
    s.add(f'<line x1="300" y1="{y + 30}" x2="300" y2="{y + (len(its) - 1) * step + 40}" stroke="{c}" '
          f'stroke-opacity="0.55" stroke-width="5" stroke-linecap="round"/>')
    for i, (date, ev) in enumerate(its):
        yy = y + i * step
        col = RED if i == len(its) - 1 else c
        ds = fit(date, 190, 22, 15)
        w = text_w(date, ds) + 44
        s.rect(270 - w, yy + 14, w, 46, 23, col, col, 1.5, op=0.16)
        s.text(270 - w / 2, yy + 45, date, ds, 800, col, "middle", MONO)
        s.add(f'<circle cx="300" cy="{yy + 37}" r="12" fill="{col}" stroke="{BG}" stroke-width="4"/>')
        s.rect(336, yy, 684, step - 24, 20, CARD, CARD_STROKE, 2)
        para(s, 364, yy + 46, ev, 23, 630, TEXT, 600, 3 if step > 140 else 2, gap=30)
    takeaway(s, spec.get("takeaway"), c)
    return s


STORY_GLOWS = [  # picked by rank so the 5 daily cards look different
    [(0.95, 0.00, 0.65, "#1e3a8a", 0.75), (0.05, 0.90, 0.50, "#0e7490", 0.40)],
    [(0.10, 0.10, 0.60, "#4c1d95", 0.60), (0.95, 0.85, 0.55, "#1e3a8a", 0.50)],
    [(0.90, 0.15, 0.60, "#065f46", 0.55), (0.05, 0.75, 0.50, "#1e3a8a", 0.45)],
    [(0.15, 0.05, 0.65, "#7c2d12", 0.50), (0.90, 0.90, 0.55, "#4c1d95", 0.45)],
    [(0.50, 0.00, 0.70, "#0e7490", 0.55), (0.90, 0.95, 0.50, "#7f1d1d", 0.40)],
]


def story(spec):
    """Auto card made from the news item itself (no AI needed): headline, facts, story, sources."""
    rank = int(spec.get("rank") or 1)
    LAYOUT_GLOWS["story"] = STORY_GLOWS[(rank - 1) % len(STORY_GLOWS)]
    s, c, _ = page({**spec, "title_line1": "", "title_line2": "", "subtitle": ""})

    head = str(spec.get("headline") or f"{spec.get('title_line1', '')} {spec.get('title_line2', '')}").strip()
    size = 64
    while size > 44 and len(wrap(head, size, 960, True, 9)) > 3:
        size -= 2
    lines = wrap(head, size, 960, True, 3)
    gap = round(size * 1.12)
    y = 130 + size
    for i, ln in enumerate(lines):
        s.text(60, y + i * gap, ln, size, 800, c if i == len(lines) - 1 else TEXT, ls=-1)
    y += (len(lines) - 1) * gap + 50

    facts = [f for f in (spec.get("facts") or []) if f.get("value")][:4]
    if facts:
        tw = (960 - 20 * (len(facts) - 1)) / len(facts)
        for i, f in enumerate(facts):
            x = 60 + i * (tw + 20)
            s.rect(x, y, tw, 112, 22, CARD, CARD_STROKE, 2)
            v = str(f["value"])[:24]
            vs = max(16, min(34, int((tw - 48) / (0.62 * max(1, len(v))))))  # monospace width
            s.text(x + 24, y + 58, v, vs, 800, {"red": RED, "amber": AMBER, "green": GREEN}.get(f.get("color"), c), font=MONO)
            s.text(x + 24, y + 92, str(f.get("label", "")).upper()[:20], 17, 700, MUTED, ls=2)
        y += 140

    srcs = [str(x) for x in (spec.get("sources") or [])][:4]
    src_h = 120 if srcs else 0
    bottom = 1150 - (src_h + 24 if srcs else 0)
    body = str(spec.get("summary") or "Open the post page for the full story and sources.")
    moves = items(spec, 3)
    room = bottom - y
    # story text: biggest size that fits; keep the "your move" card only if both fit
    def size_for(avail):
        for bs in (34, 32, 30, 28, 26, 24):
            n = len(wrap(body, bs, 888, False, 99))
            if 112 + (n - 1) * round(bs * 1.45) + 44 <= avail:
                return bs
        return None
    moves_h = 76 + 62 * len(moves) if moves else 0
    bs = size_for(room - moves_h - 24) if moves else None
    if bs is None:
        moves, moves_h = [], 0
        bs = size_for(room) or 24
    gap = round(bs * 1.45)
    bl = wrap(body, bs, 888, False, max(1, (room - moves_h - 156) // gap + 1))
    box_h = 112 + (len(bl) - 1) * gap + 44 if moves else room
    s.rect(60, y, 960, box_h, 28, CARD, CARD_STROKE, 2, shadow=True)
    s.icon("file", 96, y + 30, 30, c)
    s.text(140, y + 55, str(spec.get("summary_title") or "THE STORY").upper(), 22, 800, c, ls=2)
    for i, ln in enumerate(bl):
        s.text(96, y + 112 + i * gap, ln, bs, 500, TEXT)
    if moves:
        yy = y + box_h + 24
        mh = bottom - yy
        s.rect(60, yy, 960, mh, 28, CARD, CARD_STROKE, 2, shadow=True)
        s.icon("wrench", 96, yy + 28, 30, GREEN)
        s.text(140, yy + 53, "YOUR MOVE", 22, 800, GREEN, ls=2)
        step = min(90, (mh - 76) / len(moves))
        dx = 150 + max(text_w(a, 25) for a, _ in moves) + 30
        for i, (a, b) in enumerate(moves):
            ry = yy + 70 + i * step + step / 2
            s.badge(116, ry - 8, "ok", 17)
            s.text(150, ry, a, 25, 800, TEXT)
            if b:
                s.text(dx, ry, b[:60], 22, 500, MUTED)
    if srcs:
        y = bottom + 24
        s.rect(60, y, 960, src_h, 24, "#0e1a2b", CARD_STROKE, 2)
        s.icon("globe", 92, y + 22, 26, MUTED)
        s.text(130, y + 44, "SOURCES", 17, 800, MUTED, ls=2)
        x = 92
        for h in srcs:
            hs = h[:28]
            w = 0.62 * 19 * len(hs) + 36  # monospace width
            if x + w > 1000:
                break
            s.rect(x, y + 62, w, 38, 19, c, c, 1.5, op=0.12)
            s.text(x + w / 2, y + 88, hs, 19, 600, c, "middle", MONO)
            x += w + 14
    takeaway(s, spec.get("takeaway"), c)
    return s


LAYOUTS = {"hero_number": hero_number, "checklist": checklist, "versus": versus, "flow": flow, "timeline": timeline,
           "story": story}


# ------------------------------------------------------------------ rendering
def find_browser():
    for cand in [os.environ.get("CHROME"), "google-chrome", "chromium", "chromium-browser", "msedge",
                 r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                 r"C:\Program Files\Google\Chrome\Application\chrome.exe"]:
        if cand and (shutil.which(cand) or Path(cand).exists()):
            return shutil.which(cand) or cand
    return None


def to_png(svg_path, browser):
    png = svg_path.resolve().with_suffix(".png")
    args = [browser, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=2",
            f"--window-size={W},{H}", f"--screenshot={png}", svg_path.resolve().as_uri()]
    if sys.platform.startswith("linux"):
        args.insert(1, "--no-sandbox")
    subprocess.run(args, check=True, capture_output=True, timeout=120)
    return png


def render(spec_path, browser):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    fn = LAYOUTS.get(spec.get("layout"), checklist)
    svg = fn(spec)
    out = Path(spec_path).with_name("image.svg")
    svg.save(out.name, out.parent)
    if browser:
        png = to_png(out, browser)
        if not png.exists():
            raise RuntimeError(f"browser wrote no PNG for {out}")
        print("rendered", png)
    else:
        print("wrote", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("specs", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--svg-only", action="store_true")
    ap.add_argument("--changed-since", metavar="GIT_REF", help="also re-render image.json files changed since this commit")
    a = ap.parse_args()
    changed = set()
    if a.changed_since:
        out = subprocess.run(["git", "diff", "--name-only", a.changed_since, "HEAD", "--", "*image.json"],
                             capture_output=True, text=True, cwd=ROOT.parent).stdout
        changed = {(ROOT.parent / line).resolve() for line in out.split()}
    specs = [Path(p) for p in a.specs] or [
        p for p in sorted((ROOT / "daily").glob("*/*/image.json"))
        if a.all or not p.with_name("image.png").exists() or p.resolve() in changed]
    browser = None if a.svg_only else find_browser()
    if not a.svg_only and not browser:
        sys.exit("No Chrome/Edge found. Set CHROME=/path/to/browser or use --svg-only.")
    failed = 0
    for p in specs:
        try:
            render(p, browser)
        except Exception as e:  # keep going: one bad spec must not block the other 4 images
            failed += 1
            print(f"FAILED {p}: {e}", file=sys.stderr)
    print(f"{len(specs) - failed}/{len(specs)} images done")
    sys.exit(1 if failed and failed == len(specs) else 0)


if __name__ == "__main__":
    main()
