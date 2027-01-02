"""walk.py: plays the game like a person, through the emulator runner (gba). Used to film the game (play.py) and for play-tests.
Run from a test folder (gba, test.gba, syms.txt); WT = worktree. It reads position, map, collision, people, text and battles from memory,
finds a path, walks or runs, takes doors, talks, presses through text at reading speed and fights.
    g = G(); g.load('st'); g.go(12, 8); g.door('TIDEMARK_TOWN_GYM'); g.edge('up'); g.talk(7); g.settle()"""
import heapq, json, os, re, struct, subprocess, sys
WT = os.environ.get('WT', '/home/claude/wt/video') + '/'
GR = json.load(open(WT + 'data/maps/map_groups.json'))
MAPS = {(gi, i): m for gi, g in enumerate(GR['group_order']) for i, m in enumerate(GR[g])}
D = {'down': (0, 1), 'up': (0, -1), 'left': (-1, 0), 'right': (1, 0)}


def enum(path, first):
    t = re.sub(r'//.*|/\*.*?\*/', '', open(WT + path).read()); i = t.rindex('{', 0, t.index(first)); r = {}; n = 0
    for w in t[i + 1:t.index('}', i)].split(','):
        w = w.strip()
        if not w: continue
        if '=' in w:
            a, b = [q.strip() for q in w.split('=')]; n = int(b, 0) if re.match(r'^-?(0x)?[0-9a-fA-F]+$', b) else r.get(b, n); w = a
        r[w] = n; n += 1
    return r


MB = enum('include/constants/metatile_behaviors.h', 'MB_NORMAL'); BM = {v: k for k, v in MB.items()}
MD = enum('include/pokemon.h', 'MON_DATA_PERSONALITY')
MOVES = enum('include/constants/moves.h', 'MOVE_NONE'); MOVE = {v: k[5:] for k, v in sorted(MOVES.items(), key=lambda q: 'COUNT' in q[0], reverse=True)}
SPECIES = enum('include/constants/species.h', 'SPECIES_NONE') if 'enum' in open(WT + 'include/constants/species.h').read()[:3000] else \
    {m[0]: int(m[1]) for m in re.findall(r'#define (SPECIES_\w+)\s+(\d+)\b', open(WT + 'include/constants/species.h').read())}
SPN = {v: k[8:] for k, v in reversed(list(SPECIES.items()))}
ARROW = {'MB_SOUTH_ARROW_WARP': 'down', 'MB_NORTH_ARROW_WARP': 'up', 'MB_EAST_ARROW_WARP': 'right', 'MB_WEST_ARROW_WARP': 'left', 'MB_WATER_SOUTH_ARROW_WARP': 'down',
         'MB_UP_RIGHT_STAIR_WARP': 'right', 'MB_DOWN_RIGHT_STAIR_WARP': 'right', 'MB_UP_LEFT_STAIR_WARP': 'left', 'MB_DOWN_LEFT_STAIR_WARP': 'left'}
WATER = {v for k, v in MB.items() if re.search('POND_WATER|DEEP_WATER|OCEAN_WATER|WATERFALL|FAST_WATER', k)}
GRASS = {MB['MB_TALL_GRASS'], MB['MB_LONG_GRASS']}


class Stuck(Exception): pass
BOP = enum('include/constants/battle_script_commands.h', 'B_SCR_OP_ATTACKCANCELER')


