#!/usr/bin/env python3
"""Tidemark Isle (island 1): TidemarkTown, TidemarkRoute1, TidemarkWoods, TidemarkPoint in the Gen 4 look.
Run from the repo root; safe to run again. Building set 61, normal colours, sea all around."""
import json, math, os, random, sys
sys.path[:0] = ['dev_scripts/gen4', 'dev_scripts/maps']
import numpy as np
import gen4map, refs, shmap
from gen4map import GMap

# What the ground looks like under props and buildings, so paths and shores next to them get proper edges.
ORIG = dict(gen4map.CL)
def _under(c, *ids):
    for i in ids:
        for t in (range(i[0], i[1] + 1) if isinstance(i, tuple) else (i,)): gen4map.CL[t] = c
_under('g', 0x32, 0x2bb, 0x356, 0x393, 0x43, 0x4b, 0x5c, 0x64, 0x13, 0x23, 0x1b, 0x39d, 0x39e, 0x3b8, 0x3ba, 0x3bd, 0x3be, 0x3cf, 0x3a8, 0x3aa,
       (0x3b0, 0x3b2), 0x3b5, 0x3b6, 0x384, 0x385, (0x3a0, 0x3a2), (0x281, 0x29f), (0x2a5, 0x2af), (0x314, 0x317), (0x31c, 0x31f), (0x380, 0x383),
       (0x388, 0x38b), (0x199, 0x19d), (0x1a1, 0x1a5), (0x1a9, 0x1ad), (0x1b1, 0x1b5), (0x1b9, 0x1bd), (0x1ea, 0x1ec), (0x1f0, 0x1f6), (0x1f8, 0x216),
       0x1e9, (0x161, 0x164), (0x169, 0x16c), (0x171, 0x174), (0x179, 0x17c))
_under('g', 0x70, 0x6e, 0x72)
_under('p', 0x3b9, 0x357)
_under('s', 0x83)
_under('W', 0x110, 0x111, 0x118, 0x119, 0x1cd, 0x1ce, 0x1d5, 0x1d6)

