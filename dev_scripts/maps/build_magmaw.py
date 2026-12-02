#!/usr/bin/env python3
"""Shining Helix: Magmaw (island 5), the volcano. Outdoor island (ash recolor) with the dock in the
south, Pyro Cave in the west rock and the Helix hideout in the big rock at the top; plus both caves
(lava recolor of the Rock Tunnel tiles). Run from the repo root: python3 dev_scripts/maps/build_magmaw.py [--png dir]"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m, cave
from terrain import Map, walk, wall, mound

PYRO = '''
............................
............................
..oooo.............oooooo...
.oooooo...........oooooooo..
.ooroooo.........oooocoooo..
..oooooooo......ooooooooo...
....ooooooooooooooooooo.....
.....ooooooooooooooooo......
......ooooooo..oooooo.......
......ooooooo..oooooo.......
.....ooocooooooooooooo......
.....oooooooooooooroooo.....
......oooooo.....oooooo.....
.......oooo.......oooo......
.......ooXo.................
............................
'''.strip('\n').split('\n')

HIDEOUT = '''
..................................
..............oooooo..............
.............oooooooo.............
.............oooooooo.............
..............oooooo..............
...............oooo...............
..oooooo.......oooo.......oooooo..
.oooooooo......oooo......oooooooo.
.oooroooooooooooooooooooooooorooo.
.oooooooooooooooooooooooooooooooo.
..oooooo.......oooo.......oooooo..
...oooo........oooo........oooo...
...oooo.......oooooo.......oooo...
...oooooooooooooooooooooooooooo...
....oooooooooooooooooooooooooo....
..............oooooo..............
..............oooooo..............
..............ooXooo..............
..................................
'''.strip('\n').split('\n')


def island(png):
    W, H = 40, 40
    t = Map(W, H)
    for y in range(H + 1):
        for x in range(W + 1):
            t.V[y][x] = 'W'
    for r in [(8, 1, 31, 36), (4, 3, 35, 34), (2, 6, 37, 31)]:      # a rounded coast
        t.vrect(*r, 'S')
    for r in [(10, 3, 29, 34), (6, 5, 33, 32), (4, 8, 35, 29)]:
        t.vrect(*r, 'G')
    t.forest(8, 8, 11, 13)
    t.forest(28, 8, 31, 13)
    mound(t, 14, 4, 12, cave=20)        # Helix hideout, mouth (20, 7)
    mound(t, 5, 16, 7, cave=8)          # Pyro Cave, mouth (8, 19)
    mound(t, 27, 15, 7)
    t.path(20, 8, 20, 30)
    t.path(8, 20, 20, 20)
    t.ledge(22, 34, 24, gaps=(22, 34))
    t.tall_grass(24, 25, 33, 27)
    t.tall_grass(5, 23, 15, 27)
    for y in range(H - 5, H - 1):       # the dock
        t.cell(19, y, walk(0x1c5)); t.cell(20, y, walk(0x1c6)); t.cell(21, y, walk(0x1c7))
    blocks = t.build()
    os.makedirs('data/layouts/Magmaw', exist_ok=True)
    m.write_blocks('data/layouts/Magmaw/map.bin', blocks)
    m.write_blocks('data/layouts/Magmaw/border.bin', [[0x112b, 0x112b], [0x112b, 0x112b]])
    if png:
        m.render(dict(m.layouts()['LAYOUT_ONE_ISLAND'], width=W, height=H, primary_tileset='gTileset_GeneralCanyon'), blocks).save(png + '/Magmaw.png')


def caves(png):
    for name, plan in (('PyroCave', PYRO), ('Magmaw_Hideout', HIDEOUT)):
        b, err = cave.build(plan)
        assert not err, (name, err)
        if png:
            m.render(dict(m.layouts()[cave.SRC], secondary_tileset='gTileset_RockTunnelLava'), b).save('%s/%s.png' % (png, name))
        else:
            os.makedirs('data/layouts/' + name, exist_ok=True)
            m.write_blocks('data/layouts/%s/map.bin' % name, b)
            m.write_blocks('data/layouts/%s/border.bin' % name, [[b[0][0]] * 2] * 2)
        print(name, len(b[0]), len(b))


if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    island(png)
    caves(png)
