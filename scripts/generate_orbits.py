"""
Contribution galaxy (orbital contribution system) -> assets/statistics/galaxy.svg

Measured data (from assets/statistics/data/contributions.json):
  * one star per day of the last year
  * star size, brightness and glow follow the real contribution count
  * twelve angular sectors = the twelve months; seven rings = Sunday..Saturday
Decorative: nebula, the spacecraft NOVA pilots, its energy trail, the observatory.

The ship follows a smooth closed path through every sector; each active day's
star pulses at the moment the ship passes closest to it ("collecting energy").
"""

from __future__ import annotations

import json
import math
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, ICE, LINE, MUTED, NAVY, PANEL, SILVER, SPACE, VIOLET,  # noqa: E402
                    Svg, fmt, glow_filter, nova, nova_defs, radial_gradient, rng, text)
from github_data import load_all  # noqa: E402

OUT = ASSETS / "statistics" / "galaxy.svg"
W, H = 1100, 440
CX, CY = 600, 222
R_MIN, R_MAX = 58, 178
LOOP = "40s"
LOOP_S = 40.0


def load_days() -> tuple[list[dict], dict]:
    data = load_all()["contributions"]
    if not data:
        raise SystemExit("no contribution data; run github_data.py first")
    days = data["days"]
    for d in days:
        d["dt"] = datetime.fromisoformat(d["date"])
    return days, data


def month_sectors(days: list[dict]) -> list[tuple[int, int]]:
    """Ordered (year, month) pairs present in the window."""
    seen = []
    for d in days:
        key = (d["dt"].year, d["dt"].month)
        if key not in seen:
            seen.append(key)
    return seen


def star_position(d: dict, sectors: list[tuple[int, int]]) -> tuple[float, float]:
    idx = sectors.index((d["dt"].year, d["dt"].month))
    n = len(sectors)
    sector_width = 2 * math.pi / n
    days_in_month = 31
    frac = (d["dt"].day - 0.5) / days_in_month
    angle = -math.pi / 2 + idx * sector_width + frac * sector_width
    # Sunday (weekday 6 in Python) innermost, Saturday outermost
    ring = (d["dt"].weekday() + 1) % 7            # Sun=0 .. Sat=6
    radius = R_MIN + (R_MAX - R_MIN) * ring / 6
    return CX + radius * math.cos(angle), CY + radius * math.sin(angle) * 0.78   # slight tilt (ry = 0.78 rx)


def bezier_path(points: list[tuple[float, float]], closed: bool = True, tension: float = 0.5) -> str:
    """Catmull-Rom spline converted to cubic Beziers."""
    pts = points[:]
    n = len(pts)
    d = [f"M{fmt(pts[0][0],1)},{fmt(pts[0][1],1)}"]
    rng_ = range(n) if closed else range(n - 1)
    for i in rng_:
        p0 = pts[(i - 1) % n] if closed else pts[max(i - 1, 0)]
        p1 = pts[i]
        p2 = pts[(i + 1) % n] if closed else pts[min(i + 1, n - 1)]
        p3 = pts[(i + 2) % n] if closed else pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        d.append(f"C{fmt(c1[0],1)},{fmt(c1[1],1)} {fmt(c2[0],1)},{fmt(c2[1],1)} {fmt(p2[0],1)},{fmt(p2[1],1)}")
    if closed:
        d.append("Z")
    return "".join(d)


