"""
EXPERIMENT ARCHIVE - one scientific card per featured project.

Each card: experiment id, title, status, problem/solution lines, technology chips,
verified figures (taken from the repository itself) and an original animated
thumbnail.  Outputs assets/projects/exp-0N.svg.

All facts come from the audited repositories (see docs/AUDIT.md); nothing here
is estimated.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, DIM, FONT_DISPLAY, FONT_MONO, ICE, LINE, MUTED, NAVY, PANEL, SILVER,  # noqa: E402
                    SPACE, VIOLET, WARM, Box, Svg, corner_marks, fmt, glow_filter, linear_gradient, panel_rect, rng, text)

OUT_DIR = ASSETS / "projects"
W, H = 560, 300

PROJECTS = [
    {
        "id": "EXP-01", "file": "exp-01-packet-analyzer", "title": "Advanced Packet Analyzer",
        "subtitle": "Deep packet inspection engine · C++20",
        "status": ("ACTIVE", CYAN), "repo": "Adavanced-Packet-Analyzer",
        "problem": "Encrypted traffic hides which application a connection belongs to.",
        "solution": "Decode every layer, group packets into flows and classify apps from TLS SNI, HTTP Host, DNS and ALPN evidence - no decryption.",
        "tech": ["C++20", "CMake", "Qt 6", "Python", "doctest"],
        "figures": [("1.68 M", "packets/s · 4 workers"), ("40", "app signatures"), ("22", "malformed cases")],
        "note": "figures as measured in the repository's own benchmarks",
    },
    {
        "id": "EXP-02", "file": "exp-02-knowledge-max", "title": "Knowledge Max",
        "subtitle": "AI interview simulator with a Knowledge DNA model",
        "status": ("v0.9 · IN DEVELOPMENT", VIOLET), "repo": "Knowledge-Max",
        "problem": "Interview prep tools give feedback but never track what you actually know.",
        "solution": "A closed loop: assess → find gaps → teach → practice → interview → re-assess, on an evidence ledger per topic.",
        "tech": ["Next.js", "React", "TypeScript", "FastAPI", "PostgreSQL", "pgvector"],
        "figures": [("21", "interview subjects"), ("144", "coding problems"), ("8", "sandbox languages")],
        "note": "provider adapters; simulated provider until an API key is set",
    },
    {
        "id": "EXP-03", "file": "exp-03-hyperlattice", "title": "Hyperlattice Portfolio",
        "subtitle": "A four-dimensional portfolio you rotate by hand",
        "status": ("SOURCE", ICE), "repo": "Portfolio-prince",
        "problem": "Portfolios are scrolled, skimmed and forgotten.",
        "solution": "The CV lives in the eight cells of a tesseract; dragging rotates it through the 4th dimension until a chamber enters 3-space.",
        "tech": ["React", "TypeScript", "three.js", "R3F", "GLSL", "Vite"],
        "figures": [("8", "tesseract chambers"), ("4D", "XW · YW · ZW input"), ("0", "assets downloaded")],
        "note": "procedural geometry, custom shaders · Vercel deployment currently offline (404)",
    },
    {
        "id": "EXP-04", "file": "exp-04-pavbhaji", "title": "Pav Bhaji Text Classifier",
        "subtitle": "Is this Instagram post really about pav bhaji?",
        "status": ("COMPLETE", ICE), "repo": "-PavBhaji-Challenge",
        "problem": "Food bloggers spam #pavbhaji on posts that show something else entirely.",
        "solution": "Text-only pipeline: word + char TF-IDF, engagement features and food lexicons, 5 models under 5-fold CV.",
        "tech": ["Python", "scikit-learn", "pandas", "TF-IDF", "Jupyter"],
        "figures": [("0.676", "F1 · NB · 5-fold CV"), ("0.738", "ROC-AUC · CV"), ("452", "labelled posts")],
        "note": "metrics from models/model_card.json in the repository",
    },
    {
        "id": "EXP-05", "file": "exp-05-seat-booking", "title": "Organization Seat Booking",
        "subtitle": "Rule-driven office seat reservations",
        "status": ("PROTOTYPE", VIOLET), "repo": "seating-plan",
        "problem": "Ten squads share fifty seats on a two-week rotation - and nobody knows who may sit where.",
        "solution": "A React seat map that enforces batch eligibility, floater vs regular seats, holidays and the 3 PM booking window.",
        "tech": ["React", "Vite", "JavaScript", "CSS"],
        "figures": [("50", "seats (10 floater)"), ("10 × 2", "squads × batches"), ("15:00", "booking opens")],
        "note": "front-end with mock data; design document (LLD) included",
    },
    {
        "id": "EXP-06", "file": "exp-06-skillcraft-ds", "title": "Data Science Internship Series",
        "subtitle": "SkillCraft Technology · four analysis tasks",
        "status": ("COMPLETE · 2025", ICE), "repo": "SCT_DS_3",
        "problem": "Four open datasets, four questions: habits, survival, heart disease, road accidents.",
        "solution": "Exploratory analysis with pandas/seaborn and a tuned decision tree classifier for heart-disease prediction.",
        "tech": ["Python", "pandas", "seaborn", "scikit-learn", "Jupyter"],
        "figures": [("0.844", "test accuracy · tree"), ("depth 4", "gini · min leaf 10"), ("4", "notebooks")],
        "note": "SCT_DS_1 · SCT_DS_2 · SCT_DS_3 · SCT_DS_4",
    },
]


# --------------------------------------------------------------------------- #
# Thumbnails (each drawn inside a 232 x 190 box at origin)
# --------------------------------------------------------------------------- #

def thumb_packet_pipeline() -> str:
    """Packets flow reader -> 4 workers -> ordered sink; tags light up as flows are classified."""
    parts = [f'<rect x="0" y="0" width="232" height="190" fill="{NAVY}" rx="6"/>']
    stages = [(14, "READER"), (92, "WORKERS ×4"), (176, "SINK")]
    for x, label in stages:
        parts.append(f'<rect x="{x}" y="60" width="42" height="70" rx="4" fill="{PANEL}" stroke="{LINE}"/>')
        parts.append(text(x + 21, 143, label, size=6, fill=MUTED, anchor="middle", letter_spacing=0.8))
    for i in range(4):
        parts.append(f'<rect x="100" y="{68 + i*15}" width="26" height="9" rx="2" fill="{PANEL}" stroke="{VIOLET}" stroke-width=".8"/>')
        parts.append(f'<rect class="busy" style="animation-delay:{fmt(-i*0.4)}s" x="102" y="{70 + i*15}" width="22" height="5" rx="1" fill="{VIOLET}" opacity=".6"/>')
    parts.append(f'<path d="M56,95 H92 M134,95 H176" stroke="{LINE}" stroke-width="6"/>')
    parts.append(f'<path class="flow" d="M56,95 H92 M134,95 H176" stroke="{CYAN}" stroke-width="2" stroke-dasharray="6 8"/>')
    tags = [("TLS · netflix.com", CYAN), ("DNS · api.github.com", ICE), ("HTTP · httpbin.org", VIOLET), ("QUIC · unknown", MUTED)]
    for i, (label, col) in enumerate(tags):
        parts.append(f'<g class="tag" style="animation-delay:{fmt(i*1.6)}s">'
                     f'<rect x="14" y="{10 + i*11}" width="110" height="9" rx="2" fill="{PANEL}" stroke="{col}" stroke-width=".6"/>'
                     f'{text(18, 17 + i*11, label, size=6, fill=col)}</g>')
    parts.append(f'<rect x="14" y="160" width="204" height="18" rx="3" fill="{PANEL}" stroke="{LINE}"/>')
    parts.append(text(20, 172, "flows: 35   apps: 18   confidence: confirmed / inferred / unknown", size=5.6, fill=SILVER))
    parts.append(f'<circle cx="197" cy="68" r="3" fill="{CYAN}" class="busy"/>')
    return "".join(parts)


def thumb_knowledge_graph() -> str:
    """A radial knowledge map: mastery arcs around topic nodes, evidence pulses travelling inward."""
    r = rng(31)
    parts = [f'<rect x="0" y="0" width="232" height="190" fill="{NAVY}" rx="6"/>']
    cx, cy = 116, 95
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{PANEL}" stroke="{CYAN}" stroke-width="1"/>')
    parts.append(text(cx, cy + 3, "DNA", size=7, fill=CYAN, anchor="middle", letter_spacing=1))
    topics = ["DSA", "DBMS", "OS", "NET", "ML", "SYS", "CLOUD", "HR"]
    for i, name in enumerate(topics):
        ang = 2 * math.pi * i / len(topics) - math.pi / 2
        x, y = cx + 68 * math.cos(ang), cy + 68 * math.sin(ang)
        mastery = r.uniform(0.2, 0.95)
        parts.append(f'<line x1="{cx}" y1="{cy}" x2="{fmt(x)}" y2="{fmt(y)}" stroke="{LINE}" stroke-width="1"/>')
        parts.append(f'<circle class="pulse" style="animation-delay:{fmt(-i*0.7)}s" r="2" fill="{ICE}">'
                     f'<animateMotion dur="{fmt(2.5 + i*0.3)}s" repeatCount="indefinite" path="M{fmt(x)},{fmt(y)} L{cx},{cy}"/></circle>')
        parts.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="11" fill="{PANEL}" stroke="{LINE}"/>')
        arc_end = 2 * math.pi * mastery
        ex, ey = x + 11 * math.cos(arc_end - math.pi / 2), y + 11 * math.sin(arc_end - math.pi / 2)
        large = 1 if mastery > 0.5 else 0
        parts.append(f'<path d="M{fmt(x)},{fmt(y-11)} A11,11 0 {large} 1 {fmt(ex)},{fmt(ey)}" fill="none" stroke="{VIOLET if mastery < 0.5 else CYAN}" stroke-width="2"/>')
        parts.append(text(x, y + 2.5, name, size=5.5, fill=SILVER, anchor="middle"))
    parts.append(text(8, 182, "mastery · confidence · trend  per topic, from assessment evidence", size=5.6, fill=MUTED))
    return "".join(parts)


def tesseract_frames(frames: int = 48, size: float = 16) -> list[list[tuple[float, float]]]:
    """Project a tesseract rotating in the XW and YZ planes; returns per-frame 2-D vertex lists."""
    verts = [(x, y, z, w) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)]
    out = []
    for f in range(frames):
        a = 2 * math.pi * f / frames
        b = 0.5 * a
        pts = []
        for x, y, z, w in verts:
            x2, w2 = x * math.cos(a) - w * math.sin(a), x * math.sin(a) + w * math.cos(a)   # XW rotation
            y2, z2 = y * math.cos(b) - z * math.sin(b), y * math.sin(b) + z * math.cos(b)   # YZ rotation
            d4 = 2.6 / (2.6 - w2)                     # 4D -> 3D perspective
            x3, y3, z3 = x2 * d4, y2 * d4, z2 * d4
            d3 = 5.0 / (5.0 - z3)                     # 3D -> 2D perspective
            pts.append((x3 * d3 * size, y3 * d3 * size))
        out.append(pts)
    return out


def thumb_tesseract() -> str:
    frames = tesseract_frames()
    verts = [(x, y, z, w) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)]
    edges = [(i, j) for i in range(16) for j in range(i + 1, 16)
             if sum(1 for k in range(4) if verts[i][k] != verts[j][k]) == 1]
    parts = [f'<rect x="0" y="0" width="232" height="190" fill="{NAVY}" rx="6"/>']
    parts.append(f'<g transform="translate(116,95)">')
    dur = "14s"
    for i, j in edges:
        col = CYAN if verts[i][3] == 1 and verts[j][3] == 1 else (VIOLET if verts[i][3] == -1 and verts[j][3] == -1 else ICE)
        x1 = ";".join(fmt(fr[i][0], 1) for fr in frames) + ";" + fmt(frames[0][i][0], 1)
        y1 = ";".join(fmt(fr[i][1], 1) for fr in frames) + ";" + fmt(frames[0][i][1], 1)
        x2 = ";".join(fmt(fr[j][0], 1) for fr in frames) + ";" + fmt(frames[0][j][0], 1)
        y2 = ";".join(fmt(fr[j][1], 1) for fr in frames) + ";" + fmt(frames[0][j][1], 1)
        parts.append(f'<line stroke="{col}" stroke-width="1" opacity=".85">'
                     f'<animate attributeName="x1" values="{x1}" dur="{dur}" repeatCount="indefinite"/>'
                     f'<animate attributeName="y1" values="{y1}" dur="{dur}" repeatCount="indefinite"/>'
                     f'<animate attributeName="x2" values="{x2}" dur="{dur}" repeatCount="indefinite"/>'
                     f'<animate attributeName="y2" values="{y2}" dur="{dur}" repeatCount="indefinite"/></line>')
    parts.append("</g>")
    parts.append(text(8, 14, "tesseract · rotation in XW and YZ planes", size=6, fill=MUTED))
    parts.append(text(8, 182, "8 cells = 8 CV chambers · 32 edges · 16 vertices", size=5.6, fill=MUTED))
    return "".join(parts)


def thumb_classifier() -> str:
    parts = [f'<rect x="0" y="0" width="232" height="190" fill="{NAVY}" rx="6"/>']
    tokens = ["#pavbhaji", "butter", "juhu", "#panipuri", "momos", "street", "bhaji", "#vadapav"]
    r = rng(41)
    for i, tok in enumerate(tokens):
        x, y = 10 + (i % 2) * 52, 14 + (i // 2) * 16
        col = CYAN if "bhaji" in tok or tok in ("butter", "juhu") else VIOLET
        parts.append(f'<g class="tok" style="animation-delay:{fmt(-r.uniform(0,4))}s">'
                     f'<rect x="{x}" y="{y}" width="48" height="11" rx="2" fill="{PANEL}" stroke="{col}" stroke-width=".6"/>'
                     f'{text(x + 24, y + 8, tok, size=5.8, fill=col, anchor="middle")}</g>')
    parts.append(f'<path d="M112,45 H130" stroke="{LINE}" stroke-width="4"/><path class="flow" d="M112,45 H130" stroke="{CYAN}" stroke-width="1.5" stroke-dasharray="4 6"/>')
    parts.append(f'<rect x="132" y="14" width="90" height="62" rx="3" fill="{PANEL}" stroke="{LINE}"/>')
    parts.append(text(177, 26, "TF-IDF  word 1-2 · char 3-5", size=5.5, fill=MUTED, anchor="middle"))
    for row in range(5):
        for col in range(10):
            v = r.random()
            parts.append(f'<rect x="{136 + col*8.4}" y="{32 + row*8}" width="6.5" height="6" fill="{CYAN}" opacity="{fmt(0.08 + 0.8*v**3)}"/>')
    models = [("NB", 0.676), ("RF", 0.649), ("LR", 0.630), ("GB", 0.617), ("SVM", 0.509)]
    parts.append(text(10, 96, "5-fold CV · F1", size=6, fill=MUTED, letter_spacing=0.8))
    for i, (name, f1) in enumerate(models):
        y = 104 + i * 15
        parts.append(text(10, y + 8, name, size=6.5, fill=SILVER))
        parts.append(f'<rect x="36" y="{y}" width="150" height="10" rx="2" fill="{PANEL}"/>')
        parts.append(f'<rect class="bar" x="36" y="{y}" width="{fmt(150*f1)}" height="10" rx="2" fill="{CYAN if i == 0 else VIOLET}" opacity="{".95" if i == 0 else ".6"}"/>')
        parts.append(text(192, y + 8, f"{f1:.3f}", size=6.2, fill=ICE if i == 0 else MUTED))
    parts.append(text(8, 184, "text only: no CNNs, no image pixels", size=5.6, fill=MUTED))
    return "".join(parts)


def thumb_seats() -> str:
    parts = [f'<rect x="0" y="0" width="232" height="190" fill="{NAVY}" rx="6"/>']
    r = rng(51)
    booked = {5, 12, 45, 23, 31, 8, 47}
    for i in range(50):
        col, row = i % 10, i // 10
        x, y = 14 + col * 20.5, 30 + row * 20
        floater = i >= 40
        fill = PANEL
        stroke = VIOLET if floater else LINE
        if i + 1 in booked:
            fill = "#1E2A4C"
        parts.append(f'<rect x="{x}" y="{y}" width="16" height="14" rx="3" fill="{fill}" stroke="{stroke}" stroke-width=".8"/>')
        if i + 1 in booked:
            parts.append(f'<rect x="{x+4}" y="{y+4}" width="8" height="6" rx="1" fill="{MUTED}"/>')
    parts.append(f'<rect class="cursor" x="12" y="28" width="20" height="18" rx="4" fill="none" stroke="{CYAN}" stroke-width="1.4"/>')
    parts.append(text(14, 20, "REGULAR 1-40", size=6, fill=MUTED, letter_spacing=0.8))
    parts.append(text(218, 20, "FLOATER 41-50", size=6, fill=VIOLET, anchor="end", letter_spacing=0.8))
    days = ["M", "T", "W", "T", "F"]
    for wk in range(2):
        for d, label in enumerate(days):
            x, y = 14 + d * 20.5 + wk * 110, 142
            on = (wk == 0 and d < 3) or (wk == 1 and d >= 3)
            parts.append(f'<rect x="{x}" y="{y}" width="16" height="14" rx="2" fill="{CYAN if on else PANEL}" opacity="{".85" if on else "1"}" stroke="{LINE}" stroke-width=".6"/>')
            parts.append(text(x + 8, y + 10, label, size=6, fill=SPACE if on else MUTED, anchor="middle"))
        parts.append(text(14 + wk * 110, 168, f"WEEK {wk+1} · BATCH 1", size=5.6, fill=MUTED, letter_spacing=0.8))
    parts.append(text(8, 184, "advance booking opens 15:00 · holidays blocked · ISO-week rotation", size=5.4, fill=MUTED))
    return "".join(parts)


def thumb_datascience() -> str:
    parts = [f'<rect x="0" y="0" width="232" height="190" fill="{NAVY}" rx="6"/>']
    # mini histogram (DS_1 habits / DS_4 accidents)
    heights = [12, 20, 34, 46, 38, 26, 16, 9]
    for i, hgt in enumerate(heights):
        parts.append(f'<rect class="bar" x="{12 + i*12}" y="{70 - hgt}" width="9" height="{hgt}" fill="{ICE}" opacity=".8"/>')
    parts.append(text(12, 82, "DS_1 · habits distribution", size=5.6, fill=MUTED))
    # survival bars (DS_2 Titanic)
    parts.append(f'<rect x="124" y="30" width="18" height="40" fill="{VIOLET}" opacity=".8"/><rect x="146" y="46" width="18" height="24" fill="{VIOLET}" opacity=".5"/>')
    parts.append(f'<rect x="176" y="22" width="18" height="48" fill="{CYAN}" opacity=".8"/><rect x="198" y="58" width="18" height="12" fill="{CYAN}" opacity=".5"/>')
    parts.append(text(124, 82, "DS_2 · survival by sex", size=5.6, fill=MUTED))
    # decision tree (DS_3)
    nodes = [(60, 104), (36, 128), (84, 128), (24, 152), (48, 152), (72, 152), (96, 152)]
    for i, (x, y) in enumerate(nodes):
        if i > 0:
            px, py = nodes[(i - 1) // 2]
            parts.append(f'<line x1="{px}" y1="{py}" x2="{x}" y2="{y}" stroke="{LINE}" stroke-width="1.2"/>')
    for i, (x, y) in enumerate(nodes):
        parts.append(f'<circle class="node" style="animation-delay:{fmt(i*0.3)}s" cx="{x}" cy="{y}" r="6" fill="{PANEL}" stroke="{CYAN if i == 0 else ICE}" stroke-width="1.2"/>')
    parts.append(text(60, 172, "DS_3 · decision tree · acc 0.844", size=5.6, fill=MUTED, anchor="middle"))
    # accidents by weekday (DS_4)
    vals = [30, 34, 33, 36, 42, 28, 22]
    for i, v in enumerate(vals):
        parts.append(f'<rect class="bar" x="{130 + i*13}" y="{150 - v}" width="10" height="{v}" fill="{VIOLET if i != 4 else CYAN}" opacity=".8"/>')
    parts.append(text(130, 172, "DS_4 · accidents / weekday", size=5.6, fill=MUTED))
    return "".join(parts)


THUMBS = {
    "EXP-01": thumb_packet_pipeline, "EXP-02": thumb_knowledge_graph, "EXP-03": thumb_tesseract,
    "EXP-04": thumb_classifier, "EXP-05": thumb_seats, "EXP-06": thumb_datascience,
}

CARD_CSS = f"""
.flow {{ animation: flow 1.2s linear infinite; }}
@keyframes flow {{ to {{ stroke-dashoffset: -28 }} }}
.busy {{ animation: busy 1.6s ease-in-out infinite; }}
@keyframes busy {{ 0%,100% {{ opacity: .25 }} 50% {{ opacity: 1 }} }}
.tag {{ animation: tag 6.4s ease-in-out infinite; opacity: .35 }}
@keyframes tag {{ 0%,100% {{ opacity: .35 }} 10%,25% {{ opacity: 1 }} }}
.pulse {{ animation: pulse 2s ease-in-out infinite; }}
@keyframes pulse {{ 0%,100% {{ opacity: .2 }} 50% {{ opacity: 1 }} }}
.tok {{ animation: tok 4s ease-in-out infinite; }}
@keyframes tok {{ 0%,100% {{ opacity: .45 }} 50% {{ opacity: 1 }} }}
.bar {{ transform-origin: left center; animation: grow 3s ease-out infinite; }}
@keyframes grow {{ 0% {{ transform: scaleX(0) }} 35%,100% {{ transform: scaleX(1) }} }}
.cursor {{ animation: seatcursor 8s steps(1) infinite; }}
@keyframes seatcursor {{ 0% {{ transform: translate(0,0) }} 20% {{ transform: translate(61.5px,0) }} 40% {{ transform: translate(123px,20px) }} 60% {{ transform: translate(41px,60px) }} 80% {{ transform: translate(164px,80px) }} }}
.node {{ animation: node 3s ease-in-out infinite; }}
@keyframes node {{ 0%,100% {{ fill: {PANEL} }} 50% {{ fill: {CYAN}; }} }}
.status {{ animation: busy 2.4s ease-in-out infinite; }}
"""


def chip(x, y, label, color=ICE) -> tuple[str, float]:
    width = 7 * len(label) + 14
    markup = (f'<rect x="{fmt(x)}" y="{y}" width="{width}" height="16" rx="8" fill="{PANEL}" stroke="{color}" stroke-width=".7" opacity=".9"/>'
              f'{text(x + width/2, y + 11, label, size=8, fill=color, anchor="middle")}')
    return markup, width


def card(project: dict) -> Svg:
    status_label, status_color = project["status"]
    svg = Svg(W, H, f"{project['id']} · {project['title']}",
              f"{project['title']}: {project['problem']} {project['solution']} Status: {status_label}. "
              f"Technologies: {', '.join(project['tech'])}.")
    svg.css(CARD_CSS)
    svg.defs(glow_filter("softglow", 2, 1))
    frame = Box(1, 1, W - 2, H - 2)
    svg.add(panel_rect(frame, radius=12, fill=PANEL, stroke=LINE))
    svg.add(corner_marks(Box(8, 8, W - 16, H - 16), size=10, opacity=0.6))
    # header
    svg.add(text(22, 30, project["id"], size=10, fill=CYAN, letter_spacing=3))
    svg.add(text(82, 30, project["title"], size=15, fill=SILVER, family=FONT_DISPLAY, weight="600", letter_spacing=0.5))
    svg.add(text(82, 46, project["subtitle"], size=9.5, fill=MUTED))
    pill_w = 7 * len(status_label) + 22
    svg.add(f'<rect x="{W - 22 - pill_w}" y="18" width="{pill_w}" height="18" rx="9" fill="{NAVY}" stroke="{status_color}" stroke-width=".8"/>')
    svg.add(f'<circle class="status" cx="{W - 22 - pill_w + 11}" cy="27" r="2.6" fill="{status_color}"/>')
    svg.add(text(W - 22 - pill_w + 20, 31, status_label, size=8, fill=status_color, letter_spacing=1.2))
    svg.add(f'<line x1="22" y1="58" x2="{W-22}" y2="58" stroke="{LINE}"/>')
    # thumbnail
    svg.add('<clipPath id="thumbclip"><rect x="22" y="70" width="232" height="190" rx="6"/></clipPath>')
    svg.add(f'<g clip-path="url(#thumbclip)"><g transform="translate(22,70)">{THUMBS[project["id"]]()}</g></g>')
    svg.add(f'<rect x="22" y="70" width="232" height="190" rx="6" fill="none" stroke="{LINE}"/>')
    # text column
    x0 = 272
    svg.add(text(x0, 84, "PROBLEM", size=7.5, fill=VIOLET, letter_spacing=2))
    svg.add(wrap_text(x0, 98, project["problem"], 9.5, SILVER, 46))
    y_sol = 98 + 13 * len(wrap_lines(project["problem"], 46)) + 12
    svg.add(text(x0, y_sol, "SOLUTION", size=7.5, fill=VIOLET, letter_spacing=2))
    svg.add(wrap_text(x0, y_sol + 14, project["solution"], 9.5, SILVER, 46))
    y_fig = y_sol + 14 + 13 * len(wrap_lines(project["solution"], 46)) + 10
    # figures
    for i, (value, label) in enumerate(project["figures"]):
        fx = x0 + i * 96
        svg.add(text(fx, y_fig + 14, value, size=15, fill=CYAN, family=FONT_DISPLAY, weight="600"))
        svg.add(text(fx, y_fig + 26, label, size=6.8, fill=MUTED))
    # chips
    cx = x0
    cy = 236
    for label in project["tech"]:
        markup, width = chip(cx, cy, label)
        if cx + width > W - 20:
            cy += 20
            cx = x0
            markup, width = chip(cx, cy, label)
        svg.add(markup)
        cx += width + 6
    svg.add(text(x0, H - 14, project["note"], size=6.8, fill=DIM))
    svg.add(text(22, H - 14, f"github.com/Prince770445/{project['repo']}", size=6.8, fill=MUTED))
    return svg


def wrap_lines(s: str, width: int) -> list[str]:
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def wrap_text(x, y, s, size, fill, width) -> str:
    return "".join(text(x, y + i * 13, line, size=size, fill=fill) for i, line in enumerate(wrap_lines(s, width)))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for project in PROJECTS:
        path = card(project).save(OUT_DIR / f"{project['file']}.svg")
        print(f"wrote {path.name} ({path.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
