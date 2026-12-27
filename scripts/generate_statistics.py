"""
Statistics assets (measured data only):
  assets/statistics/languages.svg - radial language distribution (bytes of code)
  assets/statistics/panel.svg     - compact activity panel

Run with --fetch to refresh the cached GitHub data first (uses GITHUB_TOKEN when set).
"""

from __future__ import annotations

import argparse
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, ICE, LINE, MUTED, NAVY, PANEL, SILVER, VIOLET,  # noqa: E402
                    Box, Svg, corner_marks, fmt, glow_filter, mix, panel_rect, text)
from config import LANGUAGE_STATS_EXCLUDE  # noqa: E402
import github_data  # noqa: E402

OUT_DIR = ASSETS / "statistics"
LANG_COLORS = {
    "Python": CYAN, "C++": VIOLET, "TypeScript": ICE, "JavaScript": "#A5B4FC", "Jupyter Notebook": "#67E8F9",
    "HTML": "#C4B5FD", "CSS": "#93C5FD", "CMake": "#94A3B8", "PowerShell": "#64748B", "Dockerfile": "#7C8DB5",
}


def language_totals(data: dict) -> list[tuple[str, int]]:
    totals: Counter = Counter()
    forks = {r["name"] for r in data["repos"] if r["fork"]}
    for repo, langs in data["languages"].items():
        if repo in forks or repo in LANGUAGE_STATS_EXCLUDE:
            continue
        for lang, nbytes in langs.items():
            totals[lang] += nbytes
    return totals.most_common()


