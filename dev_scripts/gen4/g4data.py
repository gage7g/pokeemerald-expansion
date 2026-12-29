"""Hook a Gen 4 map into the game. Starts from the map.json / scripts.inc the older make_*_maps.py scripts made.

apply('GlaciaCity', g, biome='Snow',
      at={'GlaciaCity_EventScript_OldMan': (12, 20), ...},   # move people/items (by script name); (x, y) or (x, y, 'MOVEMENT_TYPE_...')
      warps=[(10, 17), ...],                                 # new door positions, SAME ORDER as the old warp list
      signs={'GlaciaCity_EventScript_CitySign': (17, 12)},
      add_objects=[...], add_warps=[...], add_signs=[...],   # new ones, made with shmap.obj/trainer/warp/sign, hidden(...)
      add_script='text appended to scripts.inc',
      connections=[{'map': ..., 'offset': n, 'direction': 'up'}],   # leave out to keep
      drop=['script names of old people to remove'])
new_map(name, map_id, g, biome, header_fields..., objects, warps, signs, script, group, connections)
Both check: nobody on a blocked tile, everyone/every warp can be reached (cut trees, rocks and water count as passable).
"""
import json, os, sys
sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import shmap, refs
REPORT = []


def hidden(x, y, item, flag, elevation=3):
    return {'type': 'hidden_item', 'x': x, 'y': y, 'elevation': elevation, 'item': item, 'flag': flag, 'quantity': 1, 'underfoot': False}


def cut_tree(x, y):
    return shmap.obj('OBJ_EVENT_GFX_CUTTABLE_TREE_FRLG', x, y, 'EventScript_CutTree', 'MOVEMENT_TYPE_FACE_DOWN', flag=_tmp())


def smash_rock(x, y):
    return shmap.obj('OBJ_EVENT_GFX_BREAKABLE_ROCK_FRLG', x, y, 'EventScript_RockSmash', 'MOVEMENT_TYPE_LOOK_AROUND', flag=_tmp())


def boulder(x, y):
    return shmap.obj('OBJ_EVENT_GFX_PUSHABLE_BOULDER_FRLG', x, y, 'EventScript_StrengthBoulder', 'MOVEMENT_TYPE_LOOK_AROUND', flag=_tmp())


_n = [0]
def _tmp():                      # per-map temporary flags, so they come back when you re-enter
    _n[0] += 1
    assert _n[0] <= 15, 'at most 15 cut trees / rocks / boulders per map'
    return 'FLAG_TEMP_%X' % (_n[0] + 0x10)


def item_ball(x, y, script, flag):
    return shmap.obj('OBJ_EVENT_GFX_ITEM_BALL', x, y, script, 'MOVEMENT_TYPE_FACE_DOWN', flag=flag)


def check(name, b, m):
    h, w = b.shape
    err = []
    soft = {(o['x'], o['y']) for o in m['object_events'] if o['script'].startswith('EventScript_')}
    ppl = {(o['x'], o['y']): o for o in m['object_events'] if (o['x'], o['y']) not in soft}
    col = (b >> 10) & 3
    for (x, y), o in ppl.items():
        if not (0 <= x < w and 0 <= y < h) or (col[y, x] and 'SWIMMER' not in o['graphics_id']):
            err.append('%s stands on a blocked tile %s' % (o['script'], (x, y)))
    for x, y in soft:
        if col[y, x]: err.append('cut/smash object on a blocked tile %s' % ((x, y),))
    warps = {(v['x'], v['y']) for v in m['warp_events']}
    start = [(x, y) for y in range(h) for x in range(w) if (x in (0, w - 1) or y in (0, h - 1)) and not col[y, x] and (b[y, x] >> 12) != 1]
    starts = [[p] for p in warps] or [start]
    if start and m.get('connections'): starts = [start]
    seen, todo = set(starts[0]), list(starts[0])
    while todo:
        x, y = todo.pop()
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + i, y + j)
            if 0 <= p[0] < w and 0 <= p[1] < h and p not in seen and p not in ppl and (not col[p[1], p[0]] or p in warps):
                seen.add(p); todo.append(p)
            q = (x, y + 2)       # ledges: jump down
            if j == 1 and 0 <= q[1] < h and col[y + 1, x] and (b[y + 1, x] & 0x3ff) in LEDGE and q not in seen and q not in ppl and not col[q[1], q[0]]:
                seen.add(q); todo.append(q)
    near = lambda x, y, r=1: any((x + i, y + j) in seen for i, j in ((r, 0), (-r, 0), (0, r), (0, -r)))
    for (x, y), o in ppl.items():
        if not near(x, y): err.append('cannot reach %s %s' % (o['script'], (x, y)))
    for x, y in warps:
        if (x, y) not in seen: err.append('cannot reach warp %s' % ((x, y),))
        elif (x, y + 1) not in seen and (x, y - 1) not in seen and not near(x, y): err.append('warp %s is walled in' % ((x, y),))
    for s in m['bg_events']:
        if not near(s['x'], s['y']) and (s['x'], s['y']) not in seen: err.append('cannot reach sign/hidden item %s' % ((s['x'], s['y']),))
    REPORT.append((name, err))
    print('%-22s %s' % (name, 'OK' if not err else 'PROBLEMS')); [print('    ', e) for e in err]
    return not err


