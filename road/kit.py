"""Shared drawing kit: palettes, outlined text, Dot, the auto. Standard library only.

All lettering is drawn as outlines (glyphs.json), so nothing depends on fonts
being installed on the visitor's machine and GitHub cannot strip it.
Lettering: Bungee and Overpass, both SIL Open Font License.
"""
import json
import pathlib

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets" / "road"
GLYPHS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

INK = "#1b1526"
AMBER = "#ffad00"   # reserved for Dot, the junction and the road out
CREAM = "#fff5e2"
ROSE, TEAL, VIOLET, INDIGO = "#e27a92", "#3a9c98", "#7b5ca8", "#4659b8"
GREEN, RED, OCHRE, SKY = "#2f8f5b", "#d9534f", "#e8c468", "#8ec3e6"

NIGHT = dict(
    name="night", sky0="#0b0f26", sky1="#232a63", sky2="#6b3f7d", land="#171c3f", land2="#1f2652",
    far="#1c2250", mid="#252c60", near="#191e45", win="#ffd98a", winoff="#30386f", road="#2b2d3f",
    line="#f3ebdc", text=CREAM, sub="#b9bfe6", board="#10142f", tree="#1f5b52", tree2="#2a7567",
    tile="#20285a", tile2="#262f66", lampglow=0.55, star=1)
DAY = dict(
    name="day", sky0="#7fbfe8", sky1="#c5e3ee", sky2="#ffe3b8", land="#cfe0a6", land2="#bdd491",
    far="#b9c9dd", mid="#d99a86", near="#8d6fa8", win="#fff1c4", winoff="#6a5487", road="#5b5a66",
    line="#fff8ea", text=INK, sub="#4b4460", board="#fff8ea", tree="#4f9a68", tree2="#6bb37c",
    tile="#c2d79a", tile2="#b5cc8b", lampglow=0, star=0)


def f(n):
    s = f"{n:.1f}"
    return s[:-2] if s.endswith(".0") else s


def width(s, size, font="bold", track=0):
    g = GLYPHS[font]
    return sum(g.get(c, g["?"])[0] for c in s) * size / 1000 + track * max(0, len(s) - 1)


