"""
The Midnight Observatory - animated hero scene.

Writes assets/scene/observatory.svg for the current moment (time-of-day lighting,
Moon phase, planetary positions) and, with --all-phases, one file per phase for
previews.  Pure SVG + CSS/SMIL animation: no scripts, no external resources,
renders inside GitHub's <img> sandbox.

Scientifically calculated (see astronomy.py):
  * sky phase from the Sun's altitude at the configured observer site
  * Moon phase and terminator
  * heliocentric planet positions on the desk hologram
Everything else is artwork.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, FONT_MONO, ICE, LINE, MUTED, NAVY, NOVA_CSS,  # noqa: E402
                    PANEL, SILVER, SPACE, VIOLET, WARM, Svg, clamp, fmt, glow_filter, linear_gradient, mix,
                    nova, nova_defs, pg_monogram, radial_gradient, rng, text)
from config import OBSERVER  # noqa: E402
import astronomy  # noqa: E402

W, H = 1200, 560
HORIZON = 330          # window sill / mountain base
OUT_DIR = ASSETS / "scene"

# --------------------------------------------------------------------------- #
# Phase-dependent lighting
# --------------------------------------------------------------------------- #

PHASES = {
    "night": {
        "sky": [(0.0, "#03040C"), (0.45, SPACE), (0.8, NAVY), (1.0, "#15224A")],
        "stars": 1.0, "moon": True, "sun": None, "room_light": ("#1C2A5A", 0.0),
        "mountain": ["#0D1530", "#0A1128", "#070C1E"], "ridge_glow": ("#2A3F7A", 0.5),
        "monitor_glow": 1.0, "fog": 0.18, "label": "NIGHT",
    },
    "evening": {
        "sky": [(0.0, "#120C2E"), (0.4, "#2A1B57"), (0.75, "#5B3A86"), (1.0, "#B4778A")],
        "stars": 0.45, "moon": True, "sun": None, "room_light": ("#8B5CF6", 0.08),
        "mountain": ["#2A2050", "#1E1740", "#140F2C"], "ridge_glow": ("#C98AA5", 0.6),
        "monitor_glow": 0.9, "fog": 0.22, "label": "EVENING",
    },
    "morning": {
        "sky": [(0.0, "#0E1A3A"), (0.45, "#3A5A96"), (0.8, "#9FB6D8"), (1.0, "#F2C98A")],
        "stars": 0.12, "moon": False, "sun": (1010, 232, WARM), "room_light": ("#F2C98A", 0.16),
        "mountain": ["#3B4A74", "#2B375C", "#1E2745"], "ridge_glow": ("#F8D48A", 0.8),
        "monitor_glow": 0.6, "fog": 0.35, "label": "MORNING",
    },
    "afternoon": {
        "sky": [(0.0, "#1E4A86"), (0.5, "#4F8CC8"), (0.85, "#9ED0F0"), (1.0, "#D6EEFF")],
        "stars": 0.0, "moon": False, "sun": (780, 95, "#FFF4D6"), "room_light": ("#BFE3FF", 0.2),
        "mountain": ["#55709C", "#3F5680", "#2C3D5E"], "ridge_glow": ("#FFFFFF", 0.5),
        "monitor_glow": 0.5, "fog": 0.3, "label": "AFTERNOON",
    },
}

# --------------------------------------------------------------------------- #
# Context (time, astronomy)
# --------------------------------------------------------------------------- #

def local_now(override: str | None = None) -> datetime:
    now_utc = datetime.now(timezone.utc)
    if override:
        now_utc = datetime.fromisoformat(override).replace(tzinfo=timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        return now_utc.astimezone(ZoneInfo(OBSERVER["timezone"]))
    except Exception:  # noqa: BLE001 - missing tz database on some Windows setups
        return now_utc.astimezone(timezone(timedelta(hours=OBSERVER["utc_offset_hours"])))


def build_context(phase_override: str | None = None, time_override: str | None = None) -> dict:
    now = local_now(time_override)
    lat, lon = OBSERVER.get("latitude"), OBSERVER.get("longitude")
    phase_info = astronomy.day_phase(now, lat, lon)
    phase = phase_override or phase_info["phase"]
    moon = astronomy.moon_phase(now)
    planets = astronomy.planet_positions(now)
    rise = sett = None
    if lat is not None and lon is not None:
        rise, sett = astronomy.sunrise_sunset(now, lat, lon)
    return {
        "now": now,
        "phase": phase,
        "phase_method": phase_info["method"],
        "sun_altitude": phase_info["sun_altitude_deg"],
        "moon": moon,
        "planets": planets,
        "sunrise": rise.strftime("%H:%M") if rise else None,
        "sunset": sett.strftime("%H:%M") if sett else None,
        "season": astronomy.season(now, lat),
    }


# --------------------------------------------------------------------------- #
# Sky layer
# --------------------------------------------------------------------------- #

def sky_layer(svg: Svg, ctx: dict) -> None:
    p = PHASES[ctx["phase"]]
    svg.defs(linear_gradient("sky", [(o, c, 1.0) for o, c in p["sky"]]))
    svg.add(f'<rect width="{W}" height="{HORIZON + 40}" fill="url(#sky)"/>')

    # stars (decorative, seeded)
    if p["stars"] > 0:
        r = rng(11)
        count = int(170 * p["stars"])
        stars = []
        for _ in range(count):
            x, y = r.uniform(0, W), r.uniform(0, HORIZON - 40) ** 1.0
            y = (y / (HORIZON - 40)) ** 1.4 * (HORIZON - 40)   # denser near the top
            rad = r.uniform(0.5, 1.7)
            tone = r.random()
            col = SILVER if tone < 0.72 else (ICE if tone < 0.92 else CYAN)
            stars.append(f'<circle class="tw" cx="{fmt(x,1)}" cy="{fmt(y,1)}" r="{fmt(rad,2)}" fill="{col}" '
                         f'style="animation-duration:{fmt(r.uniform(2.5,7),1)}s;animation-delay:{fmt(-r.uniform(0,7),1)}s"/>')
        svg.add(f'<g opacity="{fmt(p["stars"])}">' + "".join(stars) + "</g>")
        # the Milky Way band at night
        if ctx["phase"] == "night":
            svg.defs(linear_gradient("mw", [(0, ICE, 0.0), (0.5, ICE, 0.07), (1, ICE, 0.0)], 0, 0, 1, 0))
            svg.add(f'<rect x="-100" y="-60" width="900" height="150" fill="url(#mw)" transform="rotate(-22 500 120)"/>')

    # Sun (morning / afternoon)
    if p["sun"]:
        sx, sy, scol = p["sun"]
        svg.defs(radial_gradient("sunglow", [(0, scol, 0.9), (0.25, scol, 0.35), (1, scol, 0.0)]))
        svg.add(f'<circle cx="{sx}" cy="{sy}" r="150" fill="url(#sunglow)"/>')
        svg.add(f'<circle cx="{sx}" cy="{sy}" r="18" fill="{scol}" filter="url(#softglow)"/>')

    # Moon with the computed phase (evening / night)
    if p["moon"]:
        svg.add(moon_markup(1075, 104, 26, ctx["moon"]))

    # distant satellites (two faint moving points + one carrying the username)
    svg.add(satellites_markup())
    # shooting stars
    svg.add(shooting_stars_markup())
    # a miniature spacecraft crossing far away
    svg.add(f'''
<g class="craft">
  <path d="M0,0 l-9,3 l2,-3 l-2,-3 z" fill="{ICE}" opacity=".85"/>
  <line x1="-9" y1="0" x2="-30" y2="0" stroke="{CYAN}" stroke-width="1" opacity=".35"/>
</g>''')


def moon_markup(cx: float, cy: float, r: float, moon: dict) -> str:
    """Moon disc with the computed terminator (elongation 0 = new, 180 = full)."""
    theta = math.radians(moon["elongation_deg"])
    rx = abs(r * math.cos(theta))
    sweep_terminator = 0 if math.cos(theta) > 0 else 1
    dark = (f'M0,{fmt(-r)} A{fmt(r)},{fmt(r)} 0 0 0 0,{fmt(r)} '
            f'A{fmt(rx)},{fmt(r)} 0 0 {sweep_terminator} 0,{fmt(-r)} Z')
    flip = "" if moon["waxing"] else " scale(-1,1)"
    craters = (f'<circle cx="{fmt(-r*0.3)}" cy="{fmt(-r*0.2)}" r="{fmt(r*0.16)}" fill="#C9D3E3" opacity=".5"/>'
               f'<circle cx="{fmt(r*0.25)}" cy="{fmt(r*0.3)}" r="{fmt(r*0.11)}" fill="#C9D3E3" opacity=".5"/>'
               f'<circle cx="{fmt(r*0.1)}" cy="{fmt(-r*0.45)}" r="{fmt(r*0.08)}" fill="#C9D3E3" opacity=".5"/>')
    return f'''
<g transform="translate({cx},{cy})">
  <circle r="{fmt(r*2.4)}" fill="url(#moonglow)" opacity="{fmt(0.25 + 0.5*moon["illuminated_fraction"])}"/>
  <g transform="rotate(12){flip}">
    <circle r="{r}" fill="#E8EDF5"/>
    {craters}
    <path d="{dark}" fill="{SPACE}" opacity=".93"/>
  </g>
</g>'''


def satellites_markup() -> str:
    return f'''
<g>
  <circle r="1.3" fill="{SILVER}" class="sat sat-a"/>
  <circle r="1.1" fill="{ICE}" class="sat sat-b"/>
  <g class="sat sat-c">
    <rect x="-14" y="-2" width="9" height="4" fill="{VIOLET}" opacity=".9"/>
    <rect x="5" y="-2" width="9" height="4" fill="{VIOLET}" opacity=".9"/>
    <rect x="-4" y="-3.5" width="8" height="7" rx="1" fill="{SILVER}"/>
    <circle cx="0" cy="-6" r="1.2" fill="{CYAN}" class="blink"/>
    {text(0, 11, "PRINCE770445", size=4.2, fill=ICE, anchor="middle", opacity=0.85, letter_spacing=0.6)}
  </g>
</g>'''


def shooting_stars_markup() -> str:
    # three meteors; the third follows a true parabola (y = x^2 / 4f) drawn as a faint dotted trace
    parabola = "M120,40 Q330,10 540,150"   # quadratic Bezier == parabola segment
    return f'''
<g>
  <line class="meteor m1" x1="0" y1="0" x2="-70" y2="22" stroke="url(#meteorgrad)" stroke-width="1.6" stroke-linecap="round"/>
  <line class="meteor m2" x1="0" y1="0" x2="-55" y2="30" stroke="url(#meteorgrad)" stroke-width="1.3" stroke-linecap="round"/>
  <g class="parab">
    <path d="{parabola}" fill="none" stroke="{ICE}" stroke-width=".8" stroke-dasharray="1 5" opacity=".35"/>
    {text(548, 162, "y = x²/4f", size=7, fill=ICE, opacity=0.5)}
    <circle r="2" fill="#FFFFFF" filter="url(#softglow)">
      <animateMotion dur="2.4s" begin="0s" repeatCount="1" path="{parabola}" fill="freeze"/>
    </circle>
  </g>
</g>'''


# --------------------------------------------------------------------------- #
# Landscape layer (mountains, fog, clouds, distant dome, dish)
# --------------------------------------------------------------------------- #

def ridge(points: list[tuple[float, float]], base: float) -> str:
    d = "M" + " L".join(f"{fmt(x)},{fmt(y)}" for x, y in points)
    return f"{d} L{W + 20},{base} L-20,{base} Z"


def landscape_layer(svg: Svg, ctx: dict) -> None:
    p = PHASES[ctx["phase"]]
    far, mid, near = p["mountain"]
    glow_col, glow_op = p["ridge_glow"]
    r = rng(12)

    def jagged(y0: float, amp: float, n: int, seed: int) -> list[tuple[float, float]]:
        rr = rng(seed)
        pts = []
        for i in range(n + 1):
            x = -20 + (W + 40) * i / n
            y = y0 - amp * abs(math.sin(i * 1.7 + seed)) - rr.uniform(0, amp * 0.6)
            pts.append((x, y))
        return pts

    # far range
    svg.add(f'<path d="{ridge(jagged(250, 70, 14, 3), HORIZON + 40)}" fill="{far}"/>')
    svg.add(f'<path d="{ridge(jagged(250, 70, 14, 3), HORIZON + 40)}" fill="none" stroke="{glow_col}" stroke-width="1.2" opacity="{fmt(glow_op*0.5)}"/>')
    # fog band
    svg.defs(linear_gradient("fog", [(0, SILVER, 0.0), (0.5, SILVER, p["fog"]), (1, SILVER, 0.0)], 0, 0, 1, 0))
    svg.add(f'<rect class="fog" x="-400" y="235" width="2000" height="60" fill="url(#fog)"/>')
    # mid range (with the distant dome of a second station)
    svg.add(f'<path d="{ridge(jagged(285, 55, 11, 5), HORIZON + 40)}" fill="{mid}"/>')
    svg.add(f'''
<g transform="translate(1040,262)" opacity=".9">
  <rect x="-10" y="0" width="20" height="10" fill="{near}"/>
  <path d="M-10,0 A10,10 0 0 1 10,0 Z" fill="{mix(mid, SILVER, 0.25)}"/>
  <rect x="-1" y="-10" width="2" height="10" fill="{mix(mid, SILVER, 0.5)}"/>
  <circle cx="0" cy="-11" r="1.2" fill="{CYAN}" class="blink"/>
</g>''')
    # satellite dish on a mast, slowly rotating
    svg.add(f'''
<g transform="translate(1120,300)">
  <rect x="-1.5" y="-40" width="3" height="40" fill="{near}"/>
  <g transform="translate(0,-46)">
    <g class="dish">
      <ellipse rx="16" ry="11" fill="{mix(near, SILVER, 0.55)}" stroke="{mix(near, SILVER, 0.8)}" stroke-width="1"/>
      <ellipse rx="10" ry="7" fill="none" stroke="{mix(near, SILVER, 0.85)}" stroke-width=".6" opacity=".7"/>
      <line x1="0" y1="0" x2="0" y2="-12" stroke="{mix(near, SILVER, 0.8)}" stroke-width="1"/>
      <circle cx="0" cy="-13" r="1.5" fill="{CYAN}" class="blink"/>
    </g>
  </g>
</g>''')
    # near range
    svg.add(f'<path d="{ridge(jagged(318, 40, 9, 8), HORIZON + 40)}" fill="{near}"/>')
    svg.add(f'<path d="{ridge(jagged(318, 40, 9, 8), HORIZON + 40)}" fill="none" stroke="{glow_col}" stroke-width="1" opacity="{fmt(glow_op*0.35)}"/>')
    # clouds
    clouds = []
    for i in range(4):
        cx = r.uniform(0, W)
        cy = r.uniform(120, 230)
        scale = r.uniform(0.7, 1.4)
        dur = r.uniform(110, 190)
        clouds.append(f'''
<g transform="translate(0,{fmt(cy)})"><g class="cloud" style="animation-duration:{fmt(dur)}s;animation-delay:{fmt(-r.uniform(0,dur))}s">
  <g transform="translate({fmt(cx)},0) scale({fmt(scale)})" opacity=".55" fill="{mix(far, SILVER, 0.35)}">
    <ellipse cx="0" cy="0" rx="46" ry="9"/><ellipse cx="-18" cy="-5" rx="22" ry="9"/><ellipse cx="16" cy="-6" rx="26" ry="10"/>
  </g>
</g></g>''')
    svg.add("".join(clouds))


# --------------------------------------------------------------------------- #
# Room layer: window frame, floor, shelves, fan, equations on the glass
# --------------------------------------------------------------------------- #

EQUATIONS = ["∇·E = ρ/ε₀", "iħ ∂ψ/∂t = Ĥψ", "x_{n+1} = r·xₙ(1 − xₙ)", "F = G·m₁m₂ / r²", "∂²u/∂t² = c²∇²u", "e^{iπ} + 1 = 0"]


def room_layer(svg: Svg, ctx: dict) -> None:
    p = PHASES[ctx["phase"]]
    light_col, light_op = p["room_light"]
    # floor
    svg.defs(linear_gradient("floor", [(0, "#0B1330", 1), (1, "#04060F", 1)]))
    svg.add(f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#floor)"/>')
    # perspective grid on the floor (subtle)
    lines = []
    for i in range(-6, 19):
        x_top = 600 + (i * 100 - 600) * 0.4
        lines.append(f'<line x1="{fmt(x_top)}" y1="{HORIZON}" x2="{i*100}" y2="{H}" stroke="{CYAN}" stroke-width=".6"/>')
    for k in range(1, 7):
        y = HORIZON + (H - HORIZON) * (k / 7) ** 1.8
        lines.append(f'<line x1="0" y1="{fmt(y)}" x2="{W}" y2="{fmt(y)}" stroke="{CYAN}" stroke-width=".6"/>')
    svg.add(f'<g opacity=".07">{"".join(lines)}</g>')
    # daylight falling through the window onto the floor
    if light_op > 0:
        svg.defs(linear_gradient("daylight", [(0, light_col, light_op), (1, light_col, 0.0)]))
        svg.add(f'<polygon points="200,{HORIZON} 1100,{HORIZON} 1200,{H} 60,{H}" fill="url(#daylight)"/>')
    # window glass reflections
    svg.defs(linear_gradient("glass", [(0, "#FFFFFF", 0.0), (0.5, "#FFFFFF", 0.05), (1, "#FFFFFF", 0.0)], 0, 0, 1, 1))
    svg.add(f'<rect x="0" y="0" width="{W}" height="{HORIZON}" fill="url(#glass)"/>')
    # window frame / mullions
    frame = []
    for x in (0, 300, 600, 900, 1200):
        frame.append(f'<rect x="{x-5}" y="0" width="10" height="{HORIZON+6}" fill="#070B1A"/>')
        frame.append(f'<rect x="{x-1}" y="0" width="2" height="{HORIZON+6}" fill="#1A2440"/>')
    frame.append(f'<rect x="0" y="{HORIZON-4}" width="{W}" height="14" fill="#0A1024"/>')
    frame.append(f'<rect x="0" y="{HORIZON-4}" width="{W}" height="2" fill="#243052"/>')
    frame.append(f'<rect x="0" y="0" width="{W}" height="18" fill="#070B1A"/>')
    frame.append(f'<rect x="0" y="18" width="{W}" height="2" fill="#1A2440"/>')
    svg.add("".join(frame))
    # equations drifting on the glass (HUD projection)
    r = rng(13)
    eq = []
    for i, formula in enumerate(EQUATIONS):
        x = 60 + i * 190 + r.uniform(-20, 20)
        y = r.uniform(60, 280)
        eq.append(f'<g transform="translate({fmt(x)},{fmt(y)})"><g class="eq" style="animation-delay:{fmt(-r.uniform(0,28))}s">'
                  f'{text(0, 0, formula, size=11, fill=ICE, opacity=0.55)}</g></g>')
    svg.add("".join(eq))
    # ceiling fan
    svg.add(f'''
<g transform="translate(600,20)">
  <rect x="-2" y="0" width="4" height="26" fill="#1B2440"/>
  <g transform="translate(0,30)">
    <circle r="7" fill="#223055" stroke="#33446E" stroke-width="1"/>
    <g class="fan">
      <ellipse cx="34" cy="0" rx="34" ry="5" fill="#1F2A4A" opacity=".9"/>
      <ellipse cx="-34" cy="0" rx="34" ry="5" fill="#1F2A4A" opacity=".9"/>
      <ellipse cx="0" cy="0" rx="5" ry="3" fill="#1F2A4A" transform="rotate(90)" opacity=".8"/>
    </g>
    <circle r="2.2" fill="{CYAN}" opacity=".7"/>
  </g>
</g>''')
    # bookshelf on the left wall
    spines = []
    r2 = rng(14)
    x = 0
    palette_spines = ["#1E3A8A", "#312E81", "#0F766E", "#3B0764", "#1E293B", "#334155", "#0C4A6E"]
    while x < 110:
        w = r2.choice([6, 8, 10, 12])
        h = r2.choice([30, 34, 38, 42])
        col = r2.choice(palette_spines)
        spines.append(f'<rect x="{x}" y="{46 - h}" width="{w}" height="{h}" fill="{col}" stroke="#0A0F1F" stroke-width=".6"/>')
        x += w + 1
    svg.add(f'''
<g transform="translate(40,{HORIZON + 12})">
  <rect x="-6" y="-60" width="130" height="4" fill="#1A2440"/>
  <rect x="-6" y="46" width="130" height="4" fill="#1A2440"/>
  <g>{"".join(spines)}</g>
  <g transform="translate(0,-56)">
    <rect x="0" y="-26" width="9" height="26" fill="#1E3A8A"/><rect x="11" y="-30" width="7" height="30" fill="#0F766E"/>
    <rect x="20" y="-22" width="11" height="22" fill="#312E81"/>
    <g transform="translate(62,-12)"><circle r="11" fill="none" stroke="{ICE}" stroke-width="1" opacity=".7"/>
      <ellipse rx="11" ry="4" fill="none" stroke="{ICE}" stroke-width=".7" opacity=".6"/>
      <line x1="0" y1="-14" x2="0" y2="14" stroke="{MUTED}" stroke-width=".8"/></g>
    {text(95, -4, "770445", size=6, fill=DIM, letter_spacing=1)}
  </g>
</g>''')
    # wall sign with the station name (and the hidden PG monogram etched beside it)
    svg.add(f'''
<g transform="translate(140,{HORIZON - 70})" opacity=".0">
</g>''')


# --------------------------------------------------------------------------- #
# Desk layer: desk, monitors, keyboard, mug, plant, developer, lamp, scope
# --------------------------------------------------------------------------- #

LORENZ_CACHE: list[tuple[float, float]] | None = None


def lorenz_path(width: float, height: float, steps: int = 2600) -> str:
    """Lorenz attractor (sigma=10, rho=28, beta=8/3) integrated with RK4, projected to x-z."""
    global LORENZ_CACHE
    if LORENZ_CACHE is None:
        sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0

        def f(s):
            x, y, z = s
            return (sigma * (y - x), x * (rho - z) - y, x * y - beta * z)

        s = (0.1, 0.0, 0.0)
        dt = 0.008
        pts = []
        for i in range(steps + 400):
            k1 = f(s)
            k2 = f(tuple(s[j] + dt / 2 * k1[j] for j in range(3)))
            k3 = f(tuple(s[j] + dt / 2 * k2[j] for j in range(3)))
            k4 = f(tuple(s[j] + dt * k3[j] for j in range(3)))
            s = tuple(s[j] + dt / 6 * (k1[j] + 2 * k2[j] + 2 * k3[j] + k4[j]) for j in range(3))
            if i >= 400:
                pts.append((s[0], s[2]))
        LORENZ_CACHE = pts
    pts = LORENZ_CACHE
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    d = []
    for i, (x, z) in enumerate(pts[::3]):
        px = (x - x0) / (x1 - x0) * width
        py = height - (z - z0) / (z1 - z0) * height
        d.append(("M" if i == 0 else "L") + f"{fmt(px,1)},{fmt(py,1)}")
    return "".join(d)


CODE_LINES = [
    ("kw", "struct"), ("id", " FlowKey { "), ("ty", "IpAddress"), ("id", " src, dst; "), ("ty", "uint16_t"), ("id", " sport, dport; };"),
]

CODE_SNIPPET = [
    [("kw", "class "), ("ty", "FlowTable"), ("id", " {")],
    [("id", "  "), ("kw", "void "), ("fn", "ingest"), ("id", "(Packet& p) {")],
    [("id", "    auto key = "), ("fn", "five_tuple"), ("id", "(p);")],
    [("id", "    flows_[key]."), ("fn", "update"), ("id", "(p.bytes, p.dir);")],
    [("id", "    "), ("kw", "if "), ("id", "(p.tls.sni) "), ("fn", "classify"), ("id", "(key, *p.tls.sni);")],
    [("id", "  }")],
    [("id", "};")],
    [("cm", "// PRINCE GOYAL · observatory build 770445")],
    [("kw", "def "), ("fn", "mastery"), ("id", "(evidence: list[Attempt]) -> float:")],
    [("id", "    w = ["), ("fn", "recency"), ("id", "(a.t) * a.score "), ("kw", "for "), ("id", "a "), ("kw", "in "), ("id", "evidence]")],
    [("id", "    "), ("kw", "return "), ("fn", "sum"), ("id", "(w) / "), ("fn", "max"), ("id", "(1, len(w))")],
]

CODE_COLORS = {"kw": VIOLET, "ty": ICE, "fn": CYAN, "id": SILVER, "cm": MUTED}


def monitor(x, y, w, h, body_id: str, content: str, glow: float, tilt: str = "") -> str:
    return f'''
<g transform="translate({x},{y}){tilt}">
  <rect x="-6" y="-6" width="{w+12}" height="{h+12}" rx="5" fill="#0A1024" stroke="#26314F" stroke-width="1.2"/>
  <rect x="0" y="0" width="{w}" height="{h}" rx="2" fill="#070C1C"/>
  <rect x="0" y="0" width="{w}" height="{h}" rx="2" fill="url(#screen)" opacity="{fmt(0.5+0.5*glow)}"/>
  <clipPath id="{body_id}"><rect x="2" y="2" width="{w-4}" height="{h-4}"/></clipPath>
  <g clip-path="url(#{body_id})">{content}</g>
  <rect x="0" y="0" width="{w}" height="{h}" rx="2" fill="none" stroke="{CYAN}" stroke-width=".6" opacity=".35"/>
  <rect x="{w/2-10}" y="{h+6}" width="20" height="14" fill="#141C36"/>
  <rect x="{w/2-30}" y="{h+19}" width="60" height="4" rx="2" fill="#1B2440"/>
</g>'''


def center_screen_content(w, h) -> str:
    lines = []
    for i, segs in enumerate(CODE_SNIPPET):
        y = 16 + i * 10.5
        spans = "".join(f'<tspan fill="{CODE_COLORS[k]}">{t}</tspan>' for k, t in segs)
        spans = spans.replace("&", "&amp;").replace("<", "&lt;").replace("&lt;tspan", "<tspan").replace("&lt;/tspan", "</tspan")
        lines.append(f'<text class="code-line" style="animation-delay:{fmt(i*0.9)}s" x="8" y="{fmt(y)}" '
                     f'font-family="{FONT_MONO}" font-size="7.5">{spans}</text>')
    cursor = f'<rect class="cursor" x="8" y="{16 + len(CODE_SNIPPET)*10.5 - 7}" width="4.5" height="8" fill="{CYAN}"/>'
    header = (f'<rect x="0" y="0" width="{w}" height="9" fill="#0E1733"/>'
              f'{text(6, 6.5, "km_api / flows.cpp", size=5.5, fill=MUTED)}'
              f'{text(w-6, 6.5, "UTF-8  LF  C++20", size=5, fill=DIM, anchor="end")}')
    return header + "".join(lines) + cursor


def left_screen_content(w, h) -> str:
    path = lorenz_path(w - 16, h - 24)
    return f'''
{text(6, 9, "LORENZ  σ=10  ρ=28  β=8/3", size=5.5, fill=MUTED, letter_spacing=0.5)}
<g transform="translate(8,16)">
  <path class="lorenz" d="{path}" fill="none" stroke="{CYAN}" stroke-width=".7" opacity=".9"/>
</g>'''


def right_screen_content(w, h, repo_names: list[str]) -> str:
    rows = []
    for i, name in enumerate(repo_names[:8]):
        y = 18 + i * 9
        rows.append(f'{text(8, y, name, size=5.8, fill=SILVER)}')
        rows.append(f'<circle cx="{w-8}" cy="{y-2}" r="1.3" fill="{CYAN if i < 3 else DIM}"/>')
    return (f'{text(6, 9, "ARCHIVE INDEX  //  repos", size=5.5, fill=MUTED, letter_spacing=0.5)}'
            f'<rect class="scanline" x="2" y="10" width="{w-4}" height="8" fill="{CYAN}" opacity=".12"/>'
            + "".join(rows))


def desk_layer(svg: Svg, ctx: dict, repo_names: list[str]) -> None:
    p = PHASES[ctx["phase"]]
    glow = p["monitor_glow"]
    svg.defs(linear_gradient("screen", [(0, "#0C1A3A", 1), (1, "#07102A", 1)]))
    svg.defs(linear_gradient("desk", [(0, "#1B2544", 1), (1, "#111A33", 1)]))
    svg.defs(radial_gradient("monitorlight", [(0, CYAN, 0.22 * glow), (1, CYAN, 0.0)]))
    # monitor glow on the wall/desk
    svg.add(f'<ellipse cx="350" cy="380" rx="300" ry="110" fill="url(#monitorlight)"/>')
    # monitors (left, right, centre)
    svg.add(monitor(118, 268, 118, 82, "clipL", left_screen_content(118, 82), glow, " rotate(-6 59 41)"))
    svg.add(monitor(468, 268, 118, 82, "clipR", right_screen_content(118, 82, repo_names), glow, " rotate(6 59 41)"))
    svg.add(monitor(250, 244, 206, 118, "clipC", center_screen_content(206, 118), glow))
    # desk slab
    svg.add(f'''
<g>
  <polygon points="110,386 600,386 640,420 70,420" fill="url(#desk)" stroke="#2A3658" stroke-width="1"/>
  <rect x="70" y="420" width="570" height="7" fill="#0C1328"/>
  <rect x="88" y="427" width="10" height="110" fill="#0C1328"/><rect x="612" y="427" width="10" height="110" fill="#0C1328"/>
  {text(118, 414, "P. GOYAL  ·  STATION PG-770445", size=6.5, fill=MUTED, anchor="start", letter_spacing=1.4)}
</g>''')
    # keyboard with glowing keys
    keys = []
    r = rng(15)
    for row in range(3):
        for col in range(16):
            kx, ky = 290 + col * 8.2 + row * 2.5, 392 + row * 5.2
            lit = r.random() < 0.18
            cls = ' class="key"' if lit else ""
            delay = f' style="animation-delay:{fmt(-r.uniform(0,3))}s"' if lit else ""
            keys.append(f'<rect{cls}{delay} x="{fmt(kx)}" y="{fmt(ky)}" width="6.6" height="4" rx=".8" fill="{CYAN if lit else "#1E2A4C"}" opacity="{".8" if lit else "1"}"/>')
    svg.add(f'''
<g>
  <rect x="282" y="388" width="150" height="20" rx="3" fill="{CYAN}" opacity=".10" filter="url(#softglow)"/>
  <polygon points="284,388 428,388 434,408 278,408" fill="#121B37" stroke="#2A3658" stroke-width=".8"/>
  {"".join(keys)}
</g>''')
    # coffee mug with steam
    svg.add(f'''
<g transform="translate(548,392)">
  <path class="steam" d="M-6,-4 c-3,-6 3,-9 0,-15" fill="none" stroke="{SILVER}" stroke-width="1.2" stroke-linecap="round" opacity=".5"/>
  <path class="steam" style="animation-delay:-1.1s" d="M0,-4 c-3,-6 3,-9 0,-15" fill="none" stroke="{SILVER}" stroke-width="1.2" stroke-linecap="round" opacity=".5"/>
  <path class="steam" style="animation-delay:-2.2s" d="M6,-4 c-3,-6 3,-9 0,-15" fill="none" stroke="{SILVER}" stroke-width="1.2" stroke-linecap="round" opacity=".5"/>
  <rect x="-10" y="-4" width="20" height="16" rx="2" fill="#2B3A66" stroke="#415582" stroke-width=".8"/>
  <path d="M10,0 a5,5 0 0 1 0,10" fill="none" stroke="#415582" stroke-width="2"/>
  <rect x="-10" y="-4" width="20" height="3" fill="#1E2A4C"/>
  {pg_monogram(0, 4, 4, stroke=ICE, ring=VIOLET, spin=False, opacity=0.8, stroke_width=0.9)}
</g>''')
    # plant on the desk (left)
    svg.add(f'''
<g transform="translate(140,388)">
  <g class="sway">
    <path d="M0,0 c-14,-10 -16,-28 -4,-36 c6,10 6,24 4,36 z" fill="#1F7A6B"/>
    <path d="M0,0 c14,-12 14,-30 2,-40 c-6,12 -6,26 -2,40 z" fill="#2A9D8F"/>
    <path d="M0,0 c-4,-14 2,-30 12,-34 c0,14 -6,26 -12,34 z" fill="#1A6E5C"/>
    <path d="M0,0 c4,-12 -2,-26 -12,-30 c-2,12 4,22 12,30 z" fill="#35B19F"/>
  </g>
  <polygon points="-11,0 11,0 8,16 -8,16" fill="#2B3A66" stroke="#415582" stroke-width=".8"/>
</g>''')
    # oscilloscope / instrument on the desk's right
    svg.add(f'''
<g transform="translate(590,352)">
  <rect x="0" y="0" width="46" height="34" rx="3" fill="#121B37" stroke="#2A3658" stroke-width=".8"/>
  <rect x="4" y="4" width="28" height="22" fill="#060B1A"/>
  <path class="scope" d="M5,15 q3,-9 6,0 t6,0 t6,0 t6,0 t6,0" fill="none" stroke="{CYAN}" stroke-width=".9"/>
  <circle cx="39" cy="9" r="2.2" fill="#1E2A4C" stroke="{MUTED}" stroke-width=".6"/>
  <circle cx="39" cy="18" r="2.2" fill="#1E2A4C" stroke="{MUTED}" stroke-width=".6"/>
  <circle cx="39" cy="26" r="1.5" fill="{VIOLET}" class="blink"/>
</g>''')
    # the developer (3/4 back view) in a chair
    svg.add(f'''
<g transform="translate(352,392)">
  <!-- chair back -->
  <rect x="-34" y="18" width="68" height="78" rx="12" fill="#121A33" stroke="#2A3658" stroke-width="1"/>
  <rect x="-3" y="96" width="6" height="34" fill="#141C36"/>
  <path d="M-34,130 h68" stroke="#1B2440" stroke-width="5" stroke-linecap="round"/>
  <!-- torso -->
  <path d="M-30,52 c0,-22 12,-32 30,-32 c18,0 30,10 30,32 v30 h-60 z" fill="#1F2B52"/>
  <path d="M-30,52 c0,-22 12,-32 30,-32 c18,0 30,10 30,32" fill="none" stroke="#33446E" stroke-width="1"/>
  <!-- arms to the keyboard -->
  <path class="type" d="M-26,40 c-10,-6 -20,-14 -24,-26" fill="none" stroke="#1F2B52" stroke-width="9" stroke-linecap="round"/>
  <path class="type" style="animation-delay:-.25s" d="M26,40 c10,-6 20,-14 24,-26" fill="none" stroke="#1F2B52" stroke-width="9" stroke-linecap="round"/>
  <!-- head -->
  <rect x="-5" y="4" width="10" height="16" fill="#C99A7A"/>
  <circle cx="0" cy="-2" r="19" fill="#D6A78A"/>
  <path d="M-19,-6 c0,-16 10,-24 19,-24 c9,0 19,8 19,24 c-6,-7 -12,-9 -19,-9 c-7,0 -13,2 -19,9 z" fill="#1A1326"/>
  <!-- headset band -->
  <path d="M-19,-6 a19,19 0 0 1 38,0" fill="none" stroke="#2F3F6E" stroke-width="2.5"/>
  <circle cx="-19" cy="-2" r="4" fill="#2F3F6E"/><circle cx="19" cy="-2" r="4" fill="#2F3F6E"/>
  <circle cx="19" cy="-2" r="1.3" fill="{CYAN}" class="blink"/>
</g>''')


# --------------------------------------------------------------------------- #
# Telescope + hologram + Nova + readout
# --------------------------------------------------------------------------- #

PLANET_STYLE = {
    "Mercury": ("#B8B8C8", 1.6), "Venus": ("#F3E3B2", 2.2), "Earth": (ICE, 2.3), "Mars": ("#E08B6A", 1.9),
    "Jupiter": ("#E9C9A0", 3.6), "Saturn": ("#E6D5A8", 3.2), "Uranus": ("#9FE3EA", 2.6), "Neptune": ("#6E8CFF", 2.5),
}


def hologram_markup(cx: float, cy: float, planets: list[dict]) -> str:
    """Top-down solar map on a tilted rotating disc; planet angles are the computed heliocentric longitudes."""
    radii = {"Mercury": 14, "Venus": 21, "Earth": 28, "Mars": 36, "Jupiter": 47, "Saturn": 56, "Uranus": 64, "Neptune": 72}
    parts = []
    for name, rad in radii.items():
        parts.append(f'<circle r="{rad}" fill="none" stroke="{CYAN}" stroke-width=".6" opacity=".35"/>')
    for pl in planets:
        col, size = PLANET_STYLE[pl["name"]]
        ang = math.radians(pl["longitude_deg"])
        rad = radii[pl["name"]]
        px, py = rad * math.cos(ang), -rad * math.sin(ang)    # +y up: counter-clockwise like a real orbit map
        parts.append(f'<circle cx="{fmt(px)}" cy="{fmt(py)}" r="{size}" fill="{col}" filter="url(#softglow)"/>')
        if pl["name"] == "Saturn":
            parts.append(f'<ellipse cx="{fmt(px)}" cy="{fmt(py)}" rx="6" ry="2" fill="none" stroke="{col}" stroke-width=".7" transform="rotate(-20 {fmt(px)} {fmt(py)})"/>')
    parts.append(f'<circle r="4.5" fill="{WARM}" filter="url(#softglow)"/>')
    disc = "".join(parts)
    return f'''
<g transform="translate({cx},{cy})">
  <polygon points="-10,120 10,120 90,-10 -90,-10" fill="url(#holocone)" opacity=".9"/>
  <g transform="scale(1,0.42)" class="holo-flicker">
    <g class="holo-spin">{disc}</g>
    <circle r="78" fill="none" stroke="{CYAN}" stroke-width="1" opacity=".5"/>
    <circle class="holo-ring" r="78" fill="none" stroke="{CYAN}" stroke-width="1.2"/>
  </g>
  <ellipse cx="0" cy="120" rx="22" ry="6" fill="#121B37" stroke="#2A3658" stroke-width="1"/>
  <ellipse cx="0" cy="118" rx="12" ry="3" fill="{CYAN}" opacity=".7" filter="url(#softglow)"/>
</g>'''


def telescope_markup(x: float, y: float) -> str:
    return f'''
<g transform="translate({x},{y})">
  <!-- pier -->
  <rect x="-7" y="0" width="14" height="110" fill="#121B37" stroke="#2A3658" stroke-width="1"/>
  <polygon points="-34,110 34,110 40,122 -40,122" fill="#0F172E" stroke="#2A3658" stroke-width="1"/>
  <circle cx="0" cy="0" r="12" fill="#1B2544" stroke="#33446E" stroke-width="1.2"/>
  <!-- tube, slowly re-pointing -->
  <g class="scope-aim">
    <g transform="rotate(-34)">
      <rect x="-30" y="-9" width="150" height="18" rx="4" fill="#28365E" stroke="#4A5C8C" stroke-width="1.2"/>
      <rect x="100" y="-11" width="24" height="22" rx="3" fill="#33446E" stroke="#4A5C8C" stroke-width="1"/>
      <rect x="-42" y="-6" width="14" height="12" rx="2" fill="#33446E"/>
      <rect x="20" y="-15" width="30" height="6" rx="2" fill="#33446E"/>
      <rect x="-30" y="-9" width="150" height="4" fill="#FFFFFF" opacity=".08"/>
      <circle cx="123" cy="0" r="7" fill="{ICE}" opacity=".25"/>
      <circle cx="-42" cy="0" r="2" fill="{CYAN}" class="blink"/>
    </g>
  </g>
  <circle r="4" fill="#33446E"/>
</g>'''


def readout_markup(ctx: dict) -> str:
    moon = ctx["moon"]
    stamp = ctx["now"].strftime("%Y-%m-%d  %H:%M")
    tz = OBSERVER["timezone"]
    lines = [
        f"T  {stamp}  {tz}",
        f"☾  {moon['name'].upper()}  ·  {moon['illuminated_fraction']*100:.0f}% ILLUMINATED  ·  AGE {moon['age_days']:.1f} d",
    ]
    if ctx["sunrise"] and ctx["sunset"]:
        lines.append(f"☀  RISE {ctx['sunrise']}  ·  SET {ctx['sunset']}  ·  {ctx['season'].upper()}")
    rows = "".join(text(10, 16 + i * 12, s, size=7, fill=ICE if i == 0 else SILVER, opacity=0.9) for i, s in enumerate(lines))
    return f'''
<g transform="translate(630,40)">
  <rect x="0" y="0" width="352" height="{10 + 12*len(lines)}" rx="3" fill="{NAVY}" opacity=".82" stroke="{LINE}" stroke-width="1"/>
  <rect x="0" y="0" width="3" height="{10 + 12*len(lines)}" fill="{CYAN}"/>
  {rows}
  {text(344, 9, "SKY READOUT · COMPUTED", size=5, fill=MUTED, anchor="end", letter_spacing=1)}
</g>'''


def nova_layer(svg: Svg, ctx: dict, sleeping: bool) -> None:
    svg.defs(nova_defs())
    if sleeping:
        svg.add(nova(200, 470, 0.8, expression="sleep", bob=False))
        return
    # a floating particle Nova chases near the window, and Nova's tour of the room
    svg.add(f'<circle class="mote" r="2.2" fill="{CYAN}" filter="url(#softglow)"/>')
    svg.add(f'<g class="nova-tour">{nova(0, 0, 0.78, expression="curious", scan=False)}</g>')
    svg.add(f'<g class="nova-tour nova-scanner" opacity="0">{nova(0, 0, 0.78, expression="focused", scan=True)}</g>')


# --------------------------------------------------------------------------- #
# CSS for the whole scene
# --------------------------------------------------------------------------- #

def scene_css(ctx: dict) -> str:
    return f"""
