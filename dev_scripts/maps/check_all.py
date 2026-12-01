#!/usr/bin/env python3
"""Shining Helix: checks every new-region outdoor map: tile pairs against FRLG's own maps, the joins
between connected maps, and that every person/item stands on a walkable tile. Run from the repo root."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m, validate as v

MAPS = ['TidemarkTown', 'TidemarkRoute1', 'TidemarkWoods', 'TidemarkPoint', 'DuskmurkTown', 'DuskmurkMarsh']
V, H = v.pairs()
L = m.layouts()
ok = True

def ignorable(a, c):
    return a >= 0x280 or c >= 0x280 or 0x89 in (a, c) or c in (0x1c5, 0x1c6, 0x1c7) or (a, c) == (0xdb, 0xb1) \
        or (0x12b in (a, c) and max(a, c) >= 0x280)

for name in MAPS:
    mj = json.load(open('data/maps/%s/map.json' % name))
    lay = L[mj['layout']]
    bad = [b for b in v.check(lay, V, H) if not ignorable(b[3], b[4])]
    blocks = m.read_blocks(lay)
    blocked = [(o['x'], o['y'], o['graphics_id']) for o in mj['object_events']
               if blocks[o['y']][o['x']] & 0xC00 and 'LIGHTHOUSE' not in o['graphics_id']]
    print('%-16s %2d tile problems, %d people/items on blocked tiles' % (name, len(bad), len(blocked)),
          [(x, y, d, hex(a), hex(c)) for x, y, d, a, c in bad[:6]], blocked)
    ok &= not bad and not blocked
    for c in mj.get('connections', []):
        other = c['map'].replace('MAP_', '')
        oname = next((n for n in MAPS if json.load(open('data/maps/%s/map.json' % n))['id'] == c['map']), None)
        if not oname:
            continue
        olay = L[json.load(open('data/maps/%s/map.json' % oname))['layout']]
        if c['direction'] == 'up':
            j = v.check_seam(olay, lay, -c['offset'], V)
        elif c['direction'] == 'left':
            j = v.check_seam_h(olay, lay, -c['offset'], H)
        else:
            continue
        print('   join %s/%s: %s' % (oname, name, 'ok' if not j else j))
        ok &= not j
print('ALL GOOD' if ok else 'PROBLEMS FOUND')
