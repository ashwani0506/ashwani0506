"""Convert source-prepped.png into a compact, color-tinted ASCII portrait SVG."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
RAMP = "  .,:;irsXA253hMHGS#9B&@"
COLS = 78
ROWS = 43
CHAR_W = 10
LINE_H = 12
INK = ("#6e7681", "#79c0ff", "#c9d1d9")


def main() -> None:
    source = ROOT / "source-prepped.png"
    if not source.exists():
        raise SystemExit("Missing source-prepped.png. Run scripts/prep_photo.py first.")
    image = Image.open(source).convert("L")
    image = ImageOps.fit(image, (COLS, ROWS), method=Image.Resampling.LANCZOS, centering=(0.5, 0.44))
    pixels = image.load()
    width = COLS * CHAR_W + 36
    height = ROWS * LINE_H + 36
    defs = []
    text_rows = []
    for y in range(ROWS):
        values = [int(pixels[x, y]) for x in range(COLS)]
        row = "".join(RAMP[min(len(RAMP) - 1, value * len(RAMP) // 256)] for value in values)
        clip_id = f"row-{y}"
        delay = y * 0.04
        defs.append(
            f'<clipPath id="{clip_id}"><rect x="18" y="{y * LINE_H + 18}" width="{COLS * CHAR_W}" height="{LINE_H}">'
            f'<animate attributeName="width" from="0" to="{COLS * CHAR_W}" dur="1.2s" begin="{delay:.3f}s" fill="freeze"/></rect></clipPath>'
        )
        chunks = []
        start = 0
        while start < COLS:
            value = values[start]
            tone = 0 if value < 72 else 1 if value < 168 else 2
            end = start + 1
            while end < COLS:
                next_value = values[end]
                next_tone = 0 if next_value < 72 else 1 if next_value < 168 else 2
                if next_tone != tone:
                    break
                end += 1
            chunks.append(f'<tspan fill="{INK[tone]}">{escape(row[start:end])}</tspan>')
            start = end
        text_rows.append(
            f'<text x="18" y="{(y + 1) * LINE_H + 10}" clip-path="url(#{clip_id})">{"".join(chunks)}</text>'
        )
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Animated ASCII portrait">
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="12" fill="#0d1117" stroke="#30363d"/>
<defs>{''.join(defs)}</defs>
<g font-family="monospace" font-size="10.5" xml:space="preserve">{''.join(text_rows)}</g>
</svg>'''
    (ROOT / "avi-ascii.svg").write_text(svg, encoding="utf-8")
    print("Rendered avi-ascii.svg")


if __name__ == "__main__":
    main()