def text(s, x, y, size, fill, font="bold", anchor="start", track=0, extra="", fit=None):
    """Outlined text. `fit` shrinks the size so the line never exceeds that width."""
    if fit:
        w = width(s, size, font, track)
        if w > fit:
            size *= fit / w
    g = GLYPHS[font]
    w = width(s, size, font, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    k = size / 1000
    out, pen = [], 0.0
    for c in s:
        adv, d = g.get(c, g["?"])
        if d:
            out.append(f'<path transform="translate({pen:.0f})" d="{d}"/>')
        pen += adv + track / k
    return f'<g transform="translate({f(x)} {f(y)}) scale({k:.4f})" fill="{fill}" {extra}>{"".join(out)}</g>'


def rect(x, y, w, h, fill, rx=0, stroke=None, sw=4, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    r = f' rx="{rx}"' if rx else ""
    return f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{fill}"{r}{st} {extra}/>'


def circ(x, y, r, fill, stroke=None, sw=4, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{fill}"{st} {extra}/>'


def path(d, fill="none", stroke=None, sw=4, extra=""):
    st = f' stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{st} {extra}/>'


BASE_CSS = """
@keyframes bob{50%{transform:translateY(-5px)}}
@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}
@keyframes wave{50%{transform:rotate(-38deg)}}
@keyframes tw{50%{opacity:.25}}
@keyframes flow{to{stroke-dashoffset:-80}}
.bob{animation:bob .7s ease-in-out infinite}.tw{animation:tw 3s ease-in-out infinite}
.eye{animation:blink 4s infinite;transform-box:fill-box;transform-origin:center}
.wave{animation:wave .8s ease-in-out infinite;transform-box:fill-box;transform-origin:0% 100%}
.flow{animation:flow 1.6s linear infinite}
"""


def svg(name, w, h, body, css="", title="", defs=""):
    OUT.mkdir(parents=True, exist_ok=True)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'preserveAspectRatio="none" role="img"><title>{title}</title><style>{BASE_CSS}{css}'
           f'@media(prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important}}}}</style>'
           f'<defs>{defs}</defs>{body}</svg>')
    (OUT / f"{name}.svg").write_text(doc, encoding="utf-8")
    return len(doc)


def dot(x, y, s=1.0, wave=True):
    """Dot, the ONEWAY mascot. Origin is the centre of the body."""
    arm = ('<g class="wave"><path d="M38 6 60 -20" stroke="%s" stroke-width="7" stroke-linecap="round"/>%s</g>'
           % (INK, circ(62, -24, 8, AMBER, INK, 5))) if wave else circ(46, 10, 8, AMBER, INK, 5)
    top = "".join(path(f"M0 -40 {a} {b}", stroke=INK, sw=5) + circ(a, b, 7, AMBER, INK, 4)
                  for a, b in ((-20, -60), (0, -66), (20, -60)))
    face = ('<g class="eye">' + "".join(
        f'<ellipse cx="{a}" cy="-4" rx="8" ry="11" fill="{INK}"/><circle cx="{a+3}" cy="-9" r="3" fill="#fff"/>'
        for a in (-15, 15)) + "</g>" + path("M-12 13Q0 28 12 13Z", INK))
    return (f'<g transform="translate({f(x)} {f(y)}) scale({s})">{top}{arm}{circ(-46, 10, 8, AMBER, INK, 5)}'
            f'{circ(0, 0, 40, AMBER, INK, 6)}<ellipse cx="-14" cy="-24" rx="11" ry="6" fill="#ffd477"/>{face}</g>')


def auto_back(x, y, s=1.0, plate="KA 01 1WAY"):
    """Auto-rickshaw from behind. Origin is the ground under its centre."""
    b = f'<ellipse cx="0" cy="0" rx="150" ry="15" fill="#000" opacity=".35"/>'
    for a in (-112, 78):
        b += rect(a, -46, 34, 48, INK, 9)
    b += path("M-120 -232Q-118 -268 -80 -272H80Q118 -268 120 -232L128 -150H-128Z", OCHRE, INK, 8)      # hood
    b += path("M-84 -238H84L92 -160H-92Z", "#2f3c7a", INK, 6)                                         # rear window
    b += path("M-34 -160Q-38 -214 0 -216Q38 -214 34 -160Z", "#4a7199") + circ(0, -196, 24, INK)          # the builder
    b += path("M-6 -216Q-2 -234 12 -232", stroke=INK, sw=7)
    b += path("M-134 -150H134L126 -34H-126Z", GREEN, INK, 8)                                          # body
    b += rect(-134, -156, 268, 16, OCHRE, 6, INK, 6)
    b += text("HORN OK PLEASE", 0, -104, 27, CREAM, "bungee", "middle", fit=226)
    b += rect(-74, -88, 148, 36, CREAM, 5, INK, 5) + text(plate, 0, -62, 23, INK, "bold", "middle", fit=130)
    for a in (-106, 106):
        b += circ(a, -70, 13, "#ff5a4f", INK, 5) + circ(a, -70, 24, "#ff5a4f", extra='opacity=".28" class="tw"')
    b += rect(-128, -40, 256, 13, INK, 5)
    return f'<g transform="translate({f(x)} {f(y)}) scale({s})"><g class="bob">{b}</g></g>'


def auto_top(color=GREEN):
    """Tiny auto from above, facing +x, for animateMotion with rotate=auto."""
    return (rect(-30, -19, 60, 38, color, 13, INK, 5) + rect(-24, -15, 32, 30, OCHRE, 8)
            + circ(-7, 0, 11, AMBER, INK, 4) + path("M14 -12Q24 0 14 12", stroke=CREAM, sw=4))


def tree(x, y, s, p):
    return (f'<g transform="translate({f(x)} {f(y)}) scale({s})">{rect(-5, -30, 10, 32, "#5a3d33", 3, INK, 4)}'
            f'{circ(0, -58, 34, p["tree"], INK, 5)}{circ(-10, -68, 14, p["tree2"])}</g>')


def stars(n, w, h, seed=7):
    import random
    r = random.Random(seed)
    return "".join(circ(r.uniform(0, w), r.uniform(0, h), r.choice((1.2, 1.6, 2.4)), "#fff",
                        extra=f'class="tw" style="animation-delay:-{r.uniform(0,3):.1f}s"') for _ in range(n))
