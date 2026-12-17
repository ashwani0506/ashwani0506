"""Render the editable data in profile.json as an animated neofetch-like SVG."""

from __future__ import annotations

import json
import os
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
WIDTH = 900
LINE = 30


def main() -> None:
    profile = json.loads((ROOT / "scripts" / "profile.json").read_text(encoding="utf-8"))
    technology_groups = profile.get("technology_groups", {})
    highlights = profile.get("highlights", [])
    lines = [
        ("whoami", profile.get("name", "Developer"), "#79c0ff"),
        ("role", profile.get("role", ""), "#c9d1d9"),
        ("education", profile.get("education", ""), "#c9d1d9"),
    ]
    lines.extend((key, value, "#7ee787") for key, value in technology_groups.items())
    lines.extend((f"project {i:02d}", item, "#c9d1d9") for i, item in enumerate(highlights, 1))
    static = os.environ.get("STATIC") == "1"

    rendered = []
    for i, (key, value, color) in enumerate(lines):
        y = 78 + i * LINE
        safe_key, safe_value = escape(str(key)), escape(str(value))
        animation = "" if static else f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" begin="{i * 0.12:.2f}s" fill="freeze"/>'
        rendered.append(
            f'<g opacity="{1 if static else 0}"><text x="32" y="{y}" fill="#8b949e">{safe_key}</text>'
            f'<text x="190" y="{y}" fill="{color}">{safe_value}</text>{animation}</g>'
        )
    height = 88 + len(lines) * LINE
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="Ashwani developer profile">
<rect x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="12" fill="#0d1117" stroke="#30363d"/>
<path d="M1 48h{WIDTH - 2}" stroke="#30363d"/>
<circle cx="24" cy="22" r="5" fill="#ff7b72"/><circle cx="43" cy="22" r="5" fill="#d29922"/><circle cx="62" cy="22" r="5" fill="#3fb950"/>
<text x="82" y="27" fill="#8b949e" font-family="monospace" font-size="14">ashwani@github / profile</text>
<g font-family="monospace" font-size="16">{''.join(rendered)}</g>
</svg>'''
    (ROOT / "info-card.svg").write_text(svg, encoding="utf-8")
    print("Rendered info-card.svg")


if __name__ == "__main__":
    main()
