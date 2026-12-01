#!/usr/bin/env python3
"""Shining Helix: Tidemark Point, the grassy cape south of Tidemark Woods with the lighthouse.
The lighthouse itself is two 64x64 objects (make_lighthouse.py); the tiles under it are blocked,
and its door is a door tile at (18, 17).  Run from the repo root."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall

W, H = 32, 30
DOOR = (18, 19)
t = Map(W, H)

# ground: grass in the north and on the cape, a ring of sand, then the sea
for y in range(H + 1):
    for x in range(W + 1):
        cape = 12 <= x <= 24 and y <= 24
        if y <= 10 or cape:
            v = 'G'
        elif y <= 13 or (10 <= x <= 26 and y <= 26):
            v = 'S'
        else:
            v = 'W'
        t.V[y][x] = v

t.forest(0, 0, W - 1, 3)
t.clear_forest(16, 0, 19, 3)          # the way north to Tidemark Woods
t.forest(0, 4, 3, 7)
t.forest(28, 4, W - 1, 7)

t.path(18, 0, 18, 8)
t.path(14, 8, 18, 8)
t.path(14, 8, 14, 21)
t.path(14, 21, 18, 21)

t.tall_grass(5, 5, 10, 10)
t.tall_grass(21, 5, 26, 10)

# the lighthouse goes here once its art is picked (door at DOOR); for now the spot is open grass
dx, dy = DOOR
LIGHTHOUSE = '--lighthouse' in sys.argv
if LIGHTHOUSE:
    for y in range(dy - 6, dy + 1):
        for x in range(dx - 1, dx + 2):
            t.cell(x, y, 0x3400 | 0x08)
    t.cell(dx, dy, m.full_block(0xa9))

for (x, y) in [(21, 16), (22, 16), (21, 19), (22, 20), (16, 13), (16, 15)]:
    t.cell(x, y, walk(0x04))

blocks = t.build()
os.makedirs('data/layouts/TidemarkPoint', exist_ok=True)
m.write_blocks('data/layouts/TidemarkPoint/map.bin', blocks)  # 32 x 30
m.write_blocks('data/layouts/TidemarkPoint/border.bin', [[0x112b, 0x112b], [0x112b, 0x112b]])
if '--png' in sys.argv and LIGHTHOUSE:
    from PIL import Image
    lay = dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H)
    img = m.render(lay, blocks)
    top = Image.open('graphics/object_events/pics/misc/lighthouse_top.png').convert('RGBA')
    bot = Image.open('graphics/object_events/pics/misc/lighthouse_bottom.png').convert('RGBA')
    for im in (top, bot):
        px = im.load()
        for yy in range(64):
            for xx in range(64):
                if px[xx, yy][:3] == (115, 197, 164):
                    px[xx, yy] = (0, 0, 0, 0)
    ox = (dx + 1) * 16 + 8 - 32
    img.alpha_composite(bot, (ox, (dy + 1) * 16 - 64))
    img.alpha_composite(top, (ox, (dy + 1) * 16 - 128))
    img.save(sys.argv[-1])
elif '--png' in sys.argv:
    m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H), blocks).save(sys.argv[-1])
