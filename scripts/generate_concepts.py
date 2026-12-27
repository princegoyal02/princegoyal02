"""
Five design-concept previews -> docs/concepts/concept-0N.svg (+ PNG when rasterised).

01 The Midnight Observatory   - the implemented concept (the real scene generator)
02 The Quantum Workshop        - underground laboratory with an accelerator ring
03 The Interstellar Engineer   - developer aboard a spacecraft passing a planetary system
04 The Digital Ecosystem       - floating island where projects are structures
05 The Time Traveller          - one workstation spanning 1843 -> 1984 -> 2100

Static concept art (no animation) built from the shared design system so the
five can be compared on equal footing.  See docs/CONCEPTS.md for the comparison.
"""

from __future__ import annotations

import math
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ROOT, CYAN, DIM, FONT_DISPLAY, FONT_MONO, ICE, LINE, MUTED, NAVY, PANEL, SILVER, SPACE, VIOLET,  # noqa: E402
                    WARM, Svg, fmt, glow_filter, linear_gradient, mix, nova, nova_defs, pg_monogram, radial_gradient, rng,
                    star_field, text)

OUT_DIR = ROOT / "docs" / "concepts"
W, H = 1200, 560
TEAL = "#2DD4BF"
BRASS = "#C9A961"
PHOSPHOR = "#5EF38C"


# --------------------------------------------------------------------------- #
# shared pieces
# --------------------------------------------------------------------------- #

def title_plate(svg: Svg, number: str, name: str, tagline: str) -> None:
    svg.add(f'<rect x="24" y="{H-70}" width="430" height="48" rx="4" fill="{SPACE}" opacity=".82" stroke="{LINE}"/>')
    svg.add(f'<rect x="24" y="{H-70}" width="4" height="48" fill="{CYAN}"/>')
    svg.add(text(40, H - 50, f"CONCEPT {number}", size=9, fill=CYAN, letter_spacing=3))
    svg.add(text(40, H - 32, name, size=15, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=1.5))
    svg.add(text(448, H - 32, tagline, size=8, fill=MUTED, anchor="end"))


def developer(x: float, y: float, scale: float = 1.0, shirt: str = "#1F2B52", hair: str = "#1A1326") -> str:
    """Seated developer, 3/4 back view, head centred near (x, y)."""
    return f'''
<g transform="translate({x},{y}) scale({scale})">
  <rect x="-34" y="18" width="68" height="78" rx="12" fill="#121A33" stroke="#2A3658" stroke-width="1"/>
  <path d="M-30,52 c0,-22 12,-32 30,-32 c18,0 30,10 30,32 v30 h-60 z" fill="{shirt}"/>
  <path d="M-26,40 c-10,-6 -20,-14 -24,-26" fill="none" stroke="{shirt}" stroke-width="9" stroke-linecap="round"/>
  <path d="M26,40 c10,-6 20,-14 24,-26" fill="none" stroke="{shirt}" stroke-width="9" stroke-linecap="round"/>
  <rect x="-5" y="4" width="10" height="16" fill="#C99A7A"/>
  <circle cx="0" cy="-2" r="19" fill="#D6A78A"/>
  <path d="M-19,-6 c0,-16 10,-24 19,-24 c9,0 19,8 19,24 c-6,-7 -12,-9 -19,-9 c-7,0 -13,2 -19,9 z" fill="{hair}"/>
</g>'''


def screen(x, y, w, h, content: str, accent=CYAN) -> str:
    return f'''
<g transform="translate({x},{y})">
  <rect x="-5" y="-5" width="{w+10}" height="{h+10}" rx="4" fill="#0A1024" stroke="#26314F"/>
  <rect width="{w}" height="{h}" rx="2" fill="#070C1C"/>
  <rect width="{w}" height="{h}" rx="2" fill="none" stroke="{accent}" stroke-width=".6" opacity=".4"/>
  {content}
</g>'''


def code_lines(w, n=7, seed=3) -> str:
    r = rng(seed)
    out = []
    for i in range(n):
        y = 10 + i * 9
        x = 6
        for _ in range(r.randint(2, 4)):
            ww = r.randint(10, 40)
            col = r.choice([CYAN, VIOLET, ICE, SILVER])
            out.append(f'<rect x="{x}" y="{y}" width="{ww}" height="3" rx="1" fill="{col}" opacity=".75"/>')
            x += ww + 5
            if x > w - 12:
                break
    return "".join(out)


