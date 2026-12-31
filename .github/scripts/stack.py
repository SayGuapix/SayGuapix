"""Genera los paneles de tecnologías del README (oscuro y claro).

Uso: python3 .github/scripts/stack.py <Montserrat[wght].ttf> assets
Para agregar una: guarda su logo en icons/stack/<archivo>.svg y súmala a su grupo.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
from sky import Face  # noqa: E402

GROUPS = [
    ("frontend", "Frontend", [
        ("typescript", "TypeScript"), ("javascript", "JavaScript"), ("react", "React"),
        ("nextjs", "Next.js"), ("tailwind", "Tailwind"), ("vite", "Vite"),
        ("html", "HTML"), ("css", "CSS"), ("tauri", "Tauri")]),
    ("backend", "Backend & Data", [
        ("python", "Python"), ("fastapi", "FastAPI"), ("java", "Java"),
        ("csharp", "C#"), ("cplusplus", "C++"), ("postgresql", "PostgreSQL"),
        ("mysql", "MySQL"), ("mongodb", "MongoDB"), ("firebase", "Firebase")]),
    ("tools", "Tools", [
        ("git", "Git"), ("github", "GitHub"), ("actions", "Actions"),
        ("docker", "Docker"), ("supabase", "Supabase"), ("vscode", "VS Code"),
        ("figma", "Figma"), ("jira", "Jira"), ("claude", "Claude")]),
]
W, PAD, TOP, CELL_H, COLS, ICON, LOOP = 272, 12, 50, 78, 3, 30, 14
THEMES = {
    "dark": {"title": "#ffffff", "name": "#9aa4b1", "ink": "#fff", "fill": .035, "line": .13, "tile": .1},
    "light": {"title": "#1f2328", "name": "#59636e", "ink": "#1f2328", "fill": .025, "line": .15, "tile": .07},
}
# logos casi negros que no se verían sobre fondo oscuro
DARK_INK = {"github": "#fff", "mysql": "#5fb0d3"}
ICONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", "stack")


def css(tile):
    """Una luz suave recorre los paneles, tecnología por tecnología."""
    return (f".l{{opacity:0;animation:l {LOOP}s ease-in-out infinite}}@keyframes l{{0%,9%,100%{{opacity:0}}3.5%{{opacity:{tile}}}}}"
            f".u{{transform-box:fill-box;transform-origin:center;animation:u {LOOP}s ease-in-out infinite}}"
            f"@keyframes u{{0%,9%,100%{{transform:none}}3.5%{{transform:translateY(-3px) scale(1.12)}}}}"
            f"@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}")


def logo(name, cx, cy, theme):
    with open(os.path.join(ICONS, f"{name}.svg")) as f:
        src = f.read()
    w, h = map(float, re.search(r'viewBox="0 0 (\S+) (\S+)"', src).groups())
    k = ICON / max(w, h)
    body = src[src.index(">") + 1:src.rindex("</svg>")]
    if theme == "dark" and name in DARK_INK:
        body = re.sub(r'fill="#[0-9a-f]+"', f'fill="{DARK_INK[name]}"', body)
    # HTML y CSS traen su rótulo en negro, sin color propio: en oscuro va blanco
    fill = ' fill="#fff"' if theme == "dark" and name in ("html", "css") else ""
    return f'<g transform="translate({cx - w * k / 2:.1f} {cy - h * k / 2:.1f}) scale({k:.4f})"{fill}>{body}</g>'


def main(font, out):
    semi, medium = Face(font, 600), Face(font, 500)
    cell = (W - PAD * 2) / COLS
    for g, (file, title, items) in enumerate(GROUPS):
        h = TOP + -(-len(items) // COLS) * CELL_H + 8
        semi.text(title, 15, 0, 0)
        width = semi.parts[-1][3] - semi.parts[0][2]
        head = semi.text(title, 15, 20 + width / 2, 31)[0]
        label = f"{title}: " + ", ".join(i[1] for i in items)
        label = label.replace("&", "&amp;")
        for theme, t in THEMES.items():
            body = ""
            for i, (name, text) in enumerate(items):
                x, y = PAD + (i % COLS) * cell, TOP + i // COLS * CELL_H
                wait = f'style="animation-delay:{2 + g * 2.7 + i * .3:.1f}s"'
                body += (f'<rect class="l" {wait} x="{x + 2:.1f}" y="{y}" width="{cell - 4:.1f}" height="{CELL_H - 4}" rx="10" fill="{t["ink"]}"/>'
                         f'<g class="u" {wait}>{logo(name, x + cell / 2, y + 27, theme)}</g>'
                         f'<path fill="{t["name"]}" d="{medium.text(text, 11.5, x + cell / 2, y + 62)[0]}"/>')
            with open(os.path.join(out, f"stack-{file}-{theme}.svg"), "w") as f:
                f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" '
                        f'aria-label="{label}"><title>{label}</title><style>{css(t["tile"])}</style>'
                        f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="14" fill="{t["ink"]}" fill-opacity="{t["fill"]}" '
                        f'stroke="{t["ink"]}" stroke-opacity="{t["line"]}"/><path fill="{t["title"]}" d="{head}"/>{body}</svg>')


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
