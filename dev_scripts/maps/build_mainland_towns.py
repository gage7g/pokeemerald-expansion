#!/usr/bin/env python3
"""Shining Helix: the mainland towns past Lumara.
  Cloud Ridge: a mountain town of rock outcrops and terraces; gym 6 (Tobias) is the old dojo.
  Drakeshire: the dragon clan's town by the sanctuary lake; gym 7 (Venessa) is the great hall.
Run from the repo root: python3 dev_scripts/maps/build_mainland_towns.py [--png dir]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound

L = m.layouts()
S, ONE, THREE = L['LAYOUT_SAFFRON_CITY'], L['LAYOUT_ONE_ISLAND'], L['LAYOUT_THREE_ISLAND']


def save(t, name, png, ref):
    blocks = t.build()
    os.makedirs('data/layouts/' + name, exist_ok=True)
    m.write_blocks('data/layouts/%s/map.bin' % name, blocks)
    m.write_blocks('data/layouts/%s/border.bin' % name, [[0x341c, 0x341d], [0x3414, 0x3415]])
    if png:
        m.render(dict(ref, width=t.w, height=t.h), blocks).save('%s/%s.png' % (png, name))


def cloud_ridge(png):
    """40 x 36. South gap x16..19 (from Lumara North Road)."""
    DOJO = m.chunk(S, 37, 8, 42, 12)     # door (3, 4)
    PC = m.chunk(S, 22, 34, 26, 38)      # door (2, 4)
    MART = m.chunk(S, 38, 18, 41, 21)    # door (2, 3)
    HOUSE = m.chunk(S, 21, 10, 24, 14)   # door (1, 4)
    t = Map(40, 36)
    t.forest(0, 0, 39, 35)
    for r in [(4, 4, 35, 31), (16, 32, 19, 35)]:
        t.clear_forest(*r)
    # the high terrace (north) and the lower town, split by a ledge with stairs
    t.ledge(4, 35, 16, gaps=(4, 35), stairs=(17, 18))
    t.path(17, 19, 17, 35)               # up from the south road to the stairs
    t.path(17, 11, 17, 15)
    t.path(8, 11, 31, 11)
    t.path(8, 22, 30, 22)
    t.path(9, 22, 9, 26)
    t.path(28, 22, 28, 26)
    t.stamp(DOJO, 15, 6)                 # Tobias's gym (old dojo), door (18, 10)
    mound(t, 5, 5, 7)
    mound(t, 26, 5, 8)
    t.stamp(PC, 7, 22 + 1)               # Pokemon Center, door (9, 27)
    t.stamp(MART, 26, 24)                # Mart, door (28, 27)
    t.stamp(HOUSE, 12, 23)               # house, door (13, 27)
    t.stamp(HOUSE, 21, 23)               # house, door (22, 27)
    t.path(13, 22, 13, 26)
    t.path(22, 22, 22, 26)
    t.path(9, 28, 28, 28)                # lower street in front of the doors
    t.tall_grass(5, 12, 12, 14)
    t.tall_grass(23, 12, 34, 14)
    t.cell(20, 10, wall(0x03))           # gym sign
    t.cell(19, 30, wall(0x03))           # town sign
    save(t, 'CloudRidge', png, S)


def drakeshire(png):
    """44 x 30. West gap rows 8..13 (from Lumara East Road, path row 10)."""
    RED = m.chunk(THREE, 2, 28, 6, 31)   # long red-roof house, door (1, 3)
    HALL = [r[:3] + [r[2]] * 4 + r[3:] for r in RED]   # stretched into a 9-wide great hall, door (1, 3)
    PC = m.chunk(THREE, 12, 23, 16, 27)  # door (2, 4)
    MART = m.chunk(THREE, 16, 9, 19, 12)  # door (2, 3)
    HOUSE_A = m.chunk(THREE, 11, 9, 15, 12)  # door (1, 3)
    HOUSE_B = m.chunk(THREE, 2, 28, 6, 31)   # door (1, 3)
    t = Map(44, 30)
    t.forest(0, 0, 43, 29)
    for r in [(0, 8, 5, 13), (4, 2, 39, 25)]:
        t.clear_forest(*r)
    t.path(0, 10, 30, 10)
    t.path(30, 6, 30, 10)
    t.path(14, 10, 14, 19)
    t.path(10, 19, 34, 19)
    t.stamp(HALL, 29, 3)                 # Venessa's great hall, door (30, 6)
    t.stamp(PC, 8, 12)                   # Pokemon Center, door (10, 16)
    t.stamp(MART, 17, 13)                # Mart, door (19, 16)
    t.stamp(HOUSE_A, 23, 15)             # house, door (24, 18)
    t.path(10, 16, 10, 19)
    t.path(19, 16, 19, 18)
    t.pond(28, 13, 38, 23)               # the sanctuary lake
    t.forest(6, 2, 9, 5)
    t.forest(16, 2, 19, 5)
    t.tall_grass(16, 21, 26, 24)
    t.cell(32, 7, wall(0x03))            # gym sign
    t.cell(6, 9, wall(0x03))             # town sign
    save(t, 'Drakeshire', png, THREE)


if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    cloud_ridge(png)
    drakeshire(png)
