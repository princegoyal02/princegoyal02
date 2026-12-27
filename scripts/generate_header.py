"""
Cinematic header: particles on Lissajous trajectories converge into "PRINCE GOYAL".

Sequence (one seamless loop of 6.4 s):
  1. a dark scientific coordinate grid
  2. particles fade in on closed Lissajous orbits  x = A cos(2*pi*a*t + phi), y = B sin(2*pi*b*t + psi)
     with integer frequencies a, b so every orbit closes exactly once per loop
  3. a rotating three-dimensional orbital structure (three rings) emerges
  4. the particles converge along curved paths into the letters of the name
  5. a scanning wave passes across the typography and "solidifies" it
  6. the tagline is typed underneath
  7. the particles release back onto their orbits and fade - the loop restarts

Procedural generation is seeded with 770445 (the numeric part of the username).
Outputs: assets/header/header.gif, assets/header/header_static.png,
         assets/header/header_static.svg (vector fallback)

Requires Pillow and numpy.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CYAN, FONT_DISPLAY, FONT_MONO, ICE, MUTED, SEED, SILVER, SPACE, TAGLINE, VIOLET,  # noqa: E402
                    Svg, clamp, fmt, hex_to_rgb, pg_monogram, smoothstep, text)

W, H = 1100, 320
FRAMES = 84
FRAME_MS = 75
PARTICLES = 1200
OUT_DIR = ASSETS / "header"

FONT_DIR = Path(r"C:\Windows\Fonts")
LINUX_FONTS = [Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]


def load_font(size: int, mono: bool = False) -> ImageFont.FreeTypeFont:
    candidates = ([FONT_DIR / "consola.ttf", FONT_DIR / "cour.ttf"] if mono
                  else [FONT_DIR / "bahnschrift.ttf", FONT_DIR / "segoeuib.ttf", FONT_DIR / "arialbd.ttf"]) + LINUX_FONTS
    for path in candidates:
        if path.exists():
            font = ImageFont.truetype(str(path), size)
            if path.name == "bahnschrift.ttf":
                try:
                    font.set_variation_by_name("SemiBold")
                except Exception:  # noqa: BLE001
                    pass
            return font
    return ImageFont.load_default()


# --------------------------------------------------------------------------- #
# Targets: sample the letters of the name
# --------------------------------------------------------------------------- #

def text_mask(label: str, size: int, letter_spacing: int = 6) -> tuple[Image.Image, tuple[int, int]]:
    font = load_font(size)
    widths = [font.getlength(ch) for ch in label]
    total = sum(widths) + letter_spacing * (len(label) - 1)
    mask = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(mask)
    x = (W - total) / 2
    top = 92
    for ch, w in zip(label, widths):
        draw.text((x, top), ch, fill=255, font=font)
        x += w + letter_spacing
    bbox = mask.getbbox()
    return mask, ((bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2)


def sample_targets(mask: Image.Image, count: int, rnd: np.random.Generator) -> np.ndarray:
    arr = np.array(mask) > 128
    ys, xs = np.nonzero(arr)
    idx = rnd.choice(len(xs), size=count, replace=len(xs) < count)
    pts = np.stack([xs[idx], ys[idx]], axis=1).astype(np.float32)
    pts += rnd.uniform(-0.6, 0.6, size=pts.shape).astype(np.float32)
    return pts


# --------------------------------------------------------------------------- #
# Orbits
# --------------------------------------------------------------------------- #

def make_orbits(count: int, rnd: np.random.Generator) -> dict[str, np.ndarray]:
    """Closed Lissajous orbits around seeded centres; integer frequencies => seamless loop."""
    centers = np.stack([rnd.uniform(60, W - 60, count), rnd.uniform(30, H - 30, count)], axis=1)
    amp_x = rnd.uniform(25, 170, count)
    amp_y = rnd.uniform(12, 70, count)
    freq_a = rnd.choice([1, 1, 2, 2, 3], count)
    freq_b = rnd.choice([1, 2, 2, 3, 4], count)
    phase_a = rnd.uniform(0, 2 * math.pi, count)
    phase_b = rnd.uniform(0, 2 * math.pi, count)
    return {"c": centers.astype(np.float32), "ax": amp_x, "ay": amp_y, "fa": freq_a, "fb": freq_b, "pa": phase_a, "pb": phase_b}


def orbit_positions(orb: dict[str, np.ndarray], t: float) -> np.ndarray:
    x = orb["c"][:, 0] + orb["ax"] * np.cos(2 * math.pi * orb["fa"] * t + orb["pa"])
    y = orb["c"][:, 1] + orb["ay"] * np.sin(2 * math.pi * orb["fb"] * t + orb["pb"])
    return np.stack([x, y], axis=1).astype(np.float32)


def ring_points(radius: float, n: int, tilt_x: float, tilt_z: float, spin: float) -> np.ndarray:
    """A circle in 3-D, rotated about x by tilt_x, about z by tilt_z, then spun about y."""
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
    pts = np.stack([radius * np.cos(ang), np.zeros(n), radius * np.sin(ang)], axis=1)

    def rot(axis: str, a: float) -> np.ndarray:
        c, s = math.cos(a), math.sin(a)
        if axis == "x":
            return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        if axis == "y":
            return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    pts = pts @ rot("x", tilt_x).T @ rot("z", tilt_z).T @ rot("y", spin).T
    return pts


def project(pts: np.ndarray, cx: float, cy: float, focal: float = 760) -> np.ndarray:
    z = pts[:, 2] + focal
    scale = focal / z
    return np.stack([cx + pts[:, 0] * scale, cy + pts[:, 1] * scale, scale], axis=1)


# --------------------------------------------------------------------------- #
# Rendering
# --------------------------------------------------------------------------- #

def grid_layer() -> np.ndarray:
    img = Image.new("RGB", (W, H), SPACE)
    draw = ImageDraw.Draw(img)
    minor = tuple(int(c) for c in np.array(hex_to_rgb(SPACE)) * 0.35 + np.array(hex_to_rgb(CYAN)) * 0.65 * 0.09 + np.array(hex_to_rgb(SPACE)) * 0.65)
    major = tuple(int(c) for c in np.array(hex_to_rgb(SPACE)) * 0.8 + np.array(hex_to_rgb(CYAN)) * 0.2)
    for x in range(0, W + 1, 25):
        draw.line([(x, 0), (x, H)], fill=major if x % 100 == 0 else minor, width=1)
    for y in range(0, H + 1, 25):
        draw.line([(0, y), (W, y)], fill=major if y % 100 == 0 else minor, width=1)
    # axis ticks and a crosshair - the "instrument" motif
    axis = tuple(int(c) for c in np.array(hex_to_rgb(SPACE)) * 0.55 + np.array(hex_to_rgb(CYAN)) * 0.45)
    draw.line([(0, H // 2), (W, H // 2)], fill=axis, width=1)
    draw.line([(W // 2, 0), (W // 2, H)], fill=axis, width=1)
    for x in range(0, W, 100):
        draw.line([(x, H // 2 - 4), (x, H // 2 + 4)], fill=axis, width=1)
    for y in range(0, H, 100):
        draw.line([(W // 2 - 4, y), (W // 2 + 4, y)], fill=axis, width=1)
    small = load_font(11, mono=True)
    for x in range(100, W, 100):
        draw.text((x + 3, H // 2 + 4), f"{x - W // 2:+d}", fill=axis, font=small)
    draw.text((8, 6), "OBSERVATORY // COORDINATE FRAME", fill=axis, font=small)
    draw.text((W - 180, 6), "SEED 770445", fill=axis, font=small)
    arr = np.asarray(img).astype(np.float32)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W]
    vign = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
    arr *= np.clip(vign, 0.35, 1)[..., None]
    return arr


def splat(buffer: np.ndarray, pts: np.ndarray, colors: np.ndarray, alpha: np.ndarray, kernel: np.ndarray) -> None:
    k = kernel.shape[0] // 2
    xs = np.round(pts[:, 0]).astype(int)
    ys = np.round(pts[:, 1]).astype(int)
    for x, y, col, a in zip(xs, ys, colors, alpha):
        if a <= 0.002 or x < k or y < k or x >= W - k or y >= H - k:
            continue
        buffer[y - k:y + k + 1, x - k:x + k + 1, :] += kernel[..., None] * (col * a)


def gaussian_kernel(radius: int, sigma: float) -> np.ndarray:
    ax = np.arange(-radius, radius + 1)
    g = np.exp(-(ax ** 2) / (2 * sigma ** 2))
    k = np.outer(g, g)
    return (k / k.max()).astype(np.float32)


def draw_rings(size: tuple[int, int], t: float, alpha: float) -> Image.Image:
    layer = Image.new("RGB", size, (0, 0, 0))
    if alpha <= 0.001:
        return layer
    draw = ImageDraw.Draw(layer)
    cx, cy = W / 2, H / 2 - 6
    spin = 2 * math.pi * t          # one full turn per loop -> seamless
    vio, ice = np.array(hex_to_rgb(VIOLET)), np.array(hex_to_rgb(ICE))
    for i, (radius, tx, tz, col) in enumerate([(128, 1.25, 0.30, vio), (104, 1.40, -0.60, ice), (150, 1.18, 1.15, vio)]):
        pts = project(ring_points(radius, 90, tx, tz, spin * (1 if i != 1 else -1) + i), cx, cy)
        for j in range(len(pts)):
            a, b = pts[j], pts[(j + 1) % len(pts)]
            depth = (a[2] + b[2]) / 2
            shade = col * alpha * (0.45 + 0.55 * clamp((depth - 0.7) / 0.6))
            draw.line([(a[0], a[1]), (b[0], b[1])], fill=tuple(int(v) for v in shade), width=1)
        # a bright satellite on each ring
        sat = pts[int((t * 90 * (2 if i == 0 else 1)) % 90)]
        r = 2.2 + 1.5 * sat[2]
        draw.ellipse([sat[0] - r, sat[1] - r, sat[0] + r, sat[1] + r], fill=tuple(int(v * alpha) for v in ice))
    return layer


def text_layers(mask: Image.Image) -> tuple[np.ndarray, np.ndarray]:
    """Crisp silver text and a cyan glow version, as float arrays (premultiplied)."""
    silver = np.array(hex_to_rgb(SILVER), dtype=np.float32)
    cyan = np.array(hex_to_rgb(CYAN), dtype=np.float32)
    m = np.asarray(mask).astype(np.float32) / 255
    glow = np.asarray(mask.filter(ImageFilter.GaussianBlur(6))).astype(np.float32) / 255
    crisp = m[..., None] * silver
    halo = glow[..., None] * cyan * 0.55
    return crisp, halo


def tagline_layer(progress: float) -> np.ndarray:
    """Tagline typed character by character (progress 0..1)."""
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    if progress <= 0:
        return np.zeros((H, W, 3), np.float32)
    font = load_font(17, mono=True)
    shown = TAGLINE[: int(round(progress * len(TAGLINE)))]
    draw = ImageDraw.Draw(layer)
    width = font.getlength(TAGLINE)
    x = (W - width) / 2
    draw.text((x, 212), shown, fill=hex_to_rgb(ICE), font=font)
    if progress < 1:
        cx = x + font.getlength(shown)
        draw.rectangle([cx + 2, 214, cx + 10, 230], fill=hex_to_rgb(CYAN))
    return np.asarray(layer).astype(np.float32)


def monogram_layer(t: float, alpha: float) -> Image.Image:
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    if alpha <= 0.001:
        return layer
    draw = ImageDraw.Draw(layer)
    cx, cy, s = 80, 92, 26
    cy_col = tuple(int(v * alpha) for v in hex_to_rgb(CYAN))
    vi_col = tuple(int(v * alpha * 0.85) for v in hex_to_rgb(VIOLET))
    # P
    draw.line([(cx - 0.88 * s, cy - 0.75 * s), (cx - 0.88 * s, cy + 0.75 * s)], fill=cy_col, width=2)
    draw.arc([cx - 0.88 * s - 0.36 * s, cy - 0.75 * s, cx - 0.88 * s + 0.36 * s, cy - 0.03 * s], 270, 90, fill=cy_col, width=2)
    # G
    gcx, gcy, gr = cx + 0.30 * s, cy + 0.09 * s, 0.56 * s
    draw.arc([gcx - gr, gcy - gr, gcx + gr, gcy + gr], 35, 325, fill=cy_col, width=2)
    draw.line([(gcx, gcy), (gcx + gr, gcy)], fill=cy_col, width=2)
    # two orbital ellipses rotating with the loop (one turn per loop)
    ang0 = 2 * math.pi * t
    for sign in (-1, 1):
        pts = []
        for k in range(72):
            a = 2 * math.pi * k / 72
            ex, ey = 1.05 * s * math.cos(a), 0.36 * s * math.sin(a)
            rot = sign * math.radians(32) + ang0
            px = cx + ex * math.cos(rot) - ey * math.sin(rot)
            py = cy + ex * math.sin(rot) + ey * math.cos(rot)
            pts.append((px, py))
        draw.line(pts + [pts[0]], fill=vi_col, width=1)
        ex_, ey_ = pts[int((t * 72 * 2) % 72)]
        draw.ellipse([ex_ - 2, ey_ - 2, ex_ + 2, ey_ + 2], fill=cy_col)
    return layer


def render_frame(i: int, ctx: dict) -> Image.Image:
    t = i / FRAMES
    orb, targets, colors, kernel, grid = ctx["orb"], ctx["targets"], ctx["colors"], ctx["kernel"], ctx["grid"]
    crisp, halo = ctx["crisp"], ctx["halo"]
    arc_sign, arc_amp = ctx["arc_sign"], ctx["arc_amp"]

    # timeline
    appear = smoothstep(0.02, 0.14, t) * (1 - smoothstep(0.90, 0.985, t))
    converge = smoothstep(0.36, 0.56, t) * (1 - smoothstep(0.80, 0.92, t))
    rings_alpha = smoothstep(0.14, 0.32, t) * (1 - smoothstep(0.84, 0.95, t)) * (1 - 0.55 * converge)
    scan_x = -80 + (W + 160) * smoothstep(0.54, 0.68, t)
    text_alpha = smoothstep(0.54, 0.66, t) * (1 - smoothstep(0.80, 0.88, t))
    tag_progress = smoothstep(0.62, 0.80, t) * (1 - smoothstep(0.86, 0.90, t))
    mono_alpha = smoothstep(0.16, 0.30, t) * (1 - smoothstep(0.86, 0.95, t))

    pos_orbit = orbit_positions(orb, t)
    s = converge
    direction = targets - pos_orbit
    perp = np.stack([-direction[:, 1], direction[:, 0]], axis=1)
    bulge = (perp * (arc_sign * arc_amp)[:, None]) * (math.sin(math.pi * s))
    pos = pos_orbit + direction * (s * s * (3 - 2 * s)) + bulge * 0.35

    # brightness: brighter when settled, plus the scanning band
    base = 0.55 + 0.45 * s
    band = np.exp(-((pos[:, 0] - scan_x) / 26.0) ** 2) * (1 if 0.54 <= t <= 0.70 else 0)
    alpha = appear * (base + 1.6 * band)
    buf = np.zeros((H, W, 3), np.float32)
    splat(buf, pos, colors, alpha, kernel)
    bloom = np.asarray(Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32)

    frame = grid.copy()
    frame += np.asarray(draw_rings((W, H), t, rings_alpha)).astype(np.float32)
    frame += np.asarray(monogram_layer(t, mono_alpha)).astype(np.float32)
    frame += buf * 0.95 + bloom * 0.38
    if text_alpha > 0:
        # reveal the crisp typography behind the scanning wave
        reveal = np.clip((scan_x - np.arange(W)) / 40.0, 0, 1)[None, :, None] if t < 0.70 else 1.0
        frame += (crisp * 0.9 + halo) * text_alpha * reveal
    if 0.54 <= t <= 0.70:
        xx = np.arange(W)
        glowband = np.exp(-((xx - scan_x) / 14.0) ** 2)[None, :, None] * np.array(hex_to_rgb(CYAN), np.float32) * 0.5
        frame += glowband * np.ones((H, 1, 1), np.float32) * (1 - np.abs(np.linspace(-1, 1, H))[:, None, None] ** 4)
    frame += tagline_layer(tag_progress)
    return Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8))


def build_context() -> dict:
    rnd = np.random.default_rng(SEED)
    mask, _ = text_mask("PRINCE GOYAL", 96, letter_spacing=10)
    targets = sample_targets(mask, PARTICLES, rnd)
    orb = make_orbits(PARTICLES, rnd)
    palette = np.array([hex_to_rgb(SILVER), hex_to_rgb(ICE), hex_to_rgb(CYAN), hex_to_rgb(VIOLET)], np.float32)
    choice = rnd.choice(4, PARTICLES, p=[0.42, 0.33, 0.17, 0.08])
    colors = palette[choice]
    crisp, halo = text_layers(mask)
    return {
        "orb": orb, "targets": targets, "colors": colors, "kernel": gaussian_kernel(2, 1.0), "grid": grid_layer(),
        "crisp": crisp, "halo": halo,
        "arc_sign": rnd.choice([-1.0, 1.0], PARTICLES), "arc_amp": rnd.uniform(0.15, 0.6, PARTICLES),
    }


def static_svg(path: Path) -> None:
    """Vector fallback of the settled state (crisp text, orbital rings, grid)."""
    svg = Svg(W, H, "Prince Goyal - header", "PRINCE GOYAL. " + TAGLINE)
    grid = []
    for x in range(0, W + 1, 25):
        grid.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{CYAN}" stroke-width="1" opacity="{".12" if x % 100 == 0 else ".05"}"/>')
    for y in range(0, H + 1, 25):
        grid.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{CYAN}" stroke-width="1" opacity="{".12" if y % 100 == 0 else ".05"}"/>')
    svg.add("".join(grid))
    svg.add(f'<g opacity=".55" transform="translate({W/2},{H/2-6})">'
            f'<ellipse rx="128" ry="44" fill="none" stroke="{VIOLET}" stroke-width="1" transform="rotate(-20)"/>'
            f'<ellipse rx="104" ry="52" fill="none" stroke="{ICE}" stroke-width="1" transform="rotate(35)"/>'
            f'<ellipse rx="150" ry="36" fill="none" stroke="{VIOLET}" stroke-width="1" transform="rotate(70)"/></g>')
    svg.add(pg_monogram(80, 92, 26, spin=False))
    svg.add(text(W / 2, 156, "PRINCE GOYAL", size=76, fill=SILVER, family=FONT_DISPLAY, anchor="middle", weight="600", letter_spacing=10))
    svg.add(text(W / 2, 226, TAGLINE, size=17, fill=ICE, anchor="middle", letter_spacing=0.5))
    svg.add(text(8, 16, "OBSERVATORY // COORDINATE FRAME", size=11, fill=MUTED, opacity=0.8))
    svg.add(text(W - 8, 16, "SEED 770445", size=11, fill=MUTED, anchor="end", opacity=0.8))
    svg.save(path)


def main() -> None:
    global FRAMES
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=int, default=FRAMES)
    parser.add_argument("--colors", type=int, default=48)
    parser.add_argument("--width", type=int, default=960, help="output width (frames are rendered at 1100 px and downsampled)")
    parser.add_argument("--frame-ms", type=int, default=75)
    parser.add_argument("--preview", action="store_true", help="only write the static frame")
    args = parser.parse_args()
    FRAMES = args.frames
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ctx = build_context()

    settled = render_frame(int(0.80 * FRAMES), ctx)
    settled.save(OUT_DIR / "header_static.png", optimize=True)
    static_svg(OUT_DIR / "header_static.svg")
    print("wrote header_static.png / header_static.svg")
    if args.preview:
        return

    out_size = (args.width, round(H * args.width / W))
    frames = [render_frame(i, ctx).resize(out_size, Image.Resampling.LANCZOS) for i in range(FRAMES)]
    # start the loop on the settled name so the GIF's poster frame (reduced-motion, previews) shows "PRINCE GOYAL"
    start = int(0.80 * FRAMES)
    frames = frames[start:] + frames[:start]
    # one shared palette for every frame -> smaller file and no flicker between frames
    palette_source = Image.fromarray(np.concatenate([np.asarray(frames[0]), np.asarray(frames[int(0.5 * FRAMES)])], axis=0))
    palette_img = palette_source.quantize(colors=args.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized = [f.quantize(palette=palette_img, dither=Image.Dither.NONE) for f in frames]
    out = OUT_DIR / "header.gif"
    quantized[0].save(out, save_all=True, append_images=quantized[1:], duration=args.frame_ms, loop=0, optimize=True, disposal=1)
    print(f"wrote {out} ({out.stat().st_size/1024:.0f} KB, {FRAMES} frames, {FRAMES*args.frame_ms/1000:.1f}s loop, {out_size[0]}x{out_size[1]})")


if __name__ == "__main__":
    main()
