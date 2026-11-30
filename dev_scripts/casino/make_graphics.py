#!/usr/bin/env python3
"""Shining Helix: draws the casino card sprites and the card table background.
Run from the repo root:  python3 dev_scripts/casino/make_graphics.py
Writes graphics/casino/cards.png (54 frames of 32x32: 0 = back, 1-52 = faces, 53 = empty),
graphics/casino/table.png (unique 8x8 tiles) and graphics/casino/table.bin (32x32 tilemap)."""
import os, random
from PIL import Image

os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))

# ---------------- cards ----------------
CARD_PAL = [(255, 0, 255), (32, 32, 40), (248, 248, 240), (216, 32, 40), (40, 40, 56),
            (88, 40, 136), (232, 184, 56), (184, 184, 192), (56, 24, 96), (160, 120, 216)]
CARD_PAL += [(0, 0, 0)] * (16 - len(CARD_PAL))
T, OUT, WHITE, RED, BLACK, PURPLE, GOLD, GRAY, DPURPLE, LPURPLE = range(10)

FONT = {  # 3x5
    '2': ["111", "001", "111", "100", "111"], '3': ["111", "001", "111", "001", "111"],
    '4': ["101", "101", "111", "001", "001"], '5': ["111", "100", "111", "001", "111"],
    '6': ["111", "100", "111", "101", "111"], '7': ["111", "001", "010", "010", "010"],
    '8': ["111", "101", "111", "101", "111"], '9': ["111", "101", "111", "001", "111"],
    '1': ["010", "110", "010", "010", "111"], '0': ["111", "101", "101", "101", "111"],
    'J': ["001", "001", "001", "101", "111"], 'Q': ["111", "101", "101", "111", "011"],
    'K': ["101", "110", "100", "110", "101"], 'A': ["010", "101", "111", "101", "101"],
}
SUIT_BIG = {
    0: ["...1...", "..111..", ".11111.", "1111111", "1111111", "..1.1..", ".11111."],  # spade
    1: [".11.11.", "1111111", "1111111", "1111111", ".11111.", "..111..", "...1..."],  # heart
    2: ["...1...", "..111..", ".11111.", "1111111", ".11111.", "..111..", "...1..."],  # diamond
    3: ["..111..", "..111..", "1111111", "1111111", "1111111", "..1.1..", ".11111."],  # club
}
SUIT_SMALL = {
    0: ["..1..", ".111.", "11111", "..1.."], 1: ["11.11", "11111", ".111.", "..1.."],
    2: ["..1..", ".111.", ".111.", "..1.."], 3: [".111.", "11111", "11111", "..1.."],
}
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
X0, Y0, X1, Y1 = 5, 1, 26, 30  # card rectangle inside the 32x32 frame


def blank():
    return [[T] * 32 for _ in range(32)]


def card_shape(img, fill):
    for y in range(Y0, Y1 + 1):
        for x in range(X0, X1 + 1):
            corner = (x in (X0, X1)) and (y in (Y0, Y1))
            if corner:
                continue
            edge = x in (X0, X1) or y in (Y0, Y1)
            img[y][x] = OUT if edge else fill


def stamp(img, bitmap, x, y, color):
    for dy, row in enumerate(bitmap):
        for dx, c in enumerate(row):
            if c == '1':
                img[y + dy][x + dx] = color


def draw_rank(img, rank, x, y, color):
    for ch in rank:
        stamp(img, FONT[ch], x, y, color)
        x += 4 if rank != '10' else 3


def face(card):
    rank, suit = card % 13, card // 13
    color = RED if suit in (1, 2) else BLACK
    img = blank()
    card_shape(img, WHITE)
    r = RANKS[rank]
    draw_rank(img, r, X0 + 2, Y0 + 2, color)
    stamp(img, SUIT_SMALL[suit], X0 + 2, Y0 + 8, color)
    stamp(img, SUIT_BIG[suit], 12, 13, color)
    w = 4 * len(r) - 1 if r != '10' else 6
    draw_rank(img, r, X1 - 1 - w, Y1 - 6, color)
    return img


def back():
    img = blank()
    card_shape(img, PURPLE)
    for y in range(Y0 + 2, Y1 - 1):
        for x in range(X0 + 2, X1 - 1):
            if x in (X0 + 2, X1 - 2) or y in (Y0 + 2, Y1 - 2):
                img[y][x] = GOLD
            elif (x + y) % 4 == 0:
                img[y][x] = DPURPLE
    # a little gold double helix down the middle
    import math
    for y in range(Y0 + 4, Y1 - 3):
        a = int(round(3 * math.sin(y * 0.55)))
        img[y][15 + a] = GOLD
        img[y][16 - a] = LPURPLE
    return img


frames = [back()] + [face(c) for c in range(52)] + [blank()]
sheet = Image.new('P', (32, 32 * len(frames)), 0)
sheet.putpalette([v for c in CARD_PAL for v in c])
for i, f in enumerate(frames):
    for y in range(32):
        for x in range(32):
            sheet.putpixel((x, i * 32 + y), f[y][x])
sheet.save('graphics/casino/cards.png', bits=4)

# ---------------- table background (30x20 tiles used, 32x32 map) ----------------
TABLE_PAL = [(0, 0, 0), (20, 92, 52), (26, 108, 62), (16, 78, 44), (96, 56, 24), (128, 80, 36),
             (64, 36, 16), (232, 184, 56), (176, 128, 32), (12, 52, 30)]
TABLE_PAL += [(0, 0, 0)] * (16 - len(TABLE_PAL))
W, H = 240, 160
random.seed(3)
px = [[1] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        n = ((x * 7 + y * 13) ^ (x * y)) % 16  # repeating felt texture (keeps the tile count low)
        px[y][x] = 2 if n == 0 else (3 if n == 5 else 1)
# wooden rail around the table and a gold line inside it
for y in range(H):
    for x in range(W):
        d = min(x, y, W - 1 - x, H - 1 - y)
        if d < 5:
            px[y][x] = 6 if d in (0, 4) else (5 if (x // 3 + y // 3) % 2 else 4)
        elif d == 7:
            px[y][x] = 7
        elif d == 8:
            px[y][x] = 8
# dark felt band behind the bottom text box
for y in range(124, 155):
    for x in range(5, W - 5):
        if px[y][x] in (1, 2, 3):
            px[y][x] = 9
tiles, tile_index, tilemap = [], {}, []
for ty in range(32):
    for tx in range(32):
        if ty >= 20 or tx >= 30:
            key = tuple([0] * 64)
        else:
            key = tuple(px[ty * 8 + yy][tx * 8 + xx] for yy in range(8) for xx in range(8))
        if key not in tile_index:
            tile_index[key] = len(tiles)
            tiles.append(key)
        tilemap.append(tile_index[key])
cols = 16
rows = (len(tiles) + cols - 1) // cols
tileset = Image.new('P', (cols * 8, rows * 8), 0)
tileset.putpalette([v for c in TABLE_PAL for v in c])
for i, t in enumerate(tiles):
    ox, oy = (i % cols) * 8, (i // cols) * 8
    for k, c in enumerate(t):
        tileset.putpixel((ox + k % 8, oy + k // 8), c)
tileset.save('graphics/casino/table.png', bits=4)
with open('graphics/casino/table.bin', 'wb') as f:
    for t in tilemap:
        f.write(int(t).to_bytes(2, 'little'))  # palette 0
print(len(frames), 'card frames,', len(tiles), 'table tiles')
