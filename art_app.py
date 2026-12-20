"""Generates the thematic artwork of the web edition (original, procedural).
hero.jpg  night-indigo field: a cloud of students rising to the boundary at 90, a lightning stroke at the boundary, wave scales below
wave.png  faint wave-scale tile for the page background
fret.png  faint lightning-fret tile for the sidebar
seal.png  vermilion seal with the character of thunder"""
import math, random
import cairocffi as cairo
from PIL import Image

TETSU = (0x17 / 255, 0x18 / 255, 0x4B / 255)
AI = (0x16 / 255, 0x5E / 255, 0x83 / 255)
GOLD = (0xC3 / 255, 0x91 / 255, 0x43 / 255)
BEN = (0x8F / 255, 0x2E / 255, 0x14 / 255)
SHU = (0xB8 / 255, 0x3A / 255, 0x2A / 255)
KIN = (0xFB / 255, 0xFA / 255, 0xF5 / 255)
random.seed(19)


def seigaiha(ctx, x0, y0, w, h, r, color, alpha, lw=1.0):
    ctx.set_line_width(lw)
    rows = int(h / (r / 2)) + 3
    cols = int(w / (2 * r)) + 3
    for j in range(rows):
        cy = y0 + j * r / 2
        off = r if j % 2 else 0
        for i in range(-1, cols):
            cx = x0 + i * 2 * r + off
            for k in range(4, 0, -1):
                ctx.arc(cx, cy, r * k / 4, math.pi, 2 * math.pi)
                ctx.set_source_rgba(*color, alpha * (0.55 + 0.45 * (k % 2)))
                ctx.stroke()


def bolt(ctx, pts, width, color, alpha):
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.set_source_rgba(*color, alpha)
    ctx.set_line_width(width)
    ctx.stroke()


def hero(W=1800, H=440):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W, H)
    g.add_color_stop_rgb(0, 0.055, 0.06, 0.2)
    g.add_color_stop_rgb(0.55, *TETSU)
    g.add_color_stop_rgb(1, 0.09, 0.2, 0.33)
    c.set_source(g); c.paint()
    # wave scales in the lower band
    c.save(); c.rectangle(0, H * 0.72, W, H * 0.28); c.clip()
    seigaiha(c, 0, H * 0.72, W, H * 0.3, 34, (0.55, 0.7, 0.85), 0.16, 1.2)
    c.restore()
    # boundary line at "90"
    by = H * 0.34
    c.set_source_rgba(*GOLD, 0.9); c.set_line_width(2); c.move_to(W * 0.36, by); c.line_to(W, by); c.stroke()
    c.set_source_rgba(*GOLD, 0.25); c.set_line_width(9); c.move_to(W * 0.36, by); c.line_to(W, by); c.stroke()
    # students: stable level on x, recorded rating on y, compressed towards the boundary on the right
    for _ in range(3400):
        t = random.gauss(0, 1)
        x = W * 0.62 + W * 0.13 * t + random.gauss(0, W * 0.05)
        comp = max(0.0, min(1.0, (x - W * 0.35) / (W * 0.6)))
        y = by + H * 0.36 * (0.55 - 0.5 * t) * (1 - 0.65 * comp) + random.gauss(0, H * 0.045)
        if not (8 < x < W - 8 and 8 < y < H * 0.76):
            continue
        fade = max(0.0, min(1.0, (x - W * 0.28) / (W * 0.22)))
        if fade <= 0:
            continue
        above = y < by
        r = random.uniform(1.2, 2.6)
        if above and random.random() < 0.5:
            c.set_source_rgba(0.88, 0.48, 0.34, 0.9 * fade); c.arc(x, y, r + 0.8, 0, 2 * math.pi); c.set_line_width(1.1); c.stroke()
        else:
            col = (0.62, 0.8, 0.92) if not above else (0.98, 0.78, 0.48)
            c.set_source_rgba(*col, random.uniform(0.3, 0.85) * fade); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    # lightning stroke descending onto the boundary
    x0 = W * 0.80
    pts = [(x0 + 40, -10), (x0 - 10, H * 0.12), (x0 + 22, H * 0.15), (x0 - 28, by)]
    for wdt, a in ((22, 0.06), (12, 0.12), (6, 0.3), (2.4, 0.95)):
        bolt(c, pts, wdt, (1.0, 0.9, 0.65), a)
    br = [(x0 + 4, H * 0.135), (x0 + 48, H * 0.2), (x0 + 36, H * 0.27)]
    for wdt, a in ((8, 0.1), (1.6, 0.8)):
        bolt(c, br, wdt, (1.0, 0.9, 0.65), a)
    glow = cairo.RadialGradient(x0 - 28, by, 0, x0 - 28, by, 90)
    glow.add_color_stop_rgba(0, 1, 0.9, 0.65, 0.55); glow.add_color_stop_rgba(1, 1, 0.9, 0.65, 0)
    c.set_source(glow); c.arc(x0 - 28, by, 90, 0, 2 * math.pi); c.fill()
    # left veil for text legibility
    v = cairo.LinearGradient(0, 0, W * 0.62, 0)
    v.add_color_stop_rgba(0, 0.05, 0.055, 0.18, 0.92); v.add_color_stop_rgba(0.7, 0.05, 0.055, 0.18, 0.55); v.add_color_stop_rgba(1, 0.05, 0.055, 0.18, 0)
    c.set_source(v); c.rectangle(0, 0, W * 0.62, H); c.fill()
    # gold hairline at the bottom
    c.set_source_rgba(*GOLD, 1); c.rectangle(0, H - 4, W, 4); c.fill()
    s.write_to_png("/tmp/hero.png")
    Image.open("/tmp/hero.png").convert("RGB").save("assets/hero.jpg", quality=84, optimize=False)


