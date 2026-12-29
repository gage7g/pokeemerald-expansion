#!/usr/bin/env python3
"""West mainland in the Gen 4 look: Lumara City, Lumara North Road (+ Ridge Hollow cave), Cloud Ridge.
Run from the repo root; safe to run again. One map only: python3 dev_scripts/gen4/maps_lumara.py lumara|north|ridge"""
import json, math, os, random, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import refs, g4data, shmap
from gen4map import GMap, cls, GROUND
from g4data import hidden, cut_tree, smash_rock, boulder, item_ball
from shmap import s_, obj, trainer, sign, warp, npc_block, trainer_block, add_flag, set_party


# ================================================================ drawing helpers
import collections
import gen4map


def _edge_tables():
    """which path / light lawn tile the artists use for each pattern of borders, props left out"""
    T = {'p': collections.defaultdict(collections.Counter), 'l': collections.defaultdict(collections.Counter)}
    for ctx, c in gen4map.UN[0].items():
        k = ctx[0]
        if k not in T: continue
        same = [q == k for q in ctx[1:]]
        if any(q not in 'gplt' for q in ctx[1:]) or (k == 'l' and 'p' in ctx[1:]) or (k == 'p' and 'l' in ctx[1:]): continue
        T[k][_key(same)].update(c)
    return {k: {a: c.most_common(1)[0][0] for a, c in v.items()} for k, v in T.items()}


def _key(same):
    nw, n, ne, w, e, sw, s, se = same
    return (n, s, w, e) + tuple(bool(d or not p or not q) for d, p, q in ((nw, n, w), (ne, n, e), (sw, s, w), (se, s, e)))


EDGES = _edge_tables()