def sample_cubic(p0, c1, c2, p1, n=24):
    out = []
    for k in range(n):
        t = k / n
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * c1[0] + 3 * mt * t**2 * c2[0] + t**3 * p1[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * c1[1] + 3 * mt * t**2 * c2[1] + t**3 * p1[1]
        out.append((x, y))
    return out


def path_samples(points: list[tuple[float, float]], tension: float = 0.5) -> list[tuple[float, float, float]]:
    """(x, y, arc-length fraction) samples along the closed Catmull-Rom path."""
    n = len(points)
    samples = []
    for i in range(n):
        p0, p1, p2, p3 = points[(i - 1) % n], points[i], points[(i + 1) % n], points[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        samples.extend(sample_cubic(p1, c1, c2, p2))
    lengths = [0.0]
    for a, b in zip(samples, samples[1:] + samples[:1]):
        lengths.append(lengths[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = lengths[-1]
    return [(x, y, lengths[i] / total) for i, (x, y) in enumerate(samples)]


def build() -> Svg:
    days, meta = load_days()
    sectors = month_sectors(days)
    total = sum(d["count"] for d in days)
    active = [d for d in days if d["count"] > 0]
    max_count = max((d["count"] for d in days), default=1)
    fetched = meta.get("fetched_at", "")[:10]

    svg = Svg(W, H, "Contribution galaxy",
              f"Every star is one day of the last year of GitHub activity ({total} contributions on {len(active)} days); "
              "star size and brightness follow the real contribution count. Months are angular sectors, weekdays are rings. "
              "A small spacecraft piloted by NOVA orbits through the sectors, collecting energy from active days, and returns to the observatory.")
    svg.css("""
.tw { animation: tw 5s ease-in-out infinite; }
@keyframes tw { 0%,100% { opacity: .35 } 50% { opacity: 1 } }
.core { animation: core 6s ease-in-out infinite; transform-origin: 600px 222px; }
@keyframes core { 0%,100% { transform: scale(1); opacity: .8 } 50% { transform: scale(1.12); opacity: 1 } }
""" + "\n".join(f".t{i} {{ animation: tw {3 + (i % 5)}s ease-in-out infinite; animation-delay: -{(i * 0.37) % 4:.2f}s }}" for i in range(8)))
    svg.defs(glow_filter("glow", 2.2, 1.1))
    svg.defs(glow_filter("bigglow", 6, 1.0))
    svg.defs(nova_defs("gnova"))
    svg.defs(radial_gradient("neb1", [(0, VIOLET, 0.22), (1, VIOLET, 0.0)]))
    svg.defs(radial_gradient("neb2", [(0, CYAN, 0.14), (1, CYAN, 0.0)]))
    svg.defs(radial_gradient("coreg", [(0, "#FFFFFF", 0.9), (0.3, ICE, 0.6), (1, ICE, 0.0)]))
    # nebula (decorative)
    svg.add(f'<ellipse cx="{CX-60}" cy="{CY+20}" rx="300" ry="140" fill="url(#neb1)"/>')
    svg.add(f'<ellipse cx="{CX+90}" cy="{CY-30}" rx="260" ry="120" fill="url(#neb2)"/>')
    # background star dust (decorative, seeded)
    r = rng(61)
    dust = "".join(f'<circle cx="{fmt(r.uniform(0,W),1)}" cy="{fmt(r.uniform(0,H),1)}" r="{fmt(r.uniform(.3,.9),2)}" fill="{SILVER}" opacity="{fmt(r.uniform(.15,.5))}"/>' for _ in range(160))
    svg.add(dust)
    # sector guides and month labels
    n = len(sectors)
    for i, (year, month) in enumerate(sectors):
        a0 = -math.pi / 2 + i * 2 * math.pi / n
        x1, y1 = CX + (R_MIN - 10) * math.cos(a0), CY + (R_MIN - 10) * math.sin(a0) * 0.78
        x2, y2 = CX + (R_MAX + 12) * math.cos(a0), CY + (R_MAX + 12) * math.sin(a0) * 0.78
        svg.add(f'<line x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" stroke="{LINE}" stroke-width=".8"/>')
        am = a0 + math.pi / n
        lx, ly = CX + (R_MAX + 28) * math.cos(am), CY + (R_MAX + 28) * math.sin(am) * 0.78
        label = datetime(year, month, 1).strftime("%b").upper() + ("" if i else f" {year}")
        svg.add(text(lx, ly + 3, label, size=7.5, fill=MUTED, anchor="middle", letter_spacing=1.2))
    for ring in range(7):
        rad = R_MIN + (R_MAX - R_MIN) * ring / 6
        svg.add(f'<ellipse cx="{CX}" cy="{CY}" rx="{fmt(rad)}" ry="{fmt(rad*0.78)}" fill="none" stroke="{LINE}" stroke-width=".5" opacity=".7"/>')
    svg.add(text(CX + R_MIN - 4, CY - 4, "SUN", size=5.5, fill=DIM))
    svg.add(text(CX + R_MAX + 2, CY - 4, "SAT", size=5.5, fill=DIM))
    # galactic core
    svg.add(f'<circle class="core" cx="{CX}" cy="{CY}" r="26" fill="url(#coreg)"/>')
    svg.add(f'<circle cx="{CX}" cy="{CY}" r="5" fill="#FFFFFF" filter="url(#bigglow)"/>')

    # ship path: waypoints = observatory -> one point per sector (near its brightest star) -> back
    home = (66, H - 58)
    waypoints = [home, (210, 300)]
    for i, sec in enumerate(sectors):
        sec_days = [d for d in days if (d["dt"].year, d["dt"].month) == sec]
        best = max(sec_days, key=lambda d: d["count"])
        x, y = star_position(best, sectors)
        waypoints.append((x, y))
    waypoints.append((300, 395))
    path_d = bezier_path(waypoints, closed=True, tension=0.45)
    samples = path_samples(waypoints, tension=0.45)

    # stars (measured)
    pos = {}
    for d in days:
        x, y = star_position(d, sectors)
        pos[d["date"]] = (x, y)
        if d["count"] == 0:
            svg.add(f'<circle cx="{fmt(x,1)}" cy="{fmt(y,1)}" r=".9" fill="{SILVER}" opacity=".28"/>')
    for i, d in enumerate(active):
        x, y = pos[d["date"]]
        level = d["count"] / max_count
        size = 1.8 + 3.4 * math.sqrt(level)
        col = "#FFFFFF" if level > 0.6 else (CYAN if level > 0.25 else ICE)
        # moment the ship passes closest
        nearest = min(samples, key=lambda s: (s[0] - x) ** 2 + (s[1] - y) ** 2)
        t_pass = nearest[2] * LOOP_S
        svg.add(f'<g class="t{i % 8}"><circle cx="{fmt(x,1)}" cy="{fmt(y,1)}" r="{fmt(size*2.2)}" fill="{col}" opacity=".12"/>'
                f'<circle cx="{fmt(x,1)}" cy="{fmt(y,1)}" r="{fmt(size)}" fill="{col}" filter="url(#glow)">'
                f'<animate attributeName="r" values="{fmt(size)};{fmt(size*2.6)};{fmt(size)};{fmt(size)}" keyTimes="0;0.015;0.03;1" '
                f'begin="{fmt(t_pass)}s" dur="{LOOP}" repeatCount="indefinite"/>'
                f'</circle>'
                f'<title>{d["date"]}: {d["count"]} contribution{"s" if d["count"] != 1 else ""}</title></g>')

    # observatory (home) - decorative
    svg.add(f'''
<g transform="translate({home[0]},{home[1]})">
  <path d="M-30,30 L30,30 L24,8 L-24,8 Z" fill="{PANEL}" stroke="{LINE}"/>
  <path d="M-20,8 A20,20 0 0 1 20,8 Z" fill="{NAVY}" stroke="{LINE}"/>
  <path d="M-6,8 L4,-14" stroke="{SILVER}" stroke-width="3" stroke-linecap="round"/>
  <circle cx="5" cy="-15" r="2" fill="{CYAN}" class="tw"/>
  {text(0, 46, "OBSERVATORY", size=6, fill=MUTED, anchor="middle", letter_spacing=1.5)}
</g>''')
    # ship route (faint) and energy trail + ship
    svg.add(f'<path d="{path_d}" fill="none" stroke="{CYAN}" stroke-width=".6" stroke-dasharray="2 6" opacity=".25"/>')
    for k in range(7):
        delay = -(LOOP_S - (k + 1) * 0.22)          # negative begin = already running, (k+1)*0.22 s behind the ship
        svg.add(f'<circle r="{fmt(2.6 - k*0.3)}" fill="{CYAN}" opacity="{fmt(0.55 - k*0.07)}" filter="url(#glow)">'
                f'<animateMotion dur="{LOOP}" begin="{fmt(delay)}s" repeatCount="indefinite" path="{path_d}"/></circle>')
    ship = f'''
<g>
  <animateMotion dur="{LOOP}" repeatCount="indefinite" rotate="auto" path="{path_d}"/>
  <g transform="scale(1.15)">
    <path d="M14,0 L-10,-7 L-6,0 L-10,7 Z" fill="{SILVER}" stroke="#9FB0C8" stroke-width=".6"/>
    <path d="M-6,0 L-14,-2 L-14,2 Z" fill="{CYAN}" opacity=".9"/>
    <circle cx="2" cy="0" r="3.6" fill="{NAVY}" stroke="{ICE}" stroke-width=".6"/>
    {nova(2, 0.5, 0.14, expression="happy", prefix="gnova", bob=False)}
  </g>
</g>'''
    svg.add(ship)
    # caption
    svg.add(text(18, 22, "CONTRIBUTION GALAXY", size=11, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=3))
    svg.add(text(18, 38, f"{total} contributions · {len(active)} active days · last 365 days · data {fetched}", size=8, fill=CYAN, letter_spacing=1))
    legend = [
        "each star = one day · size & brightness = contribution count (measured)",
        "sectors = months · rings = Sunday (inner) to Saturday (outer)",
        "nebula, ship and trail are decorative · ship pulses stars it passes",
    ]
    for i, line in enumerate(legend):
        svg.add(text(W - 18, H - 36 + i * 12, line, size=7, fill=MUTED, anchor="end"))
    return svg


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    path = build().save(OUT)
    print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
