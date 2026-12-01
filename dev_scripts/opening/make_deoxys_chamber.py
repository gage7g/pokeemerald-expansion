#!/usr/bin/env python3
"""Shining Helix: the Deoxys containment chamber in the opening lab (64x64 object event).
Builds graphics/object_events/pics/misc/deoxys_chamber.png and palettes/deoxys_chamber.pal
from the Deoxys overworld sprite, recolored to its Apex obsidian and gold. Run from the repo root."""
from PIL import Image

src = Image.open('graphics/object_events/pics/pokemon_old/deoxys.png').crop((0, 0, 32, 32))
sp = src.load()
words = open('graphics/object_events/palettes/deoxys.pal').read().split()
pal = [tuple(map(int, words[3 + i * 3:6 + i * 3])) for i in range(16)]
# Apex Deoxys colors (obsidian body, gold, violet core), matching graphics/pokemon/deoxys/apex.pal
pal[1] = (128, 122, 148)
pal[2] = (84, 78, 104)
pal[3] = (58, 54, 72)
pal[4] = (34, 30, 42)
pal[5] = (246, 214, 110)
pal[6] = (214, 170, 56)
pal[7] = (120, 84, 20)
pal[8] = (170, 100, 220)
pal[9] = (110, 44, 160)
LIQ, LIQ_D, METAL, METAL_D, GRAY, WHITE, BLACK, GLOW = 10, 11, 12, 13, 14, 14, 15, 8
pal[10] = (110, 214, 230)   # liquid
pal[11] = (60, 150, 190)    # liquid, dark
pal[12] = (128, 132, 150)   # metal
pal[13] = (60, 62, 80)      # metal, dark
pal[14] = (240, 250, 255)   # glass shine / bubbles
pal[15] = (16, 16, 24)      # outline

im = Image.new('P', (64, 64), 0)
p = im.load()
L, R = 15, 48          # tube walls
TOP, BOT = 12, 52      # tube top/bottom

def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            p[x, y] = c

# liquid with a darker band near the walls
rect(L + 1, TOP, R - 1, BOT, LIQ)
for y in range(TOP, BOT + 1):
    for x in (L + 1, L + 2, R - 2, R - 1):
        p[x, y] = LIQ_D
# Deoxys floating in the middle
for y in range(32):
    for x in range(32):
        if sp[x, y]:
            p[16 + x, 16 + y] = sp[x, y]
# bubbles
for x, y in [(20, 44), (21, 40), (19, 34), (44, 46), (43, 38), (45, 30), (22, 24), (42, 20), (20, 16)]:
    p[x, y] = WHITE
# glass walls and shine
for y in range(TOP, BOT + 1):
    p[L, y] = BLACK
    p[R, y] = BLACK
    if y % 6 != 0:
        p[L + 3, y] = WHITE
# top cap
rect(L - 2, 5, R + 2, 11, METAL)
rect(L - 2, 9, R + 2, 11, METAL_D)
rect(L + 4, 6, R - 4, 6, WHITE)
for x in range(L - 2, R + 3):
    p[x, 4] = BLACK
    p[x, 12] = BLACK
for y in range(4, 13):
    p[L - 3, y] = BLACK
    p[R + 3, y] = BLACK
# pipes on top
for x0 in (21, 40):
    rect(x0, 0, x0 + 2, 3, METAL)
    for y in range(0, 4):
        p[x0 - 1, y] = BLACK
        p[x0 + 3, y] = BLACK
# base with a glowing panel
rect(L - 3, 53, R + 3, 62, METAL)
rect(L - 3, 59, R + 3, 62, METAL_D)
for x in range(L - 3, R + 4):
    p[x, 52] = BLACK
    p[x, 63] = BLACK
for y in range(52, 64):
    p[L - 4, y] = BLACK
    p[R + 4, y] = BLACK
rect(26, 55, 37, 57, LIQ)
rect(27, 56, 36, 56, WHITE)
for x in (19, 22, 41, 44):
    p[x, 56] = GLOW

flat = [v for c in pal for v in c]
im.putpalette(flat + [0] * (768 - len(flat)))
im.save('graphics/object_events/pics/misc/deoxys_chamber.png')
with open('graphics/object_events/palettes/deoxys_chamber.pal', 'w') as f:
    f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in pal))
im.convert('RGB').resize((256, 256), Image.NEAREST).save('/tmp/deoxys_chamber_view.png')