# ------------------------------------------------------------------ drawing helpers
class T(GMap):
    """GMap + plans of 2x2 cells, grass terraces (set 61), stairs, small props."""
    def __init__(self, w, h, plan, seed=1):
        super().__init__(w, h, 61, seed)
        self.tv = np.zeros((h, w), int)
        assert len(plan) * 2 == h and all(len(r) * 2 == w for r in plan), [(i, len(r)) for i, r in enumerate(plan) if len(r) * 2 != w] or len(plan)
        self.plan = plan
        for j, r in enumerate(plan):
            for i, c in enumerate(r):
                self.rect(2 * i, 2 * j, 2 * i + 1, 2 * j + 1, 'g' if c in 'T.' else c)

    def forest(self):
        for j, r in enumerate(self.plan):
            for i, c in enumerate(r):
                if c == 'T': self.tree(2 * i, 2 * j)

    def terrace(self, x0, y0, x1, y1, level=1):
        self.tv[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = level

    def stairs(self, x, y, n=4, posts=True):
        """n wide, left post at x; the cells above the posts get the post tops."""
        self.st = getattr(self, 'st', []) + [(x, y, n, posts)]

    def _tile(self, x, y):
        k = self.tv[y][x]
        def low(i, j):
            X, Y = min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)
            return self.tv[Y][X] < k and not self.lv[Y][X]
        def wet(i, j):
            X, Y = min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)
            return self.g[Y][X] == 'W'
        u, d, l, r = low(0, -1), low(0, 1), low(-1, 0), low(1, 0)
        if d: return 0x3b0 if l else 0x3b2 if r else 0x3b1
        if u:
            if self.g[y][x] == 'p' and wet(0, -1): return None      # a path down to the water
            if l: return 0x3b3 if wet(-1, -1) else 0x3a0
            if r: return 0x3b4 if wet(1, -1) else 0x3a2
            return None if wet(0, -1) else 0x3a1
        if l: return 0x3a8
        if r: return 0x3aa
        if low(-1, 1): return 0x3b6
        if low(1, 1): return 0x3b5
        if low(1, -1): return 0x384
        if low(-1, -1): return 0x385
        return None

    def cliffs_done(self):
        """Terrace edges; call after ground, cliff() and forest()."""
        for y in range(self.h):
            for x in range(self.w):
                if self.tv[y][x] and not self.lv[y][x] and self.g[y][x] not in 'Ww':
                    t = self._tile(x, y)
                    if t is None or any(a <= x <= c and b <= y <= d for a, b, c, d in getattr(self, 'noedge', ())): continue
                    c = self.g[y][x]
                    if t == 0x3b1 and c in 'Aa': t = 0x3c0 if c == 'A' else 0x3c1
                    elif c in 'AaBbKk': continue          # a tree stands in front and hides it
                    self.put(x, y, t)
        for x, y, n, posts in getattr(self, 'st', []):
            for i in range(n):
                self.put(x + i, y, 0x3b8 if i == 0 else 0x3ba if i == n - 1 else 0x3b9)
            if posts:
                self.put(x, y - 1, 0x39d); self.put(x + n - 1, y - 1, 0x39e)

    def _cliff(self, x, y):                 # the shore tiles bring their own strip of bank, so no wet corners
        t = super()._cliff(x, y)
        return {0x120: 0xe8, 0x121: 0xea, 0x128: 0xf8, 0x129: 0xfa}.get(t, t)

    def lawn(self, cx, cy, rx, ry, seed=0):
        """Light lawn with a soft round outline (never thinner than 2 cells, so every edge tile exists)."""
        n = random.Random(seed); a, c = n.uniform(0, 6.3), n.uniform(0, 6.3)
        def inside(x, y):
            if not (0 < x < self.w - 1 and 0 < y < self.h - 1) or any(self.g[y + j][x + i] not in 'glpR' or (x + i, y + j) in self.fix for i in (-1, 0, 1) for j in (-1, 0, 1)): return False
            t = math.atan2((y - cy) / ry, (x - cx) / rx)
            return math.hypot((x - cx) / rx, (y - cy) / ry) < 1 + .14 * math.sin(2 * t + a) + .10 * math.sin(3 * t + c)
        want = {(x, y) for y in range(self.h) for x in range(self.w) if inside(x, y)}
        for _ in range(6):
            keep = {q for q in want if any(all((q[0] + i + u, q[1] + j + v) in want for u in (0, 1) for v in (0, 1)) for i in (-1, 0) for j in (-1, 0))}
            for x, y in list(keep):                 # two corners that only touch diagonally: fill one in
                for i in (-1, 1):
                    if (x + i, y + 1) in keep and (x + i, y) not in keep and (x, y + 1) not in keep: keep.discard((x + i, y + 1))
            if keep == want: break
            want = keep
        self.cells(want, 'l')

    def rough_grass(self):
        """Tall grass drawn as blocks gets a ragged outline: corners go, a few tufts step out."""
        r = random.Random(self.w * 7 + self.h)
        G = lambda x, y: self.g[y][x] if 0 <= x < self.w and 0 <= y < self.h and (x, y) not in self.fix else '#'
        side = lambda x, y, c: [d for d in ((0, -1), (1, 0), (0, 1), (-1, 0)) if G(x + d[0], y + d[1]) == c]
        off = [(x, y) for y in range(self.h) for x in range(self.w) if G(x, y) == 't' and
               len(side(x, y, 'g')) == 2 and len(side(x, y, 't')) == 2 and side(x, y, 'g')[0][0] != -side(x, y, 'g')[1][0] and r.random() < .8]
        on = [(x, y) for y in range(1, self.h - 1) for x in range(1, self.w - 1) if G(x, y) == 'g' and len(side(x, y, 't')) == 1 and
              len(side(x, y, 'g')) == 3 and r.random() < .28 and all((x + i, y + j) not in self.busy for i in (-1, 0, 1) for j in (-1, 0, 1))]
        self.cells(off, 'g'); self.cells([q for q in on if side(q[0], q[1], 't')], 't')

    def dress(self, b):
        """Something small in every stretch of lawn that is still empty. Solid props always keep a free ring around them."""
        r = random.Random(self.w * 31 + self.h)
        t = b & 0x3ff
        plain = np.isin(t, (0, 1, 8, 0xa, 0xb, 0x2a)) & ((b >> 10 & 3) == 0)
        F = FLOWER
        kinds = [[(0, 0, F), (1, 0, F), (0, 1, F), (-1, 1, F), (1, -1, F)], [(0, 0, BUSH)], [(-1, 0, F), (0, 0, F), (0, -1, F), (1, 1, F)], [(0, 0, ROCK), (1, 0, F), (-1, 1, F)],
                 [(0, -1, 0x13), (0, 0, 0x1b), (0, 1, 0x23)], [(0, 0, F), (1, 1, F), (-1, 0, F), (0, 1, F)], [(0, 0, BUSH), (1, 0, BUSH), (-1, 1, F)]]
        spots = [(x, y) for y in range(2, self.h - 2) for x in range(2, self.w - 2)]
        r.shuffle(spots); k = 0
        for x, y in spots:
            if not plain[y - 2:y + 3, x - 2:x + 3].all(): continue
            kind = kinds[k % len(kinds)]
            if any(max(abs(x - a), abs(y - c)) < 3 or (max(abs(x - a), abs(y - c)) < 8 and min(abs(x - a), abs(y - c)) < 2 and any(v != F for _, _, v in kind))
                   for a, c in self.busy): continue
            for i, j, v in kind:
                b[y + j, x + i] = refs.full(v, self.sec); plain[y + j, x + i] = False
            k += 1
        for x, y in spots:                      # narrower strips: a few flowers only
            if plain[y - 1:y + 3, x - 1:x + 3].all() and not any(max(abs(x - a), abs(y - c)) < 2 for a, c in self.busy):
                for i, j in ((0, 0), (1, 1)) if k % 2 else ((0, 1), (1, 0), (1, 1)):
                    b[y + j, x + i] = refs.full(F, self.sec); plain[y + j, x + i] = False
                k += 1

    def shores(self, b):
        """Banks beside and below open water, corners included (the solver leaves gaps where the coast steps)."""
        G = lambda x, y: '#' if (x, y) in self.fix and gen4map.cls(self.fix[(x, y)] & 0x3ff) not in 'Ww' else \
            self.g[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]
        for y in range(1, self.h):
            for x in range(1, self.w - 1):
                c, l, q, u, ul, ur = G(x, y), G(x - 1, y), G(x + 1, y), G(x, y - 1), G(x - 1, y - 1), G(x + 1, y - 1)
                if (x, y) in self.fix or u not in 'Ww' or not u.strip('#'): continue
                t = None
                if c == 'W':
                    if l in 'gl' and q == 'W': t = 0x1cb if ul == 'W' else 0x1d8
                    elif q in 'gl' and l == 'W': t = 0x1cc if ur == 'W' else 0x1da
                    elif l == 'p' and q == 'W': t = 0x18e if ul == 'W' else 0x188
                    elif q == 'p' and l == 'W': t = 0x18d if ur == 'W' else 0x18a
                elif c == 'w':
                    if l in 'gl' and q == 'w': t = 0x139 if ul == 'w' else 0x195
                    elif q in 'gl' and l == 'w': t = 0x138 if ur == 'w' else 0x197
                elif c in 'gp':
                    k = {'gW': 0x1e0, 'gw': 0x132, 'pW': 0x190}.get(c + u)
                    if k: t = k if ul not in 'Ww#' else k + 2 if ur not in 'Ww#' else k + 1
                if t: b[y, x] = refs.full(t, self.sec)

    def lawn_edges(self, b):
        """Exact edge tile for every light-lawn cell."""
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] != 'l' or (x, y) in self.fix: continue
                e = lambda i, j: self.g[min(max(y + j, 0), self.h - 1)][min(max(x + i, 0), self.w - 1)] != 'l'
                u, d, l, q = e(0, -1), e(0, 1), e(-1, 0), e(1, 0)
                t = (0xbb if l else 0xbd if q else 0xbc) if u else (0xcb if l else 0xcd if q else 0xcc) if d else 0xc3 if l else 0xc5 if q else \
                    next((t for i, j, t in ((-1, -1, 0xb2), (1, -1, 0xc2), (-1, 1, 0xba), (1, 1, 0xca)) if e(i, j)), 0xc4)
                b[y, x] = refs.full(t, self.sec)

    busy = ()
    def build(self, sweeps=14):
        self.rough_grass()
        self._paths()
        b, bad = super().build(sweeps)
        self.shores(b); self.lawn_edges(b)
        fixes = {}
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in self.fix: continue
                c = self.g[y][x]
                if c == 's' and y and self.g[y - 1][x] in 'gR' and (x, y - 1) not in self.fix: fixes[(x, y)] = 0x17f
                if c in 'Aa':
                    if y == 0 or self.g[y - 1][x] in 'AaBbKk': fixes[(x, y)] = 0x14 if c == 'A' else 0x15
                    elif int(b[y, x]) & 0x3ff in (0x14, 0x15, 0x40, 0x41): fixes[(x, y)] = 0x16 if c == 'A' else 0x17
        for (x, y), t in fixes.items(): b[y, x] = refs.full(t, self.sec)
        self.dress(b)
        return b, [q for q in bad if (q[0], q[1]) not in fixes and (q[0] + (q[2] == 'right'), q[1] + (q[2] == 'below')) not in fixes]

    def flowers(self, *pts):
        """Small flower patches on plain grass around each point."""
        for x, y in pts:
            for i, j in ((0, 0), (1, 0), (0, 1), (-1, 1), (2, 1), (1, -1)):
                X, Y = x + i, y + j
                if 0 < X < self.w - 1 and 0 < Y < self.h - 1 and (X, Y) not in self.fix and self.g[Y][X] == 'g' and \
                   all(self.g[Y + b][X + a] in 'glt' for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) and self.rng.random() < .75:
                    self.put(X, Y, FLOWER)

    def stamp(self, ref, x0, y0, x1, y1, X, Y):
        b = refs.blocks(ref)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ORIG.get(int(b[y, x]) & 0x3ff, 'X') not in gen4map.GROUND: self.fix[(X + x - x0, Y + y - y0)] = int(b[y, x])

    def _paths(self):
        """Exact edge tile for every path cell that only has grass-like ground around it."""
        cl = lambda x, y: gen4map.cls(self.fix[(x, y)] & 0x3ff) if (x, y) in self.fix else self.g[y][x]
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] != 'p' or (x, y) in self.fix: continue
                n = {(i, j): cl(min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)}
                if any(v in 'WwcX' for v in n.values()): continue
                e = {k: v != 'p' for k, v in n.items()}
                u, d, l, r = e[0, -1], e[0, 1], e[-1, 0], e[1, 0]
                if (u and d) or (l and r): continue
                t = (0xd0 if l else 0xd2 if r else 0xd1) if u else (0xe0 if l else 0xe2 if r else 0xe1) if d else 0xd8 if l else 0xda if r else None
                if t is None:
                    c = [t for k, t in (((-1, -1), 0xc6), ((1, -1), 0xc7), ((-1, 1), 0xce), ((1, 1), 0xcf)) if e[k]]
                    if len(c) > 1: continue
                    t = c[0] if c else 0xd9
                self.put(x, y, t)

    def sea_rock(self, x, y):
        for i, t in enumerate((0x110, 0x111, 0x118, 0x119)): self.put(x + i % 2, y + i // 2, t)

    def small_rock(self, x, y):
        for i, t in enumerate((0x1cd, 0x1ce, 0x1d5, 0x1d6)): self.put(x + i % 2, y + i // 2, t)

    def rocks(self, big=(), small=()):
        for p in big: self.sea_rock(*p)
        for p in small: self.small_rock(*p)

    def props(self, t, *pts):
        for x, y in pts: self.put(x, y, t)

    def sprout(self, *pts):                 # small fir, 1 wide 3 tall, (x, y) = top
        for x, y in pts: self.put(x, y, 0x13); self.put(x, y + 1, 0x1b); self.put(x, y + 2, 0x23)

    def wood_sign(self, x, y): self.put(x, y - 1, 0x43); self.put(x, y, 0x4b)
    def board(self, x, y, light=False): self.put(x, y - 1, 0x59 if light else 0x5c); self.put(x, y, 0x64)
    def bench(self, x, y):                  # 3 wide, (x, y) = left end
        self.put(x, y, 0x70); self.put(x + 1, y, 0x6e, 1); self.put(x + 2, y, 0x72)
    def logs(self, x0, x1, y):
        for x in range(x0, x1 + 1): self.put(x, y, 0x393)
    def white(self, x0, x1, y):
        for x in range(x0, x1 + 1): self.put(x, y, 0x3d5 if x == x0 else 0x3d6)

    def cave(self, x, y):
        """2-row cave mouth, mouth cell = (x, y), in a cliff whose bottom row is y."""
        for i, t in ((-1, 0xed), (0, 0xee), (1, 0xef)): self.put(x + i, y - 1, t)
        for i, t in ((-1, 0xf5), (0, 0xf6), (1, 0xf7)): self.put(x + i, y, t)
        for i, t in ((-1, 0xfd), (0, 0xfe), (1, 0xff)): self.put(x + i, y + 1, t)

    def planks(self, x, y0, y1):
        for y in range(y0, y1 + 1):
            for i, t in enumerate((0x3c4, 0x3c5, 0x3c6)): self.put(x + i, y, t)


FLOWER, BUSH, POT, ROCK, ROCK_P, ROCK_S = 0x3a, 0x32, 0x2bb, 0x356, 0x357, 0x83

# ------------------------------------------------------------------ Route 1 (50 x 56)
def route1():
    g = T(50, 56, [
        'TWWWWWWWWWWWWWWWWWWWWWWWW',
        'TTTTWWWWWWWWWWWWWWWWWWWWW',
        'TTTT.pWWWWWWWWWWWWWWWWWWW',
        'TTTT.pppWWWWWpppppppWWWWW',
        'TTTT.ppppppppppppppppWWWW',
        'TTTT..ppppppppppppp..WWWW',
        'TTT......ppppp......T..WW',
        '...........p........TT.WW',
        'pppppppppppp.........T.WW',
        '...........p..ttt......WW',
        'TTTTT.tttt.p..tttt.....WW',
        'TTTTT..ttt.p..ttt......WW',
        'TTTTTT.....p............W',
        'TTTTTT.....p............W',
        'TTTT..ww...p.......TT...W',
        'T..T..www..ppp.tt...T..WW',
        'T......ww....p.tttt....WW',
        'T..T.........p..tt.....WW',
        'TTTT..WWWWWWWpWWWWWWWWWWW',
        'TTTTT..WWWWWWpWWWWWWWWWWW',
        'TTTTT...................W',
        'TTTTTT.tttT.p.ttt..TTT..W',
        'TTTTTT.tttT.p.tttt.TTT..W',
        'TTTTTTT.ttT.p...tt.TTT..W',
        'TTTTTTTT....pp.....TTT..W',
        'TTTTTTTTT...p...T...TT..W',
        'TTTTTTTTTT..p...TT.TTT..W',
        'TTTTTTTTTTT.p.TTTTTTTT..W'], seed=3)
    # cove: ragged tan beach
    g.rect(2, 1, 7, 1, 'g'); g.rect(16, 7, 18, 7, 'p'); g.rect(28, 5, 34, 5, 'p'); g.rect(12, 5, 13, 5, 'p'); g.rect(39, 6, 40, 7, 'W')
    g.rect(16, 12, 23, 12, 'p'); g.rect(26, 10, 37, 10, 'p'); g.rect(38, 10, 39, 11, 'g'); g.rect(33, 11, 37, 11, 'g')
    g.rect(12, 10, 14, 11, 'g'); g.rect(24, 13, 25, 15, 'p'); g.rect(18, 13, 19, 13, 'g')
    g.rect(41, 8, 41, 9, 'W')
    g.rect(10, 4, 11, 4, 'g')
    # bridge ends, inlet, pond
    g.rect(26, 34, 28, 35, 'p'); g.rect(26, 42, 29, 43, 'g'); g.rect(26, 40, 28, 43, 'p')
    g.rect(14, 38, 47, 39, 'W'); g.rect(17, 40, 21, 40, 'W'); g.rect(31, 40, 36, 40, 'W')
    g.rect(16, 28, 17, 29, 'g'); g.rect(14, 32, 17, 33, 'w'); g.rect(18, 33, 18, 33, 'g')
    # light lawns
    g.lawn(19.6, 28, 2.8, 2.6, 2); g.lawn(29.4, 50, 2.3, 1.9, 5); g.lawn(36.3, 16, 3.4, 2.8, 3)
    # jump-down ledges on the way home
    g.rect(28, 47, 37, 47, 'R'); g.rect(28, 48, 37, 48, 'g')
    # levels: meadow above, pond lawn below
    g.rect(46, 20, 47, 23, 'g')
    g.cliff(38, 21, 47, 27); g.cliff(42, 25, 47, 29); g.cliff(39, 22, 43, 24, 2); g.cliff(42, 23, 45, 26, 2)
    g.terrace(0, 0, 47, 23); g.terrace(0, 0, 30, 25)
    g.terrace(0, 40, 45, 55); g.noedge = [(0, 40, 44, 40), (46, 0, 47, 23)]
    g.forest()
    g.stairs(21, 25); g.stairs(33, 23)
    g.planks(26, 36, 39)
    g.cliffs_done()
    g.put(2, 0, 0x1c0); g.put(39, 9, 0xe1); g.put(40, 9, 0xe1); g.put(41, 9, 0x188)
    for x, t in ((26, 0xd8), (27, 0xd9), (28, 0xda)): g.put(x, 40, t)
    g.put(45, 40, 0x3b4); g.put(9, 15, BUSH); g.put(14, 19, BUSH)
    g.rocks([(9, 0), (22, 2), (27, 1), (42, 2), (44, 6), (47, 11), (47, 1), (15, 1), (38, 38), (36, 1)],
            [(19, 3), (31, 3), (47, 5), (48, 18), (12, 2), (15, 37), (43, 38), (33, 0), (21, 38)])
    g.props(ROCK_P, (11, 7), (13, 8), (35, 8), (37, 9), (36, 7), (29, 9), (20, 10))
    g.props(ROCK, (44, 17), (19, 31), (36, 27), (43, 31))
    g.props(BUSH, (20, 18), (20, 19), (27, 14), (28, 14), (26, 51), (12, 42), (24, 27), (24, 28))
    g.flowers((14, 26), (20, 27), (11, 33), (20, 34), (29, 28), (42, 13), (28, 16), (34, 49), (20, 43), (22, 45), (41, 33), (4, 31),
              (26, 18), (13, 14), (31, 16), (33, 26), (38, 30), (22, 50), (8, 18), (46, 32), (46, 44), (46, 52), (30, 42), (4, 15))
    g.wood_sign(21, 15); g.wood_sign(23, 52)
    g.logs(28, 31, 53); g.logs(10, 13, 19); g.logs(4, 8, 15)
    return g


# ------------------------------------------------------------------ Tidemark Woods (54 x 56)
def woods():
    g = T(54, 56, [
        'TTTTTTTTTTTTTTTTTTTTTTTTTTT',
        'TTT...TTTTTTTTT...TTTTTTTTT',
        'TT.....TTTTT..ttt..TTTTTTTT',
        'TTT....TTT...ttttt..TTTTTTT',
        'TTTT..TTT.....ttt.....TTTTT',
        'TTTTT.TT..pppp....ppp..TTTT',
        'TTTTT.T..pp..pppppp.pp..TTT',
        'TTTT.....p....tt.....pp....',
        'TTTTT..ppp.TT.ttt.TT..ppppp',
        'TTTTTT.p...TTT....TTT......',
        'TTTTT.pp.TTTTTTTTTTTTTTTTTT',
        'TTTT..p..T........T...tttTT',
        'TTT..pp..T........T.tt.ttTT',
        'TTT.tp.T.T..........t...TTT',
        'TT..tpt..T..............TTT',
        'TT.ttptt.T..............TTT',
        'TT.t.pp.TT..............TTT',
        'TTT...p.TTT.............TTT',
        'TTTT..pp....ppppppp.www.TTT',
        'TTTTT..pppppp......wwww..TT',
        'TT.T....p..TT..T.wwwwww.TTT',
        'T.......p.TTTT.T.wwwwww..TT',
        'T..TT.ttp.TT......wwww..TTT',
        'TTTTT.ttpp.T...tt.....TTTTT',
        'TTTTT..t.pp..tttt.TTTTTTTTT',
        'TTTTTT....pppp.tt.TTTTTTTTT',
        'TTTTTTTTT...pp...TTTTTTTTTT',
        'TTTTTTTTTTTT.p.TTTTTTTTTTTT'], seed=5)
    # path: soften the corners
    g.rect(27, 32, 28, 35, 'p'); g.rect(24, 33, 25, 35, 'g'); g.lawn(31, 33.4, 2.8, 1.9, 2); g.rect(18, 36, 19, 36, 'g')
    # hill with the cave
    g.cliff(20, 23, 35, 30); g.cliff(20, 23, 23, 32); g.cliff(32, 23, 35, 31)
    g.cliff(21, 24, 34, 28, 2); g.cliff(23, 25, 31, 26, 3)
    g.cave(27, 30)
    # plateau with the upper pond and the waterfall
    g.rect(41, 28, 45, 32, 'w')
    g.terrace(36, 20, 53, 33)
    g.rect(34, 43, 34, 43, 'g'); g.rect(45, 43, 45, 43, 'g'); g.rect(34, 40, 35, 40, 'g')
    g.rect(41, 35, 45, 36, 'w'); g.rect(38, 36, 40, 37, 'g')
    g.rect(38, 36, 39, 37, 'p'); g.rect(38, 35, 39, 35, 'p')          # up to the stairs
    g.forest()
    g.cliffs_done()
    for j, r in enumerate(((0x132, 0x139, 0x196, 0x138, 0x134), (0x3b1, 0x2e8, 0x219, 0x2e9, 0x3b1), (0xf9, 0x228, 0x229, 0x22a, 0xf9),
                           (0x122, 0x141, 0x196, 0x140, 0x124))):
        for i, t in enumerate(r): g.put(41 + i, 32 + j, t)
    for x in range(36, 48):
        if not 41 <= x <= 45: g.put(x, 34, 0xf8 if x == 36 else 0xf9)
    for i, (t, u) in enumerate(((0x3b8, 0x3bd), (0x3b9, 0x3b9), (0x3b9, 0x3b9), (0x3ba, 0x3cf))):
        g.put(37 + i, 33, t); g.put(37 + i, 34, u)
    g.put(37, 32, 0x39d); g.put(40, 32, 0x39e)
    g.props(ROCK, (10, 11), (34, 33), (38, 26))
    g.props(BUSH, (20, 18), (21, 18), (32, 19), (33, 19), (12, 42), (13, 42), (24, 47), (24, 35), (31, 35))
    g.flowers((6, 5), (9, 4), (12, 6), (7, 7), (24, 6), (20, 9), (40, 9), (30, 16), (18, 14), (34, 14), (6, 26), (15, 29), (23, 34), (32, 33),
              (36, 37), (28, 43), (30, 46), (34, 45), (4, 43), (12, 48), (46, 45), (39, 30), (47, 27), (28, 50), (46, 17), (10, 15), (16, 19), (25, 52))
    g.logs(26, 29, 9); g.logs(46, 50, 15)
    g.wood_sign(48, 19); g.wood_sign(24, 53)
    return g


# ------------------------------------------------------------------ Tidemark Point (54 x 54)
LIGHT = (24, 36, 31, 41)           # free ground for the lighthouse (inclusive cells)

def point():
    g = T(54, 54, [
        'TTTTTTTTTTTT.p.TTTTTTTTTTTT',
        'TTTTTTTTTT...p...TTTTTTTTTT',
        'WTTTTTTT..tt.p.....TTTTTT.W',
        'WWTTTTT..ttt.pp.....TTTT.WW',
        'WWWTTT..tttt..p..tt..TT..WW',
        'WWWTT...ttt...pp.ttt..T.WWW',
        'WWW.....tt.....p..tt....WWW',
        'WWW............p.......WWWW',
        'WWW..pppppppppppp......WWWW',
        'WWW.............pp....WWWWW',
        'WWWppp...www.....p....WWWWW',
        'WWpppp..wwww.....pp...WWWWW',
        'WWpppp..www.......p...WWWWW',
        'WWWppp............p...WWWWW',
        'WWWW.tt...........p...WWWWW',
        'WWWW.ttt....T....pp...WWWWW',
        'WWWWW.tt...TT....p...WWWWWW',
        'WWWWWWW..........p..WWWWWWW',
        'WWWWWWW..........p..WWWWWWW',
        'WWsWWWWW.........p..WWWWWWW',
        'WssWWWWW.........p..WWWWWWW',
        'WssWWWWW..ppppppppp.WWWWWWW',
        'WWWWWWWW...pppp.....WWWssWW',
        'WWWWWWWWW..........WWWWssWW',
        'WWWWWWWWWWWWWWWWWWWWWWWWWWW',
        'WWWWWWWWWWWWWWWWWWWWWWWWWWW',
        'WWWWWWWWWWWWWWWWWWWWWWWWWWW'], seed=7)
    # paths: the way down to the west beach, the plaza in front of the lighthouse ground
    g.rect(10, 15, 31, 15, 'p'); g.rect(30, 16, 31, 17, 'p'); g.rect(10, 17, 29, 17, 'g'); g.rect(10, 16, 11, 17, 'p'); g.rect(26, 14, 29, 14, 'g')
    g.rect(6, 28, 7, 28, 'p'); g.rect(8, 20, 9, 20, 'g'); g.rect(12, 23, 12, 25, 'p')
    g.rect(16, 20, 17, 21, 'g');
    g.rect(16, 5, 17, 5, 'g'); g.rect(14, 12, 15, 13, 't'); g.rect(39, 10, 40, 11, 't'); g.rect(15, 30, 15, 32, 'g'); g.rect(26, 19, 29, 21, 't'); g.rect(28, 22, 30, 22, 't')
    # ragged shore
    g.rect(47, 14, 47, 16, 'W'); g.rect(45, 17, 45, 19, 'W'); g.rect(6, 15, 6, 16, 'W'); g.rect(20, 47, 23, 48, 'g'); g.rect(30, 47, 34, 48, 'g')
    g.rect(12, 34, 15, 35, 'g'); g.rect(16, 46, 17, 47, 'g'); g.rect(38, 46, 39, 47, 'g'); g.rect(42, 31, 43, 34, 'W'); g.rect(4, 38, 5, 38, 's'); g.rect(6, 41, 6, 42, 's'); g.rect(47, 43, 49, 43, 's')
    g.lawn(27, 26.6, 4.4, 2.8, 11); g.rect(25, 37, 30, 39, 'p'); g.rect(24, 41, 31, 41, 'g'); g.rect(22, 36, 23, 41, 'g')
    # headland above, beach and shore walk below
    g.cliff(39, 20, 43, 26); g.cliff(40, 21, 42, 24, 2)
    g.terrace(0, 0, 53, 18); g.terrace(14, 0, 53, 33); g.terrace(18, 0, 37, 45)
    g.forest()
    g.stairs(9, 18)
    g.cliffs_done()
    g.put(1, 6, 0x1da); g.put(3, 8, 0x1da)
    g.put(41, 33, 0x3b2)
    g.logs(24, 31, 35); g.bench(19, 44); g.bench(33, 44)
    g.props(ROCK_P, (27, 38), (28, 38)); g.props(ROCK, (24, 36), (31, 36), (24, 40), (31, 40), (39, 28))      # stones for the new lighthouse, its ground is marked out
    g.wood_sign(23, 41); g.wood_sign(28, 13)
    g.props(POT, (23, 36), (32, 36), (32, 41))
    g.props(BUSH, (22, 38), (33, 38), (22, 40), (33, 40), (28, 5), (32, 13))
    g.props(ROCK, (24, 28), (33, 21), (18, 28), (21, 46), (13, 20)); g.props(ROCK_P, (7, 26), (10, 22))
    g.flowers((25, 6), (32, 6), (36, 15), (15, 9), (12, 13), (25, 19), (31, 23), (21, 28), (29, 31), (16, 29), (21, 38), (35, 41), (40, 16), (18, 30), (42, 13),
              (27, 47), (16, 40), (39, 37), (22, 44), (33, 44), (46, 10), (8, 13), (31, 28))
    g.rocks([(1, 13), (0, 20), (1, 28), (6, 34), (9, 37), (12, 41), (46, 24), (48, 20), (50, 14), (46, 31), (44, 37), (43, 43), (14, 49), (42, 49), (28, 50),
             (22, 51), (8, 47), (50, 27)],
            [(3, 17), (0, 32), (3, 34), (9, 43), (49, 23), (51, 19), (47, 27), (42, 40), (35, 50), (18, 50), (3, 48), (51, 34), (47, 48), (1, 9), (52, 9)])
    return g


# ------------------------------------------------------------------ Tidemark Town (50 x 54)
def town():
    g = T(50, 54, [
        'TTTTTTTTTTT.p.TTTTTTTT..W',
        'TTTTTTTTT...p...TTTTTT..W',
        'WTTTTT......p......TTT..W',
        'WT..........p........T..W',
        'WT..........p........T..W',
        'WT..........p........T..W',
        'W....ppppppppppppppp....W',
        'W...........p...........W',
        'W...........p...........W',
        'W.TT.......Tp.T.........W',
        'W.TT.......Tp.T.........W',
        'W.T.........p.T.........W',
        'W...........p...........W',
        'W..pppppppppppppppppp...W',
        'W.................p.....W',
        'W.................p.....W',
        'W.......................W',
        'W.ssssssssssssssssssss..W',
        'W.ssssssssssssssssssss..W',
        'WWsssssssssssssssssssssWW',
        'WWWsssssssssssssssssssWWW',
        'WWWWsssssWWWWWsssssssWWWW',
        'WWWWWWWWWWWWWWWWWWWWWWWWW',
        'WWWWWWWWWWWWWWWWWWWWWWWWW',
        'WWWWsssWWWWWWWWWWWWWWWWWW',
        'WWWWWssWWWWWWWWWWWWWWWWWW',
        'WWWWWWWWWWWWWWWWWWWWWWWWW'], seed=2)
    # winding front paths
    g.rect(9, 11, 10, 13, 'p'); g.rect(31, 11, 32, 11, 'p'); g.rect(37, 11, 38, 11, 'p')
    g.rect(38, 12, 39, 25, 'p'); g.rect(40, 24, 43, 25, 'p')
    g.rect(11, 25, 12, 25, 'p'); g.rect(18, 25, 19, 25, 'p'); g.rect(34, 25, 35, 25, 'p')
    g.rect(13, 28, 14, 31, 'p')
    # gardens and lawns
    g.rect(16, 7, 20, 9, 'w'); g.rect(18, 6, 20, 6, 'w')
    g.rect(17, 10, 19, 10, 'w'); g.bench(29, 14)
    g.rect(20, 28, 33, 31, 'g'); g.lawn(25, 29.6, 3.6, 2.3, 4)
    # ledge above the beach
    g.rect(8, 32, 41, 32, 'R')
    # shore line
    g.rect(12, 41, 15, 41, 's'); g.rect(18, 42, 21, 42, 's'); g.rect(44, 38, 47, 39, 'W'); g.rect(2, 38, 5, 39, 'W'); g.cells([(x, y) for y, a, b in ((36, 20, 22), (37, 19, 24), (38, 19, 25), (39, 22, 25)) for x in range(a, b + 1)], 'W')
    g.rect(6, 36, 8, 41, 'W'); g.rect(42, 38, 43, 41, 'W'); g.rect(20, 41, 22, 41, 's')
    g.cliff(2, 30, 7, 37); g.cliff(3, 31, 5, 34, 2)
    g.cliff(42, 30, 47, 37); g.cliff(44, 31, 46, 34, 2)
    g.terrace(2, 0, 45, 15); g.terrace(15, 0, 34, 17)
    g.forest()
    g.stairs(23, 17); g.stairs(37, 15)
    for x in (12, 35):
        for i, t in enumerate((0x3bd, 0x3b9, 0x3b9, 0x3be)): g.put(x + i, 32, t)
    g.cliffs_done()
    red_house(g, 8, 7); purple(g, 36, 7); lab(g, 30, 7)
    center(g, 9, 20); mart(g, 17, 21); gym(g, 31, 19); purple(g, 41, 20)
    harbor(g, 31, 45); g.small_rock(21, 37)
    g.put(7, 37, 0x129); g.put(42, 37, 0x128)          # the cliffs stand in the sea here
    for x, y in ((31, 46), (32, 46), (37, 46), (38, 46)):          # nobody lands on the harbor roof
        if (x, y) in g.fix: g.fix[(x, y)] |= 0x400
    g.put(1, 11, 0x1da); g.put(1, 12, 0x1da)
    g.planks(33, 41, 44)
    g.rocks([(1, 41), (6, 44), (12, 45), (22, 45), (27, 47), (42, 43), (45, 47), (47, 41), (3, 49), (19, 50), (40, 50)],
            [(4, 46), (17, 46), (25, 44), (44, 41), (47, 45), (14, 51), (24, 51), (0, 46), (9, 52), (43, 52)])
    g.props(POT, (21, 28), (29, 28), (21, 31), (29, 31), (33, 25), (36, 25), (10, 25), (13, 25), (29, 11))
    g.props(BUSH, (13, 11), (14, 11), (40, 11), (41, 11), (26, 19), (26, 20), (44, 24), (44, 25))
    g.props(ROCK, (41, 31), (8, 31), (3, 27)); g.props(ROCK_S, (10, 36), (10, 38), (27, 36), (39, 37), (40, 38), (12, 35))
    g.sprout((15, 22), (21, 22), (44, 26), (42, 27), (5, 26))
    g.props(BUSH, (22, 4), (28, 7), (28, 8), (18, 28), (17, 28), (32, 28), (4, 14), (5, 14))
    g.flowers((6, 11), (15, 11), (21, 10), (28, 9), (35, 12), (7, 14), (18, 14), (27, 12), (43, 13), (6, 26), (15, 21), (21, 23), (17, 29),
              (32, 30), (41, 28), (10, 29), (46, 9), (46, 20), (16, 19), (40, 18), (30, 18), (12, 17), (4, 18), (22, 4), (27, 4), (27, 14), (33, 14), (29, 16), (12, 6))
    g.wood_sign(27, 11); g.board(33, 30); g.wood_sign(31, 25)
    return g


def red_house(g, x, y):
    g.stamp('THREE_ISLAND', 2, 28, 6, 31, x, y)
    for i in (-4, -3, -2, -1, 5, 6, 7): g.put(x + i, y, 0x393)      # back garden: trees on the left, pond on the right
def purple(g, x, y): g.stamp('TWO_ISLAND', 32, 6, 36, 9, x, y)
def lab(g, x, y):
    g.stamp('TWO_ISLAND', 37, 6, 41, 9, x, y)
    g.put(x + 3, y + 4, 0x64); g.put(x + 4, y + 4, 0x23)
    for j, t in ((2, 0x13), (3, 0x1b), (4, 0x23)): g.put(x + 5, y + j, t)
def center(g, x, y): g.stamp('ONE_ISLAND', 12, 1, 16, 5, x, y)
def mart(g, x, y): g.stamp('THREE_ISLAND', 16, 9, 19, 12, x, y)
def harbor(g, x, y): g.stamp('TWO_ISLAND', 7, 8, 14, 13, x, y)
def gym(g, x, y):
    rows = ((None, None, 0x1ea, 0x1eb, 0x1ec), range(0x1f0, 0x1f7), range(0x1f8, 0x1ff), range(0x200, 0x207), range(0x208, 0x20f),
            (0x210, 0x211, 0x212, 0x1e9, 0x214, 0x215, 0x216))
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            if t: g.put(x + i, y + j, t)


MAPS = {'TidemarkRoute1': route1, 'TidemarkWoods': woods, 'TidemarkPoint': point, 'TidemarkTown': town}


# ------------------------------------------------------------------ people, items, scripts
import g4data
from g4data import hidden, item_ball, cut_tree, smash_rock, boulder, picture, SEA
from shmap import obj, trainer, warp, sign, npc_block, trainer_block, set_party, add_flag, s_

HID = 'FLAG_HIDDEN_ITEM_'
OLD_WARPS = {'TidemarkTown': 7, 'TidemarkRoute1': 0, 'TidemarkWoods': 1, 'TidemarkPoint': 0}
OLD_SCRIPTS = {'TidemarkTown': 'LighthouseKeeper Pyukumuku LittleGirl Fisher Woman Sailor TownSign LabSign BeachSign',
               'TidemarkRoute1': 'ItemPotion ItemPokeBall Pyukumuku Boy Brooks Swimmer RouteSign',
               'TidemarkWoods': 'Rick Doug ItemAntidote ItemPokeBall Lass', 'TidemarkPoint': 'Fisher Pyukumuku ItemPotion'}

def prepare(name, spots, triggers=None):
    """Take away what an earlier run added, then move the old people. spots: script label -> list of (x, y[, movement])."""
    p = 'data/maps/%s/map.json' % name
    m = json.load(open(p))
    keep = {name + '_EventScript_' + k for k in OLD_SCRIPTS[name].split()}
    m['object_events'] = [o for o in m['object_events'] if o['script'] in keep]
    m['bg_events'] = [o for o in m['bg_events'] if o.get('script') in keep]
    m['warp_events'] = m['warp_events'][:OLD_WARPS[name]]
    left = {k: list(v) for k, v in spots.items()}
    for o in m['object_events'] + m['bg_events']:
        v = left[o['script'].split('_EventScript_')[1]].pop(0)
        o['x'], o['y'] = v[:2]
        if len(v) > 2: o['movement_type'] = v[2]
    assert not any(left.values()), left
    if triggers is not None:
        c = m['coord_events'][0]
        m['coord_events'] = [dict(c, x=x, y=y) for x, y in triggers]
    json.dump(m, open(p, 'w'), indent=2); open(p, 'a').write('\n')
    g4data._n[0] = 0

UP, DOWN, LEFT, RIGHT, LOOK = ('MOVEMENT_TYPE_' + k for k in ('FACE_UP', 'FACE_DOWN', 'FACE_LEFT', 'FACE_RIGHT', 'LOOK_AROUND'))

def apply(name, g, **k):
    """g4data.apply, but the map knows where people, items and doors are (rough_grass and dress stay away from them)."""
    m = json.load(open('data/maps/%s/map.json' % name))
    g.busy = {(o['x'], o['y']) for c in ('object_events', 'warp_events', 'bg_events', 'coord_events') for o in m[c]} | set(k.get('warps') or ()) | \
             {(o['x'], o['y']) for c in ('add_objects', 'add_warps', 'add_signs') for o in k.get(c, ())}
    return g4data.apply(name, g, **k)

def ball(name, label, item, n=1):
    return '%s_EventScript_%s::\n\tfinditem %s%s\n\tend\n\n' % (name, label, item, ', %d' % n if n > 1 else '')

def quest(p, label, flag, ask, again, done, test, take, reward, n, thanks, lack):
    """Side quest: 'test' sets VAR_RESULT to TRUE when the player has what is asked for."""
    return """%(p)s_EventScript_%(l)s::
	lock
	faceplayer
	goto_if_set %(flag)s, %(p)s_EventScript_%(l)sDone
	%(test)s
	goto_if_eq VAR_RESULT, FALSE, %(p)s_EventScript_%(l)sAsk
	msgbox %(p)s_Text_%(l)sHasIt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(p)s_EventScript_%(l)sNo
	checkitemspace %(r)s, %(n)d
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
%(take)s	msgbox %(p)s_Text_%(l)sThanks
	giveitem %(r)s, %(n)d
	setflag %(flag)s
	msgbox %(p)s_Text_%(l)sDone
	release
	end

%(p)s_EventScript_%(l)sAsk::
	msgbox %(p)s_Text_%(l)sAsk
	release
	end

%(p)s_EventScript_%(l)sNo::
	msgbox %(p)s_Text_%(l)sNo
	release
	end

%(p)s_EventScript_%(l)sDone::
	msgbox %(p)s_Text_%(l)sDone
	release
	end

%(p)s_Text_%(l)sAsk:
%(a)s

%(p)s_Text_%(l)sHasIt:
%(h)s

%(p)s_Text_%(l)sThanks:
%(t)s

%(p)s_Text_%(l)sNo:
%(no)s

%(p)s_Text_%(l)sDone:
%(d)s

""" % dict(p=p, l=label, flag=flag, test=test, r=reward, n=n, take='\t%s\n' % take if take else '', a=s_(ask), h=s_(again), t=s_(thanks), no=s_(lack), d=s_(done))


def flags():
    for n, u in (('FLAG_ITEM_TIDEMARK_ROUTE1_GROVE', '0x4CA'), ('FLAG_ITEM_TIDEMARK_WOODS_HOLLOW', '0x4CB'), ('FLAG_ITEM_TIDEMARK_POINT_ISLET', '0x4CC'),
                 ('FLAG_TIDEMARK_SHELL_QUEST_DONE', '0x4CD'), ('FLAG_ITEM_TIDEMARK_TOWN_ISLET', '0x4CE'), ('FLAG_TIDEMARK_WOODS_QUEST_DONE', '0x4CF')):
        add_flag(n, 'FLAG_UNUSED_' + u)


def do_town():
    n = 'TidemarkTown'
    prepare(n, {'LighthouseKeeper': [(31, 31)], 'Pyukumuku': [(14, 37), (19, 40), (37, 41)], 'LittleGirl': [(26, 31)], 'Fisher': [(25, 40, DOWN)],
                'Woman': [(20, 14)], 'Sailor': [(32, 40, DOWN)], 'TownSign': [(27, 11)], 'LabSign': [(33, 11)], 'BeachSign': [(33, 30)]},
            triggers=[(x, 1) for x in range(22, 28)])
    t = npc_block(n, 'BeachKid', 'I jump off the ledge, run up the/stairs and jump again!|You can hop down a ledge, but you/can never climb back up it.')
    t += npc_block(n, 'Gardener', 'I planted every flower in this town.|The skinny trees are not mine. They/grow right across the old trails!|A POKéMON that knows CUT could clear/them. You need a BADGE for that.')
    t += npc_block(n, 'PondMan', 'My granddaughter lives in the house/on the east side, below the stairs.|She collects shells. She would trade/anything for a real PEARL.')
    t += npc_block(n, 'ShoreWoman', 'See the narrow shore below the/cliff? It runs north, all the way/to the inlet on ROUTE 1.|A big cracked rock blocks the end,/though.')
    t += npc_block(n, 'GymSign', 'TIDEMARK TOWN POKéMON GYM/LEADER: BROOKS|The lifeguard who never sinks!', 'MSGBOX_SIGN')
    t += ball(n, 'ItemIslet', 'ITEM_BIG_PEARL')
    apply(n, town(), border=SEA, warps=[(9, 10), (32, 10), (37, 10), (11, 24), (19, 24), (34, 24), (34, 45)],
          add_warps=[warp(42, 23, 'MAP_TIDEMARK_TOWN_SHELL_HOUSE', 0, 0)],
          add_objects=[obj('OBJ_EVENT_GFX_TUBER_M_LAND', 22, 33, n + '_EventScript_BeachKid', LOOK),
                       obj('OBJ_EVENT_GFX_BALDING_MAN', 15, 28, n + '_EventScript_Gardener', RIGHT),
                       obj('OBJ_EVENT_GFX_OLD_MAN_2', 21, 8, n + '_EventScript_PondMan', LEFT),
                       obj('OBJ_EVENT_GFX_WOMAN_2_FRLG', 45, 18, n + '_EventScript_ShoreWoman', RIGHT),
                       item_ball(11, 48, n + '_EventScript_ItemIslet', 'FLAG_ITEM_TIDEMARK_TOWN_ISLET')],
          add_signs=[sign(31, 25, n + '_EventScript_GymSign'),
                     hidden(9, 38, 'ITEM_STARDUST', HID + 'UNUSED_0x2D'), hidden(41, 37, 'ITEM_HEART_SCALE', HID + 'POWER_PLANT_MAX_ELIXIR'),
                     hidden(46, 6, 'ITEM_ETHER', HID + 'UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_ETHER'), hidden(12, 50, 'ITEM_RARE_CANDY', HID + 'UNUSED_0x7C')],
          add_script=t, connections=[{'map': 'MAP_TIDEMARK_ROUTE1', 'offset': 0, 'direction': 'up'}, {'map': 'MAP_TIDEMARK_POINT', 'offset': 0, 'direction': 'left'}])
    # coming home after a blackout: in front of the player's door
    p = 'src/data/heal_locations.json'
    j = json.load(open(p))
    for h in j['heal_locations']:
        if h['map'] == 'MAP_TIDEMARK_TOWN': h['x'], h['y'] = 9, 11
    shmap._dump(p, j)


def do_shell_house():
    n = 'TidemarkTown_ShellHouse'
    t = n + '_MapScripts::\n\t.byte 0\n\n'
    t += quest(n, 'Collector', 'FLAG_TIDEMARK_SHELL_QUEST_DONE',
               'I collect everything the tide brings/in. Shells, scales, sea glass...|The one thing I never found is a/PEARL. Not a single one!|They say one washed up in the NORTH/COVE. Another is on the shore below/the lighthouse ground.',
               'Oh! Is that a PEARL in your BAG?|Would you give it to me? I will/trade you something I made!',
               'My collection is finally complete!|That bell rings with every hit. The/sound is good for your POKéMON.',
               'checkitem ITEM_PEARL', 'removeitem ITEM_PEARL', 'ITEM_SHELL_BELL', 1,
               'It shines like the moon on the sea!|Here, take this. I made it from the/best shells on the whole beach.',
               'I understand. It is very pretty.')
    t += npc_block(n, 'Pyukumuku', 'PYUKUMUKU: Pyuuu.../(It is very happy in its tub.)')
    m = shmap.header('MAP_TIDEMARK_TOWN_SHELL_HOUSE', n, 'LAYOUT_THREE_ISLAND_HOUSE1', 'MUS_RG_SEVII_123', 'MAP_TYPE_INDOOR')
    m.update(object_events=[obj('OBJ_EVENT_GFX_LASS_FRLG', 4, 4, n + '_EventScript_Collector'),
                            obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 6, 4, n + '_EventScript_Pyukumuku', LOOK)],
             warp_events=[warp(4, 7, 'MAP_TIDEMARK_TOWN', 7)], coord_events=[], bg_events=[])
    shmap.save_map(n, m, t)
    shmap.add_to_group(n, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(n, 'TidemarkTown_House')


def do_route1():
    n = 'TidemarkRoute1'
    prepare(n, {'ItemPotion': [(44, 33)], 'ItemPokeBall': [(12, 6)], 'Pyukumuku': [(23, 9), (33, 7), (16, 8)], 'Boy': [(27, 50)],
                'Brooks': [(31, 5, UP)], 'Swimmer': [(44, 14, RIGHT)], 'RouteSign': [(23, 52)]})
    t = trainer_block(n, 'Ben', 'TRAINER_YOUNGSTER_BEN', 'My shorts are full of sand, but I am/ready to battle!', 'Aw, sand in my eyes...', 'If you get hurt, hop down the/ledges to get home fast.')
    set_party('TRAINER_YOUNGSTER_BEN', [('Wingull', 4), ('Skwovet', 5)])
    t += npc_block(n, 'CrossSign', 'NORTH: THE COVE/WEST: TIDEMARK WOODS/SOUTH: TIDEMARK TOWN', 'MSGBOX_SIGN')
    t += npc_block(n, 'BridgeGirl', 'The sea comes in under this bridge/twice a day.|At low tide I once saw something/sparkle by the pond boulder!')
    t += npc_block(n, 'Hiker', 'There is a grove past the pond, but/a skinny tree grew over the gap.|I should have taught my POKéMON CUT!')
    t += ball(n, 'ItemGrove', 'ITEM_PP_UP')
    apply(n, route1(), border=SEA,
          add_objects=[trainer('OBJ_EVENT_GFX_YOUNGSTER_FRLG', 26, 21, n + '_EventScript_Ben', LEFT),
                       obj('OBJ_EVENT_GFX_LITTLE_GIRL_FRLG', 25, 34, n + '_EventScript_BridgeGirl', DOWN),
                       obj('OBJ_EVENT_GFX_HIKER', 9, 32, n + '_EventScript_Hiker', LEFT),
                       cut_tree(6, 33), smash_rock(46, 47), smash_rock(47, 47),
                       item_ball(3, 32, n + '_EventScript_ItemGrove', 'FLAG_ITEM_TIDEMARK_ROUTE1_GROVE')],
          add_signs=[sign(21, 15, n + '_EventScript_CrossSign'),
                     hidden(39, 8, 'ITEM_PEARL', HID + 'UNUSED_0x2C'), hidden(19, 32, 'ITEM_ORAN_BERRY', HID + 'ROUTE25_ORAN_BERRY'),
                     hidden(46, 41, 'ITEM_NUGGET', HID + 'UNUSED_0x10'), hidden(5, 34, 'ITEM_SUPER_POTION', HID + 'POWER_PLANT_THUNDER_STONE'),
                     hidden(45, 18, 'ITEM_POTION', HID + 'VIRIDIAN_FOREST_POTION')],
          add_script=t, connections=[{'map': 'MAP_TIDEMARK_TOWN', 'offset': 0, 'direction': 'down'}, {'map': 'MAP_TIDEMARK_WOODS', 'offset': 0, 'direction': 'left'}])


def do_woods():
    n = 'TidemarkWoods'
    prepare(n, {'Rick': [(31, 10, DOWN)], 'Doug': [(8, 24, RIGHT)], 'ItemAntidote': [(35, 3)], 'ItemPokeBall': [(47, 30)], 'Lass': [(33, 36)]})
    t = trainer_block(n, 'Colton', 'TRAINER_BUG_CATCHER_JAMES', 'Shh! You scared off a big one!|You owe me a battle for that!', 'My bugs flew away again...', 'Follow this trail south and you come/out at TIDEMARK POINT.')
    set_party('TRAINER_BUG_CATCHER_JAMES', [('Grubbin', 6), ('Sewaddle', 6)])
    t += quest(n, 'Camper', 'FLAG_TIDEMARK_WOODS_QUEST_DONE',
               'I am painting every POKéMON in these/woods. Only one page is still empty.|I need a CUTIEFLY! They hide in the/tall grass around here.|If you catch one, please bring it/along so I can paint it!',
               'Is that a CUTIEFLY with you?/May I paint it? It takes a minute!',
               'The best page in my whole book!|Did you find the trail behind the/round boulder up north? Only someone/with great STRENGTH could move it.',
               'checkspecies SPECIES_CUTIEFLY', '', 'ITEM_NET_BALL', 5,
               'Hold still... and... done! Look at/those tiny wings!|These BALLS are great for bugs. Take/them, please!',
               'Oh. Maybe later, then?')
    t += npc_block(n, 'FallsMan', 'The water comes down from the upper/pond, and nobody knows from where.|Climb the stairs and walk around it./People drop things up there.')
    t += npc_block(n, 'PointSign', 'SOUTH: TIDEMARK POINT/NORTH: ROUTE 1', 'MSGBOX_SIGN')
    t += ball(n, 'ItemHollow', 'ITEM_MIRACLE_SEED')
    apply(n, woods(), warps=[(27, 30)],
          add_objects=[trainer('OBJ_EVENT_GFX_BUG_CATCHER_FRLG', 23, 49, n + '_EventScript_Colton', DOWN, 2),
                       obj('OBJ_EVENT_GFX_CAMPER_FRLG', 19, 41, n + '_EventScript_Camper', LEFT),
                       obj('OBJ_EVENT_GFX_OLD_MAN_1', 37, 38, n + '_EventScript_FallsMan', RIGHT),
                       cut_tree(7, 43), boulder(11, 11),
                       item_ball(9, 3, n + '_EventScript_ItemHollow', 'FLAG_ITEM_TIDEMARK_WOODS_HOLLOW')],
          add_signs=[sign(48, 19, n + '_EventScript_Sign'), sign(24, 53, n + '_EventScript_PointSign'),
                     hidden(40, 29, 'ITEM_ETHER', HID + 'UNUSED_0x28'), hidden(31, 3, 'ITEM_ANTIDOTE', HID + 'VIRIDIAN_FOREST_ANTIDOTE'),
                     hidden(3, 44, 'ITEM_RARE_CANDY', HID + 'UNUSED_0x2E'), hidden(7, 5, 'ITEM_TINY_MUSHROOM', HID + 'ROUTE10_NANAB_BERRY'),
                     hidden(46, 41, 'ITEM_ORAN_BERRY', HID + 'ROUTE14_PINAP_BERRY')],
          add_script=t, connections=[{'map': 'MAP_TIDEMARK_ROUTE1', 'offset': 0, 'direction': 'right'}, {'map': 'MAP_TIDEMARK_POINT', 'offset': 0, 'direction': 'down'}])


def do_point():
    n = 'TidemarkPoint'
    prepare(n, {'Fisher': [(4, 23, LEFT)], 'Pyukumuku': [(8, 24)], 'ItemPotion': [(39, 36)]})
    t = trainer_block(n, 'Calvin', 'TRAINER_YOUNGSTER_CALVIN', 'The wind up here makes my POKéMON/wild! Watch out!', 'Blown away...', 'You beat BROOKS yet? Come up here to/train first. That is what I do.')
    set_party('TRAINER_YOUNGSTER_CALVIN', [('Crabrawler', 7), ('Pikipek', 7)])
    t += """%(n)s_EventScript_RodMan::
	lock
	faceplayer
	goto_if_set FLAG_GOT_OLD_ROD, %(n)s_EventScript_RodManDone
	msgbox %(n)s_Text_RodMan, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_RodManNo
	giveitem ITEM_OLD_ROD
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_GOT_OLD_ROD
	msgbox %(n)s_Text_RodManGave
	release
	end

%(n)s_EventScript_RodManNo::
	msgbox %(n)s_Text_RodManNo
	release
	end

%(n)s_EventScript_RodManDone::
	msgbox %(n)s_Text_RodManDone
	release
	end

%(n)s_Text_RodMan:
%(a)s

%(n)s_Text_RodManGave:
%(b)s

%(n)s_Text_RodManNo:
%(c)s

%(n)s_Text_RodManDone:
%(d)s

""" % dict(n=n, a=s_('You walked the whole shore just to/get here? I like that!|I have a spare ROD. Do you want to/fish, too?'),
           b=s_('Stand by the water and cast it out./When it bites, reel it in!'), c=s_('No? Then enjoy the view.'),
           d=s_('On clear days you can see the other/islands from here.|They say the guardian of the sea/still sleeps out there, somewhere.'))
    t += npc_block(n, 'Builder', 'The storms took our old lighthouse/down years ago.|This ground is ready for a new one./Now we only need the stones!')
    t += npc_block(n, 'BuildSign', 'TIDEMARK LIGHTHOUSE/A new light will stand here soon.', 'MSGBOX_SIGN')
    t += npc_block(n, 'PointSign', 'TIDEMARK POINT/WEST: BEACH  SOUTH: LIGHTHOUSE', 'MSGBOX_SIGN')
    t += ball(n, 'ItemIslet', 'ITEM_MYSTIC_WATER')
    apply(n, point(), border=SEA,
          add_objects=[trainer('OBJ_EVENT_GFX_YOUNGSTER_FRLG', 32, 22, n + '_EventScript_Calvin', RIGHT),
                       obj('OBJ_EVENT_GFX_OLD_MAN_2', 27, 47, n + '_EventScript_RodMan', DOWN),
                       obj('OBJ_EVENT_GFX_WORKER_M', 33, 41, n + '_EventScript_Builder', LEFT),
                       item_ball(47, 45, n + '_EventScript_ItemIslet', 'FLAG_ITEM_TIDEMARK_POINT_ISLET')],
          add_signs=[sign(23, 41, n + '_EventScript_BuildSign'), sign(28, 13, n + '_EventScript_PointSign'),
                     hidden(33, 48, 'ITEM_PEARL', HID + 'VICTORY_ROAD_1F_ULTRA_BALL'), hidden(42, 28, 'ITEM_GREAT_BALL', HID + 'PEWTER_CITY_POKE_BALL'),
                     hidden(3, 42, 'ITEM_PP_UP', HID + 'UNUSED_0x2B'), hidden(21, 33, 'ITEM_ORAN_BERRY', HID + 'UNUSED_0x07')],
          add_script=t, connections=[{'map': 'MAP_TIDEMARK_WOODS', 'offset': 0, 'direction': 'up'}, {'map': 'MAP_TIDEMARK_TOWN', 'offset': 0, 'direction': 'right'}])


def sketch(names):
    for n in names:
        b, bad = MAPS[n]().build()
        print(n, len(bad), bad[:40])
        refs.render(b, 61, coords=True).save('/tmp/tidemark/s_%s.png' % n)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        sketch(sys.argv[1:])            # only draw (names of maps), change nothing
    else:
        flags(); do_town(); do_shell_house(); do_route1(); do_woods(); do_point()
