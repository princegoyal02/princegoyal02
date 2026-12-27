"""
Closing scene and connection buttons.

  assets/footer/closing.svg      - gravitational-wave chirp (inspiral -> merger -> ringdown),
                                   NOVA signing off, and the signature monogram
  assets/icons/github.svg, linkedin.svg, instagram.svg - "ESTABLISH CONNECTION" buttons
  assets/icons/pg_monogram.svg   - standalone monogram
  assets/animations/divider.svg  - thin section divider (Lissajous figure)

The chirp uses the leading-order (Newtonian) inspiral: the gravitational-wave
frequency grows as f(t) ∝ (t_c − t)^(−3/8) and the strain amplitude as f^(2/3);
after merger the signal rings down as a damped sinusoid.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, FONT_MONO, ICE, LINE, MUTED, NAVY, NOVA_CSS, PANEL,  # noqa: E402
                    SILVER, SPACE, VIOLET, Box, Svg, corner_marks, fmt, glow_filter, linear_gradient, nova, nova_defs,
                    panel_rect, pg_monogram, star_field, text, TWINKLE_CSS)


def chirp_points(x0: float, x1: float, mid: float, amp: float) -> list[tuple[float, float]]:
    pts = []
    n = 1400
    t_c = 0.82                    # merger time (fraction of the window)
    for k in range(n + 1):
        u = k / n
        if u < t_c:
            tau = t_c - u
            f = 4.5 * tau ** (-3 / 8)                 # Newtonian chirp (scaled)
            a = 0.08 * f ** (2 / 3)                   # amplitude grows with f^(2/3)
            phase = -2 * math.pi * 4.5 * (8 / 5) * tau ** (5 / 8) * 4   # integral of f dt
            h = a * math.cos(phase)
        else:
            tau = u - t_c
            h = 0.75 * math.exp(-tau * 22) * math.cos(2 * math.pi * 26 * tau)   # ringdown
        h = max(-1, min(1, h))
        pts.append((x0 + (x1 - x0) * u, mid - amp * h))
    return pts


def closing() -> Svg:
    W, H = 1100, 260
    svg = Svg(W, H, "Closing transmission",
              "A gravitational-wave chirp - inspiral, merger and ringdown - travels across the panel while NOVA waves goodbye.")
    svg.css(NOVA_CSS + TWINKLE_CSS + """
