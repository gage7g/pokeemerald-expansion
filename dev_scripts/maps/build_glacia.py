#!/usr/bin/env python3
"""Shining Helix: Glacia City on Friskhold (island 3), a snowy harbor city in a ring of pines.
Gym 3 (Gideon, Ice) sits at the top of the main square; the way north leads to Frostbite Route.
Snow recolor of FRLG's outdoor tiles, buildings from the Sevii 4-5 tile set.
Run from the repo root: python3 dev_scripts/maps/build_glacia.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall

W, H = 40, 38
L = m.layouts()
FOUR = L['LAYOUT_FOUR_ISLAND']
FIVE = L['LAYOUT_FIVE_ISLAND']
HOUSE_WIDE = m.chunk(FIVE, 11, 3, 15, 6)    # door (1, 3)
GYM = [r[:3] + [r[2]] * 3 + r[3:] for r in HOUSE_WIDE]   # the same hall stretched to 8 wide, door (1, 3)
HOUSE_SMALL = m.chunk(FOUR, 11, 10, 14, 13)  # door (1, 3)
PC = m.chunk(FOUR, 16, 16, 20, 20)          # door (2, 4)
MART = m.chunk(FOUR, 20, 23, 23, 26)        # door (2, 3)
HARBOR = m.chunk(FOUR, 7, 28, 13, 33)       # door (3, 0)

t = Map(W, H)
# snowfield down to vertex row 29, a strip of snowy shore, then the sea
t.vrect(0, 27, W, H, 'S')
t.vrect(0, 29, W, H, 'W')

t.forest(0, 0, W - 1, 3)
t.forest(0, 4, 3, 23)
t.forest(36, 4, W - 1, 23)
t.clear_forest(18, 0, 21, 3)                 # north road to Frostbite Route

# roads
t.path(19, 0, 19, 9)                         # north road
t.path(6, 10, 33, 10)                        # upper street
t.path(19, 10, 19, 23)                       # main avenue south to the harbor
t.path(6, 18, 33, 18)                        # lower street
t.path(10, 17, 10, 17)                       # Pokemon Center step
t.path(29, 17, 29, 17)                       # Mart step
t.path(6, 10, 6, 18)
t.path(33, 10, 33, 18)

# buildings
t.stamp(GYM, 16, 5)                          # Gideon's gym, door (17, 8)
t.stamp(PC, 8, 13)                           # Pokemon Center, door (10, 17)
t.stamp(MART, 27, 14)                        # Mart, door (29, 17)
t.stamp(HOUSE_WIDE, 5, 21)                   # house, door (6, 24)
t.stamp(HOUSE_SMALL, 30, 21)                 # house, door (31, 24)
t.stamp(HARBOR, 16, 29, water_to_sea=True)   # harbor: bridge at row 29, door (19, 31)
t.path(6, 19, 6, 20)
t.path(31, 19, 31, 20)

# frozen gardens and trees
t.pond(22, 12, 25, 15)
t.pond(12, 21, 15, 24)
t.forest(4, 4, 5, 7)
t.forest(34, 4, 35, 7)
t.forest(24, 21, 27, 24)
t.tall_grass(0, 24, 4, 25)
t.tall_grass(35, 24, 39, 25)

SIGN = 0x03
t.cell(21, 9, wall(SIGN))                    # gym sign
t.cell(17, 12, wall(SIGN))                   # town sign

blocks = t.build()
os.makedirs('data/layouts/GlaciaCity', exist_ok=True)
m.write_blocks('data/layouts/GlaciaCity/map.bin', blocks)
m.write_blocks('data/layouts/GlaciaCity/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(FOUR, width=W, height=H, primary_tileset='gTileset_GeneralSnow'), blocks).save(sys.argv[-1])
