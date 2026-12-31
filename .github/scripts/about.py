"""Genera la frase de presentación del README (oscuro y claro) como SVG fijo.

Uso: python3 .github/scripts/about.py <Montserrat[wght].ttf> assets
Las palabras entre *asteriscos* van resaltadas.
"""
import os
import sys

sys.dont_write_bytecode = True
from sky import Face  # noqa: E402

LINES = ["*Always* *striving* *to* *outdo* *myself.*",
         "I love creating *efficient,* *outstanding* solutions",
         "with the *best* *possible* *experience.*"]
SIZE, LEAD = 16, 26
THEMES = {"dark": ("#ffffff", "#8b949e"), "light": ("#1f2328", "#6a737d")}


def main(font, out):
    face = Face(font, 500)
    label = " ".join(LINES).replace("*", "")
    rows, width = [], 0
    for text in LINES:
        face.text(text.replace("*", ""), SIZE, 0, 0)
        width = max(width, face.parts[-1][3] - face.parts[0][2])
    for i, text in enumerate(LINES):
        face.text(text.replace("*", ""), SIZE, width / 2 + 1, LEAD * (i + 1) - 7)
        rows.append((text.split(), face.parts))
    w, h = round(width) + 2, LEAD * len(LINES) + 2
    for theme, (strong, soft) in THEMES.items():
        ink = {True: "", False: ""}
        for words, parts in rows:
            letters = iter(parts)
            for word in words:
                ink[word.startswith("*")] += "".join(next(letters)[1] for _ in word.strip("*"))
                next(letters, None)  # el espacio
        with open(os.path.join(out, f"about-{theme}.svg"), "w") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
                    f'aria-label="{label}"><title>{label}</title><path fill="{soft}" d="{ink[False]}"/>'
                    f'<path fill="{strong}" d="{ink[True]}"/></svg>')


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
