"""Genera la gráfica 3D de contribuciones (clara y oscura) como SVG animado.

Uso: GITHUB_TOKEN=... python3 skyline.py <usuario> <carpeta_salida>
     python3 skyline.py --demo <carpeta_salida>   (datos de prueba)
"""
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request

W, H = 900, 600
YAW, ELEV = math.radians(45), math.radians(34)
CS, SN, SE, CE = math.cos(YAW), math.sin(YAW), math.sin(ELEV), math.cos(ELEV)
CELL = .88
TALL = 7.6  # altura del mejor día, en celdas
THEMES = {
    "dark": {"text": "#f0f3f6", "muted": "#8b949e", "gold": "#ffd58a", "stars": True,
             "levels": ["#1c222b", "#454c57", "#747d8a", "#b1b8c1", "#ffffff"]},
    "light": {"text": "#1f2328", "muted": "#59636e", "gold": "#d99a1c", "stars": False,
              "levels": ["#e6e9ed", "#c3c8cf", "#959ca6", "#5d6570", "#24292f"]},
}
CSS = """
.f{transform-box:fill-box;transform-origin:50% 100%;animation:gr 18s cubic-bezier(.3,.9,.3,1) infinite both}
.p{animation:ri 18s cubic-bezier(.3,.9,.3,1) infinite both}
@keyframes gr{0%{transform:scaleY(0)}8%,94%{transform:none}100%{transform:scaleY(0)}}
@keyframes ri{0%{transform:translateY(var(--h))}8%,94%{transform:none}100%{transform:translateY(var(--h))}}
.s{animation:tw 4s ease-in-out infinite}
@keyframes tw{50%{opacity:.2}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""


FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
         "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{
date contributionCount contributionLevel}}}}}}"""


def fetch(user):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"],
                 "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(data["errors"])
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[{"date": d["date"], "count": d["contributionCount"],
              "level": LEVEL[d["contributionLevel"]]} for d in w["contributionDays"]]
            for w in cal["weeks"]]


