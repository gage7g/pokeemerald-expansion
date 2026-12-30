#!/usr/bin/env python3
"""Draws the effect sprites of src/helix_cutscene.c into graphics/cutscene_fx/.

Everything is drawn here from shapes and pixel maps; nothing is taken from a game.
Run from the root of the repo: python3 dev_scripts/opening/make_cutscene_fx.py
"""
import math
import os
import random

from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "graphics", "cutscene_fx")

# Index 0 is transparent. All colors fit the GBA's 5 bits per channel.
ENERGY = [
    (112, 192, 160),  # 0 transparent
    (248, 248, 248),  # 1 white
    (248, 240, 168),  # 2 pale yellow
    (248, 208, 64),   # 3 gold
    (248, 152, 32),   # 4 orange
    (232, 88, 24),    # 5 red orange
    (176, 40, 24),    # 6 red
    (104, 24, 32),    # 7 dark red
    (48, 32, 48),     # 8 rock, dark
    (88, 64, 80),     # 9 rock
    (144, 112, 112),  # 10 rock, light
    (232, 208, 248),  # 11 pale violet
    (200, 136, 248),  # 12 light violet
    (144, 72, 224),   # 13 violet
    (80, 40, 144),    # 14 dark violet
    (168, 112, 40),   # 15 dark gold
]
SMOKE = [
    (112, 192, 160),
    (240, 240, 240),
    (216, 216, 224),
    (184, 184, 200),
    (144, 144, 168),
    (104, 104, 128),
    (72, 72, 96),
] + [(0, 0, 0)] * 9


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = [[0] * w for _ in range(h)]

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x, y):
        return self.px[y][x] if 0 <= x < self.w and 0 <= y < self.h else 0


