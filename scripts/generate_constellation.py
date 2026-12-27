"""
Repository constellation -> assets/statistics/constellation.svg

Measured: one star per original (non-fork, non-empty) public repository; star size
follows repository size (log scale); two stars are linked when the repositories
share a programming language (link strength = number of shared languages).
Layout: deterministic force-directed relaxation seeded with 770445.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, ICE, LINE, MUTED, SILVER, VIOLET, Svg, fmt,  # noqa: E402
                    glow_filter, rng, text)
from config import CONSTELLATION_EXCLUDE  # noqa: E402
from github_data import load_all  # noqa: E402

OUT = ASSETS / "statistics" / "constellation.svg"
W, H = 1100, 420
IGNORED_LANGUAGES = {"Mako", "Batchfile", "PowerShell", "Shell", "Dockerfile", "Go Template", "CMake"}


def layout(nodes: list[str], edges: dict[tuple[str, str], int]) -> dict[str, tuple[float, float]]:
    r = rng(71)
    pos = {n: [r.uniform(160, W - 160), r.uniform(70, H - 90)] for n in nodes}
    for step in range(400):
        temp = 6.0 * (1 - step / 400) + 0.3
        forces = {n: [0.0, 0.0] for n in nodes}
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                dx, dy = pos[b][0] - pos[a][0], pos[b][1] - pos[a][1]
                dist = max(math.hypot(dx, dy), 1.0)
                rep = 9000 / (dist * dist)
                fx, fy = dx / dist * rep, dy / dist * rep
                forces[a][0] -= fx; forces[a][1] -= fy
                forces[b][0] += fx; forces[b][1] += fy
                weight = edges.get((a, b), edges.get((b, a), 0))
                if weight:
                    att = (dist - 150) * 0.02 * weight
                    fx, fy = dx / dist * att, dy / dist * att
                    forces[a][0] += fx; forces[a][1] += fy
                    forces[b][0] -= fx; forces[b][1] -= fy
        for n in nodes:
            fx, fy = forces[n]
            mag = max(math.hypot(fx, fy), 1e-6)
            scale = min(mag, temp) / mag
            pos[n][0] = min(W - 120, max(120, pos[n][0] + fx * scale))
            pos[n][1] = min(H - 70, max(60, pos[n][1] + fy * scale))
    return {n: (p[0], p[1]) for n, p in pos.items()}


def build() -> Svg:
    data = load_all()
    repos = [r for r in data["repos"] if not r["fork"] and r["size"] > 0 and r["name"] not in CONSTELLATION_EXCLUDE]
    languages = data["languages"]
    names = [r["name"] for r in repos]
    lang_sets = {n: {l for l in languages.get(n, {}) if l not in IGNORED_LANGUAGES} for n in names}
    edges = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            shared = lang_sets[a] & lang_sets[b]
            if shared:
                edges[(a, b)] = len(shared)
    pos = layout(names, edges)
    sizes = {r["name"]: r["size"] for r in repos}
    primary = {r["name"]: r["language"] for r in repos}

    svg = Svg(W, H, "Repository constellation",
              f"{len(names)} public repositories drawn as stars, linked when they share a programming language; "
              "star size follows repository size.")
    svg.css("""
.tw { animation: tw 4s ease-in-out infinite; }
@keyframes tw { 0%,100% { opacity: .55 } 50% { opacity: 1 } }
.link { stroke-dasharray: 4 6; animation: flow 3s linear infinite; }
@keyframes flow { to { stroke-dashoffset: -20 } }
""")
    svg.defs(glow_filter("glow", 2.5, 1.0))
    r = rng(72)
    svg.add("".join(f'<circle cx="{fmt(r.uniform(0,W),1)}" cy="{fmt(r.uniform(0,H),1)}" r="{fmt(r.uniform(.3,.8),2)}" fill="{SILVER}" opacity="{fmt(r.uniform(.12,.4))}"/>' for _ in range(140)))
    for (a, b), weight in edges.items():
        (x1, y1), (x2, y2) = pos[a], pos[b]
        svg.add(f'<line class="link" x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" stroke="{CYAN if weight > 1 else ICE}" '
                f'stroke-width="{fmt(0.5 + 0.45*weight)}" opacity="{fmt(0.18 + 0.12*weight)}"/>')
    color_by_lang = {"Python": CYAN, "C++": VIOLET, "TypeScript": ICE, "JavaScript": ICE, "Jupyter Notebook": CYAN, "HTML": SILVER}
    for n in names:
        x, y = pos[n]
        radius = 2.2 + 1.3 * math.log10(max(sizes[n], 1))
        col = color_by_lang.get(primary[n], SILVER)
        delay = -r.uniform(0, 4)
        svg.add(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(radius*2.6)}" fill="{col}" opacity=".08"/>')
        svg.add(f'<circle class="tw" style="animation-delay:{fmt(delay)}s" cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(radius)}" fill="{col}" filter="url(#glow)">'
                f'<title>{n} · {primary[n] or "no language"} · {sizes[n]} KB · languages: {", ".join(sorted(lang_sets[n])) or "none"}</title></circle>')
        svg.add(text(x, y + radius + 11, n, size=7.5, fill=SILVER, anchor="middle"))
        svg.add(text(x, y + radius + 21, (primary[n] or "").lower(), size=6.2, fill=MUTED, anchor="middle"))
    svg.add(text(18, 22, "REPOSITORY CONSTELLATION", size=11, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=3))
    svg.add(text(18, 38, f"{len(names)} original public repositories · {len(edges)} shared-language links", size=8, fill=CYAN, letter_spacing=1))
    legend = ["star size = repository size (log) · colour = primary language",
              "link = shared language · thicker = more languages in common · layout is force-directed, seeded 770445"]
    for i, line in enumerate(legend):
        svg.add(text(W - 18, H - 24 + i * 12, line, size=7, fill=MUTED, anchor="end"))
    return svg


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    path = build().save(OUT)
    print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
