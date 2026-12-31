"""Genera los botones de contacto, que forman la parte inferior del banner del README.

Uso: python3 .github/scripts/links.py <Montserrat[wght].ttf> assets
"""
import os
import re
import sys

sys.dont_write_bytecode = True
from sky import H as HEAD, SEED, SPLIT, W, Face, frame, stars  # noqa: E402

H, LOOP = 38, 7  # alto del botón y segundos entre un gesto y el siguiente
SCALE, GAP, MIDDLE = 1.25, 12, 326  # tamaño, separación y altura de los botones en el banner
CSS = """
.sh{{animation:sh {loop}s ease-in-out {gest}s infinite}}
@keyframes sh{{0%{{transform:none}}14%,100%{{transform:translateX({far}px)}}}}
.pop,.tilt{{transform-box:fill-box;transform-origin:center;animation:pop {loop}s ease-in-out {gest}s infinite}}
@keyframes pop{{0%,16%,100%{{transform:none}}4%{{transform:scale(1.2)}}8%{{transform:scale(.94)}}12%{{transform:scale(1.05)}}}}
.tilt{{animation-name:tilt}}
@keyframes tilt{{0%,18%,100%{{transform:none}}3%{{transform:translateY(-2px) rotate(-12deg)}}7%{{transform:translateY(-2px) rotate(10deg)}}11%{{transform:rotate(-6deg)}}15%{{transform:rotate(3deg)}}}}
#alas,#contorno{{transform-box:fill-box;transform-origin:100% 60%;animation:flap {loop}s ease-in-out {gest}s infinite}}
@keyframes flap{{0%,20%,100%{{transform:none}}4%,12%{{transform:rotate(14deg)}}8%,16%{{transform:rotate(-7deg)}}}}
#lengua{{transform-box:fill-box;transform-origin:20% 0;animation:len {loop}s ease-in-out {gest}s infinite}}
@keyframes len{{0%,20%,34%,100%{{transform:none}}2%,18%{{transform:scale(.1)}}23%{{transform:scale(1.6)}}26%{{transform:scale(1)}}30%{{transform:scale(1.6)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
"""


ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")


def icon(name, size, cls, theme):
    """Inserta un SVG de la carpeta icons/ centrado en el espacio del ícono."""
    path = os.path.join(ICONS, f"{name}.svg")
    if not os.path.exists(path):
        path = os.path.join(ICONS, f"{name}-{theme}.svg")
    with open(path) as f:
        src = f.read()
    box = re.search(r'viewBox="0 0 (\S+) (\S+)"', src)
    ratio = float(box[2]) / float(box[1])
    body = src[src.index(">") + 1:src.rindex("</svg>")].replace("\n", "")
    h = size * ratio
    return (f'<g class="{cls}"><svg x="{23 - size / 2:.1f}" y="{H / 2 - h / 2:.1f}" width="{size}" height="{h:.1f}" '
            f'viewBox="{box[0][9:-1]}" overflow="visible">{body}</svg></g>')


# archivo del enlace, texto, ícono, ancho del ícono, gesto
BUTTONS = [("linkedin", "LinkedIn", "linkedin", 18, "pop"), ("email", "Gmail", "gmail", 20, "tilt"),
           ("portfolio", "Portfolio", "portfolio", 28, "logo")]


def button(face, label, art, size, gesture, delay):
    """Devuelve (css, dibujo, ancho) de un botón con origen en (0, 0)."""
    face.text(label, 14, 0, 0)
    width = face.parts[-1][3] - face.parts[0][2]
    w = round(42 + width + 15)
    text = face.text(label, 14, 42 + width / 2, 24)[0]
    shape = f'x=".5" y=".5" width="{w - 1}" height="{H - 1}" rx="{(H - 1) / 2}"'
    art = (f'<defs><clipPath id="c"><rect {shape}/></clipPath><linearGradient id="g"><stop stop-color="#fff" stop-opacity="0"/>'
           f'<stop offset=".5" stop-color="#fff" stop-opacity=".28"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
           f'</linearGradient></defs><rect {shape} fill="#fff" fill-opacity=".08" stroke="#fff" stroke-opacity=".18"/>'
           f'<g clip-path="url(#c)"><g class="sh"><path d="M-44 0h28l-14 {H}h-28z" fill="url(#g)"/></g></g>'
           f'{icon(art, size, gesture, "dark")}<path fill="#f0f3f6" d="{text}"/>')
    return CSS.format(gest=delay, loop=LOOP, far=w + 60), art, w


def main(font, out):
    """La franja inferior del banner va en cinco trozos: cielo, tres botones y cielo.

    Un SVG solo admite un enlace, así que cada botón es su propia imagen con su
    pedazo de cielo. Puestas en fila, sin espacios, se ven como un solo banner.
    """
    face = Face(font, 600)
    made = [(name, label, *button(face, label, art, size, gesture, 4 + i * .5))
            for i, (name, label, art, size, gesture) in enumerate(BUTTONS)]
    wide = [round(m[4] * SCALE) + GAP for m in made]
    x = (W - sum(wide)) // 2
    pieces = [("left", "Night sky", "", "", 0, x)]
    for (name, label, css, art, w), size in zip(made, wide):
        inner = (f'<g transform="translate({x + (size - w * SCALE) / 2:.1f} {MIDDLE - H * SCALE / 2:.1f}) scale({SCALE})">{art}</g>')
        pieces.append((name, label, css, inner, x, size))
        x += size
    pieces.append(("right", "Night sky", "", "", x, W - x))
    for name, label, css, inner, left, size in pieces:
        view = (left, SPLIT, size, HEAD - SPLIT)
        for theme in ("dark", "light"):
            svg = frame(HEAD, theme, label, f"<style>{css}</style>{inner}" if css else "",
                        stars(SEED, 220, W, HEAD, view), view=view)
            with open(os.path.join(out, f"link-{name}-{theme}.svg"), "w") as f:
                f.write(svg)
        print(f"{name}: width=\"{size / W * 99.92:.3f}%\"")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
