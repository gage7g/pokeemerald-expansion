"""Plays Tidemark from a new game to the badge: python3 dev_scripts/gen4/emu/player/tidemark.py /tmp/w/<you> [0 grass|1 fire|2 water] [seed]"""
import random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from play import *
W, ST = sys.argv[1], int(sys.argv[2]); random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
g = Bot(W, 'tm%d' % ST)
def home(m, p):                                           # lost: wakes up at the Center and walks back
    if g.map != m: print('*** LOST on', MJ[m][0], g.battles[-1]['foes'], '-> walks back'); lost.append(g.battles[-1]['foes'][-1]); g.heal(); g.warp(m, *p); return True
def wild(n, team, cap):
    m, p = g.map, g.pos; g.want = team; g.cap = cap; r = g.grass(n); home(m, p) or r == 'ok' or print('  wild:', r); g.heal(.5)
def fight(*people):
    for p in people:
        for t in range(3):
            g.heal(.7); m, q = g.map, g.pos; r = g.person(p)
            if not home(m, q): break
lost = []
g.run(600)
for i in range(4): g.press('START', 5, 60)
for i in range(600):
    g.press('A', 5, 60)
    if g.map and 'HOUSE' in g.map: break
g.run(300)
for i in range(12): g.press('DOWN', 5, 12)
g.press('A', 6, 200); [g.press('B', 5, 40) for _ in range(4)]
for i in range(8): g.press('DOWN', 5, 12)
g.press('A', 6, 120); g.finish(False); print(g.name, g.pos)
g.use('MAP_PALLET_TOWN_PLAYERS_HOUSE_1F'); g.use('MAP_TIDEMARK_TOWN'); g.use('MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB'); g.finish()
g.talk(8 + ST, 4); print('starter', g.party()); g.goto((6, 8)); g.finish(); print('Exp. Share on:', g.flag(0x256), g.party()); g.shot('kit%d' % ST)
g.use('MAP_TIDEMARK_TOWN'); g.edge('up', 'TidemarkRoute1'); g.save('r1_%d' % ST)
wild(3, ('SHINX', 'PIKIPEK', 'MAREEP', 'LECHONK'), 2); fight('Ben'); wild(3, ('SHINX', 'MAREEP', 'PICHU'), 3)
print(' Brooks at the cove:', str(g.person('Brooks'))[:90])
g.heal(.9); g.edge('left', 'TidemarkWoods'); g.save('woods_%d' % ST)
wild(3, ('FOMANTIS', 'SEWADDLE', 'BOUNSWEET', 'GRUBBIN'), 4); fight('Rick', 'Doug', 'Colton'); wild(3, ('FOMANTIS', 'BOUNSWEET', 'SMOLIV', 'GRUBBIN', 'SEWADDLE'), 4)
g.use('MAP_TIDEMARK_WOODS_CAVE'); wild(4, ('JOLTIK', 'GEODUDE', 'WOOBAT'), 5); g.use('MAP_TIDEMARK_WOODS')
g.heal(.9); g.edge('down', 'TidemarkPoint'); wild(3, ('HELIOPTILE', 'WATTREL', 'PICHU'), 5); fight('Calvin'); wild(2, (), 5)
g.heal(.9); g.warp('MAP_TIDEMARK_TOWN', 32, 12); fight('Richard', 'Nora'); g.save('town_%d' % ST)
print('== at the GYM door: levels', [m[0] for m in g.party()], 'lost', lost, 'heals', g.heals)
g.use('MAP_TIDEMARK_TOWN_GYM'); g.talk(7, 22); g.talk(17, 14); g.talk(7, 22); fight('Luis', 'Diana'); g.heal(); g.save('gym_%d' % ST)   # the two cranks move the rafts
print('== before BROOKS: levels', [m[0] for m in g.party()], g.pos)
for t in range(4):
    random.random(); n = len(g.battles); m, q = g.map, g.pos; r = g.person('Brooks')
    if len(g.battles) == n: print('no battle:', r); break
    print('\n'.join(l for l in g.battles[-1]['log'] if l.startswith('--'))); print('badge', g.flag('FLAG_BADGE01_GET'), 'try', t + 1, g.party())
    if g.flag('FLAG_BADGE01_GET'): break
    g.heal(); g.warp(m, *q); g.run(17 * t + 5)
g.shot('brooks%d' % ST); print('lost to', lost)
