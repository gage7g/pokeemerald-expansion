#!/usr/bin/env python3
"""Shining Helix: checks every new-region outdoor map: tile pairs against FRLG's own maps, the joins
between connected maps, and that every person/item stands on a walkable tile. Run from the repo root."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m, validate as v

MAPS = ['TidemarkTown', 'TidemarkRoute1', 'TidemarkWoods', 'TidemarkPoint', 'DuskmurkTown', 'DuskmurkMarsh', 'HollowedCanyon', 'GlaciaCity', 'FrostbiteRoute', 'DuneScar', 'DuneScarDesert', 'LumaraCity', 'LumaraNorthRoad', 'LumaraEastRoad', 'CloudRidge', 'Drakeshire', 'Magmaw']
V, H = v.pairs()
L = m.layouts()
ok = True

def ignorable(a, c):
    return a >= 0x280 or c >= 0x280 or 0x89 in (a, c) or c in (0x1c5, 0x1c6, 0x1c7) or (a, c) == (0xdb, 0xb1) \
        or (0x12b in (a, c) and max(a, c) >= 0x280) \
        or (a in (0x1c5, 0x1c6, 0x1c7) and c == 0x12b)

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

ROOMS = ['DuskmurkTown_Gym', 'TidemarkWoods_Cave', 'TidemarkTown_Gym', 'GloamreachTunnel', 'HollowedCanyon_DigSite', 'GlaciaCity_Gym', 'FrostbiteCavern', 'DuneScar_Gym', 'AegisRuins', 'LumaraCity_Gym', 'CloudRidge_Gym', 'Drakeshire_Gym', 'PyroCave', 'Magmaw_Hideout']


def unreachable(name):
    """People/items nobody can walk up to, starting from the first warp."""
    mj = json.load(open('data/maps/%s/map.json' % name))
    b = m.read_blocks(L[mj['layout']])
    h, w = len(b), len(b[0])
    people = {(o['x'], o['y']) for o in mj['object_events']}
    start = [(e['x'], e['y']) for e in mj['warp_events'][:1]]
    if not start:  # routes: start from any open tile on the map edge
        start = [(x, y) for y in range(h) for x in range(w) if (x in (0, w - 1) or y in (0, h - 1)) and not b[y][x] & 0xC00]
    seen, todo = set(start), list(start)
    while todo:
        x, y = todo.pop()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and not b[ny][nx] & 0xC00 and (nx, ny) not in people:
                seen.add((nx, ny))
                todo.append((nx, ny))
    return [p for p in people if not any(q in seen for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)))]


for name in ROOMS:
    mj = json.load(open('data/maps/%s/map.json' % name))
    blocks = m.read_blocks(L[mj['layout']])
    blocked = [(o['x'], o['y'], o['graphics_id']) for o in mj['object_events'] if blocks[o['y']][o['x']] & 0xC00
               and 'SWIMMER' not in o['graphics_id']]
    if blocked:
        print('%-16s people/items on blocked tiles' % name, blocked)
        ok = False

for name in MAPS + ROOMS:
    u = unreachable(name)
    print('%-16s %d people/items you cannot reach' % (name, len(u)), u)
    ok &= not u
print('ALL GOOD' if ok else 'PROBLEMS FOUND')
