#!/usr/bin/env python3
"""Shining Helix: original rooms for our towns: Pokemon Centers, Marts, harbors, every house, the player's house and the lab.

  python3 dev_scripts/gen4/rooms.py             build everything, then check it
  python3 dev_scripts/gen4/rooms.py check       only check
  python3 dev_scripts/gen4/rooms.py sheets DIR  contact sheets of all rooms

Run from the repo root, after the make_*_maps.py / maps_*.py scripts (those put FireRed's rooms back). Safe to run again.
The kit is in roomkit.py, the floor plans in rooms_plans.py, the furniture list in roomprops.py, the hand-drawn pieces in roomart.py.
"""
import json, os, struct, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import maptool, roomkit as K, roomprops, roomart
from roomkit import Room, TileSet, hsv

SETS = {}        # name -> TileSet
MAPS = {}        # map folder name -> dict(room, people, warps, set variant)


def tileset(name, folder, **kw):
    SETS[name] = TileSet('Room' + name, 'room_' + folder, **kw)
    return SETS[name]


def put(mapname, room, ts, variant='', people=None, exits=None, keep_layout=False):
    """people: {person number: (x, y) or (x, y, movement)}; exits: {warp number: (x, y)}."""
    if room not in ts.rooms: ts.rooms.append(room)
    MAPS[mapname] = dict(room=room, ts=ts, variant=variant, people=people or {}, exits=exits or {}, keep=keep_layout)


def house(mapname, r, x, people):
    """A house of its own: one door at the bottom, its own tile set."""
    r.mat(x)
    folder = mapname.lower().replace('city_', '_').replace('town_', '_')
    put(mapname, r, tileset(mapname.replace('_', ''), folder), people=people, exits={0: (x, r.H - 2)})
    return r


exec(open('dev_scripts/gen4/rooms_plans.py').read())


# ------------------------------------------------------------------------------------------------ writing
def layout_id(mapname, m):
    r = m['room']
    if m['keep']: return r.layout
    return 'LAYOUT_ROOM_' + r.layout + ('_' + m['variant'].upper() if m['variant'] else '')


def apply():
    for t in SETS.values(): t.build().write()
    lj = json.load(open('data/layouts/layouts.json'))
    rows = {l.get('id'): l for l in lj['layouts']}
    for name, m in MAPS.items():
        r, ts, lid = m['room'], m['ts'], layout_id(name, m)
        prim = 'gTileset_' + K.SETS[ts.prim]
        sec = 'gTileset_GenericBuilding1' if ts.stock else 'gTileset_%s%s' % (ts.name, m['variant'])
        if lid in rows:
            l = rows[lid]
            l.update(width=r.W, height=r.H, primary_tileset=prim, secondary_tileset=sec)
        else:
            tidy = 'Room_' + ''.join(w.capitalize() for w in lid[len('LAYOUT_ROOM_'):].split('_'))
            d = 'data/layouts/%s_Frlg' % tidy
            l = {'id': lid, 'name': tidy + '_Layout', 'width': r.W, 'height': r.H, 'border_width': 2, 'border_height': 2, 'primary_tileset': prim,
                 'secondary_tileset': sec, 'border_filepath': d + '/border.bin', 'blockdata_filepath': d + '/map.bin', 'layout_version': 'frlg'}
            lj['layouts'].append(l)
            rows[lid] = l
        os.makedirs(os.path.dirname(l['blockdata_filepath']), exist_ok=True)
        maptool.write_blocks(l['blockdata_filepath'], r.blocks)
        if not m['keep']:
            open(l['border_filepath'], 'wb').write(struct.pack('<4H', *(getattr(r, 'border', None) or [0x408] * 4)))
        p = 'data/maps/%s/map.json' % name
        mj = json.load(open(p))
        mj['layout'] = lid
        for i, pos in m['people'].items():
            o = mj['object_events'][i]
            o['x'], o['y'] = pos[:2]
            if len(pos) > 2: o['movement_type'] = 'MOVEMENT_TYPE_' + pos[2]
        for i, (x, y) in m['exits'].items():
            mj['warp_events'][i]['x'], mj['warp_events'][i]['y'] = x, y
        json.dump(mj, open(p, 'w'), indent=2)
        open(p, 'a').write('\n')
    json.dump(lj, open('data/layouts/layouts.json', 'w'), indent=2)
    open('data/layouts/layouts.json', 'a').write('\n')
    maptool.TILESET_DIRS.clear()


# ------------------------------------------------------------------------------------------------ checks
def behaviours():
    import re
    names = re.findall(r'^\s+(MB_\w+)', open('include/constants/metatile_behaviors.h').read(), re.M)
    return names


