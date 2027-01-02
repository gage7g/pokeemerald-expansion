"""A robot that plays the game in the emulator: walks to people and doors by itself, reads texts, fights with the best attack it has.
  from play import *;  g = Bot('/tmp/w/levels')   (folder with test.gba + syms.txt, made by wtbuild.sh; run from the worktree root)
  g.goto((x,y))  g.use('MAP_X')  g.edge('up')  g.talk(x,y)  g.grass(n)  g.finish()  g.shot('name')  g.save('s')  g.load('s')"""
import ctypes, glob, heapq, json, os, random, re, struct, subprocess, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(HERE + '/../../../..') + '/'
K = dict(A=1, B=2, SELECT=4, START=8, RIGHT=16, LEFT=32, UP=64, DOWN=128, R=256, L=512)
DIRS = {1: ('DOWN', 0, 1), 2: ('UP', 0, -1), 3: ('LEFT', -1, 0), 4: ('RIGHT', 1, 0)}
sy = {}; ACT = set(); CON = {}
MG = {a: (int(g), int(n)) for a, n, g in re.findall(r'(MAP_\w+)\s*=\s*\((\d+) \| \((\d+) << 8\)\)', open(R + 'include/constants/map_groups.h').read())} if os.path.exists(R + 'include/constants/map_groups.h') else {}
REV = {v: k for k, v in MG.items()}; MJ = {}
for f in glob.glob(R + 'data/maps/*/map.json'): j = json.load(open(f)); MJ[j['id']] = (f.split('/')[-2], j)
CH = {}
for l in open(R + 'charmap.txt', encoding='utf-8'):
    m = re.match(r"'(\\?.)'\s*=\s*([0-9A-F]{2})\s*(?:@.*)?$", l.strip())
    if m: CH.setdefault(int(m[2], 16), m[1][-1])


def constants(W):
    """numbers of MOVE_, SPECIES_, ABILITY_, FLAG_, VAR_ names, asked from the compiler"""
    H = '#include "global.h"\n' + ''.join('#include "constants/%s.h"\n' % x for x in ('moves', 'species', 'abilities', 'flags', 'vars'))
    F = '-iquote include -iquote . -DMODERN=1 -DTESTING=0 -DFIRERED -std=gnu17 -mthumb -mabi=apcs-gnu -march=armv4t'.split(); P = r'(?:FLAG|VAR|MOVE|SPECIES|ABILITY)_\w+'
    def cc(a, t): open(W + '/k.c', 'w').write(t); return subprocess.run(['arm-none-eabi-gcc', *a, *F, W + '/k.c'], cwd=R, capture_output=True, text=True)
    N = sorted(set(re.findall(r'#define (' + P + r') +\S', cc(['-E', '-dM'], H).stdout))); en = set()
    for b in re.findall(r'enum[^{;]*\{([^}]*)\}', cc(['-E', '-P'], H).stdout): en |= set(re.findall(r'(?:^|,)\s*(' + P + r')\s*(?=[=,]|$)', b))
    N = [n for n in N if n not in en] + sorted(en)
    for _ in range(2):
        r = cc(['-S', '-w', '-fmax-errors=0', '-o', W + '/k.s'], H + '\n'.join('const unsigned int K_%s=(unsigned int)(%s);' % (n, n) for n in N))
        if not r.returncode: break
        bad = set(re.findall(r'k\.c:(\d+):', r.stderr)); off = H.count('\n') + 1; N = [n for i, n in enumerate(N) if str(i + off) not in bad]
    return {a: int(b or 0) for a, b in re.findall(r'^K_(\w+):\n\s*\.(?:word\s+(-?\d+)|space)', open(W + '/k.s').read(), re.M)}


def dec(b):
    o = ''; i = 0
    while i < len(b) and b[i] != 0xff:
        c = b[i]
        if c in (0xfe, 0xfa, 0xfb): o += '|' if c == 0xfb else '/'
        elif c == 0xfc: i += 1; n = b[i] if i < len(b) else 0; i += {1: 1, 2: 1, 3: 1, 4: 3, 5: 1, 6: 1, 8: 1, 0xb: 2, 0xc: 1, 0xd: 1, 0xe: 1, 0x10: 2}.get(n, 0)
        elif c == 0xfd: i += 1
        else: o += CH.get(c, '?')
        i += 1
    return o


