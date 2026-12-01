#!/usr/bin/env python3
"""Shining Helix: Dune Scar town (island 4), a desert harbor town around an oasis.
Gym 4 (Apollo) is dug into the big rock in the north-west; the road east leads into the desert.
Desert recolor of FRLG's outdoor tiles, buildings from the Sevii 6-7 tile set.
Run from the repo root: python3 dev_scripts/maps/build_dune_scar.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound

W, H = 42, 36
L = m.layouts()
SIX, SEVEN = L['LAYOUT_SIX_ISLAND'], L['LAYOUT_SEVEN_ISLAND']
PC = m.chunk(SIX, 9, 7, 13, 11)                 # door (2, 4)
PC[0][0] = (PC[0][0] & ~0x3ff) | 0x17b          # the real map has a tree over this corner
MART = m.chunk(SIX, 18, 8, 21, 11)              # door (2, 3)
HOUSE_A = m.chunk(SIX, 15, 14, 19, 17)          # door (1, 3)
HOUSE_B = m.chunk(SEVEN, 10, 6, 14, 9)          # door (1, 3)
HARBOR = m.chunk(SIX, 8, 23, 14, 28)            # door (3, 0)

t = Map(W, H)
t.vrect(0, 27, W, H, 'S')
t.vrect(0, 29, 34, H, 'W')
t.vrect(37, 27, W, H, 'G')          # the east end of the beach runs into the palms (matches the desert's edge)

t.forest(0, 0, W - 1, 3)            # palms along the top
t.forest(0, 4, 3, 23)
t.forest(36, 4, W - 1, 11)          # the east road leaves between rows 12 and 19
t.forest(38, 20, W - 1, H - 1)

# roads
t.path(5, 16, 41, 16)               # main street, out east
t.path(9, 9, 9, 16)                 # up to the gym rock
t.path(20, 16, 20, 23)              # down to the harbor
t.path(16, 15, 16, 15)
t.path(28, 15, 28, 15)
t.path(7, 17, 7, 20)
t.path(31, 17, 31, 21)

mound(t, 6, 5, 7, cave=9)           # Apollo's gym, door (9, 8)
t.stamp(PC, 14, 11)                 # Pokemon Center, door (16, 15)
t.stamp(MART, 26, 12)               # Mart, door (28, 15)
t.stamp(HOUSE_A, 6, 18)             # house, door (7, 21)
t.stamp(HOUSE_B, 30, 19)            # house, door (31, 22)
t.stamp(HARBOR, 17, 29, water_to_sea=True)   # harbor, door (20, 29)

t.pond(18, 6, 24, 9)                # the oasis
t.tall_grass(28, 5, 33, 9)
t.tall_grass(10, 21, 15, 24)
t.tall_grass(24, 21, 28, 24)

t.cell(11, 9, wall(0x03))           # gym sign
t.cell(22, 15, wall(0x03))          # town sign

blocks = t.build()
os.makedirs('data/layouts/DuneScar', exist_ok=True)
m.write_blocks('data/layouts/DuneScar/map.bin', blocks)
m.write_blocks('data/layouts/DuneScar/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(SIX, width=W, height=H, primary_tileset='gTileset_GeneralDesert'), blocks).save(sys.argv[-1])
