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
    if y > 33:          # the sea ends first, then the sand, so water never touches grass
        wx = W + 5
    if y > 36:
        sx = W + 5
    t.vrect(sx, y, W, y, 'S')
    t.vrect(wx, y, W, y, 'W')
# north cove: a beach across the top with the sea beyond
t.vrect(8, 0, W, 5, 'S')
t.vrect(10, 0, W, 2, 'W')
for x in range(W + 1):
    if x < 10:
        continue
    t.vrect(x, 0, x, 2 + (1 if x % 7 in (2, 3, 4) else 0), 'W')

# forest: west side, the bottom (except the way to town) and a few clumps
t.forest(0, 0, 5, H - 1)
t.clear_forest(0, 6, 5, 11)       # the way west into Tidemark Woods
t.forest(6, 40, W - 1, H - 1)
t.clear_forest(12, 40, 15, H - 1)
t.forest(12, 30, 15, 33)
t.forest(12, 8, 15, 11)

# path: up from town, east, north, west, north to the cove
t.path(13, 36, 14, 43)
t.path(13, 36, 18, 36)
t.path(18, 17, 18, 36)
t.path(9, 17, 18, 17)
t.path(9, 8, 9, 17)
t.path(0, 8, 9, 8)             # west to Tidemark Woods

# tall grass patches
def grass(x0, y0, x1, y1):
    t.tall_grass(x0, y0, x1, y1)
grass(7, 30, 10, 38)
grass(14, 20, 16, 28)
grass(7, 20, 12, 28)
grass(16, 7, 20, 10)
grass(17, 12, 20, 15)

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