WATER = {16, 17, 18, 19, 20, 21, 24, 26, 34, 42, 44, 45, 80, 81, 82, 83}
IMP = {48: 'E', 49: 'W', 50: 'N', 51: 'S', 52: 'NE', 53: 'NW', 54: 'SE', 55: 'SW', 192: 'NS', 193: 'EW'}
JUMP = {56: 4, 57: 3, 58: 2, 59: 1}; D4 = {1: 'S', 2: 'N', 3: 'W', 4: 'E'}; OPP = {1: 'N', 2: 'S', 3: 'E', 4: 'W'}
ARROW = {98: 4, 99: 3, 100: 2, 101: 1, 109: 1, 110: 1, 235: 4, 236: 3, 237: 4, 238: 3}
TYPES = {  # attack type: (strong against, weak against, no effect)
    'NORMAL': ('', 'ROCK STEEL', 'GHOST'), 'FIGHTING': ('NORMAL ROCK STEEL ICE DARK', 'FLYING POISON BUG PSYCHIC FAIRY', 'GHOST'), 'FLYING': ('FIGHTING BUG GRASS', 'ROCK STEEL ELECTRIC', ''),
    'POISON': ('GRASS FAIRY', 'POISON GROUND ROCK GHOST', 'STEEL'), 'GROUND': ('POISON ROCK STEEL FIRE ELECTRIC', 'BUG GRASS', 'FLYING'), 'ROCK': ('FLYING BUG FIRE ICE', 'FIGHTING GROUND STEEL', ''),
    'BUG': ('GRASS PSYCHIC DARK', 'FIGHTING FLYING POISON GHOST STEEL FIRE FAIRY', ''), 'GHOST': ('GHOST PSYCHIC', 'DARK', 'NORMAL'), 'STEEL': ('ROCK ICE FAIRY', 'STEEL FIRE WATER ELECTRIC', ''),
    'FIRE': ('BUG STEEL GRASS ICE', 'ROCK FIRE WATER DRAGON', ''), 'WATER': ('GROUND ROCK FIRE', 'WATER GRASS DRAGON', ''), 'GRASS': ('GROUND ROCK WATER', 'FLYING POISON BUG STEEL FIRE GRASS DRAGON', ''),
    'ELECTRIC': ('FLYING WATER', 'GRASS ELECTRIC DRAGON', 'GROUND'), 'PSYCHIC': ('FIGHTING POISON', 'STEEL PSYCHIC', 'DARK'), 'ICE': ('FLYING GROUND GRASS DRAGON', 'STEEL FIRE WATER ICE', ''),
    'DRAGON': ('DRAGON', 'STEEL', 'FAIRY'), 'DARK': ('GHOST PSYCHIC', 'FIGHTING DARK FAIRY', ''), 'FAIRY': ('FIGHTING DRAGON DARK', 'POISON STEEL FIRE', '')}
ABSORB = {'VOLT_ABSORB': 'ELECTRIC', 'LIGHTNING_ROD': 'ELECTRIC', 'MOTOR_DRIVE': 'ELECTRIC', 'WATER_ABSORB': 'WATER', 'STORM_DRAIN': 'WATER', 'DRY_SKIN': 'WATER', 'FLASH_FIRE': 'FIRE', 'LEVITATE': 'GROUND', 'SAP_SIPPER': 'GRASS'}


def eff(t, ts):
    m = 1; a, b, c = (x.split() for x in TYPES.get(t, ('', '', '')))
    for d in set(ts): m *= 2 if d in a else .5 if d in b else 0 if d in c else 1
    return m


