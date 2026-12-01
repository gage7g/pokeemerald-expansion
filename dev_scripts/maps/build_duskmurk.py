#!/usr/bin/env python3
"""Shining Helix: Duskmurk Town on Gloamreach (island 2), a swamp town built on little islands
in the marsh water, joined by wooden boardwalks. Gym 2 (Marley) is on the north island.
Run from the repo root: python3 dev_scripts/maps/build_duskmurk.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall

W, H = 40, 49
L = m.layouts()
ONE, TWO, THREE = L['LAYOUT_ONE_ISLAND'], L['LAYOUT_TWO_ISLAND'], L['LAYOUT_THREE_ISLAND']
PURPLE_HOUSE = m.chunk(THREE, 11, 9, 15, 12)   # door (1, 3)
RED_HOUSE = m.chunk(THREE, 2, 28, 6, 31)       # door (1, 3)
BIG = m.chunk(ONE, 11, 1, 17, 5)               # door (3, 4)
PC = m.chunk(THREE, 12, 23, 16, 27)            # door (2, 4)
MART = m.chunk(THREE, 16, 9, 19, 12)           # door (2, 3)
HARBOR = m.chunk(TWO, 7, 7, 13, 13)            # warp (3, 1)

ISLANDS = [(0, 0, 40, 5),     # the marsh shore along the top (forest, the way north)
           (12, 0, 28, 12),   # north: the gym
           (4, 17, 36, 29),   # middle: Pokemon Center, Mart, houses
           (3, 34, 14, 40),   # south-west: a house and the harbor pier
           (24, 34, 37, 40)]  # south-east: a house
t = Map(W, H)
for y in range(H + 1):
    for x in range(W + 1):
        v = 'W'
        for (x0, y0, x1, y1) in ISLANDS:
            if x0 <= x <= x1 and y0 <= y <= y1:
                v = 'G'
                break
            if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1 and v == 'W':
                v = 'S'
        t.V[y][x] = v

def boardwalk(x0, y0, y1):
    """A 3-wide wooden boardwalk going down over the water (cells x0..x0+2, rows y0..y1)."""
    for y in range(y0, y1 + 1):
        t.cell(x0, y, walk(0x1c5)); t.cell(x0 + 1, y, walk(0x1c6)); t.cell(x0 + 2, y, walk(0x1c7))

boardwalk(19, 12, 17)    # north <-> middle
boardwalk(8, 29, 34)     # middle <-> south-west
boardwalk(29, 29, 34)    # middle <-> south-east

# trees on the islands
t.forest(0, 0, W - 1, 3)
t.clear_forest(18, 0, 21, 3)     # the way north to Duskmurk Marsh
t.forest(6, 19, 9, 20)
t.forest(30, 19, 33, 20)
t.forest(32, 36, 35, 37)

# paths
t.path(20, 0, 20, 11)
t.path(20, 18, 20, 23)
t.path(9, 23, 31, 23)
t.path(9, 24, 9, 28)
t.path(30, 24, 30, 28)

# buildings
t.stamp(BIG, 17, 4)              # Duskmurk Gym, door (20, 8)
t.stamp(PC, 11, 18)              # Pokemon Center, door (13, 22)
t.stamp(MART, 24, 19)            # Mart, door (26, 22)
t.stamp(PURPLE_HOUSE, 14, 25)    # house, door (15, 28)
t.stamp(RED_HOUSE, 25, 35)       # house, door (26, 38)
t.stamp(HARBOR, 4, 42, water_to_sea=True)   # harbor, warp (7, 43)

t.pond(22, 25, 26, 28)
t.tall_grass(32, 24, 34, 27)
t.tall_grass(4, 35, 9, 37)

t.cell(22, 10, wall(0x03))       # town sign

blocks = t.build()
os.makedirs('data/layouts/DuskmurkTown', exist_ok=True)
m.write_blocks('data/layouts/DuskmurkTown/map.bin', blocks)
m.write_blocks('data/layouts/DuskmurkTown/border.bin', [[0x112b, 0x112b], [0x112b, 0x112b]])
if '--png' in sys.argv:
    m.render(dict(ONE, width=W, height=H), blocks).save(sys.argv[-1])
