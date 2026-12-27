"""
Periodic table of technologies -> assets/stack/periodic_table.svg

Every tile is a technology found in the audited repositories (filled marker) or
listed in the CV published in Portfolio-prince/src/core/content.ts (hollow marker).
No proficiency bars, no percentages: a tile either has evidence or it is not here.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, FONT_MONO, ICE, LINE, MUTED, NAVY, PANEL, SILVER,  # noqa: E402
                    SPACE, VIOLET, Box, Svg, corner_marks, fmt, linear_gradient, panel_rect, plate, text)

OUT = ASSETS / "stack" / "periodic_table.svg"

# (symbol, name, source) ; source: "repo" = seen in public repositories, "cv" = CV only
CATEGORIES = [
    ("LANGUAGES", "Ln", CYAN, [
        ("Py", "Python", "repo"), ("C++", "C++", "repo"), ("Ts", "TypeScript", "repo"), ("Js", "JavaScript", "repo"),
        ("Sq", "SQL", "repo"), ("C", "C", "cv"), ("Go", "Go", "cv"), ("Ht", "HTML · CSS", "repo")]),
    ("DATABASES", "Db", ICE, [
        ("Pg", "PostgreSQL", "repo"), ("Pv", "pgvector", "repo"), ("Mg", "MongoDB", "repo")]),
    ("DATA SCIENCE", "Ds", ICE, [
        ("Pd", "pandas", "repo"), ("Np", "NumPy", "repo"), ("Mp", "Matplotlib", "repo"), ("Sb", "Seaborn", "repo"),
        ("Jp", "Jupyter", "repo"), ("Pb", "Power BI", "cv"), ("Sp", "Apache Spark", "cv"), ("Hd", "Hadoop", "cv")]),
    ("CLOUD · INFRA", "Cl", CYAN, [
        ("Vc", "Vercel", "repo"), ("Rn", "Render", "repo"), ("Dk", "Docker", "repo"), ("Az", "Azure", "cv")]),
    ("FRONTEND", "Fe", CYAN, [
        ("Re", "React", "repo"), ("Nx", "Next.js", "repo"), ("Vi", "Vite", "repo"), ("Tw", "Tailwind CSS", "repo"),
        ("Th", "three.js", "repo"), ("Ec", "ECharts", "repo"), ("Qt", "Qt 6", "repo")]),
    ("AI · ML", "Ai", VIOLET, [
        ("Sk", "scikit-learn", "repo"), ("Tf", "TF-IDF · NLP", "repo"), ("Ll", "LLM adapters", "repo"), ("Ev", "Model eval", "repo")]),
    ("BACKEND", "Be", VIOLET, [
        ("Fa", "FastAPI", "repo"), ("Fl", "Flask", "repo"), ("No", "Node.js", "repo"), ("Ex", "Express", "repo"),
        ("Sa", "SQLAlchemy", "repo"), ("Pyd", "Pydantic", "repo")]),
    ("DEV TOOLS", "Dt", SILVER, [
        ("Gt", "Git", "repo"), ("Ga", "GitHub Actions", "repo"), ("Cm", "CMake", "repo"), ("Pt", "pytest", "repo"),
        ("Vt", "Vitest", "repo"), ("Pw", "Playwright", "repo")]),
]

ROWS = [("LANGUAGES", "DATABASES"), ("DATA SCIENCE", "CLOUD · INFRA"), ("FRONTEND", "AI · ML"), ("BACKEND", "DEV TOOLS")]

TILE, GAP = 82, 5
ROW_PITCH = 102
COLS = 12
X0, Y0 = 26, 64


def decoration(category: str, color: str, x: float, y: float) -> str:
    """One small geometric motif per category, drawn in the tile's top-right corner."""
    if category == "LANGUAGES":
        return (f'<ellipse cx="{x}" cy="{y}" rx="9" ry="3.5" fill="none" stroke="{color}" stroke-width=".7" opacity=".6" transform="rotate(-25 {x} {y})"/>'
                f'<circle cx="{x+8}" cy="{y-3}" r="1.2" fill="{color}"/>')
    if category == "AI · ML":
        pts = [(x - 8, y - 4), (x - 8, y + 4), (x, y), (x + 8, y - 4), (x + 8, y + 4)]
        lines = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-width=".6" opacity=".6"/>'
                        for a in pts[:2] for b in [pts[2]]) + "".join(
            f'<line x1="{pts[2][0]}" y1="{pts[2][1]}" x2="{b[0]}" y2="{b[1]}" stroke="{color}" stroke-width=".6" opacity=".6"/>' for b in pts[3:])
        dots = "".join(f'<circle cx="{px}" cy="{py}" r="1.3" fill="{color}"/>' for px, py in pts)
        return lines + dots
    if category == "DATA SCIENCE":
        return "".join(f'<rect x="{x-9+i*4.5}" y="{y+5-h}" width="3" height="{h}" fill="{color}" opacity=".7"/>' for i, h in enumerate([4, 8, 6, 10, 7]))
    if category == "FRONTEND":
        return (f'<rect x="{x-9}" y="{y-5}" width="18" height="11" rx="1.5" fill="none" stroke="{color}" stroke-width=".7" opacity=".7"/>'
                f'<line x1="{x-9}" y1="{y-1.5}" x2="{x+9}" y2="{y-1.5}" stroke="{color}" stroke-width=".7" opacity=".7"/>')
    if category == "BACKEND":
        return "".join(f'<rect x="{x-9}" y="{y-6+i*4.5}" width="18" height="3" rx="1" fill="{color}" opacity="{.35 + i*.25}"/>' for i in range(3))
    if category == "DATABASES":
        return (f'<ellipse cx="{x}" cy="{y-5}" rx="8" ry="2.5" fill="none" stroke="{color}" stroke-width=".7" opacity=".7"/>'
                f'<path d="M{x-8},{y-5} v9 a8,2.5 0 0 0 16,0 v-9" fill="none" stroke="{color}" stroke-width=".7" opacity=".7"/>')
    if category == "DEV TOOLS":
        return f'<polygon points="{x},{y-7} {x+6},{y-3.5} {x+6},{y+3.5} {x},{y+7} {x-6},{y+3.5} {x-6},{y-3.5}" fill="none" stroke="{color}" stroke-width=".7" opacity=".7"/>'
    # cloud / infra
    return (f'<path d="M{x-8},{y+3} a4,4 0 0 1 1,-8 a5,5 0 0 1 10,-1 a4,4 0 0 1 5,9 z" fill="none" stroke="{color}" stroke-width=".7" opacity=".7"/>')


