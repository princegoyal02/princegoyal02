"""
NOVA - character card and design sheet.

Outputs:
  assets/nova/nova_card.svg   - the README introduction card (animated)
  assets/nova/nova_sheet.svg  - character design sheet: anatomy, expressions, activities
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, FONT_MONO, ICE, LINE, MUTED, NAVY, NOVA_CSS, PANEL,  # noqa: E402
                    SILVER, SPACE, VIOLET, Box, Svg, corner_marks, fmt, glow_filter, nova, nova_defs, panel_rect,
                    plate, star_field, text, TWINKLE_CSS)

OUT_DIR = ASSETS / "nova"

ACTIVITIES = [
    ("OBSERVING", "curious", {}), ("SCANNING", "focused", {"scan": True}), ("REPAIRING", "focused", {"wave": True}),
    ("CHASING", "surprised", {}), ("INSPECTING", "wink", {}), ("SLEEPING", "sleep", {"bob": False}),
]


def card() -> Svg:
    W, H = 1100, 300
    svg = Svg(W, H, "NOVA - observatory companion unit",
              "NOVA, a small spherical robot with cyan eyes and a magnetic levitation ring, hovers beside its "
              "specification sheet: curious personality, dual optics, two small arms, duties that include watching "
              "the code, scanning the sky, fixing small things and napping.")
    svg.css(NOVA_CSS + TWINKLE_CSS + """
