"""
Shared design system for the "Midnight Observatory" profile.

Everything that must look identical across assets lives here:
palette, typography, seeded randomness (seed 770445), SVG scaffolding,
the PG monogram and the NOVA character.

Only the Python standard library is used in this module.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

# --------------------------------------------------------------------------- #
# Identity
# --------------------------------------------------------------------------- #

SEED = 770445                      # numeric part of the GitHub username
USERNAME = "Prince770445"
FULL_NAME = "PRINCE GOYAL"
TAGLINE = "Exploring the universe through code, data and curiosity."

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# --------------------------------------------------------------------------- #
# Palette (from the design brief) + derived tones
# --------------------------------------------------------------------------- #

SPACE = "#050816"      # Deep Space Black
NAVY = "#0B1026"       # Midnight Navy
CYAN = "#00E5FF"       # Electric Cyan
VIOLET = "#8B5CF6"     # Ultraviolet
ICE = "#7DD3FC"        # Ice Blue
SILVER = "#E2E8F0"     # Silver White

PANEL = "#0F172A"      # panel surface
LINE = "#1E293B"       # hairlines
MUTED = "#64748B"      # secondary text
DIM = "#334155"        # tertiary text / inactive
WARM = "#F8D48A"       # sunrise accent (used sparingly, never as a primary colour)

FONT_MONO = "'JetBrains Mono','Cascadia Code','Fira Code',Consolas,'SF Mono',Menlo,monospace"
FONT_DISPLAY = "'Segoe UI','Inter','Helvetica Neue',Arial,sans-serif"


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def rgb_to_hex(rgb) -> str:
    r, g, b = (max(0, min(255, int(round(c)))) for c in rgb)
    return f"#{r:02X}{g:02X}{b:02X}"


def mix(color_a: str, color_b: str, t: float) -> str:
    """Linear blend between two hex colours, t=0 -> a, t=1 -> b."""
    a, b = hex_to_rgb(color_a), hex_to_rgb(color_b)
    return rgb_to_hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


# --------------------------------------------------------------------------- #
# Deterministic randomness
# --------------------------------------------------------------------------- #

def rng(stream: int = 0) -> random.Random:
    """A reproducible random stream derived from the username seed."""
    return random.Random(SEED * 1000003 + stream)


# --------------------------------------------------------------------------- #
# Small math helpers
# --------------------------------------------------------------------------- #

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def smoothstep(edge0: float, edge1: float, x: float) -> float:
    t = clamp((x - edge0) / (edge1 - edge0))
    return t * t * (3 - 2 * t)


def fmt(value: float, digits: int = 2) -> str:
    """Compact number formatting for SVG attributes."""
    s = f"{value:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# --------------------------------------------------------------------------- #
# SVG scaffolding
# --------------------------------------------------------------------------- #

class Svg:
    """Tiny accumulator for hand-written SVG documents."""

    def __init__(self, width: int, height: int, title: str, desc: str = "", background: str | None = SPACE):
        self.width = width
        self.height = height
        self.title = title
        self.desc = desc
        self.background = background
        self._defs: list[str] = []
        self._css: list[str] = []
        self._body: list[str] = []

    def defs(self, markup: str) -> None:
        self._defs.append(markup.strip())

    def css(self, rules: str) -> None:
        self._css.append(rules.strip())

    def add(self, markup: str) -> None:
        self._body.append(markup.strip())

    def render(self) -> str:
        bg = ""
        if self.background:
            bg = f'<rect width="{self.width}" height="{self.height}" fill="{self.background}"/>'
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" '
            f'role="img" aria-labelledby="title desc">',
            f"<title id=\"title\">{escape(self.title)}</title>",
            f"<desc id=\"desc\">{escape(self.desc)}</desc>",
        ]
        if self._css:
            parts.append("<style>\n" + "\n".join(self._css) + "\n</style>")
        if self._defs:
            parts.append("<defs>\n" + "\n".join(self._defs) + "\n</defs>")
        parts.append(bg)
        parts.extend(self._body)
        parts.append("</svg>")
        return "\n".join(p for p in parts if p)

    def save(self, path: Path) -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.render(), encoding="utf-8")
        return path


def escape(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def glow_filter(filter_id: str, blur: float = 3.0, strength: float = 1.0) -> str:
    """A soft additive glow used for lights, stars and energy."""
    return f"""