class Bot:
    want = (); cap = 6; heals = 0; quiet = False                # want: species to catch. It never uses potions or changes POKéMON by choice: a person does better

    def __init__(s, W, sav='p'):
        s.W = W + '/'; os.makedirs(s.W + 'shots', exist_ok=True); so = s.W + 'emu.so'
        if not os.path.exists(so): subprocess.run(['gcc', '-O2', '-shared', '-fPIC', '-o', so, HERE + '/emu.c', '-lmgba'], check=True)
        for l in open(s.W + 'syms.txt'):
            p = l.split()
            if len(p) == 3: sy.setdefault(p[2], int(p[0], 16)); p[2] == 'HandleInputChooseAction' and ACT.add(int(p[0], 16) & ~1)
        k = s.W + 'const.json'
        if not os.path.exists(k): json.dump(constants(W), open(k, 'w'))
        CON.update(json.load(open(k))); s.SPN = {v: n[8:] for n, v in reversed(list(CON.items())) if n.startswith('SPECIES_')}; s.ABN = {v: n[8:] for n, v in CON.items() if n.startswith('ABILITY_')}
        sys.path[:0] = [R + 'dev_scripts/gen4']; cwd = os.getcwd(); os.chdir(R); import balance_moves; s.D = balance_moves.data(); os.chdir(cwd)
        s.MI = {CON['MOVE_' + n]: (n, v) for n, v in s.D['M'].items() if 'MOVE_' + n in CON}
        s.L = ctypes.CDLL(so); [setattr(getattr(s.L, f), 'restype', ctypes.c_uint) for f in ('e_r8', 'e_r16', 'e_r32')]
        s.L.e_init((s.W + 'test.gba').encode(), (s.W + sav + '.sav').encode()); s.log = []; s.battles = []; s.bc = {}
    r8 = lambda s, a: s.L.e_r8(a); r16 = lambda s, a: s.L.e_r16(a); r32 = lambda s, a: s.L.e_r32(a)
    def rs16(s, a): v = s.r16(a); return v - 65536 if v > 32767 else v
    w8 = lambda s, a, v: s.L.e_w8(a, v); w16 = lambda s, a, v: s.L.e_w16(a, v); w32 = lambda s, a, v: s.L.e_w32(a, v & 0xffffffff)
    def block(s, a, n): b = (ctypes.c_ubyte * n)(); s.L.e_block(a, n, b); return bytes(b)
    def run(s, n, k=0): s.L.e_run(n, k)
    def press(s, k, h=4, after=8): s.run(h, K[k]); s.run(after)
    def shot(s, n): s.run(2); b = (ctypes.c_ubyte * 115200)(); s.L.e_pic(b); Image.frombytes('RGB', (240, 160), bytes(b)).save(s.W + 'shots/' + n + '.png')
    def save(s, n): s.L.e_save((s.W + n + '.st').encode())
    def load(s, n): assert s.L.e_load((s.W + n + '.st').encode()), n; s.run(1)
    sb1 = property(lambda s: s.r32(sy['gSaveBlock1Ptr'])); map = property(lambda s: REV.get((s.r8(s.sb1 + 4), s.r8(s.sb1 + 5)))); name = property(lambda s: MJ[s.map][0] if s.map in MJ else str(s.map))
    me = property(lambda s: sy['gObjectEvents'] + 36 * s.r8(sy['gPlayerAvatar'] + 5)); pos = property(lambda s: (s.rs16(s.me + 16) - 7, s.rs16(s.me + 18) - 7))
    inbattle = property(lambda s: s.r8(sy['gMain'] + 1081) >> 1 & 1); cb2 = property(lambda s: s.r32(sy['gMain'] + 4) & ~1); field = property(lambda s: s.cb2 == sy['CB2_Overworld'] & ~1)
    ctx = property(lambda s: s.r8(sy['sGlobalScriptContextStatus'])); locked = property(lambda s: s.r8(sy['sLockFieldControls'])); fading = property(lambda s: s.r8(sy['gPaletteFade'] + 7) >> 7 & 1)
    boxup = property(lambda s: s.r8(sy['sFieldMessageBoxMode']) != 0); busy = property(lambda s: s.inbattle or s.boxup or s.ctx != 2 or not s.field)
    def flag(s, f): f = CON.get(f, f); return s.r8(s.sb1 + 4720 + f // 8) >> f % 8 & 1
    def setflag(s, f): f = CON.get(f, f); a = s.sb1 + 4720 + f // 8; s.w8(a, s.r8(a) | 1 << f % 8)
    def var(s, v): return s.r16(s.sb1 + 5008 + 2 * (CON[v] - 0x4000))
    def text(s): return dec(s.block(sy['gStringVar4'], 900))
    def script(s, b):
        B = sy['gStringVar4'] + 0x380; c = sy['sGlobalScriptContext']
        for i, x in enumerate(b): s.w8(B + i, x)
        s.w8(c, 0); s.w8(c + 1, 1); s.w8(c + 2, 0); s.w32(c + 4, 0); s.w32(c + 8, B); s.w8(sy['sGlobalScriptContextStatus'], 0)
    def warp(s, m, x, y): g, n = MG[m]; s.script([0x69, 0x3a, g, n, 0xff, x & 255, x >> 8, y & 255, y >> 8, 0x27, 0x6b, 2]); s.run(60); s.settle(400)
    def settle(s, mx=600):
        s.run(8)
        for i in range(mx // 4):
            if s.field and not s.locked and s.ctx == 2 and not s.fading: s.run(4); return True
            if s.inbattle or s.boxup: return False
            s.run(4)
    # ------------------------------------------------ walking
    def grid(s): a = sy['gBackupMapLayout']; w, h, p = s.r32(a), s.r32(a + 4), s.r32(a + 8); return w, h, struct.unpack('<%dH' % (w * h), s.block(p, 2 * w * h))
    def beh(s, mt):
        k = s.r32(sy['gMapHeader']); c = s.bc.setdefault(k, {})
        if mt not in c:
            fr = s.r8(k + 24); n = 640 if fr else 512; ts = s.r32(k + (16 if mt < n else 20)); at = s.r32(ts + 16); i = mt if mt < n else mt - n; c[mt] = s.r32(at + 4 * i) & 0x1ff if fr else s.r16(at + 2 * i) & 255
        return c[mt]
    def objs(s):
        o = []
        for i in range(16):
            a = sy['gObjectEvents'] + 36 * i
            if s.r8(a) & 1: o.append(dict(id=s.r8(a + 8), x=s.rs16(a + 16) - 7, y=s.rs16(a + 18) - 7, player=s.r8(a + 2) & 1))
        return o
    def reach(s, goal=None):
        "every tile (x, y, height) we can walk to; with goal: stops there and gives the path"
        w, h, d = s.grid(); J = MJ[s.map][1]; x0, y0 = s.pos; live = s.objs(); ids = {o['id'] for o in live}; st = (x0, y0, s.r8(s.me + 11) & 15)
        stop = {(o['x'], o['y']) for o in live if not o['player']} | {(o['x'], o['y']) for i, o in enumerate(J.get('object_events') or []) if i + 1 not in ids and not (abs(o['x'] - x0) < 8 and abs(o['y'] - y0) < 6) and not (o.get('flag', '0') in CON and s.flag(o['flag']))}
        wp = {(q['x'], q['y']) for q in J.get('warp_events') or []}
        if goal: wp = {p for p in wp if not goal(*p)}
        def cell(x, y):
            if 0 <= x + 7 < w and 0 <= y + 7 < h: v = d[(y + 7) * w + x + 7]; return None if v & 1023 == 1023 else (v >> 10 & 3, v >> 12, s.beh(v & 1023))
        dist = {st: (0, None, 0)}; q = [(0, 0, st)]; n = 0
        while q:
            c, _, u = heapq.heappop(q); x, y, e = u
            if c > dist[u][0]: continue
            if goal and goal(x, y):
                p = []
                while dist[u][1]: p.append((dist[u][2], u)); u = dist[u][1]
                return p[::-1]
            cu = cell(x, y)
            if cu is None or u != st and not (0 <= x < w - 15 and 0 <= y < h - 14): continue
            for k, (_, dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy; t = cell(nx, ny); cc = 1
                if t is None or D4[k] in IMP.get(cu[2], '') or OPP[k] in IMP.get(t[2], ''): continue
                if t[2] in JUMP:
                    if JUMP[t[2]] != k: continue
                    nx += dx; ny += dy; t = cell(nx, ny); cc = 2
                    if not t or t[0]: continue
                    z = t[1] if t[1] != 15 else e
                elif t[0] or t[2] in WATER or e and t[1] not in (0, 15) and t[1] != e: continue
                else: z = e if t[1] == 15 else t[1]
                if (nx, ny) in stop or (nx, ny) in wp: continue
                if t[2] in (2, 3): cc += 3
                v = (nx, ny, z)
                if v not in dist or dist[v][0] > c + cc: dist[v] = (c + cc, u, k); n += 1; heapq.heappush(q, (c + cc, n, v))
        return None if goal else dist
    def step(s, k):
        a, m = s.pos, s.map
        for i in range(24):
            s.run(1, K[DIRS[k][0]] | K['B'])
            if s.pos != a or s.map != m: break
            if s.busy: return False
        for i in range(60):
            if s.r8(sy['gPlayerAvatar'] + 3) != 1 and s.r8(s.me) >> 6 & 3 != 1: break
            s.run(1)
        return s.pos != a or s.map != m
    def goto(s, goal, tries=12):
        m = s.map; f = goal if callable(goal) else lambda x, y: (x, y) == tuple(goal)
        for t in range(tries):
            if s.busy: s.finish()
            if s.map != m: return 'warp'
            p = s.reach(f)
            if p is None:
                s.run(40)
                if t > 3: return 'nopath'
                continue
            for d, u in p:
                if not s.step(d): break
                if s.map != m: s.settle(); return 'warp'
                if s.busy or s.pos != u[:2]: s.run(8); break
            else:
                s.run(2)
                if not s.busy: return 'ok'
        return 'fail'
    def turn(s, k):
        for i in range(8):
            if s.r8(s.me + 0x18) & 15 == k: return
            s.run(2, K[DIRS[k][0]]); s.run(10)
    def talk(s, x, y):
        w, h, g = s.grid(); spots = {}
        for d, (_, dx, dy) in DIRS.items():
            spots.setdefault((x - dx, y - dy), d)
            if 0 <= y - dy + 7 < h and 0 <= x - dx + 7 < w and s.beh(g[(y - dy + 7) * w + x - dx + 7] & 1023) == 128: spots.setdefault((x - 2 * dx, y - 2 * dy), d)
        for _ in range(5):
            r = s.goto(lambda a, b: (a, b) in spots)
            if r != 'ok': return r
            s.turn(spots[s.pos]); n = len(s.log); s.press('A', 4, 14)
            if s.busy or s.locked: return s.log[n:] if s.finish() else 'STUCK'
            s.run(20)
        return 'silent'
    def person(s, label):
        "walk to the person whose script ends in this and talk"
        i, o = next((i, o) for i, o in enumerate(MJ[s.map][1]['object_events']) if o['script'].endswith('_' + label)); x, y = o['x'], o['y']
        for _ in range(4):
            at = {q['id']: q for q in s.objs()}.get(i + 1)
            if at: x, y = at['x'], at['y']
            elif s.goto(lambda a, b: abs(a - x) + abs(b - y) <= 4, 3) not in ('ok',): return 'nopath'
            else: continue
            r = s.talk(x, y)
            if r != 'silent': return r
        return r
    def use(s, dest):
        "go through the door that leads to this map"
        mp = s.map; o = next(w for w in MJ[mp][1]['warp_events'] if w['dest_map'] == dest); x, y = o['x'], o['y']; W, h, d = s.grid(); v = d[(y + 7) * W + x + 7]; b = s.beh(v & 1023)
        if v >> 10 & 3 or b in (96, 105): r = s.goto((x, y + 1)); s.step(2)
        else:
            r = s.goto((x, y))
            if s.map == mp and s.pos == (x, y): s.step(ARROW[b]) if b in ARROW else s.run(60)
        for _ in range(100):
            if s.map != mp and not s.fading: break
            s.run(4)
        s.settle(900); return s.name
    def edge(s, d, nm):
        w, h, _ = s.grid(); w -= 15; h -= 14; k = dict(up=2, down=1, left=3, right=4)[d]
        r = s.goto(dict(up=lambda x, y: y == 0, down=lambda x, y: y == h - 1, left=lambda x, y: x == 0, right=lambda x, y: x == w - 1)[d])
        for _ in range(6):
            if s.name == nm: break
            s.step(k); s.settle(); s.busy and s.finish()
        s.run(60); print('==', s.name, s.pos, 'levels', [m[0] for m in s.party()], r, flush=True); return s.name == nm
    def finish(s, yes=True):
        "press through text and battles until the player is free again"
        last = None; idle = out = 0; t0 = s.L.e_frames()
        while s.L.e_frames() - t0 < 40000:
            if s.inbattle: s.fight(); last = None; t0 = s.L.e_frames(); continue
            if s.boxup:
                t = s.text()
                if t and t != last: s.log.append(t); last = t
            if s.field and not s.locked and s.ctx == 2 and not s.fading and not s.boxup:
                idle += 1
                if idle > 6: return True
                s.run(3); continue
            idle = 0
            if not s.field and not s.fading:
                out += 1
                if out > 12: s.press('B', 2, 10); continue
            else: out = 0
            s.press('B' if 'nickname' in (last or '') or not yes else 'A', 2, 6)
        s.shot('stuck'); print('STUCK', s.name, s.pos, last); return False
    def grass(s, n, mx=900):
        "walk in the grass (or a cave) near here until n battles happened"
        b0 = len(s.battles); w, h, d = s.grid(); m = s.map; g = {2, 3} | ({0, 8} if re.search('Cave|Tunnel|Hollow', s.name) else set())
        cs = {(x, y) for x, y, e in s.reach() if 0 <= x < w - 15 and 0 <= y < h - 14 and s.beh(d[(y + 7) * w + x + 7] & 1023) in g}; cs = [c for c in cs if any((c[0] + a, c[1] + b) in cs for _, a, b in DIRS.values())]
        if not cs: return 'no grass'
        x0, y0 = s.pos; s.goto(min(cs, key=lambda c: abs(c[0] - x0) + abs(c[1] - y0)))
        for i in range(mx):
            if s.busy: s.finish()
            if len(s.battles) - b0 >= n or s.map != m: return 'ok'
            x, y = s.pos; op = [k for k, (_, a, b) in DIRS.items() if (x + a, y + b) in cs]
            s.step(random.choice(op)) if op else s.goto(random.choice(cs))
        return 'few battles'
    # ------------------------------------------------ party and battle
    def cnt(s): return s.r8(s.r32(sy['gPlayerPartyCountPtr']))
    def mon(s, i): a = s.r32(sy['gPlayerPartyPtr']) + 100 * i; return s.r8(a + 84), s.r16(a + 86), s.r16(a + 88)
    def party(s): return [s.mon(i) for i in range(s.cnt())]
    def heal(s, low=1.1):
        "a visit to the Pokemon Center, if the team has less than this part of its HP"
        p = s.party()
        if all(m[1] for m in p) and sum(m[1] for m in p) > low * sum(m[2] for m in p): return
        s.heals += 1; n = sy['SPECIAL_HealPlayerParty']; s.script([0x25, n & 255, n >> 8, 2]); s.run(20); s.finish()
    def give(s, mons):
        "replace the party: (species, level, [moves])"
        k = s.block(sy['SH_EventScript_TestKit'], 40); p = s.r32(sy['gPlayerPartyPtr']); s.w8(s.r32(sy['gPlayerPartyCountPtr']), 0); [s.w8(p + q, 0) for q in range(600)]
        for sp, lv, mv in mons:
            s.script(list(k[:5] + bytes([0, 6]) + struct.pack('<HHI', CON['SPECIES_' + sp], lv, 1 << 2 | 1 << 4 | sum(1 << 17 + n for n in range(len(mv)))) + k[15:19] + b''.join(struct.pack('<H', CON['MOVE_' + m]) for m in mv) + b'\x02')); s.run(20); s.finish()
        return s.party()
    def side(s, i):
        q = s.block(sy['gBattleMons'] + 140 * i, 140); u = lambda o: q[o] | q[o + 1] << 8
        return dict(name=s.SPN.get(u(0), '?'), st=[u(2 + 2 * k) for k in range(5)], mv=[u(12 + 2 * k) for k in range(4)], pp=q[37:41], hp=u(42), mx=u(46), lv=q[44], ab=s.ABN.get(u(32), ''))
    def damage(s, a, d, m):
        if m not in s.MI: return 0
        n, v = s.MI[m]
        if v['cat'] == 'STATUS' or v['pow'] < 2: return 1
        if n in ('DREAM_EATER', 'SNORE', 'LAST_RESORT', 'FOCUS_PUNCH', 'SPIT_UP', 'BELCH', 'FAKE_OUT', 'FIRST_IMPRESSION', 'SELF_DESTRUCT', 'EXPLOSION') or ABSORB.get(d['ab']) == v['type']: return 0
        A, D = (a['st'][0], d['st'][1]) if v['cat'] == 'PHYSICAL' else (a['st'][3], d['st'][4]); S = s.D['S']; p = v['pow'] * (3 if v['eff'] == 'EFFECT_MULTI_HIT' else max(1, v['hits']))
        return ((2 * a['lv'] / 5 + 2) * p * A / max(D, 1) / 50 + 2) * .92 * eff(v['type'], S.get(d['name'], S['PIKACHU'])['types']) * (1.5 if v['type'] in S.get(a['name'], S['PIKACHU'])['types'] else 1) * (v['acc'] or 100) / 100
    def cursor(s, sym, k):
        c = s.r8(sy[sym])
        if k % 2 != c % 2: s.press('RIGHT' if k % 2 else 'LEFT', 3, 6)
        if k // 2 != c // 2: s.press('DOWN' if k // 2 else 'UP', 3, 6)
    def bag(s, pocket):
        s.run(6); s.cursor('gActionSelectionCursor', 1); s.press('A', 3, 90)
        for i in range(6):
            if s.r8(sy['gBagPosition'] + 5) == pocket: break
            s.press('RIGHT', 3, 40)
        s.press('A', 3, 20); s.press('A', 3, 60)
    def fight(s):
        t0 = tl = s.L.e_frames(); rec = dict(foes=[], map=s.name, log=[]); last = ''; pk = tr = balls = 0; trainer = s.r32(sy['gBattleTypeFlags']) >> 3 & 1; MV = sy['HandleInputChooseMove'] & ~1; PM = sy['CB2_UpdatePartyMenu'] & ~1
        while s.inbattle and s.L.e_frames() - t0 < 250000:
            t = dec(s.block(sy['gDisplayedStringBattle'], 200)); f = s.r32(sy['gBattlerControllerFuncs']) & ~1
            if s.L.e_frames() - tl > 6000: s.shot('stuck_battle'); print('STUCK in battle', rec['log'][-3:]); [s.w16(sy['gBattleMons'] + 140 + 42, 1)]; tl = s.L.e_frames()
            if t and t != last: last = t; tl = s.L.e_frames(); rec['log'].append(t.replace('/', ' '))
            if s.cb2 == PM:
                s.run(20); who = [i for i in range(1, s.cnt()) if s.mon(i)[1]]; pk += 1
                for _ in range(8):
                    if not who or s.r8(sy['gPartyMenu'] + 9) == who[pk // 3 % len(who)]: break
                    s.press('DOWN', 3, 8)
                s.press('A', 3, 20); s.press('A', 3, 40)
                if s.cb2 == PM: s.press('B', 3, 20)
                continue
            if f in ACT:
                a, b = s.side(0), s.side(1); tr += 1; x = (b['name'], b['lv']); x in rec['foes'] or rec['foes'].append(x)
                rec['log'].append('-- %d: %s L%d %d/%d against %s L%d %d/%d' % (tr, a['name'], a['lv'], a['hp'], a['mx'], b['name'], b['lv'], b['hp'], b['mx']))
                dm = [s.damage(a, b, m) if m and a['pp'][k] else -1 for k, m in enumerate(a['mv'])]; k = dm.index(max(dm))
                if tr > 150: s.shot('long'); print('LONG', rec['foes']); [s.w16(sy['gBattleMons'] + 140 + 42, 1)]
                if not trainer and b['name'] in s.want and s.cnt() < s.cap and balls < 6: balls += 1; s.bag(1); continue
                s.run(4); s.cursor('gActionSelectionCursor', 0); s.press('A', 3, 10)
                for _ in range(60):
                    if s.r32(sy['gBattlerControllerFuncs']) & ~1 == MV: break
                    s.run(2)
                else: continue
                s.run(4); s.cursor('gMoveSelectionCursor', k); s.press('A', 3, 16); continue
            if f == MV: s.press(random.choice(['RIGHT', 'DOWN', 'LEFT', 'UP']), 3, 6); s.press('A', 3, 12); continue
            s.press('B' if re.search('elete|orget|ickname', t) else 'A', 2, 5)
        for i in range(300):
            if s.field and not s.fading: break
            i > 60 and not s.inbattle and s.press('B', 2, 4); s.run(4)
        rec.update(outcome=s.r8(sy['gBattleOutcome']), turns=tr, party=s.party()); s.battles.append(rec); s.run(10)
        if not s.quiet: print('   [%s] %s: %s in %d turns -> %s' % (s.name, ' '.join('%s%d' % x for x in rec['foes']), {1: 'WON', 2: 'LOST', 4: 'RAN', 7: 'CAUGHT'}.get(rec['outcome'], rec['outcome']), tr, ' '.join('L%d:%d/%d' % m for m in rec['party'])), flush=True)
        return rec
