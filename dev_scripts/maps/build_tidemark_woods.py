#!/usr/bin/env python3
"""Shining Helix: Tidemark Woods, the small forest on the west side of Tidemark Isle
(entered from the west side of Route 1). Clearings cut out of a full forest, joined by paths.
Run from the repo root: python3 dev_scripts/maps/build_tidemark_woods.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall

W, H = 32, 32
t = Map(W, H)
t.forest(0, 0, W - 1, H - 1)
# clearings: x from even to odd so the trees around them stay whole
for r in [(24, 18, 31, 23),   # east entrance (Route 1 is to the right)
          (16, 12, 25, 25),   # middle clearing
          (18, 4, 21, 11),    # path north
          (8, 2, 21, 9),      # north clearing
          (10, 18, 15, 23),   # path west
          (2, 14, 9, 27),     # west clearing
          (10, 26, 25, 29)]:  # south meadow
    t.clear_forest(*r)

t.path(20, 20, 31, 20)
t.path(20, 6, 20, 20)
t.path(11, 6, 20, 6)
t.path(5, 20, 20, 20)
t.path(5, 16, 5, 24)
t.path(18, 21, 18, 27)

t.tall_grass(17, 13, 19, 18)
t.tall_grass(22, 13, 25, 18)
t.tall_grass(22, 22, 25, 25)
t.tall_grass(8, 3, 15, 4)
t.tall_grass(2, 25, 9, 27)
t.tall_grass(18, 27, 23, 29)
t.tall_grass(10, 28, 14, 29)

for (x, y) in [(3, 15), (8, 15), (12, 27), (13, 27), (12, 8), (13, 8)]:
    t.cell(x, y, walk(0x04))


blocks = t.build()
os.makedirs('data/layouts/TidemarkWoods', exist_ok=True)
m.write_blocks('data/layouts/TidemarkWoods/map.bin', blocks)
m.write_blocks('data/layouts/TidemarkWoods/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    lay = dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H)
    m.render(lay, blocks).save(sys.argv[-1])
