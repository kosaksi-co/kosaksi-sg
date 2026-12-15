"""Draws kosaksi.co's built-in poster collection (original artwork, no text).

Run:  pip install cairocffi && python tools/make_posters.py
Writes assets/posters/<id>.png (600x900) and assets/posters/catalog.json.
Discord crops posters to a square, so every design keeps its main subject in the middle square (y 150-750).
"""
import json
import math
import os
import random

import cairocffi as cairo

W, H = 600, 900
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "posters")


def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def vgrad(ctx, stops, y0=0, y1=H):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for off, col in stops:
        g.add_color_stop_rgba(off, *hexc(col) if isinstance(col, str) else col)
    ctx.set_source(g)
    ctx.paint()


def glow(ctx, x, y, r, col, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *hexc(col, a))
    g.add_color_stop_rgba(1, *hexc(col, 0))
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def stars(ctx, n, rnd, y_max=H, col="#ffffff"):
    for _ in range(n):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, y_max), rnd.choice([0.6, 0.8, 1.0, 1.4, 2.0])
        ctx.set_source_rgba(*hexc(col, rnd.uniform(0.35, 1)))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def grain(ctx, rnd, n=9000, a=0.045):
    for _ in range(n):
        v = rnd.random()
        ctx.set_source_rgba(v, v, v, a)
        ctx.rectangle(rnd.uniform(0, W), rnd.uniform(0, H), 1, 1)
        ctx.fill()


