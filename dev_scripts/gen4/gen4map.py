"""Draw Gen 4 style maps from a plan. You say WHAT goes where; this picks the exact tiles the way
the tile artists' own maps do (learned from 83 reference maps), and lists every spot where two tiles
touch that never touch in the reference maps.

    g = GMap(w, h, sec=61)             # sec = building set, see refs.SECS
    g.rect(x0, y0, x1, y1, 'p')        # inclusive cells. ground letters:
        g grass   l light lawn   p sand path   t tall grass (encounters)   s beach sand
        W sea     w pond/river   R ledge (jump down, 1 cell high, horizontal)
    g.trees(x0, y0, x1, y1)            # forest: even x0, width even; height = 2 * rows + 1
                                       # (first row is the walk-behind tips, last row the trunks)
    g.tree(x, y)                       # one tree, 2 wide x 3 tall, top-left
    g.cliff(x0, y0, x1, y1, level=1)   # raised rock; stack level 2 inside level 1 etc.
    g.stamp(ref, x0, y0, x1, y1, X, Y) # copy an object (building, sign, lamp...) from a reference map;
                                       # its ground tiles are skipped so your ground shows (ground=True keeps them)
    g.put(x, y, tile)                  # one metatile id (collision filled in like the references)
    b, bad = g.build()                 # block grid, list of (x, y, dir, tile, tile) never seen in the references
"""
import collections, math, random
import numpy as np
import refs

CL = {}
def _c(letter, *ids):
    for i in ids:
        for t in (range(i[0], i[1] + 1) if isinstance(i, tuple) else (i,)):
            CL[t] = letter
_c('g', 0, 1, 6, 7, 8, 0xa, 0xb, 0x13, 0x2a, 0x3a, 0x5b, 0xfd, 0xfe, 0xff)
_c('t', (2, 5), 9, 0xc, 0xd, (0x10, 0x12), (0x18, 0x1a), (0x20, 0x22), 0x28, 0x29, 0x30, 0x31, (0x3b, 0x3d), 0x5a, 0x62, 0x68, 0x6a)
_c('p', 0xc6, 0xc7, 0xce, 0xcf, (0xd0, 0xe7), (0x102, 0x105), 0x117, 0x11f, 0x127)
_c('l', 0xb2, 0xb6, 0xb7, (0xba, 0xbf), (0xc2, 0xc5), (0xca, 0xcd))
_c('s', (0x165, 0x167), (0x16d, 0x16f), (0x175, 0x177), (0x17d, 0x17f), 0x185, 0x186)
_c('W', 0x1d9, 0x1d8, 0x1da, 0x188, 0x18a, (0x180, 0x182), 0x1d1, 0x1d3, 0x1d4, 0x1cb, 0x1cc, 0x1ca, 0x1c0, 0x198, 0x1ed, 0x1ee, 0x18d, 0x18e)
_c('w', (0x195, 0x197), (0x122, 0x124), (0x138, 0x139), (0x140, 0x141), (0x145, 0x147), 0x14d, 0x135)
_c('R', (0x85, 0x87), 0xb0, 0xb1, 0x97, (0x8b, 0x8e), 0xb8, 0xb9, 0xc0, 0xc1, 0xa6, 0xa7)
_c('A', 0x14, 0x16, 0x36, 0x40, 0x44, 0x46); _c('a', 0x15, 0x17, 0x37, 0x41, 0x45, 0x47, 0x33, 0x2e, 0x2f)
_c('B', 0x1c, 0x1e); _c('b', 0x1d, 0x1f)
_c('K', 0x24, 0x26, 0x34, 0x3e, 0x53); _c('k', 0x25, 0x27, 0x35, 0x3f, 0x54)
_c('c', 0x71, 0x7b, (0xe8, 0xec), 0xed, 0xef, (0xf0, 0xf5), (0xf7, 0xfa), 0xfc, 0x100, 0x101, 0x107, (0x10a, 0x10d), 0x10f, 0x120, 0x121, 0x128, 0x129)
_c('q', (0x132, 0x134))      # grass with a pond's south bank on its top edge (chosen automatically)
_c('Q', (0x1e0, 0x1e2))      # grass with the sea's south bank on top
_c('P', (0x190, 0x192))      # path with the sea's south bank on top
GROUND = 'gtplsWwR'
SHORE = {('g', 'w'): 'q', ('g', 'W'): 'Q', ('p', 'W'): 'P'}
N8 = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
N4 = [(0, -1), (-1, 0), (1, 0), (0, 1)]
UN = [collections.defaultdict(collections.Counter) for _ in range(3)]
H, V = collections.Counter(), collections.Counter()          # neighbour pairs, primary only
HS, VS = {}, {}                                              # pairs with secondary tiles, per set
SAME = {0: 8, 1: 8, 0xa: 8, 0xb: 8, 0x2a: 8}                 # plain grass variants look alike


