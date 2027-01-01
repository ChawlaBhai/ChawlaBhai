"""The road trip, scene by scene. Run: python3 road/scenes.py"""
import math
import random

from kit import *

W = 1000
KINDS = [("TEXT", ROSE), ("VOICE", TEAL), ("IMAGE", VIOLET), ("VIDEO", RED),
         ("TOOLS", INDIGO), ("MCP", GREEN), ("AGENTS", "#c9603b")]


# ---------------------------------------------------------------- 1. hero
def hero(p):
    """A real perspective camera. Anything at depth z is drawn at scale 1/z around
    the vanishing point, so one shared keyframe set drives the whole world past you."""
    H, vx, vy = 640, 500, 372
    ground, half = H - vy + 12, 660          # screen size of the road at z = 1
    far, near, speed = 26.0, 0.72, 2.3
    span = far - near
    dur = span / speed
    keys = []
    for i in range(41):                       # sample depth densely when it is close
        t = 1 - (1 - i / 40) ** 2
        z = far - span * t
        o = min(1, t * 7)
        keys.append(f"{t*100:.2f}%{{transform:scale({1/z:.4f});opacity:{o:.2f}}}")
    css = ("@keyframes fly{" + "".join(keys) + "}"
           f".fly{{animation:fly {dur:.2f}s linear infinite}}"
           "@keyframes metro{from{transform:translateX(-520px)}to{transform:translateX(1100px)}}"
           ".metro{animation:metro 13s linear infinite}"
           "@keyframes neon{0%,8%,12%,100%{opacity:1}10%{opacity:.55}}.neon{animation:neon 6s infinite}")
    defs = (f'<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{p["sky0"]}"/>'
            f'<stop offset=".6" stop-color="{p["sky1"]}"/><stop offset="1" stop-color="{p["sky2"]}"/></linearGradient>'
            f'<radialGradient id="g"><stop stop-color="#ffd98a" stop-opacity=".9"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="c"><path d="M0 {H}V28Q0 0 28 0H972Q1000 0 1000 28V{H}Z"/></clipPath>')
    b = rect(0, 0, W, vy + 2, "url(#s)")
    if p["star"]:
        b += stars(70, W, 250) + path("M912 185A30 30 0 1 0 934 224A25 25 0 0 1 912 185Z", "#fff1cf")
    else:
        b += circ(905, 214, 32, "#fff1c4") + circ(905, 214, 52, "#fff1c4", extra='opacity=".35"')
        for x, y, s in ((90, 80, 1), (760, 60, .7), (120, 235, .6)):
            b += f'<g transform="translate({x} {y}) scale({s})" fill="#fff" opacity=".85"><circle r="24"/><circle cx="30" cy="-10" r="30"/><circle cx="62" r="24"/><rect x="-10" y="2" width="84" height="22" rx="11"/></g>'
    # skyline, two layers
    r = random.Random(13)
    for col, lo, hi, step in ((p["far"], 60, 140, 58), (p["mid"], 34, 92, 74)):
        x = -10
        while x < W:
            w, h = step + r.randint(-14, 20), r.randint(lo, hi)
            b += rect(x, vy - h, w, h + 4, col, 0, INK if col == p["mid"] else None, 3)
            if col == p["mid"]:
                if r.random() < .5:
                    b += rect(x + w * .3, vy - h - 14, 20, 14, INK, 3)        # water tank
                for wy in range(int(vy - h + 12), vy - 14, 20):
                    for wx in range(int(x + 11), int(x + w - 14), 19):
                        on = r.random() < .55
                        b += rect(wx, wy, 9, 10, p["win"] if on else p["winoff"],
                                  extra=f'class="tw" style="animation-duration:{r.randint(4,11)}s"' if on and r.random() < .22 else "")
            x += w
    # metro on its viaduct
    b += rect(0, vy - 34, W, 7, "#a9a2ad", 0, INK, 3) + "".join(rect(x, vy - 27, 10, 28, "#a9a2ad", 0, INK, 3) for x in range(40, W, 120))
    cars = "".join(rect(i * 92, vy - 64, 88, 29, VIOLET, 8, INK, 4) + "".join(rect(i * 92 + 12 + k * 24, vy - 57, 16, 11, "#fff1c4") for k in range(3)) for i in range(4))
    b += f'<g class="metro">{cars}</g>'
    # ground and road
    b += rect(0, vy, W, H - vy, p["land"]) + "".join(rect(0, vy + ground / z, W, ground / z * .22, p["land2"], extra='opacity=".6"') for z in (7, 4, 2.3, 1.35))
    sx = lambda X, z: vx + X / z
    sy = lambda z: vy + ground / z
    b += path(f"M{vx-6} {vy}L{sx(-half,.8):.0f} {sy(.8):.0f}H{sx(half,.8):.0f}L{vx+6} {vy}Z", p["road"], INK, 5)

    def strips(xs, wid, length, period, fill, frames=8, zmax=17):
        vals = []
        for k in range(frames + 1):
            d = ""
            n = int(zmax / period)
            for i in range(n):
                z0 = .78 + i * period + period * (1 - k / frames)
                z1 = z0 + length
                for X in xs:
                    d += (f"M{sx(X-wid,z0):.1f} {sy(z0):.1f}L{sx(X-wid,z1):.1f} {sy(z1):.1f}"
                          f"L{sx(X+wid,z1):.1f} {sy(z1):.1f}L{sx(X+wid,z0):.1f} {sy(z0):.1f}Z")
            vals.append(d)
        return (f'<path fill="{fill}" d="{vals[0]}"><animate attributeName="d" dur="{period/speed:.3f}s" '
                f'repeatCount="indefinite" values="{";".join(vals)}"/></path>')
    b += strips((-half + 18, half - 18), 17, .5, 1.0, CREAM)            # painted kerb
    b += strips((-215, 215), 9, .7, 1.4, p["line"])                       # lanes
    # roadside world: signs for every kind of AI, lamps, trees
    things = []
    n = len(KINDS)
    for i, (word, col) in enumerate(KINDS):
        side = -1 if i % 2 else 1
        cx = side * 890
        g = rect(cx - 8, -96, 16, ground + 96, "#8b8794", 0, INK, 5)
        g += rect(cx - 165, -236, 330, 142, col, 18, INK, 8) + rect(cx - 151, -222, 302, 114, "none", 10, CREAM, 5)
        g += text(word, cx, -140, 70, CREAM, "bungee", "middle", fit=270)
        things.append((i / n, g))
        cx = -side * 800
        lamp = rect(cx - 6, -330, 12, ground + 330, "#6d6a78", 0, INK, 4) + path(f"M{cx} -326H{cx+side*120}", stroke="#6d6a78", sw=12)
        lamp += rect(cx + side * 120 - 28, -332, 56, 16, "#fff1c4", 6, INK, 4)
        if p["lampglow"]:
            lamp += circ(cx + side * 120, -318, 120, "url(#g)", extra=f'opacity="{p["lampglow"]}"')
        things.append(((i + .5) / n, lamp))
        things.append(((i + .25) / n, tree(-side * 1180, ground, 4.2, p)))
        things.append(((i + .75) / n, tree(side * 1240, ground, 4.6, p)))
    b += f'<g transform="translate({vx} {vy})">' + "".join(
        f'<g class="fly" style="animation-delay:-{ph*dur:.2f}s">{g}</g>' for ph, g in things) + "</g>"
    # the name, extruded block letters
    size = 860 / width("SAHAJ CHAWLA", 1000, "bungee") * 1000
    ext, face = (("#5a2f6d", CREAM) if p["star"] else ("#c4485f", CREAM))
    for i in range(11, 0, -1):
        b += text("SAHAJ CHAWLA", 500 + i * .9, 158 + i, size, INK if i > 9 else ext, "bungee", "middle")
    b += text("SAHAJ CHAWLA", 500, 158, size, face, "bungee", "middle", extra=f'stroke="{INK}" stroke-width="22" paint-order="stroke" class="neon"')
    tag = "BUILDING ONEWAY: EVERY AI. ONE WAY."
    b += rect(218, 190, 564, 46, INK, 23) + text(tag, 500, 221, 25, AMBER, "bold", "middle", 1.2, fit=520)
    b += auto_back(500, 628, .86) + f'<g class="bob">{dot(500, 362, .62)}</g>'
    return svg(f"01-hero-{p['name']}", W, H, f'<g clip-path="url(#c)">{b}</g>', css,
               "Sahaj Chawla driving an auto-rickshaw down a city road, with Dot on the roof", defs)


