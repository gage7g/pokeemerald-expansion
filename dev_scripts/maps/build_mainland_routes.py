#!/usr/bin/env python3
"""Shining Helix: the mainland roads out of Lumara City.
  Lumara North Road: a rocky climb north toward Cloud Ridge (rock outcrops, ledges, tall grass).
  Lumara East Road: a lakeside road east toward Drakeshire (ponds, woods, a bridge of planks).
Run from the repo root: python3 dev_scripts/maps/build_mainland_routes.py [--png dir]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m
from terrain import Map, walk, wall, mound


def save(t, name, png):
    blocks = t.build()
    os.makedirs('data/layouts/' + name, exist_ok=True)
    m.write_blocks('data/layouts/%s/map.bin' % name, blocks)
    m.write_blocks('data/layouts/%s/border.bin' % name, [[0x341c, 0x341d], [0x3414, 0x3415]])
    if png:
        m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=t.w, height=t.h), blocks).save('%s/%s.png' % (png, name))


def north(png):
    """36 x 44. South gap x16..19 (Lumara's north road), north gap x16..19 (Cloud Ridge)."""
    t = Map(36, 44)
    t.forest(0, 0, 35, 43)
    for r in [(16, 0, 19, 5), (6, 6, 29, 15), (4, 16, 13, 29), (14, 22, 31, 29), (16, 30, 27, 37), (16, 38, 19, 43)]:
        t.clear_forest(*r)
    t.path(17, 0, 17, 9)
    t.path(9, 9, 17, 9)
    t.path(9, 9, 9, 25)
    t.path(9, 25, 24, 25)
    t.path(24, 25, 24, 27)          # stairs through the ledge at row 28
    t.path(24, 31, 24, 34)
    t.path(17, 34, 24, 34)
    t.path(17, 34, 17, 43)
    mound(t, 20, 7, 6)
    t.ledge(15, 28, 28, gaps=(15, 28), stairs=(24, 25))
    t.tall_grass(20, 12, 28, 14)
    t.tall_grass(5, 17, 7, 28)
    t.tall_grass(27, 23, 31, 26)
    t.forest(16, 22, 19, 23)
    t.tall_grass(18, 30, 22, 32)
    t.cell(21, 33, wall(0x03))
    save(t, 'LumaraNorthRoad', png)


def east(png):
    """50 x 26. West gap rows 18..23 (Lumara's east road at row 21), east gap rows 8..13 (Drakeshire, path row 10)."""
    t = Map(50, 26)
    t.forest(0, 0, 49, 25)
    for r in [(0, 18, 9, 23), (8, 12, 21, 23), (20, 4, 35, 17), (34, 8, 49, 13), (22, 18, 33, 21)]:
        t.clear_forest(*r)
    t.path(0, 21, 13, 21)
    t.path(13, 14, 13, 21)
    t.path(13, 14, 27, 14)
    t.path(27, 10, 27, 14)
    t.path(27, 10, 49, 10)
    t.pond(21, 5, 26, 8)
    t.pond(29, 15, 32, 17)
    t.tall_grass(9, 13, 11, 19)
    t.tall_grass(15, 16, 21, 22)
    t.tall_grass(29, 5, 34, 8)
    t.tall_grass(38, 11, 46, 13)
    t.cell(3, 20, wall(0x03))
    save(t, 'LumaraEastRoad', png)


if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    north(png)
    east(png)