<filter id="{filter_id}" x="-60%" y="-60%" width="220%" height="220%">
  <feGaussianBlur stdDeviation="{fmt(blur)}" result="b"/>
  <feComponentTransfer in="b" result="g"><feFuncA type="linear" slope="{fmt(strength)}"/></feComponentTransfer>
  <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>"""


def linear_gradient(grad_id: str, stops: list[tuple[float, str, float]], x1=0, y1=0, x2=0, y2=1) -> str:
    stop_markup = "".join(
        f'<stop offset="{fmt(off * 100)}%" stop-color="{col}" stop-opacity="{fmt(op)}"/>' for off, col, op in stops
    )
    return f'<linearGradient id="{grad_id}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{stop_markup}</linearGradient>'


def radial_gradient(grad_id: str, stops: list[tuple[float, str, float]], cx=0.5, cy=0.5, r=0.5, fx=None, fy=None) -> str:
    stop_markup = "".join(
        f'<stop offset="{fmt(off * 100)}%" stop-color="{col}" stop-opacity="{fmt(op)}"/>' for off, col, op in stops
    )
    focal = f' fx="{fx}" fy="{fy}"' if fx is not None else ""
    return f'<radialGradient id="{grad_id}" cx="{cx}" cy="{cy}" r="{r}"{focal}>{stop_markup}</radialGradient>'


def text(x, y, content, size=12, fill=SILVER, family=FONT_MONO, anchor="start", weight="normal",
         opacity=1.0, letter_spacing=0.0, extra="") -> str:
    ls = f' letter-spacing="{fmt(letter_spacing)}"' if letter_spacing else ""
    op = f' opacity="{fmt(opacity)}"' if opacity != 1.0 else ""
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="{family}" font-size="{fmt(size)}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{ls}{op} {extra}>{escape(content)}</text>')


def star_field(width, height, count, stream=1, min_r=0.4, max_r=1.6, y_max=None, twinkle_class="tw") -> str:
    """Decorative star field. Stars are seeded by 770445 - they are artwork, not data."""
    r = rng(stream)
    y_max = y_max or height
    out = []
    for i in range(count):
        x = r.uniform(0, width)
        y = r.uniform(0, y_max)
        rad = r.uniform(min_r, max_r)
        tone = r.random()
        col = SILVER if tone < 0.7 else (ICE if tone < 0.9 else CYAN)
        dur = r.uniform(2.5, 7.0)
        delay = -r.uniform(0, 7.0)
        base = r.uniform(0.35, 0.95)
        out.append(f'<circle class="{twinkle_class}" cx="{fmt(x,1)}" cy="{fmt(y,1)}" r="{fmt(rad,2)}" fill="{col}" '
                   f'opacity="{fmt(base)}" style="animation-duration:{fmt(dur,1)}s;animation-delay:{fmt(delay,1)}s"/>')
    return "\n".join(out)


TWINKLE_CSS = """
.tw { animation: twinkle 4s ease-in-out infinite; }
@keyframes twinkle { 0%,100% { opacity: .25 } 50% { opacity: 1 } }
"""

# --------------------------------------------------------------------------- #
# PG monogram
# --------------------------------------------------------------------------- #

def pg_monogram(x: float, y: float, size: float = 60, stroke: str = CYAN, ring: str = VIOLET,
                spin: bool = True, opacity: float = 1.0, stroke_width: float = 3.0) -> str:
    """
    Geometric PG monogram (unit construction scaled by `size`).

      * P: stem at x=-0.78 from y=-0.75 to y=0.75; bowl = semicircle of radius 0.36
        centred at (-0.78, -0.39) spanning the right half (tangent to the stem).
      * G: arc of radius 0.56 centred at (0.40, 0.09) from 35 deg to 325 deg, closed by a
        horizontal bar from the centre to the arc - the bar sits on the P bowl's base line.
      * Two orbital ellipses (semi-axes 1.05 x 0.36) rotated +-32 deg around the glyph
        centre - mirror symmetry about the vertical axis - each carrying one electron.
    """
    s = size
    sw = stroke_width
    p_stem = f'M{fmt(-0.78*s)},{fmt(-0.75*s)} L{fmt(-0.78*s)},{fmt(0.75*s)}'
    bowl_r = 0.36 * s
    p_bowl = f'M{fmt(-0.78*s)},{fmt(-0.75*s)} A{fmt(bowl_r)},{fmt(bowl_r)} 0 0 1 {fmt(-0.78*s)},{fmt(-0.03*s)}'
    gc = (0.40 * s, 0.09 * s)
    gr = 0.56 * s
    a0, a1 = math.radians(35), math.radians(325)
    g_start = (gc[0] + gr * math.cos(a0), gc[1] + gr * math.sin(a0))
    g_end = (gc[0] + gr * math.cos(a1), gc[1] + gr * math.sin(a1))
    g_arc = f'M{fmt(g_start[0])},{fmt(g_start[1])} A{fmt(gr)},{fmt(gr)} 0 1 1 {fmt(g_end[0])},{fmt(g_end[1])}'
    g_bar = f'M{fmt(gc[0])},{fmt(gc[1])} L{fmt(gc[0] + gr)},{fmt(gc[1])}'
    spin_anim = ('<animateTransform attributeName="transform" type="rotate" from="0" to="360" '
                 'dur="18s" repeatCount="indefinite"/>') if spin else ""
    rings = f"""
  <g>{spin_anim}
    <ellipse rx="{fmt(1.05*s)}" ry="{fmt(0.36*s)}" fill="none" stroke="{ring}" stroke-width="{fmt(sw*0.33)}" opacity=".7" transform="rotate(-32)"/>
    <ellipse rx="{fmt(1.05*s)}" ry="{fmt(0.36*s)}" fill="none" stroke="{ring}" stroke-width="{fmt(sw*0.33)}" opacity=".7" transform="rotate(32)"/>
    <circle cx="{fmt(1.05*s)}" cy="0" r="{fmt(0.06*s)}" fill="{stroke}" transform="rotate(-32)"/>
    <circle cx="{fmt(-1.05*s)}" cy="0" r="{fmt(0.06*s)}" fill="{stroke}" transform="rotate(32)"/>
  </g>"""
    return f"""<g transform="translate({fmt(x)},{fmt(y)})" opacity="{fmt(opacity)}">{rings}
  <g transform="translate({fmt(-0.1*s)},0)">
    <path d="{p_stem} {p_bowl}" fill="none" stroke="{stroke}" stroke-width="{fmt(sw)}" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="{g_arc} {g_bar}" fill="none" stroke="{stroke}" stroke-width="{fmt(sw)}" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
