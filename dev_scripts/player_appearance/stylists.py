"""Puts the stylist (EventScript_Stylist, changes the player's look) in every Pokemon Center of the region. Safe to run again; run after rooms.py."""
import json, os, struct
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
LAY = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
for t in ('TidemarkTown', 'DuskmurkTown', 'GlaciaCity', 'DuneScar', 'LumaraCity', 'CloudRidge', 'Drakeshire', 'NightfallCity'):
    p = f'data/maps/{t}_PokemonCenter_1F/map.json'; m = json.load(open(p)); l = LAY[m['layout']]; w, h = l['width'], l['height']
    m['object_events'] = [o for o in m['object_events'] if o['script'] != 'EventScript_Stylist']
    d = struct.unpack('<%dH' % (w * h), open(l['blockdata_filepath'], 'rb').read())
    busy = {(o['x'], o['y']) for k in ('object_events', 'warp_events', 'coord_events') for o in m[k] or []}
    free = lambda x, y: 0 <= x < w and 0 <= y < h and not d[y * w + x] >> 10 & 3 and (x, y) not in busy
    # reachable from the door
    q = [(a['x'], a['y'] - 1) for a in m['warp_events'][:1]]; seen = set(q)
    for x, y in q:
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n not in seen and free(*n): seen.add(n); q.append(n)
    door = m['warp_events'][0]['x']; nurse = min(m['object_events'], key=lambda o: o['y'])['x']
    # open floor all around, so nobody gets walled in, and away from the way to the nurse
    spots = [(x, y) for x, y in seen if all((x + a, y + b) in seen for a in (-1, 0, 1) for b in (-1, 0, 1)) and min(abs(x - door), abs(x - nurse)) >= 3]
    x, y = min(spots, key=lambda s: (abs(min(abs(s[0] - door), abs(s[0] - nurse)) - 4), s[1], s[0]))
    m['object_events'].append(dict(type='object', graphics_id='OBJ_EVENT_GFX_BEAUTY_FRLG', x=x, y=y, elevation=3, movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
                                   trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script='EventScript_Stylist', flag='0'))
    open(p, 'w').write(json.dumps(m, indent=2, ensure_ascii=False) + '\n'); print(t, (x, y), f'of {w}x{h}, door {door}, nurse {nurse}')
