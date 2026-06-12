"""Generate a Kente strip-cloth pattern for the News Feed background.

Recreates the black-ground cloth with yellow + cream pinstripes, pale-blue
bands, and small yellow downward-chevron motifs. Seamlessly tileable in both
directions. Saved to assets/ (source) and bosco/static/img/ (served).

    conda run -n wat python tools/make_kente_feed.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ASSET = ROOT / "assets" / "northern_kente_stripes.png"
STATIC = ROOT / "bosco" / "static" / "img" / "northern_kente_stripes.png"

W, H = 1200, 360
BLACK = (20, 20, 20)
YELLOW = (229, 178, 28)
CREAM = (222, 206, 168)
BLUE = (176, 198, 210)


def hline(d, y, h, color):
    d.rectangle([0, y, W, y + h - 1], fill=color)


def chevron(d, cx, cy):
    """A small yellow downward triangle with woven hatch lines."""
    d.polygon([(cx - 14, cy - 10), (cx + 14, cy - 10), (cx, cy + 10)], fill=YELLOW)
    d.line([(cx - 9, cy - 4), (cx + 9, cy - 4)], fill=BLACK, width=2)
    d.line([(cx - 5, cy + 2), (cx + 5, cy + 2)], fill=BLACK, width=2)


def build() -> Image.Image:
    img = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(img)

    # top cream pinstripes
    for y in (18, 26, 34):
        hline(d, y, 3, CREAM)
    # yellow bar
    hline(d, 48, 16, YELLOW)
    # cream pinstripes
    for y in (78, 86):
        hline(d, y, 3, CREAM)
    # pale-blue band bordered by yellow
    hline(d, 100, 4, YELLOW); hline(d, 104, 16, BLUE); hline(d, 120, 4, YELLOW)
    # black band with chevrons
    for x in range(100, W, 200):
        chevron(d, x, 162)
    # yellow bar
    hline(d, 212, 16, YELLOW)
    # cream pinstripes
    for y in (240, 248, 256):
        hline(d, y, 3, CREAM)
    # pale-blue band bordered by yellow
    hline(d, 270, 4, YELLOW); hline(d, 274, 16, BLUE); hline(d, 290, 4, YELLOW)
    # black band with offset chevrons
    for x in range(200, W, 200):
        chevron(d, x, 327)
    return img


def main() -> int:
    img = build()
    ASSET.parent.mkdir(parents=True, exist_ok=True)
    STATIC.parent.mkdir(parents=True, exist_ok=True)
    img.save(ASSET)
    img.save(STATIC)
    print(f"Wrote {ASSET}")
    print(f"Wrote {STATIC}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
