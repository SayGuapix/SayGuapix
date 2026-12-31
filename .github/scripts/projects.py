"""Genera las tarjetas de proyectos del README (oscuro y claro).

Uso: pip install fonttools pillow
     python3 .github/scripts/projects.py <Montserrat[wght].ttf> assets
La captura de cada proyecto sale de assets/<captura>.webp y queda dentro del SVG,
porque GitHub no deja que un SVG cargue otras imágenes.
"""
import base64
import io
import os
import sys

sys.dont_write_bytecode = True
from PIL import Image  # noqa: E402
import stack  # noqa: E402
from sky import Face  # noqa: E402

# archivo, nombre, captura, descripción, tecnologías, texto del enlace
# Van de dos en dos: las tarjetas de una misma fila quedan con la misma altura.
PROJECTS = [
    ("portfolio", "My Portfolio", "Portfolio",
     "My personal site, with four switchable themes, animations, and English and Spanish versions.",
     ["react", "vite", "tailwind"], "Live site"),
    ("cabitemplex", "Cabitemplex", "Cabitemplex",
     "Modern landing page for a finishing and remodeling company in Medell\u00edn.",
     ["react", "typescript", "vite", "tailwind"], "Live site"),
    ("limeverse", "LIME - LIMEVERSE", "Limeverse",
     "LIME's quick-access hub documenting how every system is built: the stack in use, the current design standard, "
     "copy-ready code and each project's structure. Includes a catalog of components, icons and typography, backend and "
     "common modules, and the ecosystem's coding standards.",
     ["nextjs", "react", "typescript", "tailwind"], "Details"),
    ("emeraldchat", "Emerald-CHAT", "EmeraldCHAT",
     "Real-time desktop messaging and channels over MQTT, with saved chats, channel creation and removal, advanced "
     "settings and account management. Built in my second semester of university.",
     ["csharp", "dotnet"], "GitHub"),
]
W, SHOT, PAD, LOOP = 412, 206, 18, 16
THEMES = {"dark": ("#ffffff", "#9aa4b1", "#fff", .035, .13), "light": ("#1f2328", "#59636e", "#1f2328", .025, .15)}


def screenshot(path):
    """Captura recortada a la proporción de la tarjeta, en base64."""
    img = Image.open(path).convert("RGB")
    w, h = W * 2, SHOT * 2
    if img.width / img.height < 1.3:  # ventana casi cuadrada: entera, sobre su propio fondo
        out = Image.new("RGB", (w, h), img.getpixel((4, img.height // 2)))
        img.thumbnail((w, h), Image.LANCZOS)
        out.paste(img, ((w - img.width) // 2, (h - img.height) // 2))
    else:
        k = max(w / img.width, h / img.height)
        out = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS).crop((0, 0, w, h))
    buf = io.BytesIO()
    out.save(buf, "WEBP", quality=80, method=6)
    return base64.b64encode(buf.getvalue()).decode()


def left(face, text, size, x, y):
    face.text(text, size, 0, 0)
    width = face.parts[-1][3] - face.parts[0][2]
    return face.text(text, size, x + width / 2, y)[0], width


def wrap(face, text, size, room):
    lines = [""]
    for word in text.split():
        test = f"{lines[-1]} {word}".strip()
        if left(face, test, size, 0, 0)[1] > room and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = test
    return lines


def main(font, out):
    semi, medium = Face(font, 600), Face(font, 500)
    stack.ICON = 18
    rows = [len(wrap(medium, project[3], 13, W - PAD * 2)) for project in PROJECTS]
    for n, (file, name, shot, about, tech, target) in enumerate(PROJECTS):
        H = SHOT + 78 + max(rows[n // 2 * 2:n // 2 * 2 + 2]) * 19
        data = screenshot(os.path.join(out, f"{shot}.webp"))
        lines = wrap(medium, about, 13, W - PAD * 2)
        for theme, (strong, soft, ink, fill, line) in THEMES.items():
            _, tw = left(medium, target, 12.5, 0, 0)
            tx = W - PAD - 14 - tw
            text = f'<path fill="{strong}" d="{left(semi, name, 17, PAD, SHOT + 30)[0]}"/>'
            text += f'<path fill="{soft}" d="{left(medium, target, 12.5, tx, SHOT + 29)[0]}"/>'
            text += (f'<path d="M{W - PAD - 8} {SHOT + 29}l7.500-7.500m-6 0h6v6" fill="none" stroke="{soft}" '
                     f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
            for i, row in enumerate(lines):
                text += f'<path fill="{soft}" d="{left(medium, row, 13, PAD, SHOT + 54 + i * 19)[0]}"/>'
            icons = "".join(stack.logo(t, PAD + 9 + i * 28, H - 21, theme) for i, t in enumerate(tech))
            shape = f'x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14"'
            css = (f".z{{transform-origin:50% 0;animation:z 14s ease-in-out -{n * 3}s infinite alternate}}@keyframes z{{to{{transform:scale(1.05)}}}}"
                   f".h{{animation:h {LOOP}s ease-in-out {3 + n * .5}s infinite}}@keyframes h{{0%{{transform:none}}9%,100%{{transform:translateX({W + 260}px)}}}}"
                   f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}")
            label = f"{name}. {about} {target}"
            with open(os.path.join(out, f"project-{file}-{theme}.svg"), "w") as f:
                f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
                        f'aria-label="{label}"><title>{label}</title><style>{css}</style><defs><clipPath id="r"><rect {shape}/></clipPath>'
                        f'<clipPath id="s"><rect width="{W}" height="{SHOT}"/></clipPath><linearGradient id="g"><stop stop-color="#fff" stop-opacity="0"/>'
                        f'<stop offset=".5" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
                        f'<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{ink}" fill-opacity="{fill}"/><g clip-path="url(#s)">'
                        f'<image class="z" width="{W}" height="{SHOT}" preserveAspectRatio="xMidYMin slice" href="data:image/webp;base64,{data}"/></g>'
                        f'<path d="M0 {SHOT}.5h{W}" stroke="{ink}" stroke-opacity="{line}"/>'
                        f'<path class="h" d="M-150 0h90l-60 {H}h-90z" fill="url(#g)"/></g>{text}{icons}'
                        f'<rect {shape} fill="none" stroke="{ink}" stroke-opacity="{line}"/></svg>')


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