.wave { stroke-dasharray: 3200; stroke-dashoffset: 3200; animation: draw 9s linear infinite; }
@keyframes draw { 0% { stroke-dashoffset: 3200; opacity: 1 } 70% { stroke-dashoffset: 0; opacity: 1 } 88% { opacity: 0 } 100% { stroke-dashoffset: 3200; opacity: 0 } }
.ring { animation: ring 4s ease-out infinite; transform-origin: 980px 120px; opacity: 0 }
@keyframes ring { 0% { transform: scale(.2); opacity: .8 } 100% { transform: scale(1.6); opacity: 0 } }
.orbit { animation: orbit 6s linear infinite; transform-origin: 980px 120px; }
@keyframes orbit { to { transform: rotate(360deg) } }
""")
    svg.defs(glow_filter("glow", 2.5, 1))
    svg.defs(nova_defs())
    svg.defs(linear_gradient("fade", [(0, SPACE, 1), (0.08, SPACE, 0), (0.92, SPACE, 0), (1, SPACE, 1)], 0, 0, 1, 0))
    svg.add(star_field(W, H, 90, stream=81))
    x0, x1, mid, amp = 40, 880, 130, 58
    pts = chirp_points(x0, x1, mid, amp)
    d = "".join(("M" if i == 0 else "L") + f"{fmt(x,1)},{fmt(y,1)}" for i, (x, y) in enumerate(pts))
    svg.add(f'<line x1="{x0}" y1="{mid}" x2="{x1}" y2="{mid}" stroke="{LINE}" stroke-width="1"/>')
    svg.add(f'<path d="{d}" fill="none" stroke="{VIOLET}" stroke-width="1" opacity=".3"/>')
    svg.add(f'<path class="wave" d="{d}" fill="none" stroke="{CYAN}" stroke-width="1.6" filter="url(#glow)"/>')
    svg.add(f'<rect x="{x0}" y="{mid-amp-10}" width="{x1-x0}" height="{2*amp+20}" fill="url(#fade)"/>')
    for label, ux in (("INSPIRAL", 0.25), ("MERGER", 0.82), ("RINGDOWN", 0.93)):
        x = x0 + (x1 - x0) * ux
        svg.add(f'<line x1="{fmt(x)}" y1="{mid+amp+14}" x2="{fmt(x)}" y2="{mid+amp+20}" stroke="{MUTED}"/>')
        svg.add(text(x, mid + amp + 31, label, size=7, fill=MUTED, anchor="middle", letter_spacing=1.5))
    svg.add(text(x0, 30, "CLOSING TRANSMISSION", size=11, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=3))
    svg.add(text(x0, 46, "gravitational-wave chirp · f(t) ∝ (t꜀ − t)^(−3/8) · h ∝ f^(2/3) · ringdown e^(−t/τ)cos(ωt)", size=8, fill=CYAN, letter_spacing=0.6))
    svg.add(text(x0, H - 16, "decorative waveform · shape follows the leading-order inspiral model", size=7, fill=DIM))
    # binary merger glyph on the right: two orbiting masses, expanding rings
    svg.add(f'<circle class="ring" cx="980" cy="120" r="46" fill="none" stroke="{CYAN}" stroke-width="1"/>')
    svg.add(f'<circle class="ring" style="animation-delay:-2s" cx="980" cy="120" r="46" fill="none" stroke="{VIOLET}" stroke-width="1"/>')
    svg.add(f'<g class="orbit"><circle cx="965" cy="120" r="5" fill="{ICE}" filter="url(#glow)"/><circle cx="995" cy="120" r="4" fill="{VIOLET}" filter="url(#glow)"/></g>')
    svg.add(nova(1040, 205, 0.9, expression="happy", wave=True, label="NOVA · SIGNING OFF"))
    svg.add(pg_monogram(905, 215, 14, opacity=0.85, stroke_width=1.4))
    return svg


def icon_button(name: str, handle: str, url_text: str, glyph: str) -> Svg:
    W, H = 340, 72
    svg = Svg(W, H, f"{name} - {handle}", f"Link button: {name}, {url_text}", background=None)
    svg.css("""
