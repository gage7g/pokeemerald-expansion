"""Gloamreach Tunnel: the rock passage from Duskmurk Marsh to Hollowed Canyon (Rock Tunnel tiles).
Exit at (5, 14) goes back to the marsh, exit at (21, 14) comes out in the canyon."""
import os, sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool, cave

PLAN = '''
...........................
...........................
..........ooooo............
.........oooooooo..........
....oooooooorooooo.........
...oooooo....oooooo........
...ooooo......oooooo.......
...ooooo.......ooooo..ooo..
...ooco........oooooooooo..
...oooo.........ooocoooooo.
....ooo.........ooooooooo..
....ooo.............ooooo..
...ooooo............ooooo..
...ooooo............ooooo..
....oXoo.............oXoo..
...........................
'''.strip('\n').split('\n')

if __name__ == '__main__':
    b, err = cave.build(PLAN)
    assert not err, err
    if len(sys.argv) > 1:
        maptool.render(maptool.layouts()[cave.SRC], b).save(sys.argv[1])
    else:
        os.makedirs('data/layouts/GloamreachTunnel', exist_ok=True)
        maptool.write_blocks('data/layouts/GloamreachTunnel/map.bin', b)
        maptool.write_blocks('data/layouts/GloamreachTunnel/border.bin', [[b[0][0]] * 2] * 2)
    print(len(b[0]), len(b))
