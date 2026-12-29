#!/usr/bin/env python3
"""Shining Helix: Lumara East Road, Drake's Pass (cave), Drakeshire and Magmaw in the Gen 4 look.
Run from the repo root; safe to run again.   python3 dev_scripts/gen4/maps_drake.py [picture folder]"""
import json, math, os, random, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import gen4map, g4data, refs, shmap, maptool, cave
from shmap import obj, trainer, warp, sign, npc_block, trainer_block, set_party, add_flag, mons, set_encounters, s_
from g4data import hidden, cut_tree, smash_rock, boulder, item_ball

WATER = 'Ww'


def level(g, x, y):
    """Ground height of a cell, so nothing is painted across a rim."""
    return (g.lv[y, x], bool(g.lv[y, x]) and g.rim(x, y))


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
    off = [q for q in cells if G(*q) == 't' and len(side(*q, 't')) == 2 and len(side(*q, 'g')) == 2 and side(*q, 'g')[0][0] != -side(*q, 'g')[1][0] and r.random() < .45]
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


class Map(gen4map.GMap):
    """GMap plus: walkable terraces inside cliffs, exact shores, forests that fill free space, scattering."""
    def __init__(self, w, h, sec, seed=1):
        super().__init__(w, h, sec, seed)
        self.floor = np.zeros((h, w), bool)      # raised cells that are walkable ground
        self.taken = np.zeros((h, w), bool)      # objects stand here
        self.held = set(); self.solid = set()

    # ------------------------------------------------------------------ shapes
    def blob(self, cx, cy, rx, ry, c, seed=0, rough=.12, only=None):
        r = random.Random(seed); a1, a2, a3 = (r.uniform(0, 6.3) for _ in range(3))
        for y in range(self.h):
            for x in range(self.w):
                a = math.atan2(y - cy, x - cx)
                k = 1 + rough * (math.sin(2 * a + a1) + .8 * math.sin(3 * a + a2) + .5 * math.sin(5 * a + a3))
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= k * k and (only is None or self.g[y][x] in only):
                    self.g[y][x] = c
        return self

    def road(self, pts, c='p', wd=2, only=None):
        """Road through the points, wd cells wide (top-left corner of the brush follows the line)."""
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                for yy in range(y, y + wd):
                    for xx in range(x, x + wd):
                        if 0 <= xx < self.w and 0 <= yy < self.h and (only is None or self.g[yy][xx] in only):
                            self.g[yy][xx] = c

    def smooth(self, letters, back='g', keep=()):
        """No one-cell-wide bits of these letters (the tile artists have no tiles for them)."""
        for _ in range(12):
            ch = 0
            for c in letters:
                for y in range(self.h):
                    for x in range(self.w):
                        if (x, y) in keep: continue
                        at = lambda X, Y: self.g[min(max(Y, 0), self.h - 1)][min(max(X, 0), self.w - 1)]
                        if self.g[y][x] == c:
                            if (at(x - 1, y) != c and at(x + 1, y) != c) or (at(x, y - 1) != c and at(x, y + 1) != c):
                                nb = [at(x + i, y + j) for i, j in gen4map.N4 if at(x + i, y + j) != c and at(x + i, y + j) in 'gplt']
                                self.g[y][x] = nb[0] if nb else back; ch += 1
                        elif self.g[y][x] in 'glpt':
                            if (at(x - 1, y) == c == at(x + 1, y)) or (at(x, y - 1) == c == at(x, y + 1)):
                                self.g[y][x] = c; ch += 1
            if not ch: break

    def tidy_edges(self):
        """Keep sand paths off the lake bank and light lawns off the paths (no tiles exist for those joins)."""
        at = lambda x, y: self.g[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] == 'p' and any(at(x + i, y + j) == 'w' for i in (-1, 0, 1) for j in (-2, -1, 0, 1)): self.g[y][x] = 'g'
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] == 'l' and any(at(x + i, y + j) in 'pw' for i, j in gen4map.N8): self.g[y][x] = 'g'

    # ------------------------------------------------------------------ objects
    def block(self, x, y, rows, coll=None):
        """rows of tile numbers ('.' or None = leave)."""
        for j, r in enumerate(rows):
            for i, t in enumerate(r):
                if t is not None:
                    self.put(x + i, y + j, t, coll)
                    if 0 <= x + i < self.w and 0 <= y + j < self.h: self.taken[y + j, x + i] = True

    def stamp(self, ref, x0, y0, x1, y1, X, Y, ground=False):
        before = set(self.fix)
        super().stamp(ref, x0, y0, x1, y1, X, Y, ground)
        for x, y in set(self.fix) - before: self.taken[y, x] = True

    def reserve(self, *cells):
        """Keep these cells clear of trees and props (people, items, doors, paths)."""
        for x, y in cells:
            if 0 <= x < self.w and 0 <= y < self.h: self.held.add((x, y))

    def free(self, x, y, ok='g'):
        if (x, y) in self.held: return False
        return (0 <= x < self.w and 0 <= y < self.h and not self.taken[y, x] and (x, y) not in self.fix and self.g[y][x] in ok
                and (self.lv[y, x] == 0 or (self.floor[y, x] and not self.rim(x, y))))

    def forest(self, want, ox=0, oy=0, ok='g'):
        """Trees on every lattice spot where want(x, y) (tree middle) holds and all six cells are free grass."""
        for y in range(oy - 2, self.h, 2):
            for x in range(ox - 2, self.w, 2):
                cells = [(x + i, y + j) for j in range(3) for i in (0, 1)]
                inside = [(a, b) for a, b in cells if 0 <= a < self.w and 0 <= b < self.h]
                if inside and want(x + .5, y + 1) and all(self.free(a, b, ok) or self.g[b][a] in 'KkAaBb' and not self.taken[b, a] and (a, b) not in self.fix for a, b in inside):
                    self.tree(x, y)

    def tree(self, x, y):
        """One tree; merges with trees already standing right behind or in front of it."""
        for j in range(3):
            for i in (0, 1):
                X, Y = x + i, y + j
                if not (0 <= X < self.w and 0 <= Y < self.h): continue
                if j == 2: self.g[Y][X] = self.g[Y][X] if self.g[Y][X] in 'Aa' else 'Kk'[i]
                elif j == 1: self.g[Y][X] = 'Bb'[i]
                else: self.g[Y][X] = 'Aa'[i]

    def scatter(self, tiles, n, seed, ok='g', where=None, gap=2, coll=None):
        r = random.Random(seed); done = []
        for _ in range(n * 60):
            if len(done) >= n: break
            x, y = r.randrange(1, self.w - 1), r.randrange(1, self.h - 1)
            if self.free(x, y, ok) and all(self.g[y + j][x + i] in ok for i, j in gen4map.N4) and (where is None or where(x, y)) \
                    and all(abs(x - a) + abs(y - b) >= gap for a, b in done):
                t = r.choice(tiles); self.block(x, y, [[t]], coll); done.append((x, y))

    def barrier(self, x, y, horizontal, tile):
        """Close the passage through (x, y) with small rocks/bushes; (x, y) itself stays open for the gate object."""
        dx, dy = (1, 0) if horizontal else (0, 1)
        self.held.discard((x, y))
        for s in (-1, 1):
            X, Y = x + s * dx, y + s * dy
            while 0 <= X < self.w and 0 <= Y < self.h and (X, Y) not in self.fix and self.g[Y][X] in 'gltpAa' and self.lv[Y, X] == 0:
                if self.g[Y][X] in 'Aa': self.solid.add((X, Y))       # tree tip: no sneaking past behind it
                else: self.g[Y][X] = 'g'; self.block(X, Y, [[tile]])
                X += s * dx; Y += s * dy
        self.g[y][x] = 'g'; self.held.add((x, y))

    def props(self, blocks, n, seed, ok='g', where=None, gap=3, margin=1):
        """Scatter objects of several tiles: they need free ground (letters ok) with a margin all round."""
        r = random.Random(seed); done = []
        for _ in range(n * 200):
            if len(done) >= n: break
            bl = r.choice(blocks); w, h = len(bl[0]), len(bl)
            x, y = r.randrange(0, self.w - w + 1), r.randrange(0, self.h - h + 1)
            if (where is None or where(x, y)) and all(abs(x - a) + abs(y - b) >= gap for a, b in done) \
                    and all(not (0 <= X < self.w and 0 <= Y < self.h) or self.free(X, Y, ok)
                            for Y in range(y - margin, y + h + margin) for X in range(x - margin, x + w + margin)):
                self.block(x, y, bl); done.append((x, y))
        return done

    # ------------------------------------------------------------------ cliffs with walkable tops
    def L(self, x, y):
        return self.lv[min(max(y, 0), self.h - 1)][min(max(x, 0), self.w - 1)]

    def rim(self, x, y):
        k = self.lv[y, x]
        return k > 0 and any(self.L(x + i, y + j) < k for i, j in gen4map.N8)

    def _cliff(self, x, y):
        t = super()._cliff(x, y)
        k = self.lv[y][x]
        low = lambda i, j: self.L(x + i, y + j) < k
        u, d, l, r = low(0, -1), low(0, 1), low(-1, 0), low(1, 0)
        def inside(i, j):                       # what lies on the high side
            X, Y = x + i, y + j
            if 0 <= X < self.w and 0 <= Y < self.h and self.lv[Y, X] == k and self.floor[Y, X] and not self.rim(X, Y):
                return 'p' if self.g[Y][X] == 'p' else 'g'
            return None
        def outside(i, j):
            X, Y = min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)
            return 'c' if self.lv[Y, X] and (self.rim(X, Y) or not self.floor[Y, X]) else self.g[Y][X]
        sandy = lambda i, j: outside(i, j) == 'p'
        if d and l and sandy(-1, 1) and not inside(1, -1): return 0xa8
        if d and r and sandy(1, 1) and not inside(-1, -1): return 0xa9
        if u and l and sandy(-1, -1): return 0xa0
        if u and r and sandy(1, -1): return 0xa1
        grassy = lambda i, j: outside(i, j) in 'gtl'
        if u and l and grassy(-1, -1): t = 0xe8
        elif u and r and grassy(1, -1): t = 0xea
        elif d and l and grassy(-1, 1): t = 0xf8
        elif d and r and grassy(1, 1): t = 0xfa
        if self.sec != 61: return t
        if d and l:
            o = outside(-1, 1); q = inside(1, -1)
            if q: return {'g': 0x3b0, 'p': 0x3fb if o in 'cp' else 0x3f8}[q] if o != 'W' else t
        elif d and r:
            o = outside(1, 1); q = inside(-1, -1)
            if q: return {'g': 0x3b2, 'p': 0x3fc if o in 'cp' else 0x3fa}[q] if o != 'W' else t
        elif u: return t
        elif d: return {None: t, 'g': 0x3b1, 'p': 0x3f9}[inside(0, -1)]
        elif l: return {None: t, 'g': 0x3a8, 'p': 0x3f0}[inside(1, 0)]
        elif r: return {None: t, 'g': 0x3aa, 'p': 0x3f2}[inside(-1, 0)]
        elif low(-1, 1): return {None: t, 'g': 0x3b6, 'p': 0x3ed}[inside(1, -1)]
        elif low(1, 1): return {None: t, 'g': 0x3b5, 'p': 0x3ec}[inside(-1, -1)]
        return t

    def stairs(self, x0, x1, y0, y1):
        """Stairs of the Sevii set through cliff rows y0..y1, steps in columns x0..x1; rails outside."""
        up = 'p' if self.g[y0 - 1][x0] == 'p' else 'g'
        for y in range(y0, y1 + 1):
            top = y == y0
            self.block(x0 - 1, y, [[{'p': 0x3f3, 'g': 0x3b8}[up] if top else 0x3e7] + [0x3b9] * (x1 - x0 + 1) + [{'p': 0x3f4, 'g': 0x3ba}[up] if top else 0x3cf]])
        self.rails = getattr(self, 'rails', []) + [(x0 - 1, y0 - 1, 'L'), (x1 + 1, y0 - 1, 'R')]

    def cave(self, x, y):
        """Cave mouth; (x, y) = the doorway, in the lower of two cliff rows."""
        self.block(x - 1, y - 1, [[0xed, 0xee, 0xef], [0xf5, 0xf6, 0xf7]])
        self.block(x - 1, y + 1, [[0x117, 0x11f, 0x127] if self.g[y + 1][x] == 'p' else [0xfd, 0xfe, 0xff]], 0)

    def waterfall(self, x, y0, y1):
        """Three wide fall over cliff rows y0..y1 with water above and below (columns x..x+2)."""
        for y in range(y0, y1 + 1):
            self.block(x, y, [[0x2e8, 0x219, 0x2e9] if y == y0 and self.sec == 61 else [0x228, 0x229, 0x22a] if y == y1 else [0x220, 0x221, 0x222]])
        G = lambda X, Y: self.g[Y][X]
        for Y, below in ((y0 - 1, False), (y1 + 1, True)):        # the banks run straight into the fall
            red = G(x - 1, Y) == 'p' or self.lv[Y, x] in (4, 6); deep = G(x + 1, Y) == 'W'
            roof = not below and G(x + 1, Y - 1) not in WATER
            row = []
            for i, X in ((0, x - 1), (1, x), (2, x + 3)):
                k = 2 if roof else 3 if below and G(X, Y) in WATER else 1 if red else 0
                row.append(([(0x1d8, 0x1d9, 0x1da), (0x188, 0x1d9, 0x18a), (0x180, 0x181, 0x182), (0x1d3, 0x1d9, 0x1d4)] if deep else
                            [(0x195, 0x196, 0x197), (0x14d, 0x196, 0x14f), (0x145, 0x146, 0x147), (0x141, 0x196, 0x140)])[k][i])
            self.block(x, Y, [row])

    def dry_banks(self):
        """No trees right under the water, or their tips would hide the bank."""
        self.reserve(*[(x, y) for y in range(1, self.h) for x in range(self.w) if self.g[y - 1][x] in WATER and self.g[y][x] not in WATER])

    # ------------------------------------------------------------------ shores: exact rules
    def _shores(self):
        def land(x, y):
            x, y = min(max(x, 0), self.w - 1), min(max(y, 0), self.h - 1)
            return self.g[y][x] not in WATER or bool(self.lv[y, x] and not self.floor[y, x]) or (self.lv[y, x] > 0 and self.rim(x, y))
        def sand(x, y):
            x, y = min(max(x, 0), self.w - 1), min(max(y, 0), self.h - 1)
            return self.g[y][x] == 'p' and not (self.lv[y, x] and self.rim(x, y))
        T = {('W', 0): dict(ul=0x1ed, u=0x1d1, ur=0x1ee, l=0x1d8, r=0x1da, lt=0x1cb, lb=0x1d3, rt=0x1cc, rb=0x1d4, m=0x1d9, b=(0x1e0, 0x1e1, 0x1e2)),
             ('W', 1): dict(ul=0x180, u=0x181, ur=0x182, l=0x188, r=0x18a, lt=0x18e, lb=0x1d3, rt=0x18d, rb=0x1d4, m=0x1d9, b=(0x190, 0x191, 0x192)),
             ('w', 0): dict(ul=0x122, u=0x123, ur=0x124, l=0x195, r=0x197, lt=0x139, lb=0x141, rt=0x138, rb=0x140, m=0x196, b=(0x132, 0x133, 0x134)),
             ('w', 1): dict(ul=0x145, u=0x146, ur=0x147, l=0x14d, r=0x14f, lt=0x139, lb=0x141, rt=0x138, rb=0x140, m=0x196, b=(0x132, 0x133, 0x134))}
        for y in range(self.h):
            for x in range(self.w):
                if (x, y) in self.fix: continue
                c = self.g[y][x]
                if not land(x, y):
                    u, l, r = land(x, y - 1), land(x - 1, y), land(x + 1, y)
                    s = sand(x, y - 1) if u else sand(x - 1, y) if l else sand(x + 1, y)
                    k = T[(c, int(s))]
                    if u: n = 'ul' if l else 'ur' if r else 'u'
                    elif l: n = 'lt' if not land(x - 1, y - 1) else 'l'
                    elif r: n = 'rt' if not land(x + 1, y - 1) else 'r'
                    else: n = 'lb' if land(x - 1, y - 1) else 'rb' if land(x + 1, y - 1) else 'm'
                    if n in ('lb', 'rb'): k = T[(c, 0)]
                    self.put(x, y, k[n])
                elif c in 'gplt' and not self.taken[y, x] and (self.lv[y, x] == 0 or not self.rim(x, y)) and not land(x, y - 1):
                    w = self.g[y - 1][x]
                    if w == 'w' and c == 'p': c = self.g[y][x] = 'g'
                    k = T[(w, int(c == 'p'))]['b']
                    self.put(x, y, k[0] if land(x - 1, y - 1) else k[2] if land(x + 1, y - 1) else k[1])

    def build(self, sweeps=14):
        self._shores()
        for y in range(self.h):
            for x in range(self.w):
                if self.lv[y, x] and (x, y) not in self.fix and not (self.floor[y, x] and not self.rim(x, y)):
                    self.put(x, y, self._cliff(x, y))
        # sand with nothing but sand (or objects) around it is plain sand
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] == 'p' and (x, y) not in self.fix and not any(
                        0 <= x + i < self.w and 0 <= y + j < self.h and self.g[y + j][x + i] in 'gtlKkAaBb' and not (self.lv[y + j, x + i] and self.rim(x + i, y + j))
                        for i, j in gen4map.N8):
                    self.put(x, y, 0xd9)
        keep = self.lv; self.lv = np.zeros_like(keep)
        b, bad = super().build(sweeps)
        self.lv = keep
        for y in range(1, self.h):              # tree tips standing on open ground
            for x in range(self.w):
                if self.g[y][x] in 'Aa' and self.g[y - 1][x] not in 'AaBbKk' and (x, y) not in self.fix:
                    b[y, x] = refs.full(0x16 if self.g[y][x] == 'A' else 0x17, self.sec)
        for x, y in self.solid: b[y, x] = b[y, x] & 0x3ff | 0x400
        # stair rail tips on the ground above the stairs
        for x, y, s in getattr(self, 'rails', []):
            if (x, y) in self.fix: continue
            t = int(b[y, x]) & 0x3ff
            n = {('p', 'L'): 0x3ff, ('p', 'R'): 0x39c, ('g', 'L'): 0x39d, ('g', 'R'): 0x39e}.get((self.g[y][x], s))
            if n and gen4map.nz(t) in (8, 0xd9): b[y, x] = 0x3000 | n
        def soil(X, Y):                         # sand cells the solver left without their edge
            X, Y = min(max(X, 0), self.w - 1), min(max(Y, 0), self.h - 1)
            return self.g[Y][X] in 'gtlAaBbKk' and (X, Y) not in self.fix
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] != 'p' or (x, y) in self.fix or int(b[y, x]) & 0x3ff != 0xd9: continue
                u, d, l, q = soil(x, y - 1), soil(x, y + 1), soil(x - 1, y), soil(x + 1, y)
                if u and d or l and q: continue
                t = (0xd0 if l else 0xd2 if q else 0xd1) if u else (0xe0 if l else 0xe2 if q else 0xe1) if d else 0xd8 if l else 0xda if q else None
                if t: b[y, x] = refs.full(t, self.sec)
        for y in range(self.h):                 # exact edges of the light lawns
            for x in range(self.w):
                if self.g[y][x] != 'l' or (x, y) in self.fix: continue
                e = lambda i, j: self.g[min(max(y + j, 0), self.h - 1)][min(max(x + i, 0), self.w - 1)] != 'l'
                u, d, l, q = e(0, -1), e(0, 1), e(-1, 0), e(1, 0)
                t = (0xbb if l else 0xbd if q else 0xbc) if u else (0xcb if l else 0xcd if q else 0xcc) if d else 0xc3 if l else 0xc5 if q else \
                    next((t for i, j, t in ((-1, -1, 0xb2), (1, -1, 0xc2), (-1, 1, 0xba), (1, 1, 0xca)) if e(i, j)), 0xc4)
                b[y, x] = refs.full(t, self.sec)
        dress(self, b, people(self.name) | self.held, 7, getattr(self, 'plants', PLANTS))
        return b, bad