.pulse { animation: pulse 3s ease-in-out infinite; transform-origin: 36px 36px; }
@keyframes pulse { 0%,100% { transform: scale(1); opacity: .35 } 50% { transform: scale(1.25); opacity: 0 } }
.sweep { animation: sweep 5s ease-in-out infinite; }
@keyframes sweep { 0%,100% { transform: translateX(-60px) } 50% { transform: translateX(300px) } }
""")
    svg.defs(glow_filter("glow", 2, 1))
    svg.defs(linear_gradient("sheen", [(0, CYAN, 0), (0.5, CYAN, 0.08), (1, CYAN, 0)], 0, 0, 1, 0))
    svg.add(panel_rect(Box(1, 1, W - 2, H - 2), radius=12, fill=PANEL))
    svg.add(f'<clipPath id="btnclip"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12"/></clipPath>')
    svg.add(f'<g clip-path="url(#btnclip)"><rect class="sweep" x="0" y="0" width="60" height="{H}" fill="url(#sheen)"/></g>')
    svg.add(corner_marks(Box(7, 7, W - 14, H - 14), size=7, opacity=0.6))
    svg.add(f'<circle class="pulse" cx="36" cy="36" r="18" fill="none" stroke="{CYAN}" stroke-width="1"/>')
    svg.add(f'<circle cx="36" cy="36" r="18" fill="{NAVY}" stroke="{LINE}"/>')
    svg.add(f'<g transform="translate(36,36)" filter="url(#glow)">{glyph}</g>')
    svg.add(text(66, 30, "ESTABLISH CONNECTION", size=7, fill=MUTED, letter_spacing=2))
    svg.add(text(66, 48, name, size=14, fill=SILVER, family=FONT_DISPLAY, weight="600"))
    svg.add(text(W - 16, 48, handle, size=8.5, fill=CYAN, anchor="end"))
    svg.add(text(W - 16, 60, url_text, size=6.5, fill=DIM, anchor="end"))
    return svg


GLYPHS = {
    # commit graph: a branch with three nodes
    "github": (f'<path d="M-7,-8 v16 M-7,-8 q0,8 7,8 h5" fill="none" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round"/>'
               f'<circle cx="-7" cy="-9" r="2.6" fill="{CYAN}"/><circle cx="-7" cy="9" r="2.6" fill="{CYAN}"/><circle cx="7" cy="0" r="2.6" fill="{ICE}"/>'),
    # "in" typographic mark drawn geometrically
    "linkedin": (f'<rect x="-9" y="-3" width="3.4" height="12" fill="{CYAN}"/><circle cx="-7.3" cy="-7.5" r="2" fill="{CYAN}"/>'
                 f'<path d="M-1,9 v-12 h3.2 v2 q1.5,-2.4 4.6,-2.4 q4.8,0 4.8,5.2 v7.2 h-3.4 v-6.4 q0,-3 -2.6,-3 q-3.2,0 -3.2,3.4 v6 z" fill="{CYAN}"/>'),
    # lens: rounded square + circle + dot
    "instagram": (f'<rect x="-9" y="-9" width="18" height="18" rx="5" fill="none" stroke="{CYAN}" stroke-width="1.8"/>'
                  f'<circle cx="0" cy="0" r="4.2" fill="none" stroke="{CYAN}" stroke-width="1.8"/><circle cx="5.5" cy="-5.5" r="1.3" fill="{ICE}"/>'),
}


def divider() -> Svg:
    W, H = 1100, 36
    svg = Svg(W, H, "Section divider", "A thin Lissajous figure dividing sections.", background=None)
    svg.css(".dot { animation: ls 6s linear infinite; }")
    svg.add(f'<line x1="0" y1="18" x2="486" y2="18" stroke="{LINE}" stroke-width="1"/><line x1="614" y1="18" x2="{W}" y2="18" stroke="{LINE}" stroke-width="1"/>')
    # Lissajous x = sin(3t), y = sin(2t)
    pts = []
    for k in range(241):
        t = 2 * math.pi * k / 240
        pts.append((550 + 40 * math.sin(3 * t), 18 + 11 * math.sin(2 * t)))
    d = "".join(("M" if i == 0 else "L") + f"{fmt(x,1)},{fmt(y,1)}" for i, (x, y) in enumerate(pts))
    svg.add(f'<path d="{d}" fill="none" stroke="{CYAN}" stroke-width="1" opacity=".6"/>')
    svg.add(f'<circle r="2.2" fill="{ICE}"><animateMotion dur="6s" repeatCount="indefinite" path="{d}"/></circle>')
    return svg


def main() -> None:
    (ASSETS / "footer").mkdir(parents=True, exist_ok=True)
    (ASSETS / "icons").mkdir(parents=True, exist_ok=True)
    (ASSETS / "animations").mkdir(parents=True, exist_ok=True)
    outputs = [
        closing().save(ASSETS / "footer" / "closing.svg"),
        icon_button("GitHub", "@Prince770445", "github.com/Prince770445", GLYPHS["github"]).save(ASSETS / "icons" / "github.svg"),
        icon_button("LinkedIn", "prince-goyal", "linkedin.com/in/prince-goyal-2b8a80284", GLYPHS["linkedin"]).save(ASSETS / "icons" / "linkedin.svg"),
        icon_button("Instagram", "@princegoyal8555", "instagram.com/princegoyal8555", GLYPHS["instagram"]).save(ASSETS / "icons" / "instagram.svg"),
        divider().save(ASSETS / "animations" / "divider.svg"),
    ]
    mono = Svg(160, 160, "PG monogram", "Geometric PG monogram with two orbital rings.")
    mono.add(pg_monogram(80, 80, 44))
    outputs.append(mono.save(ASSETS / "icons" / "pg_monogram.svg"))
    for path in outputs:
        print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
