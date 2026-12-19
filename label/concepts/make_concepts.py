#!/usr/bin/env python3
"""Four label concepts for the SlowBooks Pro 2.33.0 install disc. Drafts for choosing, not the print file.

Design units are millimetres: viewBox 0 0 120 120, disc centre (60, 60). Printable band r 20.5..59;
words and the logo are kept inside r 22.5..56.5.
Run: python3 make_concepts.py && python3 render_concepts.py
"""
import math
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FONTS = ROOT / "tools" / "fonts"
ASSETS = ROOT / "assets"
C = 60.0
VERSION = "2.33.0"
WHEN = "DECEMBER 2026"

NAVY, NAVY_D = "#003366", "#002244"
GREEN, GREEN_D, GREEN_L = "#257321", "#17531a", "#3f9a3a"
GOLD, GOLD_L = "#cc9933", "#e6b85c"
CREAM, RED = "#f6f1e4", "#cc3333"


def pt(r, a):
    a = math.radians(a)
    return C + r * math.cos(a), C + r * math.sin(a)


def arc_top(r, centre, span):
    x0, y0 = pt(r, centre - span)
    x1, y1 = pt(r, centre + span)
    return f"M{x0:.3f},{y0:.3f} A{r},{r} 0 {1 if 2 * span > 180 else 0} 1 {x1:.3f},{y1:.3f}"


def arc_bottom(r, centre, span):
    x0, y0 = pt(r, centre + span)
    x1, y1 = pt(r, centre - span)
    return f"M{x0:.3f},{y0:.3f} A{r},{r} 0 {1 if 2 * span > 180 else 0} 0 {x1:.3f},{y1:.3f}"


def ring_segment(r0, r1, a0, a1):
    p0, p1 = pt(r0, a0), pt(r0, a1)
    q1, q0 = pt(r1, a1), pt(r1, a0)
    big = 1 if (a1 - a0) > 180 else 0
    return (f"M{p0[0]:.3f},{p0[1]:.3f}A{r0},{r0} 0 {big} 1 {p1[0]:.3f},{p1[1]:.3f}"
            f"L{q1[0]:.3f},{q1[1]:.3f}A{r1},{r1} 0 {big} 0 {q0[0]:.3f},{q0[1]:.3f}Z")


class Sheet:
    """One label: collects defs and art, writes an HTML page holding the SVG."""

    def __init__(self, name, title):
        self.name, self.title, self.defs, self.art = name, title, [], []
        self._n = 0

    def add(self, s):
        self.art.append(s)

    def text_on(self, d, text, cls, size, fill, ls=0.0, extra=""):
        self._n += 1
        pid = f"p{self._n}"
        self.defs.append(f'<path id="{pid}" d="{d}" fill="none"/>')
        self.add(f'<text class="{cls}" font-size="{size:.3f}" fill="{fill}" letter-spacing="{ls}"{extra}>'
                 f'<textPath href="#{pid}" startOffset="50%" text-anchor="middle">{text}</textPath></text>')

    def text(self, x, y, text, cls, size, fill, ls=0.0, extra=""):
        self.add(f'<text class="{cls}" x="{x}" y="{y}" font-size="{size:.3f}" fill="{fill}" text-anchor="middle" '
                 f'letter-spacing="{ls}"{extra}>{text}</text>')

    def write(self, ground="#fff"):
        fonts = "".join(
            f'@font-face {{ font-family: {fam}; src: url("../../tools/fonts/{f}"); {w} }}\n'
            for fam, f, w in (("Monoton", "Monoton-Regular.ttf", ""), ("Yellowtail", "Yellowtail-Regular.ttf", ""),
                              ("JBMono", "JetBrainsMono.ttf", "font-weight: 100 800;"),
                              ("Fredoka", "Fredoka.ttf", "font-weight: 300 700;"),
                              ("Bebas", "BebasNeue.ttf", ""),
                              ("Playfair", "PlayfairDisplay.ttf", "font-weight: 400 900;"),
                              ("Xmas", "MountainsofChristmas-Bold.ttf", ""),
                              ("Inter", "Inter.ttf", "font-weight: 100 900;")))
        html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{self.title}</title>