SEAROCKS = [[[0x110, 0x111], [0x118, 0x119]], [[0x110, 0x111], [0x118, 0x119]], [[0x1cd, 0x1ce], [0x1d5, 0x1d6]]]
PONDROCK = [[0x143 + 0, 0x144], [0x14b, 0x14c]]
SPIRE_G = [[0x360, 0x361], [0x368, 0x369]]          # rock spires, set 61: on grass / on sand
SPIRE_P = [[0x112, 0x113], [0x11a, 0x11b]]


def shoulders(g):
    """Walkable cells touching the back edge of their own shelf (would show a hard edge)."""
    out = []
    for y in range(1, g.h - 1):
        for x in range(1, g.w - 1):
            if g.floor[y, x] and not g.rim(x, y):
                k = g.lv[y, x]
                for i, j in gen4map.N8:
                    X, Y = x + i, y + j
                    if g.lv[Y, X] == k and g.rim(X, Y) and any(g.L(X + a, Y - 1) < k for a in (-1, 0, 1)) and not g.L(X, Y + 1) < k and (j < 0 or g.L(X, Y - 1) < k):
                        out.append((x, y)); break
    return out


def clean(name, objs, warps, signs, people=()):
    """Take out what an earlier run of this script added (new things are appended again by apply)."""
    p = 'data/maps/%s/map.json' % name
    m = json.load(open(p))
    new = {o['script'] for o in objs}
    m['object_events'] = [o for o in m['object_events'] if o['script'] not in new]
    sc = {s.get('script') for s in signs} - {None}
    m['bg_events'] = [s for s in m['bg_events'] if s.get('script') not in sc and s.get('type') != 'hidden_item']
    m['warp_events'] = m['warp_events'][:warps]
    shmap._dump(p, m)


