#!/usr/bin/env python3
"""Shining Helix: Duskmurk Marsh, the dark wetland forest north of Duskmurk Town (Gloamreach).
Clearings with marsh pools and tall grass, cut out of a full forest. Run from the repo root."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, mound

W, H = 36, 44
t = Map(W, H)
t.forest(0, 0, W - 1, H - 1)
for r in [(16, 38, 19, 43),   # south gap to Duskmurk Town
          (8, 28, 27, 37),    # big southern marsh
          (20, 18, 25, 27),   # path north-east
          (14, 8, 31, 17),    # northern clearing
          (4, 14, 11, 27),    # western pocket
          (12, 20, 19, 25),   # corridor to the western pocket
          (23, 0, 29, 7)]:    # far north nook: the tunnel to Hollowed Canyon
    t.clear_forest(*r)

t.path(17, 30, 18, 43)
t.path(13, 30, 22, 30)
t.path(22, 16, 22, 30)
t.path(16, 12, 28, 12)
t.path(22, 12, 22, 16)
t.path(26, 4, 26, 12)
t.tall_grass(27, 4, 29, 6)
t.path(8, 22, 21, 22)
t.path(8, 16, 8, 22)

t.pond(9, 30, 12, 34)
t.pond(23, 31, 26, 34)
t.pond(15, 13, 19, 15)
t.pond(5, 23, 9, 25)

t.tall_grass(15, 32, 21, 37)
t.tall_grass(24, 19, 25, 27)
t.tall_grass(25, 14, 30, 17)
t.tall_grass(14, 8, 21, 10)
t.tall_grass(4, 14, 7, 20)

mound(t, 24, 0, 5, cave=26)          # cave mouth (26, 3)

blocks = t.build()
os.makedirs('data/layouts/DuskmurkMarsh', exist_ok=True)
m.write_blocks('data/layouts/DuskmurkMarsh/map.bin', blocks)
m.write_blocks('data/layouts/DuskmurkMarsh/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H), blocks).save(sys.argv[-1])