</g>"""


# --------------------------------------------------------------------------- #
# NOVA - the robotic companion
# --------------------------------------------------------------------------- #

NOVA_CSS = """
.nova-bob { animation: novaBob 3.2s ease-in-out infinite; }
@keyframes novaBob { 0%,100% { transform: translateY(0) } 50% { transform: translateY(-4px) } }
.nova-ring { animation: novaRing 1.6s ease-in-out infinite; transform-origin: center; }
@keyframes novaRing { 0%,100% { opacity: .55 } 50% { opacity: 1 } }
.nova-tip { animation: novaTip 2.4s ease-in-out infinite; }
@keyframes novaTip { 0%,100% { opacity: .4 } 50% { opacity: 1 } }
.nova-blink { animation: novaBlink 4.3s ease-in-out infinite; transform-origin: center; transform-box: fill-box; }
@keyframes novaBlink { 0%,44%,50%,100% { transform: scaleY(1) } 47% { transform: scaleY(.08) } }
.nova-look { animation: novaLook 11s ease-in-out infinite; }
@keyframes novaLook { 0%,30%,100% { transform: translate(0,0) } 36%,52% { transform: translate(-2.5px,1px) } 60%,78% { transform: translate(2px,-1px) } }
.nova-zz { animation: novaZz 3s ease-in-out infinite; opacity: 0 }
@keyframes novaZz { 0% { transform: translate(0,0); opacity: 0 } 25% { opacity: .9 } 100% { transform: translate(6px,-16px); opacity: 0 } }
.nova-wave { animation: novaWave 1.4s ease-in-out infinite; transform-origin: 21px 4px; }
@keyframes novaWave { 0%,100% { transform: rotate(0deg) } 50% { transform: rotate(-35deg) } }
.nova-scan { animation: novaScan 2.2s linear infinite; }
@keyframes novaScan { 0% { transform: translateX(-9px); opacity: 0 } 15% { opacity: .9 } 85% { opacity: .9 } 100% { transform: translateX(9px); opacity: 0 } }
"""


def nova_defs(prefix: str = "nova") -> str:
    """Gradients and filters used by the NOVA renderer (add once per SVG)."""
    return f"""