def s_block(P, label, item):
    return '%s_EventScript_%s::\n\tfinditem %s\n\tend\n\n' % (P, label, item)


def quest(P, who, thing, found, done, reward, ask, thanks, after, pick):
    """Small errand: talk -> pick up the thing (an item ball on the map) -> come back for the reward."""
    return '''%(P)s_EventScript_%(who)s::
	lock
	faceplayer
	goto_if_set %(done)s, %(P)s_EventScript_%(who)sAfter
	goto_if_set %(found)s, %(P)s_EventScript_%(who)sThanks
	msgbox %(P)s_Text_%(who)sAsk
	release
	end

%(P)s_EventScript_%(who)sThanks::
	msgbox %(P)s_Text_%(who)sThanks
	giveitem %(reward)s
	goto_if_eq VAR_RESULT, FALSE, %(P)s_EventScript_%(who)sNoRoom
	setflag %(done)s
	msgbox %(P)s_Text_%(who)sAfter
	release
	end

%(P)s_EventScript_%(who)sNoRoom::
	msgbox %(P)s_Text_%(who)sNoRoom
	release
	end

%(P)s_EventScript_%(who)sAfter::
	msgbox %(P)s_Text_%(who)sAfter
	release
	end

%(P)s_EventScript_%(thing)s::
	lock
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message %(P)s_Text_%(thing)s
	waitfanfare
	waitmessage
	waitbuttonpress
	closemessage
	removeobject VAR_LAST_TALKED
	setflag %(found)s
	release
	end

%(P)s_Text_%(who)sAsk:
%(ask)s

%(P)s_Text_%(who)sThanks:
%(thanks)s

%(P)s_Text_%(who)sNoRoom:
%(room)s

%(P)s_Text_%(who)sAfter:
%(after)s

%(P)s_Text_%(thing)s:
%(pick)s

''' % dict(P=P, who=who, thing=thing, found=found, done=done, reward=reward, ask=s_(ask), thanks=s_(thanks), after=s_(after), pick=s_(pick),
           room=s_('Oh, your BAG is full. Make some/room and come back!'))


def reach(b, m, start, block=()):
    """Cells that can be walked to from start; block = extra blocked cells (gates shut)."""
    h, w = b.shape; col = (b >> 10) & 3
    col = np.where((b >> 12) == 1, 1, col)                   # water: needs Surf
    bad = {(o['x'], o['y']) for o in m['object_events'] if not o['script'].startswith('EventScript_')} | set(block)
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        for i, j in gen4map.N4:
            p = (x + i, y + j)
            if 0 <= p[0] < w and 0 <= p[1] < h and p not in seen and p not in bad and not col[p[1], p[0]]:
                seen.add(p); todo.append(p)
            q = (x, y + 2)
            if j == 1 and q[1] < h and (int(b[y + 1, x]) & 0x3ff) in g4data.LEDGE and col[y + 1, x] and q not in seen and q not in bad and not col[q[1], q[0]]:
                seen.add(q); todo.append(q)
    return seen


def leak(b, m, start, target, cells):
    """One walking route that gets past closed gates (for debugging)."""
    col = np.where((b >> 12) == 1, 1, (b >> 10) & 3); prev = {start: None}; todo = [start]
    for x, y in todo:
        if abs(x - target[0]) + abs(y - target[1]) <= 1:
            r = []; p = (x, y)
            while p: r.append(p); p = prev[p]
            return r[::-1]
        for i, j in gen4map.N4:
            p = (x + i, y + j)
            if 0 <= p[0] < b.shape[1] and 0 <= p[1] < b.shape[0] and p not in prev and p not in cells and not col[p[1], p[0]]: prev[p] = (x, y); todo.append(p)


def gates(name, b, start, tests):
    """tests: (what, target, gate cells): the target must be shut off while the gate is closed."""
    m = json.load(open('data/maps/%s/map.json' % name))
    S = reach(b, m, start)
    for o in m['object_events'] + m['warp_events'] + m['bg_events']:
        if not any((o['x'] + i, o['y'] + j) in S for i, j in gen4map.N4 + [(0, 0)]):
            print('   needs Surf (or cut off): %s %s' % ((o['x'], o['y']), o.get('script', o.get('item', o.get('dest_map')))))
    allg = {(o['x'], o['y']) for o in m['object_events'] if o['script'].startswith('EventScript_')}
    nb = lambda p, S: any((p[0] + i, p[1] + j) in S for i, j in gen4map.N4 + [(0, 0)])
    for what, t, cells in tests:
        shut, op = reach(b, m, start, cells), reach(b, m, start)
        print('   gate %-28s shut: %s   open: %s' % (what, 'reachable!!' if nb(t, shut) else 'closed ok', 'ok' if nb(t, op) else 'NOT REACHED'))
        if nb(t, shut) and os.environ.get('LEAK'): print(leak(b, m, start, t, cells))


def show(name):
    if len(sys.argv) > 1:
        os.makedirs(sys.argv[1], exist_ok=True)
        g4data.picture(name, '%s/%s.png' % (sys.argv[1], name))


# ===================================================================================== Magmaw
MAGMAW_SPOTS = dict(deserter=(36, 52), arnie=(41, 47), simon=(17, 36), jason=(33, 39), lewis=(35, 29), miner=(16, 34), log=(31, 14), kid=(29, 53),
                    fire=(50, 36), west=(8, 47), crater=(39, 17), scrub=(12, 24), guard=(43, 21), h1=(11, 50), h2=(47, 27), h3=(22, 13), smash=(20, 47), boulder=(30, 18))
