"""
Identity record panel -> assets/panels/identity.svg

Text is grounded in the audited repositories and the CV published in
Portfolio-prince/src/core/content.ts; the "learning" and "goals" lines are the
next steps the repositories themselves name (see docs/AUDIT.md).
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, ICE, LINE, MUTED, NAVY, PANEL, SILVER, VIOLET,  # noqa: E402
                    Box, Svg, corner_marks, fmt, glow_filter, panel_rect, pg_monogram, plate, text)

OUT = ASSETS / "panels" / "identity.svg"

FIELDS = [
    ("NAME", "Prince Goyal  ·  B.E. Computer Science, Chandigarh University (2023 - present)"),
    ("AREAS OF INTEREST", "systems programming · data science · intelligent systems · network security · interactive 3D"),
    ("CURRENTLY LEARNING", "production FastAPI + Next.js platforms · LLM provider integration · multithreaded C++20 pipelines"),
    ("CURRENT EXPERIMENTS", "Knowledge Max (interview simulator, v0.9) · Advanced Packet Analyzer v2 (DPI engine) · Hyperlattice (4D portfolio)"),
    ("PHILOSOPHY", "measure before claiming - every README should say what was tested, and what was not"),
    ("TECHNOLOGIES", "Python · C++ · TypeScript · React/Next.js · FastAPI · PostgreSQL · scikit-learn · pandas · Docker · CMake"),
    ("FUTURE GOALS", "run Knowledge Max on a real model provider · validate live capture in the analyzer · more research (ICCNCT 2026)"),
]


def lorenz_points(n: int = 2200, dt: float = 0.006) -> list[tuple[float, float, float]]:
    sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0
    s = (1.0, 1.0, 1.0)
    pts = []
    for i in range(n + 300):
        x, y, z = s
        dx, dy, dz = sigma * (y - x), x * (rho - z) - y, x * y - beta * z
        s = (x + dx * dt, y + dy * dt, z + dz * dt)
        if i >= 300:
            pts.append(s)
    return pts


def lorenz_svg(cx: float, cy: float, scale: float) -> str:
    pts = lorenz_points()
    d = "".join(("M" if i == 0 else "L") + f"{fmt(cx + x*scale,1)},{fmt(cy - (z-25)*scale,1)}" for i, (x, y, z) in enumerate(pts[::2]))
    return (f'<path class="lorenz" d="{d}" fill="none" stroke="{CYAN}" stroke-width=".9" opacity=".75"/>'
            f'<circle class="tracer" r="2.4" fill="{ICE}" filter="url(#glow)">'
            f'<animateMotion dur="22s" repeatCount="indefinite" path="{d}"/></circle>')


def build() -> Svg:
    W, H = 1100, 300
    svg = Svg(W, H, "Identity record - Prince Goyal",
              "Identity record: name, areas of interest, current learning, experiments, philosophy, technologies and goals, "
              "beside a Lorenz attractor drawn by numerical integration.")
    svg.css("""
.lorenz { stroke-dasharray: 3000; stroke-dashoffset: 3000; animation: draw 22s linear infinite; }
@keyframes draw { 0% { stroke-dashoffset: 3000 } 70%,100% { stroke-dashoffset: 0 } }
.pulse { animation: pulse 3s ease-in-out infinite; }
@keyframes pulse { 0%,100% { opacity: .5 } 50% { opacity: 1 } }
""")
    svg.defs(glow_filter("glow", 2, 1))
    box = Box(1, 1, W - 2, H - 2)
    svg.add(panel_rect(box, radius=12))
    svg.add(corner_marks(Box(8, 8, W - 16, H - 16), size=10, opacity=0.6))
    svg.add(plate(22, 16, "RECORD 770445", "IDENTITY", width=720))
    for i, (key, value) in enumerate(FIELDS):
        y = 66 + i * 32
        svg.add(text(22, y, key, size=7.5, fill=VIOLET, letter_spacing=2))
        svg.add(text(22, y + 14, value, size=10.5, fill=SILVER if i != 0 else ICE))
        svg.add(f'<line x1="22" y1="{y + 21}" x2="760" y2="{y + 21}" stroke="{LINE}" stroke-width=".6"/>')
    # right: Lorenz attractor as the "signature" of a curious system
    svg.add(f'<rect x="790" y="22" width="288" height="256" rx="8" fill="{NAVY}" stroke="{LINE}"/>')
    svg.add(lorenz_svg(934, 150, 4.2))
    svg.add(text(802, 40, "LORENZ ATTRACTOR · σ=10  ρ=28  β=8/3", size=7, fill=MUTED, letter_spacing=1))
    svg.add(text(802, 268, "sensitive dependence on initial conditions", size=7, fill=DIM))
    svg.add(pg_monogram(1046, 252, 12, opacity=0.9, stroke_width=1.4))
    return svg


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    path = build().save(OUT)
    print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
