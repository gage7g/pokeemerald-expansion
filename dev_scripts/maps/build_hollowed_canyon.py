#!/usr/bin/env python3
"""Shining Helix: Hollowed Canyon, the badlands half of Gloamreach (island 2).
Red rock mesas and dry scrub (the canyon recolor of FRLG's outdoor tiles). You come out of
Gloamreach Tunnel in the south-west; Helix's dig site (Gene's base) is in the big mesa up north.
Run from the repo root: python3 dev_scripts/maps/build_hollowed_canyon.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound

W, H = 44, 42
t = Map(W, H)
t.forest(0, 0, W - 1, H - 1)
for r in [(2, 30, 41, 39),    # canyon floor, south
          (26, 16, 41, 29),   # east climb
          (2, 14, 25, 27),    # west basin
          (8, 2, 35, 13)]:    # north flats under the dig site
    t.clear_forest(*r)

# paths
t.path(5, 37, 36, 37)         # from the tunnel east along the canyon floor
t.path(36, 20, 36, 28)        # up the east side (stairs at the ledge)
t.path(36, 32, 36, 37)
t.path(22, 20, 36, 20)        # west along the middle
t.path(22, 7, 22, 20)         # north to the dig site
t.path(10, 24, 22, 24)        # side trail into the basin
t.path(22, 20, 22, 24)

# mesas (rock mounds)
mound(t, 3, 31, 5, cave=5)     # Gloamreach Tunnel exit, mouth (5, 34)
t.path(5, 35, 5, 37)
mound(t, 11, 31, 7)
mound(t, 25, 31, 6)
mound(t, 28, 23, 6)
mound(t, 4, 16, 6)
mound(t, 13, 15, 6)
mound(t, 9, 3, 6)
mound(t, 19, 3, 7, cave=22)    # Helix dig site, mouth (22, 6)
mound(t, 29, 3, 5)

# one-way ledges back down to the canyon floor
t.ledge(26, 41, 29, gaps=(26, 41), stairs=(36, 37))

# dry brush
t.tall_grass(19, 35, 23, 35)
t.tall_grass(32, 32, 34, 35)
t.tall_grass(38, 22, 41, 27)
t.tall_grass(3, 22, 8, 26)
t.tall_grass(24, 9, 33, 12)
t.tall_grass(10, 8, 17, 12)

t.cell(7, 35, wall(0x03))      # sign at the tunnel

blocks = t.build()
os.makedirs('data/layouts/HollowedCanyon', exist_ok=True)
m.write_blocks('data/layouts/HollowedCanyon/map.bin', blocks)
m.write_blocks('data/layouts/HollowedCanyon/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H, primary_tileset='gTileset_GeneralCanyon'), blocks).save(sys.argv[-1])