<radialGradient id="{prefix}-body" cx="0.35" cy="0.3" r="0.8">
  <stop offset="0%" stop-color="#FFFFFF"/>
  <stop offset="45%" stop-color="{SILVER}"/>
  <stop offset="100%" stop-color="#8A9BB5"/>
</radialGradient>
<linearGradient id="{prefix}-visor" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#101A3A"/>
  <stop offset="100%" stop-color="{NAVY}"/>
</linearGradient>
<radialGradient id="{prefix}-ringglow" cx="0.5" cy="0.5" r="0.5">
  <stop offset="0%" stop-color="{VIOLET}" stop-opacity=".9"/>
  <stop offset="100%" stop-color="{VIOLET}" stop-opacity="0"/>
</radialGradient>
{glow_filter(prefix + "-glow", 2.2, 1.2)}
"""


def nova(x: float, y: float, scale: float = 1.0, expression: str = "curious", prefix: str = "nova",
         flip: bool = False, bob: bool = True, extra_class: str = "", wave: bool = False,
         scan: bool = False, label: str | None = None) -> str:
    """
    Render NOVA centred at (x, y).

    expression: curious | happy | sleep | surprised | focused | wink
    Body is a 44px sphere at scale 1; total footprint ~60 x 72 px.
    """
    e = expression
    flip_t = " scale(-1,1)" if flip else ""
    bob_class = "nova-bob" if bob else ""

    # ---- eyes -------------------------------------------------------------
    if e == "sleep":
        eyes = (f'<path d="M-12,-1 q4,3 8,0" stroke="{CYAN}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
                f'<path d="M4,-1 q4,3 8,0" stroke="{CYAN}" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    elif e == "happy":
        eyes = (f'<path d="M-12,0 q4,-6 8,0" stroke="{CYAN}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                f'<path d="M4,0 q4,-6 8,0" stroke="{CYAN}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    elif e == "surprised":
        eyes = (f'<circle cx="-8" cy="-2" r="4" fill="{CYAN}"/><circle cx="8" cy="-2" r="4" fill="{CYAN}"/>'
                f'<circle cx="-8" cy="-2" r="1.6" fill="{NAVY}"/><circle cx="8" cy="-2" r="1.6" fill="{NAVY}"/>')
    elif e == "focused":
        eyes = (f'<rect x="-12" y="-3.5" width="8" height="4" rx="1.5" fill="{CYAN}"/>'
                f'<rect x="4" y="-3.5" width="8" height="4" rx="1.5" fill="{CYAN}"/>')
    elif e == "wink":
        eyes = (f'<rect class="nova-blink" x="-12" y="-5" width="8" height="6.5" rx="2.5" fill="{CYAN}"/>'
                f'<path d="M4,-1 q4,-5 8,0" stroke="{CYAN}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    else:  # curious (default)
        eyes = (f'<g class="nova-look">'
                f'<rect class="nova-blink" x="-12" y="-5" width="8" height="6.5" rx="2.5" fill="{CYAN}"/>'
                f'<rect class="nova-blink" x="4" y="-5" width="8" height="6.5" rx="2.5" fill="{CYAN}"/>'
                f'</g>')

    scan_beam = (f'<rect class="nova-scan" x="-2" y="-8" width="4" height="14" rx="1" fill="{CYAN}" opacity=".8"/>'
                 if scan else "")
    zz = ""
    if e == "sleep":
        zz = (f'<g transform="translate(20,-26)">'
              f'<text class="nova-zz" font-family="{FONT_MONO}" font-size="9" fill="{ICE}">z</text>'
              f'<text class="nova-zz" style="animation-delay:1s" x="5" y="-6" font-family="{FONT_MONO}" font-size="11" fill="{ICE}">z</text>'
              f'</g>')
    right_arm_class = "nova-wave" if wave else ""
    tag = ""
    if label:
        tag = text(0, 46, label, size=8, fill=MUTED, anchor="middle", letter_spacing=1.5)

    return f"""
