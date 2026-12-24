"""Build every SVG in assets/ from one set of design tokens and sprites.

Usage:  python scripts/build_assets.py          write the SVG files
        python scripts/build_assets.py --check  fail if the files are out of date

Each asset has a desktop version (900 units wide, GitHub's content width, so
one unit is about one pixel) and a mobile version (400 units wide) in
assets/mobile/. Standard library only.
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True  # keep the repository free of __pycache__

import lobster  # noqa: E402  (scripts/lobster.py)

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# ---------------------------------------------------------------- tokens
ABYSS, DEEP, CYAN, ORANGE, PEARL = "#071321", "#124357", "#56dee1", "#ff955f", "#e8f7fa"
MUTED = "#a9c9d3"     # secondary text
PANEL = "#0d2a3d"     # diagram node
LINE = "#2f6a7d"      # borders and rules
BAR_LOW, BAR_HIGH = "#1c9fb6", "#ea7238"  # chart series, checked for colour-blind separation
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

CSS = """
text{font-family:%s}
.bob{animation:bob 6s ease-in-out infinite}
.rise{animation:rise 9s linear infinite}
.sway{animation:sway 7s ease-in-out infinite;transform-box:fill-box;transform-origin:50%% 100%%}
.pulse{animation:pulse 5s ease-in-out infinite}
.ring{animation:ring 6s ease-out infinite;transform-box:fill-box;transform-origin:center}
.drift{animation:drift 26s ease-in-out infinite}
@keyframes bob{50%%{transform:translateY(-4px)}}
@keyframes rise{0%%{transform:translateY(24px);opacity:0}25%%{opacity:.8}100%%{transform:translateY(-90px);opacity:0}}
@keyframes sway{0%%,100%%{transform:skewX(-4deg)}50%%{transform:skewX(4deg)}}
@keyframes pulse{50%%{opacity:.45}}
@keyframes ring{0%%{transform:scale(.55);opacity:0}30%%{opacity:.6}100%%{transform:scale(1.15);opacity:0}}
@keyframes drift{50%%{transform:translateX(-46px)}}
.fade{animation:fade 4.8s ease-in-out infinite}
.spectre{animation:spectre 14s ease-in-out infinite}
@keyframes fade{0%%,100%%{opacity:1}55%%{opacity:.15}}
@keyframes spectre{0%%,100%%{opacity:.1}50%%{opacity:.42}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
""" % SANS

# --------------------------------------------------------------- sprites
# One character is one pixel. The lobster lives in lobster.py.
INK = {"K": "#4a1d2b", "O": ORANGE, "R": "#d95a3a", "L": "#ffc79f", "H": "#10283b",
       "B": "#7fa3b3", "C": CYAN, "E": ABYSS, "W": PEARL,
       "G": "#ffd166", "Y": "#c98f2b", "P": PEARL, "S": "#9dbcc6", "D": "#2a7185", "T": "#1c9fb6",
       "X": "#2f6f82", "M": "#a4d3d8"}

# A hooded, masked explorer: an original figure, always small and in the distance.
WANDERER = ["...XXX...", "..XXXXX..", ".XXXXXXX.", ".XXMMMMX.", ".XXMMMMX.", "..XXXXX..", ".XXXXXXX.", "XXXXXXXXX", "XXXXXXXXX",
            "XX.XXX.XX", "XX.XXX.XX", "...XXX...", "..XX.XX..", "..XX.XX..", "..XX.XX.."]
CRYSTAL = ["...P...", "..PPC..", "..PCC..", ".PPCCT.", ".PCCCT.", "PPCCCTT", ".PCCTT.", ".PCCTT.", "..CCT..", "..CTT..", "...T..."]
FISH = ["..TT..T", ".TTTTTT", "TCTTTT.", ".TTTTTT", "..TT..T"]
JELLY = ["..CCCCC..", ".CPCCCCC.", "CCPCCCCCC", "CCCCCCCCC", ".T.T.T.T.", ".T..T..T.", "..T.T.T..", "..T...T..", ".T....T.."]
TROPHY = ["..GGGGGGGG..", "GGGGGGGGGYGG", "G.GPGGGGGY.G", "G.GPGGGGGY.G", "GGGPGGGGGYGG", "..GGGGGGGY..",
          "...GGGGGY...", "....GGGY....", ".....GY.....", ".....GY.....", "...GGGGYY...", "..KKKKKKKK.."]
SCROLL = [".PPPPPPPPPP.", "PSPPPPPPPPSP", "PSPPPPPPPPSP", ".PDDDDDDPPP.", ".PPPPPPPPPP.", ".PDDDDDDDDP.",
          ".PPPPPPPPPP.", ".PDDDDDPPPP.", ".PPPPPPPOOP.", "PSPPPPPPOOSP", "PSPPPPPPPPSP", ".PPPPPPPPPP."]
CORE = ["...SSSSSS...", "..SPPPPPPS..", "..DSSSSSSD..", "..TCTTTTTD..", "..TCTTTTTD..", "..OLOOOOOR..",
        "..OLOOOOOR..", "..TCTTTTTD..", "..DTDDDDDD..", "..DTDDDDDD..", "..OLOOOOOR..", "...RRRRRR..."]

GLYPHS = {
    "0": "01110 10001 10011 10101 11001 10001 01110", "2": "01110 10001 00001 00110 01000 10000 11111",
    "6": "01110 10000 10000 11110 10001 10001 01110", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "A": "01110 10001 10001 11111 10001 10001 10001", "E": "11111 10000 10000 11110 10000 10000 11111",
    "G": "01110 10001 10000 10111 10001 10001 01110", "H": "10001 10001 10001 11111 10001 10001 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "X": "10001 10001 01010 00100 01010 10001 10001",
}


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Pixels:
    """Collects rectangles and emits one <path> per consecutive colour."""

    def __init__(self):
        self.runs = []

    def r(self, x, y, w, h, fill):
        d = f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z"
        if self.runs and self.runs[-1][0] == fill:
            self.runs[-1][1].append(d)
        else:
            self.runs.append((fill, [d]))
        return self

    def svg(self, extra=""):
        body = "".join(f'<path fill="{f}" d="{"".join(d)}"/>' for f, d in self.runs)
        return f'<g shape-rendering="crispEdges"{extra}>{body}</g>'


def sprite(rows, x, y, u):
    """Draw a character grid at scale u, merged into horizontal runs, grouped by colour."""
    by_colour = {}
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            k = i
            while k < len(row) and row[k] == row[i]:
                k += 1
            if row[i] != ".":
                by_colour.setdefault(INK[row[i]], []).append((x + i * u, y + j * u, (k - i) * u, u))
            i = k
    p = Pixels()
    for fill, rects in by_colour.items():
        for rect in rects:
            p.r(*rect, fill)
    return p.svg()


def lettering(s, x, y, u, fill=PEARL):
    p = Pixels()
    for ch in s:
        if ch == " ":  # word spaces are narrower than letters
            x += 4 * u
            continue
        for j, bits in enumerate(GLYPHS[ch].split()):
            for run_start in range(5):
                if bits[run_start] == "1" and (run_start == 0 or bits[run_start - 1] == "0"):
                    end = run_start
                    while end < 5 and bits[end] == "1":
                        end += 1
                    p.r(x + run_start * u, y + j * u, (end - run_start) * u, u, fill)
        x += 6 * u
    return p.svg()


# ----------------------------------------------------------------- scenery
def text(x, y, s, size=14, fill=PEARL, weight=400, anchor="start"):
    s = s.replace("&", "&amp;").replace("<", "&lt;")
    return f'<text x="{n(x)}" y="{n(y)}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'


def temple(cx, base, w, u, cols, pal, door=True):
    """Pedimented Atlantean temple. pal = (light, mid, dark, inner)."""
    light, mid, dark, inner = pal
    p = Pixels()
    for i in range(3):
        p.r(cx - w / 2 - (3 - i) * 2 * u, base - (i + 1) * 2 * u, w + (3 - i) * 4 * u, 2 * u, mid if i % 2 else dark)
    floor = base - 6 * u
    colh = w * .42 // u * u
    top = floor - colh
    p.r(cx - w / 2 + u, top, w - 2 * u, colh, inner)
    cw = 4 * u
    gap = (w - cw) / (cols - 1)
    for i in range(cols):
        x = cx - w / 2 + i * gap
        if door and abs(x + cw / 2 - cx) < w * .17:
            continue
        p.r(x, top, cw, colh, mid).r(x, top, u, colh, light).r(x + 3 * u, top, u, colh, dark)
        p.r(x - u, top, cw + 2 * u, 2 * u, light).r(x - u, floor - 2 * u, cw + 2 * u, 2 * u, light)
    p.r(cx - w / 2 - 2 * u, top - 5 * u, w + 4 * u, 5 * u, mid).r(cx - w / 2 - 2 * u, top - 5 * u, w + 4 * u, u, light)
    for i in range(int(w / (4 * u))):
        p.r(cx - w / 2 + (4 * i + 1) * u, top - 3 * u, 2 * u, 2 * u, dark)
    y, half = top - 5 * u, w / 2 + 2 * u
    while half > 3 * u:
        y -= 2 * u
        half -= 6 * u
        p.r(cx - half, y, 2 * half, 2 * u, mid).r(cx - half, y, 3 * u, u, light).r(cx + half - 3 * u, y, 3 * u, 2 * u, dark)
    p.r(cx - 3 * u, top - 11 * u, 6 * u, 4 * u, inner)
    # Poseidon's trident on the ridge
    p.r(cx - u / 2, y - 12 * u, u, 12 * u, light).r(cx - 4 * u, y - 9 * u, 8 * u, u, light)
    p.r(cx - 4 * u, y - 12 * u, u, 3 * u, light).r(cx + 3 * u, y - 12 * u, u, 3 * u, light)
    return p.svg()


def tower(p, cx, base, w, h, u, fill, lit=None):
    """Tiered tower with a stepped dome."""
    p.r(cx - w / 2, base - h, w, h, fill).r(cx - w / 2 - u, base - h, w + 2 * u, 2 * u, fill)
    half, y = w / 2 - 2 * u, base - h
    while half > u:
        y -= 2 * u
        p.r(cx - half, y, 2 * half, 2 * u, fill)
        half -= 2 * u
    p.r(cx - u / 2, y - 5 * u, u, 5 * u, fill)
    if lit:
        for k in range(int(h / (12 * u))):
            for s in (-1, 1):
                if (k + int(cx) + s) % 3:
                    p.r(cx + s * w / 5 - u, base - h + (6 + 10 * k) * u, 2 * u, 4 * u, lit)


def skyline(x0, x1, base, u, fill, lit=None, seed=3, hmin=40, hmax=120):
    p, x = Pixels(), x0
    while x < x1:
        seed = (seed * 1103515245 + 12345) % 2147483648
        a = (seed >> 8) % 1000 / 1000
        seed = (seed * 1103515245 + 12345) % 2147483648
        b = (seed >> 8) % 1000 / 1000
        w = (24 + 30 * a) // u * u
        tower(p, x + w / 2, base, w, (hmin + (hmax - hmin) * b) // u * u, u, fill, lit)
        x += w + (4 + 34 * b)
    return p.svg()


def seabed(w, h, y, u, fill, seed=5, amp=4):
    p, x, lvl = Pixels(), 0, 0
    while x < w:
        seed = (seed * 1103515245 + 12345) % 2147483648
        lvl = max(-amp, min(amp, lvl + (seed >> 8) % 3 - 1))
        step = (5 + (seed >> 12) % 9) * u
        p.r(x, y + lvl * u, min(step, w - x), h - y - lvl * u, fill)
        x += step
    return p.svg()


def kelp(x, base, u, height, fill, delay=0):
    p = Pixels()
    for i in range(height):
        off = [0, 0, 0, 1, 1, 1, 1, 0][i % 8] * u
        p.r(x + off, base - (i + 1) * u, 2 * u if i < height - 2 else u, u, fill)
        if i % 4 == 2 and i < height - 2:  # leaf: two steps, angled up
            s = 1 if i % 8 == 2 else -1
            p.r(x + off + (2 * u if s > 0 else -2 * u), base - (i + 1) * u, 2 * u, u, fill)
            p.r(x + off + (3 * u if s > 0 else -3 * u), base - (i + 2) * u, 2 * u, u, fill)
    return f'<g class="sway" style="animation-delay:-{delay}s">{p.svg()}</g>'


def ruin(x, base, u, height, fill, light):
    """A broken column."""
    p = Pixels()
    p.r(x - 2 * u, base - 2 * u, 9 * u, 2 * u, fill).r(x, base - height * u, 5 * u, height * u, fill)
    p.r(x, base - height * u, u, height * u, light).r(x + u, base - (height + 1) * u, 2 * u, u, fill)
    return p.svg()


def bubbles(points, u=4):
    out = []
    for i, (x, y) in enumerate(points):
        p = Pixels().r(x, y, u, u, "#9beef0").r(x + 2 * u, y - 3 * u, u / 2, u / 2, "#9beef0")
        out.append(f'<g class="rise" opacity=".7" style="animation-delay:-{i * 2.3:.1f}s">{p.svg()}</g>')
    return "".join(out)


def rings(cx, cy, radii, width=1.5):
    """Sonar rings: the lobster is always listening."""
    return "".join(f'<circle class="ring" style="animation-delay:-{i * 2}s" cx="{cx}" cy="{cy}" r="{r}" fill="none" '
                   f'stroke="{CYAN}" stroke-width="{width}" opacity="{.5 - i * .12:.2f}"/>' for i, r in enumerate(radii))


def aqueduct(x, base, spans, height, u, fill, broken=()):
    """A run of arches; the spans listed in broken have fallen."""
    p, span = Pixels(), 16 * u
    for i in range(spans + 1):
        if i - 1 in broken and i in broken:
            continue
        p.r(x + i * span, base - height, 4 * u, height, fill)
    for i in range(spans):
        if i in broken:
            p.r(x + i * span + 4 * u, base - height, 3 * u, 3 * u, fill)
            continue
        p.r(x + i * span, base - height, span + 4 * u, 4 * u, fill)
        for k in range(3):  # stepped arch shoulders
            p.r(x + i * span + 4 * u, base - height + (4 + k) * u, (3 - k) * u, u, fill)
            p.r(x + (i + 1) * span - (3 - k) * u, base - height + (4 + k) * u, (3 - k) * u, u, fill)
    return p.svg()


def snow(w, y0, y1, count, seed=2):
    """Marine snow: fine particles sinking from the surface."""
    p = Pixels()
    for _ in range(count):
        seed = (seed * 1103515245 + 12345) % 2147483648
        x = (seed >> 8) % w
        seed = (seed * 1103515245 + 12345) % 2147483648
        p.r(x, y0 + (seed >> 8) % (y1 - y0), 2, 2, "#9beef0")
    return f'<g opacity=".3">{moving("drift", p.svg())}</g>'


# Beacon 206 decodes its signal for about two seconds in every sixteen. With animation
# off the crystal simply stays lit. Used by the header only.
DECODE_CSS = """
.decode{animation:decode 16s linear -9s infinite}
.yield{animation:yield 16s linear -9s infinite}
@keyframes decode{0%,79%{opacity:0}82%{opacity:.7}83%{opacity:.45}84.5%,90%{opacity:.95}93%,100%{opacity:0}}
@keyframes yield{0%,78%{opacity:1}82%,90%{opacity:.12}94%,100%{opacity:1}}
"""


def hidden_signal(cx, bottom, u):
    """A fan's nod to Alan Walker: an A and a W woven together, redrawn here in pixels."""
    def stroke(pts, colour):
        return lobster.Part().limb([(x, y, 1.3) for x, y in pts], (colour,) * 4)

    def near(part):
        return {(i + a, j + b) for i, j in part for a in (-1, 0, 1) for b in (-1, 0, 1)}
    w = stroke([(1.5, 1), (8, 25), (13.5, 14), (20, 25), (25, 5)], CYAN)
    a = stroke([(3, 23), (13.5, 3), (26.5, 27)], PEARL)
    over_a, over_w = near(a), near(w)
    mark = lobster.Part({c: v for c, v in w.items() if c[0] >= 14 or c not in over_a})   # A passes in front on the left
    mark.update({c: v for c, v in a.items() if c[0] < 14 or c not in over_w})            # W passes in front on the right
    top = bottom - 29 * u
    beam = f'<path fill="{CYAN}" opacity=".16" d="M{n(cx - 2 * u)} {n(bottom + 3 * u)}h{4 * u}L{n(cx + 14 * u)} {n(top)}H{n(cx - 14 * u)}Z"/>'
    return f'<g class="decode" opacity="0">{beam}{lobster.draw([("still", [mark])], cx - 14 * u, top, u)}</g>'


def beacon(cx, base, u):
    """The signal's source: a floating crystal over a small plinth."""
    p = Pixels().r(cx - 5 * u, base - 2 * u, 10 * u, 2 * u, "#4f9fae").r(cx - 3.5 * u, base - 5 * u, 7 * u, 3 * u, "#2c7488")
    y = base - 19 * u
    glow = f'<ellipse class="pulse" cx="{cx}" cy="{n(y + 5 * u)}" rx="{13 * u}" ry="{17 * u}" fill="url(#glow)"/>'
    return (f'<g class="yield">{glow}</g>' + p.svg() + rings(cx, y + 5 * u, [11 * u, 17 * u, 24 * u])
            + f'<g class="yield">{moving("bob", sprite(CRYSTAL, cx - 3.5 * u, y, u), 1)}</g>' + hidden_signal(cx, base - 5 * u - 6, 2))


def transmission(x0, x1, y, u):
    """A waveform that leaves the temple at x1 and is lost on the way to x0."""
    heights, out, step = [1, 3, 6, 2, 8, 4, 10, 3, 7, 5, 9, 2, 6, 4], [], 3 * u
    count = int((x1 - x0) / step)
    for i in range(count):
        near = i / (count - 1)  # 0 where it fades out, 1 at the source
        tall = max(1, round(heights[i % len(heights)] * (.25 + .75 * near))) * u
        bar = Pixels().r(x0 + i * step, y - tall / 2, u, tall, "#c8fff6").svg()
        out.append(f'<g opacity="{.08 + .72 * near ** 1.4:.2f}"><g class="fade" style="animation-delay:-{(4.8 * near):.1f}s">{bar}</g></g>')
    return "".join(out)


def inscription(cx, y, u):
    """BEACON 206, cut into a fallen slab."""
    w = 58 * u + 14
    slab = Pixels().r(cx - w / 2, y, w, 7 * u + 10, "#174658").r(cx - w / 2, y, w, 2, "#2c7488")
    return slab.svg() + lettering("BEACON 206", cx - 29 * u + u / 2, y + 6, u, "#5fb0bd")


def guide_light(x, base, u, lit):
    """A small path marker. lit runs from 0 (gone out) to 1."""
    post = Pixels().r(x, base - 5 * u, u, 5 * u, "#2c7488").r(x - u, base - u, 3 * u, u, "#2c7488").r(x - u, base - 8 * u, 3 * u, 3 * u, "#1b5165").svg()
    lamp = Pixels().r(x - u, base - 8 * u, 3 * u, 3 * u, "#c8fff6").svg()
    halo = f'<circle cx="{n(x + u / 2)}" cy="{n(base - 6.5 * u)}" r="{n(8 + 18 * lit)}" fill="url(#glow)"/>'
    return post + f'<g opacity="{lit}"><g class="pulse" style="animation-delay:-{lit * 3:.1f}s">{halo}{lamp}</g></g>'


def rays(points):
    return "".join(f'<path class="pulse" style="animation-delay:-{i * 1.7:.1f}s" fill="url(#ray)" d="{d}"/>' for i, d in enumerate(points))


def moving(cls, inner, delay=0):
    return f'<g class="{cls}" style="animation-delay:-{delay}s">{inner}</g>'


def document(w, h, title, desc, body, top="#1a6076", bottom=ABYSS):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<!-- Generated by scripts/build_assets.py; edit that file instead. -->
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>{lobster.CSS if 'class="fb"' in body else ""}{DECODE_CSS if 'class="decode"' in body else ""}{CSS}</style>
<defs>
<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".5" stop-color="{DEEP if top == '#1a6076' else '#0a1f30'}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9fbf5" stop-opacity=".3"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#c8fff6" stop-opacity=".95"/><stop offset=".35" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<clipPath id="frame"><rect width="{w}" height="{h}" rx="10"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="{w}" height="{h}" fill="url(#sea)"/>
{body}
</g>
</svg>
"""


def flat(w, h, title, desc, body):
    """Quiet background for maps, diagrams and charts."""
    return document(w, h, title, desc, body, top="#0c2436", bottom="#091a2a")


NEAR = ("#4f9fae", "#2c7488", "#1b5165", "#0b2b3d")
FAR = "#1d5a6e"
FARTHER = "#19536a"


# ------------------------------------------------------------------ assets
def header(mobile):
    """Scene one: the lobster reaches the ruins and picks up a signal."""
    title = "Tran Manh Hung, Computer Science student heading into AI Engineering"
    desc = ("Pixel-art banner. An orange lobster wearing headphones swims up to an Atlantean temple, one claw reaching toward "
            "a glowing beacon in the doorway. Its signal fades as it crosses the water, and a hooded figure watches from the far ruins. "
            "UIT, VNU-HCM. Interests: agentic AI, machine learning, NLP.")
    if mobile:
        w, h, cx, base, tw, lx, ly, lu = 400, 430, 292, 392, 204, 12, 268, 2
        sky = (f'<g opacity=".6">{skyline(-10, 240, 392, 3, FARTHER, seed=8, hmin=30, hmax=90)}</g>'
               + aqueduct(-20, 394, 4, 74, 3, "#1b566b", broken=(2,)) + skyline(196, 410, 392, 3, FAR, "#3aa3b1", seed=4, hmin=60, hmax=130))
        words = (lettering("TRAN MANH HUNG", 34, 34, 4) + text(34, 92, "Computer Science student at UIT, VNU-HCM", 16)
                 + text(34, 116, "Heading into AI Engineering", 16, weight=600)
                 + interests(34, 142, 15))
        light = rays(["M250 0h50L230 430H110Z", "M340 0h30L390 430H320Z"])
        signal = transmission(60, 270, 206, 3)
        extras = snow(w, 170, 380, 16) + bubbles([(60, 350), (206, 330), (30, 300)], 3)
        plants = kelp(14, 424, 4, 12, "#23736f", 2) + kelp(376, 422, 4, 19, "#2c8f86", 3)
        watcher = sprite(WANDERER, 22, 288, 2)  # standing on the aqueduct
        slab = inscription(292, 404, 1.5)
    else:
        w, h, cx, base, tw, lx, ly, lu = 900, 330, 754, 294, 236, 412, 122, 3
        sky = (f'<g opacity=".55">{skyline(-20, 560, 300, 4, FARTHER, seed=21, hmin=20, hmax=70)}</g>'
               + aqueduct(196, 300, 7, 72, 3, "#174d62", broken=(2, 3)) + skyline(560, 930, 300, 3, FAR, "#3aa3b1", seed=4, hmin=60, hmax=170))
        words = (lettering("TRAN MANH HUNG", 40, 62, 5) + text(40, 134, "Computer Science student at UIT, VNU-HCM", 19)
                 + text(40, 162, "Heading into AI Engineering", 19, weight=600)
                 + interests(40, 200, 16))
        light = rays(["M600 0h80L640 330H440Z", "M740 0h50L830 330H690Z", "M860 0h26L900 160V330H880Z"])
        signal = transmission(470, 736, 64, 3)
        extras = (snow(w, 40, 290, 34) + moving("drift", sprite(FISH, 604, 104, 2) + sprite(FISH, 626, 116, 2))
                  + bubbles([(690, 268), (846, 240), (440, 236), (560, 292)]))
        plants = (kelp(20, 322, 4, 13, "#1f6a6b") + kelp(42, 326, 4, 9, "#1b5a60", 2) + kelp(880, 322, 4, 20, "#2c8f86", 3)
                  + kelp(604, 326, 4, 9, "#23736f", 1) + kelp(400, 326, 4, 8, "#1b5a60", 4))
        watcher = ruin(330, 306, 3, 14, NEAR[2], NEAR[1]) + sprite(WANDERER, 328, 231, 2)
        slab = inscription(754, 302, 1.5)
    body = (light + sky + temple(cx, base, tw, 3, 8, NEAR) + signal + beacon(cx, base - 18, 3 if not mobile else 2.5)
            + seabed(w, h, base, 4, "#0c2c3d", amp=1) + f'<g opacity=".8">{watcher}</g>' + extras
            + moving("bob", lobster.draw(lobster.exploring(), lx, ly, lu)) + seabed(w, h, h - 10, 4, ABYSS, seed=11, amp=1) + slab + plants + words)
    return document(w, h, title, desc, body)


def interests(x, y, size):
    out, widths = [], {"Agentic AI": 5.0, "Machine learning": 7.7, "NLP": 2.2}
    for label, em in widths.items():
        out.append(Pixels().r(x, y - 9, 8, 8, ORANGE).svg() + text(x + 15, y, label, size, MUTED))
        x += 15 + em * size + 14
    return "".join(out)


def closing(mobile):
    """Scene two: the lobster follows the signal to a gate nobody has opened."""
    title = "The Last Explorer"
    desc = ("Pixel-art closing scene. The same lobster, seen from behind, swims along a line of small guide lights toward a tall glowing gate. "
            "The lights behind it have gone out, and a faint hooded silhouette stands in the glow. Still wandering. Still listening.")
    if mobile:
        w, h, cx, base, lx, ly, gu = 400, 400, 262, 356, 40, 232, 3
        words = lettering("THE LAST EXPLORER", 54, 32, 3) + text(200, 80, "Still wandering. Still listening.", 16, MUTED, anchor="middle")
        sky = (f'<g opacity=".7">{aqueduct(-30, base, 4, 84, 3, "#113a4e", broken=(1,))}</g>'
               + skyline(150, 410, base, 3, "#123f54", "#2c8797", seed=15, hmin=50, hmax=130))
        plants = kelp(12, 392, 4, 15, "#1f6a6b") + kelp(374, 392, 4, 20, "#1f6a6b", 3)
        extras = snow(w, 110, 340, 18, 7) + bubbles([(36, 300), (178, 330)], 3)
        lights = [(16, 392, 3, 0), (106, 388, 3, .3), (146, 382, 2, .65), (186, 374, 2, 1)]
        path = "M212 356h100L250 400H20Z"
    else:
        w, h, cx, base, lx, ly, gu = 900, 300, 700, 262, 486, 122, 3
        words = lettering("THE LAST EXPLORER", 40, 60, 4) + text(40, 118, "Still wandering. Still listening.", 19, MUTED)
        sky = (f'<g opacity=".6">{skyline(-20, 520, base + 4, 4, "#103a4e", seed=9, hmin=16, hmax=60)}</g>'
               + aqueduct(330, base, 5, 78, 3, "#113c50", broken=(1, 2)) + skyline(560, 930, base, 3, "#123f54", "#2c8797", seed=15, hmin=50, hmax=150))
        plants = (kelp(24, 292, 4, 12, "#1f6a6b") + kelp(46, 294, 4, 8, "#1a5559", 2) + kelp(866, 292, 4, 21, "#1f6a6b", 3)
                  + kelp(886, 294, 4, 13, "#1a5559", 1))
        extras = (snow(w, 30, 250, 34, 7) + moving("bob", sprite(JELLY, 836, 52, 3), 1) + bubbles([(500, 240), (640, 230), (350, 250)]))
        lights = [(150, 290, 4, 0), (270, 287, 4, .12), (372, 284, 3, .3), (456, 280, 3, .55), (566, 276, 2, .8), (612, 271, 2, 1)]
        path = "M642 262h116L640 300H250Z"
    # the gate: stepped arch, open to the light
    g = Pixels()
    for half, top in [(84, 150), (76, 166), (64, 178), (48, 186), (28, 190)]:
        g.r(cx - half, base - top, 2 * half, top, "#2c7488")
    for half, top in [(60, 134), (54, 146), (44, 156), (30, 162), (14, 166)]:
        g.r(cx - half, base - top, 2 * half, top, "#0f4a5c")
    for s in (-1, 1):
        x = cx + s * 72 - 12
        g.r(x, base - 130, 24, 130, "#2c7488").r(x, base - 130, 4, 130, "#4f9fae").r(x + 20, base - 130, 4, 130, "#1b5165")
        g.r(x - 4, base - 138, 32, 8, "#4f9fae").r(x - 4, base - 8, 32, 8, "#4f9fae")
    ghost = Pixels()
    for j, row in enumerate(WANDERER):  # one flat shape, so it reads as light rather than a character
        ghost.r(cx - 4.5 * gu + (len(row) - len(row.lstrip("."))) * gu, base - (15 - j) * gu, len(row.strip(".")) * gu, gu, PEARL)
    body = (sky + g.svg() + f'<ellipse class="pulse" cx="{cx}" cy="{base - 66}" rx="78" ry="110" fill="url(#glow)"/>'
            + f'<g class="spectre" opacity=".28">{ghost.svg()}</g>'
            + seabed(w, h, base, 4, "#0b2636", amp=1) + f'<path d="{path}" fill="{CYAN}" opacity=".14"/>'
            + ruin(cx + 112, base + 14, 4, 6, "#1b5165", "#2c7488") + "".join(guide_light(*spot) for spot in lights) + extras
            + moving("bob", lobster.draw(lobster.departing(), lx, ly, 2))
            + seabed(w, h, h - 10, 4, ABYSS, seed=11, amp=1) + plants + words)
    return document(w, h, title, desc, body, top="#0b2a3d")


# ------------------------------------------------------------------ diagrams
def contours(w, h):
    """Faint bathymetric contour lines."""
    out = []
    for i in range(5):
        k = 40 + i * 34
        out.append(f'<ellipse cx="{w * .5:.0f}" cy="{h * .5:.0f}" rx="{w * .22 + k * w / 500:.0f}" ry="{h * .14 + k * h / 420:.0f}"/>')
    return f'<g fill="none" stroke="{CYAN}" stroke-opacity=".07">{"".join(out)}</g>'


def node(x, y, w, h, title, lines=(), mark=False, size=15, sub=13, strong=False):
    out = [f'<g data-box=""><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{"#134357" if strong else PANEL}" '
           f'stroke="{ORANGE if mark else LINE}" stroke-width="{1.5 if mark else 1}"/>']
    total = size + len(lines) * (sub + 5)
    ty = y + (h - total) / 2 + size * .85
    out.append(text(x + w / 2, ty, title, size, weight=600, anchor="middle"))
    for i, ln in enumerate(lines):
        out.append(text(x + w / 2, ty + (i + 1) * (sub + 5), ln, sub, MUTED, anchor="middle"))
    return "".join(out) + "</g>"


def edge(*pts, dashed=False, both=False):
    """Polyline ending in an arrowhead. Points are (x, y)."""
    def head(a, b):
        dx, dy = (b[0] > a[0]) - (b[0] < a[0]), (b[1] > a[1]) - (b[1] < a[1])
        bx, by = b[0] - dx * 7, b[1] - dy * 7
        return f'<path fill="{CYAN}" d="M{b[0]} {b[1]}L{bx - dy * 4} {by - dx * 4}L{bx + dy * 4} {by + dx * 4}Z"/>'
    d = "M" + "L".join(f"{x} {y}" for x, y in pts)
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    out = f'<path d="{d}" fill="none" stroke="{CYAN}" stroke-width="1.5" stroke-opacity=".8"{dash}/>' + head(pts[-2], pts[-1])
    return out + (head(pts[1], pts[0]) if both else "")


def key(x, y, label):
    return f'<rect x="{x}" y="{y - 11}" width="14" height="12" rx="3" fill="{PANEL}" stroke="{ORANGE}" stroke-width="1.5"/>' + text(x + 22, y, label, 13, MUTED)


def engineering_map(mobile):
    title = "Engineering and research map"
    desc = ("AI Engineering sits at the centre. Software and backend engineering is the foundation underneath. "
            "AI and ML engineering supplies the models, agentic systems put them to work, and AI research tests the claims from above. "
            "Each area names the project where it was practised.")
    areas = {
        "research": ("AI research", ["Controlled experiments, NLP,", "automated program repair"], "Gemma-Loop"),
        "ml": ("AI/ML engineering", ["Training, inference,", "evaluation"], "Tabular robustness"),
        "agents": ("Agentic systems", ["LLM orchestration,", "tool use, RAG"], "MusicTrack"),
        "base": ("Software and backend engineering", ["APIs, data pipelines, testing, deployment"], "BREATHE, MusicTrack"),
    }

    def area(k, x, y, w, h):
        t, lines, proof = areas[k]
        cx = x + w / 2
        out = [f'<g data-box=""><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PANEL}" stroke="{LINE}"/>',
               text(cx, y + 27, t, 16, weight=600, anchor="middle")]
        for i, ln in enumerate(lines):
            out.append(text(cx, y + 48 + i * 18, ln, 14, MUTED, anchor="middle"))
        out.append(text(cx, y + 53 + len(lines) * 18, proof, 14, ORANGE, 600, "middle"))
        return "".join(out) + "</g>"

    def centre(cx, y):
        return (rings(cx, y + 50, [58, 78, 100]) + lobster.draw(lobster.portrait(), cx - 54, y + 4, 2)
                + text(cx, y + 125, "AI Engineering", 20, weight=700, anchor="middle")
                + text(cx, y + 144, "where I am heading", 14, MUTED, anchor="middle"))

    def lab(x, y, s, a="middle"):
        return text(x, y, s, 14, PEARL, anchor=a)

    if mobile:
        w, h = 400, 640
        body = (contours(w, h) + area("research", 70, 20, 260, 100) + edge((200, 120), (200, 158)) + lab(212, 144, "tests the claims", "start")
                + centre(200, 172)
                + edge((104, 384), (104, 336)) + lab(94, 364, "gives models", "end")
                + edge((296, 384), (296, 336)) + lab(306, 364, "puts to work", "start")
                + area("ml", 16, 384, 176, 100) + area("agents", 208, 384, 176, 100)
                + edge((104, 534), (104, 484)) + edge((296, 534), (296, 484)) + lab(200, 514, "runs and ships it")
                + area("base", 16, 534, 368, 86))
    else:
        w, h = 900, 440
        body = (contours(w, h) + area("research", 310, 20, 280, 100) + edge((450, 120), (450, 143)) + lab(464, 138, "tests the claims", "start")
                + centre(450, 160)
                + area("ml", 40, 172, 220, 100) + area("agents", 640, 172, 220, 100)
                + edge((260, 222), (338, 222)) + lab(299, 212, "supplies") + lab(299, 244, "models")
                + edge((640, 222), (562, 222)) + lab(601, 212, "puts them") + lab(601, 244, "to work")
                + edge((450, 340), (450, 310)) + lab(464, 330, "runs and ships it", "start")
                + area("base", 40, 340, 820, 80))
    return flat(w, h, title, desc, body)


def achievements(mobile):
    title = "Selected achievements"
    desc = ("Three finds. First Prize, SEAPP 2026, Web/App Track, awarded to the BREATHE team. SEAPP 2026 was organized by the "
            "Faculty of Software Engineering, University of Information Technology (UIT), VNU-HCM. "
            "Gemma-Loop, a study by five authors covering 3,300 program-repair runs with a citable DOI. "
            "A tabular machine learning robustness study across five datasets, including one where the method failed.")
    finds = [(TROPHY, "First Prize", ["SEAPP 2026, Web/App Track", "Faculty of Software Engineering, UIT", "BREATHE team"]),
             (SCROLL, "3,300 repair runs", ["Gemma-Loop, five authors", "Kaggle write-up with a DOI"]),
             (CORE, "5 datasets tested", ["Tabular ML robustness study", "Failure case reported too"])]
    out = []
    if mobile:
        w, h = 400, 350
        for i, (art, head, lines) in enumerate(finds):
            y = 24 + i * 102 + (20 if i else 0)  # the first entry has a third line
            out += [sprite(art, 28, y + 8, 5), text(112, y + 24, head, 21, weight=700)]
            out += [text(112, y + 47 + j * 20, ln, 15, MUTED) for j, ln in enumerate(lines)]
            if i:
                out.append(f'<path d="M28 {y - 9}H372" stroke="{LINE}" stroke-opacity=".6"/>')
    else:
        w, h = 900, 144
        for i, (art, head, lines) in enumerate(finds):
            x = (28, 350, 626)[i]
            out += [sprite(art, x, 38, 4.5), text(x + 68, 54, head, 20, weight=700)]
            out += [text(x + 68, 77 + j * 19, ln, 14, MUTED) for j, ln in enumerate(lines)]
            if i:
                out.append(f'<path d="M{x - 14} 32V112" stroke="{LINE}" stroke-opacity=".6"/>')
    return flat(w, h, title, desc, "".join(out))


def breathe(mobile):
    title = "BREATHE architecture"
    desc = ("NASA GEOS-CF v2 files are fetched by a GitHub Actions job every 12 hours into an Azure Files catalog and Neon PostgreSQL. "
            "FastAPI services read both and serve a Next.js client with a map and raster decoder, which drives the Web Audio sonification engine. "
            "Orange outlines mark the parts Tran Manh Hung worked on; the rest is teammates' work.")
    N = {"nasa": ("NASA GEOS-CF v2", ["Hourly NetCDF-4 grids"], False), "sync": ("Catalog sync", ["GitHub Actions, 12-hourly"], True),
         "files": ("Azure Files", ["48-hour grid catalog"], False), "db": ("Neon PostgreSQL", ["Observations"], False),
         "api": ("FastAPI services", ["Region statistics, time series,", "quantized raster endpoint"], True),
         "web": ("Next.js client", ["API proxy, raster", "decoding, map"], True),
         "audio": ("Sonification", ["Web Audio,", "AudioWorklet"], False)}

    def b(k, x, y, w, h):
        return node(x, y, w, h, *N[k])
    if mobile:
        w, h = 400, 560
        body = (b("nasa", 80, 20, 240, 62) + edge((200, 82), (200, 106)) + b("sync", 80, 106, 240, 62)
                + edge((110, 168), (110, 194)) + edge((290, 168), (290, 194)) + b("files", 20, 194, 172, 62) + b("db", 208, 194, 172, 62)
                + edge((110, 256), (110, 282)) + edge((290, 256), (290, 282)) + b("api", 60, 282, 280, 80)
                + edge((106, 362), (106, 388)) + b("web", 20, 388, 172, 86)
                + edge((192, 431), (208, 431)) + b("audio", 208, 388, 172, 86)
                + key(60, 508, "Parts I worked on") + text(60, 534, "Hosted on Azure Container Apps", 13, MUTED))
    else:
        w, h = 900, 300
        body = (b("nasa", 28, 28, 190, 74) + edge((218, 65), (246, 65)) + b("sync", 246, 28, 190, 74)
                + edge((436, 65), (464, 65)) + b("files", 464, 28, 190, 74) + b("db", 682, 28, 190, 74)
                + edge((341, 28), (341, 14), (777, 14), (777, 28))
                + edge((559, 102), (559, 146)) + edge((777, 102), (777, 146)) + b("api", 464, 146, 408, 90)
                + edge((464, 191), (436, 191)) + b("web", 246, 146, 190, 90) + edge((246, 191), (218, 191)) + b("audio", 28, 146, 190, 90)
                + key(28, 274, "Parts I worked on") + text(872, 274, "Hosted on Azure Container Apps", 13, MUTED, anchor="end"))
    return flat(w, h, title, desc, body)


def musictrack(mobile):
    title = "MusicTrack architecture"
    desc = ("Three flows. Listening data: Spotify Web API to a Django REST backend, then analytics and audio signal processing, then a React dashboard. "
            "Music assistant: a question goes through an intent router to tools that query the listener's data, then an LLM writes the answer. "
            "Codebase RAG: syntax-aware code chunks are indexed in ChromaDB and BM25, fused and reranked, then citations are checked.")
    lanes = [("Listening data", [("Spotify Web API", ["OAuth, play history"]), ("Django + DRF", ["Sync, deduplication"]),
                                 ("Analytics and DSP", ["ORM queries, librosa"]), ("React dashboard", ["Charts, share cards"])]),
             ("Music assistant", [("Question", ["Auto, music or help"]), ("Intent router", ["Picks a domain"]),
                                  ("Data tools", ["Query play history"]), ("LLM answer", ["Fallback if it fails"])]),
             ("Codebase RAG", [("AST chunks", ["Backend code, README"]), ("Two indexes", ["ChromaDB and BM25"]),
                               ("Fuse and rerank", ["Reciprocal rank fusion"]), ("Citation check", ["Validates sources"])])]
    out = []
    if mobile:
        w, h = 400, 640
        for i, (name, nodes) in enumerate(lanes):
            y = 34 + i * 204
            out.append(text(20, y, name, 16, ORANGE, 600))
            pos = [(20, y + 14), (208, y + 14), (208, y + 98), (20, y + 98)]
            out += [node(x, yy, 172, 60, *nd) for (x, yy), nd in zip(pos, nodes)]
            out += [edge((192, y + 44), (208, y + 44)), edge((294, y + 74), (294, y + 98)), edge((208, y + 128), (192, y + 128))]
    else:
        w, h = 900, 350
        for i, (name, nodes) in enumerate(lanes):
            y = 32 + i * 108
            out.append(text(28, y, name, 15, ORANGE, 600))
            for j, nd in enumerate(nodes):
                x = 28 + j * 218
                out.append(node(x, y + 12, 190, 60, *nd))
                if j:
                    out.append(edge((x - 28, y + 42), (x, y + 42)))
    return flat(w, h, title, desc, "".join(out))


def gemma_loop(mobile):
    title = "Gemma-Loop repair loop"
    desc = ("A buggy function and its tests go to Gemma 4 12B, which writes a short diagnosis and a patch in one call. "
            "The patch passes a Flake8 pre-check and then pytest. If both pass, the task is solved. "
            "If either fails, the last ten lines of output return as feedback, a reflection call stores up to two lessons, "
            "and the model tries again, for at most three attempts.")
    N = {"task": ("Buggy function", ["and its tests"]), "model": ("Gemma 4 12B", ["Diagnosis and patch", "in one call"]),
         "lint": ("Flake8", ["Pre-check"]), "test": ("pytest", ["Run the tests"]), "done": ("Solved", ["Stop early"]),
         "feed": ("Compact feedback", ["Last 10 lines of output"]), "mem": ("Reflection buffer", ["Up to 2 short lessons"])}

    def b(k, x, y, w, h, **kw):
        return node(x, y, w, h, *N[k], **kw)
    if mobile:
        w, h = 400, 560
        body = (b("task", 20, 20, 190, 62) + edge((115, 82), (115, 114)) + b("model", 20, 114, 190, 84, strong=True)
                + edge((115, 198), (115, 230)) + b("lint", 20, 230, 190, 62) + edge((115, 292), (115, 324)) + text(127, 313, "pass", 13)
                + b("test", 20, 324, 190, 62) + edge((115, 386), (115, 418)) + text(127, 407, "pass", 13) + b("done", 20, 418, 190, 62)
                + edge((210, 261), (240, 261), (240, 318), (268, 318), dashed=True) + edge((210, 355), (240, 355), (240, 318), (268, 318), dashed=True)
                + text(218, 252, "fail", 13) + text(218, 374, "fail", 13)
                + node(268, 276, 116, 84, "Feedback", ["Last 10 lines", "of output"])
                + edge((326, 276), (326, 230), dashed=True) + node(268, 146, 116, 84, "Reflection", ["Up to 2 short", "lessons"])
                + edge((326, 146), (326, 128), (210, 128), dashed=True)
                + text(20, 514, "At most three patch attempts per task.", 13, MUTED)
                + text(20, 535, "Dashed: what happens after a failure.", 13, MUTED))
    else:
        w, h = 900, 270
        body = (b("task", 28, 34, 150, 76) + edge((178, 72), (202, 72)) + b("model", 202, 34, 170, 76, strong=True)
                + edge((372, 72), (420, 72)) + b("lint", 420, 34, 130, 76) + edge((550, 72), (598, 72)) + text(573, 62, "pass", 13, anchor="middle")
                + b("test", 598, 34, 130, 76) + edge((728, 72), (776, 72)) + text(751, 62, "pass", 13, anchor="middle") + b("done", 776, 34, 96, 76)
                + edge((485, 110), (485, 158), dashed=True) + text(494, 134, "fail", 13)
                + edge((663, 110), (663, 189), (620, 189), dashed=True) + text(672, 134, "fail", 13)
                + b("feed", 420, 158, 200, 62) + edge((420, 189), (386, 189), dashed=True) + b("mem", 188, 158, 198, 62)
                + edge((287, 158), (287, 110), dashed=True)
                + text(28, 250, "At most three patch attempts per task. Dashed lines: what happens after a failure.", 13, MUTED))
    return flat(w, h, title, desc, body)


RESULTS = [("B1", "One shot", 46.4, 48.2), ("B2", "Raw feedback", 63.9, 67.5), ("B3", "Lint, short feedback", 62.0, 66.9),
           ("B4", "Fused diagnosis", 63.9, 74.1), ("B5", "With reflection", 66.9, 75.9)]


def results(mobile):
    title = "Gemma-Loop repair rates on MBPP+Fix Hard"
    desc = ("Tasks solved out of 166, at 512 and 1,024 patch tokens. " +
            " ".join(f"{b} {name}: {lo}% and {hi}%." for b, name, lo, hi in RESULTS))
    w, x0, y0, step, scale = (400, 20, 124, 62, 3.0) if mobile else (900, 236, 92, 44, 5.8)
    h = y0 + step * 5 + (34 if mobile else 26)
    ky = 78 if mobile else 60
    out = [text(20 if mobile else 28, 34, "Tasks solved, MBPP+Fix Hard (n = 166)", 17, weight=600)]
    kx = 20 if mobile else 236
    for i, (c, lab) in enumerate([(BAR_LOW, "512 patch tokens"), (BAR_HIGH, "1,024 patch tokens")]):
        out.append(f'<rect x="{kx + i * 160}" y="{ky - 11}" width="12" height="12" rx="2" fill="{c}"/>' + text(kx + 19 + i * 160, ky, lab, 14, MUTED))
    if not mobile:  # on mobile the row labels sit above the bars, where an axis would cross them
        out.append(f'<path d="M{x0} {y0 - 8}V{y0 + step * 5 - 6}" stroke="{LINE}"/>')
    for i, (b, name, lo, hi) in enumerate(RESULTS):
        y = y0 + i * step
        out.append(text(20, y + 8, f"{b}  {name}", 14) if mobile else text(224, y + 20, f"{b}  {name}", 14, anchor="end"))
        top = y + 15 if mobile else y
        for j, (v, c) in enumerate([(lo, BAR_LOW), (hi, BAR_HIGH)]):
            bw, by = v * scale, top + j * 16
            out.append(f'<path fill="{c}" d="M{x0} {by}h{bw - 4:.1f}a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4h{-(bw - 4):.1f}z"/>')
            out.append(text(x0 + bw + 8, by + 12, f"{v:.1f}%", 13))
    return flat(w, h, title, desc, "".join(out))


BUILD = {"atlantis-header": header, "engineering-map": engineering_map, "achievements": achievements,
         "breathe-architecture": breathe, "musictrack-architecture": musictrack, "gemma-loop-workflow": gemma_loop,
         "gemma-loop-results": results, "last-explorer": closing}


def main():
    check, stale = "--check" in sys.argv, []
    for name, make in BUILD.items():
        for mobile in (False, True):
            path = ASSETS / ("mobile" if mobile else "") / f"{name}.svg"
            svg = make(mobile)
            ET.fromstring(svg)  # must be well-formed
            if check:
                if not path.exists() or path.read_text(encoding="utf-8") != svg:
                    stale.append(path.name)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(svg, encoding="utf-8", newline="\n")
    if stale:
        sys.exit(f"Out of date: {', '.join(stale)}")
    print("Assets are up to date." if check else f"Wrote {2 * len(BUILD)} files.")


if __name__ == "__main__":
    main()