def nz(t):
    return SAME.get(t, t)


def fine(p, q):
    """Pairs the references happen not to have but that look right."""
    a, b = nz(p), nz(q)
    if a == 8 and b in (0xf0, 0xe8, 0xf8, 0xe9, 0x10d) or b == 8 and a in (0xf2, 0xea, 0xfa, 0xf9, 0xf8):
        return True
    return cls(p) in 'Kk' and a in (0x24, 0x25, 0x26, 0x27) and b in (0xe8, 0xe9, 0xea)


def cls(t):
    return CL.get(t, 'X')


def _learn():
    for k, v in refs.MAPS.items():
        if v['prim'] != 'gTileset_General_Frlg':
            continue
        b = refs.blocks(k[7:]) & 0x3ff
        n = refs.NUM.get(v['sec'], 0)
        h, w = b.shape
        c = [[cls(int(t)) for t in r] for r in b]
        at = lambda x, y: c[min(max(y, 0), h - 1)][min(max(x, 0), w - 1)]
        for y in range(h):
            for x in range(w):
                t = int(b[y, x])
                if c[y][x] != 'X':
                    UN[0][(c[y][x],) + tuple(at(x + i, y + j) for i, j in N8)][t] += 1
                    UN[1][(c[y][x],) + tuple(at(x + i, y + j) for i, j in N4)][t] += 1
                    UN[2][c[y][x]][t] += 1
                for i, j, C, S in ((1, 0, H, HS), (0, 1, V, VS)):
                    if x + i < w and y + j < h:
                        u = int(b[y + j, x + i])
                        (C if t < 640 and u < 640 else S.setdefault(n, collections.Counter()))[(nz(t), nz(u))] += 1
_learn()


