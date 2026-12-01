#!/usr/bin/env python3
"""Shining Helix: Route 1 on Tidemark Isle (north of Tidemark Town), a beachy route with tall grass.
Run from the repo root: python3 dev_scripts/maps/build_tidemark_route1.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall

W, H = 34, 44
TALL = 0x0d
t = Map(W, H)

# east coast: sand, then the sea (wavy)
for y in range(H + 1):
    sx = 23 if y < 10 else 22 if y < 22 else 24 if y < 32 else 25
    wx = sx + (4 if y % 9 < 5 else 5)
    if y > 38:
        sx, wx = W + 5, W + 5
    t.vrect(sx, y, W, y, 'S')
    t.vrect(wx, y, W, y, 'W')
# north cove: a beach across the top with the sea beyond
t.vrect(4, 0, W, 5, 'S')
t.vrect(8, 0, W, 2, 'W')
for x in range(W + 1):
    if x < 8:
        continue
    t.vrect(x, 0, x, 2 + (1 if x % 7 in (2, 3, 4) else 0), 'W')

# forest: west side, the bottom (except the way to town) and a few clumps
t.forest(0, 4, 3, H - 1)
t.forest(0, 0, 3, 3)
t.forest(4, 40, W - 1, H - 1)
for y in range(40, H):
    for x in (13, 14):
        t.cells[y][x] = None
t.forest(4, 14, 7, 27)
t.forest(14, 31, 17, 35)
t.forest(10, 8, 13, 11)

# path: up from town, east, north, west, north to the cove
t.path(13, 36, 13, 43)
t.path(13, 36, 19, 36)
t.path(19, 17, 19, 36)
t.path(9, 17, 19, 17)
t.path(9, 6, 9, 17)

# tall grass patches
def grass(x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if t.cells[y][x] is None:
                t.cells[y][x] = walk(TALL)
grass(5, 30, 11, 38)
grass(15, 20, 18, 30)
grass(8, 20, 12, 27)
grass(11, 3, 17, 7)
grass(14, 11, 18, 15)

# flowers and a sign
for (x, y) in [(20, 38), (21, 38), (12, 13), (12, 14)]:
    t.cell(x, y, walk(0x04))
t.cell(15, 38, wall(0x03))

blocks = t.build()
os.makedirs('data/layouts/TidemarkRoute1', exist_ok=True)
m.write_blocks('data/layouts/TidemarkRoute1/map.bin', blocks)
m.write_blocks('data/layouts/TidemarkRoute1/border.bin', [[0x3414, 0x3415], [0x341c, 0x341d]])
if '--png' in sys.argv:
    lay = dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H)
    m.render(lay, blocks).save(sys.argv[-1])
