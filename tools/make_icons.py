"""Ikona e Lagjja nga mozaiku i markës (e njëjta si favicon-i i aplikacionit).
Gjeneron: ikonën iOS 1024 (pa alfa, pa cepa; iOS i rrumbullakos vetë), apple-touch-icon,
ikonat e manifestit dhe ikonat e Android.
Përdorimi: python3 tools/make_icons.py
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
BLUE = (36, 72, 216)
SHAPES = [  # (poligoni në kuadrat 64x64, ngjyra)
    ([(14, 17), (33, 12), (35, 30), (16, 36)], (255, 255, 255)),
    ([(39, 13), (52, 21), (50, 36), (40, 31)], (166, 182, 242)),
    ([(19, 41), (37, 35), (50, 41), (45, 52), (22, 52)], (242, 179, 61)),
]


def render(size, rounded=False, pad=0.0):
    S = 4  # supersampling
    N = size * S
    im = Image.new("RGB", (N, N), BLUE)
    d = ImageDraw.Draw(im)
    k = N * (1 - 2 * pad) / 64
    off = N * pad
    r = 1.5 * k  # gjysma e trashësisë së vijës (cepa të rrumbullakët)
    for pts, col in SHAPES:
        P = [(off + x * k, off + y * k) for x, y in pts]
        d.polygon(P, fill=col)
        d.line(P + [P[0]], fill=col, width=int(3 * k), joint="curve")
        for x, y in P:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    im = im.resize((size, size), Image.LANCZOS)
    if rounded:
        m = Image.new("L", (size * 4, size * 4), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=size * 4 * 0.2237, fill=255)
        m = m.resize((size, size), Image.LANCZOS)
        out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        out.paste(im, (0, 0), m)
        return out
    return im


def main():
    out = {
        ROOT / "ios/App/App/Assets.xcassets/AppIcon.appiconset/AppIcon-512@2x.png": render(1024, pad=0.1),
        ROOT / "www/apple-touch-icon.png": render(180, pad=0.1),
        ROOT / "www/icon-192.png": render(192, rounded=True, pad=0.1),
        ROOT / "www/icon-512.png": render(512, rounded=True, pad=0.1),
        ROOT / "www/icon-maskable-512.png": render(512, pad=0.2),
    }
    for p, im in out.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p, optimize=True)
        print(p.relative_to(ROOT), im.size, im.mode)


if __name__ == "__main__":
    main()
