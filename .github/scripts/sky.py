"""Genera el cielo estrellado del README (encabezado y cierre, oscuro y claro).

Uso: pip install fonttools
     python3 .github/scripts/sky.py <Montserrat[wght].ttf> assets
Solo hay que correrlo si cambia el texto o el diseño; los SVG quedan en assets/.
El texto se convierte en trazos para que se vea igual en cualquier equipo.
"""
import math
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

TITLE = "Hey, I'm Sant\u0131ago"  # la i va sin punto: su punto es el ala
LINES = ["Full Stack Software Developer - Student"]
W, H, FOOT = 800, 380, 170
BASE = 188  # altura del título
SPLIT = 286  # el banner se corta aquí: la franja de abajo lleva los botones (links.py)
# Ala que hace de punto de la i. Origen: centro del palo, en su borde superior.
WING = ("M135 -256L131 -259L126 -262L110 -262L96 -260L80 -254L57 -240L32 -223L-5 -202L-39 -175L-57 -165L-65 -158L-70 -152L-77 -141L-83 -128L-84 -121L-83 -101L-82 -95L-71 -74L-66 -67L-53 -58L-26 -50L22 -50L39 -53L52 -58L62 -60L70 -66L84 -78L87 -82L88 -87L87 -92L84 -96L76 -102L53 -107L52 -110L59 -117L99 -143L113 -157L115 -162L115 -170L113 -174L111 -176L107 -177L99 -177L82 -173L81 -174L84 -178L108 -195L123 -209L132 -219L139 -230L140 -235L140 -248Z")
SEED, FOOT_SEED = 67, 109  # definen el cielo y de dónde sale la onda
# entrada: Hey aparece al centro, se corre a la izquierda y se escribe el resto
SLIDE, TYPE, KEY = .95, 1.42, .05
MORPH = 1.4  # segundo en que el ! termina de volverse coma
CYCLE = 12  # segundos entre una onda de luz y la siguiente


class Face:
    def __init__(self, path, weight):
        self.font = instantiateVariableFont(TTFont(path), {"wght": weight})
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def text(self, s, size, cx, y, track=0):
        """Texto centrado en cx. Devuelve (path, {caracter: (x_centro, y_superior)}).

        En self.parts quedan los trazos por letra: (caracter, path, x_inicio, x_fin).
        """
        self.parts = []
        k = size / self.upm
        adv = [self.glyphs[self.cmap[ord(c)]].width * k + track for c in s]
        x, d, pos = cx - (sum(adv) - track) / 2, [], {}
        for c, a in zip(s, adv):
            g = self.glyphs[self.cmap[ord(c)]]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            d.append(pen.getCommands())
            self.parts.append((c, d[-1], x, x + a))
            box = BoundsPen(self.glyphs)
            g.draw(box)
            if box.bounds:
                x0, _, x1, y1 = box.bounds
                pos[c] = (x + (x0 + x1) / 2 * k, y - y1 * k)
            x += a
        return "".join(d), pos


def box(d):
    """Caja (x0, y0, x1, y1) de un path de fontTools."""
    from fontTools.svgLib.path import parse_path
    pen = BoundsPen(None)
    parse_path(d, pen)
    return pen.bounds


