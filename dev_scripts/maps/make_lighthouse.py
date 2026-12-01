#!/usr/bin/env python3
"""Shining Helix: the Tidemark Point lighthouse, an original pixel-art sprite drawn here, split into
two 64x64 object event pictures (top and bottom). The tower is drawn 16px left of the sprite center,
so the object can stand on the tile right of the door. Run from the repo root."""
from PIL import Image

PAL = [(115, 197, 164), (32, 30, 48), (248, 248, 244), (206, 206, 218), (150, 150, 170), (214, 50, 48),
       (150, 30, 36), (240, 200, 72), (176, 128, 40), (196, 238, 255), (104, 176, 224), (176, 160, 136),
       (116, 104, 88), (122, 74, 42), (56, 70, 104), (255, 248, 196)]
W, H = 64, 128
im = Image.new('P', (W, H), 0)
p = im.load()
CX = 16          # center of the tower, in pixels from the left (art is shifted 16px left of center)

def hline(y, x0, x1, c):
    for x in range(max(0, x0), min(W, x1 + 1)):
        p[x, y] = c

def outline():
    out = []
    for y in range(H):
        for x in range(W):
            if p[x, y] == 0 and any(0 <= x + dx < W and 0 <= y + dy < H and p[x + dx, y + dy] not in (0, 1)
                                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.append((x, y))
    for x, y in out:
        p[x, y] = 1

# finial and red dome
for y, half in [(1, 0), (2, 1), (3, 1)]:
    hline(y, CX - half, CX + half - 1 if half else CX, 7)
for y, half in [(4, 3), (5, 5), (6, 6), (7, 7), (8, 8)]:
    hline(y, CX - half, CX + half - 1, 5)
    hline(y, CX + half - 3, CX + half - 1, 6)
hline(5, CX - 3, CX - 2, 2)
# gold rim
hline(9, CX - 10, CX + 9, 7); hline(10, CX - 10, CX + 9, 8)
# lamp room: glass with frames and the light
for y in range(11, 25):
    hline(y, CX - 9, CX + 8, 10)
    for fx in (CX - 9, CX - 3, CX + 3, CX + 8):
        p[fx, y] = 14
for y in range(13, 23):
    hline(y, CX - 2, CX + 1, 15)
for y in range(12, 15):
    p[CX - 7, y] = 9; p[CX - 6, y] = 9
# gallery with railing
hline(25, CX - 13, CX + 12, 8); hline(26, CX - 13, CX + 12, 7)
for x in range(CX - 13, CX + 13, 3):
    p[x, 24] = 4; p[x, 23] = 4
hline(22, CX - 13, CX + 12, 4)
hline(27, CX - 11, CX + 10, 4)
# tower: tapers from 20 wide at the top to 32 wide at the bottom, red and white bands
top, bot = 28, 111
for y in range(top, bot + 1):
    t = (y - top) / (bot - top)
    half = int(9 + 5 * t)
    band = ((y - top) // 14) % 2
    base, shade = (2, 3) if band == 0 else (5, 6)
    hline(y, CX - half, CX + half - 1, base)
    hline(y, CX + half - 5, CX + half - 1, shade)
    hline(y, CX - half, CX - half + 1, 4 if band == 0 else 6)
# little windows on the white bands
for wy in (34, 62, 90):
    for y in range(wy, wy + 5):
        hline(y, CX - 2, CX + 1, 14)
    hline(wy, CX - 2, CX + 1, 1)
# stone base with a wooden door (door bottom on the last row = the door tile)
for y in range(112, 128):
    hline(y, CX - 15, CX + 14, 11)
    hline(y, CX + 10, CX + 14, 12)
for y in (115, 120, 125):
    hline(y, CX - 15, CX + 14, 12)
for y in range(114, 128):
    hline(y, CX - 5, CX + 4, 13)
hline(114, CX - 4, CX + 3, 1)
p[CX + 2, 121] = 7
outline()
im.putpalette([v for c in PAL for v in c] + [0] * (768 - 48))
im.crop((0, 0, 64, 64)).save('graphics/object_events/pics/misc/lighthouse_top.png')
im.crop((0, 64, 64, 128)).save('graphics/object_events/pics/misc/lighthouse_bottom.png')
with open('graphics/object_events/palettes/lighthouse.pal', 'w') as f:
    f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in PAL))
im.convert('RGB').resize((W * 3, H * 3), Image.NEAREST).save('/tmp/lighthouse_view.png')
