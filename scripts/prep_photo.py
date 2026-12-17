"""Remove a portrait background and prepare a high-contrast grayscale source."""

from __future__ import annotations

import sys
import json
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse

import cv2
import numpy as np
from PIL import Image
import requests
from rembg import remove


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if len(sys.argv) > 2:
        raise SystemExit("Usage: python scripts/prep_photo.py [path/to/photo.jpg|avatar URL]")
    if len(sys.argv) == 2:
        source_arg = sys.argv[1]
    else:
        profile = json.loads((ROOT / "scripts" / "profile.json").read_text(encoding="utf-8"))
        source_arg = profile["avatar_url"]
    if urlparse(source_arg).scheme in {"http", "https"}:
        response = requests.get(source_arg, timeout=30, headers={"User-Agent": "profile-readme-art/1.0"})
        response.raise_for_status()
        source_image = Image.open(BytesIO(response.content))
    else:
        source_image = Image.open(Path(source_arg))
    rgba = remove(source_image.convert("RGBA"))
    rgba.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
    terminal_bg = Image.new("RGBA", rgba.size, (13, 17, 23, 255))
    terminal_bg.alpha_composite(rgba)
    gray = cv2.cvtColor(np.asarray(terminal_bg.convert("RGB")), cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast = clahe.apply(gray)
    output = ROOT / "source-prepped.png"
    Image.fromarray(contrast).save(output)
    print(f"Prepared portrait saved to {output}")


if __name__ == "__main__":
    main()
