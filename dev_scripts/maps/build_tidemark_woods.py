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
          (10, 26, 25, 29),   # south meadow
          (16, 30, 19, 31)]:  # way south to Tidemark Point (the lighthouse)
    t.clear_forest(*r)

t.path(20, 20, 31, 20)
t.path(20, 6, 20, 20)
t.path(11, 6, 20, 6)
t.path(5, 20, 20, 20)
t.path(5, 14, 5, 24)
t.path(18, 21, 18, 31)

t.tall_grass(17, 13, 19, 18)
t.tall_grass(22, 13, 25, 18)
t.tall_grass(22, 22, 25, 25)
t.tall_grass(8, 3, 15, 4)
t.tall_grass(2, 25, 9, 27)
t.tall_grass(18, 27, 23, 29)
t.tall_grass(10, 28, 14, 29)

for (x, y) in [(3, 15), (8, 15), (12, 27), (13, 27), (12, 8), (13, 8)]:
    t.cell(x, y, walk(0x04))


# a rock mound with a cave mouth at the top of the west clearing (FRLG's own mound tiles)
ROCK = [[0x68, 0x69, 0x69, 0x69, 0x6a],
        [0x70, 0x71, 0x71, 0x71, 0x72],
        [0x7b, 0x7c, 0x7c, 0x7c, 0x7d],
        [0x78, 0x79, 0xa9, 0x79, 0x7a]]
t.clear_forest(2, 10, 9, 13)
for dy, row in enumerate(ROCK):
    for dx, mt in enumerate(row):
        t.cell(4 + dx, 10 + dy, m.full_block(mt))     # cave mouth at (6, 13)

blocks = t.build()
os.makedirs('data/layouts/TidemarkWoods', exist_ok=True)
m.write_blocks('data/layouts/TidemarkWoods/map.bin', blocks)
m.write_blocks('data/layouts/TidemarkWoods/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    lay = dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H)
    m.render(lay, blocks).save(sys.argv[-1])
