"""The two living scenes: Commit City (real contributions) and the honk truck.

  python3 road/live.py          redraw both (the daily workflow runs this)
  python3 road/live.py honk     add $HONKER to the road first (the honk workflow runs this)

Standard library only. No token needed: it reads the public contributions page.
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

from kit import *

USER = "ChawlaBhai"
W = 1000
SPAN = 28                                      # weeks of city on show
DATA = HERE / "honks.json"


def contributions():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "road-trip-readme"})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    ids = {}
    for cell in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        ids[re.search(r'id="([^"]+)"', cell)[1]] = re.search(r'data-date="([^"]+)"', cell)[1]
    days = {}
    for target, tip in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', page):
        if target in ids:
            m = re.match(r"\s*([\d,]+) contribution", html.unescape(tip))
            days[ids[target]] = int(m[1].replace(",", "")) if m else 0
    if len(days) < 300:                        # page layout changed: keep yesterday's city
        raise SystemExit(f"only parsed {len(days)} days, leaving the old city in place")
    return sorted((datetime.date.fromisoformat(d), n) for d, n in days.items())


def city(p, days):
    H, tw, th = 850, 53, 26.5
    x0, y0 = 7 * tw / 2 + 32, 300
    year, days = days, [x for x in days if x[0] > days[-1][0] - datetime.timedelta(days=7 * SPAN - 6 + (days[-1][0].weekday() + 1) % 7 - 6)]
    first = days[0][0]
    start = first - datetime.timedelta(days=(first.weekday() + 1) % 7)
    iso = lambda a, b: (x0 + (a - b) * tw / 2, y0 + (a + b) * th / 2)
    weeks = (days[-1][0] - start).days // 7 + 1
    b = rect(0, 0, W, H, p["land"])
    b += path("M500 -20V870", stroke=INK, sw=132) + path("M500 -20V870", stroke=p["road"], sw=118) + path("M500 -20V870", stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"')
    # plinth
    A, B, C, D = iso(-.4, -.4), iso(weeks + .4, -.4), iso(weeks + .4, 7.4), iso(-.4, 7.4)
    pt = lambda q, dy=0: f"{f(q[0])} {f(q[1]+dy)}"
    b += path(f"M{pt(A)}L{pt(B)}L{pt(B,20)}L{pt(C,20)}L{pt(D,20)}L{pt(D)}Z", INK, INK, 8)
    b += path(f"M{pt(A)}L{pt(B)}L{pt(C)}L{pt(D)}Z", p["road"])
    pal = [("#ff9db1", ROSE, "#a94d66"), ("#74cbc6", TEAL, "#256b69"), ("#a98bd4", VIOLET, "#513b77"), ("#8596ea", INDIGO, "#2f3d86")]
    css = ("@keyframes up{from{transform:scaleY(.12)}}.b{animation:up .9s cubic-bezier(.2,1.4,.4,1) backwards;transform-box:fill-box;transform-origin:50% 100%}")
    for i, (t, l, r) in enumerate(pal):
        css += f".t{i}{{fill:{t}}}.l{i}{{fill:{l}}}.r{i}{{fill:{r}}}"
    css += f".w{{fill:{p['win']}}}.o{{fill:{p['tile']}}}.q{{fill:{p['tile2']}}}"
    top = max(n for _, n in days) or 1
    cells = sorted((((d - start).days // 7, (d - start).days % 7, n, d) for d, n in days), key=lambda c: (c[0] + c[1], c[0]))
    hw, hh = tw / 2 * .84, th / 2 * .84
    for a, dd, n, d in cells:
        cx, cy = iso(a + .5, dd + .5)
        k = (a * 3 + dd * 5) % 7
        if not n:
            b += f'<path class="{"o" if k%2 else "q"}" d="M{f(cx)} {f(cy-hh)}l{f(hw)} {f(hh)}l{f(-hw)} {f(hh)}l{f(-hw)} {f(-hh)}z"/>'
            if k == 3 and a % 2:
                b += rect(cx - 2, cy - 6, 4, 9, "#5a3d33") + circ(cx, cy - 14, 10, p["tree"], INK, 2.5)
            continue
        h = 18 + 150 * (n / top) ** .62
        c = (d.month + a // 5) % 4
        s = f'<path class="l{c}" d="M{f(cx-hw)} {f(cy)}l{f(hw)} {f(hh)}v{f(-h)}l{f(-hw)} {f(-hh)}z"/>'
        s += f'<path class="r{c}" d="M{f(cx+hw)} {f(cy)}l{f(-hw)} {f(hh)}v{f(-h)}l{f(hw)} {f(-hh)}z"/>'
        s += f'<path class="t{c}" d="M{f(cx)} {f(cy-hh-h)}l{f(hw)} {f(hh)}l{f(-hw)} {f(hh)}l{f(-hw)} {f(-hh)}z"/>'
        win = ""
        for row in range(int((h - 6) // 13)):
            yy = cy - h + 9 + row * 13
            for q, xx, sl in ((0, cx - hw + 4, 1), (1, cx - hw + 13, 1), (2, cx + 4, -1), (3, cx + 13, -1)):
                if (row * 7 + q * 3 + a + dd) % 5 < 3:
                    e = (xx - cx + hw) * hh / hw if sl == 1 else hh - (xx - cx) * hh / hw
                    win += f"M{f(xx)} {f(yy+e)}l5 {f(2.5*sl)}v6l-5 {f(-2.5*sl)}z"
        if win:
            s += f'<path class="w{" tw" if k<2 else ""}" d="{win}"/>'
        if h > 70:
            s += rect(cx - 7, cy - h - 13, 14, 13, INK, 3)                     # every tall building has a water tank
        if n == top:                                                        # Dot lives on the tallest one
            s += dot(cx, cy - h - 30, .56)
        b += f'<g class="b" style="animation-delay:{a*.04:.2f}s">{s}</g>'
    total = sum(n for _, n in year)
    active = sum(1 for _, n in year if n)
    best, bestd = max((n, d) for d, n in year)
    b += text("COMMIT CITY", 36, 82, 56, p["text"], "bungee", fit=370)
    for i, t in enumerate(("Every building is a day I shipped.", "Taller means more commits.")):
        b += text(t, 36, 690 + i * 40, 30, p["text"] if not i else p["sub"], "bold" if not i else "reg", fit=386)
    b += text("Redrawn every morning from real data.", 36, 770, 30, p["sub"], "reg", fit=386)
    for i, (v, t) in enumerate(((f"{total:,}", "contributions in a year"), (str(active), "days I shipped"), (str(best), f"in one day, {bestd.day} {bestd:%b}"))):
        y = 78 + i * 62
        b += text(v, 690, y, 46, AMBER if p["star"] else "#a85f00", "bungee", "end") + text(t, 706, y - 4, 27, p["text"], "reg", fit=276)
    return svg(f"05-city-{p['name']}", W, H, b, css, f"Commit City: {total} contributions in the last year, drawn as buildings")


def truck(p, honks):
    H = 720
    b = rect(0, 0, W, H, p["land"]) + path(f"M441 -10L330 {H}H670L559 -10Z", p["road"], INK, 7)
    b += path(f"M500 -10V{H}", stroke=AMBER, sw=7, extra='stroke-dasharray="34 46" class="flow"')
    for x, y, s in ((70, 672, 1), (930, 672, 1), (190, 690, .8), (812, 690, .8)):
        b += tree(x, y, s, p)
    t = '<ellipse cx="500" cy="624" rx="270" ry="20" fill="#000" opacity=".35"/>'
    for a in (276, 336, 604, 664):
        t += rect(a, 540, 56, 84, INK, 12)
    t += rect(262, 90, 476, 420, RED, 14, INK, 9) + rect(284, 112, 432, 296, INDIGO, 8, INK, 6)
    for i in range(12):                                                     # painted border
        t += circ(303 + i * 35.8, 130, 8, OCHRE if i % 2 else ROSE, INK, 3) + circ(303 + i * 35.8, 390, 8, ROSE if i % 2 else OCHRE, INK, 3)
    t += "".join(path(f"M500 262L{500+190*c:.0f} {262+112*s:.0f}", stroke=VIOLET, sw=15) for c, s in ((1, 0), (.8, .8), (0, 1), (-.8, .8), (-1, 0), (-.8, -.8), (0, -1), (.8, -.8)))
    t += text("HORN", 354, 238, 62, CREAM, "bungee", "middle", fit=116, extra=f'stroke="{INK}" stroke-width="90" paint-order="stroke"')
    t += text("PLEASE", 647, 238, 62, CREAM, "bungee", "middle", fit=116, extra=f'stroke="{INK}" stroke-width="90" paint-order="stroke"')
    t += circ(500, 250, 74, CREAM, INK, 8) + text("OK", 500, 282, 84, RED, "bungee", "middle", fit=112)
    t += text("PHIR MILENGE", 500, 368, 44, OCHRE, "bungee", "middle", extra=f'stroke="{INK}" stroke-width="90" paint-order="stroke"')
    t += rect(284, 420, 432, 78, OCHRE, 8, INK, 6) + text("I MAY FAIL. I NEVER QUIT.", 500, 470, 34, INK, "bungee", "middle", fit=400)
    t += rect(248, 508, 504, 48, INK, 10)
    for a in (290, 710):
        t += circ(a, 532, 15, "#ff5a4f", CREAM, 4, 'class="tw"')
    t += rect(396, 514, 208, 42, CREAM, 6, INK, 5) + text(f"HONKS {honks['count']:04d}", 500, 545, 28, INK, "bold", "middle", fit=186)
    b += f'<g class="bob">{t}</g>' + f'<g class="bob" style="animation-delay:-.2s">{dot(500, 66, .74)}</g>'
    # visitors' number plates, newest first
    b += text("ON MY ROAD", 126, 64, 30, p["text"], "bungee", "middle", fit=212) + text("LATELY", 874, 64, 30, p["text"], "bungee", "middle", fit=212)
    for i in range(12):
        x, y = (22 if i % 2 == 0 else 770), 90 + (i // 2) * 74
        who = honks["recent"][i] if i < len(honks["recent"]) else None
        b += rect(x, y, 208, 54, CREAM if who else "none", 9, INK if who else p["sub"], 5 if who else 3, "" if who else 'stroke-dasharray="9 9" opacity=".6"')
        b += text(who.upper() if who else "YOUR PLATE", x + 104, y + 37, 28 if who else 22, INK if who else p["sub"], "bold", "middle", fit=184)
    b += rect(262, 640, 476, 62, AMBER, 31, INK, 7) + text("HONK AND PARK YOUR PLATE  →", 500, 681, 27, INK, "bold", "middle", fit=424)
    defs = f'<clipPath id="c"><path d="M0 0H{W}V{H-28}Q{W} {H} {W-28} {H}H28Q0 {H} 0 {H-28}Z"/></clipPath>'
    return svg(f"07-horn-{p['name']}", W, H, f'<g clip-path="url(#c)">{b}</g>', "", f"Horn OK Please. {honks['count']} honks so far", defs)


if __name__ == "__main__":
    honks = json.loads(DATA.read_text())
    if "honk" in sys.argv[1:]:
        who = os.environ.get("HONKER", "")
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})", who):    # GitHub username rules, nothing else gets drawn
            raise SystemExit("not a valid username")
        honks["count"] += 1
        honks["recent"] = ([who] + [h for h in honks["recent"] if h.lower() != who.lower()])[:12]
        DATA.write_text(json.dumps(honks, indent=1) + "\n")
    for pal in (NIGHT, DAY):
        print("truck", truck(pal, honks) // 1024, "KB")
    if "honk" not in sys.argv[1:]:
        days = contributions()
        for pal in (NIGHT, DAY):
            print("city", city(pal, days) // 1024, "KB")