def tidy(g, b, paved=lambda x, y: False):
    """exact water banks, path and light-lawn edges, also right next to props"""
    W, H = g.w, g.h
    L = lambda x, y: g.g[min(max(y, 0), H - 1)][min(max(x, 0), W - 1)]
    wet = lambda x, y: L(x, y) in 'Ww'
    over = getattr(g, 'over', {})
    def put(x, y, t): b[y, x] = refs.full(t, g.sec)
    for y in range(H):
        for x in range(W):
            if (x, y) in g.fix or (x, y) in over or paved(x, y): continue
            k = L(x, y)
            if k in 'Ww':
                around = [L(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
                if 's' in around: continue
                N, S, A, E = not wet(x, y - 1), not wet(x, y + 1), not wet(x - 1, y), not wet(x + 1, y)
                nw, ne = not wet(x - 1, y - 1), not wet(x + 1, y - 1)
                sand = lambda i, j: L(x + i, y + j) == 'p' and not paved(x + i, y + j) and (x + i, y + j) not in over
                v = lambda a, b_, c, i, j: c if k == 'w' else b_ if sand(i, j) else a
                if N and A: t = v(0x1ed, 0x180, 0x122, 0, -1)
                elif N and E: t = v(0x1ee, 0x182, 0x124, 0, -1)
                elif N: t = v(0x1d1, 0x181, 0x123, 0, -1)
                elif A: t = v(0x1d8, 0x188, 0x195, -1, 0) if nw else v(0x1cb, 0x18e, 0x139, -1, 0)
                elif E: t = v(0x1da, 0x18a, 0x197, 1, 0) if ne else v(0x1cc, 0x18d, 0x138, 1, 0)
                elif nw: t = v(0x1d3, 0x1d3, 0x141, 0, 0)
                elif ne: t = v(0x1d4, 0x1d4, 0x140, 0, 0)
                else: t = 0x196 if k == 'w' else 0x1d9
                put(x, y, t)
            elif k in 'gltp' and y and wet(x, y - 1) and (x, y - 1) not in over:
                i = 0 if not wet(x - 1, y - 1) else 2 if not wet(x + 1, y - 1) else 1
                put(x, y, (0x132 if L(x, y - 1) == 'w' else 0x190 if k == 'p' else 0x1e0) + i)
            elif k in 'pl':
                same = [L(x + i, y + j) == k or (k == 'p' and ((x + i, y + j) in over or paved(x + i, y + j))) for i, j in gen4map.N8]
                t = EDGES[k].get(_key(same))
                if t is not None: put(x, y, t)
    return b


def level(g, x, y):
    """Ground height of a cell, so nothing is painted across a rim."""
    return (g.z[y][x], g.r[y][x]) if hasattr(g, 'z') else (g.lv[y][x], False)


def people(name):
    """Where people, items, signs and doors of a map are: decoration keeps away from them."""
    m = json.load(open('data/maps/%s/map.json' % name))
    return {(o['x'], o['y']) for c in ('object_events', 'warp_events', 'bg_events', 'coord_events') for o in m[c]}


def lawn(g, cx, cy, rx, ry, seed=0):
    """Light lawn with a soft round outline (never thinner than 2 cells, so every edge tile exists)."""
    n = random.Random(seed); a, c = n.uniform(0, 6.3), n.uniform(0, 6.3)
    def inside(x, y):
        if not (0 < x < g.w - 1 and 0 < y < g.h - 1): return False
        if any(g.g[y + j][x + i] not in 'gl' or (x + i, y + j) in g.fix or level(g, x + i, y + j) != level(g, x, y) for i in (-1, 0, 1) for j in (-1, 0, 1)): return False
        t = math.atan2((y - cy) / ry, (x - cx) / rx)
        return math.hypot((x - cx) / rx, (y - cy) / ry) < 1 + .14 * math.sin(2 * t + a) + .10 * math.sin(3 * t + c)
    want = {(x, y) for y in range(g.h) for x in range(g.w) if inside(x, y)}
    for _ in range(8):
        keep = {q for q in want if any(all((q[0] + i + u, q[1] + j + v) in want for u in (0, 1) for v in (0, 1)) for i in (-1, 0) for j in (-1, 0))}
        for x, y in list(keep):
            for i in (-1, 1):
                if (x + i, y + 1) in keep and (x + i, y) not in keep and (x, y + 1) not in keep: keep.discard((x + i, y + 1))
        if keep == want: break
        want = keep
    g.cells(want, 'l')


def ragged(g, seed, busy):
    """Tall grass drawn as blocks gets a ragged outline: corners go, a few tufts step out."""
    r = random.Random(seed)
    G = lambda x, y: g.g[y][x] if 0 <= x < g.w and 0 <= y < g.h and (x, y) not in g.fix else '#'
    side = lambda x, y, c: [d for d in ((0, -1), (1, 0), (0, 1), (-1, 0)) if G(x + d[0], y + d[1]) == c]
    cells = [(x, y) for y in range(1, g.h - 1) for x in range(1, g.w - 1)]
    off = [q for q in cells if G(*q) == 't' and len(side(*q, 't')) == 2 and len(side(*q, 'g')) == 2 and side(*q, 'g')[0][0] != -side(*q, 'g')[1][0] and r.random() < .75]
    on = [q for q in cells if G(*q) == 'g' and len(side(*q, 't')) == 1 and len(side(*q, 'g')) == 3 and r.random() < .3
          and all(level(g, q[0] + i, q[1] + j) == level(g, *q) for i in (-1, 0, 1) for j in (-1, 0, 1))
          and not any((q[0] + i, q[1] + j) in busy for i in (-1, 0, 1) for j in (-1, 0, 1))]
    g.cells(off, 'g'); g.cells([q for q in on if side(*q, 't')], 't')


FLOWER = 0x3a
PLANTS = [[(0, 0, FLOWER), (1, 0, FLOWER), (0, 1, FLOWER), (-1, 1, FLOWER), (1, -1, FLOWER)], [(0, 0, 0x32)], [(-1, 0, FLOWER), (0, 0, FLOWER), (0, -1, FLOWER), (1, 1, FLOWER)],
          [(0, -1, 0x16), (1, -1, 0x17), (0, 0, 0x1e), (1, 0, 0x1f), (0, 1, 0x26), (1, 1, 0x27)], [(0, 0, 0x39), (1, 0, FLOWER), (-1, 1, FLOWER)],
          [(0, -1, 0x13), (0, 0, 0x1b), (0, 1, 0x23)], [(0, 0, FLOWER), (1, 1, FLOWER), (-1, 0, FLOWER), (0, 1, FLOWER)], [(0, 0, 0x32), (1, 0, 0x32), (-1, 1, FLOWER)]]


def dress(g, b, busy, seed, kinds=PLANTS):
    """Something small in every stretch of lawn that is still empty; solid things keep a free ring around them."""
    r = random.Random(seed)
    plain = np.isin(b & 0x3ff, (0, 1, 8, 0xa, 0xb, 0x2a)) & ((b >> 10 & 3) == 0)
    ring = plain | np.isin(b & 0x3ff, (6, 7))   # grass with the edge of a tree on it
    spots = [(x, y) for y in range(2, g.h - 2) for x in range(2, g.w - 2)]
    r.shuffle(spots); n = 0
    for x, y in spots:
        if not ring[y - 2:y + 3, x - 2:x + 3].all(): continue
        kind = kinds[n % len(kinds)]
        if not all(plain[y + j, x + i] for i, j, v in kind): continue
        if any(max(abs(x - p), abs(y - q)) < 3 or (max(abs(x - p), abs(y - q)) < 8 and min(abs(x - p), abs(y - q)) < 2 and any(v != FLOWER for _, _, v in kind)) for p, q in busy): continue
        for i, j, v in kind: b[y + j, x + i] = refs.full(v, g.sec); plain[y + j, x + i] = ring[y + j, x + i] = False
        n += 1
    for x, y in spots:                          # narrower strips: a few flowers only
        if ring[y - 1:y + 3, x - 1:x + 3].all() and plain[y:y + 2, x:x + 2].all() and not any(max(abs(x - p), abs(y - q)) < 2 for p, q in busy):
            for i, j in ((0, 0), (1, 1)) if n % 2 else ((0, 1), (1, 0), (1, 1)): b[y + j, x + i] = refs.full(FLOWER, g.sec); plain[y + j, x + i] = ring[y + j, x + i] = False
            n += 1


def bench(g, x, y):                             # 3 wide, (x, y) = left end
    g.put(x, y, 0x70); g.put(x + 1, y, 0x6e, 1); g.put(x + 2, y, 0x72)


class City(GMap):
    """Set 11. S = paved street, T = tan stone; both get their curbs/borders by themselves."""
    def __init__(self, w, h, seed=1):
        super().__init__(w, h, 11, seed)
        self.c = [['.'] * w for _ in range(h)]
        self.odd = []
        self.over = {}                       # planks laid over water last

    def pave(self, x0, y0, x1, y1, k='S'):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.c[y][x] = k
                self.g[y][x] = 'p'

    def green(self, x0, y0, x1, y1, k='g'):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.c[y][x] = '.'
        self.rect(x0, y0, x1, y1, k)

    def put(self, x, y, t, coll=None):
        super().put(x, y, t, coll)

    def lay(self):
        """turn S/T cells into tiles (buildings must be placed already)"""
        rng = random.Random(7)
        W, H = self.w, self.h
        def kind(x, y):
            if not (0 <= x < W and 0 <= y < H): return '='
            if (x, y) in self.fix and self.fix[(x, y)] & 0x3ff == 0xfb: return self.c[y][x] if self.c[y][x] != '.' else 'g'
            if self.c[y][x] == '#' or self.lv[y][x] or (x, y) in self.fix and self.c[y][x] != '.': return '='
            if self.c[y][x] != '.': return self.c[y][x]
            return 'W' if self.g[y][x] in 'Ww' else 'g'
        NINE = {(1, 0, 1, 0): 0, (1, 0, 0, 0): 1, (1, 0, 0, 1): 2, (0, 0, 1, 0): 8, (0, 0, 0, 1): 10, (0, 1, 1, 0): 16, (0, 1, 0, 0): 17, (0, 1, 0, 1): 18}
        out = {}
        for y in range(H):
            for x in range(W):
                k = self.c[y][x]
                if k in '.#' or (x, y) in self.fix: continue
                if k == 'S':
                    b = lambda i, j: kind(x + i, y + j) == 'g'
                    base, plain, diag = 0x288, 0x291, {(-1, -1): 0x28b, (1, -1): 0x28c, (-1, 1): 0x293, (1, 1): 0x294}
                else:
                    b = lambda i, j: kind(x + i, y + j) in 'SgW'
                    base, plain, diag = 0x2e0, 0x2e9, {(-1, -1): 0x2eb, (1, -1): 0x2ec, (-1, 1): 0x2f3, (1, 1): 0x2f4}
                e = (int(b(0, -1)), int(b(0, 1)), int(b(-1, 0)), int(b(1, 0)))
                if any(e):
                    if e not in NINE: self.odd.append((x, y, k, e)); continue
                    out[(x, y)] = base + NINE[e]
                else:
                    d = [v for v in diag if b(*v)]
                    if len(d) > 1: self.odd.append((x, y, k, d))
                    out[(x, y)] = diag[d[0]] if d else plain
                    if k == 'T' and not d and kind(x - 1, y) == '=' and cls(self.fix[(x - 1, y)] & 0x3ff) == 'X' and (self.fix[(x - 1, y)] & 0x3ff) in (0x3ea, 0x3f2, 0x3fe, 0x3ff):
                        out[(x, y)] = 0x2ff
        for (x, y), t in list(out.items()):
            if t == 0x291:
                r = rng.random()
                if r < .035: out[(x, y)] = 0x29b
                elif r < .06 and out.get((x + 1, y)) == 0x291: out[(x, y)], out[(x + 1, y)] = 0x2a3, 0x2a4
                elif r < .066: out[(x, y)] = 0x29c
        for a in self.odd: print('  odd paving', a)
        return out

    def build(self):
        over = self.lay()
        b, bad = super().build()
        tidy(self, b, lambda x, y: 0 <= x < self.w and 0 <= y < self.h and self.c[y][x] in 'ST')
        for (x, y), t in over.items(): b[y, x] = refs.full(t, 11)
        for (x, y), t in self.over.items(): b[y, x] = 0x3000 | t           # walkable, bridge height
        dress(self, b, people('LumaraCity'), 3)
        over.update(self.over)
        return b, [v for v in bad if (v[0], v[1]) not in over and (v[0] + (v[2] == 'right'), v[1] + (v[2] == 'below')) not in over]

    def house(self, x, y, w, roof, front, seed=0, planter=False, top=None):
        """Stone town house. roof = rows of planks; front = string per column of the bottom storey:
        P pillar, W window, S slits, '.' plain, D door (needs plain left/right). List of strings = more storeys (top first)."""
        rng = random.Random(x * 91 + y * 7 + seed)
        fr = [front] if isinstance(front, str) else front
        P = lambda i, j, t: self.put(x + i, y + j, t)
        for i in range(w):
            e = 0 if i == 0 else 2 if i == w - 1 else 1
            P(i, 0, 0x3d0 + e)
            for j in range(roof): P(i, 1 + j, 0x3d8 + e)
            P(i, 1 + roof, 0x3e0 + e if e != 1 else rng.choice([0x3e1, 0x3e1, 0x320, 0x321, 0x322]))
        rows = []
        for u in fr[:-1]: rows.append((u, None))
        rows.append((fr[-1], 0)); rows.append((fr[-1], 1))
        up = {'P': 0x3ec, 'W': 0x3eb, 'S': 0x3d3, '.': 0x3ed, 'D': 0x3ee}
        dn = {'P': 0x3f4, 'W': 0x3f3, 'S': 0x3e4, '.': 0x3f1, 'D': 0x3f6}
        for j, (u, k) in enumerate(rows):
            for i in range(w):
                ch = u[i]
                Y = 2 + roof + j
                if k == 1:
                    t = dn[ch]
                    if i == 0: t = 0x3f0
                    elif i == w - 1: t = 0x3f2
                    elif u[i + 1] == 'D': t = 0x3f5
                    elif u[i - 1] == 'D': t = 0x3f7
                    if i == w - 1 and u[i - 1] == 'D': t = 0x3fe
                else:
                    t = up[ch] if k == 0 else (0x3d3 if ch == 'S' else 0x3ed)
                    if i == 0: t = 0x3e8
                    elif i == w - 1: t = 0x3ea
                    elif u[i - 1] == 'D' and k == 0: t = 0x3ef
                    if i == w - 1 and u[i - 1] == 'D' and k == 0: t = 0x3ff
                P(i, Y, t)
        Y = y + 2 + roof + len(rows) - 1          # last row
        if planter:
            self.put(x, Y - 1, 0x3a6); self.put(x + w - 1, Y - 1, 0x3a7)
            self.put(x, Y, 0x3ae); self.put(x + w - 1, Y, 0x3af)
            self.green(x, Y + 1, x + w - 1, Y + 1)
            for i in range(w): self.put(x + i, Y + 1, 0x23 if i in (0, w - 1) else 0x32)
        return Y

    def tower(self, x, y, w, roof, floors, dome=False, door=False):
        """Glass office tower, w >= 5 (door/dome: odd w)."""
        P = lambda i, j, t: self.put(x + i, y + j, t)
        m = w // 2
        def row(j, l, mid, r):
            for i in range(w): P(i, j, l if i == 0 else r if i == w - 1 else mid)
        row(0, 0x2a8, 0x2a9, 0x2aa)
        for j in range(roof): row(1 + j, 0x2b0, 0x2b1, 0x2b2)
        row(1 + roof, 0x2b8, 0x2b9, 0x2ba)
        if dome:
            for i in range(3):
                P(m - 1 + i, 0, 0x2c5 + i)
                for j in range(roof): P(m - 1 + i, 1 + j, 0x2cd + i)
                P(m - 1 + i, 1 + roof, 0x2d5 + i)
        def win(j, a):
            for i in range(w):
                P(i, j, a if i == 0 else a + 1 if i == 1 else a + 4 if i == w - 1 else a + 3 if i == w - 2 else a + 2)
        j = 2 + roof
        win(j, 0x2c0)
        for k in range(floors): win(j + 1 + k, 0x2c8)
        j += floors + 1
        for i in range(w):
            P(i, j, {0: 0x2d0, 1: 0x2d1, w - 2: 0x2d2, w - 1: 0x2d3}.get(i, 0x2ca))
            P(i, j + 1, {0: 0x2d8, 1: 0x2d9, w - 2: 0x2da, w - 1: 0x2db}.get(i, 0x2d4))
        if door:
            for i in range(3):
                P(m - 1 + i, j - 1, 0x2ab + i); P(m - 1 + i, j, 0x2b3 + i)
            P(m - 1, j + 1, 0x2bb); P(m, j + 1, 0x1bb); P(m + 1, j + 1, 0x2bd)
        return y + j + 1


class Mount(GMap):
    """Set 61. Grass terraces with real cliff edges, stairs, waterfalls.
    top(x0, y0, x1, y1, z)  ground on level z (0 = lowest); its south, west and east rims are drawn where the ground beside is lower.
    rock(x0, y0, x1, y1, z) solid rock with its top on level z (higher than the ground there); face(...) = extra rows of cliff face."""
    def __init__(self, w, h, seed=1):
        super().__init__(w, h, 61, seed)
        self.z = np.zeros((h, w), int)
        self.r = np.zeros((h, w), bool)
        self.over = {}
        self.odd = []

    def _set(self, x0, y0, x1, y1, z, r):
        self.z[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = z
        self.r[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = r

    def top(self, x0, y0, x1, y1, z): self._set(x0, y0, x1, y1, z * 10, False)
    def rock(self, x0, y0, x1, y1, z): self._set(x0, y0, x1, y1, z * 10 + 5, True)

    def tall(self, z, rows=1, xs=None):
        """make the south rim of level z one or more rows taller: cells under the rim become cliff face"""
        for n in range(rows):
            add = [(x, y) for y in range(1, self.h) for x in range(self.w)
                   if (xs is None or xs[0] <= x <= xs[1]) and self.z[y][x] < z * 10 - 5 and self.z[y - 1][x] >= z * 10 - 5 and (self.z[y - 1][x] == z * 10 or n)
                   and (n == 0 or (x, y - 1) in last)]
            for x, y in add: self.z[y][x] = z * 10 - 5; self.r[y][x] = True
            last = set(add)

    def Z(self, x, y): return self.z[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]

    def stairs(self, x, y, w, h=1):
        """w includes the two rails; (x, y) = left rail on the rim row"""
        for j in range(h):
            for i in range(w):
                t = (0x3b8 if j == 0 else 0x3e7) if i == 0 else (0x3ba if j == 0 else 0x3cf) if i == w - 1 else 0x3b9
                self.put(x + i, y + j, t)
        self.rect(x + 1, y, x + w - 2, y + h - 1, 'p')          # the road runs straight onto the stairs
        for i, t in ((0, 0x39d), (w - 1, 0x39e)):
            if (x + i, y - 1) not in self.fix: self.put(x + i, y - 1, t)

    def fall(self, x, y, h=2):
        """waterfall 3 wide, from the rim row down"""
        self.rect(x, y, x + 2, y + h - 1, 'W')
        for j in range(h):
            for i in range(3):
                self.put(x + i, y + j, ((0x2e8, 0x219, 0x2e9) if j == 0 else (0x228, 0x229, 0x22a) if j == h - 1 else (0x220, 0x221, 0x222))[i])

    def bridge(self, x0, y0, x1, sea=True):
        """planks from x0 to x1, 3 rows walkable (y0..y0+2)"""
        for x in range(x0, x1 + 1):
            for j, t in enumerate((0x37f, 0x387, 0x38f)): self.over[(x, y0 + j)] = t

    def build(self):
        W, H = self.w, self.h
        for y in range(H):
            for x in range(W):
                if (x, y) in self.fix: continue
                k = self.Z(x, y)
                lo = lambda i, j: self.Z(x + i, y + j) < k
                if self.r[y][x]:
                    u, d, l, r = lo(0, -1), lo(0, 1), lo(-1, 0), lo(1, 0)
                    def rk(i, j):
                        X, Y = min(max(x + i, 0), W - 1), min(max(y + j, 0), H - 1)
                        return 'c' if self.r[Y][X] else 'W' if self.g[Y][X] in 'Ww' else 'g'
                    if u and l: t = {'c': 0xeb, 'g': 0xe8, 'W': 0x120}[rk(-1, -1)]
                    elif u and r: t = {'c': 0xec, 'g': 0xea, 'W': 0x121}[rk(1, -1)]
                    elif d and l: t = 0x128 if rk(-1, 0) == rk(0, 1) == 'W' else {'c': 0xf3}.get(rk(-1, 1), 0xf8)
                    elif d and r: t = 0x129 if rk(1, 0) == rk(0, 1) == 'W' else {'c': 0xf4}.get(rk(1, 1), 0xfa)
                    elif u: t = 0xe9
                    elif d: t = 0xf9
                    elif l: t = 0xf0
                    elif r: t = 0xf2
                    elif lo(-1, -1): t = 0x107
                    elif lo(1, -1): t = 0x10f
                    elif lo(1, 1): t = 0x100
                    elif lo(-1, 1): t = 0x101
                    else: t = 0x71
                    self.put(x, y, t)
                else:
                    d, l, r = lo(0, 1), lo(-1, 0), lo(1, 0)
                    p = self.g[y][x] == 'p'
                    if self.g[y][x] in 'Ww': continue
                    t = None
                    if l and r or lo(0, -1): self.odd.append((x, y))
                    if d and l: t = 0x3f8 if p else 0x3ab if self.r[min(y + 1, H - 1)][x] else 0x3b0
                    elif d and r: t = 0x3fc if p else 0x3ac if self.r[min(y + 1, H - 1)][x] else 0x3b2
                    elif d: t = 0x3f9 if p else 0x3b1
                    elif l: t = 0x3f0 if p else 0x3a8
                    elif r: t = 0x3f2 if p else 0x3aa
                    elif lo(-1, 1): t = 0x3ed if p else 0x3b6
                    elif lo(1, 1): t = 0x3ec if p else 0x3b5
                    if t: self.put(x, y, t)
        if self.odd: print('  odd terrace cells', self.odd[:20])
        b, bad = super().build()
        tidy(self, b)
        for (x, y), t in self.over.items(): b[y, x] = 0x3000 | t
        dress(self, b, people(self.name), 5)
        return b, [v for v in bad if (v[0], v[1]) not in self.over and (v[0] + (v[2] == 'right'), v[1] + (v[2] == 'below')) not in self.over]


def big_rock(g, x, y):
    for i, t in enumerate((0x110, 0x111, 0x118, 0x119)): g.put(x + i % 2, y + i // 2, t)


def small_rock(g, x, y):
    for i, t in enumerate((0x1cd, 0x1ce, 0x1d5, 0x1d6)): g.put(x + i % 2, y + i // 2, t)


def cave_mouth(g, x, y, open_=True):
    """3 wide, 2 tall, bottom rows of a cliff; (x, y) = top-left; the hole is (x+1, y+1)."""
    for i, t in enumerate((0xed, 0xee, 0xef)): g.put(x + i, y, t, 1)
    for i, t in enumerate((0xf5, 0xf6, 0xf7)): g.put(x + i, y + 1, t, None if i == 1 and open_ else 1)


# ================================================================ Lumara City
def cypress(g, x, y):                    # 1 wide, 2 tall
    g.put(x, y, 0x1b); g.put(x, y + 1, 0x23)


def gym_building(g, x, y, tan=True):     # 7 wide, 7 tall (row 0 = roof tips); door at (x+3, y+5)
    for i, t in enumerate((0x1ea, 0x1eb, 0x1ec)): g.put(x + 2 + i, y, t)
    for i in range(7): g.put(x + i, y + 1, 0x1f0 + i, 0 if i in (0, 6) else 1)
    if tan: g.stamp('SAFFRON_CITY', 43, 9, 49, 12, x, y + 3 - 1)


def lumara_map():
    g = City(70, 66, seed=3)
    # ---- sea and coast
    g.rect(0, 51, 69, 65, 'W')
    g.pave(10, 7, 65, 50)
    g.green(0, 0, 9, 50); g.green(10, 0, 69, 4); g.green(66, 0, 69, 50)
    g.rect(0, 51, 7, 57, 'g'); g.rect(0, 58, 5, 58, 'g'); g.rect(8, 51, 8, 54, 'g')
    g.rect(9, 51, 25, 53, 's'); g.rect(9, 54, 21, 54, 's'); g.rect(9, 55, 17, 56, 's'); g.rect(8, 55, 13, 57, 's')
    g.rect(63, 51, 69, 53, 'g'); g.rect(65, 54, 69, 57, 'g')
    g.cells([(x, y) for y, a, c in ((57, 58, 60), (58, 57, 62), (59, 57, 63), (60, 58, 63), (61, 59, 62)) for x in range(a, c + 1)], 's')          # islet (Surf)
    # ---- cliff with old Victory Road
    g.green(0, 0, 21, 17)
    g.cliff(0, 0, 21, 9); g.cliff(0, 0, 18, 11); g.cliff(0, 0, 7, 13)
    g.cliff(0, 0, 19, 6, 2); g.cliff(0, 0, 15, 8, 2); g.cliff(0, 0, 5, 10, 2); g.cliff(0, 0, 12, 4, 3); g.cliff(0, 0, 17, 2, 3)
    cave_mouth(g, 11, 10, open_=False)
    g.rect(11, 13, 13, 17, 'p')
    for x, y in ((9, 12), (15, 12)): g.put(x, y, 0x39)
    g.put(11, 12, 0x39); g.put(13, 12, 0x39)
    g.put(15, 14, 0xfb); g.put(16, 16, 0x32); g.put(15, 16, 0x32); g.put(21, 11, 0x39); bench(g, 17, 17)
    lawn(g, 18.2, 14, 2.8, 2.6, 4)
    # ---- north gate and wall
    g.trees(22, 0, 45, 6); g.trees(52, 0, 69, 6)
    g.rect(46, 0, 51, 6, 'g'); g.rect(47, 0, 50, 6, 'p')
    for a, b in ((22, 45), (52, 65)):
        for x in range(a, b + 1):
            g.c[5][x] = g.c[6][x] = '#'
            g.put(x, 5, 0x319 if x == a else 0x331 if x == b else 0x31a + x % 2)
            g.put(x, 6, 0x3c5 if x == a else 0x3f2 if x == b else 0x3e4 if x % 5 == 2 else 0x3e3)
    # ---- woods: west (with the hidden garden) and east
    g.trees(0, 14, 9, 24); g.trees(0, 24, 1, 34); g.trees(8, 24, 9, 26); g.trees(8, 30, 9, 34); g.trees(0, 34, 9, 50)
    g.put(8, 27, 0x32); g.put(9, 27, 0x32); g.put(8, 28, 0x32); g.put(9, 28, 0x32); g.put(8, 30, 0x16, 1); g.put(9, 30, 0x17, 1)
    g.put(3, 26, 0x32); g.put(6, 26, 0x32); g.put(2, 31, 0x39)
    lawn(g, 4.6, 29.4, 2.4, 2.9, 7)
    g.trees(66, 6, 69, 26); g.trees(66, 32, 69, 50)
    g.rect(67, 28, 69, 31, 'p'); g.pave(66, 28, 66, 31)
    for x in range(66, 70): g.put(x, 32, 0x16 + x % 2, 1); g.put(x, 27, 0x32)
    g.put(68, 57, 0x32); g.put(69, 57, 0x32)
    g.trees(0, 50, 7, 56); g.trees(66, 50, 69, 56)
    # ================ north half
    g.tower(31, 10, 11, 4, 8, dome=True, door=True)          # HELIX head office, door (36, 26)
    g.pave(29, 26, 43, 37, 'T'); g.pave(28, 28, 44, 36, 'T'); g.pave(31, 38, 41, 38, 'T')
    for x0 in (31, 38):                                      # hedges by the door
        g.green(x0, 27, x0 + 3, 27)
        for i in range(4): g.put(x0 + i, 27, 0x32)
    g.green(33, 30, 39, 35)
    for j, r in enumerate(((0, 0x264, 0x265, 0x266, 0), (0x26b, 0x26c, 0x26d, 0x26e, 0x26f), (0x273, 0x274, 0x275, 0x267, 0x277), (0, 0x27c, 0x27d, 0x27e, 0))):
        for i, t in enumerate(r):
            if t: g.put(34 + i, 31 + j, t)
    for x, y in ((33, 30), (39, 30), (33, 35), (39, 35)): g.put(x, y, 0x32)
    g.tower(24, 13, 5, 3, 5); g.pave(24, 26, 28, 26, 'T'); 
    g.house(11, 20, 7, 2, '.WS.D.P'); g.pave(11, 26, 17, 27, 'T')
    g.house(18, 21, 5, 1, '.PWP.', planter=True)
    g.green(24, 9, 28, 11)                                   # pocket garden behind the office tower
    g.tree(24, 9); g.tree(27, 9); cypress(g, 26, 9); g.put(26, 11, 0x32)
    # tree beds along the avenue
    g.green(43, 9, 44, 24)
    for y in (9, 13, 17, 21): g.tree(43, y); g.put(43, y + 3, 0x32); g.put(44, y + 3, 0x32)
    for a, b in ((10, 24), (35, 46)):                        # median
        g.green(48, a, 49, b)
        for k, y in enumerate(range(a, b - 1, 3)):
            cypress(g, 48, y); cypress(g, 49, y); g.put(48, y + 2, 0x32); g.put(49, y + 2, 0x32)
    g.tower(53, 8, 7, 2, 4); g.pave(53, 19, 60, 19, 'T')
    g.tower(60, 12, 5, 2, 7); g.pave(53, 26, 64, 26, 'T')
    g.house(53, 20, 7, 2, '.D.SWP.')
    g.green(61, 8, 65, 10); g.tree(61, 8); g.tree(63, 8)
    for a, b in ((13, 25), (54, 63)):                        # west and east medians
        g.green(a, 30, b, 31)
        for k, x in enumerate(range(a, b + 1)):
            if k % 3 == 0: cypress(g, x, 30)
            else: g.put(x, 31, 0x32); g.put(x, 30, 0x1b if k < 0 else 0x32)
    # ================ south half
    g.pave(11, 35, 27, 39, 'T'); g.pave(12, 40, 25, 40, 'T')
    g.stamp('SAFFRON_CITY', 22, 34, 26, 38, 12, 34)
    g.stamp('SAFFRON_CITY', 38, 18, 41, 21, 19, 35)
    g.put(13, 39, 0x31c); g.put(15, 39, 0x31d)
    g.put(19, 38, 0x179); g.green(17, 35, 18, 38); g.put(17, 35, 0x32); g.put(18, 35, 0x32); cypress(g, 17, 36); cypress(g, 18, 36); g.put(17, 38, 0x32); g.put(18, 38, 0x32)
    g.house(23, 34, 4, 1, '.WP.')
    g.house(11, 42, 6, 1, '.WPSW.'); g.house(17, 42, 5, 1, '.PWP.', planter=True); g.house(22, 42, 5, 1, '.SWP.')
    # park
    g.green(28, 40, 44, 46)
    g.trees(28, 40, 31, 42); g.trees(41, 44, 44, 46); g.tree(43, 40)
    g.rect(31, 43, 36, 45, 'w'); g.rect(32, 42, 35, 42, 'w')
    g.rect(37, 40, 38, 43, 'p'); g.rect(38, 42, 39, 46, 'p')
    for x, y in ((40, 40), (41, 40), (40, 41), (42, 40), (41, 43), (30, 43), (29, 43), (30, 46)): g.put(x, y, FLOWER)
    bench(g, 40, 42)
    for x, y in ((28, 45), (29, 46), (40, 44), (33, 41)): g.put(x, y, 0x32)
    g.put(36, 40, 0x5c, 1); g.put(36, 41, 0x64)
    # gym block
    g.green(52, 34, 65, 36); g.green(52, 37, 60, 38)
    g.pave(52, 39, 60, 42, 'T')
    gym_building(g, 53, 34)
    g.trees(62, 34, 65, 36)
    for x in (52, 60):
        cypress(g, x, 34)
        for y in (36, 37, 38): g.put(x, y, 0x32)
    g.house(52, 44, 6, 1, '.PWSP.'); g.tower(61, 37, 5, 2, 5); g.pave(61, 49, 65, 49, 'T')
    for x, y in ((45, 34), (42, 29), (57, 41), (59, 28)): g.put(x, y, 0xfb)          # signs
    g.put(8, 53, 0x39); g.put(8, 54, 0x32)
    for y in (52, 53, 54): g.put(9, y, 0x16e)
    # ================ waterfront
    for x0, n in ((28, 4), (38, 5), (53, 5)):
        g.green(x0, 50, x0 + n - 1, 50)
        for i in range(n): g.put(x0 + i, 50, 0x32)
    for y in range(51, 61):
        for x in range(47, 51): g.over[(x, y)] = 0x1c5 if x == 47 else 0x1c7 if x == 50 else 0x1c6
    for y in (59, 60, 61):
        for x in range(44, 54): g.over[(x, y)] = 0x1c5 if x == 44 else 0x1c7 if x == 53 else 0x1c6
    for x, y in ((27, 56), (33, 54), (39, 59), (54, 54), (3, 61), (20, 60), (65, 60)): big_rock(g, x, y)
    for x, y in ((30, 59), (43, 54), (57, 63), (24, 57), (10, 61), (62, 55), (36, 62), (60, 55)): small_rock(g, x, y)
    for x, y in ((8, 51), (8, 52), (7, 57)): g.put(x, y, 0x32)
    for x, y in ((12, 52), (13, 53), (23, 52), (10, 56)): g.put(x, y, 0x83)
    return g


# ================================================================ Lumara North Road
def rims(g, z, steps, rows=1):
    for x0, x1, yb in steps: g.top(x0, 0, x1, yb, z)


def walls(g, left, right, z):
    """rock on both sides: lists of (y0, y1, width)"""
    for y0, y1, n in left: g.rock(0, y0, n - 1, y1, z)
    for y0, y1, n in right: g.rock(g.w - n, y0, g.w - 1, y1, z)


def rocks(g, pts, t=0x356):
    for x, y in pts: g.put(x, y, t)


def north_map():
    g = Mount(54, 64, seed=5); g.name = 'LumaraNorthRoad'
    rims(g, 1, [(0, 9, 47), (10, 20, 45), (21, 27, 47), (28, 38, 44), (39, 53, 42)])
    rims(g, 2, [(0, 14, 30), (15, 25, 32), (26, 33, 29), (34, 43, 31), (44, 53, 28)])
    rims(g, 3, [(0, 16, 15), (17, 27, 17), (28, 38, 14), (39, 53, 11)])
    g.tall(1); g.tall(2, 2, (0, 25)); g.tall(2, 1, (26, 53)); g.tall(3, 1, (0, 38)); g.tall(3, 2, (39, 53))
    walls(g, [(0, 20, 3), (21, 36, 4), (37, 50, 3), (51, 63, 2)], [(0, 9, 5), (10, 26, 3), (27, 44, 4), (45, 63, 3)], 5)
    walls(g, [(0, 12, 1), (18, 33, 2), (40, 48, 1)], [(0, 6, 3), (14, 22, 1), (30, 41, 2), (50, 60, 1)], 6)
    # ---- river: lake on top, three falls, lake at the bottom
    g.rect(19, 8, 28, 11, 'W'); g.rect(21, 7, 27, 12, 'W'); g.rect(21, 13, 26, 14, 'W'); g.rect(22, 15, 24, 16, 'W'); g.rect(29, 8, 30, 10, 'W')
    g.rect(20, 19, 26, 19, 'W'); g.rect(22, 20, 24, 20, 'W'); g.rect(22, 21, 24, 24, 'W'); g.rect(22, 25, 31, 26, 'W'); g.rect(29, 27, 31, 28, 'W')
    g.rect(27, 31, 33, 33, 'W'); g.rect(29, 34, 31, 43, 'W')
    g.rect(28, 46, 36, 49, 'W'); g.rect(30, 50, 44, 55, 'W'); g.rect(33, 56, 42, 57, 'W'); g.rect(37, 48, 41, 49, 'W'); g.rect(36, 58, 40, 58, 'W'); g.rect(29, 51, 29, 53, 'W')
    g.fall(22, 17); g.fall(29, 29); g.fall(29, 44)
    # ---- the road
    g.rect(24, 58, 27, 63, 'p'); g.rect(21, 57, 26, 59, 'p'); g.rect(18, 54, 22, 58, 'p'); g.rect(15, 50, 19, 55, 'p'); g.rect(14, 47, 16, 52, 'p')
    g.stairs(13, 45, 5, 2)
    g.rect(14, 41, 16, 44, 'p'); g.rect(15, 38, 19, 42, 'p'); g.rect(18, 37, 38, 39, 'p'); g.rect(36, 33, 38, 38, 'p')
    g.bridge(28, 37, 32)
    g.stairs(35, 31, 5, 2)
    g.rect(36, 26, 38, 30, 'p'); g.rect(34, 22, 38, 26, 'p'); g.rect(9, 21, 36, 23, 'p'); g.rect(8, 17, 10, 22, 'p')
    g.bridge(21, 21, 25)
    g.stairs(7, 15, 5, 2)
    g.rect(8, 8, 10, 14, 'p'); g.rect(9, 5, 13, 9, 'p'); g.rect(12, 3, 31, 5, 'p'); g.rect(30, 0, 33, 4, 'p')
    # ---- ground 0: foothill woods
    g.trees(3, 57, 16, 65); g.trees(17, 61, 22, 65); g.trees(29, 61, 48, 65); g.trees(9, 49, 12, 53); g.trees(9, 55, 12, 57)
    for x in range(9, 13): g.put(x, 55, 0x16 + (x + 1) % 2, 1)
    g.rect(3, 51, 6, 54, 't'); g.rect(4, 55, 6, 56, 't'); g.rect(7, 50, 8, 52, 't')
    g.rect(20, 50, 24, 52, 't'); g.rect(22, 53, 25, 54, 't'); g.rect(21, 49, 23, 49, 't')
    g.rect(45, 53, 49, 56, 't'); g.rect(46, 57, 48, 58, 't')
    g.rect(37, 52, 40, 53, 'g'); g.rect(38, 51, 40, 51, 'g'); g.rect(36, 53, 36, 53, 'W')     # islet (Surf)
    g.tree(48, 57); g.tree(41, 44); g.tree(43, 45); g.tree(24, 49)
    rocks(g, [(28, 57), (45, 51), (40, 46), (19, 48), (26, 55), (12, 48)])
    small_rock(g, 32, 52); big_rock(g, 40, 55); small_rock(g, 34, 47)
    # ---- ground 1: meadow and the hollow
    g.rect(5, 34, 10, 37, 't'); g.rect(4, 38, 8, 40, 't'); g.rect(10, 35, 12, 36, 't')
    g.rect(33, 41, 36, 43, 't'); g.rect(36, 40, 42, 41, 't'); g.rect(40, 38, 43, 39, 't')
    g.trees(4, 41, 9, 43); g.trees(4, 43, 7, 45); g.tree(25, 43); g.tree(11, 39); g.tree(20, 40); g.tree(12, 33)
    cave_mouth(g, 18, 33); g.rect(18, 35, 20, 36, 'p')
    g.trees(40, 33, 41, 35); g.trees(46, 36, 49, 40)
    for x in range(46, 50): g.put(x, 36, 0x16 + x % 2, 1)
    rocks(g, [(44, 33), (44, 35), (45, 36)])
    rocks(g, [(17, 35), (23, 35), (33, 35), (34, 40), (11, 43)])
    # ---- ground 2: river terrace
    g.rect(5, 26, 11, 28, 't'); g.rect(8, 25, 13, 26, 't'); g.rect(4, 24, 6, 27, 't')
    g.rect(41, 23, 46, 25, 't'); g.rect(43, 22, 48, 23, 't')
    g.trees(4, 18, 7, 22); g.trees(11, 18, 16, 20); g.trees(35, 16, 38, 20); g.trees(39, 14, 40, 20)
    g.tree(18, 24); g.tree(32, 25); g.tree(40, 26); g.tree(12, 27); g.trees(47, 24, 50, 26)
    g.rect(41, 20, 50, 20, 'R')
    cave_mouth(g, 44, 12); 
    rocks(g, [(41, 14), (49, 15), (50, 18), (18, 20), (28, 20), (42, 28), (20, 25)])
    # ---- ground 3: below the town
    g.trees(3, 0, 28, 2); g.trees(35, 0, 48, 4); g.trees(3, 2, 6, 8)
    g.rect(4, 10, 6, 13, 't'); g.rect(12, 11, 16, 13, 't'); g.rect(14, 9, 17, 11, 't')
    g.rect(37, 6, 38, 9, 't'); g.rect(33, 8, 36, 9, 't'); g.rect(36, 8, 42, 9, 't')
    g.tree(17, 6); g.tree(35, 11); g.tree(43, 7); g.tree(46, 6); g.tree(5, 12 - 4)
    rocks(g, [(18, 10), (31, 7), (20, 14), (39, 6), (40, 10)])
    small_rock(g, 25, 9)
    for x, y in ((22, 60), (28, 62), (12, 47), (17, 47), (18, 44), (12, 44), (34, 34), (40, 31 + 1), (12, 24), (6, 17), (12, 17), (34, 6), (29, 2), (7, 14), (39, 21), (39, 22), (13, 43), (28, 40), (26, 36), (32, 36)): 
        if (x, y) not in g.fix and g.g[y][x] in 'gl' and not g.r[y][x]: g.put(x, y, 0x32 if g.g[y][x] == 'g' else 0x32)
    g.put(28, 60, 0x43); g.put(28, 61, 0x4b); g.put(28, 62, 0x32)       # signs
    g.put(35, 5, 0x43); g.put(35, 6, 0x4b); g.put(16, 36, 0x4c)
    for i, a in enumerate(((46.8, 48, 2.4, 3.3), (23.6, 42, 2.8, 2.4), (17, 28.4, 4, 2), (31, 18, 3.2, 1.8), (45.6, 16.6, 3.2, 1.7), (32.4, 12, 2.4, 1.6))): lawn(g, *a, i + 2)
    ragged(g, 3, people('LumaraNorthRoad'))
    for x, y in ((30, 58), (31, 58), (31, 59), (32, 59), (33, 60)): g.put(x, y, FLOWER)
    return g


# ================================================================ Cloud Ridge
def tiles(g, x, y, rows, coll=None):
    for j, r_ in enumerate(rows):
        for i, t in enumerate(r_):
            if t: g.put(x + i, y + j, t, coll)


def centre(g, x, y):                    # 5 x 5, door (x+2, y+4)
    g.stamp('ONE_ISLAND', 12, 1, 16, 5, x, y)
    g.put(x + 1, y + 5, 0x1c2); g.put(x + 3, y + 5, 0x1c4)


def mart(g, x, y):                      # 4 x 4, door (x+2, y+3)
    tiles(g, x, y, ((0x161, 0x162, 0x163, 0x164), (0x169, 0x16a, 0x16b, 0x16c), (0x171, 0x172, 0x173, 0x174), (0x179, 0x17a, 0x1bb, 0x17c)))


def dojo(g, x, y, w=11):
    """long red-roofed hall with a raised middle roof; door (x + w//2, y + 5)"""
    def roof(X, Y, n, row): tiles(g, X, Y, [[row[0]] + [row[1]] * (n - 2) + [row[2]]])
    roof(x + 2, y, w - 4, (0x31c, 0x31d, 0x31f)); roof(x + 2, y + 1, w - 4, (0x380, 0x381, 0x383)); roof(x + 2, y + 2, w - 4, (0x388, 0x389, 0x38b))
    for X in (x, x + w - 2): tiles(g, X, y + 2, [(0x31c, 0x31f)])
    roof(x, y + 3, w, (0x380, 0x381, 0x383)); roof(x, y + 4, w, (0x388, 0x389, 0x38b))
    m = w // 2
    f = [0x2ae] * w; f[0], f[-1] = 0x296, 0x2af
    for i in (2, w - 3): f[i] = 0x2ad
    f[m] = 0x297
    tiles(g, x, y + 5, [f])


def ridge_map():
    g = Mount(54, 56, seed=9); g.name = 'CloudRidge'
    rims(g, 1, [(0, 12, 42), (13, 24, 44), (25, 38, 42), (39, 53, 39)])
    rims(g, 2, [(0, 10, 26), (11, 25, 28), (26, 37, 25), (38, 53, 23)])
    rims(g, 3, [(0, 8, 13), (9, 27, 15), (28, 36, 12), (37, 53, 9)])
    g.tall(1); g.tall(2); g.tall(3, 1, (0, 36)); g.tall(3, 2, (37, 53))
    walls(g, [(0, 17, 4), (18, 33, 3), (34, 47, 4), (48, 55, 3)], [(0, 12, 3), (13, 30, 4), (31, 44, 3), (45, 55, 5)], 5)
    g.rock(0, 0, 53, 1, 5); g.rock(0, 0, 9, 2, 5); g.rock(30, 0, 41, 2, 5)
    g.rock(0, 0, 21, 0, 6); g.rock(28, 0, 53, 0, 6); walls(g, [(0, 9, 2), (20, 30, 1), (36, 45, 2)], [(0, 8, 1), (15, 27, 2), (46, 55, 3)], 6)
    # stream
    g.rect(23, 4, 25, 14, 'W'); g.rect(21, 3, 26, 5, 'W'); g.fall(23, 15); g.rect(21, 17, 28, 19, 'W'); g.rect(22, 20, 27, 20, 'W')
    # road
    g.rect(30, 44, 33, 55, 'p'); g.stairs(29, 42, 6, 2); g.rect(30, 37, 33, 41, 'p')
    g.rect(8, 38, 36, 40, 'p'); g.rect(34, 36, 46, 37, 'p'); g.rect(39, 35, 41, 37, 'p'); g.rect(17, 30, 19, 38, 'p')
    g.stairs(16, 28, 5, 2); g.rect(17, 23, 19, 27, 'p'); g.rect(9, 23, 33, 24, 'p'); g.rect(9, 22, 10, 24, 'p')
    g.rect(31, 14, 33, 24, 'p'); g.rect(33, 19, 40, 20, 'p'); g.stairs(30, 12, 5, 2)
    g.rect(31, 8, 33, 11, 'p'); g.rect(14, 8, 35, 10, 'p'); g.rect(33, 6, 36, 9, 'p'); g.rect(35, 5, 47, 7, 'p'); g.bridge(22, 8, 26)
    # buildings
    centre(g, 7, 32); mart(g, 38, 31)
    dojo(g, 10, 2)
    g.stamp('TWO_ISLAND', 32, 6, 36, 9, 8, 18)
    g.stamp('THREE_ISLAND', 2, 28, 6, 31, 38, 15)
    g.rect(29, 28, 32, 29, 'l'); g.stamp('TWO_ISLAND', 25, 1, 32, 4, 27, 26)
    # ---- the way in: woods below the town
    g.tree(5, 44); g.trees(11, 47, 16, 49); g.trees(3, 49, 28, 57); g.trees(35, 49, 48, 57); g.trees(39, 43, 40, 45); g.trees(42, 42, 49, 44); g.trees(42, 44, 47, 46)
    g.put(28, 46, 0x43); g.put(28, 47, 0x4b)
    rocks(g, [(27, 48), (17, 48), (35, 45)])
    # ---- lower terrace: market square
    for x in (5, 13): cypress(g, x, 35)
    g.trees(4, 27 + 1, 9, 30); g.trees(4, 37, 5, 41); g.tree(12, 30); g.tree(14, 33)
    g.put(26, 33, 0x5c); g.put(26, 34, 0x64)
    g.trees(40, 26, 49, 28); g.stamp('TWO_ISLAND', 32, 6, 36, 9, 44, 31); g.rect(45, 35, 46, 37, 'p'); g.tree(36, 29); g.tree(48, 35)
    g.tree(21, 41)
    for x, y in ((22, 30), (21, 30), (37, 33), (37, 34), (15, 41), (16, 41), (28, 41), (35, 41), (12, 41), (24, 41), (49, 33), (43, 34), (15, 30), (21, 32)): g.put(x, y, 0x32)
    rocks(g, [(10, 30), (42, 33), (50, 31)])
    # ---- middle terrace: homes and gardens
    g.trees(4, 16, 5, 22); g.trees(6, 16, 7, 20); g.trees(14, 18, 15, 22)
    for x in range(4, 9): g.put(x, 25, 0x66)                                     # fence on the edge
    for x in range(35, 38): g.put(x, 23, 0x66)
    for x in range(41, 47): g.put(x, 22, 0x66)
    for x in (37, 43): g.put(x, 15, 0x393)                                       # the back fence of the red house runs from wood to wood
    g.trees(44, 13, 49, 17); g.tree(35, 15); g.tree(29, 15); g.tree(18, 18)
    for x, y in ((37, 18), (43, 18), (13, 21), (7, 24), (12, 26), (22, 22), (23, 22), (27, 22), (28, 22), (29, 21), (35, 22), (36, 18), (29, 19)): g.put(x, y, 0x32)
    rocks(g, [(11, 17), (20, 21), (49, 21), (34, 17), (16, 17)])
    small_rock(g, 25, 18)
    # ---- top terrace: the dojo yard
    g.put(12, 8, 0x4a, 1); g.put(12, 9, 0x52)
    g.trees(4, 4, 5, 10); g.trees(6, 4, 7, 8)
    for x in range(10, 22): g.put(x, 14, 0x66)
    rocks(g, [(9, 11), (11, 12), (20, 12), (18, 13), (14, 12)])
    cypress(g, 9, 6); cypress(g, 21, 6)
    # ---- the shrine and the overlook
    g.trees(28, 3, 31, 5); g.tree(33, 3)
    for x, y in ((41, 3), (41, 4), (43, 4), (47, 4), (43, 3), (47, 3), (49, 3), (49, 4), (45, 4)): g.put(x, y, FLOWER)
    g.put(44, 3, 0x4c); g.put(45, 3, 0xfb); g.put(46, 3, 0x4c)
    for x in (42, 48): g.put(x, 3, 0x4a, 1); g.put(x, 4, 0x52)
    for x in (40, 50): cypress(g, x, 3)
    for x, y in ((39, 4), (38, 4), (41, 8), (49, 8), (50, 8), (39, 8), (38, 8)): g.put(x, y, 0x32)
    bench(g, 20, 37); bench(g, 12, 37); bench(g, 40, 21); bench(g, 25, 47)
    for i, a in enumerate(((31, 33.6, 5, 2.8), (38, 46.8, 2.6, 1.5), (13.6, 25.8, 2.6, 1.4), (39, 13, 3, 1.6))): lawn(g, *a, i + 5)
    ragged(g, 4, people('CloudRidge'))
    # flower beds and young trees on the open lawns
    for x, y in ((22, 25), (43, 29), (9, 45), (38, 25), (4, 32)):
        cypress(g, x, y)
    for x, y in ((37, 13), (38, 13), (41, 12), (42, 13), (41, 13), (21, 26), (23, 26), (23, 27), (13, 27), (14, 25), (15, 26), (42, 30), (44, 30), (45, 29), (47, 30), (38, 26), (37, 28), (39, 29),
                 (10, 46), (8, 45), (10, 45), (11, 45), (18, 46), (20, 47), (21, 47), (22, 46), (23, 47), (16, 42), (17, 42), (17, 43), (18, 41), (45, 47), (46, 46), (46, 47), (37, 46), (38, 47), (5, 24), (4, 24), (5, 33), (7, 31),
                 (22, 34), (23, 33), (23, 34), (24, 32), (23, 31), (45, 20), (46, 19), (46, 20), (47, 20), (47, 18), (8, 11), (6, 12), (7, 12), (15, 11)):
        if (x, y) not in g.fix and g.g[y][x] == 'g' and not g.r[y][x]: g.put(x, y, FLOWER)
    return g


def show(g, tag, n, box=1100):
    b, bad = g.build()
    print(tag, len(bad), bad[:30])
    refs.render(b, n, coords=True).save('/tmp/lumara/%s.png' % tag)
    im = refs.render(b, n, scale=2)
    for y in range(0, im.size[1], box):
        for x in range(0, im.size[0], box):
            im.crop((x, y, min(x + box, im.size[0]), min(y + box, im.size[1]))).save('/tmp/lumara/%s%d%d.png' % (tag, y // box, x // box))


# ================================================================ data: people, items, scripts
def ball(P, label, item):
    return '%s_EventScript_%s::\n\tfinditem %s\n\tend\n\n' % (P, label, item)


def sgn(P, label, text): return npc_block(P, label, text, 'MSGBOX_SIGN')


def quest(P, label, need, done, ask, give, thanks, item, take=None):
    """need = a flag that is set when the thing was found (or None with take = item to hand over)"""
    p = P + '_EventScript_' + label
    test = '\tgoto_if_set %s, %sGive\n' % (need, p) if need else '\tcheckitem %s\n\tgoto_if_eq VAR_RESULT, TRUE, %sGive\n' % (take, p)
    return (p + '::\n\tlock\n\tfaceplayer\n\tgoto_if_set %s, %sDone\n' % (done, p) + test
            + '\tmsgbox %s_Text_%sAsk\n\trelease\n\tend\n\n' % (P, label)
            + p + 'Give::\n\tmsgbox %s_Text_%sGive\n\tcheckitemspace %s\n\tgoto_if_eq VAR_RESULT, FALSE, %sFull\n' % (P, label, item, p)
            + ('\tremoveitem %s\n' % take if take else '') + '\tgiveitem %s\n\tsetflag %s\n\trelease\n\tend\n\n' % (item, done)
            + p + 'Full::\n\tmsgbox %s_Text_%sFull\n\trelease\n\tend\n\n' % (P, label)
            + p + 'Done::\n\tmsgbox %s_Text_%sDone\n\trelease\n\tend\n\n' % (P, label)
            + ''.join('%s_Text_%s%s:\n%s\n\n' % (P, label, k, s_(t)) for k, t in
                      (('Ask', ask), ('Give', give), ('Full', 'Your BAG is full. Make some/room first.'), ('Done', thanks))))


def restore(name, people, signs, warps):
    """back to what the older scripts made, so this can run again"""
    p = 'data/maps/%s/map.json' % name
    m = json.load(open(p))
    lab = lambda o: o.get('script', '').split('EventScript_')[-1]
    m['object_events'] = [o for o in m['object_events'] if o['script'].startswith(name) and lab(o) in people]
    m['bg_events'] = [o for o in m['bg_events'] if lab(o) in signs]
    m['warp_events'] = m['warp_events'][:warps]
    shmap._dump(p, m)


def E(P, **kw): return {'%s_EventScript_%s' % (P, k): v for k, v in kw.items()}


HF = 'FLAG_HIDDEN_ITEM_'


def do_lumara():
    P = 'LumaraCity'; e = P + '_EventScript_'
    restore(P, ('TowerGuard', 'RoadGuard', 'Sailor', 'Gentleman', 'Woman', 'Kid'), ('CitySign', 'RoadSign', 'GymSign'), 5)
    add_flag('FLAG_ITEM_LUMARA_GARDEN', 'FLAG_UNUSED_0x4E2')
    add_flag('FLAG_LUMARA_FOUND_LOCKET', 'FLAG_UNUSED_0x4E3')
    add_flag('FLAG_LUMARA_LOCKET_DONE', 'FLAG_UNUSED_0x4E4')
    set_party('TRAINER_JUGGLER_KIRK', [('Electrode', 43), ('Mr. Mime', 43), ('Kadabra', 44)])
    set_party('TRAINER_GENTLEMAN_WALTER', [('Persian', 44), ('Arcanine', 45)])
    F, W, R, L, U = ('MOVEMENT_TYPE_' + k for k in ('FACE_DOWN', 'WANDER_AROUND', 'FACE_RIGHT', 'FACE_LEFT', 'FACE_UP'))
    ppl = [
        obj('OBJ_EVENT_GFX_ROCKET_M', 34, 8, e + 'Loader', R), obj('OBJ_EVENT_GFX_ROCKET_F', 37, 8, e + 'Loader2', L),
        obj('OBJ_EVENT_GFX_SCIENTIST_1', 30, 32, e + 'Seller', F), obj('OBJ_EVENT_GFX_LASS_FRLG', 41, 33, e + 'Lass', L),
        obj('OBJ_EVENT_GFX_FISHER', 34, 49, e + 'Fisher', F), obj('OBJ_EVENT_GFX_OLD_WOMAN_FRLG', 4, 27, e + 'GardenLady', F),
        obj('OBJ_EVENT_GFX_BEAUTY_FRLG', 57, 28, e + 'Beauty', W, rx=2, ry=0), obj('OBJ_EVENT_GFX_FAT_MAN_FRLG', 24, 41, e + 'FatMan', U),
        obj('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', 15, 53, e + 'BeachBoy', W, rx=2, ry=1), obj('OBJ_EVENT_GFX_WORKER_F', 18, 14, e + 'Worker', L),
        obj('OBJ_EVENT_GFX_WOMAN_3_FRLG', 64, 28, e + 'Clerk', L), obj('OBJ_EVENT_GFX_MAN_3', 46, 27, e + 'Commuter', F),
        obj('OBJ_EVENT_GFX_PIDGEY', 42, 41, e + 'Pidgey', F), obj('OBJ_EVENT_GFX_BALDING_MAN', 20, 19, e + 'LaneMan', R),
        trainer('OBJ_EVENT_GFX_ROCKER', 40, 43, e + 'Kirk', L, 2), trainer('OBJ_EVENT_GFX_GENTLEMAN_FRLG', 58, 49, e + 'Walter', L, 3),
        obj('OBJ_EVENT_GFX_SEAGALLOP', 48, 64, '0x0'),
        item_ball(4, 30, e + 'ItemGarden', 'FLAG_ITEM_LUMARA_GARDEN'), item_ball(59, 59, e + 'ItemIslet', HF + 'SILPH_CO_8F_NUGGET'),
        item_ball(64, 11, e + 'ItemAlley', HF + 'SILPH_CO_2F_ULTRA_BALL'),
        cut_tree(8, 29)]
    sig = [sign(36, 41, e + 'ParkSign'), sign(42, 29, e + 'HelixSign'), sign(59, 28, e + 'EastSign'), sign(8, 53, e + 'Locket'),
           hidden(6, 32, 'ITEM_RARE_CANDY', HF + 'ROUTE10_CHERI_BERRY'), hidden(20, 52, 'ITEM_BIG_PEARL', HF + 'UNDERGROUND_PATH_EAST_WEST_TUNNEL_ETHER'),
           hidden(39, 8, 'ITEM_NUGGET', HF + 'ROCKET_HIDEOUT_B3F_NUGGET'), hidden(30, 44, 'ITEM_PP_UP', HF + 'SILPH_CO_5F_PP_UP'),
           hidden(65, 24, 'ITEM_FULL_HEAL', HF + 'UNDERGROUND_PATH_EAST_WEST_TUNNEL_BURN_HEAL'), hidden(19, 16, 'ITEM_REVIVE', HF + 'SILPH_CO_11F_REVIVE')]
    txt = (npc_block(P, 'Loader', 'Crates in, crates out. All night./Don\'t ask what\'s inside.|Hey! I said don\'t ask!')
        + npc_block(P, 'Loader2', 'This is the HELIX loading yard./Deliveries only, kid.|If you heard a crate growl,/no you didn\'t.')
        + npc_block(P, 'Seller', 'HELIX shinies! Brighter than/nature ever made them!|Only 500,000 for a sample!/No? Then stop breathing on it.')
        + npc_block(P, 'Lass', 'This fountain never stops, not/even in a storm.|The water comes from under the/old garden, way out west.')
        + npc_block(P, 'GardenLady', 'You found my garden! Hardly/anyone cuts through anymore.|Before the tower, people came/here to thank LUGIA for calm/seas.|Now they thank the tower./Hmph!')
        + npc_block(P, 'Beauty', 'The east road goes all the way/to DRAKESHIRE.|Wear something fireproof.')
        + npc_block(P, 'FatMan', 'My house used to have a sea/view. And quiet.|HELIX built towers on every/corner. Now I have neither.')
        + npc_block(P, 'BeachBoy', 'I found a shiny shell here!/HELIX bought it for 10.|I bet more things wash up/in the sand!')
        + npc_block(P, 'Worker', 'Old VICTORY ROAD is one big/crack inside. We sealed it.|Funny thing. At night I still/see lights in there.')
        + npc_block(P, 'Clerk', 'I type HELIX reports all day.|There\'s one word they always/make me black out: DEOXYS.|…You didn\'t hear that.')
        + npc_block(P, 'Commuter', 'Straight north is CLOUD RIDGE./Straight south is the pier.|LUMARA is big, but it\'s easy/to walk.')
        + npc_block(P, 'LaneMan', 'Shh. I like this back lane.|From here you can see the/loading yard behind HELIX.|Those trucks never stop.')
        + '%sPidgey::\n\tlock\n\tfaceplayer\n\tplaymoncry SPECIES_PIDGEY, CRY_MODE_NORMAL\n\tmsgbox %s_Text_Pidgey\n\twaitmoncry\n\trelease\n\tend\n\n%s_Text_Pidgey:\n%s\n\n' % (e, P, P, s_('PIDGEY: Coo? Coo!'))
        + sgn(P, 'ParkSign', 'LUMARA PARK/A green spot in the bright city.|Please don\'t feed the PIDGEY./They know where you live.')
        + sgn(P, 'HelixSign', 'HELIX CORPORATION/HEAD OFFICE|“A brighter future, by design.”')
        + sgn(P, 'EastSign', 'EAST - LUMARA EAST ROAD/and DRAKESHIRE')
        + '%sLocket::\n\tgoto_if_set FLAG_LUMARA_FOUND_LOCKET, %sLocketEmpty\n\tlockall\n\tplayfanfare MUS_RG_OBTAIN_KEY_ITEM\n\tmessage %s_Text_Locket\n\twaitmessage\n\twaitfanfare\n\tmsgbox %s_Text_Locket2\n\tsetflag FLAG_LUMARA_FOUND_LOCKET\n\treleaseall\n\tend\n\n' % (e, e, P, P)
        + '%sLocketEmpty::\n\tmsgbox %s_Text_LocketEmpty, MSGBOX_SIGN\n\tend\n\n' % (e, P)
        + '%s_Text_Locket:\n%s\n\n%s_Text_Locket2:\n%s\n\n%s_Text_LocketEmpty:\n%s\n\n' % (P, s_('{PLAYER} found an old locket/under the rock!'), P, s_('There\'s a tiny picture inside:/a boy on a fishing boat.'), P, s_('Only sand under this rock now.'))
        + quest(P, 'Fisher', 'FLAG_LUMARA_FOUND_LOCKET', 'FLAG_LUMARA_LOCKET_DONE',
                'I dropped my locket on the/beach. My dad gave it to me.|I looked everywhere, but my/back won\'t bend to look under/the rock out west.',
                'That\'s it! That\'s my locket!|You\'re a good kid. Take this./It served me well.', 'The sea takes, the sea gives./Thanks again, kid.', 'ITEM_EXPERT_BELT')
        + trainer_block(P, 'Kirk', 'TRAINER_JUGGLER_KIRK', 'Step right up! Watch the balls!/Oops, there goes a real one!', 'The crowd goes mild…', 'I used to perform in the/plaza. HELIX moved me here.')
        + trainer_block(P, 'Walter', 'TRAINER_GENTLEMAN_WALTER', 'A battle by the sea at dusk./How refined!', 'Splendidly done.', 'I refuse to buy a HELIX shiny.|My partners shine because I/brush them.')
        + ball(P, 'ItemGarden', 'ITEM_SHINY_STONE') + ball(P, 'ItemIslet', 'ITEM_STAR_PIECE') + ball(P, 'ItemAlley', 'ITEM_ULTRA_BALL'))
    g4data.apply(P, lumara_map(), '',
        at=E(P, TowerGuard=(36, 27, F), RoadGuard=(12, 12, F), Sailor=(48, 61, U), Gentleman=(31, 37, W), Woman=(45, 48, F), Kid=(55, 42, W)),
        warps=[(14, 38), (21, 38), (56, 39), (15, 25), (54, 25)],
        signs=E(P, CitySign=(45, 34), RoadSign=(15, 14), GymSign=(57, 41)), add_objects=ppl, add_signs=sig, add_script=txt,
        connections=[{'map': 'MAP_LUMARA_NORTH_ROAD', 'offset': 23, 'direction': 'up'}, {'map': 'MAP_LUMARA_EAST_ROAD', 'offset': 0, 'direction': 'right'}])
    shmap.set_heal('HEAL_LOCATION_CELADON_CITY', 'MAP_LUMARA_CITY', 14, 39, 'MAP_LUMARA_CITY_POKEMON_CENTER_1F')


HOLLOW = """
................................
................................
.......ooooo.............oooo...
......ooooooo...........oooooo..
......ooroooo...oooo....oooooo..
......oooooooooooooo....oooooo..
.......oooooooooooooo....oooo...
.........oooo..ooooooo....oo....
..........ooo......oooo...oo....
..........ooo......oooooooooo...
.....oooooooo.......ooooooooo...
....ooooooooo........oooorooo...
....oooooo............ooooooo...
....ooooo................oooo...
....ooooo....oooooo......oooo...
.....oooo...oooooooo.....oooo...
.....oooo...ooorooooo....oooo...
.....ooooooooooooooo.....oooo...
.....oooo...oooooooo.....oooo...
.....oXoo.....ooooo......ooXo...
................................
""".strip('\n').split('\n')


def do_hollow():
    import cave, maptool
    b, err = cave.build(HOLLOW)
    assert not err, err
    P = 'RidgeHollow'; e = P + '_EventScript_'; g4data._n[0] = 0
    os.makedirs('data/layouts/' + P, exist_ok=True)
    maptool.write_blocks('data/layouts/%s/map.bin' % P, b)
    maptool.write_blocks('data/layouts/%s/border.bin' % P, [[b[0][0]] * 2] * 2)
    shmap.add_layout('LAYOUT_RIDGE_HOLLOW', P + '_Layout', len(b[0]), len(b), P, secondary='gTileset_RockTunnel')
    m = shmap.header('MAP_RIDGE_HOLLOW', P, 'LAYOUT_RIDGE_HOLLOW', 'MUS_RG_MT_MOON', 'MAP_TYPE_UNDERGROUND', mapsec='MAPSEC_ROUTE_7')
    m['connections'] = None
    m['object_events'] = [
        trainer('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 19, 6, e + 'Koichi', 'MOVEMENT_TYPE_FACE_LEFT', 4),
        obj('OBJ_EVENT_GFX_HIKER', 11, 11, e + 'Hiker', 'MOVEMENT_TYPE_FACE_DOWN'),
        smash_rock(10, 17),
        item_ball(17, 15, e + 'ItemGem', HF + 'SILPH_CO_4F_IRON'), item_ball(27, 3, e + 'ItemIron', HF + 'SILPH_CO_6F_CARBOS')]
    m['warp_events'] = [warp(6, 19, 'MAP_LUMARA_NORTH_ROAD', 0), warp(27, 19, 'MAP_LUMARA_NORTH_ROAD', 1)]
    m['coord_events'] = []
    m['bg_events'] = [hidden(7, 3, 'ITEM_HARD_STONE', HF + 'UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_ETHER'), hidden(13, 18, 'ITEM_MAX_REVIVE', HF + 'FUCHSIA_CITY_MAX_REVIVE')]
    shmap.save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
        + trainer_block(P, 'Koichi', 'TRAINER_BLACK_BELT_KOICHI', 'I train in the dark! It makes/the fists brighter!', 'I saw stars. Pretty…', 'Follow the wind. It blows in/from the east side.')
        + npc_block(P, 'Hiker', 'Hear that hum? The rock sings/when the wind is right.|Old folks say LUGIA\'s wings/still echo in this mountain.|There\'s a side room behind the/cracked rock, by the way.')
        + ball(P, 'ItemGem', 'ITEM_DUSK_STONE') + ball(P, 'ItemIron', 'ITEM_IRON'))
    set_party('TRAINER_BLACK_BELT_KOICHI', [('Hitmonlee', 45), ('Machoke', 45)])
    shmap.add_to_group(P); shmap.add_script_include(P, 'LumaraNorthRoad')
    shmap.set_encounters('MAP_RIDGE_HOLLOW', 'sRidgeHollow', land_mons={'encounter_rate': 7, 'mons': shmap.mons(
        [('GOLBAT', 42, 44), ('GRAVELER', 42, 44), ('MACHOKE', 42, 44), ('BOLDORE', 42, 44), ('GOLBAT', 43, 45), ('SWOOBAT', 43, 45),
         ('ONIX', 43, 45), ('CARBINK', 43, 45), ('LAIRON', 44, 46), ('LAIRON', 44, 46), ('MEDICHAM', 45, 47), ('NOIBAT', 45, 47)])})
    g4data.check(P, np.array(b).astype(int), m)
    return maptool.render(maptool.layouts()['LAYOUT_RIDGE_HOLLOW'], b)


def do_north():
    P = 'LumaraNorthRoad'; e = P + '_EventScript_'
    restore(P, ('Clark', 'Jared', 'Cameron', 'ItemMaxEther'), ('Sign',), 0)
    add_flag('FLAG_ITEM_LUMARA_NORTH_POCKET', 'FLAG_UNUSED_0x4E5')
    add_flag('FLAG_ITEM_LUMARA_NORTH_NOOK', 'FLAG_UNUSED_0x4E6')
    set_party('TRAINER_BLACK_BELT_AARON', [('Primeape', 45), ('Hariyama', 45)])
    F, W, R, L, U = ('MOVEMENT_TYPE_' + k for k in ('FACE_DOWN', 'WANDER_AROUND', 'FACE_RIGHT', 'FACE_LEFT', 'FACE_UP'))
    ppl = [
        trainer('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 11, 7, e + 'Aaron', F, 3),
        obj('OBJ_EVENT_GFX_FISHER', 45, 52, e + 'Fisher', L), obj('OBJ_EVENT_GFX_PICNICKER_FRLG', 32, 12, e + 'Picnicker', L),
        obj('OBJ_EVENT_GFX_HIKER_FRLG', 22, 36, e + 'CaveHiker', L), obj('OBJ_EVENT_GFX_CAMPER_FRLG', 47, 17, e + 'NookCamper', F),
        obj('OBJ_EVENT_GFX_MACHOP', 24, 41, e + 'Machop', F),
        item_ball(7, 55, e + 'ItemPocket', 'FLAG_ITEM_LUMARA_NORTH_POCKET'), item_ball(48, 31, e + 'ItemNook', 'FLAG_ITEM_LUMARA_NORTH_NOOK'),
        item_ball(38, 52, e + 'ItemIslet', HF + 'SILPH_CO_9F_CALCIUM'),
        smash_rock(11, 54), boulder(44, 34)]
    sig = [sign(35, 6, e + 'TopSign'), sign(16, 36, e + 'HollowSign'),
           hidden(4, 50, 'ITEM_PROTEIN', HF + 'SILPH_CO_3F_PROTEIN'), hidden(47, 47, 'ITEM_BIG_PEARL', HF + 'UNDERGROUND_PATH_EAST_WEST_TUNNEL_POTION'),
           hidden(49, 19, 'ITEM_MAX_REPEL', HF + 'UNDERGROUND_PATH_EAST_WEST_TUNNEL_ANTIDOTE'), hidden(5, 30 - 1, 'ITEM_HP_UP', HF + 'SILPH_CO_10F_HP_UP'),
           hidden(46, 9, 'ITEM_ELIXIR', HF + 'SILPH_CO_5F_ELIXIR')]
    txt = (npc_block(P, 'Fisher', 'Three waterfalls feed this/lake. Coldest water in MAREA!|There\'s a little island out/there. You\'d have to SURF.')
        + npc_block(P, 'Picnicker', 'I walked all the way up here/just to eat lunch.|Worth it! You can almost see/the HELIX tower from here.|…Okay, that part spoils it.')
        + npc_block(P, 'CaveHiker', 'That cave is RIDGE HOLLOW.|It goes under the river and/comes out high on the east/side. Bring a light heart!')
        + npc_block(P, 'NookCamper', 'You came through the hollow?/Nice! Nobody finds this spot.|Hop down the ledge when you/want to go back.')
        + '%sMachop::\n\tlock\n\tfaceplayer\n\tplaymoncry SPECIES_MACHOP, CRY_MODE_NORMAL\n\tmsgbox %s_Text_Machop\n\twaitmoncry\n\trelease\n\tend\n\n%s_Text_Machop:\n%s\n\n' % (e, P, P, s_('MACHOP: Chop! Chop!|(It\'s practicing on a stump.)'))
        + sgn(P, 'TopSign', 'NORTH - CLOUD RIDGE/Mind the fog on the stairs!')
        + sgn(P, 'HollowSign', 'RIDGE HOLLOW/An old tunnel under the river.')
        + trainer_block(P, 'Aaron', 'TRAINER_BLACK_BELT_AARON', 'I run these stairs a hundred/times a day! Now you!', 'My legs gave out first!', 'The dojo is right past the/trees. Bow before you enter.')
        + ball(P, 'ItemPocket', 'ITEM_DAWN_STONE') + ball(P, 'ItemNook', 'ITEM_RARE_CANDY') + ball(P, 'ItemIslet', 'ITEM_CALCIUM'))
    g4data.apply(P, north_map(), '',
        at=E(P, Clark=(17, 42, L), Jared=(35, 21, R), Cameron=(20, 58, L), ItemMaxEther=(42, 18)), warps=[],
        signs=E(P, Sign=(28, 61)), add_objects=ppl, add_signs=sig, add_script=txt,
        add_warps=[warp(19, 34, 'MAP_RIDGE_HOLLOW', 0), warp(45, 13, 'MAP_RIDGE_HOLLOW', 1)],
        connections=[{'map': 'MAP_LUMARA_CITY', 'offset': -23, 'direction': 'down'}, {'map': 'MAP_CLOUD_RIDGE', 'offset': 0, 'direction': 'up'}])


def do_ridge():
    P = 'CloudRidge'; e = P + '_EventScript_'
    restore(P, ('Elder', 'Student', 'Girl'), ('GymSign', 'TownSign'), 5)
    add_flag('FLAG_CLOUD_RIDGE_OFFERING', 'FLAG_UNUSED_0x4E7')
    set_party('TRAINER_BLACK_BELT_HIDEKI', [('Machoke', 47), ('Hitmontop', 48)])
    F, W, R, L, U = ('MOVEMENT_TYPE_' + k for k in ('FACE_DOWN', 'WANDER_AROUND', 'FACE_RIGHT', 'FACE_LEFT', 'FACE_UP'))
    ppl = [
        trainer('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 14, 12 + 1, e + 'Hideki', U, 2), obj('OBJ_EVENT_GFX_MACHOKE', 17, 12, e + 'Machoke', L),
        obj('OBJ_EVENT_GFX_OLD_WOMAN_FRLG', 46, 5, e + 'Keeper', U), obj('OBJ_EVENT_GFX_BALDING_MAN', 30, 28, e + 'Vendor', F),
        obj('OBJ_EVENT_GFX_WOMAN_2_FRLG', 24, 35, e + 'Mother', R), obj('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', 28, 34, e + 'Boy', W, rx=1, ry=1),
        obj('OBJ_EVENT_GFX_HIKER', 34, 46, e + 'Hiker', L), obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 44, 19, e + 'Gardener', W, rx=1, ry=1),
        obj('OBJ_EVENT_GFX_SCIENTIST_2', 26, 22, e + 'Surveyor', U),
        item_ball(47, 41, e + 'ItemWoods', HF + 'SILPH_CO_7F_ZINC'), item_ball(5, 11, e + 'ItemDojo', HF + 'ROCKET_HIDEOUT_B4F_NEST_BALL'),
        cut_tree(41, 44)]
    sig = [sign(45, 3, e + 'Tablet1'), sign(44, 3, e + 'Tablet2'), sign(46, 3, e + 'Tablet3'), sign(26, 34, e + 'Board'), sign(45, 34, e + 'EmptyHouse'),
           hidden(50, 7, 'ITEM_SOOTHE_BELL', HF + 'POKEMON_TOWER_7F_SOOTHE_BELL'), hidden(8, 46, 'ITEM_BIG_MUSHROOM', HF + 'POKEMON_TOWER_5F_BIG_MUSHROOM'),
           hidden(28, 21, 'ITEM_ZINC', HF + 'ROUTE12_LEFTOVERS'), hidden(49, 26 + 3, 'ITEM_MAX_POTION', HF + 'SILPH_CO_9F_MAX_POTION')]
    txt = (npc_block(P, 'Machoke', 'MACHOKE: Choke! Choke!|(It\'s holding a boulder up/with one hand.)')
        + npc_block(P, 'Mother', 'The HELIX men came up here with/a big offer for the shrine.|TOBIAS sent them back down the/stairs. Quickly.')
        + npc_block(P, 'Boy', 'When the fog is thick I hear/a deep, low song.|Mom says it\'s just the wind.')
        + npc_block(P, 'Hiker', 'Phew! Made it! My legs feel/like jelly.|The shrine is on the top level,/past the bridge stairs.')
        + npc_block(P, 'Gardener', 'Cloud water makes the sweetest/berries. That\'s my secret!')
        + npc_block(P, 'Surveyor', 'I study storms. Look at this/chart.|Every storm in MAREA used to/turn away right above here.|Last month, one didn\'t.')
        + sgn(P, 'Board', 'CLOUD RIDGE MARKET SQUARE|UP THE STAIRS: homes, dojo/TOP LEVEL, EAST: shrine')
        + sgn(P, 'EmptyHouse', 'It\'s locked. A note says:/“Gone to work in LUMARA.”')
        + sgn(P, 'Tablet1', 'THE SHRINE OF THE SEA GUARDIAN|“When the sky fell burning into/the sea, the waves rose up to/swallow MAREA.”')
        + sgn(P, 'Tablet2', '“From the deep came LUGIA./Its wings held back the wall of/water for forty days.”')
        + sgn(P, 'Tablet3', '“The thing from the sky slept./LUGIA returned to the deep.|Keep the bell and the sea calm,/or both will wake.”')
        + quest(P, 'Keeper', None, 'FLAG_CLOUD_RIDGE_OFFERING',
                'I keep the shrine of LUGIA.|We used to offer it a BIG PEARL/every spring.|HELIX buys them all now. If you/find one in the sand or by a/lake, please bring it here.',
                'A BIG PEARL! It still smells/of the sea.|LUGIA, watch over this child…|Here. This was blessed at the/shrine long ago.', 'Listen… The low song is back./It hasn\'t sung in years.', 'ITEM_MYSTIC_WATER', 'ITEM_BIG_PEARL')
        + e + 'Vendor::\n\tlock\n\tfaceplayer\n\tmsgbox %s_Text_Vendor\n\tpokemart %s_VendorItems\n\tmsgbox %s_Text_VendorBye\n\trelease\n\tend\n\n\t.align 2\n%s_VendorItems::\n' % (P, P, P, P)
        + ''.join('\t.2byte ITEM_%s\n' % i for i in ('FRESH_WATER', 'SODA_POP', 'LEMONADE', 'MOOMOO_MILK', 'ENERGY_POWDER', 'HEAL_POWDER', 'REVIVAL_HERB', 'NONE')) + '\trelease\n\tend\n\n'
        + '%s_Text_Vendor:\n%s\n\n%s_Text_VendorBye:\n%s\n\n' % (P, s_('Mountain herbs! Cold milk!/Bitter, but good for you!'), P, s_('Mind the stairs going down!'))
        + trainer_block(P, 'Hideki', 'TRAINER_BLACK_BELT_HIDEKI', 'The yard is my classroom!/Lesson one: ME!', 'Class dismissed…', 'TOBIAS makes us carry these/boulders. For breakfast.')
        + ball(P, 'ItemWoods', 'ITEM_FULL_RESTORE') + ball(P, 'ItemDojo', 'ITEM_BLACK_BELT'))
    g4data.apply(P, ridge_map(), '',
        at=E(P, Elder=(48, 7, F), Student=(18, 9, W), Girl=(34, 21, L)),
        warps=[(9, 36), (40, 34), (15, 7), (9, 21), (39, 18)],
        signs=E(P, GymSign=(12, 9), TownSign=(28, 47)), add_objects=ppl, add_signs=sig, add_script=txt,
        connections=[{'map': 'MAP_LUMARA_NORTH_ROAD', 'offset': 0, 'direction': 'down'}])
    shmap.set_heal('HEAL_LOCATION_SAFFRON_CITY', 'MAP_CLOUD_RIDGE', 9, 37, 'MAP_CLOUD_RIDGE_POKEMON_CENTER_1F')


if __name__ == '__main__':
    what = sys.argv[1:]
    if 'L' in what: show(lumara_map(), 'L', 11)
    if 'N' in what: show(north_map(), 'N', 61)
    if 'C' in what: show(ridge_map(), 'C', 61)
    if not what:
        do_lumara(); do_north(); im = do_hollow(); do_ridge()
        out = '/tmp/lumara'
        if os.path.isdir(out):
            for n in ('LumaraCity', 'LumaraNorthRoad', 'CloudRidge'): g4data.picture(n, '%s/final_%s.png' % (out, n))
            im.save(out + '/final_RidgeHollow.png')
