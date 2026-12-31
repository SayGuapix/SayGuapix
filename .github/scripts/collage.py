"""Une las capturas de los temas del portafolio en franjas diagonales.

Uso: python3 .github/scripts/collage.py assets/Portfolio.webp <captura1> <captura2> ...
Las capturas van de izquierda a derecha y deben tener la misma distribución.
"""
import sys

from PIL import Image, ImageDraw

W, H, SLANT, S = 1648, 824, 150, 2


def fit(path):
    img = Image.open(path).convert("RGB")
    k = max(W / img.width, H / img.height)
    return img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS).crop((0, 0, W, H))


def main(out, paths):
    first, *rest = map(fit, paths)
    edges = [W * k / len(paths) for k in range(1, len(paths))]
    for img, e in zip(rest, edges):
        a, b = (e + SLANT / 2) * S, (e - SLANT / 2) * S
        mask = Image.new("L", (W * S, H * S), 0)
        ImageDraw.Draw(mask).polygon([(a, 0), (W * S, 0), (W * S, H * S), (b, H * S)], fill=255)
        first.paste(img, (0, 0), mask.resize((W, H), Image.LANCZOS))
    first.save(out, quality=88, method=6)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
