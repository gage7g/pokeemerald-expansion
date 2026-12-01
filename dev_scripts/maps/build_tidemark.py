#!/usr/bin/env python3
"""Shining Helix: builds the Tidemark Town layout (the starting town on Tidemark Isle).
Buildings are copied from the FRLG Sevii Island maps; the ground is painted by terrain.py.
Run from the repo root: python3 dev_scripts/maps/build_tidemark.py"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk

W, H = 34, 38
L = m.layouts()
ONE, TWO, THREE = L['LAYOUT_ONE_ISLAND'], L['LAYOUT_TWO_ISLAND'], L['LAYOUT_THREE_ISLAND']
PURPLE_HOUSE = m.chunk(THREE, 11, 9, 15, 12)    # door (1, 3)
RED_HOUSE = m.chunk(THREE, 2, 28, 6, 31)       # door (1, 3)
LAB = m.chunk(ONE, 11, 1, 17, 5)               # door (3, 4) (the top row had rock behind the roof)
PC = m.chunk(THREE, 12, 23, 16, 27)            # door (2, 4)
MART = m.chunk(THREE, 16, 9, 19, 12)           # door (2, 3)
GYM = m.chunk(TWO, 37, 6, 41, 9)               # door (2, 3)
HARBOR = m.chunk(TWO, 7, 7, 13, 13)            # warp (3, 1)

t = Map(W, H)
# beach: grass down to vertex row 25, then sand, then the sea with a wavy coast
t.vrect(0, 26, W, H, 'S')   # sand starts under the ledge row (24) and its grass fringe (25)
coast = {}
for x in range(W + 1):
    coast[x] = 31 if x < 6 else 32 if x < 11 else 31 if x < 15 else 30 if x < 23 else 31 if x < 28 else 30
for x in range(W + 1):
    t.vrect(x, coast[x], x, H, 'W')
# a little sand bar out in the water
t.vrect(28, 34, 31, 35, 'S')

# forest border with a gap to the north (future route)
t.forest(0, 0, W - 1, 3)
t.forest(0, 0, 3, 23)
t.forest(W - 4, 0, W - 1, 23)
t.clear_forest(12, 0, 13, 3)

# paths (one cell wide; the edges make them look about two wide)
t.path(12, 0, 12, 11)      # north gap down to the main street
t.path(5, 11, 28, 11)      # main street
t.path(21, 10, 21, 10)     # lab
t.path(6, 10, 6, 10)       # your house
t.path(27, 10, 27, 10)     # red house
t.path(12, 12, 12, 20)     # center, down to the lower street
t.path(5, 20, 28, 20)      # lower street
t.path(7, 19, 7, 19)       # Pokemon Center
t.path(17, 19, 17, 19)     # Mart
t.path(24, 19, 24, 19)     # Gym
t.path(17, 21, 17, 23)     # down to the stairs

# buildings
t.stamp(PURPLE_HOUSE, 5, 6)   # your house, door (6, 9)
t.stamp(LAB, 18, 5)           # Professor Almond's lab, door (21, 9)
t.stamp(RED_HOUSE, 26, 6)     # neighbor, door (27, 9)
t.stamp(PC, 5, 14)            # Pokemon Center, door (7, 18)
t.stamp(MART, 15, 15)         # Poke Mart, door (17, 18)
t.stamp(GYM, 22, 15)          # Gym (Brooks, Water), door (24, 18)
t.stamp(HARBOR, 15, 30, water_to_sea=True)  # ferry harbor, warp (18, 31)

# a ledge down to the beach (one way), with stairs where the path goes down
t.ledge(0, W - 1, 24, stairs=(17, 18))

# decorations: flowers and bushes
FLOWER, BUSH = 0x04, 0x05
for (x, y) in [(4, 7), (4, 8), (11, 7), (11, 8), (25, 13), (26, 13), (9, 13), (10, 13), (20, 17), (21, 17), (10, 22)]:
    t.cell(x, y, walk(FLOWER))
for (x, y) in [(16, 6), (16, 8), (14, 14), (14, 16), (28, 16), (28, 17), (5, 22), (29, 22)]:
    t.cell(x, y, 0x3400 | BUSH)
# signs
SIGN = 0x03
for (x, y) in [(11, 10), (19, 22), (23, 10)]:
    t.cell(x, y, 0x3400 | SIGN)

blocks = t.build()
os.makedirs('data/layouts/TidemarkTown', exist_ok=True)
m.write_blocks('data/layouts/TidemarkTown/map.bin', blocks)
# border: sea
m.write_blocks('data/layouts/TidemarkTown/border.bin', [[0x112b, 0x112b], [0x112b, 0x112b]])
lay = dict(ONE, id='LAYOUT_TIDEMARK_TOWN', name='TidemarkTown_Layout', width=W, height=H,
           border_filepath='data/layouts/TidemarkTown/border.bin', blockdata_filepath='data/layouts/TidemarkTown/map.bin')
if '--png' in sys.argv:
    m.render(lay, blocks).save(sys.argv[-1])
