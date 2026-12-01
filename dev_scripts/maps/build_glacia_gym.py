"""Gideon's gym (Glacia City): a frozen garden spiral on the ice recolor of the Celadon gym tiles.
Letters: . floor   b frozen bush   s packed snow   f frost flowers   U/V statue top/bottom"""
import os, sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool, hedgegym

PLAN = '''
...............
.bbbbbb.bbbbbb.
.b...........b.
.b.bbbbbbbbb.b.
.b.b.sssss.b.b.
.b.b.sssss.b.b.
.b.b.sssss.b.b.
.b.b.......b.b.
.b.bbbb.bbbb.b.
.b...........b.
.bbbbbbb.bbbbb.
...............
.f.bbb...bbb.f.
...............
sssssssssssssss
sssUsssssssUsss
sssVsssssssVsss
sssssssssssssss
sssssssssssssss
'''.strip('\n').split('\n')

if __name__ == '__main__':
    b = hedgegym.build(PLAN)
    W, H = len(b[0]), len(b)
    if len(sys.argv) > 1:
        maptool.render(dict(maptool.layouts()['LAYOUT_CELADON_CITY_GYM'], secondary_tileset='gTileset_CeladonGymIce'), b).save(sys.argv[1])
    else:
        os.makedirs('data/layouts/GlaciaCity_Gym', exist_ok=True)
        maptool.write_blocks('data/layouts/GlaciaCity_Gym/map.bin', b)
        maptool.write_blocks('data/layouts/GlaciaCity_Gym/border.bin', [[0x0408, 0x0408], [0x0408, 0x0408]])
    print(W, H)
