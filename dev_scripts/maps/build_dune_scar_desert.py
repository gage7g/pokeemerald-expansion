#!/usr/bin/env python3
"""Shining Helix: Dune Scar Desert, the open sands east of Dune Scar town (island 4).
Rock outcrops, dry brush and a long ledge; the Aegis Ruins open into the big rock in the north-east.
Run from the repo root: python3 dev_scripts/maps/build_dune_scar_desert.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound

W, H = 50, 36
t = Map(W, H)
t.forest(0, 0, W - 1, 3)
t.forest(0, 4, 1, 11)               # the town road comes in between rows 12 and 19
t.forest(0, 20, 1, 35)
t.forest(2, 32, W - 1, 35)
t.forest(46, 4, W - 1, 31)

t.path(0, 16, 14, 16)
t.path(14, 16, 14, 26)
t.path(14, 26, 34, 26)
t.path(34, 14, 34, 26)
t.path(34, 14, 41, 14)
t.path(41, 10, 41, 14)

mound(t, 36, 5, 9, cave=41)          # Aegis Ruins, mouth (41, 8)
mound(t, 4, 5, 6)
mound(t, 18, 7, 7)
mound(t, 24, 18, 6)
mound(t, 4, 24, 6)
mound(t, 38, 22, 6)

t.ledge(16, 31, 13, gaps=(16, 31))   # jump down from the north dunes
t.forest(4, 30, 13, 31)
t.forest(28, 4, 31, 7)
t.pond(6, 18, 10, 21)

t.tall_grass(4, 11, 12, 14)
t.tall_grass(17, 20, 22, 24)
t.tall_grass(36, 16, 44, 20)
t.tall_grass(26, 28, 34, 31)
t.tall_grass(18, 4, 26, 6)

t.cell(4, 15, wall(0x03))            # route sign

blocks = t.build()
os.makedirs('data/layouts/DuneScarDesert', exist_ok=True)
m.write_blocks('data/layouts/DuneScarDesert/map.bin', blocks)
m.write_blocks('data/layouts/DuneScarDesert/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H, primary_tileset='gTileset_GeneralDesert'), blocks).save(sys.argv[-1])