LEDGE = {t for t in range(640) if __import__('gen4map').CL.get(t) == 'R'}


def _write(name, lid, b, sec, biome, border):
    h, w = b.shape
    d = 'data/layouts/' + name
    os.makedirs(d, exist_ok=True)
    b.astype('<u2').tofile(d + '/map.bin')
    np.array(border if border is not None else [[0x41c, 0x41d], [0x414, 0x415]]).astype('<u2').tofile(d + '/border.bin')
    shmap.add_layout(lid, name + '_Layout', w, h, name, primary='gTileset_G4Main' + biome, secondary='gTileset_G4%s%s' % (refs.SECS[sec], biome))


SEA = [[0x11d9, 0x11d9], [0x11d9, 0x11d9]]           # border for maps surrounded by sea


def apply(name, g, biome='', at={}, warps=None, signs={}, add_objects=(), add_warps=(), add_signs=(), add_script='', connections=None, drop=(), border=None, **header):
    _n[0] = 0
    b, bad = g.build()
    p = 'data/maps/%s/map.json' % name
    m = json.load(open(p))
    seen = set()
    m['object_events'] = [o for o in m['object_events'] if o['script'] not in drop and not o['script'].startswith('EventScript_')]
    for o in m['object_events']:
        if o['script'] in at:
            v = at[o['script']]; o['x'], o['y'] = v[:2]; seen.add(o['script'])
            if len(v) > 2: o['movement_type'] = v[2]
        else:
            print('  note: %s kept at old spot %s %s' % (o['script'], o['x'], o['y']))
    assert seen == set(at), 'no such people: %s' % (set(at) - seen)
    if warps is not None:
        assert len(warps) == len(m['warp_events']), 'old map has %d warps: %s' % (len(m['warp_events']), [(v['x'], v['y'], v['dest_map']) for v in m['warp_events']])
        for v, (x, y) in zip(m['warp_events'], warps): v['x'], v['y'] = x, y
    for s in m['bg_events']:
        if s.get('script') in signs: s['x'], s['y'] = signs[s['script']]
    m['object_events'] += list(add_objects); m['warp_events'] += list(add_warps); m['bg_events'] += list(add_signs)
    if connections is not None: m['connections'] = connections
    m.update(header)
    _write(name, m['layout'], b, g.sec, biome, border)
    shmap._dump(p, m)
    s = 'data/maps/%s/scripts.inc' % name
    t = open(s).read().split('@ --- gen4 additions ---')[0].rstrip('\n') + '\n'
    open(s, 'w').write(t + ('\n@ --- gen4 additions ---\n' + add_script.strip('\n') + '\n' if add_script else ''))
    if bad: print('  %d tile pairs never seen in the references:' % len(bad), bad[:12])
    check(name, b, m)
    return b, bad


def new_map(name, map_id, g, biome, music, map_type, mapsec, objects=(), warps=(), signs=(), script='', after=None, connections=None,
            group='gMapGroup_TownsAndRoutes_Frlg', weather='WEATHER_NONE', show=True, border=None, temp_reset=True):
    b, bad = g.build()
    m = shmap.header(map_id, name, 'LAYOUT_' + map_id[4:], music, map_type, show, weather=weather, mapsec=mapsec)
    m['connections'] = connections
    m['object_events'], m['warp_events'], m['coord_events'], m['bg_events'] = list(objects), list(warps), [], list(signs)
    _write(name, m['layout'], b, g.sec, biome, border)
    shmap.save_map(name, m, script or name + '_MapScripts::\n\t.byte 0\n')
    shmap.add_to_group(name, group); shmap.add_script_include(name, after)
    if bad: print('  %d tile pairs never seen in the references:' % len(bad), bad[:12])
    check(name, b, m); _n[0] = 0
    return b, bad


def picture(name, path, scale=1, coords=False, people=True):
    """Preview from the written map files, with people (red), items (yellow), hidden items (purple), warps (white)."""
    import biomes
    from PIL import ImageDraw
    m = json.load(open('data/maps/%s/map.json' % name))
    l = next(l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if l['id'] == m['layout'])
    b = np.fromfile(l['blockdata_filepath'], dtype='<u2').reshape(l['height'], l['width']).astype(int)
    bi = l['primary_tileset'].replace('gTileset_G4Main', '')
    sn = l['secondary_tileset'].replace('gTileset_G4', ''); sn = sn[:len(sn) - len(bi)] if bi else sn
    im = refs.render(b, next(k for k, v in refs.SECS.items() if v == sn), biomes.ALL.get(bi), coords=coords, scale=scale)
    if people:
        d = ImageDraw.Draw(im); c = 16 * scale
        for lst, col in ((m['object_events'], None), (m['bg_events'], 'purple'), (m['warp_events'], 'white')):
            for o in lst:
                k = col or ('yellow' if 'ITEM_BALL' in o['graphics_id'] else 'lime' if o['script'].startswith('EventScript_') else 'red')
                if col == 'purple' and o.get('type') != 'hidden_item': continue
                d.ellipse([o['x'] * c + c * .25, o['y'] * c + c * .25, o['x'] * c + c * .75, o['y'] * c + c * .75], fill=k, outline='black')
    im.save(path)
