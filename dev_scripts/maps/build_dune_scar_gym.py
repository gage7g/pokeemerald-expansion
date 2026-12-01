"""Apollo's gym (Dune Scar): a zig-zag of dry scrub rows on the desert recolor of the Celadon gym tiles.
Letters: . floor   b scrub   s sand   f desert flowers   U/V statue top/bottom"""
import os, sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool, hedgegym

PLAN = '''
...............
....sssssss....
....sssssss....
...............
.bbbbbbbbbbb...
.f.............
...bbbbbbbbbbb.
............f..
.bbbbbbbbbbb...
.f.............
...bbbbbbbbbbb.
............f..
.bbbbbbbbbbb...
...............
sssssssssssssss
sssUsssssssUsss
sssVsssssssVsss
sssssssssssssss
sssssssssssssss
'''.strip('\n').split('\n')

if __name__ == '__main__':
    b = hedgegym.build(PLAN)
    if len(sys.argv) > 1:
        maptool.render(dict(maptool.layouts()['LAYOUT_CELADON_CITY_GYM'], secondary_tileset='gTileset_CeladonGymDesert'), b).save(sys.argv[1])
    else:
        os.makedirs('data/layouts/DuneScar_Gym', exist_ok=True)
        maptool.write_blocks('data/layouts/DuneScar_Gym/map.bin', b)
        maptool.write_blocks('data/layouts/DuneScar_Gym/border.bin', [[0x0408, 0x0408], [0x0408, 0x0408]])
    print(len(b[0]), len(b))