.tw {{ animation: twinkle 4s ease-in-out infinite; }}
@keyframes twinkle {{ 0%,100% {{ opacity: .25 }} 50% {{ opacity: 1 }} }}
.blink {{ animation: blink 2.6s ease-in-out infinite; }}
@keyframes blink {{ 0%,100% {{ opacity: .25 }} 50% {{ opacity: 1 }} }}
.fog {{ animation: fogdrift 140s linear infinite; }}
@keyframes fogdrift {{ 0% {{ transform: translateX(0) }} 100% {{ transform: translateX(400px) }} }}
.cloud {{ animation: clouddrift 150s linear infinite; }}
@keyframes clouddrift {{ 0% {{ transform: translateX(-1300px) }} 100% {{ transform: translateX(1300px) }} }}
.fan {{ animation: spin 3.6s linear infinite; transform-origin: 0 0; }}
@keyframes spin {{ to {{ transform: rotate(360deg) }} }}
.dish {{ animation: dish 38s ease-in-out infinite; }}
@keyframes dish {{ 0%,100% {{ transform: scaleX(1) }} 50% {{ transform: scaleX(-1) }} }}
.eq {{ animation: eqdrift 30s ease-in-out infinite; }}
@keyframes eqdrift {{ 0% {{ opacity: 0; transform: translateY(14px) }} 20%,70% {{ opacity: 1 }} 100% {{ opacity: 0; transform: translateY(-26px) }} }}
.sat {{ animation: satpath 140s linear infinite; }}
.sat-a {{ animation-duration: 160s; animation-delay: -40s; offset-path: path('M-20,120 L1220,60'); }}
.sat-b {{ animation-duration: 120s; animation-delay: -90s; offset-path: path('M1220,30 L-20,180'); }}
.sat-c {{ animation-duration: 190s; animation-delay: -60s; offset-path: path('M-40,170 L1240,90'); }}
@keyframes satpath {{ from {{ offset-distance: 0% }} to {{ offset-distance: 100% }} }}
.meteor {{ opacity: 0; animation: meteor 11s linear infinite; }}
.m1 {{ offset-path: path('M300,20 L560,120'); animation-delay: 3s; }}
.m2 {{ offset-path: path('M900,30 L1120,140'); animation-delay: 8.5s; animation-duration: 13s; }}
@keyframes meteor {{ 0%,88% {{ opacity: 0; offset-distance: 0% }} 90% {{ opacity: 1 }} 100% {{ opacity: 0; offset-distance: 100% }} }}
.parab {{ animation: parab 45s linear infinite; opacity: 0; }}
@keyframes parab {{ 0%,60% {{ opacity: 0 }} 63%,70% {{ opacity: 1 }} 80%,100% {{ opacity: 0 }} }}
.craft {{ offset-path: path('M1240,210 L-60,150'); animation: craft 95s linear infinite; }}
@keyframes craft {{ from {{ offset-distance: 0% }} to {{ offset-distance: 100% }} }}
.steam {{ animation: steam 3.4s ease-in-out infinite; }}
@keyframes steam {{ 0% {{ opacity: 0; transform: translateY(2px) }} 40% {{ opacity: .55 }} 100% {{ opacity: 0; transform: translateY(-9px) }} }}
.sway {{ animation: sway 6s ease-in-out infinite; transform-origin: 0 0; }}
@keyframes sway {{ 0%,100% {{ transform: rotate(-2deg) }} 50% {{ transform: rotate(2deg) }} }}
.key {{ animation: keypulse 2.4s ease-in-out infinite; }}
@keyframes keypulse {{ 0%,100% {{ opacity: .25 }} 50% {{ opacity: 1 }} }}
.scope {{ stroke-dasharray: 60 80; animation: scope 2.2s linear infinite; }}
@keyframes scope {{ to {{ stroke-dashoffset: -140 }} }}
.type {{ animation: typing .5s ease-in-out infinite; }}
@keyframes typing {{ 0%,100% {{ transform: translateY(0) }} 50% {{ transform: translateY(1.2px) }} }}
.code-line {{ opacity: 0; animation: codeline 12s linear infinite; }}
@keyframes codeline {{ 0% {{ opacity: 0 }} 4%,85% {{ opacity: 1 }} 95%,100% {{ opacity: 0 }} }}
.cursor {{ animation: cursor 1s steps(2) infinite; }}
@keyframes cursor {{ to {{ opacity: 0 }} }}
.lorenz {{ stroke-dasharray: 2400; stroke-dashoffset: 2400; animation: draw 16s linear infinite; }}
@keyframes draw {{ 0% {{ stroke-dashoffset: 2400; opacity: 1 }} 80% {{ stroke-dashoffset: 0; opacity: 1 }} 92% {{ opacity: 0 }} 100% {{ stroke-dashoffset: 2400; opacity: 0 }} }}
.scanline {{ animation: scanline 6s ease-in-out infinite; }}
@keyframes scanline {{ 0%,100% {{ transform: translateY(0) }} 50% {{ transform: translateY(63px) }} }}
.scope-aim {{ animation: aim 36s ease-in-out infinite; transform-origin: 0 0; }}
@keyframes aim {{ 0%,40% {{ transform: rotate(0deg) }} 48%,70% {{ transform: rotate(-9deg) }} 78%,100% {{ transform: rotate(0deg) }} }}
.holo-spin {{ animation: spin 40s linear infinite; transform-origin: 0 0; }}
.holo-ring {{ animation: holoring 3s ease-out infinite; transform-origin: 0 0; }}
@keyframes holoring {{ 0% {{ transform: scale(.2); opacity: .8 }} 100% {{ transform: scale(1); opacity: 0 }} }}
.holo-flicker {{ animation: flicker 7s linear infinite; }}
@keyframes flicker {{ 0%,100% {{ opacity: .95 }} 47% {{ opacity: .95 }} 48% {{ opacity: .6 }} 49% {{ opacity: .95 }} 73% {{ opacity: .95 }} 74% {{ opacity: .7 }} 75% {{ opacity: .95 }} }}
.mote {{ offset-path: path('M660,150 C 700,100 780,130 740,190 C 710,230 630,210 660,150'); animation: mote 9s ease-in-out infinite; }}
@keyframes mote {{ from {{ offset-distance: 0% }} to {{ offset-distance: 100% }} }}
.nova-tour {{ animation: tour 60s ease-in-out infinite; }}
@keyframes tour {{
  0%,14%   {{ transform: translate(353px,205px) }}
  22%,34%  {{ transform: translate(760px,180px) }}
  42%,54%  {{ transform: translate(905px,300px) }}
  62%,74%  {{ transform: translate(700px,150px) }}
  82%,100% {{ transform: translate(353px,205px) }}
}}
.nova-scanner {{ animation: tour 60s ease-in-out infinite, scanner 60s linear infinite; }}
@keyframes scanner {{ 0%,22% {{ opacity: 0 }} 24%,33% {{ opacity: 1 }} 35%,100% {{ opacity: 0 }} }}
{NOVA_CSS}
"""


# --------------------------------------------------------------------------- #
# Assembly
# --------------------------------------------------------------------------- #

def load_repo_names() -> list[str]:
    path = ASSETS / "statistics" / "data" / "repos.json"
    if not path.exists():
        return ["Adavanced-Packet-Analyzer", "Knowledge-Max", "Portfolio-prince", "seating-plan"]
    repos = json.loads(path.read_text(encoding="utf-8"))
    repos = [r for r in repos if not r["fork"] and r["size"] > 0]
    repos.sort(key=lambda r: r["pushed_at"], reverse=True)
    return [r["name"] for r in repos]


def days_since_last_contribution() -> int | None:
    path = ASSETS / "statistics" / "data" / "contributions.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    active = [d["date"] for d in data["days"] if d["count"] > 0]
    if not active:
        return None
    last = datetime.fromisoformat(active[-1]).replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - last).days


def build_scene(ctx: dict, sleeping: bool | None = None) -> Svg:
    phase = ctx["phase"]
    moon = ctx["moon"]
    if sleeping is None:
        idle = days_since_last_contribution()
        sleeping = idle is not None and idle > 21
    desc = (f"Prince Goyal's observatory station at {ctx['now'].strftime('%H:%M')} local time ({phase}). "
            f"A developer codes at a three-monitor workstation while NOVA, a small floating robot, tours the room; "
            f"a telescope points through the panoramic window at a {moon['name'].lower()} "
            f"({moon['illuminated_fraction']*100:.0f}% illuminated) over layered mountains. "
            f"The desk hologram shows the planets at their computed heliocentric positions. "
            f"Sky lighting, Moon phase and planet positions are calculated; the rest is artwork.")
    svg = Svg(W, H, f"The Midnight Observatory - {PHASES[phase]['label'].title()}", desc)
    svg.css(scene_css(ctx))
    svg.defs(glow_filter("softglow", 2.5, 1.0))
    svg.defs(radial_gradient("moonglow", [(0, "#E8EDF5", 0.35), (1, "#E8EDF5", 0.0)]))
    svg.defs(linear_gradient("meteorgrad", [(0, "#FFFFFF", 0.95), (1, "#FFFFFF", 0.0)], 0, 0, 1, 0))
    svg.defs(linear_gradient("holocone", [(0, CYAN, 0.0), (1, CYAN, 0.16)], 0, 1, 0, 0))
    sky_layer(svg, ctx)
    landscape_layer(svg, ctx)
    room_layer(svg, ctx)
    svg.add(readout_markup(ctx))
    svg.add(telescope_markup(905, 372))
    svg.add(hologram_markup(760, 270, ctx["planets"]))
    desk_layer(svg, ctx, load_repo_names())
    nova_layer(svg, ctx, sleeping)
    # station plate on the wall (name integrated into the environment) + etched monogram
    svg.add(f'''
<g transform="translate(1040,{HORIZON + 30})">
  <rect x="0" y="0" width="130" height="34" rx="3" fill="{PANEL}" stroke="{LINE}" stroke-width="1"/>
  {text(10, 14, "MIDNIGHT OBSERVATORY", size=6.5, fill=MUTED, letter_spacing=1.4)}
  {text(10, 27, "PRINCE GOYAL", size=9.5, fill=SILVER, weight="600", family=FONT_DISPLAY, letter_spacing=2.2)}
  {pg_monogram(116, 17, 7, stroke=CYAN, ring=VIOLET, spin=True, opacity=0.9, stroke_width=1)}
</g>''')
    # phase label (small, bottom-left) and generation stamp
    svg.add(text(14, H - 10, f"{PHASES[phase]['label']} · {ctx['phase_method'].upper()} · RENDERED {ctx['now'].strftime('%Y-%m-%d %H:%M')} {OBSERVER['timezone']}", size=7, fill=DIM, letter_spacing=1))
    return svg


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=list(PHASES), help="force a lighting phase")
    parser.add_argument("--all-phases", action="store_true", help="also write one preview per phase")
    parser.add_argument("--time", help="override the UTC time, ISO format (testing)")
    parser.add_argument("--sleep", action="store_true", help="force NOVA's sleep mode")
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ctx = build_context(args.phase, args.time)
    svg = build_scene(ctx, sleeping=True if args.sleep else None)
    out = svg.save(OUT_DIR / "observatory.svg")
    print(f"wrote {out} ({out.stat().st_size/1024:.1f} KB) phase={ctx['phase']} moon={ctx['moon']['name']} "
          f"{ctx['moon']['illuminated_fraction']*100:.0f}%")
    (OUT_DIR / "sky_state.json").write_text(json.dumps({
        "rendered_at_local": ctx["now"].isoformat(timespec="minutes"),
        "phase": ctx["phase"], "phase_method": ctx["phase_method"], "sun_altitude_deg": ctx["sun_altitude"],
        "sunrise": ctx["sunrise"], "sunset": ctx["sunset"], "season": ctx["season"],
        "moon": ctx["moon"], "planets": ctx["planets"], "observer": OBSERVER,
    }, indent=1, ensure_ascii=False), encoding="utf-8")
    if args.all_phases:
        for phase in PHASES:
            pctx = dict(ctx, phase=phase)
            path = build_scene(pctx, sleeping=False).save(OUT_DIR / f"observatory_{phase}.svg")
            print(f"wrote {path}")
        build_scene(dict(ctx, phase="night"), sleeping=True).save(OUT_DIR / "observatory_sleep.svg")


if __name__ == "__main__":
    main()