# ------------------------------------------------- 2 and 3. the route so far
def road(d, p, wide=118):
    return (path(d, stroke=INK, sw=wide + 14) + path(d, stroke=p["road"], sw=wide)
            + path(d, stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"'))


def rider(d, begin, color=GREEN, total=12, take=4):
    a, z = begin / total, (begin + take) / total
    return (f'<g>{auto_top(color)}<animateMotion dur="{total}s" repeatCount="indefinite" rotate="auto" calcMode="linear" '
            f'keyPoints="0;0;1;1" keyTimes="0;{a:.4f};{z:.4f};1" path="{d}"/>'
            f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" '
            f'values="0;1;0" keyTimes="0;{max(a,.0001):.4f};{min(z,.9999):.4f}"/></g>')


def billboard(x, y, w, h, year, name, now, lines, col, p):
    b = "".join(rect(a, y + h - 6, 14, 46, "#6d6a78", 0, INK, 5) for a in (x + 60, x + w - 74))
    b += rect(x, y, w, h, p["board"], 20, INK, 7) + path(f"M{x+4} {y+70}V{y+20}Q{x+4} {y+4} {x+20} {y+4}H{x+w-20}Q{x+w-4} {y+4} {x+w-4} {y+20}V{y+70}Z", col)
    b += text(name, x + 26, y + 51, 38, CREAM, "bungee", fit=w - 190) + text(year, x + w - 24, y + 48, 27, CREAM, "bold", "end")
    b += text(now, x + 26, y + 116, 30, col if p["name"] == "day" else CREAM, "bold", fit=w - 52)
    for i, t in enumerate(lines):
        b += text(t, x + 26, y + 160 + i * 39, 29, p["sub"], "reg", fit=w - 52)
    return b


def funnel(p):
    """The wide highway of the hero narrows into the winding road."""
    return path("M-20 -20V0C240 4 420 8 438 34H562C580 8 760 4 1020 0V-20Z", p["road"], INK, 7)


def trips(p):
    H = 480
    d = f"M500 -20V20C500 150 800 110 800 240S500 340 500 {H-20}V{H+20}"
    b = rect(0, 0, W, H, p["land"])
    for x, y, s in ((960, 150, 230), (650, 130, 150), (60, 90, 150)):
        b += path(f"M{x-s} {y+s*.55}L{x} {y-s*.35}L{x+s} {y+s*.55}Z", "url(#hill)") + path(f"M{x-s*.2:.0f} {y-s*.17:.0f}L{x} {y-s*.35:.0f}L{x+s*.2:.0f} {y-s*.17:.0f}L{x} {y-s*.1:.0f}Z", CREAM, extra='opacity=".85"')
    b += funnel(p) + road(d, p)
    for x, y, s in ((930, 270, .9), (960, 350, .8), (670, 462, .8), (60, 460, .8), (420, 470, .6)):
        b += tree(x, y, s, p)
    for x, y, c in ((655, 282, OCHRE), (775, 452, ROSE), (930, 452, TEAL)):              # tents
        b += path(f"M{x-48} {y}L{x} {y-66}L{x+48} {y}Z", c, INK, 6) + path(f"M{x-14} {y}L{x} {y-34}L{x+14} {y}Z", INK)
    b += '<g class="tw">' + path("M846 446Q828 420 851 394Q874 420 860 446Z", "#ff8a3c", INK, 4) + "</g>" + path("M828 454 878 444M828 444 878 454", stroke="#6b4636", sw=8)
    b += billboard(36, 118, 500, 262, "2022", "GULAAB JAMOON", "now Weekoff.in", ["Began in college to get my own", "trips free. Became 100+ trips", "and a 20K+ community."], ROSE, p)
    b += rider(d, 0)
    return svg(f"02-weekoff-{p['name']}", W, H, b, "", "First stop, 2022: Gulaab Jamoon, now Weekoff",
               f'<linearGradient id="hill" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{p["land2"]}"/><stop offset="1" stop-color="{p["land"]}"/></linearGradient>')


def supply(p):
    H = 480
    d = f"M500 -20V20C500 150 190 110 190 240S500 340 500 {H-20}V{H+20}"
    b = rect(0, 0, W, H, p["land"])
    b += road(d, p)
    # godown
    b += '<g transform="translate(392 278) scale(.72) translate(-346 -214)">' + path("M292 214V140L346 104L400 140V214Z", OCHRE, INK, 7) + rect(314, 156, 64, 58, "#8b8794", 0, INK, 5) + "".join(path(f"M316 {y}H376", stroke=INK, sw=3) for y in (170, 184, 198)) + "</g>"
    for x, y, c in ((304, 248, "#c98d56"), (304, 218, "#d9a26c")):
        b += rect(x, y, 34, 30, c, 3, INK, 5) + path(f"M{x+17} {y+2}V{y+12}", stroke=CREAM, sw=5)
    for x, y, s in ((60, 130, .8), (50, 440, 1), (330, 465, .8), (120, 470, .7), (950, 470, .7)):
        b += tree(x, y, s, p)
    b += billboard(464, 118, 500, 262, "2023", "PRECIOUSLY", "now Liwip.com", ["Corporate supply that grew into", "commerce for the gig economy.", "Bootstrapped to ₹30L a month."], TEAL, p)
    for i, c in enumerate((RED, INDIGO)):                                # delivery riders
        b += f'<g>{rect(-20,-9,40,18,INK,8)}{rect(-24,-13,22,26,c,4,INK,4)}{circ(6,0,9,CREAM,INK,4)}<animateMotion dur="7s" begin="-{i*3.4}s" repeatCount="indefinite" rotate="auto" path="{d}"/></g>'
    b += rider(d, 4)
    return svg(f"03-liwip-{p['name']}", W, H, b, "", "Second stop, 2023: PreciousLy, now Liwip")


# ------------------------------------------------- 4. the junction
def junction(p):
    H = 860
    night = p["name"] == "night"
    white = "#f7f8fa"
    L, M, R, J = (270, 285), (500, 235), (730, 285), (500, 500)
    b = rect(0, 0, W, H, p["land"])
    b += circ(500, 420, 420, "url(#halo)")
    into = f"M500 -20V{M[1]}"
    b += path(into, stroke=INK, sw=132) + path(into, stroke=p["road"], sw=118) + path(into, stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"')
    feeds = {"TEXT": (-20, 90, L), "VOICE": (-20, 250, L), "IMAGE": (-20, 410, L), "VIDEO": (1020, 90, R),
             "TOOLS": (1020, 250, R), "MCP": (1020, 410, R), "AGENTS": (300, -20, M)}
    cols = dict(KINDS)
    lanes, riders, tags = "", "", ""
    stem = f"L{J[0]} {J[1]}V{H+40}"
    for i, (k, (x, y, n)) in enumerate(feeds.items()):
        if k == "AGENTS":
            d = f"M{x} {y}C300 120 400 {n[1]} {n[0]} {n[1]}"
        else:
            m = (x + n[0]) / 2
            d = f"M{x} {y}C{m:.0f} {y} {m:.0f} {n[1]} {n[0]} {n[1]}"
        lanes += path(d, stroke=INK, sw=40) + path(d, stroke=cols[k], sw=28) + path(d, stroke=CREAM, sw=3, extra='stroke-dasharray="14 26" class="flow" opacity=".75"')
        for j in range(2):
            dur, beg = 5.6, i * .8 + j * 2.8
            # colourful while it is one of many, amber once it is on the one road
            riders += (f'<g>{circ(0,0,15,cols[k],INK,5)}{circ(0,0,15,AMBER,INK,5,"opacity=%s0%s" % (chr(34),chr(34))).replace("/>", f"><animate attributeName={chr(34)}opacity{chr(34)} dur={chr(34)}{dur}s{chr(34)} begin={chr(34)}-{beg:.1f}s{chr(34)} repeatCount={chr(34)}indefinite{chr(34)} calcMode={chr(34)}discrete{chr(34)} values={chr(34)}0;1{chr(34)} keyTimes={chr(34)}0;.42{chr(34)}/></circle>")}'
                       f'<animateMotion dur="{dur}s" begin="-{beg:.1f}s" repeatCount="indefinite" path="{d}{stem}"/></g>')
        tw = width(k, 25, "bungee") + 34
        tx, ty = (18, y - 21) if x < 0 else ((W - 18 - tw, y - 21) if x > W else (196, 26))
        tags += rect(tx, ty, tw, 42, cols[k], 10, INK, 5) + text(k, tx + tw / 2, ty + 30, 25, CREAM, "bungee", "middle")
    b += lanes
    # the mark itself, built as a road
    arms = f"M{L[0]} {L[1]}L{J[0]} {J[1]}L{R[0]} {R[1]}M{M[0]} {M[1]}V{H-60}"
    b += path(f"M500 {H-130}V{H+20}", stroke=INK, sw=132) + path(f"M500 {H-130}V{H+20}", stroke=p["road"], sw=118)
    b += path(arms, stroke=INK, sw=112) + path(arms, stroke=white, sw=92)
    b += path(f"M500 {J[1]+20}V{H+20}", stroke=AMBER, sw=8, extra='stroke-dasharray="34 46" class="flow"')
    for n in (L, M, R):
        b += circ(*n, 84, AMBER, extra='opacity=".22" class="pulse"') + circ(*n, 62, INK) + circ(*n, 45, "#101113", AMBER, 22)
    b += riders + tags
    b += text("ONEWAY", 40, 690, 84, p["text"], "bungee", fit=370)
    b += text("Every AI. One way.", 40, 738, 38, AMBER if night else "#a85f00", "bold", fit=370)
    for i, t in enumerate(("The foundation the next", "generation builds AI on.")):
        b += text(t, 590, 662 + i * 42, 33, p["text"], "bold", fit=370)
    b += rect(590, 726, 216, 54, AMBER, 27, INK, 6) + text("1way.dev  →", 698, 763, 29, INK, "bold", "middle", fit=180)
    b += f'<g class="bob">{dot(900, 792, .8)}</g>'
    defs = f'<radialGradient id="halo"><stop stop-color="{AMBER}" stop-opacity="{.3 if night else .38}"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>'
    css = "@keyframes pulse{50%{transform:scale(1.22);opacity:.08}}.pulse{animation:pulse 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}"
    return svg(f"04-oneway-{p['name']}", W, H, b, css, "The ONEWAY junction: text, voice, image, video, tools, MCP and agents merge into one road", defs)


# ------------------------------------------------- 6. side streets
SHOPS = [
    ("mockster", "MOCKSTER", "An exam hall in your pocket", "#6f9a1c", "smirk"),
    ("trackr", "TRACKR", "Every parcel in one place", INDIGO, "parcel"),
    ("rokda", "ROKDA", "Knows who owes chai money", GREEN, "rupee"),
    ("sanskriti", "SANSKRITI", "The aarti sangrah for my Dadi", "#d9772b", "diya"),
    ("phisphis", "PHISPHIS", "Free offline dictation for Mac", ROSE, "mic"),
    ("ilovemd", "I LOVE MD", "Any file to clean Markdown", INDIGO, "md"),
    ("wymm", "WYMM", "Marriage biodata as a website", RED, "ring"),
    ("invitely", "INVITELY", "Animated wedding invitations", VIOLET, "mail"),
    ("memtry", "MEMTRY", "GitHub for AI memory", TEAL, "brain"),
    ("yhatepdf", "Y HATE PDF", "Private PDF tools, on device", RED, "pdf"),
]


def icon(k):
    if k == "mic":
        return (rect(-17, -44, 34, 58, CREAM, 17, INK, 6) + path("M-32 -8Q-32 30 0 30T32 -8M0 30V48M-18 48H18", stroke=INK, sw=7)
                + "".join(path(f"M{s*(48+i*15)} {-24+i*-5}V{6+i*5}", stroke=CREAM, sw=7, extra=f'class="tw" style="animation-duration:{.7+i*.3}s"') for s in (-1, 1) for i in range(3)))
    if k == "md":
        return rect(-62, -38, 124, 76, CREAM, 10, INK, 6) + text("M", -46, 19, 50, INK, "bold") + '<g class="bob">' + path("M34 -18V16M18 2 34 18 50 2", stroke=INK, sw=9) + "</g>"
    if k == "ring":
        return circ(-16, 12, 28, "none", INK, 17) + circ(-16, 12, 28, "none", OCHRE, 8) + circ(20, 12, 28, "none", INK, 17) + circ(20, 12, 28, "none", OCHRE, 8) + '<g class="tw">' + path("M20 -52 36 -38 20 -20 4 -38Z", "#bfeaff", INK, 5) + "</g>"
    if k == "mail":
        return rect(-56, -30, 112, 72, CREAM, 8, INK, 6) + path("M-54 -26 0 14 54 -26", stroke=INK, sw=6) + '<g class="bob">' + path("M0 0C-26 -20 -14 -42 0 -28C14 -42 26 -20 0 0Z", RED, INK, 5) + "</g>"
    if k == "brain":
        pts = ((-44, -18), (0, -40), (44, -18), (-34, 28), (34, 28), (0, 2))
        return "".join(path(f"M0 2L{x} {y}", stroke=CREAM, sw=6) for x, y in pts[:5]) + "".join(circ(x, y, 13, CREAM if i < 5 else OCHRE, INK, 5, f'class="tw" style="animation-delay:-{i*.5}s"' if i < 5 else "") for i, (x, y) in enumerate(pts))
    if k == "pdf":
        return (path("M-36 -48H14L38 -24V48H-36Z", CREAM, INK, 6) + path("M14 -48V-24H38", stroke=INK, sw=6)
                + rect(-50, -6, 82, 34, RED, 6, INK, 5) + text("PDF", -9, 20, 27, CREAM, "bold", "middle")
                + '<g class="tw">' + path("M54 -40 74 -20M74 -40 54 -20", stroke=RED, sw=9) + "</g>")
    if k == "smirk":                                                      # Mockster, watching you
        lid = lambda x, d: (f'<path d="M{x-17} -10A17 17 0 0 0 {x+17} -10Z" fill="#fff" stroke="{INK}" stroke-width="4"/>' + f'<g class="tw" style="animation-duration:{d}s">{circ(x+4, -3, 7, INK)}</g>'
                            + path(f"M{x-21} -11H{x+21}", stroke=INK, sw=8))
        return circ(0, 0, 54, "#c8ff3e", INK, 6) + '<ellipse cx="-20" cy="-30" rx="16" ry="9" fill="#fff" opacity=".45" transform="rotate(-28 -20 -30)"/>' + lid(-21, 5) + lid(22, 5) + path("M-14 24Q12 34 28 12", stroke=INK, sw=8)
    if k == "parcel":
        return (path("M-50 -14 0 -36 50 -14V32L0 54-50 32Z", "#c98d56", INK, 6) + path("M-50 -14 0 8 50 -14M0 8V54", stroke=INK, sw=6) + path("M-26 -25 25 -3V14", stroke=CREAM, sw=9)
                + '<g class="bob">' + path("M0 -8C-22 -34 -20 -58 0 -58S22 -34 0 -8Z", RED, INK, 5) + circ(0, -38, 8, CREAM, INK, 4) + "</g>")
    if k == "rupee":
        return (f'<g transform="rotate(-8)">{rect(-66, -30, 132, 68, "#8fd6a0", 8, INK, 6)}{circ(0, 4, 25, CREAM, INK, 5)}{text("₹", 0, 18, 40, INK, "bold", "middle")}</g>'
                + "".join(f'<g class="bob" style="animation-delay:-{i*.7}s">{circ(x, y, 13, OCHRE, INK, 5)}</g>' for i, (x, y) in enumerate(((-58, -42), (60, -36), (66, 38)))))
    if k == "diya":
        return (path("M-54 8H54Q46 46 0 46T-54 8Z", "#c8643a", INK, 6) + path("M-40 20H40", stroke=OCHRE, sw=5, extra='stroke-dasharray="2 13"')
                + '<g class="tw">' + circ(0, -20, 40, OCHRE, extra='opacity=".28"') + "</g>" + '<g class="bob">' + path("M0 8C-24 -8 -12 -34 0 -56C12 -34 24 -8 0 8Z", "#ff9447", INK, 5) + path("M0 4C-10 -6 -6 -18 0 -30C6 -18 10 -6 0 4Z", CREAM) + "</g>")
    if k == "helmet":
        return (path("M-54 30V-4A54 50 0 0 1 54 -4V6L30 12V30Q0 46 -54 30Z", "#ff9f1c", INK, 6) + path("M-2 -22H52Q58 -2 54 8H8Q-10 2 -2 -22Z", "#24304f", INK, 6)
                + path("M12 -12H36", stroke="#8ec3e6", sw=6, extra='class="tw"') + path("M-40 -22Q-20 -46 8 -46", stroke=CREAM, sw=6))
    raise KeyError(k)


def shop(p, i):
    slug, name, line, col, ic = SHOPS[i]
    w, H, left = 500, 400, i % 2 == 0
    x0 = 0 if left else 66
    b = rect(0, 0, w, H, p["land"])
    rx = 434 if left else -10
    b += rect(rx, -10, 76, H + 20, p["road"], 0, INK, 7)
    b += rect(488 if left else 6, 0, 6, H, AMBER)
    cx = x0 + 212
    b += rect(cx - 176, 40, 352, 306, p["mid"], 8, INK, 7) + "".join(rect(cx - 134 + k * 76, 56, 40, 20, p["win"], 3, INK, 4, f'class="tw" style="animation-duration:{4+k+i}s"') for k in range(4) if (k + i) % 3 or k == i % 4)
    b += rect(cx - 188, 88, 376, 74, INK, 12) + rect(cx - 182, 94, 364, 62, col, 9) + rect(cx - 175, 101, 350, 48, "none", 6, CREAM, 3)
    b += text(name, cx, 138, 38, CREAM, "bungee", "middle", fit=320)
    b += rect(cx - 156, 170, 312, 122, "#241d3d" if p["star"] else "#4c3f69", 0, INK, 6)
    b += f'<g transform="translate({cx} 240) scale(.86)">{icon(ic)}</g>'
    n = 8
    for k in range(n):                                                    # awning
        a = cx - 180 + k * 45
        b += path(f"M{a} 160H{a+45}V178Q{a+22.5} 200 {a} 178Z", col if k % 2 else CREAM, INK, 5)
    b += rect(cx - 188, 296, 376, 58, p["board"], 8, INK, 6) + text(line, cx, 333, 25, p["text"], "bold", "middle", fit=346)
    b += rect(x0, 370, 434, 12, "#a9a2ad", extra='opacity=".5"')
    return svg(f"06-{slug}-{p['name']}", w, H, b, "", f"{name}: {line}")


def lane_sign(p):
    H = 150
    b = rect(0, 0, W, H, p["land"]) + path("M500 -20V170", stroke=INK, sw=132) + path("M500 -20V170", stroke=p["road"], sw=118) + path("M500 -20V170", stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"')
    b += rect(150, 34, 700, 84, GREEN, 16, INK, 7) + rect(161, 45, 678, 62, "none", 9, CREAM, 4)
    b += text("SIDE STREETS: THINGS I BUILT FOR FUN", 500, 87, 30, CREAM, "bold", "middle", 1, fit=640)
    return svg(f"06-lane-{p['name']}", W, H, b, "", "Side streets: things I built for fun")


# ------------------------------------------------- 7. the open garage (open source)
BAYS = [
    ("memtry", "MEMTRY", "One memory, every agent", TEAL, "brain"),
    ("open-invitely", "INVITELY", "Worlds you can build", VIOLET, "mail"),
    ("open-wymm", "WYMM", "Links that keep secrets", RED, "ring"),
    ("open-yhatepdf", "Y HATE PDF", "52 tools, 0 uploads", RED, "pdf"),
    ("open-raahi", "RAAHI", "Map, garage, convoy", "#c9741a", "helmet"),
    ("open-ilovemd", "I LOVE MD", "Files in, Markdown out", INDIGO, "md"),
    ("open-sanskriti", "SANSKRITI", "Old texts, big letters", "#d9772b", "diya"),
    ("open-rokda", "ROKDA", "Type chai 20. Done.", GREEN, "rupee"),
    ("open-phisphis", "PHISPHIS", "Hold a key and talk", ROSE, "mic"),
]


def spanner(x, y, r, c):
    return f'<g transform="translate({x} {y}) rotate({r})">' + path("M0 -34V34", stroke=INK, sw=20) + path("M0 -34V34", stroke=c, sw=9) + path("M-15 -52V-36L0 -26 15 -36V-52", stroke=INK, sw=17) + path("M-15 -52V-36L0 -26 15 -36V-52", stroke=c, sw=7) + "</g>"


def garage(p):
    H = 250
    b = rect(0, 0, W, H, p["land"]) + rect(434, -10, 132, 90, p["road"], 0, INK, 7) + path("M500 -20V70", stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"')
    b += path("M20 120 70 62H930L980 120Z", p["far"], INK, 8)
    b += "".join(path(f"M{x} 66 {x + (x - 500) * .1:.0f} 116", stroke=INK, sw=4, extra='opacity=".45"') for x in range(110, 920, 52))
    b += rect(14, 116, 972, 150, p["mid"], 0, INK, 8)
    b += rect(140, 22, 720, 136, INK, 16) + rect(149, 31, 702, 118, OCHRE, 11) + rect(160, 42, 680, 96, "none", 7, INK, 4)
    b += text("THE OPEN GARAGE", 500, 104, 62, INK, "bungee", "middle", fit=590) + text("OPEN SOURCE. COME TAKE IT APART.", 500, 129, 20, INK, "bold", "middle", 1)
    b += f'<g class="bob">{spanner(84, 176, -28, "#c9ced9")}</g><g class="bob" style="animation-delay:-.35s">{spanner(916, 176, 28, "#c9ced9")}</g>'
    for k in range(9):                                                    # bulbs on a wire
        x = 180 + k * 80
        b += circ(x, 196, 20, OCHRE, extra=f'opacity=".22" class="tw" style="animation-delay:-{k * .4:.1f}s"') + circ(x, 196, 8, OCHRE, INK, 4)
    b += path("M150 184Q500 190 850 184", stroke=INK, sw=4)
    b += rect(0, 224, W, 30, INK)
    b += "".join(path(f"M{x} 250 {x + 30} 226H{x + 58}L{x + 28} 250Z", OCHRE) for x in range(-20, 1010, 58)) + rect(14, 224, 972, 5, INK)
    return svg(f"08-garage-{p['name']}", W, H, b, "", "The open garage: open source, come take it apart")


def bay(p, i):
    slug, name, line, col, ic = BAYS[i]
    w, H, c = 340, 330, i % 3
    b = rect(0, 0, w, H, p["land"]) + rect(5 if c == 0 else -10, -10, w + 20 if c == 1 else w + 4 - (0 if c == 0 else 0), H + 20, p["mid"])
    if c == 0: b += rect(0, 0, 9, H, INK)
    if c == 2: b += rect(w - 9, 0, 9, H, INK) + ""
    b += rect(26, 20, 288, 216, "#241d3d" if p["star"] else "#4c3f69", 0, INK, 7)
    b += "".join(rect(30, 24 + k * 15, 280, 12, "#8a90ab" if p["star"] else "#b9bfd0", 2, INK, 3) for k in range(3)) + rect(146, 66, 48, 9, INK, 4)
    b += f'<ellipse cx="170" cy="206" rx="104" ry="11" fill="#000" opacity=".3"/>'
    b += path("M74 224V204H266V224", stroke=INK, sw=14) + path("M74 224V204H266V224", stroke=OCHRE, sw=6)
    b += f'<g transform="translate(170 146) scale(.92)">{icon(ic)}</g>'
    b += f'<g class="wave" style="animation-duration:{2 + i % 4 * .3:.1f}s">{spanner(291, 172, 14, "#c9ced9")}</g>' if i % 2 else spanner(62, 172, -10, "#c9ced9")
    b += rect(16, 226, 308, 52, INK, 9) + rect(21, 231, 298, 42, col, 7) + text(name, 170, 263, 31, CREAM, "bungee", "middle", fit=270)
    b += rect(26, 282, 288, 34, p["board"], 6, INK, 5) + text(line, 170, 306, 20, p["text"], "bold", "middle", fit=268)
    return svg(f"08-bay-{slug.removeprefix('open-')}-{p['name']}", w, H, b, "", f"{name}, open source: {line}")


def gate(p):
    H = 80
    b = rect(0, 0, W, H, p["land"]) + rect(434, 20, 132, 80, p["road"], 0, INK, 7) + path("M500 30V100", stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"')
    b += rect(0, 0, W, 28, INK)
    b += "".join(path(f"M{x} 26 {x + 30} 2H{x + 58}L{x + 28} 26Z", OCHRE) for x in range(-20, 1010, 58)) + rect(0, 0, W, 4, INK) + rect(0, 24, W, 6, INK)
    return svg(f"08-gate-{p['name']}", W, H, b, "", "Back on the road")


if __name__ == "__main__":
    for pal in (NIGHT, DAY):
        for fn in (hero, trips, supply, junction, lane_sign, garage, gate):
            print(pal["name"], fn.__name__, fn(pal) // 1024, "KB")
        print("shops", sum(shop(pal, i) for i in range(len(SHOPS))) // 1024, "KB")
        print("bays", sum(bay(pal, i) for i in range(len(BAYS))) // 1024, "KB")