# --------------------------------------------------------------------------- #
# 01 - the implemented observatory
# --------------------------------------------------------------------------- #

def concept_01() -> Svg:
    import generate_observatory as obs
    ctx = obs.build_context("night")
    svg = obs.build_scene(ctx, sleeping=False)
    title_plate(svg, "01", "THE MIDNIGHT OBSERVATORY", "mountain research station · living sky · NOVA")
    return svg


# --------------------------------------------------------------------------- #
# 02 - the quantum workshop
# --------------------------------------------------------------------------- #

def concept_02() -> Svg:
    svg = Svg(W, H, "Concept 02 - The Quantum Workshop",
              "An underground laboratory: a developer at a control console in front of a particle accelerator ring, "
              "detector modules, a cloud chamber display and NOVA inspecting a magnet.")
    svg.defs(glow_filter("glow", 3, 1))
    svg.defs(nova_defs())
    svg.defs(linear_gradient("wall", [(0, "#0B0F22", 1), (1, "#141A33", 1)]))
    svg.defs(linear_gradient("floor2", [(0, "#151B33", 1), (1, "#05070F", 1)]))
    svg.defs(radial_gradient("lamp", [(0, VIOLET, 0.35), (1, VIOLET, 0.0)]))
    svg.defs(radial_gradient("beamglow", [(0, CYAN, 0.9), (1, CYAN, 0.0)]))
    svg.add(f'<rect width="{W}" height="340" fill="url(#wall)"/>')
    svg.add(f'<rect y="340" width="{W}" height="{H-340}" fill="url(#floor2)"/>')
    # concrete panel lines
    for x in range(0, W, 150):
        svg.add(f'<line x1="{x}" y1="0" x2="{x}" y2="340" stroke="#1D2440" stroke-width="1"/>')
    svg.add(f'<line x1="0" y1="200" x2="{W}" y2="200" stroke="#1D2440"/>')
    # accelerator ring (torus in perspective) with dipole magnets
    svg.add(f'<ellipse cx="600" cy="250" rx="540" ry="120" fill="none" stroke="#2B3660" stroke-width="22"/>')
    svg.add(f'<ellipse cx="600" cy="250" rx="540" ry="120" fill="none" stroke="#3A4779" stroke-width="12"/>')
    svg.add(f'<ellipse cx="600" cy="250" rx="540" ry="120" fill="none" stroke="{CYAN}" stroke-width="1.2" opacity=".6"/>')
    for k in range(28):
        a = 2 * math.pi * k / 28
        x, y = 600 + 540 * math.cos(a), 250 + 120 * math.sin(a)
        if y < 250:   # back half drawn as smaller, front larger
            svg.add(f'<rect x="{fmt(x-9)}" y="{fmt(y-14)}" width="18" height="28" rx="3" fill="#232C4F" stroke="#4A5A8C"/>')
        else:
            svg.add(f'<rect x="{fmt(x-13)}" y="{fmt(y-20)}" width="26" height="40" rx="4" fill="#2A3357" stroke="#55679C"/>')
            svg.add(f'<rect x="{fmt(x-7)}" y="{fmt(y-6)}" width="14" height="4" fill="{VIOLET}" opacity=".9"/>')
    # beam pulses
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        x, y = 600 + 540 * math.cos(a), 250 + 120 * math.sin(a)
        svg.add(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="7" fill="url(#beamglow)"/>')
    # detector module (left) and cryostat (right)
    svg.add(f'''
<g transform="translate(150,330)">
  <rect x="-70" y="-120" width="140" height="130" rx="8" fill="#1B2240" stroke="#3A4779"/>
  <circle cx="0" cy="-55" r="44" fill="#0A0F22" stroke="{CYAN}" stroke-width="1.2"/>
  {"".join(f'<circle cx="0" cy="-55" r="{r}" fill="none" stroke="{CYAN}" stroke-width=".5" opacity=".4"/>' for r in (12, 22, 32))}
  {"".join(f'<line x1="0" y1="-55" x2="{fmt(44*math.cos(a))}" y2="{fmt(-55+44*math.sin(a))}" stroke="{c}" stroke-width="1" opacity=".9"/>' for a, c in ((0.3, ICE), (1.1, VIOLET), (2.2, CYAN), (3.4, ICE), (4.0, VIOLET), (5.2, CYAN), (5.9, SILVER)))}
  {text(0, 4, "EVENT 770445 · 7 TRACKS", size=7, fill=MUTED, anchor="middle", letter_spacing=1)}
</g>''')
    svg.add(f'''
<g transform="translate(1040,330)">
  <rect x="-60" y="-150" width="120" height="160" rx="10" fill="#1B2240" stroke="#3A4779"/>
  <rect x="-44" y="-130" width="88" height="80" rx="6" fill="#0A0F22" stroke="{VIOLET}"/>
  <circle cx="0" cy="-90" r="30" fill="none" stroke="{ICE}" stroke-width="1"/>
  <ellipse cx="0" cy="-90" rx="30" ry="9" fill="none" stroke="{ICE}" stroke-width=".7" opacity=".7"/>
  <line x1="0" y1="-90" x2="18" y2="-112" stroke="{CYAN}" stroke-width="2"/><circle cx="18" cy="-112" r="3" fill="{CYAN}" filter="url(#glow)"/>
  {text(0, -38, "|ψ⟩ = α|0⟩ + β|1⟩", size=7.5, fill=ICE, anchor="middle")}
  {text(0, -18, "CRYOSTAT · 15 mK", size=7, fill=MUTED, anchor="middle", letter_spacing=1)}
</g>''')
    # hanging lamps
    for x in (300, 600, 900):
        svg.add(f'<line x1="{x}" y1="0" x2="{x}" y2="46" stroke="#2A3357" stroke-width="2"/><path d="M{x-22},46 h44 l-8,14 h-28 z" fill="#2A3357"/>')
        svg.add(f'<polygon points="{x-14},60 {x+14},60 {x+120},340 {x-120},340" fill="url(#lamp)"/>')
    # caution stripes + beamline pipe on the floor
    for x in range(0, W, 40):
        svg.add(f'<polygon points="{x},352 {x+20},352 {x+12},362 {x-8},362" fill="{WARM}" opacity=".35"/>')
    svg.add(f'<rect x="0" y="420" width="{W}" height="14" fill="#1B2240" stroke="#3A4779"/>')
    for x in range(60, W, 160):
        svg.add(f'<rect x="{x}" y="414" width="18" height="26" rx="3" fill="#2A3357" stroke="#55679C"/>')
    # control console with developer and screens
    svg.add(f'''
<g transform="translate(600,0)">
  <polygon points="-230,470 230,470 260,520 -260,520" fill="#141B37" stroke="#2A3658"/>
  <polygon points="-210,470 210,470 230,500 -230,500" fill="#0E1430"/>
  {screen(-200, 380, 120, 78, code_lines(120, 7, 5), VIOLET)}
  {screen(-60, 368, 150, 90, f'<circle cx="75" cy="45" r="30" fill="none" stroke="{CYAN}" stroke-width=".8"/><circle cx="75" cy="45" r="18" fill="none" stroke="{VIOLET}" stroke-width=".8"/><path d="M20,45 q14,-30 28,0 t28,0 t28,0 t28,0" fill="none" stroke="{ICE}" stroke-width="1"/>' + text(75, 14, "BEAM σ · 2.3 μm", size=6.5, fill=MUTED, anchor="middle"))}
  {screen(110, 380, 110, 78, "".join(f'<rect x="{10+i*12}" y="{60-h}" width="8" height="{h}" fill="{CYAN}" opacity=".8"/>' for i, h in enumerate([20, 34, 50, 44, 28, 38, 22, 46])), CYAN)}
  {developer(0, 468, 0.95, shirt="#2B2250")}
  {text(0, 512, "P. GOYAL · WORKSHOP LEVEL −3", size=7, fill=MUTED, anchor="middle", letter_spacing=1.6)}
</g>''')
    svg.add(nova(880, 300, 0.8, expression="focused", scan=True, bob=False))
    svg.add(pg_monogram(1130, 60, 18, opacity=0.8))
    title_plate(svg, "02", "THE QUANTUM WORKSHOP", "underground laboratory · accelerator ring · qubit cryostat")
    return svg


# --------------------------------------------------------------------------- #
# 03 - the interstellar engineer
# --------------------------------------------------------------------------- #

def concept_03() -> Svg:
    svg = Svg(W, H, "Concept 03 - The Interstellar Engineer",
              "Inside a spacecraft cockpit: a wide viewport shows a ringed gas giant, moons and a blue star; a developer "
              "codes in the pilot seat beside NOVA, with radar and navigation panels on the dashboard.")
    svg.defs(glow_filter("glow", 3, 1))
    svg.defs(nova_defs())
    svg.defs(linear_gradient("space3", [(0, "#02030A", 1), (1, "#0B1026", 1)]))
    svg.defs(radial_gradient("planet", [(0, "#C4B5FD", 1), (0.6, VIOLET, 1), (1, "#2E1065", 1)], cx=0.35, cy=0.3, r=0.75))
    svg.defs(radial_gradient("bluestar", [(0, "#FFFFFF", 1), (0.2, ICE, 0.8), (1, ICE, 0.0)]))
    svg.defs(linear_gradient("dash", [(0, "#1A2345", 1), (1, "#0A0F22", 1)]))
    svg.defs(radial_gradient("nebula3", [(0, CYAN, 0.16), (1, CYAN, 0.0)]))
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#space3)"/>')
    svg.add(f'<ellipse cx="300" cy="200" rx="420" ry="160" fill="url(#nebula3)"/>')
    svg.css(".tw { }")
    svg.add(star_field(W, 380, 240, stream=91))
    # motion streaks (we are moving)
    r = rng(92)
    for _ in range(40):
        x, y = r.uniform(0, W), r.uniform(0, 360)
        ln = r.uniform(10, 40)
        svg.add(f'<line x1="{fmt(x)}" y1="{fmt(y)}" x2="{fmt(x+ln)}" y2="{fmt(y+ln*0.08)}" stroke="{ICE}" stroke-width=".8" opacity="{fmt(r.uniform(.15,.5))}"/>')
    # blue star and ringed gas giant with moons
    svg.add(f'<circle cx="250" cy="110" r="70" fill="url(#bluestar)"/>')
    svg.add(f'<ellipse cx="880" cy="190" rx="250" ry="48" fill="none" stroke="#C4B5FD" stroke-width="14" opacity=".55" transform="rotate(-14 880 190)"/>')
    svg.add(f'<circle cx="880" cy="190" r="118" fill="url(#planet)"/>')
    for yb in (-60, -20, 15, 55):
        svg.add(f'<path d="M{880-math.sqrt(118**2-yb**2):.1f},{190+yb} q118,{10 if yb % 40 else -8} {2*math.sqrt(118**2-yb**2):.1f},0" fill="none" stroke="#1E1B4B" stroke-width="5" opacity=".35"/>')
    svg.add(f'<ellipse cx="880" cy="190" rx="250" ry="48" fill="none" stroke="#E9D5FF" stroke-width="14" opacity=".6" transform="rotate(-14 880 190)" clip-path="url(#front)"/>')
    svg.defs('<clipPath id="front"><rect x="600" y="190" width="600" height="200"/></clipPath>')
    svg.add(f'<circle cx="700" cy="90" r="14" fill="#9CA3AF"/><circle cx="696" cy="86" r="4" fill="#6B7280"/>')
    svg.add(f'<circle cx="1080" cy="300" r="9" fill="#CBD5E1"/>')
    # viewport frame
    svg.add(f'<path d="M0,0 H{W} V380 L1100,330 H100 L0,380 Z" fill="none" stroke="#1B2440" stroke-width="18"/>')
    svg.add(f'<path d="M100,330 H1100" stroke="#2A3658" stroke-width="4"/>')
    svg.add(f'<path d="M0,0 L100,330 M{W},0 L1100,330" stroke="#1B2440" stroke-width="14"/>')
    for x in (400, 800):
        svg.add(f'<line x1="{x}" y1="0" x2="{x}" y2="330" stroke="#1B2440" stroke-width="8"/>')
    # HUD on the glass
    svg.add(f'<circle cx="600" cy="165" r="40" fill="none" stroke="{CYAN}" stroke-width=".8" opacity=".55"/>')
    svg.add(f'<path d="M560,165 h-14 M640,165 h14 M600,125 v-14 M600,205 v14" stroke="{CYAN}" stroke-width=".8" opacity=".55"/>')
    svg.add(text(650, 150, "TARGET · PG-770445 b", size=8, fill=CYAN, opacity=0.8))
    svg.add(text(650, 162, "Δv 1.42 km/s · ETA 03:17:44", size=7, fill=ICE, opacity=0.8))
    svg.add(text(120, 60, "ORBIT INSERTION · e = 0.021 · i = 7.4°", size=8, fill=ICE, opacity=0.6))
    # dashboard
    svg.add(f'<rect y="340" width="{W}" height="{H-340}" fill="url(#dash)"/>')
    svg.add(f'<path d="M0,340 Q600,300 {W},340 V{H} H0 Z" fill="#111833"/>')
    # radar
    svg.add(f'''
<g transform="translate(1040,460)">
  <circle r="58" fill="#070C1C" stroke="{CYAN}" stroke-width="1"/>
  {"".join(f'<circle r="{rr}" fill="none" stroke="{CYAN}" stroke-width=".5" opacity=".4"/>' for rr in (18, 36))}
  <path d="M0,0 L58,0 A58,58 0 0 0 41,-41 Z" fill="{CYAN}" opacity=".18"/>
  <circle cx="-20" cy="-26" r="2.5" fill="{VIOLET}"/><circle cx="30" cy="12" r="2.5" fill="{ICE}"/>
  {text(0, 74, "RADAR · 3 CONTACTS", size=6.5, fill=MUTED, anchor="middle", letter_spacing=1)}
</g>''')
    # nav map
    svg.add(f'''
<g transform="translate(160,460)">
  <rect x="-80" y="-58" width="160" height="116" rx="6" fill="#070C1C" stroke="{VIOLET}"/>
  <ellipse rx="60" ry="26" fill="none" stroke="{VIOLET}" stroke-width=".8" stroke-dasharray="3 3"/>
  <ellipse rx="34" ry="14" fill="none" stroke="{ICE}" stroke-width=".8"/>
  <circle r="5" fill="{WARM}"/><circle cx="52" cy="-13" r="3" fill="{CYAN}"/>
  {text(0, 50, "NAV · TRANSFER ORBIT", size=6.5, fill=MUTED, anchor="middle", letter_spacing=1)}
</g>''')
    # instrument rows
    for i in range(14):
        x = 300 + i * 46
        svg.add(f'<rect x="{x}" y="372" width="34" height="8" rx="2" fill="#0A0F22" stroke="#2A3658"/><rect x="{x+2}" y="374" width="{6+ (i*7)%26}" height="4" fill="{CYAN if i%3 else VIOLET}" opacity=".85"/>')
    # pilot seat with developer and holographic keyboard
    svg.add(screen(430, 400, 200, 70, code_lines(200, 6, 7)))
    svg.add(f'<polygon points="455,480 605,480 625,500 435,500" fill="{CYAN}" opacity=".18"/>')
    svg.add(developer(530, 462, 0.9, shirt="#17304F"))
    svg.add(nova(760, 440, 0.95, expression="curious", bob=False, label="CO-PILOT"))
    svg.add(text(530, 548, "P. GOYAL · ENGINEERING DECK", size=7, fill=MUTED, anchor="middle", letter_spacing=1.6))
    title_plate(svg, "03", "THE INTERSTELLAR ENGINEER", "cockpit · planetary systems · navigation HUD")
    return svg


# --------------------------------------------------------------------------- #
# 04 - the digital ecosystem
# --------------------------------------------------------------------------- #

def tree(x, y, h, col=TEAL, trunk="#3B2F2F") -> str:
    return (f'<rect x="{x-1.5}" y="{y-h*0.4}" width="3" height="{h*0.4}" fill="{trunk}"/>'
            f'<polygon points="{x},{y-h} {x-h*0.42},{y-h*0.35} {x+h*0.42},{y-h*0.35}" fill="{col}"/>'
            f'<polygon points="{x},{y-h*0.8} {x-h*0.5},{y-h*0.2} {x+h*0.5},{y-h*0.2}" fill="{mix(col, SPACE, 0.25)}"/>')


def concept_04() -> Svg:
    svg = Svg(W, H, "Concept 04 - The Digital Ecosystem",
              "A floating island at dusk: project buildings on terraces, a forest where every tree is an active "
              "contribution day, waterfalls of data falling off the edge, and NOVA tending the trees.")
    svg.defs(glow_filter("glow", 3, 1))
    svg.defs(nova_defs())
    svg.defs(linear_gradient("dusk", [(0, "#0B1026", 1), (0.55, "#3B2A6B", 1), (1, "#B98BB0", 1)]))
    svg.defs(linear_gradient("rock", [(0, "#2A3357", 1), (1, "#0D1226", 1)]))
    svg.defs(linear_gradient("grass", [(0, "#1F9E8C", 1), (1, "#0F5F58", 1)]))
    svg.defs(linear_gradient("fall", [(0, CYAN, 0.7), (1, CYAN, 0.0)]))
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#dusk)"/>')
    svg.add(star_field(W, 260, 90, stream=101))
    svg.add(f'<circle cx="1010" cy="110" r="36" fill="#F1E6D0" opacity=".9"/><circle cx="1000" cy="104" r="9" fill="#D8CBB4" opacity=".7"/>')
    # clouds
    for cx, cy, s in ((150, 420, 1.4), (980, 470, 1.1), (560, 520, 1.6)):
        svg.add(f'<g transform="translate({cx},{cy}) scale({s})" fill="#C9B6D6" opacity=".35"><ellipse rx="60" ry="12"/><ellipse cx="-24" cy="-7" rx="30" ry="12"/><ellipse cx="22" cy="-8" rx="34" ry="13"/></g>')
    # island body
    svg.add(f'<path d="M230,300 Q600,250 980,300 L930,420 Q760,520 600,470 Q440,540 300,430 Z" fill="url(#rock)"/>')
    for i, (x, y) in enumerate(((400, 470), (520, 500), (650, 480), (760, 500))):
        svg.add(f'<polygon points="{x},{y-20} {x+14},{y+40} {x-12},{y+32}" fill="{VIOLET}" opacity=".85"/>')
    svg.add(f'<path d="M230,300 Q600,250 980,300 Q780,340 600,320 Q420,340 230,300 Z" fill="url(#grass)"/>')
    # terraces with project structures
    structures = [
        (330, 292, "PACKET ANALYZER"), (520, 272, "KNOWLEDGE MAX"), (700, 268, "HYPERLATTICE"), (880, 290, "SEAT BOOKING"),
    ]
    svg.add(f'<rect x="300" y="246" width="70" height="46" rx="3" fill="#1B2240" stroke="#3A4779"/>')
    svg.add(f'<rect x="306" y="206" width="22" height="42" fill="#232C4F" stroke="#3A4779"/><circle cx="317" cy="200" r="7" fill="none" stroke="{CYAN}"/>')
    svg.add(f'<path d="M490,272 A32,32 0 0 1 554,272 Z" fill="#1B2240" stroke="{VIOLET}"/><rect x="486" y="272" width="72" height="14" fill="#141B37"/>')
    svg.add(f'<polygon points="700,200 730,236 718,268 682,268 670,236" fill="none" stroke="{ICE}" stroke-width="1.5"/><polygon points="700,214 718,238 710,256 690,256 682,238" fill="{ICE}" opacity=".25"/>')
    svg.add(f'<rect x="850" y="262" width="60" height="28" rx="3" fill="#1B2240" stroke="#3A4779"/>' + "".join(f'<rect x="{856+i*10}" y="{268+(i%2)*10}" width="7" height="6" fill="{CYAN}" opacity=".8"/>' for i in range(5)))
    for x, y, label in structures:
        svg.add(text(x + 35, y + 22, label, size=6, fill=MUTED, anchor="middle", letter_spacing=1))
    # contribution forest (28 trees = active days)
    r = rng(102)
    for i in range(28):
        x = 420 + (i * 37) % 440 + r.uniform(-8, 8)
        y = 300 + (i % 3) * 7
        svg.add(tree(x, y, r.uniform(14, 26), col=r.choice([TEAL, "#34D399", "#2DD4BF"])))
    # waterfalls of data
    for x in (300, 930):
        svg.add(f'<rect x="{x-8}" y="{300 if x==300 else 300}" width="16" height="160" fill="url(#fall)"/>')
        for k in range(10):
            svg.add(f'<circle cx="{x + r.uniform(-6,6):.0f}" cy="{320 + k*15}" r="1.6" fill="{SILVER}" opacity=".7"/>')
    # developer on the terrace edge, Nova gardening
    svg.add(f'<rect x="572" y="286" width="60" height="6" fill="#2A3357"/>')
    svg.add(developer(600, 252, 0.55, shirt="#1F4D4A"))
    svg.add(screen(560, 262, 36, 20, code_lines(36, 3, 9)))
    svg.add(nova(760, 250, 0.7, expression="happy", wave=True, bob=False))
    svg.add(f'<path d="M784,262 q6,10 0,22" stroke="{CYAN}" stroke-width="1" fill="none" opacity=".8"/>')
    svg.add(f'<ellipse cx="860" cy="330" rx="60" ry="12" fill="{CYAN}" opacity=".12"/>')
    svg.add(f'<g transform="translate(140,200)"><rect x="-24" y="-8" width="48" height="16" rx="3" fill="#1B2240" stroke="#3A4779"/><circle r="12" fill="none" stroke="{VIOLET}"/>{text(0, 26, "ISLET 770445", size=6, fill=MUTED, anchor="middle", letter_spacing=1)}</g>')
    svg.add(text(600, 352, "28 trees · one per active contribution day", size=7, fill=SILVER, anchor="middle", letter_spacing=1, opacity=0.8))
    title_plate(svg, "04", "THE DIGITAL ECOSYSTEM", "floating island · projects as structures · contribution forest")
    return svg


# --------------------------------------------------------------------------- #
# 05 - the time traveller
# --------------------------------------------------------------------------- #

def gear(x, y, r, teeth=10, col=BRASS) -> str:
    pts = []
    for k in range(teeth * 2):
        a = math.pi * k / teeth
        rr = r if k % 2 == 0 else r * 0.8
        pts.append(f"{x + rr*math.cos(a):.1f},{y + rr*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="{r*0.3:.1f}" fill="none" stroke="{col}" stroke-width="2"/>'


def concept_05() -> Svg:
    svg = Svg(W, H, "Concept 05 - The Time Traveller",
              "One workstation spanning three eras: brass gears and punch cards of 1843, a green-phosphor terminal of "
              "1984, and a holographic interface of 2100, with a time dial above and NOVA holding a pocket watch.")
    svg.defs(glow_filter("glow", 3, 1))
    svg.defs(nova_defs())
    svg.defs(linear_gradient("eras", [(0, "#2A1E12", 1), (0.38, "#0B1A12", 1), (0.62, "#06101F", 1), (1, "#0B1026", 1)], 0, 0, 1, 0))
    svg.defs(linear_gradient("deskgrad", [(0, "#5C4529", 1), (0.4, "#3C3A3A", 1), (0.7, "#1B2440", 1), (1, "#11204A", 1)], 0, 0, 1, 0))
    svg.add(f'<rect width="{W}" height="{H}" fill="url(#eras)"/>')
    svg.add(f'<rect y="430" width="{W}" height="130" fill="#05070F" opacity=".7"/>')
    # time dial
    svg.add(f'<path d="M100,170 A1191,1191 0 0 1 1100,170" fill="none" stroke="{SILVER}" stroke-width="1.2" opacity=".5"/>')
    # dial arc: chord (100,170)-(1100,170), radius 1191 -> centre (600, 1251); endpoints at 65.2 and 114.8 deg
    for ux, label in ((0.08, "1843 · ANALYTICAL ENGINE"), (0.5, "1984 · TERMINAL"), (0.92, "2100 · HOLOGRAPHIC")):
        a = math.radians(65.2 + 49.6 * (1 - ux))
        x, y = 600 + 1191 * math.cos(a), 1251 - 1191 * math.sin(a)
        svg.add(f'<line x1="{fmt(x)}" y1="{fmt(y-10)}" x2="{fmt(x)}" y2="{fmt(y+10)}" stroke="{SILVER}" stroke-width="1.5"/>')
        svg.add(text(x, y - 18, label, size=8, fill=SILVER, anchor="middle", letter_spacing=1.5))
    svg.add(f'<polygon points="815,76 807,60 823,60" fill="{CYAN}"/>')
    svg.add(text(815, 52, "NOW · 2026", size=8, fill=CYAN, anchor="middle", letter_spacing=2))
    # left era: gears, difference engine columns, punch cards, bulb
    for gx, gy, gr, t in ((90, 250, 42, 12), (160, 300, 28, 9), (60, 340, 22, 8)):
        svg.add(gear(gx, gy, gr, t))
    for i in range(6):
        svg.add(f'<rect x="{210 + i*22}" y="200" width="14" height="150" rx="3" fill="#3B2A14" stroke="{BRASS}"/>'
                + "".join(f'<rect x="{212+i*22}" y="{208+k*14}" width="10" height="8" fill="{BRASS}" opacity="{.35 + ((i*k)%3)*.25}"/>' for k in range(10)))
    for i in range(3):
        svg.add(f'<rect x="{60+i*8}" y="{400-i*6}" width="90" height="40" rx="2" fill="#E8DCC0" transform="rotate(-6 {105+i*8} {420-i*6})"/>')
        svg.add("".join(f'<rect x="{68+i*8+k*7}" y="{408-i*6+(k%4)*8}" width="3" height="5" fill="#2A1E12" transform="rotate(-6 {105+i*8} {420-i*6})"/>' for k in range(10)))
    svg.add(f'<line x1="330" y1="0" x2="330" y2="150" stroke="{BRASS}"/><ellipse cx="330" cy="165" rx="12" ry="16" fill="{WARM}" opacity=".9" filter="url(#glow)"/>')
    # middle era: CRT terminal, tower, floppies
    svg.add(f'<rect x="470" y="250" width="200" height="150" rx="10" fill="#C9C2B2" stroke="#8A8372"/>')
    svg.add(f'<rect x="488" y="266" width="164" height="112" rx="8" fill="#031208"/>')
    for i, line in enumerate(["> login prince", "> cd /observatory", "> ./analyze capture.pcap", "  flows: 35  apps: 18", "> _"]):
        svg.add(text(496, 284 + i * 16, line, size=9, fill=PHOSPHOR, opacity=0.9))
    svg.add(f'<rect x="690" y="300" width="60" height="100" rx="3" fill="#C9C2B2" stroke="#8A8372"/><rect x="698" y="312" width="44" height="6" fill="#55504A"/><rect x="698" y="326" width="44" height="6" fill="#55504A"/>')
    svg.add(f'<rect x="420" y="380" width="40" height="40" rx="2" fill="#1F2937" stroke="#4B5563"/><rect x="432" y="384" width="16" height="10" fill="#9CA3AF"/>')
    # right era: holographic panels, floating glyphs
    svg.add(f'<polygon points="900,200 1150,180 1150,340 900,360" fill="{CYAN}" opacity=".08" stroke="{CYAN}" stroke-width=".8"/>')
    svg.add(f'<polygon points="880,240 1000,232 1000,420 880,428" fill="{VIOLET}" opacity=".1" stroke="{VIOLET}" stroke-width=".8"/>')
    r = rng(111)
    for _ in range(24):
        x, y = r.uniform(900, 1150), r.uniform(190, 350)
        svg.add(text(x, y, r.choice(["∑", "∂", "λ", "∇", "ψ", "∫", "01", "⟨ψ|", "π"]), size=r.uniform(7, 13), fill=ICE, opacity=r.uniform(0.3, 0.9)))
    svg.add(f'<circle cx="1040" cy="290" r="36" fill="none" stroke="{CYAN}" stroke-width="1"/><ellipse cx="1040" cy="290" rx="36" ry="12" fill="none" stroke="{CYAN}" stroke-width=".7" opacity=".7"/>')
    svg.add(f'<ellipse cx="1040" cy="290" rx="12" ry="36" fill="none" stroke="{VIOLET}" stroke-width=".7" opacity=".7"/>')
    # one desk across eras
    svg.add(f'<polygon points="30,430 1170,430 1200,470 0,470" fill="url(#deskgrad)" stroke="#2A3658"/>')
    svg.add(developer(600, 440, 0.95, shirt="#2B3A4F"))
    svg.add(nova(820, 470, 0.85, expression="wink", bob=False))
    svg.add(f'<circle cx="852" cy="486" r="7" fill="{BRASS}" stroke="#8A6A2A"/><line x1="852" y1="486" x2="852" y2="481" stroke="#2A1E12"/><line x1="852" y1="486" x2="856" y2="486" stroke="#2A1E12"/>')
    svg.add(text(600, 520, "P. GOYAL · WORKSTATION ACROSS 257 YEARS", size=7, fill=MUTED, anchor="middle", letter_spacing=1.6))
    title_plate(svg, "05", "THE TIME TRAVELLER", "1843 → 1984 → 2100 · one desk, three eras")
    return svg


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for number, builder in (("01", concept_01), ("02", concept_02), ("03", concept_03), ("04", concept_04), ("05", concept_05)):
        path = builder().save(OUT_DIR / f"concept-{number}.svg")
        print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
