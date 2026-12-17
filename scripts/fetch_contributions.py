"""Fetch the public GitHub contribution calendar without a token."""

from __future__ import annotations

import json
import os
import re
from datetime import date, timedelta
from pathlib import Path

import requests
from bs4 import BeautifulSoup


USERNAME = os.environ.get("GITHUB_USERNAME", "ashwani0506")
ROOT = Path(__file__).resolve().parents[1]


def parse_count(label: str) -> int:
    match = re.search(r"([\d,]+) contribution", label, re.IGNORECASE)
    return int(match.group(1).replace(",", "")) if match else 0


def main() -> None:
    url = f"https://github.com/users/{USERNAME}/contributions"
    response = requests.get(url, timeout=30, headers={"User-Agent": "profile-readme-art/1.0"})
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    cells = soup.select("td.ContributionCalendar-day[data-date]")
    if not cells:
        cells = soup.select("[data-date][data-level]")
    if not cells:
        raise RuntimeError("GitHub returned no contribution day cells; the page format may have changed.")

    tooltips = {}
    for tip in soup.select("tool-tip"):
        target = tip.get("for") or tip.get("data-for")
        if target:
            tooltips[target.lstrip("#")] = tip.get_text(" ", strip=True)

    days = []
    for cell in cells:
        day = cell.get("data-date")
        if not day:
            continue
        tooltip = cell.select_one("tool-tip")
        label = (tooltip.get_text(" ", strip=True) if tooltip else "")
        label = label or tooltips.get(cell.get("id", ""), "")
        label = label or cell.get("aria-label", "") or cell.get("title", "")
        count = parse_count(label)
        try:
            count = int(cell.get("data-count", count))
        except (TypeError, ValueError):
            pass
        try:
            level = max(0, min(4, int(cell.get("data-level", 0))))
        except (TypeError, ValueError):
            level = 0
        days.append({"date": day, "count": count, "level": level})

    days.sort(key=lambda item: item["date"])
    current_streak = 0
    longest_streak = 0
    streak = 0
    today = date.today()
    for item in days:
        if item["count"] or item["level"]:
            streak += 1
            longest_streak = max(longest_streak, streak)
        else:
            streak = 0
    recent = {item["date"]: (item["count"] > 0 or item["level"] > 0) for item in days}
    cursor = today
    if not recent.get(cursor.isoformat()):
        cursor -= timedelta(days=1)
    while recent.get(cursor.isoformat(), False):
        current_streak += 1
        cursor -= timedelta(days=1)

    # The current GitHub calendar exposes a yearly total separately from its
    # day cells. Use it if those cells provide levels but no count labels.
    page_text = soup.get_text(" ", strip=True)
    yearly_match = re.search(r"([\d,]+) contributions? in the last year", page_text, re.IGNORECASE)
    # Prefer GitHub's own rolling-year summary. Day cells may omit some counts
    # in the public HTML even when their activity levels are present.
    parsed_total = (
        int(yearly_match.group(1).replace(",", ""))
        if yearly_match
        else sum(item["count"] for item in days)
    )

    payload = {
        "username": USERNAME,
        "fetched_at": today.isoformat(),
        "total": parsed_total,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "best_day": max(days, key=lambda item: (item["count"], item["level"]), default=None),
        "days": days,
    }
    output = ROOT / "data" / "contributions.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(days)} days for {USERNAME} to {output}")


if __name__ == "__main__":
    main()