def tile(col: int, row: int, index: int, symbol: str, name: str, source: str, category: str, code: str, color: str) -> str:
    x = X0 + col * (TILE + GAP)
    y = Y0 + row * ROW_PITCH
    marker = (f'<circle cx="{x+TILE-11}" cy="{y+11}" r="3" fill="{color}"/>' if source == "repo"
              else f'<circle cx="{x+TILE-11}" cy="{y+11}" r="3" fill="none" stroke="{color}" stroke-width="1"/>')
    sym_size = 24 if len(symbol) <= 2 else 18
    return f'''
<g class="tile">
  <rect x="{x}" y="{y}" width="{TILE}" height="{TILE}" rx="6" fill="{PANEL}" stroke="{LINE}" stroke-width="1"/>
  <rect x="{x}" y="{y}" width="{TILE}" height="3" rx="1.5" fill="{color}" opacity=".9"/>
  {text(x + 8, y + 16, f"{index:02d}", size=7, fill=MUTED)}
  {marker}
  {text(x + TILE/2, y + 46, symbol, size=sym_size, fill=SILVER, family=FONT_DISPLAY, weight="600", anchor="middle")}
  {text(x + TILE/2, y + 60, name, size=7.5, fill=ICE if source == "repo" else MUTED, anchor="middle")}
  {text(x + 8, y + TILE - 7, code.upper(), size=6, fill=DIM, letter_spacing=1.5)}
  {decoration(category, color, x + TILE - 16, y + TILE - 14)}
</g>'''


def build() -> Svg:
    rows = len(ROWS)
    W = X0 * 2 + COLS * (TILE + GAP) - GAP
    H = Y0 + rows * ROW_PITCH + 30
    svg = Svg(W, H, "Periodic table of technologies",
              "Technologies grouped as languages, databases, data science, cloud, frontend, AI/ML, backend and "
              "developer tools; filled markers are found in public repositories, hollow markers come from the CV.")
    svg.css(f"""
.scan {{ animation: scan 14s linear infinite; }}
@keyframes scan {{ 0% {{ transform: translateX(-140px) }} 100% {{ transform: translateX({W + 140}px) }} }}
""")
    svg.defs(linear_gradient("scanband", [(0, CYAN, 0.0), (0.5, CYAN, 0.08), (1, CYAN, 0.0)], 0, 0, 1, 0))
    svg.add(plate(X0, 18, "STACK", "PERIODIC TABLE OF TECHNOLOGIES", width=W - 2 * X0))
    cats = {name: (code, color, items) for name, code, color, items in CATEGORIES}
    index = 1
    for row, (left, right) in enumerate(ROWS):
        col = 0
        for cat_name in (left, right):
            code, color, items = cats[cat_name]
            if cat_name == right:
                col = COLS - len(items)       # right-aligned block, leaving the gap in the middle like a real table
            x_label = X0 + col * (TILE + GAP)
            svg.add(text(x_label + 2, Y0 + row * ROW_PITCH - 7, cat_name, size=7.5, fill=color, letter_spacing=2))
            for symbol, name, source in items:
                svg.add(tile(col, row, index, symbol, name, source, cat_name, code, color))
                index += 1
                col += 1
    # scanning band (decorative)
    svg.add(f'<rect class="scan" x="0" y="{Y0 - 14}" width="140" height="{rows * ROW_PITCH}" fill="url(#scanband)"/>')
    # legend
    ly = H - 16
    svg.add(f'<circle cx="{X0 + 6}" cy="{ly - 3}" r="3" fill="{CYAN}"/>')
    svg.add(text(X0 + 16, ly, "evidence in public repositories", size=8, fill=MUTED))
    svg.add(f'<circle cx="{X0 + 226}" cy="{ly - 3}" r="3" fill="none" stroke="{CYAN}" stroke-width="1"/>')
    svg.add(text(X0 + 236, ly, "listed in the CV (Portfolio-prince), not yet in public code", size=8, fill=MUTED))
    svg.add(text(W - X0, ly, "no proficiency scores by design - evidence only", size=8, fill=DIM, anchor="end"))
    return svg


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    path = build().save(OUT)
    print(f"wrote {path} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