CSS = f"""
.s{{fill:#fff;animation:tw 2s ease-in-out infinite alternate}}
@keyframes tw{{from{{opacity:1}}to{{opacity:.1}}}}
.w{{opacity:var(--o);transform-box:fill-box;transform-origin:center;animation:wa {CYCLE}s ease-out infinite}}
@keyframes wa{{0%,5%,100%{{opacity:var(--o);transform:none}}1.5%{{opacity:1;transform:scale(1.8)}}}}
.h{{transform-box:fill-box;transform-origin:center;animation:po .5s cubic-bezier(.2,1.5,.4,1) .3s backwards}}
@keyframes po{{from{{opacity:0;transform:scale(.3)}}}}
.l{{animation:sl .42s cubic-bezier(.7,0,.15,1) {SLIDE}s backwards}}
@keyframes sl{{from{{transform:translateX(var(--x))}}}}
.k,.o{{opacity:0;transform-box:fill-box;animation:ko {MORPH}s linear}}
.k{{transform-origin:50% 100%;animation-name:kk}}
@keyframes kk{{0%,{SLIDE / MORPH:.0%}{{opacity:1;transform:none;animation-timing-function:cubic-bezier(.6,0,.9,.5)}}89%{{opacity:1;transform:translateY(var(--y)) scaleY(.12)}}89.1%,100%{{opacity:0}}}}
@keyframes ko{{0%,89%{{opacity:1}}89.1%,100%{{opacity:0}}}}
.q{{transform-box:fill-box;transform-origin:50% 0;animation:kq {MORPH}s cubic-bezier(.2,1.6,.4,1)}}
@keyframes kq{{0%,84%{{opacity:0;transform:scaleY(.55)}}84.1%{{opacity:1;transform:scaleY(.55)}}100%{{opacity:1;transform:none}}}}
.y{{animation:ty {KEY}s step-end backwards}}
@keyframes ty{{from{{opacity:0}}}}
.v{{animation:sw .55s cubic-bezier(.4,0,.2,1) backwards}}
@keyframes sw{{from{{transform:translateX(-680px)}}}}
.a{{transform-box:fill-box;transform-origin:15% 90%;animation:la .9s cubic-bezier(.16,1,.3,1) {TYPE + 13 * KEY:.2f}s backwards,fl 5s ease-in-out 4s infinite}}
@keyframes la{{from{{opacity:0;transform:translate(-10px,-26px) rotate(-35deg)}}}}
@keyframes fl{{0%,24%,100%{{transform:none}}6%,18%{{transform:rotate(-16deg)}}12%{{transform:rotate(6deg)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


def mulberry32(seed):
    """El mismo generador del componente GitHubSky: misma semilla, mismo cielo."""
    m = 0xFFFFFFFF
    t = seed & m

    def rand():
        nonlocal t
        t = (t + 0x6D2B79F5) & m
        r = ((t ^ (t >> 15)) * (1 | t)) & m
        r ^= (r + (((r ^ (r >> 7)) * (61 | r)) & m)) & m
        return ((r ^ (r >> 14)) & m) / 4294967296
    return rand


def stars(seed, n, w, h, view=None):
    """Campo de GitHubSky. La onda de luz nace donde iría la estrella real."""
    rand, field = mulberry32(seed), []
    real = int(rand() * n)
    for i in range(n):
        margin = .18 if i == real else .04
        x, y = (margin + rand() * (1 - margin * 2) for _ in range(2))
        a, b, speed, phase = rand(), rand(), .35 + rand() * 1.1, rand()
        field.append((x, y, .7 + a * 1.4, .15 + b * .45, speed, phase))
    rx, ry = field.pop(real)[:2]
    out = []
    vx, vy, vw, vh = view or (0, 0, w, h)
    for x, y, size, base, speed, phase in field:
        if not (vx - 6 < x * w < vx + vw + 6 and vy - 6 < y * h < vy + vh + 6):
            continue
        half = .5 / speed  # medio ciclo del seno original
        wave = math.hypot(x - rx, y - ry) / .55 + .5  # cuándo la alcanza la onda
        glow = (f'<circle cx="{x * w:.1f}" cy="{y * h:.1f}" r="{size * 1.7:.1f}" fill="#fff" opacity=".14"/>'
                if size > 1.6 else "")
        out.append(f'<g class="w" style="--o:{min(1, base * 1.35):.2f};animation-delay:{wave:.2f}s">'
                   f'<g class="s" style="animation-duration:{half:.2f}s;animation-delay:-{phase * half * 2:.2f}s">'
                   f'<circle cx="{x * w:.1f}" cy="{y * h:.1f}" r="{size * .6:.2f}"/>{glow}</g></g>')
    return "".join(out)


def frame(h, theme, label, body, sky, ending=False, view=None):
    """Oscuro: el cielo se desvanece hacia la página. Claro: panel redondeado."""
    dark = theme == "dark"
    x, y, w, vh = view or (0, 0, W, h)  # trozo de la escena que se muestra
    mask = ('<linearGradient id="v" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".2"/><stop offset=".2" stop-color="#fff"/>'
            '<stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".2"/></linearGradient>'
            f'<mask id="k"><rect width="{W}" height="{h}" fill="url(#v)"/></mask>') if dark else (
            f'<clipPath id="k"><rect width="{W}" height="{h}" rx="14"/></clipPath>')
    use = 'mask="url(#k)"' if dark else 'clip-path="url(#k)"'
    # en oscuro el resplandor termina en transparente para que no se vea ningún borde
    glow = (('.5', '.5', '#0d1117" stop-opacity="0') if dark else ('1' if ending else '0', '.8', '#0d1117'))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{vh}" viewBox="{x} {y} {w} {vh}" '
            f'role="img" aria-label="{label}"><title>{label}</title><style>{CSS}</style><defs>{mask}'
            f'<radialGradient id="n" cx=".5" cy="{glow[0]}" r="{glow[1]}"><stop stop-color="{'#262e39' if dark else '#39424f'}"/>'
            f'<stop offset=".5" stop-color="{'#171d26' if dark else '#1a2029'}"/><stop offset="1" stop-color="{glow[2]}"/></radialGradient>'
            f'</defs><g {use}><rect width="{W}" height="{h}" fill="url(#n)"/>{sky}</g>{body}</svg>')


def main(font, out):
    bold, medium = Face(font, 700), Face(font, 500)
    _, pos = bold.text(TITLE, 68, W / 2, BASE, -1)
    ix, iy = pos["\u0131"]
    parts, n = bold.parts, len("Hey,")
    hey, comma = "".join(p[1] for p in parts[:3]), parts[3][1]
    # el ! va sobre la coma: su punto coincide con la cabeza de la coma
    bold.text("!", 68, pos[","][0], BASE)
    bar, dot = sorted(("M" + c for c in bold.parts[0][1].split("M")[1:]), key=len, reverse=True)
    if box(bar)[3] > box(dot)[3]:
        bar, dot = dot, bar
    shift = W / 2 - (parts[0][2] + box(dot)[2]) / 2
    drop = box(dot)[3] - box(bar)[3] - 2
    typed, caret, at = "", [(0, parts[n - 1][3])], TYPE
    for c, d, _, end in parts[n:]:
        if d:
            typed += f'<path class="y" style="animation-delay:{at:.2f}s" d="{d}"/>'
            at += KEY
            caret.append((at - TYPE, end))
    # el cursor salta de letra en letra, parpadea una vez y desaparece
    length = at - TYPE + .6
    steps = "".join(f"{t / length * 100:.1f}%{{opacity:1;transform:translateX({x - W / 2:.1f}px)}}" for t, x in caret)
    last = caret[-1][1] - W / 2
    steps += "".join(f"{(at - TYPE + t) / length * 100:.1f}%{{opacity:{o};transform:translateX({last:.1f}px)}}"
                     for t, o in ((.2, 0), (.38, 1), (.59, 0)))
    title = (f'<style>@keyframes ca{{{steps}}}</style><g fill="#fff"><g class="l" style="--x:{shift:.1f}px">'
             f'<g class="h"><path d="{hey}"/><path class="k" style="--y:{drop:.1f}px" d="{bar}"/><path class="o" d="{dot}"/></g>'
             f'<path class="q" d="{comma}"/></g>{typed}</g>'
             f'<rect x="{W / 2 + 3:.0f}" y="{BASE - 54}" width="4" height="62" rx="2" fill="#9aa4b1" opacity="0" '
             f'style="animation:ca {length:.2f}s step-end {TYPE}s"/>')
    # barrido: una máscara de borde suave descubre el subtítulo de izquierda a derecha
    subs = "".join(
        f'<linearGradient id="z"><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'</linearGradient><mask id="u{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
        f'<rect class="v" style="animation-delay:{at + i * .15:.2f}s" x="120" y="0" width="680" height="{H}" fill="url(#z)"/></mask>'
        f'<path mask="url(#u{i})" fill="#9aa4b1" d="{medium.text(s, 21, W / 2, BASE + 48 + i * 32)[0]}"/>'
        for i, s in enumerate(LINES))
    wing = f'<g transform="translate({ix:.1f} {iy + 1:.1f}) scale(.094)"><path class="a" fill="#fff" d="{WING}"/></g>'
    body = title + subs + wing
    top = (0, 0, W, SPLIT)
    sky = stars(SEED, 220, W, H, top)
    foot = stars(FOOT_SEED, 110, W, FOOT)
    label = TITLE.replace("\u0131", "i") + ". " + ". ".join(LINES) + "."
    label = label.replace("'", "&#39;")
    for theme in ("dark", "light"):
        for name, svg in (("sky-header", frame(H, theme, label, body, sky, view=top)),
                          ("sky-footer", frame(FOOT, theme, "Night sky", "", foot, True))):
            with open(os.path.join(out, f"{name}-{theme}.svg"), "w") as f:
                f.write(svg)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