def save(name, frames, cols, palette):
    w, h = frames[0].w, frames[0].h
    rows = (len(frames) + cols - 1) // cols
    img = Image.new("P", (w * cols, h * rows), 0)
    img.putpalette([v for c in palette for v in c] + [0] * (768 - 48))
    for i, f in enumerate(frames):
        ox, oy = (i % cols) * w, (i // cols) * h
        for y in range(h):
            for x in range(w):
                img.putpixel((ox + x, oy + y), f.px[y][x])
    img.save(os.path.join(OUT, name), bits=4)


def clean(c, keep=()):
    """Removes single stray pixels and fills single holes, so that shapes stay readable."""
    old = [row[:] for row in c.px]
    for y in range(c.h):
        for x in range(c.w):
            around = [old[y + dy][x + dx] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < c.w and 0 <= y + dy < c.h]
            if old[y][x] in keep:
                continue
            if old[y][x] and not any(around):
                c.px[y][x] = 0
            elif len(around) == 4 and old[y][x] not in around and len(set(around)) <= 2:
                c.px[y][x] = max(set(around), key=around.count)


# ---- Meteor: 3 sizes x 4 flicker frames, 64x64. The rock's middle is always at 18,46 ----

HEAD = (18, 46)
# The rock's outline: radius factor for each of 16 directions, so that it isn't a ball.
ROCK_SHAPE = [1.0, 0.9, 1.05, 1.0, 0.88, 1.0, 1.1, 0.95, 0.9, 1.04, 1.0, 0.9, 1.08, 1.0, 0.9, 0.98]
CRATERS = [(-0.3, -0.2, 0.25), (0.32, 0.38, 0.2)]


def rock_radius(ang, radius):
    a = (ang / (2 * math.pi) * 16) % 16
    i = int(a)
    f = a - i
    return radius * (ROCK_SHAPE[i % 16] * (1 - f) + ROCK_SHAPE[(i + 1) % 16] * f)


def meteor(radius, length, frame):
    c = Canvas(64, 64)
    phase = frame * math.pi / 2
    r2 = math.sqrt(0.5)
    # Tongues of flame: (sideways place, length factor, width factor)
    tongues = [
        (0.0, 1.0 + 0.05 * math.sin(phase), 1.0),
        (0.62, 0.66 + 0.10 * math.sin(phase + 1.3), 0.55),
        (-0.62, 0.70 + 0.10 * math.sin(phase + 3.6), 0.55),
    ]
    for y in range(64):
        for x in range(64):
            dx, dy = x - HEAD[0], y - HEAD[1]
            u = (dx - dy) * r2          # along the tail (to the upper right)
            v = (dx + dy) * r2          # across it
            heat = 0.0
            for side, lf, wf in tongues:
                ln = length * lf
                if u < 0:
                    # round front of glowing air
                    d = math.hypot(u * 1.05, v) / (radius * 1.42)
                    heat = max(heat, 1.12 - d * d * 0.98 if d < 1.06 else 0)
                    continue
                k = u / ln
                if k >= 1:
                    continue
                wave = math.sin(u * 0.33 - phase + side * 5) * radius * 0.22 * k * 1.6
                mid = side * radius * (1 - 0.35 * k) + wave
                half = radius * 1.42 * wf * (1 - k) ** 0.72
                if side:
                    half *= min(1, 0.45 + k * 2)
                d = abs(v - mid) / max(half, 0.01)
                if d < 1:
                    heat = max(heat, (1.12 - d * d * 0.75) * (1 - k * 0.80))
            if heat > 0.93:
                col = 1
            elif heat > 0.78:
                col = 2
            elif heat > 0.60:
                col = 3
            elif heat > 0.44:
                col = 4
            elif heat > 0.30:
                col = 5
            elif heat > 0.18:
                col = 6
            elif heat > 0.07:
                col = 7
            else:
                col = 0
            c.px[y][x] = col
    # Bits of flame that have come loose from the tail
    rnd = random.Random(7)
    for i in range(5):
        k = ((rnd.random() + frame / 4) % 1.0) * 0.45 + 0.62
        side = rnd.uniform(-1, 1) * radius * 0.9
        u = length * k
        bx = round(HEAD[0] + (u + side) * r2)
        by = round(HEAD[1] - (u - side) * r2)
        col = 4 if k < 0.8 else 5 if k < 0.95 else 6
        for ox, oy in ((0, 0), (1, 0), (0, 1), (1, 1)) if radius > 6 and k < 0.95 else ((0, 0), (1, -1)):
            if c.get(bx + ox, by + oy) in (0, 7, 6):
                c.set(bx + ox, by + oy, col)
    clean(c)
    # The rock: lit by the burning front (lower left), dark toward the tail
    for y in range(64):
        for x in range(64):
            dx, dy = x - HEAD[0], y - HEAD[1]
            dist = math.hypot(dx, dy)
            edge = rock_radius(math.atan2(dy, dx), radius)
            if dist > edge:
                continue
            light = (-dx + dy) * r2 / edge   # 1 at the front, -1 at the back
            across = abs(dx + dy) * r2 / edge
            shade = light - across * across * 0.35
            col = 10 if shade > 0.18 else 9 if shade > -0.38 else 8
            if dist > edge - 1.3 and light < 0.2:
                col = 8
            # Craters: dark hollow with a lit far rim
            for cx, cy, cr in CRATERS:
                ex, ey = dx / radius - cx, dy / radius - cy
                d = math.hypot(ex, ey)
                if d < cr:
                    col = 8
                elif d < cr + 0.14 and ex - ey > 0 and shade > -0.38:
                    col = 10
            # The front edge glows
            if dist > edge - max(1.2, radius * 0.17) and light > 0.45:
                col = 3 if light > 0.85 else 4
            c.px[y][x] = col
    return c


def ember(frame):
    maps = [
        ["........", "...3....", "..323...", ".32123..", "..323...", "...3....", "........", "........"],
        ["........", "........", "...4....", "..424...", "...44...", "...5....", "........", "........"],
        ["........", "........", "...5....", "..545...", "...6....", "........", "........", "........"],
        ["........", "........", "........", "...6....", "....7...", "........", "........", "........"],
    ]
    return from_map(maps[frame])


def from_map(rows, table=None):
    c = Canvas(len(rows[0]), len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                c.px[y][x] = table[ch] if table else int(ch, 16)
    return c


# ---- Smoke: 5 frames, 16x16: a dense puff that swells, tears open and fades to wisps ----

SMOKE_FRAMES = [
    # (circles: x, y, radius), (holes), lightest color
    ([(7.5, 9, 3.0), (9.5, 8, 2.2)], [], 1),
    ([(6, 9.2, 3.4), (10, 8.6, 3.2), (8, 6.2, 3.2)], [], 1),
    ([(4.8, 9.2, 3.5), (10.8, 9.4, 3.7), (7.6, 5.4, 3.9), (8, 10.4, 3.4)], [], 1),
    ([(4.2, 9.0, 3.1), (11.4, 9.8, 3.1), (7.4, 4.6, 3.3), (12, 5, 1.7)], [(8, 9.4, 2.3)], 2),
    ([(3.4, 8.2, 1.9), (12.2, 9.6, 1.8), (7.4, 3.4, 2.0)], [(4.6, 9.6, 1.4), (11, 11, 1.2), (8.6, 4.8, 1.3)], 3),
]


def smoke(frame):
    circles, holes, lightest = SMOKE_FRAMES[frame]
    c = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            best = None
            for cx, cy, r in circles:
                dx, dy = x - cx, y - cy
                d = math.hypot(dx, dy) / r
                if d <= 1 and (best is None or d < best[0]):
                    best = (d, (dx + dy * 1.4) / r / 1.7)
            if best is None or any(math.hypot(x - hx, y - hy) < hr for hx, hy, hr in holes):
                continue
            shade = best[1] + 0.25 * best[0]
            c.px[y][x] = min(5, lightest + (0 if shade < -0.28 else 1 if shade < 0.12 else 2 if shade < 0.5 else 3))
    clean(c)
    # Darker lower right rim
    if frame < 4:
        for y in range(16):
            for x in range(16):
                if c.px[y][x] and not c.get(x + 1, y + 1) and (not c.get(x, y + 1) or not c.get(x + 1, y)):
                    c.px[y][x] = min(5, max(c.px[y][x], lightest + 3))
    return c


# ---- Sparkles: 5 frames in violet and 5 in gold, 16x16 ----
# W white, L pale, M light, D strong, K dark

SPARKLE_MAPS = [
    ["................", "................", "................", "................", "................",
     "................", ".......M........", "......MLM.......", ".....MLWLM......", "......MLM.......",
     ".......M........", "................", "................", "................", "................",
     "................"],
    ["................", ".......D........", ".......M........", ".......M........", ".......L........",
     "......MLM.......", ".....MLWLM......", "....MLWWWLM.....", ".DMMLWWWWWLMMD..", "....MLWWWLM.....",
     ".....MLWLM......", "......MLM.......", ".......L........", ".......M........", ".......M........",
     ".......D........"],
    ["................", "................", ".......D........", ".......M........", "...K...L...K....",
     "....D.MLM.D.....", ".....MLWLM......", "....MLWWWLM.....", "..DMLWWWWWLMD...", "....MLWWWLM.....",
     ".....MLWLM......", "....D.MLM.D.....", "...K...L...K....", ".......M........", ".......D........",
     "................"],
    ["................", "................", "................", "................", ".......D........",
     ".......M........", ".......L........", "......LWL.......", "....DMLWLMD.....", "......LWL.......",
     ".......L........", ".......M........", ".......D........", "................", "................",
     "................"],
    ["................", "................", "................", "................", "................",
     "................", ".......D........", ".......M........", ".....DMLMD......", ".......M........",
     ".......D........", "................", "................", "................", "................",
     "................"],
]
VIOLET_TABLE = {"W": 1, "L": 11, "M": 12, "D": 13, "K": 14}
GOLD_TABLE = {"W": 1, "L": 2, "M": 3, "D": 4, "K": 15}


# ---- Lightning pieces ----
# Each piece runs from the left to the right edge of a 16x32 picture, d pixels down, two shapes per d.

ARC_PATHS = [
    # inner corners as (x, share of d, extra pixels), and a side branch or None
    ([(4, 0.25, -3), (7, 0.45, 2), (11, 0.7, -2)], None),
    ([(5, 0.35, 3), (8, 0.45, -2), (13, 0.85, 2)], ((8, 0.45, -2), (4, -5))),
]


def segment_distance(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - a[0] - dx * t, py - a[1] - dy * t)


def line(c, a, b, col, over=()):
    n = max(abs(round(b[0]) - round(a[0])), abs(round(b[1]) - round(a[1])), 1)
    for i in range(n + 1):
        x = round(a[0] + (b[0] - a[0]) * i / n)
        y = round(a[1] + (b[1] - a[1]) * i / n)
        if c.get(x, y) not in over:
            c.set(x, y, col)


def arc(d, variant):
    c = Canvas(16, 32)
    top = 16 - d / 2
    corners, branch = ARC_PATHS[variant]
    pts = [(-0.5, top)] + [(x, top + d * share + extra) for x, share, extra in corners] + [(15.5, top + d)]
    lines = list(zip(pts, pts[1:]))
    # glow, reaching over the edges so that neighbors fit together
    glow = lines + [((-6, top), pts[0]), (pts[-1], (21, top + d))]
    for y in range(32):
        for x in range(16):
            dist = min(segment_distance(x, y, a, b) for a, b in glow)
            if dist < 1.3:
                c.px[y][x] = 12
            elif dist < 2.3:
                c.px[y][x] = 13
            elif dist < 3.0 and (x + y) % 2:
                c.px[y][x] = 14
    if branch:
        (bx, share, extra), (lx, ly) = branch
        a = (bx, top + d * share + extra)
        mid = (a[0] + lx * 0.5 + 1, a[1] + ly * 0.5)
        end = (a[0] + lx, a[1] + ly)
        for p, q, col in ((a, mid, 11), (mid, end, 12)):
            line(c, p, q, col)
        for y in range(32):
            for x in range(16):
                if c.px[y][x] == 0 and any(c.get(x + ox, y + oy) in (11, 12) for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    c.px[y][x] = 13
    for a, b in lines:
        line(c, (a[0], a[1]), (b[0], b[1]), 1)
    return c


def transposed(c):
    t = Canvas(c.h, c.w)
    for y in range(c.h):
        for x in range(c.w):
            t.px[x][y] = c.px[y][x]
    return t


def main():
    os.makedirs(OUT, exist_ok=True)
    save("meteor.png", [meteor(r, l, f) for r, l in ((4.6, 34), (6.6, 44), (9.0, 54)) for f in range(4)], 4, ENERGY)
    save("ember.png", [ember(f) for f in range(4)], 4, ENERGY)
    save("smoke.png", [smoke(f) for f in range(5)], 5, SMOKE)
    save("sparkle.png", [from_map(m, t) for t in (VIOLET_TABLE, GOLD_TABLE) for m in SPARKLE_MAPS], 5, ENERGY)
    arcs = [arc(d, v) for d in (0, 4, 8, 12, 16) for v in (0, 1)]
    save("arc_h.png", arcs, 10, ENERGY)
    save("arc_v.png", [transposed(a) for a in arcs], 1, ENERGY)


if __name__ == "__main__":
    main()