def languages_svg(data: dict) -> Svg:
    W, H = 540, 420
    totals = language_totals(data)
    grand = sum(b for _, b in totals) or 1
    top = totals[:8]
    other = grand - sum(b for _, b in top)
    svg = Svg(W, H, "Language distribution",
              "Radial chart of bytes of code per language across original public repositories: " +
              ", ".join(f"{l} {b/grand*100:.1f}%" for l, b in top) + ".")
    svg.css("""
.arc { stroke-dasharray: 2000; stroke-dashoffset: 2000; animation: draw 2.4s ease-out forwards; }
@keyframes draw { to { stroke-dashoffset: 0 } }
.spin { animation: spin 60s linear infinite; transform-origin: 200px 220px; }
@keyframes spin { to { transform: rotate(360deg) } }
""")
    svg.defs(glow_filter("glow", 2, 1))
    cx, cy = 200, 220
    svg.add(text(18, 24, "LANGUAGE SPECTRUM", size=11, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=3))
    svg.add(text(18, 40, "bytes of code · original public repositories · vendored envs excluded", size=7.5, fill=CYAN, letter_spacing=0.8))
    # radial bars: one ring per language, length = share of total (angle), radius decreasing
    svg.add(f'<g class="spin">' + "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{40 + i*14}" fill="none" stroke="{LINE}" stroke-width=".5" stroke-dasharray="1 4"/>' for i in range(10)) + "</g>")
    for i, (lang, nbytes) in enumerate(top):
        share = nbytes / grand
        radius = 150 - i * 15
        ang = share * 2 * math.pi
        start = -math.pi / 2
        end = start + ang
        x1, y1 = cx + radius * math.cos(start), cy + radius * math.sin(start)
        x2, y2 = cx + radius * math.cos(end), cy + radius * math.sin(end)
        large = 1 if ang > math.pi else 0
        col = LANG_COLORS.get(lang, SILVER)
        if ang >= 2 * math.pi - 0.01:
            d = f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{col}" stroke-width="9"/>'
        else:
            d = (f'<path class="arc" style="animation-delay:{fmt(i*0.15)}s" d="M{fmt(x1)},{fmt(y1)} A{radius},{radius} 0 {large} 1 {fmt(x2)},{fmt(y2)}" '
                 f'fill="none" stroke="{col}" stroke-width="9" stroke-linecap="round" opacity=".9"/>')
        svg.add(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" stroke="{col}" stroke-width="9" opacity=".08"/>')
        svg.add(d)
        svg.add(f'<circle cx="{fmt(x1)}" cy="{fmt(y1)}" r="2.2" fill="{col}" filter="url(#glow)"/>')
    svg.add(f'<circle cx="{cx}" cy="{cy}" r="28" fill="{NAVY}" stroke="{LINE}"/>')
    svg.add(text(cx, cy - 2, f"{len(totals)}", size=16, fill=SILVER, family=FONT_DISPLAY, weight="600", anchor="middle"))
    svg.add(text(cx, cy + 11, "languages", size=7, fill=MUTED, anchor="middle"))
    # legend
    lx, ly = 378, 86
    for i, (lang, nbytes) in enumerate(top):
        col = LANG_COLORS.get(lang, SILVER)
        y = ly + i * 32
        svg.add(f'<rect x="{lx}" y="{y - 9}" width="4" height="18" rx="2" fill="{col}"/>')
        svg.add(text(lx + 12, y - 1, lang, size=9.5, fill=SILVER))
        svg.add(text(lx + 12, y + 11, f"{nbytes/grand*100:.1f}%  ·  {nbytes/1024:.0f} KB", size=7.5, fill=MUTED))
    if other > 0:
        y = ly + len(top) * 32
        svg.add(text(lx + 12, y - 1, "other", size=9.5, fill=MUTED))
        svg.add(text(lx + 12, y + 11, f"{other/grand*100:.1f}%", size=7.5, fill=DIM))
    svg.add(text(W - 18, H - 14, "angle = share of bytes · measured via the GitHub languages API", size=7, fill=DIM, anchor="end"))
    return svg


def streaks(days: list[dict]) -> tuple[int, int]:
    longest = cur = 0
    for d in days:
        if d["count"] > 0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0
    # current streak counts back from the last day in the calendar
    current = 0
    for d in reversed(days):
        if d["count"] > 0:
            current += 1
        else:
            break
    return longest, current


def panel_svg(data: dict) -> Svg:
    W, H = 1100, 150
    contrib = data["contributions"]
    days = contrib["days"]
    total = contrib["total"]
    active = sum(1 for d in days if d["count"] > 0)
    longest, current = streaks(days)
    months = defaultdict(int)
    for d in days:
        months[d["date"][:7]] += d["count"]
    best_month, best_count = max(months.items(), key=lambda kv: kv[1]) if months else ("-", 0)
    best_day = max(days, key=lambda d: d["count"]) if days else {"date": "-", "count": 0}
    repos = data["repos"]
    originals = [r for r in repos if not r["fork"] and r["size"] > 0]
    user = data["user"] or {}
    since = (user.get("created_at") or "")[:10]
    stats = [
        (str(total), "contributions · last year"),
        (str(active), "active days"),
        (str(longest), "longest streak (days)"),
        (datetime.fromisoformat(best_month + "-01").strftime("%b %Y") if best_month != "-" else "-", f"busiest month · {best_count}"),
        (str(best_day["count"]), f"busiest day · {best_day['date']}"),
        (str(len(originals)), f"original repos of {len(repos)}"),
        (str(len(language_totals(data))), "languages in use"),
        (since, "on GitHub since"),
    ]
    svg = Svg(W, H, "Activity panel", "Measured GitHub activity: " + "; ".join(f"{v} {l}" for v, l in stats) + ".")
    svg.add(panel_rect(Box(1, 1, W - 2, H - 2), radius=12))
    svg.add(corner_marks(Box(8, 8, W - 16, H - 16), size=10, opacity=0.6))
    svg.add(text(22, 28, "TELEMETRY", size=9, fill=CYAN, letter_spacing=3))
    svg.add(text(110, 28, "measured from the GitHub API · updated by GitHub Actions", size=8, fill=MUTED))
    svg.add(text(W - 22, 28, f"data {contrib.get('fetched_at', '')[:10]}", size=8, fill=MUTED, anchor="end"))
    col_w = (W - 44) / len(stats)
    for i, (value, label) in enumerate(stats):
        x = 22 + i * col_w
        if i:
            svg.add(f'<line x1="{fmt(x)}" y1="48" x2="{fmt(x)}" y2="{H-22}" stroke="{LINE}" stroke-width=".8"/>')
        svg.add(text(x + 12, 90, value, size=22 if len(value) < 8 else 15, fill=SILVER, family=FONT_DISPLAY, weight="600"))
        svg.add(text(x + 12, 112, label, size=7.5, fill=MUTED))
    # mini sparkline of the last 26 weeks
    weeks = [sum(d["count"] for d in days[i:i + 7]) for i in range(max(0, len(days) - 26 * 7), len(days), 7)]
    if weeks:
        mx = max(max(weeks), 1)
        pts = " ".join(f"{fmt(22 + i * (W - 44) / max(len(weeks) - 1, 1))},{fmt(H - 26 - 12 * w / mx)}" for i, w in enumerate(weeks))
        svg.add(f'<polyline points="{pts}" fill="none" stroke="{CYAN}" stroke-width="1" opacity=".45"/>')
    return svg


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="refresh cached GitHub data before rendering")
    args = parser.parse_args()
    data = github_data.fetch_all() if args.fetch else github_data.load_all()
    if not data["repos"] or not data["contributions"]:
        raise SystemExit("no cached data; run with --fetch")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, builder in (("languages.svg", languages_svg), ("panel.svg", panel_svg)):
        path = builder(data).save(OUT_DIR / name)
        print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
