"""Convert source-prepped.png into a row-by-row animated monochrome ASCII SVG."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
RAMP = " .`:-=+*cs#%@"
COLS = 96
ROWS = 53
CHAR_W = 9
LINE_H = 10


def main() -> None:
    source = ROOT / "source-prepped.png"
    if not source.exists():
        raise SystemExit("Missing source-prepped.png. Run scripts/prep_photo.py first.")
    image = Image.open(source).convert("L")
    image = ImageOps.fit(image, (COLS, ROWS), method=Image.Resampling.LANCZOS, centering=(0.5, 0.42))
    pixels = image.load()
    lines = []
    for y in range(ROWS):
        row = "".join(RAMP[min(len(RAMP) - 1, int(pixels[x, y] / 256 * len(RAMP)))] for x in range(COLS))
        lines.append(row)

    width = COLS * CHAR_W + 40
    height = ROWS * LINE_H + 42
    defs = []
    text_rows = []
    for y, row in enumerate(lines):
        clip_id = f"row-{y}"
        delay = y * 0.045
        defs.append(
            f'<clipPath id="{clip_id}"><rect x="18" y="{y * LINE_H + 24}" width="{COLS * CHAR_W}" height="{LINE_H}">'
            f'<animate attributeName="width" from="0" to="{COLS * CHAR_W}" dur="1.35s" begin="{delay:.3f}s" fill="freeze"/></rect></clipPath>'
        )
        text_rows.append(
            f'<text x="18" y="{(y + 1) * LINE_H + 18}" clip-path="url(#{clip_id})">{escape(row)}</text>'
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Animated monochrome ASCII portrait">
<rect width="100%" height="100%" rx="10" fill="#0d1117"/>
<text x="18" y="17" fill="#8b949e" font-family="monospace" font-size="10">ashwani@github:~$ portrait --ascii</text>
<defs>{''.join(defs)}</defs>
<g fill="#c9d1d9" font-family="monospace" font-size="10" xml:space="preserve">{''.join(text_rows)}</g>
</svg>'''
    (ROOT / "avi-ascii.svg").write_text(svg, encoding="utf-8")
    print("Rendered avi-ascii.svg")


if __name__ == "__main__":
    main()
