"""Render the fetched contribution data as an animated, self-contained SVG."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
PALETTE = ["#161b22", "#0e4429", "#006d32", "#26a641", "#39d353"]
CELL = 12
GAP = 3
LEFT = 28
TOP = 43


def main() -> None:
    data = json.loads((ROOT / "data" / "contributions.json").read_text(encoding="utf-8"))
    days = data["days"]
    if not days:
        raise RuntimeError("No contribution days found. Run fetch_contributions.py first.")

    # Align the first rendered date to Sunday, as in GitHub's calendar.
    start = date.fromisoformat(days[0]["date"])
    start = date.fromordinal(start.toordinal() - (start.weekday() + 1) % 7)
    indexed = {item["date"]: item for item in days}
    end = date.fromisoformat(days[-1]["date"])
    columns = ((end - start).days // 7) + 1
    width = LEFT * 2 + columns * (CELL + GAP) - GAP
    height = TOP + 7 * (CELL + GAP) + 58

    rects: list[str] = []
    cursor = start
    index = 0
    while cursor <= end:
        week = (cursor - start).days // 7
        weekday = (cursor.weekday() + 1) % 7
        item = indexed.get(cursor.isoformat(), {"count": 0, "level": 0})
        level = min(4, max(0, int(item.get("level", 0))))
        count = int(item.get("count", 0))
        if count or level == 0:
            tip = f"{count} contributions on {cursor.strftime('%b')} {cursor.day}, {cursor.year}"
        else:
            tip = f"Contribution activity on {cursor.strftime('%b')} {cursor.day}, {cursor.year} (level {level})"
        delay = min(index * 0.008, 2.8)
        rects.append(
            f'<g class="day" style="--delay:{delay:.3f}s"><title>{escape(tip)}</title>'
            f'<rect x="{LEFT + week * (CELL + GAP)}" y="{TOP + weekday * (CELL + GAP)}" '
            f'width="{CELL}" height="{CELL}" rx="3" fill="{PALETTE[level]}"/></g>'
        )
        cursor = date.fromordinal(cursor.toordinal() + 1)
        index += 1

    month_labels = []
    last_month = None
    cursor = start
    while cursor <= end:
        if cursor.day <= 7 and cursor.month != last_month:
            col = (cursor - start).days // 7
            month_labels.append(
                f'<text x="{LEFT + col * (CELL + GAP)}" y="30">{cursor.strftime("%b")}</text>'
            )
            last_month = cursor.month
        cursor = date.fromordinal(cursor.toordinal() + 1)

    total = f"{int(data.get('total', 0)):,} contributions in the last year"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(total)}">
<style>
  text {{ font: 11px ui-monospace, SFMono-Regular, Consolas, monospace; fill: #8b949e; }}
  .day {{ opacity: 0; animation: appear .35s ease-out var(--delay) forwards; }}
  @keyframes appear {{ from {{ opacity: 0; transform: translateY(-8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
</style>
<rect width="100%" height="100%" rx="10" fill="#0d1117"/>
<text x="{LEFT}" y="18" fill="#c9d1d9">{escape(total)}</text>
{''.join(month_labels)}
{''.join(rects)}
<text x="{LEFT}" y="{height - 12}">Less</text>
{''.join(f'<rect x="{LEFT + 36 + i * 16}" y="{height - 22}" width="12" height="12" rx="3" fill="{color}"/>' for i, color in enumerate(PALETTE))}
<text x="{LEFT + 128}" y="{height - 12}">More</text>
</svg>'''
    (ROOT / "contrib-heatmap.svg").write_text(svg, encoding="utf-8")
    print(f"Rendered {columns} weeks to contrib-heatmap.svg")


if __name__ == "__main__":
    main()
