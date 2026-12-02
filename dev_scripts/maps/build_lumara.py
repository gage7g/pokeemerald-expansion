#!/usr/bin/env python3
"""Shining Helix: Lumara City, the mainland hub. Helix Corporation's tower stands in the middle,
gym 5 (Royce, Electric) to the south-east, the sealed old Victory Road rock in the north-west,
the ferry pier on the beach, and roads north (Cloud Ridge) and east (Drakeshire).
Run from the repo root: python3 dev_scripts/maps/build_lumara.py [--png out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound

W, H = 50, 46
L = m.layouts()
S = L['LAYOUT_SAFFRON_CITY']
TOWER = m.chunk(S, 29, 16, 37, 30)   # door (4, 14)
PC = m.chunk(S, 22, 34, 26, 38)      # door (2, 4)
MART = m.chunk(S, 38, 18, 41, 21)    # door (2, 3)
GYM = m.chunk(S, 43, 8, 49, 12)      # door (3, 4)
HOUSE = m.chunk(S, 21, 10, 24, 14)   # door (1, 4)

t = Map(W, H)
t.vrect(0, 37, W, H, 'S')
t.vrect(0, 39, W, H, 'W')

t.forest(0, 0, W - 1, 3)
t.clear_forest(30, 0, 33, 3)         # road north to Cloud Ridge
t.forest(0, 4, 3, 33)
t.forest(46, 4, W - 1, 17)           # road east leaves between rows 18 and 23
t.forest(46, 24, W - 1, 33)

t.path(31, 0, 31, 21)                # north road
t.path(6, 21, 49, 21)                # main avenue, out east
t.path(24, 21, 24, 21)
t.path(31, 21, 31, 33)               # down to the pier
t.path(8, 9, 8, 21)                  # to the sealed rock
t.path(10, 26, 10, 26)
t.path(16, 26, 16, 26)
t.path(9, 22, 9, 25)
t.path(16, 22, 16, 25)
t.path(37, 22, 37, 28)
t.path(13, 15, 13, 21)
t.path(39, 15, 39, 21)

mound(t, 5, 5, 7, cave=8)            # the old Victory Road, sealed; mouth (8, 8)
t.stamp(TOWER, 20, 6)                # Helix tower, door (24, 20)
t.stamp(GYM, 34, 24)                 # Royce's gym, door (37, 28)
t.stamp(PC, 8, 22)                   # Pokemon Center, door (10, 26)
t.stamp(MART, 14, 23)                # Mart, door (16, 26)
t.stamp(HOUSE, 12, 11)               # house, door (13, 15)
t.stamp(HOUSE, 38, 11)               # house, door (39, 15)

for y in range(37, 44):              # the ferry pier
    t.cell(30, y, walk(0x1c5)); t.cell(31, y, walk(0x1c6)); t.cell(32, y, walk(0x1c7))

t.pond(12, 29, 17, 33)
t.forest(36, 4, 39, 7)
t.forest(40, 30, 45, 33)
t.tall_grass(4, 34, 9, 35)
t.tall_grass(19, 28, 23, 33)

t.cell(33, 20, wall(0x03))           # city sign
t.cell(10, 9, wall(0x03))            # sign at the sealed rock
t.cell(39, 28, wall(0x03))           # gym sign

blocks = t.build()
os.makedirs('data/layouts/LumaraCity', exist_ok=True)
m.write_blocks('data/layouts/LumaraCity/map.bin', blocks)
m.write_blocks('data/layouts/LumaraCity/border.bin', [[0x341c, 0x341d], [0x3414, 0x3415]])
if '--png' in sys.argv:
    m.render(dict(S, width=W, height=H), blocks).save(sys.argv[-1])
