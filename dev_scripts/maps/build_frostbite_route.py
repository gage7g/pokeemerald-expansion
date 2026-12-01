#!/usr/bin/env python3
"""Shining Helix: Frostbite Route, the snowy pine valley north of Glacia City (Friskhold).
Climbs past frozen ponds and ledges to Frostbite Cavern (Locus's base) in the rock at the top.
Run from the repo root: python3 dev_scripts/maps/build_frostbite_route.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound

W, H = 40, 50
t = Map(W, H)
t.forest(0, 0, W - 1, H - 1)
for r in [(18, 44, 21, 49),   # south gap to Glacia City (same columns as the city's north road)
          (8, 34, 31, 43),    # lower valley
          (4, 22, 15, 33),    # west climb
          (16, 24, 35, 33),   # middle shelf
          (24, 12, 35, 23),   # east climb
          (6, 4, 33, 11)]:    # summit field below the cavern
    t.clear_forest(*r)

t.path(19, 36, 19, 49)
t.path(9, 36, 19, 36)
t.path(9, 26, 9, 36)
t.path(9, 26, 23, 26)
t.path(23, 26, 23, 28)
t.path(23, 28, 30, 28)
t.path(30, 14, 30, 28)         # stairs up through the ledge at row 11
t.path(30, 8, 30, 10)
t.path(19, 8, 30, 8)

mound(t, 16, 4, 7, cave=19)    # Frostbite Cavern, mouth (19, 7)

t.ledge(16, 31, 33, gaps=(16, 31))                  # hop down from the middle shelf to the valley
t.ledge(24, 33, 11, gaps=(24, 33), stairs=(30, 31))  # summit edge; stairs on the path

t.pond(23, 38, 27, 41)
t.pond(12, 28, 15, 31)

t.tall_grass(10, 38, 17, 42)
t.tall_grass(29, 35, 31, 41)
t.tall_grass(4, 22, 7, 27)
t.tall_grass(32, 16, 35, 22)
t.tall_grass(17, 29, 21, 31)
t.tall_grass(8, 4, 13, 6)
t.tall_grass(24, 4, 32, 6)

t.cell(21, 42, wall(0x03))     # route sign

blocks = t.build()
os.makedirs('data/layouts/FrostbiteRoute', exist_ok=True)
m.write_blocks('data/layouts/FrostbiteRoute/map.bin', blocks)
m.write_blocks('data/layouts/FrostbiteRoute/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H, primary_tileset='gTileset_GeneralSnow'), blocks).save(sys.argv[-1])
