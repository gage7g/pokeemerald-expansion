"""Fixes found by really walking the first three islands in the emulator. Runs last in the rebuild order, safe to run twice.
Every fix looks the thing up first and stops with a message if the map changed under it."""
import json, re, struct
ROOT = 'data/maps/'
LAY = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}


def mapj(n): return json.load(open(ROOT + n + '/map.json'))


def save(n, m):
    with open(ROOT + n + '/map.json', 'w') as f: f.write(json.dumps(m, indent=2, ensure_ascii=False) + '\n')


def solid(n, *cells, off=False):
    """make tiles of a map solid (or walkable again)"""
    l = LAY[mapj(n)['layout']]; p = l['blockdata_filepath']; b = bytearray(open(p, 'rb').read())
    for x, y in cells:
        i = 2 * (y * l['width'] + x); v = struct.unpack_from('<H', b, i)[0]
        struct.pack_into('<H', b, i, v & ~0xc00 if off else v | 0x400)
    open(p, 'wb').write(b)


# The tips of trees can be walked behind: right below a skinny tree that opens a way around it without CUT.
def cut_gaps():
    for n, tree, cells in (('TidemarkRoute1', (6, 33), ((6, 34), (7, 34))), ('TidemarkWoods', (7, 43), ((6, 44), (7, 44))),
                           ('FrostbiteRoute', (46, 52), ((46, 53), (47, 53)))):
        assert any((o['x'], o['y']) == tree and 'CutTree' in o['script'] for o in mapj(n)['object_events']), n + ': the skinny tree moved'
        solid(n, *cells)


# Leaving the Tidemark harbor put you on the door tile, hidden under the roof. Come out one step further, on the pier.
def pier():
    m = mapj('TidemarkTown')
    if len(m['warp_events']) == 8:
        m['warp_events'].append({'x': 34, 'y': 44, 'elevation': 0, 'dest_map': 'MAP_TIDEMARK_TOWN_HARBOR', 'dest_warp_id': '0'})
    assert m['warp_events'][8]['x'] == 34 and m['warp_events'][6]['dest_map'] == 'MAP_TIDEMARK_TOWN_HARBOR'
    save('TidemarkTown', m)
    m = mapj('TidemarkTown_Harbor'); m['warp_events'][0]['dest_warp_id'] = '8'; save('TidemarkTown_Harbor', m)


if __name__ == '__main__':
    cut_gaps()
    pier()
    print('playtest_a: done')
