"""Shining Helix: gym rooms 5-7 (all new floor plans).
  Lumara (Royce, Electric): a lightning-bolt hedge maze on the steel recolor of the Celadon gym tiles.
  Cloud Ridge (Tobias, Psychic/Fighting): a pool of violet water with a new walkway maze (Cerulean gym tiles).
  Drakeshire (Venessa, Dragon): a scaled hall of ember hedges.
Run from the repo root: python3 dev_scripts/maps/build_mainland_gyms.py [--png dir]"""
import os, sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool, hedgegym
import build_tidemark_gym as pool

ROYCE = '''
...............
.....sssss.....
.....sssss.....
...............
.bbbbbbb.bbbbb.
.b...........b.
.b.bbbbbbbbb...
.b.........b.b.
.bbbbbbbbb.b.b.
...........b...
.bbbbb.bbbbbbb.
...............
.f...bbbbb...f.
...............
sssssssssssssss
sssUsssssssUsss
sssVsssssssVsss
sssssssssssssss
sssssssssssssss
'''.strip('\n').split('\n')

VENESSA = '''
...............
...bb.sss.bb...
...bb.sss.bb...
...............
.b.b.b...b.b.b.
...............
.bb.bbbbbbb.bb.
...............
.b.b.b.b.b.b.b.
...............
.bbbbb...bbbbb.
.....b...b.....
.f...........f.
...............
sssssssssssssss
sssUsssssssUsss
sssVsssssssVsss
sssssssssssssss
sssssssssssssss
'''.strip('\n').split('\n')


def tobias_walkways():
    w = set()
    def h(x0, x1, y):
        w.update((x, y) for x in range(x0, x1 + 1))
    def v(x, y0, y1):
        w.update((x, y) for y in range(y0, y1 + 1))
    C = pool.C
    h(4, C - 2, 7)              # left of the platform
    v(4, 7, 11)
    h(4, 8, 11)
    v(8, 11, 13)
    h(8, 13, 13)                # long middle walk
    h(C + 2, 13, 7)             # right of the platform: dead end down to a spur
    v(13, 7, 9)
    h(10, 13, 9)
    v(13, 13, 15)
    h(6, 13, 15)
    v(6, 15, 17)
    h(6, C + 1, 17)
    v(C + 1, 17, pool.LAND - 1)
    return w


def save(name, b, ref_layout, secondary, png):
    if png:
        maptool.render(dict(maptool.layouts()[ref_layout], secondary_tileset=secondary), b).save('%s/%s.png' % (png, name))
    else:
        os.makedirs('data/layouts/' + name, exist_ok=True)
        maptool.write_blocks('data/layouts/%s/map.bin' % name, b)
        maptool.write_blocks('data/layouts/%s/border.bin' % name, [[b[-1][0]] * 2] * 2)


if __name__ == '__main__':
    png = sys.argv[sys.argv.index('--png') + 1] if '--png' in sys.argv else None
    save('LumaraCity_Gym', hedgegym.build(ROYCE), 'LAYOUT_CELADON_CITY_GYM', 'gTileset_CeladonGymSteel', png)
    save('Drakeshire_Gym', hedgegym.build(VENESSA), 'LAYOUT_CELADON_CITY_GYM', 'gTileset_CeladonGymEmber', png)
    save('CloudRidge_Gym', pool.build(tobias_walkways()), 'LAYOUT_CERULEAN_CITY_GYM', 'gTileset_CeruleanGymPsychic', png)