def magmaw():
    W, H = 60, 64
    g = Map(W, H, 61, seed=5); g.name = 'Magmaw'
    g.rect(0, 0, W, H, 'w')                  # the sea: pond tiles stay blue in the Ash colours, 'W' is lava
    # ---- coast (level 0): the landing beach in the south
    coast = {42: (6, 53), 46: (7, 52), 48: (9, 52), 51: (11, 50), 53: (14, 47), 55: (18, 45), 57: (22, 41), 59: None}
    pick = lambda tab, y: tab[max([a for a in tab if a <= y] or [min(tab)])]
    for y in range(42, H):
        s = pick(coast, y)
        if s: g.rect(s[0], y, s[1], y, 'g')
    g.blob(4, 52, 2.6, 2.1, 'g', 3, .05); g.blob(55, 56, 3.2, 2.2, 'g', 8, .1)      # islets
    # ---- the mountain: footprint and south edge of every level; 2, 4, 6 are walkable shelves
    WL = {3: 13, 8: 9, 14: 6, 21: 4, 31: 4, 38: 6}
    ER = {3: 45, 8: 49, 14: 52, 21: 55, 31: 55, 38: 53}
    def south(k, x):
        a = 43 + (2 if 17 <= x <= 23 else 0) - (2 if x >= 47 else 0) - (1 if x <= 9 else 0)
        b = 32 + (2 if 24 <= x <= 33 else 0) - (2 if x >= 42 else 0)
        c = 20 + (1 if 25 <= x <= 36 else 0) - (2 if x <= 15 else 0)
        return {1: a, 2: a - 1, 3: b, 4: b - 1, 5: c, 6: c - 1, 7: 11 - (1 if x < 22 or x > 40 else 0), 8: 10 - (1 if x < 22 or x > 40 else 0)}[k]
    INS = {1: 0, 2: 0, 3: 3, 4: 3, 5: 8, 6: 8, 7: 11, 8: 11}       # two levels at a time share their side walls
    for y in range(3, 46):
        for x in range(W):
            lv = 0
            for k in range(1, 9):
                q = (k - 1) // 2 * 3; yy = max(y - q, 3)
                if pick(WL, yy) + INS[k] <= x <= pick(ER, yy) - INS[k] and y >= 3 + q and y <= south(k, x): lv = k
            g.lv[y, x] = lv
            if lv:
                g.g[y][x] = 'g' if lv == 2 else 'p'
                g.floor[y, x] = lv == 2 and y > south(3, x) or lv == 4 and y > south(5, x) or lv == 6 and y > south(7, x)
    raised = lambda cells, k: [g.lv.__setitem__((y, x), k) or g.floor.__setitem__((y, x), False) for x, y in cells]
    box = lambda x0, y0, x1, y1: [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    raised(box(17, 9, 41, 11), 7); raised(box(10, 17, 13, 18) + box(7, 22, 9, 24) + box(49, 22, 51, 24), 5)             # the crater floor reaches behind the lava on both sides
    for x, y in box(17, 12, 21, 14) + box(37, 12, 40, 14): g.lv[y, x] = 6; g.floor[y, x] = True; g.g[y][x] = 'p'
    for k in (2, 4):                                               # rock behind a shelf stands one step above it
        up = {(x, y) for y in range(3, 46) for x in range(1, W - 1) if g.lv[y, x] == k and not g.floor[y, x] and not g.rim(x, y)}
        big = lambda x, y: (x, y) in up or g.lv[y, x] > k
        ok = {(x, y) for x, y in up if any(all(big(x + i + a, y + j + c) for a in (0, 1) for c in (0, 1)) for i in (-1, 0) for j in (-1, 0))}
        raised(ok, k + 1)
    # crater horns and crags
    raised(box(14, 12, 17, 15), 7); raised(box(14, 12, 16, 14), 8)
    raised(box(41, 12, 43, 16), 7); raised(box(42, 12, 43, 15), 8)
    # ---- lava
    g.blob(30, 14.5, 8.6, 2.9, 'W', 4, .1, only='p'); g.rect(27, 13, 32, 15, 'W')
    g.rect(29, 16, 31, 19, 'W')
    g.blob(29, 25.5, 6, 3.4, 'W', 9, .14, only='p'); g.rect(29, 22, 31, 26, 'W'); g.rect(26, 26, 28, 32, 'W')
    g.blob(25, 37.5, 5.6, 2.6, 'W', 2, .1, only='gp'); g.rect(26, 35, 28, 38, 'W'); g.rect(19, 38, 21, 43, 'W')
    g.blob(20, 49.5, 2.4, 1.5, 'W', 6, .05, only='gp'); g.rect(19, 46, 21, 48, 'W')
    g.blob(40, 26, 3.4, 1.4, 'W', 5, .1, only='p')
    g.blob(45, 38, 3.6, 1.3, 'W', 5, .1, only='g')
    g.smooth('W')
    # ---- roads and ash ground
    g.road([(31, 58), (31, 52), (36, 49), (40, 46), (40, 44)], 'p', 3, 'g')
    g.road([(31, 52), (25, 51), (24, 47)], 'p', 2, 'g')
    g.road([(8, 49), (10, 46), (14, 45)], 'p', 2, 'g')
    g.road([(40, 40), (38, 39), (33, 38), (31, 37)], 'p', 2, 'g'); g.road([(40, 38), (42, 34), (46, 34), (48, 33)], 'p', 2, 'g')
    g.road([(19, 37), (15, 36), (13, 34)], 'p', 2, 'g'); g.road([(14, 33), (19, 33)], 'p', 2, 'g')
    g.blob(12, 38.5, 3, 1.6, 'p', 3, .1, 'g'); g.blob(36, 54, 3, 1.4, 'p', 3, .1, 'g')
    # ash-grey patches on the red shelves
    g.blob(16, 26, 4, 2.6, 'g', 7, .15, 'p'); g.blob(42, 24.5, 6, 3.2, 'g', 12, .1, 'p')
    g.smooth('gp', 'g')
    # rock bridges over the lava, one cell wide
    g.rect(29, 14, 31, 15, 'p')                                    # crater island
    g.rect(21, 15, 28, 15, 'p')
    g.rect(29, 18, 31, 18, 'p')
    g.rect(20, 37, 31, 37, 'p')                                    # shelf 1
    g.rect(13, 47, 24, 47, 'p'); g.rect(22, 48, 24, 48, 'p')       # beach
    # ash scrub (encounters)
    g.blob(46, 48.5, 3.4, 1.6, 't', 5, .1, 'g'); g.blob(27, 54.5, 3, 1.5, 't', 6, .1, 'g')
    g.blob(36, 41, 2.6, 1.0, 't', 6, .1, 'g'); g.blob(9.5, 38, 2, 2.2, 't', 6, .1, 'g')
    g.blob(16, 26, 2.8, 1.7, 't', 8, .1, 'g'); g.blob(44, 26, 3, 1.2, 't', 8, .1, 'g')
    # ---- lava falls, stairs, cave mouths
    g.waterfall(29, 20, 21); g.waterfall(26, 33, 34); g.waterfall(19, 44, 45)
    g.stairs(40, 41, 42, 43); g.stairs(18, 19, 31, 32); g.stairs(21, 22, 19, 20)
    g.cave(14, 32); g.cave(43, 20); g.cave(22, 11)                    # hideout, Pyro Cave, new Victory Road (link_victory.py adds its warp)
    g.reserve((22, 12), (22, 13), (21, 12), (23, 12))
    # ---- plank bridge on shelf 2 and the dock
    for x in range(23, 32):
        g.block(x, 28, [[0x37f], [0x387], [0x38f]], 0)
        if g.g[31][x - 1] == g.g[31][x] == g.g[31][x + 1] == 'W': g.block(x, 31, [[0x377 if x % 3 == 0 else 0x386]])
    for y in range(58, 64): g.block(31, y, [[0x3c4, 0x3c5, 0x3c6]], 0)
    # ---- burnt groves, rocks, Helix gear
    for v in MAGMAW_SPOTS.values(): g.reserve(*[(v[0] + i, v[1] + j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])
    g.reserve(*[(x, y) for x in range(12, 17) for y in range(33, 36)], *[(x, y) for x in range(38, 44) for y in range(39, 48)], *[(x, y) for x in range(16, 26) for y in range(17, 23)],
              *[(x, y) for x in range(16, 22) for y in range(29, 35)])
    g.forest(lambda x, y: 45 < y < 53 and x > 48 + (y % 3) or 45 < y < 58 and (x - 45) ** 2 + (y - 53) ** 2 * 2 < 12)
    g.forest(lambda x, y: 48 < y < 60 and (x - 23) ** 2 / 9 + (y - 55) ** 2 / 4 < 1.6 or (x - 30) ** 2 / 14 + (y - 47) ** 2 / 3 < 1)
    g.forest(lambda x, y: 31 < y < 41 and (x > 49 or (x - 37) ** 2 / 9 + (y - 34.5) ** 2 / 3 < 1.3 or (x - 27) ** 2 + (y - 41) ** 2 < 3))
    g.forest(lambda x, y: 40 < y < 50 and x < 9.5)
    # the Helix yard in front of the hideout
    g.block(38, 22, [[0x66, 0x66, 0x66, 0x66]]); g.block(45, 22, [[0x66, 0x66, 0x66]])
    g.block(37, 23, [[0x2a2], [0x2a1]]); g.block(47, 23, [[0x2b3]]); g.block(46, 23, [[0x2b3]])
    # crates and a fence at the dock
    g.block(27, 57, [[0x66, 0x66, 0x66, 0x66]]); g.block(34, 57, [[0x66, 0x66, 0x66, 0x66, 0x66]])
    g.block(35, 56, [[0x2b3, 0x2b3]]); g.block(29, 56, [[0x2b3]])
    g.block(34, 53, [[0x4b]])
    g.props([SPIRE_G], 7, 3, 'g'); g.props([SPIRE_P], 5, 4, 'p', lambda x, y: y < 30)
    g.scatter([0x39], 26, 5, 'g', gap=3); g.scatter([0x38], 22, 6, 'p', gap=3, where=lambda x, y: y < 31)
    g.props([[[0x153, 0x154], [0x15b, 0x15c]]], 60, 7, 'w', gap=5, margin=1, where=lambda x, y: x < 5 or x > 52 or y > 48 or y < 2)
    old = g._cliff                                                # corners over the sea: the pack's have deep-sea (lava) pixels
    g._cliff = lambda x, y: {0x120: 0xe8, 0x121: 0xea, 0x128: 0xf8, 0x129: 0xfa}.get(old(x, y), old(x, y))
    return g

def magmaw_data():
    P = 'Magmaw'; S = MAGMAW_SPOTS; E = P + '_EventScript_'
    g = magmaw()
    add_flag('FLAG_MAGMAW_DATA_LOG', 'FLAG_UNUSED_0x4EC'); add_flag('FLAG_MAGMAW_DESERTER_DONE', 'FLAG_UNUSED_0x4ED')
    objs = [obj('OBJ_EVENT_GFX_SCIENTIST_1', *S['deserter'], E + 'Deserter', 'MOVEMENT_TYPE_LOOK_AROUND'),
            obj('OBJ_EVENT_GFX_SAILOR_FRLG', *S['kid'], E + 'Boatman', 'MOVEMENT_TYPE_FACE_RIGHT'),
            obj('OBJ_EVENT_GFX_HIKER', *S['miner'], E + 'Miner', 'MOVEMENT_TYPE_FACE_LEFT'),
            trainer('OBJ_EVENT_GFX_POKE_MANIAC_FRLG', *S['arnie'], E + 'Arnie', 'MOVEMENT_TYPE_FACE_DOWN', 3),
            trainer('OBJ_EVENT_GFX_POKE_MANIAC_FRLG', *S['simon'], E + 'Simon', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
            trainer('OBJ_EVENT_GFX_MAN', *S['jason'], E + 'Jason', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
            trainer('OBJ_EVENT_GFX_POKE_MANIAC_FRLG', *S['lewis'], E + 'Lewis', 'MOVEMENT_TYPE_FACE_LEFT', 3),
            item_ball(*S['log'], E + 'DataLog', 'FLAG_MAGMAW_DATA_LOG'),
            item_ball(*S['west'], E + 'ItemHeatRock', 'FLAG_HIDDEN_ITEM_POKEMON_MANSION_1F_MOON_STONE'),
            item_ball(*S['crater'], E + 'ItemFlameOrb', 'FLAG_HIDDEN_ITEM_POKEMON_MANSION_3F_RARE_CANDY'),
            item_ball(*S['scrub'], E + 'ItemMaxRevive', 'FLAG_HIDDEN_ITEM_POKEMON_MANSION_B1F_ELIXIR')]
    signs = [sign(34, 53, E + 'Sign'),
             hidden(*S['h1'], 'ITEM_STAR_PIECE', 'FLAG_HIDDEN_ITEM_ROUTE20_STARDUST'),
             hidden(*S['h2'], 'ITEM_FULL_RESTORE', 'FLAG_HIDDEN_ITEM_VICTORY_ROAD_1F_FULL_RESTORE'),
             hidden(*S['h3'], 'ITEM_MAGMARIZER', 'FLAG_HIDDEN_ITEM_ROUTE23_FULL_RESTORE')]
    for t, team in (('BURGLAR_ARNIE', [('Magcargo', 55), ('Houndoom', 56)]), ('BURGLAR_SIMON', [('Ninetales', 56), ('Salazzle', 56)]),
                    ('BURGLAR_LEWIS', [('Heatmor', 56), ('Coalossal', 57)]), ('TAMER_JASON', [('Turtonator', 56), ('Pyroar', 57)])):
        set_party('TRAINER_' + t, team)
    script = (npc_block(P, 'Sign', 'MAGMAW LANDING/HELIX property! Hot lava ahead.', 'MSGBOX_SIGN')
        + npc_block(P, 'Boatman', "That's no sea out there. It's/lava, all the way to the rocks.|My planks smoke, but they hold.")
        + npc_block(P, 'Miner', 'PYRO CAVE is right behind me.|The rock bridges are narrow, but/they are older than HELIX.|A strong POKéMON could shove the/boulder up by the crater, too.')
        + trainer_block(P, 'Arnie', 'TRAINER_BURGLAR_ARNIE', "HELIX pays well for stolen/POKéMON. Yours look valuable!", 'My loot! My pride!', 'HELIX takes them all up the/mountain. Nobody comes back.')
        + trainer_block(P, 'Simon', 'TRAINER_BURGLAR_SIMON', 'Halt! That cave is our/hiding place!', 'Too hot to handle…', 'We dug for MAGMAW gold.|All we got was burnt boots.')
        + trainer_block(P, 'Jason', 'TRAINER_TAMER_JASON', 'I train my team over open/lava. Can you keep your cool?', 'You were cooler than ice.', 'The ash gets in your eyes.|Look twice before you step/on a rock bridge.')
        + trainer_block(P, 'Lewis', 'TRAINER_BURGLAR_LEWIS', "You're sneaking to the hideout!/So was I!", 'Then you go first.', "That guard never sleeps.|I've been watching for a week.")
        + s_block(P, 'ItemHeatRock', 'ITEM_HEAT_ROCK') + s_block(P, 'ItemFlameOrb', 'ITEM_FLAME_ORB') + s_block(P, 'ItemMaxRevive', 'ITEM_MAX_REVIVE')
        + quest(P, 'Deserter', 'DataLog', 'FLAG_MAGMAW_DATA_LOG', 'FLAG_MAGMAW_DESERTER_DONE', 'ITEM_LIFE_ORB',
                "Shh! I quit HELIX last night.|My DATA LOG proves what they do/to the shiny POKéMON.|I dropped it on the island in/the crater when I ran.",
                "My DATA LOG! Now the whole/region will learn the truth.|Take this. I built it in their/lab, but you'll use it well.",
                "I'll bring the log to the/detectives on the mainland.",
                "You found a scorched DATA LOG!|It says: Subject D is awake/again. It wants more shinies."))
    clean(P, objs, 2, signs)
    b, bad = g4data.apply(P, g, biome='Ash', at={E + 'Guard': S['guard'], E + 'ItemFireStone': S['fire']}, warps=[(14, 32), (43, 20)],
                 add_objects=objs + [smash_rock(*S['smash']), boulder(*S['boulder'])], add_signs=signs, add_script=script, border=g4data.SEA)
    m = json.load(open('data/maps/Magmaw/map.json'))       # the guard blocks the hideout as before: check the rest without him
    m['object_events'] = [o for o in m['object_events'] if o['script'] != E + 'Guard']
    print('without the guard:'); g4data.check(P, b, m)
    gates(P, b, (32, 60), [('west beach (Rock Smash)', S['west'], [S['smash']]), ('crater ledge (Strength)', S['crater'], [S['boulder']]), ('Pyro Cave without gates', (14, 33), [S['smash'], S['boulder']]), ('crater island without gates', S['log'], [S['smash'], S['boulder']])])
    show(P)


# ===================================================================================== Lumara East Road
def near(pts):
    """Distance from a point to a line through pts."""
    def d(x, y):
        best = 99
        for (a, b), (c, e) in zip(pts, pts[1:]):
            n = max((c - a) ** 2 + (e - b) ** 2, 1e-9); t = min(1, max(0, ((x - a) * (c - a) + (y - b) * (e - b)) / n))
            best = min(best, math.hypot(x - a - t * (c - a), y - b - t * (e - b)))
        return best
    return d


BERRY = {'orange': (13, 11, 15, 14), 'orange2': (14, 6, 16, 9), 'green': (30, 5, 32, 8), 'pink': (33, 6, 35, 9)}
def berry_tree(g, x, y, kind):
    """Big round tree of the Berry Forest set: 3 wide, 3 tall, (x, y) = top left."""
    a = BERRY[kind]
    for j in range(3):
        for i in range(3):
            if g.g[y + j][x + i] not in 'g': print('   berry tree', (x, y), 'stands on', g.g[y + j][x + i])
    g.stamp('THREE_ISLAND_BERRY_FOREST', a[0], a[1] + 1, a[2], a[3], x, y)
    g.reserve(*[(x + i, y + j) for i in range(-1, 4) for j in range(-1, 4)])


EAST_SPOTS = dict(malik=(8, 22), grace=(33, 25), koji=(52, 38), nolan=(20, 40), cole=(43, 47), camper=(4, 9), girl=(8, 9), angler=(22, 6), ranger=(8, 32), hiker=(57, 26),
                  bell=(52, 7), fang=(23, 24), pp=(60, 49), net=(5, 45), h1=(40, 30), h2=(47, 6), h3=(12, 42), cut=(40, 7), smash=(8, 37), smash2=(26, 46), boulder=(54, 48))
def east_road():
    W, H = 64, 56; S = EAST_SPOTS
    g = Map(W, H, 58, seed=3); g.name = 'LumaraEastRoad'
    # ---- cliffs in the north-east with the cave mouth
    for k, (x0, y0, x1, y1) in enumerate([(46, 13, 63, 22), (48, 14, 63, 21), (51, 15, 60, 18)], 1):
        g.lv[y0:y1 + 1, x0:x1 + 1] = np.maximum(g.lv[y0:y1 + 1, x0:x1 + 1], k)
    g.lv[22:26, 61:64] = 1
    # ---- the lake and its islets
    g.blob(30, 25.5, 15.5, 14, 'w', 21, .11)
    g.blob(34, 25, 5.4, 3, 'g', 2, .06); g.blob(22, 23.5, 3.1, 2.4, 'g', 4, .06); g.art(38, 29, ['.ggg..', 'gggggg', '..ggg.']); g.art(25, 31, ['..ggg.', 'gggggg', 'ggggg.', '.ggg..'])
    # ---- roads
    north = [(5, 29), (6, 24), (8, 18), (12, 11), (19, 8), (27, 7), (33, 8)]
    south = [(33, 42), (39, 45), (47, 44), (53, 40), (55, 33), (55, 25)]
    trail = [(6, 32), (8, 37), (10, 42), (17, 46), (26, 46), (32, 43)]
    grove = [(33, 8), (40, 7), (47, 7), (52, 8)]
    glade = [(49, 46), (54, 48), (58, 48)]
    nook = [(9, 41), (5, 45)]; camp = [(9, 15), (6, 9)]
    g.road(north, 'p', 3, 'g'); g.road(south, 'p', 3, 'g')
    g.rect(0, 28, 5, 31, 'p'); g.rect(32, 8, 34, 11, 'p'); g.rect(32, 40, 34, 43, 'p'); g.rect(54, 24, 57, 27, 'p')
    g.rect(44, 18, 48, 25, 'g')
    g.smooth('w'); g.tidy_edges(); g.rect(32, 40, 34, 43, 'p'); g.smooth('p', 'g')
    # ---- the long bridge
    ys = [y for y in range(10, 44) if g.g[y][33] == 'w']
    for y in range(min(ys) - 1, max(ys) + 2):
        if not 23 <= y <= 27: g.block(32, y, [[0x1c5, 0x1c6, 0x1c7]], 0)
    y = min(y for y in range(8, 30) if g.g[y][24] == 'w' and g.g[y][25] == 'w')
    for j in range(y - 1, y + 4): g.block(24, j, [[0x1c5, 0x1c7]], 0)        # fishing pier
    S['nolan'] = (24, y + 3)
    # ---- light lawns, tall grass
    g.blob(17, 13.5, 2.4, 1.6, 'l', 3, .1, 'g'); lawn(g, 5.6, 9, 3.4, 1.5, 3); lawn(g, 52.2, 8.6, 3.2, 2.2, 5)
    for a in [(5, 20, 2.4, 3), (14, 17.5, 2.6, 1.7), (24, 4, 3, 1.3), (38, 48.5, 2.6, 2), (48, 48, 2.2, 1.4), (50, 34, 2.2, 3), (59, 31, 1.8, 3), (13, 41.2, 2.6, 1.5), (45, 9.5, 2, 1.2)]:
        g.blob(*a, 't', int(a[0]), .13, 'g')
    g.tidy_edges(); g.rect(32, 40, 34, 43, 'p'); g.smooth('tl', 'g'); g.rect(32, 12, 34, 12, 'p'); ragged(g, 4, people('LumaraEastRoad')); g.dry_banks()
    for v in S.values(): g.reserve(*[(v[0] + i, v[1] + j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])
    # ---- woods everywhere else
    lines = [(near(north), 3.6), (near(south), 3.8), (near(trail), 1.9), (near(grove), 2.0), (near(glade), 1.6), (near(nook), 1.8), (near(camp), 2)]
    rooms = [(16, 13, 4.6, 3.4), (5.5, 9, 4.6, 3.6), (52, 8, 4.6, 3.2), (43, 48, 7, 4), (59, 48, 3.4, 2.8), (5, 45, 2.6, 2.4), (5, 20, 3, 3.6), (24, 4.5, 4, 2.4), (57, 30, 4, 5), (50, 35, 3.4, 4), (17, 42, 5, 2.6)]
    def clear(x, y):
        if x > 53 and 41 < y < 46.1 and not (59 <= x <= 62 and y > 44): return False
        return any(f(x, y) < r for f, r in lines) or any(((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1 for a, b, c, d in rooms)
    # ---- big berry trees and flowers in the open places
    g.cave(55, 22)
    for x, y, k in [(11, 4, 'orange'), (21, 11, 'pink'), (36, 3, 'orange2'), (49, 3, 'pink'), (55, 5, 'orange'), (56, 9, 'green'), (41, 40, 'orange'), (46, 38, 'green'),
                    (49, 29, 'orange2'), (59, 34, 'pink'), (42, 49, 'pink'), (47, 51, 'orange'), (36, 24, 'pink'), (20, 23, 'orange2'), (15, 48, 'green'), (59, 45, 'orange2'), (13, 36, 'pink')]:
        berry_tree(g, x, y, k)
    g.forest(lambda x, y: not clear(x, y) and not (27.4 < y < 32.5 and x < 5))
    g.block(26, 33, [[0x32, FLOWER]]); g.block(28, 32, [[FLOWER]]); g.block(27, 34, [[FLOWER]])       # the south-west islet
    # ---- the camp: benches, a log fence, a notice
    g.block(2, 7, [[0x66] * 3]); g.block(7, 7, [[0x66] * 3])
    g.block(3, 11, [[0x1c5, 0x1c6, 0x1c7]]); g.block(7, 11, [[0x1c5, 0x1c6, 0x1c7]]); g.block(5, 7, [[0x4b]])
    g.block(36, 41, [[0x4b]]); g.block(30, 11, [[0x66, 0x66]]); g.block(35, 12, [[0x66, 0x66]])
    g.block(4, 26, [[0x4b]]); g.reserve((4, 27), (3, 26), (5, 26))
    g.block(52, 24, [[0x66] * 3]); g.block(58, 24, [[0x66] * 3])
    g.forest(lambda x, y: any(abs(x - a) < 2.1 and abs(y - b) < 1.6 for a, b in [(61, 38), (47, 41), (42, 42), (50, 25), (13, 21), (12, 34), (28, 3), (60, 27)]))
    # ---- rows of bushes / fallen rocks with one gap for the gates
    g.block(16, 33, [[0x32, 0x32]]); g.solid |= {(24, 38), (25, 38)}          # no way round the old trail along the lake
    g.barrier(40, 7, 0, 0x32); g.barrier(8, 37, 1, 0x39); g.barrier(26, 46, 0, 0x39); g.barrier(54, 48, 0, 0x39)
    return g, clear


def east_road_data():
    P = 'LumaraEastRoad'
    g, clear = east_road()
    r = random.Random(4)
    F = [0x282, 0x282, 0x2ae, 0x2af, 0x2b6]
    for cx, cy, rx, ry, n in [(17, 13, 4, 3, 9), (52, 8, 4, 3, 12), (43, 47, 6, 3, 14), (33, 25, 4, 3, 6), (8, 18, 4, 6, 8), (55, 33, 6, 5, 10), (26, 6, 5, 3, 7), (22, 23, 3, 2, 4), (58, 47, 3, 2, 5), (5, 45, 2, 2, 4), (14, 41, 5, 3, 6)]:
        g.scatter(F, 2 * n, r.randrange(999), 'g', gap=1, where=lambda x, y: x > 8 and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1.2)
    g.scatter([0x3a, 0x39, 0x3a, 0x32], 26, 8, 'g', gap=4, where=clear)
    E = P + '_EventScript_'; S = EAST_SPOTS
    add_flag('FLAG_LUMARA_EAST_BELL', 'FLAG_UNUSED_0x4E8'); add_flag('FLAG_LUMARA_EAST_BELL_DONE', 'FLAG_UNUSED_0x4E9')
    objs = [trainer('OBJ_EVENT_GFX_FISHER', *S['nolan'], E + 'Nolan', 'MOVEMENT_TYPE_FACE_UP', 3),
            trainer('OBJ_EVENT_GFX_MAN', *S['cole'], E + 'Cole', 'MOVEMENT_TYPE_FACE_UP', 3),
            obj('OBJ_EVENT_GFX_CAMPER_FRLG', *S['camper'], E + 'Camper', 'MOVEMENT_TYPE_FACE_RIGHT'),
            obj('OBJ_EVENT_GFX_LITTLE_GIRL_FRLG', *S['girl'], E + 'Girl', 'MOVEMENT_TYPE_LOOK_AROUND'),
            obj('OBJ_EVENT_GFX_COOLTRAINER_F', *S['ranger'], E + 'Ranger', 'MOVEMENT_TYPE_FACE_UP'),
            obj('OBJ_EVENT_GFX_HIKER', *S['hiker'], E + 'Hiker', 'MOVEMENT_TYPE_FACE_LEFT'),
            item_ball(*S['bell'], E + 'Bell', 'FLAG_LUMARA_EAST_BELL'),
            item_ball(*S['pp'], E + 'ItemPPUp', 'FLAG_HIDDEN_ITEM_ROUTE23_MAX_ETHER'),
            item_ball(*S['net'], E + 'ItemMysticWater', 'FLAG_HIDDEN_ITEM_ROUTE24_PECHA_BERRY')]
    signs = [sign(36, 41, E + 'BridgeSign'), sign(5, 7, E + 'CampSign'),
             hidden(*S['h1'], 'ITEM_BIG_PEARL', 'FLAG_HIDDEN_ITEM_ROUTE21_NORTH_PEARL'),
             hidden(*S['h2'], 'ITEM_LUM_BERRY', 'FLAG_HIDDEN_ITEM_ROUTE23_LUM_BERRY'),
             hidden(*S['h3'], 'ITEM_SITRUS_BERRY', 'FLAG_HIDDEN_ITEM_ROUTE23_SITRUS_BERRY')]
    set_party('TRAINER_FISHERMAN_NOLAN', [('Seaking', 51), ('Gyarados', 52)]); set_party('TRAINER_TAMER_COLE', [('Arbok', 51), ('Tauros', 52)])
    script = (npc_block(P, 'BridgeSign', "HERON BRIDGE/Mind the gaps. Don't feed the/dragons.", 'MSGBOX_SIGN')
        + npc_block(P, 'CampSign', "LAKESIDE CAMP/Leave the lake as you found it.", 'MSGBOX_SIGN')
        + npc_block(P, 'Camper', "We camp here every autumn.|At night you can hear dragons/singing under the bridge.")
        + npc_block(P, 'Ranger', 'The long bridge starts at the/north shore. Follow the path!|The old lake trail south of here/is full of fallen rocks. You'+"'"+'d/have to smash your way through.')
        + npc_block(P, 'Hiker', "This cave is DRAKE'S PASS.|On the other side it is always/autumn. The dragons like it so.")
        + trainer_block(P, 'Nolan', 'TRAINER_FISHERMAN_NOLAN', 'Shh! Something huge just pulled/my line under!', 'It got away… and so did you.', 'Little islands out there have/things only a surfer can reach.')
        + trainer_block(P, 'Cole', 'TRAINER_TAMER_COLE', 'These flowers calm my beasts./But not that much!', 'Easy, easy! Sit!', 'Someone strong could push that/boulder east of the meadow.')
        + s_block(P, 'ItemPPUp', 'ITEM_PP_UP') + s_block(P, 'ItemMysticWater', 'ITEM_MYSTIC_WATER')
        + quest(P, 'Girl', 'Bell', 'FLAG_LUMARA_EAST_BELL', 'FLAG_LUMARA_EAST_BELL_DONE', 'ITEM_SOOTHE_BELL',
                "My ALTARIA dropped her little/silver bell!|We were picking berries in the/grove, east along the north/shore, behind a small tree.",
                "The silver bell! ALTARIA will/be so happy!|I have two, so you can have/this one. It makes friends!",
                "Hear that? ALTARIA is ringing/her bell!", "You found a little silver bell/in the grass!"))
    clean(P, objs, 0, signs)
    b, bad = g4data.apply(P, g, biome='', at={E + 'Malik': S['malik'], E + 'Grace': S['grace'], E + 'Koji': S['koji'], E + 'ItemDragonFang': S['fang']},
                 signs={E + 'Sign': (4, 26)}, add_objects=objs + [cut_tree(*S['cut']), smash_rock(*S['smash']), smash_rock(*S['smash2']), boulder(*S['boulder'])],
                 add_warps=[warp(55, 22, 'MAP_DRAKES_PASS', 0)], add_signs=signs, add_script=script,
                 connections=[{'map': 'MAP_LUMARA_CITY', 'offset': 0, 'direction': 'left'}])
    gates(P, b, (0, 29), [('grove behind the Cut tree', S['bell'], [S['cut']]), ('glade behind the boulder', S['pp'], [S['boulder']]),
                          ('old trail (Rock Smash)', S['net'], [S['smash'], S['smash2']]), ('Drake\'s Pass without gates', (55, 23), [S[k] for k in ('cut', 'smash', 'smash2', 'boulder')])])
    show(P)
    return g


# ===================================================================================== Drake's Pass
PASS = '''
..............................
..............................
......oooooo..................
....oooooooooo.......oooo.....
...ooooorooooooo....ooooooo...
...oooo....oooooo..ooooooooo..
...ooo......oooooooooooroooo..
...ooo.......oooooooo..ooooo..
...oooo.......oooooo....ooo...
...oocoo.......oooo.....ooo...
...ooooooo.....oooo.....ooo...
....ooooooo...oooooo....oooo..
.....oooooo...oooooo...ooooo..
.....oooooo...oooooo...ooooo..
......oXoo....ooooo....ooXoo..
..............................
'''.strip('\n').split('\n')


def drakes_pass_data():
    P = 'DrakesPass'
    b, err = cave.build(PASS)
    assert not err, err
    os.makedirs('data/layouts/' + P, exist_ok=True)
    maptool.write_blocks('data/layouts/%s/map.bin' % P, b)
    maptool.write_blocks('data/layouts/%s/border.bin' % P, [[b[0][0]] * 2] * 2)
    shmap.add_layout('LAYOUT_DRAKES_PASS', P + '_Layout', len(b[0]), len(b), P, secondary='gTileset_RockTunnel')
    m = shmap.header('MAP_DRAKES_PASS', P, 'LAYOUT_DRAKES_PASS', 'MUS_RG_MT_MOON', 'MAP_TYPE_UNDERGROUND', mapsec='MAPSEC_ROUTE_8')
    E = P + '_EventScript_'
    m['object_events'] = [obj('OBJ_EVENT_GFX_COOLTRAINER_M', 16, 8, E + 'Scout', 'MOVEMENT_TYPE_LOOK_AROUND'),
                          item_ball(16, 14, E + 'ItemDragonScale', 'FLAG_HIDDEN_ITEM_ROUTE25_ELIXIR')]
    m['warp_events'] = [warp(7, 14, 'MAP_LUMARA_EAST_ROAD', 0), warp(25, 14, 'MAP_DRAKESHIRE', 4)]
    m['coord_events'], m['bg_events'] = [], [hidden(5, 4, 'ITEM_HARD_STONE', 'FLAG_HIDDEN_ITEM_ROUTE25_ETHER')]
    shmap.save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n'
        + npc_block(P, 'Scout', "I watch this pass for the clan.|HELIX trucks can't fit through/here. That's why we like it.|The gold leaves start right at/the east exit.")
        + s_block(P, 'ItemDragonScale', 'ITEM_DRAGON_SCALE'))
    shmap.add_to_group(P); shmap.add_script_include(P, 'LumaraEastRoad')
    set_encounters('MAP_DRAKES_PASS', 'sDrakesPass', land_mons={'encounter_rate': 7, 'mons': mons(
        [('NOIBAT', 48, 50), ('GRAVELER', 48, 50), ('AXEW', 48, 50), ('BOLDORE', 48, 50), ('GABITE', 49, 51), ('GOLBAT', 49, 51), ('DEINO', 49, 51), ('SHELGON', 50, 52),
         ('GOLBAT', 50, 52), ('FRAXURE', 50, 52), ('NOIVERN', 52, 53), ('DRUDDIGON', 51, 53)])})
    a = np.array(b); g4data.check(P, a, m)
    if len(sys.argv) > 1: maptool.render(maptool.layouts()[cave.SRC], b).save('%s/%s.png' % (sys.argv[1], P))


# ===================================================================================== Drakeshire
def pave(g, cells):
    """Stone paving (Indigo Plateau set) with its rounded edge."""
    cells = set(cells)
    for x, y in cells:
        u, d, l, r = ((x + i, y + j) in cells for i, j in ((0, -1), (0, 1), (-1, 0), (1, 0)))
        g.block(x, y, [[(0x28a if u and d else 0x282 if d else 0x292) + (-1 if not l else 1 if not r else 0)]])


def castle_wall(g, x0, x1, y, statues=()):
    """Stone rampart, 6 rows: pillars every 3 columns from x0 to x1; statues = pillar columns with a dragon statue."""
    assert (x1 - x0) % 3 == 0
    for x in range(x0, x1 + 1):
        k = (x - x0) % 3
        if k == 0: col = [0x284, 0x28c, 0x28c, 0x294] + ([0x297, 0x29f] if x in statues else [0x29c, 0x287])
        else: col = [[0x285, 0x28d, 0x28d, 0x298, 0x2a0], [0x286, 0x28e, 0x28e, 0x299, 0x2a1]][k - 1]
        g.block(x, y, [[t] for t in col]); g.solid.add((x, y))


def wall_gate(g, x, y):
    """Arch between two pillars at x - 1 and x + 3."""
    g.block(x - 1, y, [[0x2a8, 0x2a9, 0x2aa, 0x2ab, 0x2ac], [0x2b0, 0x2b1, 0x2b2, 0x2b3, 0x2b4], [0x2b8, 0x2b9, 0x2ba, 0x2bb, 0x2bc]])


def statue(g, x, y, left=True):
    g.block(x, y, [[0x2b6], [0x29f if left else 0x2ef]])


def clan_hall(g, x, y, w):
    """The great hall: w (odd) wide, 6 tall; returns the door cell."""
    mid = w // 2
    rows = [[a] + [b] * (w - 2) + [c] for a, b, c in ((0x2f0, 0x2f1, 0x2f2), (0x2f8, 0x2f9, 0x2fa), (0x300, 0x301, 0x302), (0x308, 0x309, 0x30a), (0x310, 0x311, 0x312), (0x318, 0x319, 0x31a))]
    for j, r in enumerate(([0x30b, 0x30c, 0x30d], [0x313, 0x314, 0x315], [0x31b, 0x1e9, 0x31d])): rows[3 + j][mid - 1:mid + 2] = r
    g.block(x, y, rows)
    return x + mid, y + 5


def clan_house(g, x, y, w=5):
    mid = w // 2
    rows = [[a] + [b] * (w - 2) + [c] for a, b, c in ((0x2f0, 0x2f1, 0x2f2), (0x300, 0x301, 0x302), (0x308, 0x309, 0x30a), (0x310, 0x311, 0x312), (0x318, 0x319, 0x31a))]
    for j, r in enumerate(([0x30b, 0x30c, 0x30d], [0x313, 0x314, 0x315], [0x31b, 0x1e9, 0x31d])): rows[2 + j][mid - 1:mid + 2] = r
    g.block(x, y, rows)
    return x + mid, y + 4


def center(g, x, y):
    g.block(x, y, [list(range(a, a + 5)) for a in (0x199, 0x1a1, 0x1a9, 0x1b1, 0x1b9)]); return x + 2, y + 4


def mart(g, x, y):
    g.block(x, y, [list(range(a, a + 4)) for a in (0x161, 0x169, 0x171, 0x179)]); return x + 2, y + 3


def crystal(g, x, y):
    g.block(x, y, [[None, 0x264, 0x265, 0x266, None], [0x26b, 0x26c, 0x26d, 0x26e, 0x26f], [None, 0x274, 0x275, 0x267, None], [None, 0x27c, 0x27d, 0x27e, None]], 1)


def poplar(g, x, y):
    g.block(x, y, [[0x13], [0x1b], [0x23]])


DS = dict(keeper=(51, 40), clan=(33, 17), kid=(26, 40), smith=(17, 47), elder=(25, 18), scout=(12, 38), charm=(9, 13), ether=(49, 46), star=(48, 12), h1=(47, 40), h2=(10, 52), h3=(38, 19),
          cut=(17, 14), boulder=(45, 14), gate=(31, 55))
def drakeshire():
    W, H = 60, 58; S = DS
    g = Map(W, H, 10, seed=8); g.name = 'Drakeshire'
    box = lambda x0, y0, x1, y1: [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    # ---- the mountains: north, west (with the cave) and a massif in the north-east
    north = lambda x, k: (27 if x <= 46 else 24 if x > 51 else 25) - 4 * (k - 1) if x >= 44 + 3 * (k - 1) else (9 if x < 12 else 6 if 22 <= x <= 36 else 8) - 4 * (k - 1)
    def west(y, k):                                                 # the second step keeps well back, in long straight runs
        w = lambda q: 4 if q < 17 else 9 if q < 20 else 14 if q < 28 else 13 if q < 36 else 3 if q < 45 else 5
        return w(y) if k == 1 else 1 if y < 25 or y > 32 else 6
    for k in (1, 2):
        for y in range(H):
            for x in range(W):
                if y <= north(x, k) or x <= west(y, k): g.lv[y, x] = k
    for x, y in box(47, 12, 51, 16) + box(43, 14, 46, 14): g.lv[y, x] = 0          # pocket behind the boulder
    g.cave(9, 35)
    # ---- sanctuary lake
    g.blob(50, 39.5, 8.4, 11.2, 'w', 12, .08, 'g'); g.blob(50.5, 38, 5, 4.4, 'g', 3, .05); g.art(47, 45, ['.ggg.', 'gggg.', '.gggg'])
    g.smooth('w'); g.cells([(48, 45), (49, 45), (50, 45), (51, 45), (51, 46), (47, 46), (47, 47), (48, 47)], 'g')
    # ---- the great hall, its avenue, the rampart
    gym = clan_hall(g, 24, 7, 11)
    castle_wall(g, 15, 27, 22, (27, 21)); castle_wall(g, 31, 43, 22, (31, 37))
    stones = [(27, 14), (31, 14), (27, 16), (31, 16)]
    pave(g, box(26, 13, 32, 17) + box(28, 13, 30, 21) + box(28, 25, 30, 45) + box(20, 36, 37, 39) + box(24, 36, 34, 43))
    wall_gate(g, 28, 22)
    for x, y in stones: g.block(x, y, [[0x2c6]])
    for y in (19, 29, 33): statue(g, 26, y); statue(g, 32, y, False)
    # ---- houses
    pc = center(g, 20, 31); ma = mart(g, 34, 32); ho = clan_house(g, 12, 41, 7)
    # ---- roads
    pre = lambda pts, wd=2: g.road(pts, 'p', wd, 'g')
    pre([(8, 36), (9, 38), (19, 38)], 3); pre([(15, 46), (20, 46), (21, 41), (21, 39)]); pre([(38, 37), (40, 34), (42, 30), (46, 28)]); pre([(28, 46), (28, 48), (27, 48), (27, 50), (25, 50), (25, 51), (22, 51), (22, 52), (17, 52), (17, 51), (13, 51)])
    g.rect(30, 46, 32, 57, 'p')                                      # south road to Dusk Road (gym 8), 3 wide at the map edge
    g.smooth('p', 'g')
    # ---- plank bridge to the shrine
    for x in (46,):
        ys = [y for y in range(26, 40) if g.g[y][x] == 'w' or g.g[y][x + 1] == 'w']
        for y in range(min(ys) - 1, max(y for y in ys if y - min(ys) < 9 and all(q in ys for q in range(min(ys), y))) + 2): g.block(x, y, [[0x1c5, 0x1c7]], 0)
    crystal(g, 49, 35)
    poplar(g, 47, 37); poplar(g, 54, 37)
    # ---- terrace edges, lawns, tall grass
    g.rect(24, 45, 27, 45, 'R'); g.rect(31, 45, 36, 45, 'R'); g.rect(8, 44, 11, 44, 'R')
    for a in [(9, 13, 2.4, 1.8), (13, 53, 3, 1.4), (36, 49, 3.4, 1.8), (21, 48.5, 2.2, 1.3), (40, 17, 2, 1.8)]: g.blob(*a, 't', int(a[0]), .13, 'g')
    g.smooth('tl', 'g'); ragged(g, 6, people('Drakeshire')); g.dry_banks()
    for v in S.values(): g.reserve(*[(v[0] + i, v[1] + j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])
    for x, y in (gym, pc, ma, ho): g.reserve(*[(x + i, y + j) for i in (-1, 0, 1) for j in (1, 2)])
    # ---- hedges, poplars, fences, signs
    for x in (19, 40): poplar(g, x, 9)
    poplar(g, 22, 10); poplar(g, 36, 9)
    pave(g, box(30, 53, 32, 57))
    for x in (30, 32): g.block(x, 55, [[0x2c6]])
    for y in (55, 56, 57): g.block(33, y, [[0x32]])                   # bushes close the gap to the trees
    # gate posts, the guard stands between them until badge 7
    g.block(33, 13, [[0x4c]]); g.block(18, 36, [[0x5c], [0x64]]); g.block(49, 27, [[0x4b]]); g.reserve((48, 27), (49, 28), (50, 27), (49, 26))
    g.block(12, 47, [[0x66] * 3]); g.block(19, 41, [[0x32]]); g.block(38, 35, [[0x32]]); g.block(19, 35, [[0x32]])
    for x, y in [(38, 40), (38, 43)]: g.block(x, y, [[0x387]])
    g.barrier(17, 14, 0, 0x32)
    for x in (25, 31): g.block(x, 42, [[0x1c5, 0x1c6, 0x1c7]])          # benches on the plaza
    for x, y in ((21, 38), (36, 38), (24, 40), (34, 40)): g.block(x, y, [[0x2c6]])
    g.forest(lambda x, y: any(abs(x - a) < 2.1 and abs(y - b) < 1.6 for a, b in [(35, 49), (25, 53), (17, 56), (11, 48), (38, 53)]))
    lawn(g, 21, 18.4, 3, 2, 2)
    for x, y in ((37, 12), (38, 12), (38, 13), (39, 13), (37, 14)): g.block(x, y, [[FLOWER]])
    # ---- golden woods
    lines = [(near([(9, 37), (20, 39)]), 3), (near([(15, 46), (19, 46), (23, 42)]), 2.6), (near([(38, 38), (42, 31), (47, 28)]), 2.4), (near([(29, 46), (26, 50), (20, 52), (11, 51)]), 2.5), (near([(17, 14), (9, 13)]), 2.4), (near([(31, 47), (31, 58)]), 2.2)]
    rooms = [(29, 15, 10, 7), (37, 14, 6, 6), (29, 38, 11, 8), (36, 48, 4.6, 3), (14, 51, 5, 3.4), (30, 52, 5, 2.8), (9, 13.5, 4, 3.2), (15, 43, 4, 4), (19, 17, 4, 4), (45, 28, 3, 2)]
    lake = lambda x, y: ((x - 50) / 9.4) ** 2 + ((y - 39.5) / 12) ** 2 < 1
    def clear(x, y): return any(f(x, y) < r for f, r in lines) or any(((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1 for a, b, c, d in rooms)
    g.forest(lambda x, y: not clear(x, y) and not lake(x, y))
    g.scatter([0x3a, 0x3a, 0x39, 0x32, 0x387], 34, 8, 'g', gap=4, where=clear)
    return g, pc, ma, gym, ho, clear


def drakeshire_data():
    P = 'Drakeshire'; S = DS; E = P + '_EventScript_'
    g, pc, ma, gym, ho, clear = drakeshire()
    add_flag('FLAG_DRAKESHIRE_CHARM', 'FLAG_UNUSED_0x4EA'); add_flag('FLAG_DRAKESHIRE_CHARM_DONE', 'FLAG_UNUSED_0x4EB')
    objs = [obj('OBJ_EVENT_GFX_OLD_MAN_1', *S['smith'], E + 'Smith', 'MOVEMENT_TYPE_FACE_DOWN'),
            obj('OBJ_EVENT_GFX_BLACK_BELT_FRLG', *S['elder'], E + 'Sparrer', 'MOVEMENT_TYPE_FACE_RIGHT'),
            obj('OBJ_EVENT_GFX_COOLTRAINER_M', *S['scout'], E + 'Traveler', 'MOVEMENT_TYPE_LOOK_AROUND'),
            dict(obj('OBJ_EVENT_GFX_BLACK_BELT_FRLG', *S['gate'], E + 'GateGuard', 'MOVEMENT_TYPE_FACE_UP'), flag='FLAG_TEMP_11'),
            item_ball(*S['charm'], E + 'Charm', 'FLAG_DRAKESHIRE_CHARM'),
            item_ball(*S['ether'], E + 'ItemDracoPlate', 'FLAG_HIDDEN_ITEM_ROUTE23_MAX_ELIXIR'),
            item_ball(*S['star'], E + 'ItemRareCandy', 'FLAG_HIDDEN_ITEM_ROUTE23_ULTRA_BALL')]
    signs = [sign(49, 27, E + 'LakeSign'),
             hidden(*S['h1'], 'ITEM_COMET_SHARD', 'FLAG_HIDDEN_ITEM_ROUTE23_ASPEAR_BERRY'),
             hidden(*S['h2'], 'ITEM_BIG_MUSHROOM', 'FLAG_HIDDEN_ITEM_ROUTE25_BLUK_BERRY'),
             hidden(*S['h3'], 'ITEM_LEPPA_BERRY', 'FLAG_HIDDEN_ITEM_ROUTE23_LEPPA_BERRY')]
    script = (npc_block(P, 'LakeSign', "SANCTUARY LAKE/No nets, no hooks, no HELIX.", 'MSGBOX_SIGN')
        + npc_block(P, 'Sparrer', "The great hall is five hundred/years old, like our clan.|Every statue on this avenue is/a dragon that kept us safe.")
        + npc_block(P, 'Traveler', "Red leaves, gold leaves… it is/never summer in DRAKESHIRE.|They say dragon breath keeps/the valley warm and dry.")
        + npc_block(P, 'GateGuard', "This is the south gate. The road/behind it is dangerous now.|Only those who carry VENESSA's/badge may pass.")
        + '''Drakeshire_OnTransition:
	call_if_set FLAG_BADGE07_GET, Drakeshire_EventScript_OpenGate
	end

Drakeshire_EventScript_OpenGate:
	setflag FLAG_TEMP_11 @ the guard at the south gate goes home
	return

'''
        + s_block(P, 'ItemDracoPlate', 'ITEM_DRACO_PLATE') + s_block(P, 'ItemRareCandy', 'ITEM_RARE_CANDY')
        + quest(P, 'Smith', 'Charm', 'FLAG_DRAKESHIRE_CHARM', 'FLAG_DRAKESHIRE_CHARM_DONE', 'ITEM_LEFTOVERS',
                "I carve charms for the clan.|A gust blew my best SCALE CHARM/over the hedge in the hall's/west garden.|I'm too old to cut my way in.",
                "My SCALE CHARM! Not a scratch!|You have a good heart. Here,/share this with your team.",
                "Wear your scars like scales,/young one.", "You found a charm carved from/a dragon scale!"))
    set_encounters('MAP_DRAKESHIRE', 'sDrakeshire', land_mons={'encounter_rate': 14, 'mons': mons(
        [('SWABLU', 48, 50), ('BAGON', 48, 50), ('HAKAMO_O', 49, 51), ('AXEW', 48, 50), ('GOOMY', 49, 51), ('FLAPPLE', 50, 52), ('ALTARIA', 50, 52), ('SHELGON', 50, 52),
         ('FRAXURE', 51, 53), ('SLIGGOO', 51, 53), ('DRUDDIGON', 52, 54), ('ZWEILOUS', 52, 54)])},
        water_mons={'encounter_rate': 4, 'mons': mons([('DRATINI', 45, 50), ('HORSEA', 45, 50), ('DRAGONAIR', 48, 53), ('SEADRA', 48, 53), ('KINGDRA', 52, 55)])})
    clean(P, objs, 4, signs)
    b, bad = g4data.apply(P, g, biome='Autumn', at={E + 'Keeper': S['keeper'], E + 'ClanMember': S['clan'], E + 'Kid': S['kid']}, warps=[pc, ma, gym, ho],
                 signs={E + 'GymSign': (33, 13), E + 'TownSign': (18, 37)}, add_objects=objs + [cut_tree(*S['cut']), boulder(*S['boulder'])],
                 add_warps=[warp(9, 35, 'MAP_DRAKES_PASS', 1)], add_signs=signs, add_script=script,
                 connections=[{'map': 'MAP_DUSK_ROAD', 'offset': 10, 'direction': 'down'}])
    f = 'data/maps/Drakeshire/scripts.inc'; t = open(f, encoding='utf-8').read(); h = 'Drakeshire_MapScripts::\n'; l = '\tmap_script MAP_SCRIPT_ON_TRANSITION, Drakeshire_OnTransition\n'
    if l not in t: assert h in t; open(f, 'w', encoding='utf-8').write(t.replace(h, h + l, 1))
    shmap.set_heal('HEAL_LOCATION_FUCHSIA_CITY', 'MAP_DRAKESHIRE', pc[0], pc[1] + 1, 'MAP_DRAKESHIRE_POKEMON_CENTER_1F')
    gates(P, b, (9, 36), [('garden behind the Cut tree', S['charm'], [S['cut']]), ('pocket behind the boulder', S['star'], [S['boulder']])])
    show(P)


if __name__ == '__main__':
    east_road_data()
    drakes_pass_data()
    drakeshire_data()
    magmaw_data()
