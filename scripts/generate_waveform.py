"""
Contribution waveform -> assets/statistics/waveform.svg

Measured: weekly contribution totals of the last year become the envelope of a
waveform (height = contributions that week).  Decorative: the carrier wave that
travels through the envelope.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, ICE, LINE, MUTED, SILVER, VIOLET, Svg, fmt,  # noqa: E402
                    glow_filter, linear_gradient, text)
from github_data import load_all  # noqa: E402

OUT = ASSETS / "statistics" / "waveform.svg"
W, H = 1100, 170


def smooth_path(points: list[tuple[float, float]]) -> str:
    """Monotone-ish Catmull-Rom spline through the points."""
    if len(points) < 2:
        return ""
    d = [f"M{fmt(points[0][0])},{fmt(points[0][1])}"]
    for i in range(len(points) - 1):
        p0 = points[max(i - 1, 0)]
        p1, p2 = points[i], points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{fmt(c1[0])},{fmt(c1[1])} {fmt(c2[0])},{fmt(c2[1])} {fmt(p2[0])},{fmt(p2[1])}")
    return "".join(d)


def build() -> Svg:
    data = load_all()["contributions"]
    days = data["days"]
    weeks = [sum(d["count"] for d in days[i:i + 7]) for i in range(0, len(days), 7)]
    labels = [days[i]["date"] for i in range(0, len(days), 7)]
    mx = max(max(weeks), 1)
    x0, x1, mid, amp = 40, W - 40, 92, 48
    svg = Svg(W, H, "Contribution waveform",
              f"Weekly contribution totals over the last year drawn as a waveform envelope; peak week {mx} contributions.")
    svg.css("""
.carrier { stroke-dasharray: 6 5; animation: travel 1.6s linear infinite; }
@keyframes travel { to { stroke-dashoffset: -22 } }
.env { stroke-dasharray: 2600; stroke-dashoffset: 2600; animation: draw 3s ease-out forwards; }
@keyframes draw { to { stroke-dashoffset: 0 } }
""")
    svg.defs(glow_filter("glow", 2.5, 1))
    svg.defs(linear_gradient("fill", [(0, CYAN, 0.28), (1, CYAN, 0.0)]))
    svg.add(f'<line x1="{x0}" y1="{mid}" x2="{x1}" y2="{mid}" stroke="{LINE}" stroke-width="1"/>')
    n = len(weeks)
    xs = [x0 + (x1 - x0) * i / max(n - 1, 1) for i in range(n)]
    upper = [(x, mid - amp * w / mx) for x, w in zip(xs, weeks)]
    lower = [(x, mid + amp * w / mx) for x, w in zip(xs, weeks)]
    area = smooth_path(upper) + "L" + "L".join(f"{fmt(x)},{fmt(y)}" for x, y in reversed(lower)) + "Z"
    svg.add(f'<path d="{area}" fill="url(#fill)"/>')
    svg.add(f'<path class="env" d="{smooth_path(upper)}" fill="none" stroke="{CYAN}" stroke-width="1.6" filter="url(#glow)"/>')
    svg.add(f'<path class="env" d="{smooth_path(lower)}" fill="none" stroke="{VIOLET}" stroke-width="1.2" opacity=".8"/>')
    # carrier wave inside the envelope (decorative)
    carrier = []
    import math
    for k in range(0, int(x1 - x0) + 1):
        x = x0 + k
        i = min((x - x0) / (x1 - x0) * (n - 1), n - 1)
        lo, hi = min(int(i), n - 1), min(int(i) + 1, n - 1)
        env = weeks[lo] + (weeks[hi] - weeks[lo]) * (i - lo)
        y = mid - amp * env / mx * math.sin(k * 0.12)
        carrier.append(f"{'M' if k == 0 else 'L'}{fmt(x,1)},{fmt(y,1)}")
    svg.add(f'<path class="carrier" d="{"".join(carrier)}" fill="none" stroke="{ICE}" stroke-width=".8" opacity=".7"/>')
    # month ticks
    last_month = ""
    for x, label in zip(xs, labels):
        month = label[:7]
        if month != last_month:
            last_month = month
            svg.add(f'<line x1="{fmt(x)}" y1="{mid + amp + 8}" x2="{fmt(x)}" y2="{mid + amp + 14}" stroke="{MUTED}" stroke-width="1"/>')
            from datetime import datetime
            svg.add(text(x, mid + amp + 26, datetime.fromisoformat(label).strftime("%b").upper(), size=7, fill=MUTED, anchor="middle"))
    # peak marker
    peak_i = weeks.index(max(weeks))
    svg.add(f'<circle cx="{fmt(xs[peak_i])}" cy="{fmt(upper[peak_i][1])}" r="3" fill="{SILVER}" filter="url(#glow)"/>')
    near_right = xs[peak_i] > W - 140
    svg.add(text(xs[peak_i] + (-8 if near_right else 8), upper[peak_i][1] - 2, f"peak week · {mx}", size=7.5, fill=SILVER,
                 anchor="end" if near_right else "start"))
    svg.add(text(18, 22, "CONTRIBUTION WAVEFORM", size=11, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=3))
    svg.add(text(W - 18, 22, f"weekly totals · {data['total']} contributions · envelope = measured, carrier = decorative", size=7.5, fill=MUTED, anchor="end"))
    return svg


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    path = build().save(OUT)
    print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