class G:
    def __init__(s, sav='t.sav', out='out', verbose=1):
        s.p = subprocess.Popen(['./gba', 'test.gba', '/dev/stdin', out, sav], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
        s.sy = {}
        for l in open('syms.txt'):
            a, _, n = l.split(None, 2); s.sy.setdefault(n.strip(), []).append(int(a, 16))
        s.v = verbose; s.f = 0; s.queue = []; s.wild = 'run'; s.wilds = 0; s.read = 36; s.nshot = 0; s.grid = None; s.avoid = set(); s.yes = True; s.help = []; s.run = True; s.trig = True; s.best = None; s.catch = set(); s.caught = []; s.balls = 0; s.texts = 0; s.fought = False; s.maxlen = 9999; s.lastpick = (-999, 0); s.refused = set(); s.thr = 0; s.prefer = {}; s.team = []; s.last = None; s.stats = None
    def a(s, n): return s.sy[n][0]
    def c(s, t): s.p.stdin.write(t + '\n')
    def sync(s):
        s.c('echo END'); r = []
        while 1:
            l = s.p.stdout.readline()
            if not l: raise Stuck('emulator died')
            if l.startswith('f') and l.rstrip().endswith('echo END'): s.f = int(l[1:].split()[0]); return r
            if l.startswith(('LOG', 'REC', 'LOAD')): print(l.rstrip(), flush=True)
            r.append(l)
    def rd(s, *q):
        """read several (address, length) at once"""
        for a, n in q: s.c('peek %x %d' % (a, n))
        return [bytes.fromhex(l.split(':', 1)[1]) for l in s.sync() if l[0] == 'f' and ':' in l]
    def u32(s, a): return struct.unpack('<I', s.rd((a, 4))[0])[0]
    def say(s, *t):
        if s.v: print('f%d' % s.f, *t, flush=True)
    def w(s, n): s.c('wait %d' % n)
    def press(s, k, after=10, n=4): s.c('press %s %d %d' % (k, n, after))
    def shot(s, n): s.c('shot ' + n); s.sync()
    def save(s, n): s.c('save ' + n); s.sync()
    def load(s, n): s.c('load ' + n); s.grid = None; s.sync()
    def call(s, f, *a): s.c('call ' + f + ''.join(' %x' % x if isinstance(x, int) else ' ' + x for x in a)); s.sync()
    def close(s): s.sync(); s.p.stdin.close(); s.p.wait()

    # ---- state ----
    def st(s):
        """a snapshot of everything that matters, in one round trip"""
        y = s.a; b = s.sb1 = s.u32(y('gSaveBlock1Ptr'))
        m, l, cx, sv, tp, pa, bc, ob = s.rd((y('gMain'), 8), (y('sLockFieldControls'), 1), (y('sGlobalScriptContext'), 12), (b, 8), (y('sFirstTextPrinter'), 4), (y('gPlayerAvatar'), 8), (y('gBattlerControllerFuncs'), 16), (y('gObjectEvents'), 16 * 36))
        r = lambda: None; r.cb = struct.unpack('<I', m[4:])[0] & ~1; r.ow = r.cb == y('CB2_Overworld') & ~1; r.battle = r.cb == y('BattleMainCB2') & ~1
        r.lock = l[0]; r.native = struct.unpack('<I', cx[4:8])[0] & ~1; r.mode = cx[1]; r.map = (sv[4], sv[5]); r.name = MAPS.get(r.map, '?')
        r.tp = struct.unpack('<I', tp)[0]; r.ctl = [x & ~1 for x in struct.unpack('<4I', bc)]; r.moving = pa[3]; r.obs = []
        for i in range(16):
            o = ob[i * 36:i * 36 + 36]
            if o[0] & 1:
                x, yy = struct.unpack('<hh', o[16:20]); q = (o[8], x - 7, yy - 7, o[11] & 15, o[24] & 15, o[1] >> 5 & 1)
                if i == pa[5]: r.x, r.y, r.z, r.dir = q[1:5]; r.beh = o[30]
                else: r.obs.append(q)
        if not hasattr(r, 'x'): r.x = r.y = r.z = r.dir = -1; r.beh = 0
        return r
    def printer(s, t):
        """0 nothing, 1 printing, 2 waits for a button"""
        a = t.tp; k = 0
        while a and k < 4:
            d = s.rd((a, 48))[0]
            if d[36] in (1, 2, 3): return 2
            a = struct.unpack('<I', d[44:])[0]; k += 1
        return 1 if k else 0
    def tasks(s):
        d = s.rd((s.a('gTasks'), 640))[0]; return {struct.unpack('<I', d[i:i + 4])[0] & ~1 for i in range(0, 640, 40) if d[i + 4]}
    def active(s, *n): t = s.tasks(); return any(x & ~1 in t for q in n for x in s.sy.get(q, []))
    def flag(s, f): b = s.u32(s.a('gSaveBlock1Ptr')); return s.rd((b + 4720 + f // 8, 1))[0][0] >> f % 8 & 1

    # ---- map and path ----
    def map(s, t):
        if s.grid and s.grid[0] == t.map: return
        w, h, p, lay = struct.unpack('<iiI', s.rd((s.a('gBackupMapLayout'), 12))[0]) + (s.u32(s.a('gMapHeader')),)
        raw = []
        for i in range(0, w * h * 2, 2048): raw.append((p + i, min(2048, w * h * 2 - i)))
        m = struct.unpack('<%dH' % (w * h), b''.join(s.rd(*raw))); t1, t2, fr = struct.unpack('<IIB', s.rd((lay + 16, 9))[0]); n1 = 640 if fr & 1 or True else 512
        s.isf = fr; a1, a2 = s.u32(t1 + 16), s.u32(t2 + 16); z = 4 if fr & 1 else 2; n1 = 640 if fr & 1 else 512
        b1 = s.rd(*[(a1 + i, 1024) for i in range(0, n1 * z, 1024)]); b2 = s.rd(*[(a2 + i, 1024) for i in range(0, (1024 - n1) * z, 1024)])
        b1 = b''.join(b1); b2 = b''.join(b2); beh = [struct.unpack_from('<I' if z == 4 else '<H', b1, i * z)[0] & (0x1ff if z == 4 else 0xff) for i in range(n1)]
        beh += [struct.unpack_from('<I' if z == 4 else '<H', b2, i * z)[0] & (0x1ff if z == 4 else 0xff) for i in range(1024 - n1)]
        j = json.load(open(WT + 'data/maps/%s/map.json' % t.name))
        s.grid = (t.map, w, h, m, beh, j); s.trk = {}
    def cell(s, x, y):
        _, w, h, m, beh, _ = s.grid; i, k = x + 7, y + 7
        if not (0 <= i < w and 0 <= k < h): return 1, 0, 0
        v = m[k * w + i]; return (v >> 10 & 3 if v & 0x3ff != 0x3ff else 1), v >> 12, beh[v & 0x3ff]
    def path(s, t, goals, avoid=(), enter=()):
        """Dijkstra over (x, y, height). goals/enter: cells; an 'enter' cell may be solid (a door)"""
        goals = set(goals); enter = set(enter); j = s.grid[5]; bad = {(o[1], o[2]) for o in t.obs} | set(avoid) | s.avoid
        bad |= {(q['x'], q['y']) for q in j['warp_events']} - goals - enter
        if s.trig: bad |= {(q['x'], q['y']) for q in j.get('coord_events') or [] if q.get('type') == 'trigger' and s.armed(q)} - goals
        sight = {}
        for o in j['object_events']:
            if o.get('trainer_type', 'TRAINER_TYPE_NONE') != 'TRAINER_TYPE_NONE':
                for dx, dy in D.values():
                    for k in range(1, int(o['trainer_sight_or_berry_tree_id']) + 1): sight[o['x'] + dx * k, o['y'] + dy * k] = 6
        q = [(0, 0, (t.x, t.y, t.z), None)]; seen = {}; n = 0
        while q:
            c, _, p, pr = heapq.heappop(q)
            if p in seen: continue
            seen[p] = pr; x, y, z = p
            if (x, y) in goals or (x, y) in enter and pr:
                r = []
                while p: r.append(p[:2]); p = seen[p]
                return r[::-1]
            b0 = BM.get(s.cell(x, y)[2], '')
            for d, (dx, dy) in D.items():
                X, Y = x + dx, y + dy; co, e, b = s.cell(X, Y); bn = BM.get(b, ''); cost = 1
                if (X, Y) in enter: nz = z
                elif bn == 'MB_JUMP_' + {'down': 'SOUTH', 'up': 'NORTH', 'left': 'WEST', 'right': 'EAST'}[d]:
                    X += dx; Y += dy; co, e, b = s.cell(X, Y); nz = e if e not in (0, 15) else z
                    if co or b in WATER: continue
                    cost = 2
                else:
                    if co or b in WATER or 'JUMP_' in bn or bn in ('MB_COUNTER',): continue
                    if z and e not in (0, 15) and e != z: continue
                    o = {'down': 'SOUTH', 'up': 'NORTH', 'left': 'WEST', 'right': 'EAST'}; op = {'down': 'NORTH', 'up': 'SOUTH', 'left': 'EAST', 'right': 'WEST'}
                    if 'IMPASSABLE' in b0 and o[d] in b0 or 'IMPASSABLE' in bn and op[d] in bn: continue
                    nz = z if e == 15 else e
                if (X, Y) in bad and (X, Y) not in goals: continue
                if b == MB['MB_ICE']:                                   # ice: you slide on until something stops you or the ice ends
                    while 1:
                        c2, e2, b2 = s.cell(X + dx, Y + dy)
                        if c2 or b2 in WATER or (X + dx, Y + dy) in bad or nz and e2 not in (0, 15) and e2 != nz: break
                        X += dx; Y += dy; b = b2; nz = nz if e2 == 15 else e2; cost += .4
                        if b2 != MB['MB_ICE']: break
                if b in GRASS: cost += 4
                cost += sight.get((X, Y), 0); n += 1
                if pr and (x - pr[0], y - pr[1]) != (dx, dy): cost += .3
                heapq.heappush(q, (c + cost, n, (X, Y, nz), p))
        return None
    def armed(s, q):
        v = str(q.get('var', '')); i = s.vars().get(v)
        if i is None: return True
        b = s.u32(s.a('gSaveBlock1Ptr')); return struct.unpack('<H', s.rd((b + 5008 + (i - 0x4000) * 2, 2))[0])[0] == int(str(q.get('var_value', 0)), 0) if str(q.get('var_value', 0)).isdigit() else True
    def vars(s):
        if not hasattr(s, '_v'):
            t = open(WT + 'include/constants/vars.h').read() + open(WT + 'include/constants/helix_story.h').read(); s._v = {}
            for a, b in re.findall(r'#define\s+(VAR_\w+)\s+(\w+)', t): s._v[a] = int(b, 0) if b.startswith('0x') else s._v.get(b)
            for a, b in re.findall(r'#define\s+(VAR_\w+)\s+\(?VARS_START \+ (0x\w+)', t): s._v[a] = 0x4000 + int(b, 0)
        return s._v

    def walk(s, goals, enter=(), sink=False, tries=60, until=None):
        """walk to one of the goal cells. Battles and scenes on the way are handled. Returns when there (or the map changed)."""
        t = s.settle(); m0 = t.map; fails = 0
        while 1:
            if t.map != m0: return t
            if (t.x, t.y) in goals or (t.x, t.y) in enter: return t
            s.map(t); p = s.path(t, goals, enter=enter)
            if not p:
                fails += 1
                if fails > tries: s.shot('stuck'); raise Stuck('no path on %s from %s to %s' % (t.name, (t.x, t.y, t.z), list(goals)[:4] or list(enter)[:4]))
                s.w(15); t = s.settle(); continue
            k = 1
            while k < len(p):
                a, b = p[k - 1], p[k]; far = max(abs(b[0] - a[0]), abs(b[1] - a[1])); d = next(n for n, v in D.items() if (b[0] - a[0], b[1] - a[1]) == (far * v[0], far * v[1])); ice = s.cell(a[0] + D[d][0], a[1] + D[d][1])[2] == MB['MB_ICE']; key = d.upper() + ('+B' if s.run else ''); i = 0
                while 1:
                    s.c('hold %s 2' % key); i += 2; t = s.st()
                    if not t.ow or t.lock or t.map != m0 or (t.x, t.y) != a: break
                    if i > 50: break
                if ice and t.ow and not t.lock and t.map == m0:         # let it slide
                    q = None; n = 0
                    while n < 5 and t.ow and not t.lock: s.w(4); t = s.st(); n = n + 1 if q == (t.x, t.y) else 0; q = (t.x, t.y)
                    if (t.x, t.y) != b: s.say('slid to', (t.x, t.y), 'not', b)
                if (t.x, t.y) == b and t.ow and not t.lock and t.map == m0:
                    k += 1
                    if k < len(p) and k % 3 == 0 and {(o[1], o[2]) for o in t.obs} & set(p[k:k + 5]): break
                    continue
                if t.map != m0 or not t.ow or t.lock: t = s.settle(); break
                if i > 50: fails += 1; s.w(10 + 5 * (fails % 4))
                if fails > tries: s.shot('stuck'); raise Stuck('blocked on %s at %s going %s' % (t.name, (t.x, t.y), b))
                t = s.settle(); break
            else: t = s.settle()
    def go(s, x, y): return s.walk([(x, y)])
    def wait_map(s, m0, n=400):
        for _ in range(n // 4):
            t = s.st()
            if t.map != m0 and t.ow: s.say('->', t.name); return s.settle()
            s.w(4)
        return None
    def door(s, dest, i=0):
        """go through the door / stairs / cave mouth that leads to the map `dest` (MAP_ name without MAP_, or folder name)"""
        t = s.settle(); s.map(t); k = re.sub('[_ ]', '', dest).upper(); c = [(w['x'], w['y']) for w in s.grid[5]['warp_events'] if re.sub('_', '', w['dest_map'])[3:].upper().startswith(k)]
        if not c: raise Stuck('no door to %s on %s' % (dest, t.name))
        c = [q for q in c if s.cell(*q)[2]] or c   # a warp on a plain tile is only a place to arrive
        if i: c = [c[i - 1]]
        m0 = t.map
        for _ in range(8):
            t = s.walk([], enter=c)
            if t.map != m0: s.say('->', t.name); return t
            b = BM.get(s.cell(t.x, t.y)[2], '')
            if (t.x, t.y) in c:
                if b in ARROW: s.c('hold %s 16' % ARROW[b].upper())
                elif 'STAIR' in b: s.c('hold UP 16')
            r = s.wait_map(m0, 200)
            if r: return r
        s.shot('stuck'); raise Stuck('door %s did not open from %s %s' % (dest, (t.x, t.y), b))
    def grass(s, who, tries=3, near=None):
        """walk around in the grass until `who` is caught; gives up (Stuck) after some other encounters"""
        s.catch = {who}; n0 = s.wilds
        t = s.settle(); s.map(t); _, w, h = s.grid[:3]; c0 = near or (t.x, t.y)
        gr = sorted((abs(x - c0[0]) + abs(y - c0[1]), x, y) for x in range(w - 15) for y in range(h - 14) if s.cell(x, y)[2] in GRASS and not s.cell(x, y)[0] and s.path(t, [(x, y)]))[:10] if near is None else \
            sorted((abs(x - c0[0]) + abs(y - c0[1]), x, y) for x in range(w - 15) for y in range(h - 14) if s.cell(x, y)[2] in GRASS and not s.cell(x, y)[0])[:10]
        for i in range(60):
            t = s.st(); far = max(gr, key=lambda q: (abs(q[1] - t.x) + abs(q[2] - t.y), q)) if i else gr[0]; s.go(far[1], far[2])
            if who in s.caught: return
            if s.wilds - n0 >= tries: raise Stuck('no ' + who)
        raise Stuck('no encounters')
    def edge(s, d, dest=None):
        """walk off the map to the next one (up, down, left, right)"""
        t = s.settle(); s.map(t); w, h = s.grid[1] - 15, s.grid[2] - 14; m0 = t.map
        goals = {'up': [(x, -1) for x in range(w)], 'down': [(x, h) for x in range(w)], 'left': [(-1, y) for y in range(h)], 'right': [(w, y) for y in range(h)]}[d]
        t = s.walk([g for g in goals if not s.cell(*g)[0] and s.cell(*g)[2] not in WATER]); s.say('->', t.name)
        if t.map == m0: raise Stuck('edge')
        return t
    def face(s, d):
        want = {'down': 1, 'up': 2, 'left': 3, 'right': 4}[d]
        for _ in range(4):
            t = s.st()
            if t.dir == want: return
            s.press(d.upper(), 12, 2)
    def talk(s, who, settle=True):
        """walk up to a person (local id) or a cell (x, y) and press A"""
        s.fought = False; s.thr = 0
        for _ in range(40):
            t = s.settle(); s.map(t); c = None
            if isinstance(who, tuple): c = who
            else:
                for o in t.obs:
                    if o[0] == who: c = (o[1], o[2])
                if c is None: o = s.grid[5]['object_events'][who - 1]; c = (o['x'], o['y'])
            g = []
            for d, (dx, dy) in D.items():
                x, y = c[0] - dx, c[1] - dy
                if s.cell(x, y)[2] == MB['MB_COUNTER']: x -= dx; y -= dy
                if not s.cell(x, y)[0] and s.cell(x, y)[2] not in WATER: g.append(((x, y), d))
            here = [d for p, d in g if p == (t.x, t.y)]
            if not here and not s.path(t, [p for p, d in g]): s.say('no way to', who, c, 'from', (t.x, t.y, t.z), [p for p, d in g], [(o[0], o[1], o[2]) for o in t.obs])
            if not here:
                if not s.path(t, [p for p, d in g]): s.w(20); continue
                # go next to where the person is now; look again when we are close
                n = s.texts; t2 = s.walk([p for p, d in g], tries=6)
                if s.texts > n and not s.fought and (t2.x, t2.y) in [p for p, d in g]: s.say('talk (by itself)', who, t2.name); s.grid = None; return t2
                s.fought = False; continue
            s.face(here[0]); s.w(6); s.press('A', 8); t = s.st()
            for _ in range(8):
                if t.lock or not t.ow: break
                s.w(4); t = s.st()
            if t.lock or not t.ow: s.say('talk', who, t.name); s.grid = None; s.fought = False; return s.settle() if settle else t
        s.shot('stuck'); raise Stuck('cannot talk to %s' % (who,))

    # ---- text, menus, scenes ----
    def settle(s, limit=14000):
        """press through everything until the player can walk again"""
        last = None; same = 0; calm = 0; start = s.f
        while 1:
            t = s.st()
            if t.ow and not t.lock and not t.tp and t.x >= 0 and t.moving != 1:
                calm += 1
                if calm > (1 if calm_ok(last) else 3): return t
                s.w(2); last = 'free'; continue
            calm = 0
            if t.battle: s.battle(); last = 'battle'; start = s.f; continue
            k = s.step(t); key = (t.cb, t.native, k); same = same + 1 if key == last else 0; last = key
            if s.f - start > limit: s.shot('stuck'); raise Stuck('scene does not end: %s %s native %x' % (t.name, (t.x, t.y), t.native))
    def step(s, t):
        """one look at a scene: waits a little or answers"""
        y = s.a; pr = s.printer(t)
        if pr == 2: s.w(s.read); s.press('A', 6); s.texts += 1; return 'text'
        if t.ow:
            if s.active('Task_HandleYesNoInput', 'Task_HandleMultichoiceInput', 'Task_HandleMultichoiceGridInput'):
                a = s.queue.pop(0) if s.queue else ('A' if s.yes else 'B'); s.w(34); s.say('answer', a)
                for k in a.split(): s.press(k, 14)
                s.w(10); return 'choice'
            if pr == 0 and t.native == y('WaitForAorBPress') & ~1: s.w(s.read); s.press('A', 6); return 'button'
            s.w(4); return 'wait'
        h = s.screens.get(t.cb)
        if h: h(s, t); return 'screen'
        s.w(6); return 'wait'
    screens = {}

    # ---- battle ----
    def mons(s):
        d = s.rd((s.a('gBattleMons'), 560), (s.a('gBattlersCount'), 1), (s.a('gBattleTypeFlags'), 4)); r = []
        for i in range(4):
            b = d[0][i * 140:i * 140 + 140]; m = lambda: None; m.sp = struct.unpack('<H', b[:2])[0]; m.atk, m.df, m.spd, m.spa, m.sdf = struct.unpack('<5H', b[2:12]); m.moves = struct.unpack('<4H', b[12:20])
            m.st = struct.unpack('8b', b[24:32]); m.ab = struct.unpack('<H', b[32:34])[0]; m.types = set(b[34:37]) - {10, 0}; m.pp = b[37:41]; m.hp = struct.unpack('<H', b[42:44])[0]; m.lv = b[44]; m.max = struct.unpack('<H', b[46:48])[0]; r.append(m)
        return r, d[1][0], struct.unpack('<I', d[2])[0]
    def party(s):
        a = s.a('gParties'); d = s.rd((a, 600))[0]; return [(d[i * 100 + 84], *struct.unpack('<HH', d[i * 100 + 86:i * 100 + 90])) for i in range(6) if d[i * 100 + 84]]
    def minfo(s, mv):
        if not hasattr(s, 'mi'): s.mi = {}
        if mv not in s.mi:
            d = s.rd((s.a('gMovesInfo') + 64 * mv, 64))[0]; v = struct.unpack('<I', d[8:12])[0]; q = struct.unpack('<I', d[16:20])[0]; s.mi[mv] = (v & 0xffff, v >> 16 & 31, v >> 21 & 3, v >> 23 & 511, d[12] & 127, q >> 9 & 1, (q >> 4 & 15) or 1)
        return s.mi[mv]
    def eff(s, ty, de):
        if not hasattr(s, 'te'): d = s.rd((s.a('gTypeEffectivenessTable'), 21 * 21 * 4))[0]; s.te = struct.unpack('<441I', d)
        r = 1
        for t in de.types: r *= s.te[ty * 21 + t] / 4096
        imm = {26: 5, 10: 14, 31: 14, 78: 14, 11: 12, 87: 12, 114: 12, 18: 11, 157: 13}
        return 0 if imm.get(de.ab) == ty or de.ab == 25 and r <= 1 else r
    def score(s, me, de, mv):
        e, ty, cat, pw, acc, boom, hits = s.minfo(mv)
        if not pw or cat == 3 or boom: return 0
        if MOVE.get(mv) in ('FOCUS_PUNCH', 'DREAM_EATER', 'HYPER_BEAM', 'GIGA_IMPACT', 'SNORE', 'LAST_RESORT', 'SUCKER_PUNCH', 'FUTURE_SIGHT', 'FLING', 'BELCH', 'SPIT_UP', 'FALSE_SWIPE', 'ROLLOUT', 'ICE_BALL', 'OUTRAGE', 'THRASH', 'PETAL_DANCE'): return 0.01
        if pw == 1: pw = 40
        st = lambda n: (2 + max(n, 0)) / (2 - min(n, 0)); a, d = (me.atk * st(me.st[1]), de.df * st(de.st[2])) if cat == 1 else (me.spa * st(me.st[4]), de.sdf * st(de.st[5]))
        return ((2 * me.lv / 5 + 2) * pw * a / max(d, 1) / 50 + 2) * (1.5 if ty in me.types else 1) * s.eff(ty, de) * (acc or 100) / 100 * hits
    def act(s, b, ms, fl):
        """battle menu is open for battler b: choose FIGHT / RUN / BALL"""
        me = ms[b]; foes = [i for i in (1, 3) if i < s.nb and ms[i].hp]; trainer = fl & 8; foe = ms[foes[0]] if foes else ms[1]
        if not trainer and SPN.get(foe.sp) in s.catch:
            s.thrown = SPN.get(foe.sp); s.say('throw a ball at', s.thrown); s.w(20); s.cursor('gActionSelectionCursor', b, 1); s.press('A', 90)
            if not s.balls: s.press('RIGHT', 40)
            s.thr += 1
            if s.thr > 6: raise Stuck('balls gone')
            s.balls += 1; s.w(10); s.press('A', 40); s.press('A', 60); return
        if not trainer and s.wild == 'run' and b == 0: s.say('run from', SPN.get(foe.sp)); s.w(20); s.cursor('gActionSelectionCursor', b, 3); s.press('A', 30); return
        w = s.wish(foe)
        good = max(s.score(me, foe, m) for m in me.moves if m) >= .8 * foe.max and me.hp > .45 * me.max
        if trainer and not good and w is not None and s.nb == 2 and s.team[w] != SPN.get(me.sp) and s.last != (foe.sp, foe.hp == foe.max, w):
            s.last = (foe.sp, foe.hp == foe.max, w); s.say('   switch to', s.team[w]); s.w(20); s.cursor('gActionSelectionCursor', b, 2); s.press('A', 60); return
        s.w(24); s.cursor('gActionSelectionCursor', b, 0); s.press('A', 16)
    def wish(s, foe):
        """party number of the best healthy Pokemon against foe: s.prefer = {'LANTURN': ['QUILLADIN', ..]}, s.team = names in party order"""
        p = s.party(); s.stats = p
        for n in s.prefer.get(SPN.get(foe.sp), []):
            if n in s.team and p[s.team.index(n)][1]: return s.team.index(n)
    def cursor(s, sym, b, want, grid=2):
        for _ in range(6):
            c = s.rd((s.a(sym) + b, 1))[0][0]
            if c == want: return
            if c & 1 != want & 1: s.press('RIGHT' if want & 1 else 'LEFT', 8)
            else: s.press('DOWN' if want & 2 else 'UP', 8)
    def pick(s, b, ms):
        me = ms[b]; foes = [i for i in (1, 3) if i < s.nb and ms[i].hp] or [1]; ml = s.learned(b)
        if s.f - s.lastpick[0] < 200: s.refused.add(s.lastpick[1]); s.say('   the game refused', MOVE.get(s.lastpick[1]))
        else: s.refused = set()
        r = [(-2 if m in s.refused else s.score(me, ms[f], m) if pp else -1, -i, f) for f in foes for i, (m, pp) in enumerate(zip(me.moves, me.pp)) if m]
        v, i, f = max(r); i = -i
        if s.best:
            q = s.best(s, me, ms[f]);
            if q is not None and MOVES['MOVE_' + q] in me.moves: i = me.moves.index(MOVES['MOVE_' + q])
        s.say('   %s L%d %d/%d: %s on %s L%d %d/%d (%.0f)' % (SPN.get(me.sp), me.lv, me.hp, me.max, MOVE.get(me.moves[i]), SPN.get(ms[f].sp), ms[f].lv, ms[f].hp, ms[f].max, v))
        s.cursor('gMoveSelectionCursor', b, i); s.w(14); s.lastpick = (s.f, me.moves[i]); s.tgt = f; s.press('A', 12)
    def learned(s, b): pass
    def battle(s):
        ms, s.nb, fl = s.mons(); s.say('battle', 'trainer' if fl & 8 else 'wild', 'x%d' % s.nb); t0 = s.f; cho = {x & ~1 for x in s.sy['HandleInputChooseAction']}; mvs = {x & ~1 for n in ('HandleInputChooseMove', 'OakOldManHandleInputChooseMove') for x in s.sy.get(n, [])}; tg = s.a('HandleInputChooseTarget') & ~1
        idle = 0; turns = 0
        while 1:
            t = s.st()
            if not t.battle:
                if fl & 8 and not t.ow and not any(m[1] for m in s.party()): raise Stuck('LOST the battle')
                if t.cb == s.a('CB2_UpdatePartyMenu') & ~1: s.sendout(t); continue
                if t.ow or s.f - t0 > 60000: break
                if t.cb in s.screens: s.screens[t.cb](s, t); continue
                s.w(8)
                if s.printer(t) == 2: s.press('A', 10)
                elif t.cb in {s.a(n) & ~1 for n in ('CB2_EvolutionSceneUpdate',)}: s.w(10)
                continue
            done = False
            for b in (0, 2):
                if t.ctl[b] in cho and b < 4:
                    ms, s.nb, fl = s.mons(); s.act(b, ms, fl); done = True; turns += 1
                    if s.f - t0 > s.maxlen * 60: raise Stuck('battle too long for the film')
                    if turns > 90: raise Stuck('battle too long')
                    break
                if t.ctl[b] in mvs: ms, s.nb, fl = s.mons(); s.pick(b, ms); done = True; break
                if t.ctl[b] == tg:
                    s.w(10); c = s.rd((s.a('gMultiUsePlayerCursor'), 1))[0][0]
                    if c != s.tgt: s.press('RIGHT', 8)
                    s.press('A', 12); done = True; break
            if done: idle = 0; continue
            if s.printer(t) == 2: s.w(26); s.press('A', 8); idle = 0; continue
            ip = s.u32(s.a('gBattlescriptCurrInstr')); op = s.rd((ip, 1))[0][0] if 0x02000000 <= ip < 0x0a000000 else 0
            if op == 0x4f: s.w(40); s.press('B', 20); idle = 0; continue
            if op == 0x50: s.w(30); s.press('A', 20); idle = 0; continue
            if op == 0x5c and idle > 20: s.w(20); s.press('B', 20); idle = 0; continue
            if op == BOP.get('B_SCR_OP_TRYGIVECAUGHTMONNICK') and idle > 30: s.w(30); s.press('B', 20); idle = 0; continue
            s.w(4); idle += 4
            if idle and idle % 120 == 0: s.press('A', 4, 2)
            if idle > 4000: s.shot('stuck'); raise Stuck('battle hangs op %x ctl %x' % (op, t.ctl[0]))
        s.fought = True; o = s.rd((s.a('gBattleOutcome'), 1))[0][0]; p = s.party(); s.say('battle over, outcome', o, 'party', p, '%d s' % ((s.f - t0) / 60)); s.outcome = o
        if not fl & 8: s.wilds += 1
        if o & 127 == 7: n = s.thrown; s.caught.append(n); s.catch.discard(n); s.say('CAUGHT', n)
        if o & 127 in (2, 3): s.shot('lost'); raise Stuck('LOST the battle')
    def sendout(s, t):
        """party menu in a battle: next healthy Pokemon"""
        s.w(40); p = s.party(); i = None; f = s.mons()[0][1]
        if not any(m[1] for m in p): raise Stuck('LOST the battle')
        # the menu shows the party in battle order: find the wished one by its level and max HP
        for n in s.prefer.get(SPN.get(f.sp), []):
            m = s.stats[s.team.index(n)] if n in s.team and s.stats else None; r = [k for k, q in enumerate(p) if k and m and q[1] and q[2] == m[2]]
            if r: i = r[0]; break
        if i is None: i = next((k for k, m in enumerate(p) if m[1] and k > 0), 0)
        for _ in range(8):
            c = s.rd((s.a('gPartyMenu') + 9, 1))[0][0]
            if c == i: break
            s.press('DOWN', 10)
        s.w(20); s.press('A', 24); s.press('A', 60)

    # ---- off camera help ----
    def setmon(s, i, **k):
        """change a party Pokemon: level (+rate), species, moves, item. Only between recordings."""
        a = s.a('gParties') + 100 * i; buf = s.a('gStringVar4')
        def sd(f, v): s.c('poke32 %x %x' % (buf, v)); s.call('SetMonData', a, MD['MON_DATA_' + f], buf)
        if 'species' in k: n = SPECIES['SPECIES_' + k['species']]; sd('SPECIES', n); s.call('SetMonData', a, MD['MON_DATA_NICKNAME'], s.a('gSpeciesInfo') + 264 * n + 44)
        if 'level' in k: sd('EXP', k.get('exp') or exp(k['level'], k.get('rate', 'ms')))
        for j, m in enumerate(k.get('moves', [])):
            n = MOVES['MOVE_' + m]; sd('MOVE%d' % (j + 1), n); pp = s.rd((s.a('gMovesInfo') + 64 * n + 14, 1))[0][0]; sd('PP%d' % (j + 1), pp)
        for q in k.get('ev', ()): sd(q + '_EV', 252)
        if 'item' in k: sd('HELD_ITEM', k['item'])
        s.call('CalculateMonStats', a); s.call('HealPlayerParty'); s.help.append((i, k)); s.say('OFF CAMERA', i, k, s.party())
    def give(s, sp, lv, moves=()):
        """a new team member, off camera"""
        i = len(s.party()); s.call('ScriptGiveMon', SPECIES['SPECIES_' + sp], lv, 0); s.help.append(('NEW', sp, lv)); s.setmon(i, moves=list(moves))
    def enc(s, on):
        """wild encounters off or on (repel steps)"""
        b = s.u32(s.a('gSaveBlock1Ptr')); s.c('poke16 %x %x' % (b + 5008 + (s.vars()['VAR_REPEL_STEP_COUNT'] - 0x4000) * 2, 0 if on else 250)); s.sync()


def calm_ok(l): return l in (None, 'free')
def exp(n, rate='ms'): return {'ms': lambda: 6 * n ** 3 // 5 - 15 * n * n + 100 * n - 140, 'mf': lambda: n ** 3, 'f': lambda: 4 * n ** 3 // 5, 's': lambda: 5 * n ** 3 // 4}[rate]()