class GMap:
    def __init__(self, w, h, sec, seed=1):
        self.w, self.h, self.sec = w, h, sec
        self.g = [['g'] * w for _ in range(h)]
        self.fix = {}
        self.lv = np.zeros((h, w), int)
        self.rng = random.Random(seed)
        self.collide = {}

    def rect(self, x0, y0, x1, y1, c):
        assert c in GROUND, c
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.g[y][x] = c

    def cells(self, pts, c):
        for x, y in pts:
            self.rect(x, y, x, y, c)

    def art(self, x, y, rows, skip='.'):
        """Paint ground letters from rows of text; '.' leaves the cell alone."""
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != skip:
                    self.rect(x + i, y + j, x + i, y + j, c)

    def trees(self, x0, y0, x1, y1):
        assert (x1 - x0) % 2 == 1 and (y1 - y0) % 2 == 0, 'trees: even width, odd height'
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h:
                    r = (x - x0) & 1
                    c = 'Kk' if y == y1 else ('Aa' if (y - y0) % 2 == 0 else 'Bb')
                    if c == 'Aa' and y == y0 and self.g[y][x] in 'Kk':
                        self.g[y][x] = 'Aa'[r]          # a tree right behind: merge
                    else:
                        self.g[y][x] = c[r]

    def tree(self, x, y):
        self.trees(x, y, x + 1, y + 2)

    def cliff(self, x0, y0, x1, y1, level=1):
        self.lv[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = level

    def put(self, x, y, t, coll=None):
        if 0 <= x < self.w and 0 <= y < self.h:
            v = refs.full(t, self.sec) if t < 0x400 else t
            if coll is not None:
                v = (v & ~0xC00) | (coll << 10)
            self.fix[(x, y)] = v

    def stamp(self, ref, x0, y0, x1, y1, X, Y, ground=False):
        b = refs.blocks(ref)
        n = refs.names()[ref]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                v = int(b[y, x]); t = v & 0x3ff
                assert t < 640 or n == self.sec, 'that object belongs to building set %s, this map uses %s' % (n, self.sec)
                if ground or cls(t) not in GROUND:
                    if 0 <= X + x - x0 < self.w and 0 <= Y + y - y0 < self.h:
                        self.fix[(X + x - x0, Y + y - y0)] = v

    # -------------------------------------------------- cliffs: exact rules from height differences
    def _cliff(self, x, y):
        k = self.lv[y][x]
        L = lambda i, j: self.lv[min(max(y + j, 0), self.h - 1)][min(max(x + i, 0), self.w - 1)]
        low = lambda i, j: L(i, j) < k
        def under(i, j):
            if L(i, j) > 0:
                return 'c'
            X, Y = min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)
            return 'W' if self.g[Y][X] in 'Ww' else 'g'
        u, d, l, r = low(0, -1), low(0, 1), low(-1, 0), low(1, 0)
        if u and l: return {'c': 0xeb, 'g': 0xe8, 'W': 0x120}[under(-1, -1)]
        if u and r: return {'c': 0xec, 'g': 0xea, 'W': 0x121}[under(1, -1)]
        if d and l: return {'c': 0xf3, 'g': 0xf8, 'W': 0x128}[under(-1, 1)]
        if d and r: return {'c': 0xf4, 'g': 0xfa, 'W': 0x129}[under(1, 1)]
        if u: return 0xe9
        if d: return 0xf9
        if l: return 0xf0
        if r: return 0xf2
        if low(-1, -1): return 0x107
        if low(1, -1): return 0x10f
        if low(1, 1): return 0x100
        if low(-1, 1): return 0x101
        return 0x71

    def build(self, sweeps=14):
        w, h = self.w, self.h
        for y in range(h):
            for x in range(w):
                if self.lv[y][x] and (x, y) not in self.fix:
                    self.put(x, y, self._cliff(x, y))
        c = [[(cls(self.fix[(x, y)] & 0x3ff) if (x, y) in self.fix else self.g[y][x]) for x in range(w)] for y in range(h)]
        for y in range(h - 1, 0, -1):
            for x in range(w):
                if (x, y) not in self.fix:
                    c[y][x] = SHORE.get((c[y][x], c[y - 1][x]), c[y][x])
        at = lambda x, y: c[min(max(y, 0), h - 1)][min(max(x, 0), w - 1)]
        t = [[0] * w for _ in range(h)]
        cand = {}
        for y in range(h):
            for x in range(w):
                if (x, y) in self.fix:
                    t[y][x] = self.fix[(x, y)] & 0x3ff
                    continue
                a = UN[0].get((c[y][x],) + tuple(at(x + i, y + j) for i, j in N8), {})
                b = UN[1].get((c[y][x],) + tuple(at(x + i, y + j) for i, j in N4), {})
                g = UN[2][c[y][x]]
                sa, sb, sg = sum(a.values()) or 1, sum(b.values()) or 1, sum(g.values())
                e = {}
                for k in g:
                    pr = 0.6 * a.get(k, 0) / sa + 0.3 * b.get(k, 0) / sb + 0.02 * g[k] / sg + 1e-5
                    e[k] = -math.log(pr)
                cand[(x, y)] = e
                t[y][x] = min(e, key=e.get)
        hs, vs = HS.get(self.sec, {}), VS.get(self.sec, {})
        def pair(p, q, hz):
            C, S = (H, hs) if hz else (V, vs)
            n = (C if p < 640 and q < 640 else S).get((nz(p), nz(q)), 0)
            if n: return 0.6 / (1 + math.log(1 + n))
            if fine(p, q): return 0.5
            return 5.0 if p < 640 and q < 640 else 2.0
        order = list(cand)
        def local(x, y, k):
            s = cand[(x, y)][k]
            if x: s += pair(t[y][x - 1], k, True)
            if x + 1 < w: s += pair(k, t[y][x + 1], True)
            if y: s += pair(t[y - 1][x], k, False)
            if y + 1 < h: s += pair(k, t[y + 1][x], False)
            return s
        for s in range(sweeps):
            ch = 0
            self.rng.shuffle(order)
            for x, y in order:
                k = min(cand[(x, y)], key=lambda k: local(x, y, k))
                if k != t[y][x]:
                    t[y][x] = k; ch += 1
            if not ch:
                break
        # sprinkle the grass variants the artists use
        for x, y in order:
            if t[y][x] in SAME or t[y][x] == 8:
                r = self.rng.random()
                t[y][x] = 1 if r < .06 else 0xa if r < .10 else 0xb if r < .14 else 0x2a if r < .18 else 8 if r < .6 else 0
        out = np.array([[self.fix.get((x, y), refs.full(t[y][x], self.sec)) for x in range(w)] for y in range(h)])
        bad = []
        for y in range(h):
            for x in range(w):
                for i, j, hz in ((1, 0, True), (0, 1, False)):
                    if x + i < w and y + j < h:
                        p, q = t[y][x], t[y + j][x + i]
                        C, S = (H, hs) if hz else (V, vs)
                        if (nz(p), nz(q)) not in (C if p < 640 and q < 640 else S):
                            if (x, y) in self.fix and (x + i, y + j) in self.fix and self.lv[y][x] == 0:
                                continue        # inside/between stamped objects
                            if fine(p, q):
                                continue
                            bad.append((x, y, 'right' if hz else 'below', '%x' % p, '%x' % q))
        return out, bad
