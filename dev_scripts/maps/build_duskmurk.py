#!/usr/bin/env python3
"""Shining Helix: Duskmurk Town on Gloamreach (island 2), the wetland town with gym 2 (Marley).
Run from the repo root: python3 dev_scripts/maps/build_duskmurk.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall

W, H = 36, 42
L = m.layouts()
ONE, TWO, THREE = L['LAYOUT_ONE_ISLAND'], L['LAYOUT_TWO_ISLAND'], L['LAYOUT_THREE_ISLAND']
PURPLE_HOUSE = m.chunk(THREE, 11, 9, 15, 12)   # door (1, 3)
RED_HOUSE = m.chunk(THREE, 2, 28, 6, 31)       # door (1, 3)
BIG = m.chunk(ONE, 11, 1, 17, 5)               # door (3, 4)
PC = m.chunk(THREE, 12, 23, 16, 27)            # door (2, 4)
MART = m.chunk(THREE, 16, 9, 19, 12)           # door (2, 3)
HARBOR = m.chunk(TWO, 7, 7, 13, 13)            # warp (3, 1)

t = Map(W, H)
# the shore: grass, a strip of dark sand, then the sea
t.vrect(0, 31, W, H, 'S')
for x in range(W + 1):
    t.vrect(x, 34 + (1 if x % 9 in (3, 4, 5) else 0), x, H, 'W')
# marsh ponds (rectangles: FRLG has no inside-corner shore tiles)
t.pond(24, 5, 29, 9)
t.pond(5, 22, 9, 27)
t.pond(25, 22, 29, 26)

# forest border, gap north to Duskmurk Marsh
t.forest(0, 0, W - 1, 3)
t.clear_forest(16, 0, 19, 3)
t.forest(0, 0, 3, 27)
t.forest(W - 4, 0, W - 1, 27)

# paths
t.path(17, 0, 18, 11)
t.path(6, 11, 29, 11)
t.path(17, 12, 17, 19)
t.path(6, 19, 29, 19)
t.path(8, 10, 8, 10)
t.path(13, 10, 13, 10)
t.path(7, 18, 7, 18)
t.path(13, 18, 13, 18)
t.path(24, 18, 24, 18)
t.path(17, 20, 17, 27)

t.tall_grass(11, 22, 15, 28)
t.tall_grass(20, 22, 23, 28)

# buildings
t.stamp(PC, 6, 6)            # Pokemon Center, door (8, 10)
t.stamp(MART, 11, 7)         # Mart, door (13, 10)
t.stamp(PURPLE_HOUSE, 6, 14) # house, door (7, 17)
t.stamp(RED_HOUSE, 12, 14)   # house, door (13, 17)
t.stamp(BIG, 21, 13)         # Duskmurk Gym, door (24, 17)
t.stamp(HARBOR, 14, 34, water_to_sea=True)   # harbor, warp (17, 35)

for (x, y) in [(5, 12), (10, 12), (20, 12), (28, 16), (29, 16)]:
    t.cell(x, y, walk(0x04))

blocks = t.build()
os.makedirs('data/layouts/DuskmurkTown', exist_ok=True)
m.write_blocks('data/layouts/DuskmurkTown/map.bin', blocks)
m.write_blocks('data/layouts/DuskmurkTown/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(ONE, width=W, height=H), blocks).save(sys.argv[-1])