def wave_tile(r=26):
    W, H = 4 * r, 2 * r
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.save(); c.rectangle(0, 0, W, H); c.clip()
    seigaiha(c, -2 * r, 0, W + 4 * r, H + 2 * r, r, AI, 0.07, 1.0)
    c.restore()
    s.write_to_png("assets/wave.png")


def fret_tile(u=10):
    W = H = 8 * u
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_rgba(0.9, 0.82, 0.62, 0.08); c.set_line_width(2)
    # one meander of the lightning fret per tile
    pts = [(0, 6), (6, 6), (6, 1), (1, 1), (1, 4), (4, 4), (4, 3)]
    for ox, oy, sgn in ((0, 0, 1), (4, 4, 1)):
        c.move_to((pts[0][0] * 0.5 + ox) * u, (pts[0][1] * 0.5 + oy) * u)
        for x, y in pts[1:]:
            c.line_to((x * 0.5 + ox) * u, (y * 0.5 + oy) * u)
        c.stroke()
    s.write_to_png("assets/fret.png")


def seal(S=160):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(s)
    c.set_source_rgba(*SHU, 1)
    m = 8
    c.rectangle(m, m, S - 2 * m, S - 2 * m); c.fill()
    c.set_source_rgba(1, 1, 1, 0.95); c.set_line_width(4)
    c.rectangle(m + 9, m + 9, S - 2 * m - 18, S - 2 * m - 18); c.stroke()
    c.select_font_face("Noto Serif CJK JP", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(S * 0.56)
    xb, yb, w, h, _, _ = c.text_extents("雷")
    c.move_to(S / 2 - w / 2 - xb, S / 2 - h / 2 - yb)
    c.set_source_rgba(1, 1, 1, 1); c.show_text("雷")
    s.write_to_png("assets/seal.png")


if __name__ == "__main__":
    import os
    os.makedirs("assets", exist_ok=True)
    hero(); wave_tile(); fret_tile(); seal()
    print("ok")