.mote { offset-path: path('M60,120 C 140,40 250,60 220,150 C 200,230 90,220 60,120'); animation: mote 10s ease-in-out infinite; }
@keyframes mote { from { offset-distance: 0% } to { offset-distance: 100% } }
.nova-drift { animation: drift 10s ease-in-out infinite; }
@keyframes drift { 0%,100% { transform: translate(0,0) } 30% { transform: translate(28px,-18px) } 60% { transform: translate(-12px,22px) } }
.react { opacity: 0; animation: react 14s linear infinite; }
@keyframes react { 0%,63% { opacity: 0 } 65%,74% { opacity: 1 } 76%,100% { opacity: 0 } }
.meteor { opacity: 0; offset-path: path('M300,20 L120,90'); animation: meteor 14s linear infinite; }
@keyframes meteor { 0%,60% { opacity: 0; offset-distance: 0% } 62% { opacity: 1 } 66% { opacity: 0; offset-distance: 100% } 100% { opacity: 0; offset-distance: 100% } }
.scanbeam { animation: beam 10s linear infinite; transform-origin: 0 0; opacity: 0; }
@keyframes beam { 0%,36% { opacity: 0 } 40%,52% { opacity: .35 } 56%,100% { opacity: 0 } }
.typed { animation: typed 6s steps(40) infinite; }
""")
    svg.defs(nova_defs())
    svg.defs(glow_filter("softglow", 2.5, 1.0))
    svg.defs(f'<linearGradient id="meteorgrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF" stop-opacity=".95"/><stop offset="1" stop-color="#FFF" stop-opacity="0"/></linearGradient>')
    svg.defs(f'<linearGradient id="beamgrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".6"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    # stage (left)
    stage = Box(20, 20, 330, 260)
    svg.add(panel_rect(stage, fill=NAVY))
    svg.add(f'<clipPath id="stageclip"><rect x="{stage.x}" y="{stage.y}" width="{stage.w}" height="{stage.h}" rx="10"/></clipPath>')
    svg.add(f'<g clip-path="url(#stageclip)">{star_field(360, 280, 70, stream=21, y_max=250)}'
            f'<line class="meteor" x1="0" y1="0" x2="-50" y2="20" stroke="url(#meteorgrad)" stroke-width="1.5"/>'
            f'<circle class="mote" r="2.4" fill="{CYAN}" filter="url(#softglow)"/></g>')
    svg.add(corner_marks(stage))
    svg.add(text(stage.x + 12, stage.y + 18, "UNIT NOVA-01 · LIVE FEED", size=8, fill=MUTED, letter_spacing=1.5))
    svg.add(text(stage.x + stage.w - 12, stage.y + 18, "REC ●", size=8, fill=CYAN, anchor="end", letter_spacing=1.5, extra='class="tw"'))
    # Nova on stage, with a reaction overlay (surprised eyes) synced to the meteor
    svg.add(f'''
<g transform="translate(185,150)">
  <g class="nova-drift">
    <polygon class="scanbeam" points="0,10 -70,120 70,120" fill="url(#beamgrad)" transform="scale(1.6)"/>
    {nova(0, 0, 1.6, expression="curious")}
    <g class="react" transform="scale(1.6)">
      <rect x="-16" y="-10" width="32" height="16" rx="7" fill="url(#nova-visor)"/>
      <g filter="url(#nova-glow)"><circle cx="-8" cy="-2" r="4.2" fill="{CYAN}"/><circle cx="8" cy="-2" r="4.2" fill="{CYAN}"/>
      <circle cx="-8" cy="-2" r="1.6" fill="{NAVY}"/><circle cx="8" cy="-2" r="1.6" fill="{NAVY}"/></g>
    </g>
  </g>
</g>''')
    # spec sheet (right)
    sheet = Box(372, 20, 708, 260)
    svg.add(panel_rect(sheet))
    svg.add(corner_marks(sheet))
    svg.add(plate(sheet.x + 18, sheet.y + 16, "UNIT 01", "NOVA", width=sheet.w - 36))
    svg.add(text(sheet.x + 18, sheet.y + 62, "Nocturnal Observatory Vector Assistant", size=12, fill=ICE, family=FONT_DISPLAY, weight="600"))
    rows = [
        ("CHASSIS", "44 mm spherical shell, silver alloy, one antenna beacon"),
        ("OPTICS", "dual cyan photon eyes · blink, squint, stare at visitors"),
        ("PROPULSION", "magnetic levitation ring (ultraviolet field, 1.6 s pulse)"),
        ("MANIPULATORS", "two small arms - good for cables, bad for coffee"),
        ("PERSONALITY", "curious, mildly nosy, afraid of nothing except empty commit logs"),
        ("DUTIES", "watches the code · scans the sky · fixes small things · chases motes · naps"),
    ]
    for i, (k, v) in enumerate(rows):
        y = sheet.y + 92 + i * 24
        svg.add(text(sheet.x + 18, y, k, size=8.5, fill=VIOLET, letter_spacing=1.8))
        svg.add(text(sheet.x + 140, y, v, size=11, fill=SILVER))
        svg.add(f'<line x1="{sheet.x + 18}" y1="{y + 8}" x2="{sheet.x + sheet.w - 18}" y2="{y + 8}" stroke="{LINE}" stroke-width=".6"/>')
    svg.add(text(sheet.x + sheet.w - 18, sheet.y + sheet.h - 14, "STATUS: ONLINE · reacts to meteors every 14 s · looks at you every 11 s", size=7.5, fill=MUTED, anchor="end", letter_spacing=0.8))
    return svg


def sheet() -> Svg:
    W, H = 1100, 440
    svg = Svg(W, H, "NOVA character design sheet", "Anatomy callouts, six expressions and six activity poses of the NOVA robot.")
    svg.css(NOVA_CSS)
    svg.defs(nova_defs())
    svg.add(plate(24, 18, "DESIGN SHEET", "NOVA · CHARACTER REFERENCE", width=1052))
    # anatomy
    svg.add(nova(150, 190, 2.4, expression="curious", bob=False))
    callouts = [
        (150, 112, 330, 80, "ANTENNA BEACON - pulses every 2.4 s"),
        (205, 185, 330, 130, "DUAL OPTICS - rounded cyan photon eyes; blink 4.3 s; look-around 11 s"),
        (222, 230, 330, 180, "MANIPULATOR ARMS - 3 px struts, 3 px hands"),
        (150, 270, 330, 230, "MAGNETIC RING - ultraviolet field, pulse 1.6 s; cyan inner coil"),
        (105, 150, 330, 280, "SHELL - radial silver gradient, specular highlight upper-left"),
    ]
    for x1, y1, x2, y2, label in callouts:
        svg.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{CYAN}" stroke-width=".8" opacity=".7"/>')
        svg.add(f'<circle cx="{x1}" cy="{y1}" r="2.5" fill="{CYAN}"/>')
        svg.add(text(x2 + 8, y2 + 3, label, size=9, fill=SILVER))
    svg.add(text(24, 330, "SILHOUETTE RULE: sphere + antenna + ring must read at 16 px.", size=9, fill=MUTED, letter_spacing=1))
    svg.add(nova(90, 372, 0.36, expression="curious", bob=False))
    svg.add(nova(130, 372, 0.6, expression="curious", bob=False))
    svg.add(nova(190, 372, 0.9, expression="curious", bob=False))
    svg.add(text(240, 376, "16 px · 26 px · 40 px", size=8, fill=DIM, letter_spacing=1))
    # expressions
    svg.add(plate(760, 60, "02", "EXPRESSIONS", width=316))
    for i, expr in enumerate(["curious", "happy", "sleep", "surprised", "focused", "wink"]):
        x = 790 + (i % 3) * 100
        y = 140 + (i // 3) * 100
        svg.add(nova(x, y, 0.85, expression=expr, bob=False, label=expr.upper()))
    # activities
    svg.add(plate(400, 300, "03", "ACTIVITY SEQUENCES", width=676))
    for i, (label, expr, kwargs) in enumerate(ACTIVITIES):
        x = 440 + i * 110
        svg.add(nova(x, 380, 0.8, expression=expr, label=label, **kwargs))
    return svg


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, builder in (("nova_card.svg", card), ("nova_sheet.svg", sheet)):
        path = builder().save(OUT_DIR / name)
        print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