<style>{fonts}
  html, body {{ margin: 0; padding: 0; background: #fff; }}
  svg.label {{ display: block; width: 1400px; height: 1400px; }}
  .monoton {{ font-family: Monoton; }} .script {{ font-family: Yellowtail; }}
  .mono {{ font-family: JBMono; font-weight: 600; }} .mono.b {{ font-weight: 700; }}
  .round {{ font-family: Fredoka; font-weight: 600; }} .round.b {{ font-weight: 700; }}
  .bebas {{ font-family: Bebas; }} .serif {{ font-family: Playfair; font-weight: 700; font-variant-numeric: lining-nums; }}
  .serif.i {{ font-style: italic; font-weight: 600; }} .xmas {{ font-family: Xmas; }}
  .inter {{ font-family: Inter; font-weight: 700; }}
</style></head><body>
<svg class="label" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="1400" height="1400">
  <defs><clipPath id="disc"><circle cx="60" cy="60" r="59"/></clipPath>
  {"".join(self.defs)}</defs>
  <rect width="120" height="120" fill="#fff"/>
  <g clip-path="url(#disc)"><circle cx="60" cy="60" r="59" fill="{ground}"/>
{chr(10).join(self.art)}
  </g>
  <circle cx="60" cy="60" r="20.5" fill="#fff"/>
</svg></body></html>
"""
        (HERE / f"{self.name}.html").write_text(html)
        print("wrote", self.name)


def lockup(name, cx, top, width, recolor=None):
    """The turtle and wordmark, centred on cx, its top at `top`."""
    s = (ASSETS / name).read_text()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    body = re.sub(r"</svg>\s*$", "", re.sub(r"^<svg[^>]*>", "", s.strip()))
    for a, b in (recolor or {}).items():
        body = body.replace(f'fill="{a}"', f'fill="{b}"')
    v = [float(x) for x in vb.split()]
    h = width * v[3] / v[2]
    return (f'<svg x="{cx - width / 2:.3f}" y="{top:.3f}" width="{width}" height="{h:.3f}" viewBox="{vb}" '
            f'overflow="visible">{body}</svg>'), h


# the turtle alone: the lockup's green and gold paths in the left part of its viewBox
TURTLE_VB = (40.61, 80.54, 89.0, 62.65)


def turtle(cx, top, width, recolor=None, hat=False):
    s = (ASSETS / "lockup.svg").read_text()
    paths = re.findall(r'<path fill="(?:#257321|#c93)"[^>]*/>', s)
    body = "".join(paths)
    for a, b in (recolor or {}).items():
        body = body.replace(f'fill="{a}"', f'fill="{b}"')
    if hat:
        body += santa_hat()
    x0, y0, w, h = TURTLE_VB
    hh = width * h / w
    return (f'<svg x="{cx - width / 2:.3f}" y="{top:.3f}" width="{width}" height="{hh:.3f}" '
            f'viewBox="{x0} {y0} {w} {h}" overflow="visible">{body}</svg>'), hh


def santa_hat():
    """The app icon's Santa hat, moved from the 512 px icon's coordinates into the lockup's."""
    k = 88.4 / 377.0

    def m(x, y):
        return f"{40.61 + (x - 67) * k:.2f},{80.54 + (y - 121) * k:.2f}"

    return (f'<path d="M{m(408, 106)} Q{m(404, 60)} {m(354, 44)} Q{m(296, 34)} {m(264, 98)} '
            f'Q{m(296, 96)} {m(322, 112)} L{m(306, 140)} Z" fill="#c8202c"/>'
            f'<path d="M{m(264, 98)} Q{m(296, 96)} {m(322, 112)} Q{m(300, 80)} {m(264, 98)} Z" fill="#a01622"/>'
            f'<path d="M{m(304, 142)} L{m(412, 108)}" stroke="#fff" stroke-width="{28 * k:.2f}" stroke-linecap="round"/>'
            f'<circle cx="{40.61 + (260 - 67) * k:.2f}" cy="{80.54 + (104 - 121) * k:.2f}" r="{18 * k:.2f}" fill="#fff"/>')


def stub(s, x, y, w, h, paper=CREAM, ink=NAVY, word=RED):
    """The box the disc's number is written in by hand."""
    s.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="0.7" fill="{paper}"/>')
    s.add(f'<rect x="{x + 0.7}" y="{y + 0.7}" width="{w - 1.4}" height="{h - 1.4}" rx="0.3" fill="none" stroke="{ink}" stroke-width="0.28"/>')
    s.add(f'<text class="mono b" x="{x + 1.8}" y="{y + h / 2 + 1.1}" font-size="3.0" fill="{word}">No.</text>')
    s.add(f'<path d="M{x + 6.8},{y + h / 2 + 1.2} H{x + w - 1.8}" stroke="{ink}" stroke-width="0.28"/>')


# ---------------------------------------------------------------------------------------------------
# 1. The flying disc: "Catch & Release"
# ---------------------------------------------------------------------------------------------------
def flying_disc():
    s = Sheet("1-flying-disc", "Catch & Release")
    ink, foil = NAVY, "#fff6dc"
    s.defs.append("""<radialGradient id="dome" cx="52" cy="48" r="70" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffd35a"/><stop offset="0.55" stop-color="#f6b62e"/><stop offset="1" stop-color="#d98f12"/></radialGradient>
      <linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0.55"/>
      <stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>""")
    s.add('<circle cx="60" cy="60" r="59" fill="url(#dome)"/>')
    # the rolled rim
    s.add('<circle cx="60" cy="60" r="57.9" fill="none" stroke="#b9770a" stroke-width="2.2" opacity="0.55"/>')
    s.add('<circle cx="60" cy="60" r="56.4" fill="none" stroke="#ffe08a" stroke-width="0.5" opacity="0.9"/>')
    # flight rings: fine moulded ridges, a shadow and a highlight each
    for i in range(9):
        r = 43.2 + i * 0.95
        s.add(f'<circle cx="60" cy="60" r="{r:.2f}" fill="none" stroke="#b9770a" stroke-width="0.22" opacity="0.55"/>')
        s.add(f'<circle cx="60" cy="60" r="{r + 0.28:.2f}" fill="none" stroke="#ffe9a8" stroke-width="0.18" opacity="0.8"/>')
    # the hot stamp, one colour: a ring of rays behind the words
    rays = []
    for i in range(72):
        a = i * 5
        if abs((a + 180) % 360 - 180) < 22 or abs(a - 180) < 24:
            continue        # room for the number box and the turtle
        r0, r1 = (24.6, 27.2) if i % 2 else (24.6, 26.2)
        (x0, y0), (x1, y1) = pt(r0, a), pt(r1, a)
        rays.append(f"M{x0:.2f},{y0:.2f}L{x1:.2f},{y1:.2f}")
    s.add(f'<path d="{"".join(rays)}" stroke="{ink}" stroke-width="0.45" stroke-linecap="round"/>')
    s.add(f'<circle cx="60" cy="60" r="23.4" fill="none" stroke="{ink}" stroke-width="0.6"/>')
    s.add(f'<circle cx="60" cy="60" r="41.6" fill="none" stroke="{ink}" stroke-width="0.35"/>')
    # words
    s.text_on(arc_top(33.6, -90, 62), "CATCH &amp; RELEASE", "bebas", 9.6, ink, ls=0.9)
    art, h = lockup("lockup.svg", 60, 0, 30, recolor={"#fff": ink, "#257321": ink, "#c93": ink})
    s.text_on(arc_bottom(36.0, 90, 60), f"VERSION {VERSION}", "bebas", 8.0, ink, ls=1.0)
    s.text_on(arc_bottom(40.4, 90, 30), "INSTALL DISC", "mono b", 2.7, ink, ls=0.9)
    # the turtle, stamped, each side of the hole
    t, th = turtle(60 - 31.5, 60 - 5.2, 15.5, recolor={"#257321": ink, "#c93": ink})
    s.add(t)
    stub(s, 60 + 23.2, 60 - 3.6, 17.2, 7.2, paper=foil, ink=ink, word=ink)
    # outside the flight rings
    s.text_on(arc_top(53.3, -90, 40), "SLOWBOOKS PRO", "bebas", 5.0, ink, ls=1.6)
    s.text_on(arc_top(53.5, -160, 28), "FLIGHT RATING: STABLE", "mono b", 2.5, ink, ls=0.3)
    s.text_on(arc_top(53.5, -20, 28), "FREE AND SOURCE-AVAILABLE", "mono b", 2.5, ink, ls=0.25)
    s.text_on(arc_bottom(54.6, 90, 30), "slowbookspro.com", "mono b", 3.2, ink, ls=0.35)
    s.text_on(arc_bottom(54.4, 143, 24), "Windows · macOS · Linux", "mono b", 2.5, ink, ls=0.25)
    s.text_on(arc_bottom(54.4, 37, 24), f"{WHEN} · 120 mm", "mono b", 2.5, ink, ls=0.25)
    # the gloss
    s.write()


# ---------------------------------------------------------------------------------------------------
# 2. The donut: "The Baker's Dozen" (13 periods to the year)
# ---------------------------------------------------------------------------------------------------
def donut():
    s = Sheet("2-donut", "The Baker's Dozen")
    rnd = random.Random(2330)
    dough, dough_d, dough_l = "#d79a52", "#b97a35", "#ecc083"
    ice, ice_d, ice_l = "#f58fb4", "#e06a97", "#ffc3d8"
    s.defs.append(f"""<radialGradient id="dough" cx="60" cy="60" r="59" gradientUnits="userSpaceOnUse">
      <stop offset="0.34" stop-color="{dough_d}"/><stop offset="0.42" stop-color="{dough}"/>
      <stop offset="0.9" stop-color="{dough}"/><stop offset="1" stop-color="{dough_d}"/></radialGradient>""")
    s.add('<circle cx="60" cy="60" r="59" fill="url(#dough)"/>')
    s.add(f'<circle cx="60" cy="60" r="55.2" fill="none" stroke="{dough_l}" stroke-width="0.5" opacity="0.5"/>')

    def wavy(base, amp, lobes, phase, n=360):
        pts = []
        for i in range(n):
            a = 360 * i / n
            r = base + amp * math.sin(math.radians(a * lobes + phase)) + 0.35 * amp * math.sin(math.radians(a * (lobes * 2 + 3) + phase * 2))
            pts.append(pt(r, a))
        return "M" + "L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + "Z"

    outer, inner = wavy(50.2, 1.5, 11, 20), wavy(25.0, 0.8, 7, 70)
    s.add(f'<path d="{wavy(50.6, 1.5, 11, 20)}{wavy(24.6, 0.8, 7, 70)}" fill="{ice_d}" fill-rule="evenodd" transform="translate(0.5,0.7)" opacity="0.55"/>')
    s.add(f'<path d="{outer}{inner}" fill="{ice}" fill-rule="evenodd"/>')
    # the shine on the icing
    s.add(f'<path d="{arc_top(47.6, -150, 13)}" fill="none" stroke="{ice_l}" stroke-width="1.3" stroke-linecap="round" opacity="0.7"/>')

    # sprinkles in the brand's colours, kept off the words
    def clear(r, a):
        a = a % 360
        top = 226 < a < 314 and r < 47               # the logo tag
        low = 42 < a < 138 and 28.5 < r < 48.5       # the name and version
        right = (a < 21 or a > 339) and r < 45       # the number box
        return not (top or low or right)

    cols = [GREEN, GOLD_L, NAVY, CREAM, "#ffffff", RED, "#5b9bd5"]
    placed = []
    while len(placed) < 150:
        r, a = rnd.uniform(27.5, 47.6), rnd.uniform(0, 360)
        if not clear(r, a):
            continue
        x, y = pt(r, a)
        if any((x - px) ** 2 + (y - py) ** 2 < 3.1 ** 2 for px, py in placed):
            continue
        placed.append((x, y))
        t = rnd.uniform(0, 180)
        dx, dy = 1.25 * math.cos(math.radians(t)), 1.25 * math.sin(math.radians(t))
        c = rnd.choice(cols)
        s.add(f'<path d="M{x - dx:.2f},{y - dy:.2f}L{x + dx:.2f},{y + dy:.2f}" stroke="{ice_d}" stroke-width="1.05" stroke-linecap="round" opacity="0.45" transform="translate(0.18,0.25)"/>')
        s.add(f'<path d="M{x - dx:.2f},{y - dy:.2f}L{x + dx:.2f},{y + dy:.2f}" stroke="{c}" stroke-width="0.95" stroke-linecap="round"/>')

    # the logo on a bakery tag
    art, h = lockup("lockup.svg", 60, 0, 40)
    tw, th = 46.0, h + 4.4
    ty = 60 - 27.6 - th
    s.add(f'<rect x="{60 - tw / 2 + 0.4}" y="{ty + 0.6}" width="{tw}" height="{th}" rx="2.2" fill="{ice_d}" opacity="0.5"/>')
    s.add(f'<rect x="{60 - tw / 2}" y="{ty}" width="{tw}" height="{th}" rx="2.2" fill="{CREAM}"/>')
    s.add(f'<rect x="{60 - tw / 2 + 0.8}" y="{ty + 0.8}" width="{tw - 1.6}" height="{th - 1.6}" rx="1.6" fill="none" stroke="{GOLD}" stroke-width="0.3" stroke-dasharray="0.9 0.6"/>')
    art, h = lockup("lockup.svg", 60, ty + 2.2, 40)
    s.add(art)
    # piped words
    pipe = f' stroke="{ice_d}" stroke-width="0.5" paint-order="stroke" stroke-linejoin="round"'
    s.text(60, 60 + 31.0, "The Baker’s Dozen", "script", 8.6, "#ffffff", extra=pipe)
    s.text(60, 60 + 38.6, f"VERSION {VERSION}", "round b", 5.6, "#ffffff", ls=0.5, extra=pipe)
    s.text(60, 60 + 43.4, "INSTALL DISC", "round", 3.1, "#7a2a49", ls=1.1)
    stub(s, 60 + 24.4, 60 - 3.7, 17.6, 7.4, paper=CREAM, ink="#7a4a1c", word=RED)
    # printed round the dough
    brown = "#5a3410"
    s.text_on(arc_top(54.0, -90, 70), f"THIRTEEN PERIODS TO THE YEAR · BAKED {WHEN}", "mono b", 2.7, brown, ls=0.45)
    s.text_on(arc_bottom(55.0, 90, 30), "slowbookspro.com", "mono b", 3.2, brown, ls=0.35)
    s.text_on(arc_bottom(54.8, 146, 26), "FREE AND SOURCE-AVAILABLE", "mono b", 2.45, brown, ls=0.25)
    s.text_on(arc_bottom(54.8, 34, 26), "Windows · macOS · Linux", "mono b", 2.45, brown, ls=0.25)
    s.write()


# ---------------------------------------------------------------------------------------------------
# 3. The wreath: "Season's Ledgers" (the holiday pressing)
# ---------------------------------------------------------------------------------------------------
def wreath():
    s = Sheet("3-wreath", "Season's Ledgers")
    rnd = random.Random(1225)
    s.defs.append("""<radialGradient id="night" cx="60" cy="60" r="59" gradientUnits="userSpaceOnUse">
      <stop offset="0.3" stop-color="#0b2c55"/><stop offset="1" stop-color="#051a36"/></radialGradient>""")
    s.add('<circle cx="60" cy="60" r="59" fill="url(#night)"/>')
    # snow
    for _ in range(70):
        r, a = rnd.uniform(23, 44), rnd.uniform(0, 360)
        x, y = pt(r, a)
        s.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rnd.choice((0.18, 0.22, 0.3, 0.4)):.2f}" fill="#fff" opacity="{rnd.uniform(0.25, 0.7):.2f}"/>')
    # the evergreen ring: three passes of needles, dark to light
    greens = (("#0f3d14", 1.0), (GREEN_D, 1.0), (GREEN, 1.0), (GREEN_L, 0.95))
    for layer, (col, op) in enumerate(greens):
        count = 150 if layer < 3 else 70
        for i in range(count):
            a = 360 * i / count + rnd.uniform(-1.5, 1.5)
            r = rnd.uniform(46.5, 57.2) if layer < 3 else rnd.uniform(48.5, 55.5)
            x, y = pt(r, a)
            tilt = a + 90 + rnd.choice((-1, 1)) * rnd.uniform(25, 62)
            ln = rnd.uniform(3.4, 5.2) if layer < 3 else rnd.uniform(2.6, 3.8)
            s.add(f'<ellipse cx="{x:.2f}" cy="{y:.2f}" rx="{ln:.2f}" ry="{ln * 0.2:.2f}" fill="{col}" opacity="{op}" transform="rotate({tilt:.1f} {x:.2f} {y:.2f})"/>')
    # berries, in threes
    for a in (-152, -118, -62, -28, 14, 52, 128, 166, 200):
        cx, cy = pt(rnd.uniform(50.5, 53.5), a)
        for dx, dy in ((0, 0), (1.5, 0.5), (0.5, 1.6)):
            s.add(f'<circle cx="{cx + dx:.2f}" cy="{cy + dy:.2f}" r="0.95" fill="#c8202c"/>')
            s.add(f'<circle cx="{cx + dx - 0.28:.2f}" cy="{cy + dy - 0.3:.2f}" r="0.26" fill="#ff8f8f"/>')
    # the bow at six o'clock
    bx, by = 60, 60 + 50.0
    ribbon, ribbon_d = "#c8202c", "#8e1420"
    s.add(f'<path d="M{bx - 1},{by + 1} L{bx - 7.0},{by + 6.6} L{bx - 4.4},{by + 6.8} L{bx - 3.4},{by + 8.8} L{bx + 0.4},{by + 2} Z" fill="{ribbon_d}"/>')
    s.add(f'<path d="M{bx + 1},{by + 1} L{bx + 7.0},{by + 6.6} L{bx + 4.4},{by + 6.8} L{bx + 3.4},{by + 8.8} L{bx - 0.4},{by + 2} Z" fill="{ribbon_d}"/>')
    for sgn in (-1, 1):
        s.add(f'<path d="M{bx},{by} C{bx + sgn * 4},{by - 7.5} {bx + sgn * 13.5},{by - 6.5} {bx + sgn * 12},{by} '
              f'C{bx + sgn * 13.5},{by + 5.5} {bx + sgn * 4},{by + 5} {bx},{by} Z" fill="{ribbon}"/>')
        s.add(f'<path d="M{bx + sgn * 2.2},{by - 0.4} C{bx + sgn * 5},{by - 3.6} {bx + sgn * 9.5},{by - 3.4} {bx + sgn * 9.6},{by - 0.2}" fill="none" stroke="{ribbon_d}" stroke-width="0.45" stroke-linecap="round"/>')
    s.add(f'<rect x="{bx - 2.1}" y="{by - 2.3}" width="4.2" height="4.6" rx="1.1" fill="{ribbon}" stroke="{ribbon_d}" stroke-width="0.35"/>')
    # gold rings
    s.add(f'<circle cx="60" cy="60" r="23.3" fill="none" stroke="{GOLD_L}" stroke-width="0.45"/>')
    s.add(f'<circle cx="60" cy="60" r="44.6" fill="none" stroke="{GOLD_L}" stroke-width="0.3" stroke-dasharray="0.35 1.1" stroke-linecap="round"/>')
    # the turtle in the hat, and the wordmark
    t, th = turtle(60 - 13.6, 60 - 25.2 - 13.2, 18.5, hat=True)
    s.add(t)
    art, h = lockup("lockup-reversed-no-keyline.svg", 0, 0, 10)
    s.text(60 + 9.4, 60 - 30.4, "SlowBooks", "inter", 5.4, "#fff")
    s.text(60 + 9.4, 60 - 25.4, "Pro", "inter", 4.6, "#fff")
    s.add(f'<path d="M{60 - 4.6},{60 - 26.9} h8.4 M{60 + 15},{60 - 26.9} h8.4" stroke="#fff" stroke-width="0.32"/>')
    # words
    s.text(60, 60 + 30.4, "Season’s Ledgers", "script", 7.8, "#ffe7b0")
    s.text(60, 60 + 36.9, f"VERSION {VERSION}", "serif", 4.6, "#ffffff", ls=0.7)
    s.text(60, 60 + 40.9, "INSTALL DISC", "mono b", 2.5, CREAM, ls=0.9)
    s.text_on(arc_top(41.2, -147, 28), "Windows · macOS · Linux", "mono", 2.15, CREAM, ls=0.18)
    s.text_on(arc_top(41.2, -33, 28), "FREE AND SOURCE-AVAILABLE", "mono", 2.15, CREAM, ls=0.18)
    s.text_on(arc_bottom(42.6, 150, 21), "slowbookspro.com", "mono b", 2.3, GOLD_L, ls=0.2)
    s.text_on(arc_bottom(42.6, 30, 21), f"{WHEN}", "mono", 2.15, CREAM, ls=0.25)
    # a gift tag for the number, and a candle of a snowflake across from it
    gx, gy = 60 + 23.6, 60 - 3.7
    s.add(f'<path d="M{gx + 2.4},{gy} H{gx + 15.4} V{gy + 7.4} H{gx + 2.4} L{gx},{gy + 3.7} Z" fill="{CREAM}"/>')
    s.add(f'<circle cx="{gx + 2.2}" cy="{gy + 3.7}" r="0.55" fill="#0b2c55"/>')
    s.add(f'<text class="mono b" x="{gx + 4.0}" y="{gy + 4.8}" font-size="3.0" fill="{RED}">No.</text>')
    s.add(f'<path d="M{gx + 9.2},{gy + 4.9} H{gx + 14.4}" stroke="{NAVY}" stroke-width="0.28"/>')
    fx, fy = 60 - 32.5, 60
    flake = []
    for k in range(6):
        a = math.radians(60 * k)
        ca, sa = math.cos(a), math.sin(a)
        flake.append(f"M{fx:.2f},{fy:.2f}L{fx + 5.2 * ca:.2f},{fy + 5.2 * sa:.2f}")
        for d in (2.4, 3.8):
            for sg in (-1, 1):
                b = a + sg * math.radians(55)
                px, py = fx + d * ca, fy + d * sa
                flake.append(f"M{px:.2f},{py:.2f}L{px + 1.4 * math.cos(b):.2f},{py + 1.4 * math.sin(b):.2f}")
    s.add(f'<path d="{"".join(flake)}" stroke="#d8ebff" stroke-width="0.42" stroke-linecap="round" fill="none"/>')
    s.write()


# ---------------------------------------------------------------------------------------------------
# 4. The period wheel: "Thirteen Periods" (the fiscal calendar this release adds)
# ---------------------------------------------------------------------------------------------------
PERIODS = ["DEC 28 – JAN 24", "JAN 25 – FEB 21", "FEB 22 – MAR 21", "MAR 22 – APR 18", "APR 19 – MAY 16",
           "MAY 17 – JUN 13", "JUN 14 – JUL 11", "JUL 12 – AUG 8", "AUG 9 – SEP 5", "SEP 6 – OCT 3",
           "OCT 4 – OCT 31", "NOV 1 – NOV 28", "NOV 29 – DEC 26"]


def period_wheel():
    s = Sheet("4-period-wheel", "Thirteen Periods")
    paper, ink = "#f4eedd", NAVY
    s.add(f'<circle cx="60" cy="60" r="59" fill="{paper}"/>')
    step = 360 / 13
    start = -90 - step / 2          # period 13 sits at twelve o'clock, period 1 to its right
    # week ticks round the edge: 52 of them, four to a period
    ticks = []
    for w in range(52):
        a = start + step + w * step / 4
        long = w % 4 == 0
        (x0, y0), (x1, y1) = pt(59, a), pt(56.6 if long else 57.7, a)
        ticks.append(f"M{x0:.2f},{y0:.2f}L{x1:.2f},{y1:.2f}")
    s.add(f'<path d="{"".join(ticks)}" stroke="{ink}" stroke-width="0.3"/>')
    for i in range(13):
        n = (i % 13) + 1            # the period number of wedge i, wedge 0 being period 1
        a0 = start + step + i * step
        a1 = a0 + step
        mid = (a0 + a1) / 2
        here = n == 13
        fill = GOLD if here else (ink if n % 2 else "#e7dec6")
        text = NAVY_D if here else (CREAM if n % 2 else ink)
        s.add(f'<path d="{ring_segment(45.2, 56.2, a0 + 0.35, a1 - 0.35)}" fill="{fill}"/>')
        up = math.sin(math.radians(mid)) < 0.25          # read from outside on the top, from inside on the bottom
        if up:
            s.text_on(arc_top(50.6, mid, step / 2 - 1), f"PERIOD {n}", "bebas", 4.3, text, ls=0.5)
            s.text_on(arc_top(46.6, mid, step / 2 - 1), PERIODS[n - 1], "mono b", 1.75, text, ls=0.1)
        else:
            s.text_on(arc_bottom(53.6, mid, step / 2 - 1), f"PERIOD {n}", "bebas", 4.3, text, ls=0.5)
            s.text_on(arc_bottom(48.0, mid, step / 2 - 1), PERIODS[n - 1], "mono b", 1.75, text, ls=0.1)
    # the index mark over period 13
    x, y = pt(44.6, -90)
    s.add(f'<path d="M{x - 1.7},{y + 3.2} L{x + 1.7},{y + 3.2} L{x},{y + 0.2} Z" fill="{RED}"/>')
    # engraved rings
    for r, w in ((44.2, 0.3), (23.2, 0.5), (24.4, 0.2)):
        s.add(f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="{ink}" stroke-width="{w}"/>')
    hatch = []
    for i in range(104):
        a = 360 * i / 104
        (x0, y0), (x1, y1) = pt(24.4, a), pt(25.3, a)
        hatch.append(f"M{x0:.2f},{y0:.2f}L{x1:.2f},{y1:.2f}")
    s.add(f'<path d="{"".join(hatch)}" stroke="{ink}" stroke-width="0.16"/>')
    # the middle
    art, h = lockup("lockup.svg", 60, 0, 36)
    art, h = lockup("lockup.svg", 60, 60 - 27.0 - h, 36)
    s.add(art)
    s.text(60, 60 + 30.6, "Thirteen Periods", "serif i", 5.6, ink)
    s.add(f'<path d="M{60 - 15},{60 + 32.5} H{60 - 2.2} M{60 + 2.2},{60 + 32.5} H{60 + 15}" stroke="{GOLD}" stroke-width="0.3"/>')
    s.add(f'<circle cx="60" cy="{60 + 32.5}" r="0.6" fill="{GOLD}"/>')
    s.text(60, 60 + 37.6, f"VERSION {VERSION}", "serif", 4.2, ink, ls=0.9)
    s.text(60, 60 + 41.2, "INSTALL DISC", "mono b", 2.3, ink, ls=1.0)
    s.text_on(arc_top(41.0, -147, 28), "Windows · macOS · Linux", "mono b", 2.1, ink, ls=0.18)
    s.text_on(arc_top(41.0, -33, 28), "FREE AND SOURCE-AVAILABLE", "mono b", 2.1, ink, ls=0.18)
    s.text_on(arc_bottom(42.4, 150, 21), "slowbookspro.com", "mono b", 2.3, GREEN, ls=0.2)
    s.text_on(arc_bottom(42.4, 30, 21), f"{WHEN}", "mono b", 2.1, ink, ls=0.25)
    stub(s, 60 + 24.0, 60 - 3.6, 15.2, 7.2, paper="#fffaf0", ink=ink, word=RED)
    # a small four-week grid across from the number: one period, 28 days
    gx, gy = 60 - 38.0, 60 - 4.6
    for r_ in range(4):
        for c_ in range(7):
            last = r_ == 3 and c_ == 6
            s.add(f'<rect x="{gx + c_ * 1.75:.2f}" y="{gy + r_ * 1.75:.2f}" width="1.35" height="1.35" rx="0.2" fill="{GOLD if last else "none"}" stroke="{ink}" stroke-width="0.2"/>')
    s.text(gx + 6.0, gy + 9.4, "4 WEEKS", "mono b", 1.8, ink, ls=0.3)
    s.write()


if __name__ == "__main__":
    flying_disc()
    donut()
    wreath()
    period_wheel()