def vignette(ctx, a=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.set_source(g)
    ctx.paint()


def ridge(ctx, rnd, base, amp, step, col, rough=0.5):
    ctx.move_to(0, H)
    x, y = 0, base
    ctx.line_to(0, y)
    while x < W + step:
        x += step
        y = base - amp * (0.5 + 0.5 * math.sin(x / 70 + rnd.random())) - rnd.uniform(0, amp * rough)
        ctx.line_to(x, y)
    ctx.line_to(W, H)
    ctx.close_path()
    ctx.set_source_rgba(*hexc(col) if isinstance(col, str) else col)
    ctx.fill()


# ----------------------------------------------------------------- designs
def synthwave(ctx, rnd):
    vgrad(ctx, [(0, "#12002b"), (0.45, "#5b0f6b"), (0.62, "#ff4fa3"), (0.63, "#140022"), (1, "#05000d")])
    stars(ctx, 120, rnd, 420)
    cx, cy, r = W / 2, 430, 165
    glow(ctx, cx, cy, 300, "#ff4fa3", 0.45)
    g = cairo.LinearGradient(0, cy - r, 0, cy + r)
    g.add_color_stop_rgb(0, *hexc("#ffe259")[:3])
    g.add_color_stop_rgb(1, *hexc("#ff3c8e")[:3])
    ctx.save()
    ctx.arc(cx, cy, r, math.pi, 2 * math.pi)
    ctx.clip()
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    ctx.set_source_rgb(*hexc("#140022")[:3])
    for i in range(6):
        y = cy - 70 + i * 14
        ctx.rectangle(0, y, W, 3 + i * 1.6)
        ctx.fill()
    ridge(ctx, rnd, 560, 55, 30, "#2a0a45", 0.3)
    ctx.set_source_rgba(*hexc("#ff4fa3", 0.85))
    ctx.set_line_width(1.6)
    for i in range(-14, 15):
        ctx.move_to(W / 2 + i * 12, 565)
        ctx.line_to(W / 2 + i * 120, H)
    ctx.stroke()
    y, d = 570, 6
    while y < H:
        ctx.move_to(0, y)
        ctx.line_to(W, y)
        y += d
        d *= 1.28
    ctx.stroke()
    vignette(ctx, 0.5)


def neon_city(ctx, rnd):
    vgrad(ctx, [(0, "#020617"), (0.6, "#1e1b4b"), (1, "#0b0420")])
    stars(ctx, 60, rnd, 380)
    glow(ctx, 430, 300, 220, "#22d3ee", 0.25)
    ctx.set_source_rgba(*hexc("#e0f2fe", 0.95))
    ctx.arc(430, 300, 52, 0, 2 * math.pi)
    ctx.fill()
    for layer, (col, top, lit) in enumerate([("#1e1b4b", 330, 0.25), ("#120f33", 400, 0.5), ("#07051a", 480, 0.8)]):
        x = -20
        while x < W:
            w = rnd.randint(44, 90)
            h = rnd.randint(top, top + 260) if layer < 2 else rnd.randint(top, top + 180)
            y = H - (H - h)
            ctx.set_source_rgba(*hexc(col))
            ctx.rectangle(x, y, w, H - y)
            ctx.fill()
            for wy in range(int(y) + 12, H - 140, 16):
                for wx in range(x + 8, x + w - 8, 12):
                    if rnd.random() < lit * 0.45:
                        ctx.set_source_rgba(*hexc(rnd.choice(["#fde68a", "#22d3ee", "#f472b6"]), rnd.uniform(0.5, 0.95)))
                        ctx.rectangle(wx, wy, 5, 7)
                        ctx.fill()
            x += w + rnd.randint(2, 10)
    for col, y in (("#f472b6", 760), ("#22d3ee", 778)):
        glow(ctx, W / 2, y, 420, col, 0.18)
        ctx.set_source_rgba(*hexc(col, 0.9))
        ctx.rectangle(0, y, W, 3)
        ctx.fill()
    vgrad(ctx, [(0, (0, 0, 0, 0)), (0.86, (0, 0, 0, 0)), (1, (0.02, 0.01, 0.08, 0.95))])
    vignette(ctx, 0.45)


def nebula(ctx, rnd):
    vgrad(ctx, [(0, "#02010a"), (1, "#0a0320")])
    for col, x, y, r in (("#7c3aed", 180, 300, 330), ("#ec4899", 430, 560, 300), ("#06b6d4", 330, 420, 240), ("#f59e0b", 120, 700, 200)):
        glow(ctx, x, y, r, col, 0.42)
    stars(ctx, 380, rnd)
    cx, cy = W / 2, 450
    glow(ctx, cx, cy, 170, "#a78bfa", 0.5)
    g = cairo.RadialGradient(cx - 40, cy - 40, 10, cx, cy, 110)
    g.add_color_stop_rgb(0, *hexc("#fde68a")[:3])
    g.add_color_stop_rgb(0.5, *hexc("#f472b6")[:3])
    g.add_color_stop_rgb(1, *hexc("#4c1d95")[:3])
    ctx.set_source(g)
    ctx.arc(cx, cy, 110, 0, 2 * math.pi)
    ctx.fill()
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(-0.35)
    ctx.scale(1, 0.24)
    for rr, a in ((205, 0.55), (180, 0.8), (160, 0.4)):
        ctx.set_source_rgba(*hexc("#fbcfe8", a))
        ctx.set_line_width(9)
        ctx.arc(0, 0, rr, 0.05 * math.pi, 0.95 * math.pi)
        ctx.stroke()
    ctx.restore()
    grain(ctx, rnd, 6000, 0.03)


def pixel_arcade(ctx, rnd):
    vgrad(ctx, [(0, "#0f0326"), (1, "#05010f")])
    for _ in range(90):
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.2, 0.8))
        s = rnd.choice([2, 3, 4])
        ctx.rectangle(rnd.randrange(0, W, 4), rnd.randrange(0, H, 4), s, s)
        ctx.fill()
    # an original pixel slime: body (B), highlight (H), eyes (E), mouth (M)
    sprite = ["....BBBBB....",
              "..BBHHBBBBB..",
              ".BBHBBBBBBBB.",
              ".BBBBBBBBBBB.",
              "BBBEEBBBEEBBB",
              "BBBEEBBBEEBBB",
              "BBBBBBBBBBBBB",
              "BBBBBMMMBBBBB",
              ".BBBBBBBBBBB.",
              "..BB.BB.BB..."]
    px = 34
    ox, oy = (W - len(sprite[0]) * px) / 2, 470 - len(sprite) * px / 2
    glow(ctx, W / 2, 470, 300, "#a855f7", 0.35)
    colors = {"B": "#c084fc", "H": "#f5d0fe", "E": "#1e1033", "M": "#f472b6"}
    for r, row in enumerate(sprite):
        for c, ch in enumerate(row):
            if ch in colors:
                ctx.set_source_rgb(*hexc(colors[ch])[:3])
                ctx.rectangle(ox + c * px, oy + r * px, px - 2, px - 2)
                ctx.fill()
    # pixel coins and ground
    for k in range(5):
        x, y = 90 + k * 105, 230 + (k % 2) * 30
        ctx.set_source_rgb(*hexc("#facc15")[:3])
        ctx.rectangle(x, y, 24, 32)
        ctx.rectangle(x - 6, y + 6, 36, 20)
        ctx.fill()
        ctx.set_source_rgb(*hexc("#fef08a")[:3])
        ctx.rectangle(x + 6, y + 6, 6, 20)
        ctx.fill()
    for c in range(0, W, 30):
        ctx.set_source_rgb(*hexc("#16a34a" if (c // 30) % 2 else "#22c55e")[:3])
        ctx.rectangle(c, 700, 30, 18)
        ctx.fill()
        ctx.set_source_rgb(*hexc("#78350f" if (c // 30) % 2 else "#92400e")[:3])
        ctx.rectangle(c, 718, 30, 200)
        ctx.fill()
    for y in range(0, H, 4):
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.rectangle(0, y, W, 1.5)
        ctx.fill()
    vignette(ctx, 0.6)


def dark_fantasy(ctx, rnd):
    vgrad(ctx, [(0, "#0b1026"), (0.55, "#3b2a5a"), (0.75, "#a35d6a"), (1, "#1a1020")])
    stars(ctx, 140, rnd, 500)
    glow(ctx, W / 2, 380, 260, "#fde2b8", 0.35)
    ctx.set_source_rgb(*hexc("#fdf2d6")[:3])
    ctx.arc(W / 2, 380, 120, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*hexc("#e8d9b5", 0.5))
    for x, y, r in ((265, 350, 18), (330, 410, 24), (300, 440, 10)):
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
    ridge(ctx, rnd, 640, 60, 40, "#1d1330", 0.3)
    ctx.set_source_rgb(*hexc("#0d0816")[:3])
    base = 700
    ctx.rectangle(150, base - 120, 300, 300)
    for tx, tw, th in ((150, 54, 230), (275, 50, 300), (396, 54, 230), (210, 36, 170), (354, 36, 170)):
        ctx.rectangle(tx, base - th, tw, th + 200)
        ctx.move_to(tx - 8, base - th)
        ctx.line_to(tx + tw / 2, base - th - 70)
        ctx.line_to(tx + tw + 8, base - th)
        ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc("#fcd34d", 0.9))
    for wx, wy in ((292, 470), (292, 520), (170, 560), (414, 560)):
        ctx.rectangle(wx, wy, 9, 16)
    ctx.fill()
    ridge(ctx, rnd, 790, 40, 26, "#07040d", 0.6)
    vgrad(ctx, [(0, (0, 0, 0, 0)), (0.7, (0.6, 0.5, 0.7, 0)), (0.9, (0.6, 0.5, 0.7, 0.18)), (1, (0, 0, 0, 0.4))])


def horror(ctx, rnd):
    vgrad(ctx, [(0, "#0a0000"), (0.5, "#3b0507"), (1, "#050000")])
    glow(ctx, W / 2, 400, 300, "#ef4444", 0.4)
    ctx.set_source_rgb(*hexc("#b91c1c")[:3])
    ctx.arc(W / 2, 400, 135, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*hexc("#7f1d1d", 0.7))
    for x, y, r in ((260, 370, 22), (345, 430, 30), (300, 470, 12)):
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()

    def branch(x, y, ang, length, width, depth):
        if depth == 0 or length < 6:
            return
        x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
        ctx.set_line_width(width)
        ctx.move_to(x, y)
        ctx.line_to(x2, y2)
        ctx.stroke()
        for d in (-1, 1):
            branch(x2, y2, ang + d * rnd.uniform(0.25, 0.6), length * rnd.uniform(0.62, 0.78), width * 0.68, depth - 1)
    ctx.set_source_rgb(0.02, 0, 0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    branch(90, H, -math.pi / 2 + 0.08, 210, 22, 9)
    branch(520, H, -math.pi / 2 - 0.1, 240, 24, 9)
    ridge(ctx, rnd, 820, 25, 20, "#020000", 0.8)
    for y in (640, 700, 760):
        g = cairo.LinearGradient(0, y - 60, 0, y + 60)
        g.add_color_stop_rgba(0, 0.6, 0.6, 0.65, 0)
        g.add_color_stop_rgba(0.5, 0.6, 0.6, 0.65, 0.12)
        g.add_color_stop_rgba(1, 0.6, 0.6, 0.65, 0)
        ctx.set_source(g)
        ctx.rectangle(0, y - 60, W, 120)
        ctx.fill()
    grain(ctx, rnd, 12000, 0.06)
    vignette(ctx, 0.75)


def racing(ctx, rnd):
    vgrad(ctx, [(0, "#0a0a0a"), (1, "#1c1917")])
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.rotate(-0.42)
    for _ in range(70):
        y, x = rnd.uniform(-700, 700), rnd.uniform(-700, 400)
        ln = rnd.uniform(80, 420)
        g = cairo.LinearGradient(x, 0, x + ln, 0)
        col = rnd.choice(["#f97316", "#facc15", "#ffffff", "#ef4444"])
        g.add_color_stop_rgba(0, *hexc(col, 0))
        g.add_color_stop_rgba(1, *hexc(col, rnd.uniform(0.3, 0.9)))
        ctx.set_source(g)
        ctx.rectangle(x, y, ln, rnd.uniform(1.5, 5))
        ctx.fill()
    ctx.restore()
    glow(ctx, W / 2, 450, 260, "#f97316", 0.35)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    for i, col in enumerate(["#facc15", "#f97316", "#ef4444"]):
        x = 150 + i * 110
        ctx.set_source_rgb(*hexc(col)[:3])
        ctx.move_to(x, 330)
        ctx.line_to(x + 90, 450)
        ctx.line_to(x, 570)
        ctx.line_to(x + 50, 570)
        ctx.line_to(x + 140, 450)
        ctx.line_to(x + 50, 330)
        ctx.close_path()
        ctx.fill()
    s = 30
    for r in range(3):
        for c in range(W // s + 1):
            if (r + c) % 2 == 0:
                ctx.set_source_rgb(0.95, 0.95, 0.95)
                ctx.rectangle(c * s, 760 + r * s, s, s)
                ctx.fill()
    vignette(ctx, 0.5)


def tactical(ctx, rnd):
    vgrad(ctx, [(0, "#04130f"), (1, "#020807")])
    ctx.set_source_rgba(*hexc("#10b981", 0.12))
    ctx.set_line_width(1)
    r, hh = 22, 22 * math.sqrt(3)
    for row in range(int(H / hh) + 2):
        for col in range(int(W / (r * 3)) + 2):
            cx = col * r * 3 + (row % 2) * r * 1.5
            cy = row * hh / 2
            for k in range(7):
                a = math.pi / 3 * k
                (ctx.move_to if k == 0 else ctx.line_to)(cx + r * math.cos(a), cy + r * math.sin(a))
            ctx.stroke()
    cx, cy = W / 2, 450
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, 240)
    g.add_color_stop_rgba(0, 0.06, 0.73, 0.5, 0.25)
    g.add_color_stop_rgba(1, 0.06, 0.73, 0.5, 0)
    ctx.set_source(g)
    ctx.move_to(cx, cy)
    ctx.arc(cx, cy, 240, -1.2, -0.3)
    ctx.close_path()
    ctx.fill()
    ctx.set_source_rgba(*hexc("#34d399", 0.9))
    for rr, w in ((210, 2), (150, 1.5), (90, 2.5)):
        ctx.set_line_width(w)
        ctx.arc(cx, cy, rr, 0, 2 * math.pi)
        ctx.stroke()
    ctx.set_line_width(3)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ctx.move_to(cx + dx * 30, cy + dy * 30)
        ctx.line_to(cx + dx * 250, cy + dy * 250)
    ctx.stroke()
    ctx.set_source_rgb(*hexc("#f43f5e")[:3])
    ctx.arc(cx, cy, 7, 0, 2 * math.pi)
    ctx.fill()
    for _ in range(6):
        a, d = rnd.uniform(0, 2 * math.pi), rnd.uniform(60, 200)
        ctx.set_source_rgba(*hexc("#fbbf24", 0.9))
        ctx.arc(cx + math.cos(a) * d, cy + math.sin(a) * d, 4, 0, 2 * math.pi)
        ctx.fill()
    vignette(ctx, 0.6)


def stadium(ctx, rnd):
    vgrad(ctx, [(0, "#020617"), (0.5, "#0f172a"), (0.62, "#14532d"), (1, "#052e16")])
    for x in (60, 540):
        ctx.save()
        g = cairo.LinearGradient(x, 0, W / 2, 700)
        g.add_color_stop_rgba(0, 1, 1, 0.9, 0.35)
        g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
        ctx.set_source(g)
        ctx.move_to(x - 20, 80)
        ctx.line_to(x + 20, 80)
        ctx.line_to(W / 2 + 240 * (1 if x < 300 else -1) * -0.2 + 200, 760)
        ctx.line_to(W / 2 - 200, 760)
        ctx.close_path()
        ctx.fill()
        ctx.restore()
        glow(ctx, x, 80, 70, "#fffbe6", 0.9)
    for i in range(10):
        ctx.set_source_rgba(1, 1, 1, 0.04 if i % 2 else 0)
        ctx.rectangle(0, 560 + i * 34, W, 34)
        ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.8)
    ctx.set_line_width(3)
    ctx.save()
    ctx.translate(W / 2, 700)
    ctx.scale(1, 0.32)
    ctx.arc(0, 0, 170, 0, 2 * math.pi)
    ctx.restore()
    ctx.stroke()
    ctx.move_to(0, 700)
    ctx.line_to(W, 700)
    ctx.stroke()
    cx, cy, r = W / 2, 450, 95
    glow(ctx, cx, cy + 150, 140, "#000000", 0.5)
    ctx.set_source_rgb(0.97, 0.97, 0.97)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(0.08, 0.08, 0.1)
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        px, py = cx + math.cos(a) * 62, cy + math.sin(a) * 62
        for j in range(5):
            b = a + j * 2 * math.pi / 5
            (ctx.move_to if j == 0 else ctx.line_to)(px + math.cos(b) * 22, py + math.sin(b) * 22)
        ctx.close_path()
        ctx.fill()
    for j in range(5):
        b = -math.pi / 2 + j * 2 * math.pi / 5
        (ctx.move_to if j == 0 else ctx.line_to)(cx + math.cos(b) * 28, cy + math.sin(b) * 28)
    ctx.close_path()
    ctx.fill()
    vignette(ctx, 0.45)


def cozy(ctx, rnd):
    vgrad(ctx, [(0, "#fbcfe8"), (0.5, "#fde68a"), (1, "#a7f3d0")])
    glow(ctx, W / 2, 360, 230, "#fff7ed", 0.9)
    ctx.set_source_rgb(*hexc("#fffbeb")[:3])
    ctx.arc(W / 2, 360, 95, 0, 2 * math.pi)
    ctx.fill()
    for cx, cy, s in ((140, 220, 1.0), (470, 170, 0.8), (430, 470, 1.15), (150, 500, 0.9)):
        ctx.set_source_rgba(1, 1, 1, 0.92)
        for dx, dy, r in ((-40, 0, 34), (0, -18, 44), (42, 0, 32), (0, 10, 36)):
            ctx.arc(cx + dx * s, cy + dy * s, r * s, 0, 2 * math.pi)
            ctx.fill()
    for base, col in ((660, "#6ee7b7"), (720, "#34d399"), (790, "#10b981")):
        ctx.move_to(0, H)
        ctx.line_to(0, base)
        ctx.curve_to(W * 0.3, base - 90, W * 0.6, base + 40, W, base - 40)
        ctx.line_to(W, H)
        ctx.close_path()
        ctx.set_source_rgb(*hexc(col)[:3])
        ctx.fill()
    for _ in range(26):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(720, 880)
        ctx.set_source_rgb(*hexc(rnd.choice(["#fda4af", "#fde047", "#ffffff", "#c4b5fd"]))[:3])
        for k in range(5):
            a = k * 2 * math.pi / 5
            ctx.arc(x + math.cos(a) * 5, y + math.sin(a) * 5, 4, 0, 2 * math.pi)
            ctx.fill()
        ctx.set_source_rgb(*hexc("#f59e0b")[:3])
        ctx.arc(x, y, 3, 0, 2 * math.pi)
        ctx.fill()


def cyber(ctx, rnd):
    vgrad(ctx, [(0, "#000308"), (1, "#020b14")])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for _ in range(60):
        x, y = rnd.randrange(0, W, 20), rnd.randrange(0, H, 20)
        col = rnd.choice(["#22d3ee", "#22d3ee", "#a78bfa", "#34d399"])
        ctx.set_source_rgba(*hexc(col, rnd.uniform(0.25, 0.7)))
        ctx.set_line_width(2)
        ctx.move_to(x, y)
        for _ in range(rnd.randint(2, 5)):
            if rnd.random() < 0.5:
                x += rnd.choice([-1, 1]) * rnd.randrange(20, 120, 20)
            else:
                y += rnd.choice([-1, 1]) * rnd.randrange(20, 120, 20)
            ctx.line_to(x, y)
        ctx.stroke()
        ctx.arc(x, y, 3.5, 0, 2 * math.pi)
        ctx.fill()
    cx, cy = W / 2, 450
    glow(ctx, cx, cy, 260, "#22d3ee", 0.4)
    for r, a, w in ((150, 0.95, 5), (118, 0.5, 2), (86, 0.9, 3)):
        ctx.set_source_rgba(*hexc("#67e8f9", a))
        ctx.set_line_width(w)
        for k in range(7):
            ang = math.pi / 6 + k * math.pi / 3
            (ctx.move_to if k == 0 else ctx.line_to)(cx + r * math.cos(ang), cy + r * math.sin(ang))
        ctx.stroke()
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, 60)
    g.add_color_stop_rgb(0, 1, 1, 1)
    g.add_color_stop_rgb(1, *hexc("#06b6d4")[:3])
    ctx.set_source(g)
    ctx.arc(cx, cy, 42, 0, 2 * math.pi)
    ctx.fill()
    vignette(ctx, 0.6)


def ocean(ctx, rnd):
    vgrad(ctx, [(0, "#0c1445"), (0.42, "#f97316"), (0.5, "#fdba74"), (0.52, "#0e7490"), (1, "#042f4b")])
    glow(ctx, W / 2, 440, 220, "#fed7aa", 0.7)
    ctx.save()
    ctx.rectangle(0, 0, W, 466)
    ctx.clip()
    ctx.set_source_rgb(*hexc("#fff7ed")[:3])
    ctx.arc(W / 2, 466, 110, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()
    for i in range(16):
        y = 480 + i * 12 + i * i * 1.3
        w = 160 - i * 6
        ctx.set_source_rgba(*hexc("#fde68a", max(0.08, 0.7 - i * 0.04)))
        ctx.rectangle(W / 2 - w / 2 + rnd.uniform(-10, 10), y, w, 3)
        ctx.fill()
    for k, col in enumerate(["#0e7490", "#155e75", "#164e63", "#0c4a6e"]):
        base = 600 + k * 75
        ctx.move_to(0, H)
        x = 0
        ctx.line_to(0, base)
        while x <= W:
            ctx.line_to(x, base + 14 * math.sin(x / 38 + k * 1.7))
            x += 6
        ctx.line_to(W, H)
        ctx.close_path()
        ctx.set_source_rgba(*hexc(col, 0.92))
        ctx.fill()
    stars(ctx, 40, rnd, 220)


def mountains(ctx, rnd):
    vgrad(ctx, [(0, "#1e3a8a"), (0.45, "#f472b6"), (0.6, "#fdba74"), (1, "#7c2d12")])
    glow(ctx, W / 2, 460, 200, "#fff7ed", 0.85)
    ctx.set_source_rgb(*hexc("#fffbeb")[:3])
    ctx.arc(W / 2, 470, 70, 0, 2 * math.pi)
    ctx.fill()
    for base, amp, col in ((520, 160, "#9d4e7a"), (600, 150, "#6b2c5c"), (690, 130, "#43184a"), (790, 100, "#240b2e")):
        ctx.move_to(0, H)
        ctx.line_to(0, base)
        x = 0
        while x <= W:
            peak = base - amp * abs(math.sin(x / 95 + base)) - rnd.uniform(0, 16)
            ctx.line_to(x, peak)
            x += rnd.randint(30, 60)
        ctx.line_to(W, base)
        ctx.line_to(W, H)
        ctx.close_path()
        ctx.set_source_rgb(*hexc(col)[:3])
        ctx.fill()
    for _ in range(4):
        x, y = rnd.uniform(80, 520), rnd.uniform(240, 360)
        ctx.set_source_rgba(0.1, 0.05, 0.12, 0.8)
        ctx.set_line_width(2.4)
        ctx.move_to(x - 12, y)
        ctx.curve_to(x - 6, y - 7, x - 2, y - 7, x, y)
        ctx.curve_to(x + 2, y - 7, x + 6, y - 7, x + 12, y)
        ctx.stroke()


def controller(ctx, rnd):
    vgrad(ctx, [(0, "#ff4fa3"), (1, "#ffb347")])
    ctx.save()
    ctx.translate(W / 2, H / 2)
    ctx.rotate(-0.5)
    for i in range(-20, 21):
        ctx.set_source_rgba(1, 1, 1, 0.06)
        ctx.rectangle(i * 36, -900, 14, 1800)
        ctx.fill()
    ctx.restore()
    cx, cy = W / 2, 450
    glow(ctx, cx, cy + 40, 260, "#7c2d12", 0.35)
    ink = hexc("#1b0b16")
    ctx.set_source_rgba(*ink)
    bw, bh = 380, 170
    x0, y0 = cx - bw / 2, cy - bh / 2
    rr = bh / 2
    ctx.new_path()
    ctx.arc(x0 + rr, y0 + rr, rr, math.pi / 2, 3 * math.pi / 2)
    ctx.arc(x0 + bw - rr, y0 + rr, rr, -math.pi / 2, math.pi / 2)
    ctx.close_path()
    ctx.fill()
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(cx + sx * 120, cy + 60)
        ctx.rotate(sx * -0.35)
        ctx.scale(0.75, 1)
        ctx.arc(0, 0, 80, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    accent = hexc("#ff8a7a")
    ctx.set_source_rgba(*accent)
    px, py = cx - 105, cy - 5
    ctx.rectangle(px - 34, py - 11, 68, 22)
    ctx.rectangle(px - 11, py - 34, 22, 68)
    ctx.fill()
    for dx, dy, col in ((95, -30, "#facc15"), (130, 0, "#38bdf8"), (95, 30, "#4ade80"), (60, 0, "#f43f5e")):
        ctx.set_source_rgb(*hexc(col)[:3])
        ctx.arc(cx + dx, cy + dy, 14, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.25)
    for dx in (-35, 35):
        ctx.arc(cx + dx, cy + 45, 26, 0, 2 * math.pi)
        ctx.fill()
    grain(ctx, rnd, 6000, 0.03)


def aurora(ctx, rnd):
    vgrad(ctx, [(0, "#020617"), (0.7, "#0b1d3a"), (1, "#0f172a")])
    stars(ctx, 260, rnd, 650)
    for k, col in enumerate(["#34d399", "#22d3ee", "#a78bfa"]):
        for t in range(26):
            ctx.set_source_rgba(*hexc(col, 0.035))
            ctx.set_line_width(46 - t)
            ctx.move_to(-50, 300 + k * 70)
            for x in range(-50, W + 60, 20):
                y = 300 + k * 70 + 80 * math.sin(x / 120 + k) + t * 3 - 40 * math.sin(x / 60)
                ctx.line_to(x, y)
            ctx.stroke()
    for base, col in ((700, "#cbd5e1"), (760, "#e2e8f0"), (830, "#f8fafc")):
        ctx.move_to(0, H)
        ctx.line_to(0, base)
        ctx.curve_to(W * 0.35, base - 50, W * 0.65, base + 30, W, base - 20)
        ctx.line_to(W, H)
        ctx.close_path()
        ctx.set_source_rgb(*hexc(col)[:3])
        ctx.fill()
    for x in (110, 150, 480, 520, 545):
        h = rnd.uniform(90, 140)
        ctx.set_source_rgb(*hexc("#0f172a")[:3])
        ctx.move_to(x, 740 - h)
        ctx.line_to(x - h * 0.28, 750)
        ctx.line_to(x + h * 0.28, 750)
        ctx.close_path()
        ctx.fill()


def glitch(ctx, rnd):
    vgrad(ctx, [(0, "#050505"), (1, "#111111")])
    cx, cy, s = W / 2, 450, 230
    for dx, col in ((-12, "#ff0055"), (12, "#00e5ff"), (0, "#ffffff")):
        ctx.set_source_rgba(*hexc(col, 0.9 if col == "#ffffff" else 0.75))
        ctx.set_line_width(16)
        ctx.rectangle(cx - s / 2 + dx, cy - s / 2, s, s)
        ctx.stroke()
        ctx.arc(cx + dx, cy, 50, 0, 2 * math.pi)
        ctx.fill()
    for _ in range(26):
        y, h = rnd.uniform(0, H), rnd.uniform(2, 26)
        shift = rnd.uniform(-60, 60)
        ctx.set_source_rgba(*hexc(rnd.choice(["#ff0055", "#00e5ff", "#ffffff", "#7c3aed"]), rnd.uniform(0.15, 0.6)))
        ctx.rectangle(shift, y, W, h)
        ctx.fill()
    for _ in range(400):
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.05, 0.35))
        ctx.rectangle(rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice([2, 4, 8, 16]), 2)
        ctx.fill()
    for y in range(0, H, 3):
        ctx.set_source_rgba(0, 0, 0, 0.2)
        ctx.rectangle(0, y, W, 1)
        ctx.fill()


DESIGNS = [
    ("synthwave", "Synthwave", "retro, 80s, neon", synthwave),
    ("neon-city", "Neon City", "cyberpunk, night, city", neon_city),
    ("nebula", "Nebula", "space, sci-fi", nebula),
    ("pixel-pal", "Pixel Pal", "retro, platformer, 8-bit", pixel_arcade),
    ("dark-fantasy", "Dark Fantasy", "rpg, castle, moon", dark_fantasy),
    ("blood-moon", "Blood Moon", "horror, survival", horror),
    ("full-throttle", "Full Throttle", "racing, speed", racing),
    ("tactical", "Tactical", "shooter, fps, battle royale", tactical),
    ("stadium", "Stadium Lights", "sports, football", stadium),
    ("cozy", "Cozy Days", "farming, chill, cute", cozy),
    ("circuit", "Circuit", "tech, hacking, sci-fi", cyber),
    ("sunset-tide", "Sunset Tide", "ocean, adventure", ocean),
    ("peaks", "Peaks", "open world, exploration", mountains),
    ("kosaksi", "kosaksi.co", "default, any game", controller),
    ("aurora", "Aurora", "winter, survival, calm", aurora),
    ("glitch", "Glitch", "indie, experimental", glitch),
]


# store genres (Steam / RAWG names) and title words each design suits, used to suggest designs for a game
GENRES = {
    "synthwave": ["Arcade", "Music", "Retro", "Rhythm"],
    "neon-city": ["Cyberpunk", "Action", "Open World", "Crime"],
    "nebula": ["Space", "Sci-fi", "Simulation", "Strategy"],
    "pixel-pal": ["Platformer", "Arcade", "Indie", "Family", "Casual"],
    "dark-fantasy": ["RPG", "Adventure", "Fantasy", "Souls"],
    "blood-moon": ["Horror", "Survival", "Zombie"],
    "full-throttle": ["Racing", "Driving", "Speed"],
    "tactical": ["Shooter", "Action", "Fighting", "Battle Royale", "War", "Massively Multiplayer"],
    "stadium": ["Sports", "Football", "Soccer", "Basketball", "Cricket"],
    "cozy": ["Casual", "Simulation", "Family", "Farming", "Life"],
    "circuit": ["Strategy", "Puzzle", "Educational", "Hacking"],
    "sunset-tide": ["Adventure", "Exploration", "Ocean", "Pirate"],
    "peaks": ["Open World", "Adventure", "Exploration", "Survival"],
    "kosaksi": [],
    "aurora": ["Survival", "Winter", "Puzzle"],
    "glitch": ["Indie", "Experimental", "Puzzle"],
}


def main():
    os.makedirs(OUT, exist_ok=True)
    catalog = []
    for i, (pid, name, tags, fn) in enumerate(DESIGNS):
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        ctx = cairo.Context(surf)
        fn(ctx, random.Random(1000 + i))
        surf.write_to_png(os.path.join(OUT, pid + ".png"))
        catalog.append({"id": pid, "name": name, "tags": tags, "genres": GENRES.get(pid, [])})
    with open(os.path.join(OUT, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump(catalog, f, indent=1)
    print("wrote %d posters to %s" % (len(catalog), OUT))


if __name__ == "__main__":
    main()
