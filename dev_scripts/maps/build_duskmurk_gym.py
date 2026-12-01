"""Marley's gym (Duskmurk): an original overgrown hedge maze.

Uses the Celadon gym tile set, but the floor plan is new. Tiles are picked by rules
taken from how the real gym uses each tile (sand edges, bush shadows, wall shading).
Letters: . floor   b bush (its top half is drawn on the tile above)   s sand   f flowers   U/V statue top/bottom
"""
import sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool, hedgegym

PLAN = '''
.............
.bbb.sssss.b.
.....sssss...
.f.bb.sss.bb.
..b...sss...b
.bb.f.sss.f.b
......sss....
.bbbb.....bbb
.f...bbbbb...
.....b...b...
.bbb.....bbb.
.....bbb.....
.f...b.b...f.
..bb.....bb..
sssssssssssss
sssUsssssUsss
sssVsssssVsss
sssssssssssss
sssssssssssss
'''.strip().split('\n')

if __name__ == '__main__':
    import os
    b = hedgegym.build(PLAN)
    if len(sys.argv) > 1:
        maptool.render(maptool.layouts()['LAYOUT_CELADON_CITY_GYM'], b).save(sys.argv[1])
    else:
        os.makedirs('data/layouts/DuskmurkTown_Gym', exist_ok=True)
        maptool.write_blocks('data/layouts/DuskmurkTown_Gym/map.bin', b)
        maptool.write_blocks('data/layouts/DuskmurkTown_Gym/border.bin', [[0x0408, 0x0408], [0x0408, 0x0408]])