<g transform="translate({fmt(x)},{fmt(y)}) scale({fmt(scale,3)}){flip_t}" class="{extra_class}">
 <g class="{bob_class}">
  <!-- magnetic propulsion ring -->
  <ellipse cx="0" cy="34" rx="22" ry="7" fill="url(#{prefix}-ringglow)" class="nova-ring"/>
  <ellipse cx="0" cy="30" rx="17" ry="4.5" fill="none" stroke="{VIOLET}" stroke-width="1.6" opacity=".9"/>
  <ellipse cx="0" cy="30" rx="10" ry="2.4" fill="none" stroke="{CYAN}" stroke-width="1" opacity=".7" class="nova-ring"/>
  <!-- arms -->
  <g class="{right_arm_class}">
    <path d="M21,4 L29,13" stroke="#B9C4D6" stroke-width="3" stroke-linecap="round"/>
    <circle cx="30" cy="14" r="3" fill="{SILVER}" stroke="#8A9BB5" stroke-width=".8"/>
  </g>
  <path d="M-21,4 L-29,13" stroke="#B9C4D6" stroke-width="3" stroke-linecap="round"/>
  <circle cx="-30" cy="14" r="3" fill="{SILVER}" stroke="#8A9BB5" stroke-width=".8"/>
  <!-- antenna -->
  <line x1="0" y1="-22" x2="0" y2="-30" stroke="#B9C4D6" stroke-width="1.6"/>
  <circle cx="0" cy="-31.5" r="2.4" fill="{CYAN}" class="nova-tip" filter="url(#{prefix}-glow)"/>
  <!-- body -->
  <circle cx="0" cy="0" r="22" fill="url(#{prefix}-body)" stroke="#C7D2E3" stroke-width=".8"/>
  <ellipse cx="-8" cy="-13" rx="6" ry="3.2" fill="#FFFFFF" opacity=".35" transform="rotate(-25 -8 -13)"/>
  <circle cx="-17" cy="8" r="1.6" fill="{VIOLET}" opacity=".9"/>
  <circle cx="17" cy="8" r="1.6" fill="{VIOLET}" opacity=".9"/>
  <!-- visor -->
  <rect x="-16" y="-10" width="32" height="16" rx="7" fill="url(#{prefix}-visor)" stroke="#1B2A4A" stroke-width=".8"/>
  <g filter="url(#{prefix}-glow)">{eyes}{scan_beam}</g>
  {zz}
  {tag}
 </g>
</g>"""


# --------------------------------------------------------------------------- #
# Section plate (a small, consistent header label used inside SVG panels)
# --------------------------------------------------------------------------- #

def plate(x, y, code: str, title: str, width=360, accent=CYAN) -> str:
    """A scientific-style header plate: `CODE // TITLE` with a hairline and accent tick."""
    return f"""
<g transform="translate({fmt(x)},{fmt(y)})">
  <rect x="0" y="0" width="3" height="18" fill="{accent}"/>
  {text(12, 13, code, size=10, fill=accent, letter_spacing=2.5)}
  {text(12 + 9 * len(code) + 10, 13, title, size=11, fill=SILVER, letter_spacing=2.5, weight="600", family=FONT_DISPLAY)}
  <line x1="0" y1="26" x2="{width}" y2="26" stroke="{LINE}" stroke-width="1"/>
</g>"""


@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2


def panel_rect(box: Box, radius=10, fill=PANEL, stroke=LINE, opacity=1.0) -> str:
    return (f'<rect x="{fmt(box.x)}" y="{fmt(box.y)}" width="{fmt(box.w)}" height="{fmt(box.h)}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1" opacity="{fmt(opacity)}"/>')


def corner_marks(box: Box, size=8, color=CYAN, opacity=0.8) -> str:
    """Viewfinder corner ticks - the recurring 'instrument' motif."""
    x, y, w, h, s = box.x, box.y, box.w, box.h, size
    d = (f"M{fmt(x)},{fmt(y+s)} V{fmt(y)} H{fmt(x+s)} "
         f"M{fmt(x+w-s)},{fmt(y)} H{fmt(x+w)} V{fmt(y+s)} "
         f"M{fmt(x+w)},{fmt(y+h-s)} V{fmt(y+h)} H{fmt(x+w-s)} "
         f"M{fmt(x+s)},{fmt(y+h)} H{fmt(x)} V{fmt(y+h-s)}")
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="1.2" opacity="{fmt(opacity)}"/>'
