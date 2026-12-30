"""audit.py (run from a worktree root): warps, labels, stacked people, trainers used twice, missing tile files."""
import json, glob, os, re, collections, subprocess
M = {f.split('/')[-2]: json.load(open(f)) for f in glob.glob('data/maps/*/map.json')}
BY = {m['id']: n for n, m in M.items()}; L = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
OURS = re.compile('Tidemark|Duskmurk|Hollowed|Gloam|Glacia|Frostbite|Snowmelt|DuneScar|Aegis|Whispering|Lumara|CloudRidge|Ridge|Drake|DuskRoad|HarborT|Nightfall|Magmaw|Pyro|Helix|MareaLeague|NewVictory|OldVictory|TestIsland|PalletTown_(Play|Prof)')
inc = subprocess.run("cat data/maps/*/scripts.inc data/scripts/*.inc data/text/*.inc data/event_scripts.s", shell=True, capture_output=True, text=True, errors='replace').stdout
labels = set(re.findall(r'^(\w+)::?', inc, re.M)); bad = []; tr = collections.defaultdict(set)
for n, m in M.items():
    if not OURS.match(n): continue
    l = L[m['layout']]; w, h = l['width'], l['height']
    for i, e in enumerate(m.get('warp_events') or []):
        if not (0 <= e['x'] < w and 0 <= e['y'] < h): bad.append(f'{n} warp {i} outside')
        d = e['dest_map']
        if d not in ('MAP_DYNAMIC', 'MAP_UNDEFINED') and (d not in BY or (str(e['dest_warp_id']).isdigit() and int(e['dest_warp_id']) >= len(M[BY[d]].get('warp_events') or []))): bad.append(f'{n} warp {i} leads nowhere: {d} {e["dest_warp_id"]}')
    c = collections.Counter((o['x'], o['y']) for o in m.get('object_events') or [] if 'x' in o)
    bad += [f'{n} objects stacked {p}' for p, k in c.items() if k > 1]
    for k in ('object_events', 'coord_events', 'bg_events'):
        for o in m.get(k) or []:
            s = o.get('script')
            if s and s not in ('0x0', 'NULL', '0') and s not in labels: bad.append(f'{n} {k} no script {s}')
    p = f'data/maps/{n}/scripts.inc'
    if os.path.exists(p):
        for t in re.findall(r'\bTRAINER_\w+', open(p).read()): tr[t].add(n)
bad += [f'trainer {t} in {sorted(v)}' for t, v in tr.items() if len(v) > 1 and not t.startswith(('TRAINER_BATTLE', 'TRAINER_TYPE'))]
h = open('src/data/tilesets/headers.h').read(); hs = set(re.findall(r'(gTileset_\w+) =', h))
for l in L.values():
    for k in ('primary_tileset', 'secondary_tileset'):
        if l.get('layout_version') == 'frlg' and l[k].startswith('gTileset') and l[k] not in hs: bad.append('missing tile set ' + l[k])
print('\n'.join(sorted(set(bad)))); print('problems:', len(set(bad)))