def check():
    names, bad = behaviours(), []
    L = maptool.layouts()
    for name in MAPS:
        mj = json.load(open('data/maps/%s/map.json' % name))
        lay = L[mj['layout']]
        b = maptool.read_blocks(lay)
        h, w = len(b), len(b[0])
        p, s = maptool.Tileset(lay['primary_tileset']), maptool.Tileset(lay['secondary_tileset'])
        mb = lambda x, y: names[(p.attrs[b[y][x] & 0x3ff] if b[y][x] & 0x3ff < 640 else s.attrs[(b[y][x] & 0x3ff) - 640]) & 0x1ff]
        err = lambda *a: bad.append((name,) + a)
        solid = lambda x, y: not (0 <= x < w and 0 <= y < h) or bool(b[y][x] & 0xc00) or 'WATER' in mb(x, y)
        for row in b:
            for v in row:
                k = v & 0x3ff
                if k >= 640 and k - 640 >= len(s.metatiles): err('tile that does not exist', hex(k))
        for (x, y), c in MAPS[name]['room'].cells.items():
            if c.fixed is None and not c.block and not c.names and any(q[1] for q in c.q) and not c.attr & K.UNDER: err('floor or rug drawn over the player', (x, y))
        boat = [(o['x'], o['y']) for o in mj['object_events'] if 'SEAGALLOP' in o['graphics_id']]
        people = {}
        for i, o in enumerate(mj['object_events']):
            q = o['x'], o['y']
            if q in boat: continue
            people[q] = o
            table = 'ITEM_BALL' in o['graphics_id'] or 'POKEDEX' in o['graphics_id'] or 'TOWN_MAP' in o['graphics_id']
            if solid(*q) and not table: err('person on a blocked tile', i, q)
        doors = []
        for i, e in enumerate(mj['warp_events']):
            q = e['x'], e['y']
            want = ('MB_SOUTH_ARROW_WARP', 'MB_LADDER', 'MB_NON_ANIMATED_DOOR', 'MB_UP_RIGHT_STAIR_WARP', 'MB_DOWN_LEFT_STAIR_WARP')
            if name == 'PalletTown_PlayersHouse_1F_Frlg' and i == 3: continue      # FireRed's own leftover warp on the wall
            if mb(*q) not in want: err('warp on the wrong kind of tile', i, q, mb(*q))
            doors.append(q)
        # walk from every door
        start = [q for q in doors]
        seen, todo = set(start), list(start)
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in seen and not solid(*q) and (q not in people or 'WANDER' in people[q]['movement_type']):
                    seen.add(q); todo.append(q)
        first, todo = {start[0]}, [start[0]]
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in seen and q not in first: first.add(q); todo.append(q)
        if first != seen: err('part of the room is cut off', sorted(seen - first)[:5])
        cut = [(x, y) for y in range(h) for x in range(w) if not solid(x, y) and (x, y) not in seen and (x, y) not in people]
        behind = MAPS[name].get('closed', set())
        cut = [q for q in cut if q not in behind]
        if cut: err('floor nobody can reach', cut)
        for q, o in people.items():
            near = [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
            near += [(q[0] + dx * 2, q[1] + dy * 2) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= q[1] + dy < h and 0 <= q[0] + dx < w and mb(q[0] + dx, q[1] + dy) == 'MB_COUNTER']
            if o['script'] not in ('0x0', '0') and not any(n in seen for n in near): err('nobody can talk to', q, o['graphics_id'])
        for e in mj['bg_events']:
            if not any(n in seen for n in ((e['x'], e['y'] + 1), (e['x'] + 1, e['y']), (e['x'] - 1, e['y']), (e['x'], e['y'] - 1))): err('sign out of reach', e['x'], e['y'])
        for e in mj['coord_events']:
            if (e['x'], e['y']) not in seen: err('trigger out of reach', e['x'], e['y'])
    for e in bad: print('PROBLEM', *e)
    print('%d rooms checked: %s' % (len(MAPS), 'ALL GOOD' if not bad else '%d problems' % len(bad)))
    return not bad


def sheets(folder, only=None, scale=2):
    from PIL import Image, ImageDraw
    maptool.TILESET_DIRS.clear()
    groups = {'centers': 'PokemonCenter', 'marts': '_Mart', 'harbors': '_Harbor', 'home_lab': 'PalletTown'}
    todo = {}
    for n in MAPS:
        g = next((g for g, k in groups.items() if k in n), None) or 'houses_islands' if not any(t in n for t in ('Lumara', 'Cloud', 'Drake')) or any(k in n for k in groups.values()) else 'houses_mainland'
        todo.setdefault(g, []).append(n)
    for g, ns in todo.items():
        ims = [(n, K.picture(n)) for n in ns if not only or only in n]
        if not ims: continue
        cols = 2 if len(ims) <= 4 else 3
        cw, chh = max(i.width for _, i in ims) * scale + 12, [max(i.height for _, i in ims[r * cols:r * cols + cols]) * scale + 26 for r in range((len(ims) + cols - 1) // cols)]
        out = Image.new('RGB', (cw * min(cols, len(ims)), sum(chh)), (44, 44, 56))
        d = ImageDraw.Draw(out)
        for k, (n, i) in enumerate(ims):
            x, y = k % cols * cw + 6, sum(chh[:k // cols])
            d.text((x, y + 4), n.replace('PalletTown_', '').replace('_Frlg', '').replace('ProfessorOaksLab', 'Almond\'s lab'), fill='white')
            out.paste(i.convert('RGB').resize((i.width * scale, i.height * scale), 0), (x, y + 18))
        out.save('%s/final_%s.png' % (folder, g))
        print('%s/final_%s.png' % (folder, g), out.size)


def black_harbor_border():
    """The harbors' border is block 0x280 (empty), but tile 0 of their primary set is water: fill it with the set's black tile."""
    import glob
    for f in glob.glob('data/tilesets/secondary/room_harbor_*/metatiles.bin'):
        b = bytearray(open(f, 'rb').read()); black = struct.unpack_from('<H', b, 16)[0]
        struct.pack_into('<8H', b, 0, *[black] * 4, 0, 0, 0, 0); open(f, 'wb').write(b)


if __name__ == '__main__':
    a = sys.argv[1] if len(sys.argv) > 1 else ''
    if a == 'sheets': sheets(sys.argv[2])
    else:
        if a != 'check':
            apply(); black_harbor_border()
            print('sizes (tiles/metatiles):', ', '.join('%s %d/%d' % (n, len(t.tiles), len(t.meta)) for n, t in SETS.items()))
        sys.exit(0 if check() else 1)