def demo():
    random.seed(1)
    end = dt.date(2026, 11, 11)
    start = end - dt.timedelta(days=364)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # domingo
    weeks, d = [], start
    while d <= end:
        if not weeks or len(weeks[-1]) == 7:
            weeks.append([])
        c = random.choice([0, 0, 0, 1, 2, 3, 5, 8, 13])
        weeks[-1].append({"date": d.isoformat(), "count": c,
                          "level": 0 if c == 0 else min(4, 1 + c // 4)})
        d += dt.timedelta(days=1)
    return weeks


def shade(color, k):
    return "#" + "".join(f"{round(int(color[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def day(iso):
    d = dt.date.fromisoformat(iso)
    return f"{MONTHS[d.month - 1]} {d.day}"


def span(a, b):
    return day(a) if a == b else f"{day(a)} \u2013 {day(b)}"


def streaks(days):
    """(racha más larga, racha actual) como (días, rango). Hoy en cero no rompe la racha."""
    runs, run = [], []
    for d in days:
        if d["count"]:
            run.append(d["date"])
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    best = max(runs, key=len, default=[])
    tail = {d["date"] for d in days[-2:]}
    now = runs[-1] if runs and runs[-1][-1] in tail else []
    return [(len(r), span(r[0], r[-1]) if r else "\u2014") for r in (best, now)]


def render(weeks, theme):
    t = THEMES[theme]
    # la primera semana puede venir incompleta: se usa el día real de la semana
    cells = [(w, (dt.date.fromisoformat(d["date"]).weekday() + 1) % 7, d)
             for w, week in enumerate(weeks) for d in week]
    days = [c[2] for c in cells]
    n, peak = len(weeks), max(d["count"] for d in days) or 1
    top_day = max(days, key=lambda d: d["count"])

    def height(c):
        return .4 + (c / peak) ** .85 * (TALL - .4) if c else .16

    def flat(x, y):
        return x * CS - y * SN, (x * SN + y * CS) * SE

    ys = [flat(x, y)[1] - height(d["count"]) * CE for x, y, d in cells]
    x0, x1 = flat(0, 7)[0], flat(n, 0)[0]
    y0, y1 = min(ys), flat(n, 7)[1] + .6
    s = min((W - 24) / (x1 - x0), (H - 34) / (y1 - y0))
    ox, oy = (W - (x1 - x0) * s) / 2 - x0 * s, 10 - y0 * s

    def pt(x, y):
        a, b = flat(x, y)
        return ox + a * s, oy + b * s

    label = f"{sum(d['count'] for d in days):,} contributions in the last year, as a 3D skyline"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'font-family="{FONT}" role="img" aria-label="{label}"><title>{label}</title><style>{CSS}</style>']
    if t["stars"]:
        rnd = random.Random(11)
        for _ in range(110):
            o.append(f'<g opacity="{rnd.uniform(.2, .75):.2f}"><circle class="s" cx="{rnd.uniform(4, W - 4):.0f}" '
                     f'cy="{rnd.uniform(4, H - 4):.0f}" r="{rnd.uniform(.5, 1.4):.1f}" fill="#fff" '
                     f'style="animation-duration:{rnd.uniform(2.5, 7):.1f}s;animation-delay:-{rnd.uniform(0, 7):.1f}s"/></g>')

    half, slope = CELL * CS * s, SE  # medio ancho del rombo y pendiente de sus lados
    for x, y, d in sorted(cells, key=lambda c: c[0] + c[1]):
        cx, cy = pt(x + .5, y + .5)
        h = height(d["count"]) * CE * s
        color = t["gold"] if d is top_day and d["count"] else t["levels"][d["level"]]
        q = half * slope
        lid = f"M{cx:.1f} {cy - h - q:.1f}l{half:.1f} {q:.1f}l{-half:.1f} {q:.1f}l{-half:.1f} {-q:.1f}z"
        if not d["count"]:  # día vacío: losa fija
            o.append(f'<path fill="{shade(color, .8)}" d="M{cx - half:.1f} {cy - h:.1f}v{h:.1f}l{half:.1f} {q:.1f}'
                     f'l{half:.1f} {-q:.1f}v{-h:.1f}z"/><path fill="{color}" d="{lid}"/>')
            continue
        wait = f"animation-delay:{x / n * 1.6 + y * .03:.2f}s"
        # cada cara es un rectángulo inclinado, así puede crecer desde el suelo
        o.append(f'<g transform="matrix(1 {slope:.4f} 0 1 {cx - half:.1f} {cy:.1f})">'
                 f'<rect class="f" style="{wait}" y="{-h:.1f}" width="{half:.1f}" height="{h:.1f}" fill="{shade(color, .8)}"/></g>'
                 f'<g transform="matrix(1 {-slope:.4f} 0 1 {cx:.1f} {cy + q:.1f})">'
                 f'<rect class="f" style="{wait}" y="{-h:.1f}" width="{half:.1f}" height="{h:.1f}" fill="{shade(color, .6)}"/></g>'
                 f'<path class="p" style="{wait};--h:{h:.1f}px" fill="{color}" d="{lid}"/>')

    firsts = [int(week[0]["date"][5:7]) for week in weeks]
    marks = [w for w in range(n) if w == 0 or firsts[w] != firsts[w - 1]]
    if len(marks) > 1 and marks[1] - marks[0] < 3:  # el primer mes casi no se ve
        marks.pop(0)
    for w in marks:
        mx, my = pt(w + .5, 7.4)
        o.append(f'<text x="{mx - 6:.0f}" y="{my + 14:.0f}" text-anchor="end" font-size="14" '
                 f'fill="{t["muted"]}">{MONTHS[firsts[w] - 1]}</text>')

    def stat(x, y, anchor, name, value, unit, sub, color):
        o.append(f'<g text-anchor="{anchor}"><text x="{x}" y="{y}" font-size="17" fill="{t["muted"]}">{name}</text>'
                 f'<text x="{x}" y="{y + 46}" font-size="46" font-weight="700" letter-spacing="-1" fill="{color}">{value}'
                 f'<tspan font-size="18" font-weight="400" letter-spacing="0" fill="{t["text"]}" dx="7">{unit}</tspan></text>'
                 f'<text x="{x}" y="{y + 70}" font-size="15" fill="{t["muted"]}">{sub}</text></g>')

    def unit(v, word):
        return word if v == 1 else word + "s"

    total = sum(d["count"] for d in days)
    (ln, lr), (cn, cr) = streaks(days)
    stat(W - 12, 34, "end", "Last 12 months", f"{total:,}", unit(total, "contribution"),
         f"{sum(1 for d in days if d['count'])} active days", t["text"])
    stat(W - 12, 146, "end", "Brightest day", top_day["count"], unit(top_day["count"], "contribution"),
         day(top_day["date"]), t["gold"])
    stat(12, H - 200, "start", "Longest streak", ln, unit(ln, "day"), lr, t["text"])
    stat(12, H - 88, "start", "Current streak", cn, unit(cn, "day"), cr, t["text"])
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    data = demo() if sys.argv[1] == "--demo" else fetch(sys.argv[1])
    os.makedirs(sys.argv[2], exist_ok=True)
    for theme, name in (("dark", "skyline-dark.svg"), ("light", "skyline.svg")):
        with open(os.path.join(sys.argv[2], name), "w") as f:
            f.write(render(data, theme))
