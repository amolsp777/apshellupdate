"""Dark tech style primitives (copied from LinkedIn_/images/modern_posts.py; keep in sync).

Navy background, cyan accent, clean cards, line icons. Canvas 1080x1350 (rendered at 2x).
"""
from pathlib import Path

W, H = 1080, 1350
SANS = "'Segoe UI Variable Display','Segoe UI',Inter,'DejaVu Sans',Arial,sans-serif"
MONO = "'Cascadia Code','Cascadia Mono',Consolas,'DejaVu Sans Mono',monospace"

BG, TEXT, MUTED = "#0b1020", "#e6edf7", "#8b9bb4"
CARD, CARD_STROKE, NODE, CODE_BG = "#121a2e", "#24304d", "#0e1527", "#0a0f1c"
CYAN, INDIGO, ORANGE, PURPLE = "#22d3ee", "#818cf8", "#fb923c", "#a78bfa"
GREEN, RED, AMBER, TEAL = "#22c55e", "#f43f5e", "#fbbf24", "#34d399"
PILLARS = {"INFRASEC": CYAN, "DATA SECURITY": TEAL, "DEVOPS": PURPLE}

ICONS = {
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 0 20a15 15 0 0 1 0-20"/>',
    "wall": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M2 9.3h20M2 14.6h20M8 4v5.3M16 4v5.3M12 9.3v5.3M5 14.6V20M19 14.6V20M12 14.6V20"/>',
    "box": '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
    "cloud": '<path d="M17.5 19H8a6 6 0 1 1 1.7-11.8A7 7 0 0 1 22 12.5a4.5 4.5 0 0 1-4.5 6.5z"/>',
    "lock": '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
    "server": '<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.01M7 17.5h.01"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>',
    "key": '<circle cx="7.5" cy="15.5" r="4.5"/><path d="M10.7 12.3L20 3M17 6l3 3M14.5 8.5l2 2"/>',
    "laptop": '<rect x="4" y="4" width="16" height="11" rx="1.5"/><path d="M2 19h20"/>',
    "bot": '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01M9 17h6"/>',
    "file": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
    "database": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "terminal": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M6 9l4 3-4 3M12 15h6"/>',
    "undo": '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
    "toggle": '<rect x="2" y="6" width="20" height="12" rx="6"/><circle cx="8" cy="12" r="3"/>',
    "check": '<path d="M20 6L9 17l-5-5"/>',
    "alert": '<path d="M10.3 3.9L1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/>',
    "fork": '<circle cx="6" cy="5" r="2"/><circle cx="18" cy="5" r="2"/><circle cx="12" cy="19" r="2"/><path d="M6 7v2a3 3 0 0 0 3 3h6a3 3 0 0 0 3-3V7M12 12v5"/>',
    "vault": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="12" cy="12" r="4"/><path d="M12 8v1M16 12h-1M12 16v-1M8 12h1M19 9v6"/>',
    "network": '<rect x="9" y="2" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="16" y="16" width="6" height="6" rx="1"/><path d="M12 8v4M5 16v-2h14v2"/>',
    "copy": '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M4 16V5a1 1 0 0 1 1-1h11"/>',
    "building": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
    "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 0 5 5L22 14l-8 8-2.3-2.3a4 4 0 0 0-5-5L4 12l8-8z"/>',
    "app": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M3 9h18M8 6h.01M11 6h.01"/>',
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self):
        self.o = []

    def add(self, s):
        self.o.append(s)

    def text(self, x, y, s, size=28, weight=400, color=TEXT, anchor="start", font=SANS, ls=0):
        self.add(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{color}" text-anchor="{anchor}" letter-spacing="{ls}">{esc(s)}</text>')

    def rect(self, x, y, w, h, r=24, fill=CARD, stroke=None, sw=2, shadow=False, dash=None, op=1):
        f = ' filter="url(#shadow)"' if shadow else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
                 f'fill-opacity="{op}"{st}{d}{f}/>')

    def card(self, x, y, w, h, title=None, color=CYAN, icon=None):
        self.rect(x, y, w, h, 28, CARD, CARD_STROKE, 2, shadow=True)
        if title:
            tx = x + 40
            if icon:
                self.icon(icon, x + 40, y + 28, 30, color)
                tx = x + 84
            self.text(tx, y + 52, title, 22, 800, color, ls=2)

    def line(self, x1, y1, x2, y2, color, width=4, dash=None, arrow=True):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#a{color[1:]})"' if arrow else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" '
                 f'stroke-linecap="round"{m}{d}/>')

    def path(self, d, color, width=4, dash=None, arrow=True):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#a{color[1:]})"' if arrow else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{da}{m}/>')

    def badge(self, cx, cy, kind, r=20):
        c = GREEN if kind == "ok" else RED
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{c}"/>')
        k = r / 20
        if kind == "ok":
            self.add(f'<path d="M{cx - 9 * k},{cy} L{cx - 2 * k},{cy + 7 * k} L{cx + 10 * k},{cy - 7 * k}" '
                     f'stroke="#fff" stroke-width="{4 * k}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            self.add(f'<path d="M{cx - 7 * k},{cy - 7 * k} L{cx + 7 * k},{cy + 7 * k} M{cx + 7 * k},{cy - 7 * k} '
                     f'L{cx - 7 * k},{cy + 7 * k}" stroke="#fff" stroke-width="{4 * k}" stroke-linecap="round"/>')

    def num(self, cx, cy, n, color=CYAN, r=22):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" fill-opacity="0.15" stroke="{color}" stroke-width="2"/>')
        self.text(cx, cy + 8, str(n), 22, 800, color, "middle")

    def pill(self, cx, cy, s, color, size=19, solid=True):
        w = len(s) * size * 0.56 + 36
        if solid:
            self.rect(cx - w / 2, cy - size, w, size * 1.9, size, color)
            self.text(cx, cy + size * 0.38, s, size, 700, "#ffffff", "middle")
        else:
            self.rect(cx - w / 2, cy - size, w, size * 1.9, size, color, color, 1.5, op=0.14)
            self.text(cx, cy + size * 0.38, s, size, 700, color, "middle")

    def icon(self, kind, x, y, s, color, sw=1.8):
        k = s / 24
        self.add(f'<g transform="translate({x},{y}) scale({k})" fill="none" stroke="{color}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round">{ICONS[kind]}</g>')

    def chip_icon(self, x, y, s, kind, color):
        """Icon on a soft colored square."""
        self.rect(x, y, s, s, s * 0.28, color, op=0.14)
        self.icon(kind, x + s * 0.2, y + s * 0.2, s * 0.6, color)

    def node(self, x, y, w, h, icon, label, sub=None, color=MUTED, label_color=TEXT):
        self.rect(x, y, w, h, 20, NODE, color, 2.5)
        self.icon(icon, x + w / 2 - 22, y + 22, 44, color)
        self.text(x + w / 2, y + h - (40 if sub else 24), label, 25, 700, label_color, "middle")
        if sub:
            self.text(x + w / 2, y + h - 14, sub, 18, 500, MUTED, "middle", MONO)

    def defs(self):
        cols = [TEXT, MUTED, CYAN, RED, GREEN, PURPLE, ORANGE, TEAL, INDIGO, AMBER]
        markers = "".join(
            f'<marker id="a{c[1:]}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>' for c in cols)
        self.add(f"""<defs>{markers}
<filter id="shadow" x="-10%" y="-10%" width="120%" height="130%">
  <feDropShadow dx="0" dy="10" stdDeviation="16" flood-color="#000" flood-opacity="0.45"/></filter>
<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{INDIGO}"/></linearGradient>
<linearGradient id="vbar" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{ORANGE}"/><stop offset="0.45" stop-color="{CYAN}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<radialGradient id="glow" cx="0.85" cy="0.05" r="0.7">
  <stop offset="0" stop-color="#1e3a8a" stop-opacity="0.85"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></radialGradient>
<pattern id="dots" width="28" height="28" patternUnits="userSpaceOnUse">
  <circle cx="2" cy="2" r="1.4" fill="#1c2742"/></pattern>
</defs>""")

    def save(self, name, outdir=None):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
               + "\n".join(self.o) + "\n</g>\n</svg>\n")
        (Path(outdir) / name if outdir else Path(__file__).with_name(name)).write_text(svg, encoding="utf-8")
        pass


