"""tour.py N [map prefixes]: writes tour.txt, which warps to N spots on each of our maps and takes pictures into the out folder.
Run it in the test folder; ROOT = worktree (env WT). Uses state st_go (made by the same tour: new game, look menu closed)."""
import json, os, sys, glob
R = os.environ.get('WT', '/home/claude/pokeemerald-expansion') + '/'
G = json.load(open(R + 'data/maps/map_groups.json')); ID = {m: (gi, i) for gi, g in enumerate(G['group_order']) for i, m in enumerate(G[g])}
OURS = 'Tidemark Duskmurk Hollowed Gloam Glacia Frostbite Snowmelt DuneScar Aegis Whispering Lumara CloudRidge Ridge Drake Dusk Harbor Nightfall Magmaw Pyro HelixTower HelixLab MareaLeague NewVictory OldVictory PalletTown_PlayersHouse_1F PalletTown_Prof'.split()
def maps(pre=OURS):
    r = []
    for f in sorted(glob.glob(R + 'data/maps/*/map.json')):
        n = f.split('/')[-2]
        if any(n.startswith(p) for p in pre) and n in ID and not n.startswith('Dusk_'): r.append((n, json.load(open(f))))
    return r
def boot(): return open('boot.txt').read() + 'wait 300\nmash DOWN 7 12\npress A 5 300\nmash DOWN 7 12\npress A 5 200\n' + 'save st_go\n'
if __name__ == '__main__':
    k = int(sys.argv[1]); s = boot()
    for n, m in maps(sys.argv[2:] or OURS):
        g = ID[n]; w = m.get('warp_events') or []; sp = [(e['x'], e['y'] + (1 if m['map_type'] not in ('MAP_TYPE_INDOOR',) else 0)) for e in w] + [(o['x'], o['y'] + 1) for o in m.get('object_events') or [] if 'x' in o]
        for i, (x, y) in enumerate(sp[::max(1, len(sp) // k)][:k]):
            s += f'load st_go\nwarp {g[0]} {g[1]} {x} {y}\nwait 460\nshot {n}-{i}\n'
    open('tour.txt', 'w').write(s)
