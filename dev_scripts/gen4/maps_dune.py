#!/usr/bin/env python3
"""Island 4, Dune Scar: DuneScar (oasis harbor town), DuneScarDesert, and the new cave SunkenCistern.
Town and desert are carved from ONE rock mass, so the cliffs line up across the town/desert border.
Run from the repo root; safe to run again.  Needs: (set 8 FuchsiaCity, 'Desert')."""
import json, math, os, random, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import shmap, refs, gen4map, g4data, maptool, cave
from shmap import obj, trainer, warp, sign, npc_block, trainer_block, set_party, add_flag, s_
from g4data import hidden, cut_tree, smash_rock, boulder, item_ball

TW, TH, DW, DH = 56, 56, 66, 60                    # town and desert size
W, H = TW + DW, DH
SET = 8

# ------------------------------------------------------------------ the rock mass (world coordinates)
open_ = np.zeros((H, W), bool)                      # not rock
sea = np.zeros((H, W), bool)
walk = np.zeros((H, W), bool)                       # rock tops you can walk on


def rows(a, y0, spans, dx=0):
    """One (x0, x1) per row going down from y0; None skips a row; several spans: list of tuples."""
    for j, s in enumerate(spans):
        for p in ([] if s is None else [s] if isinstance(s, tuple) else s):
            a[y0 + j, dx + p[0]:dx + p[1] + 1] = True


def box(a, x0, y0, x1, y1, v=True, dx=0):
    a[y0:y1 + 1, dx + x0:dx + x1 + 1] = v


# --- town: open ground under the northern cliffs
box(open_, 7, 14, 13, 33)
box(open_, 14, 11, 27, 40)
box(open_, 28, 9, 32, 40)
box(open_, 33, 12, 41, 40)
box(open_, 42, 15, 47, 40)
box(open_, 44, 21, 55, 26)
box(open_, 9, 34, 13, 47)
box(open_, 5, 27, 8, 33)
box(open_, 14, 41, 44, 47)
for a, b, c, d in ((46, 27, 55, 47), (45, 30, 45, 47)):
    box(open_, a, b, c, d, False)
box(sea, 0, 47, TW - 1, DH - 1)
box(sea, 28, 41, 30, 47)                            # inlet between beach and quay
# --- desert
D = TW
rows(open_, 15, [(12, 18), (10, 20), (10, 21), (9, 22), (8, 22), (7, 23), (0, 24), (0, 25), (0, 33), (0, 34), (0, 34), (0, 34),
                 (6, 34), (6, 34), (7, 24), (7, 24), (7, 21), (8, 21), (8, 14), (8, 14), (8, 14), (8, 12), (8, 12), (7, 12),
                 (7, 12), (8, 12), (8, 13), (8, 13), (8, 13), (8, 13), (8, 15), (8, 15)], D)      # first basin + west canyon 15..46
box(open_, 14, 11, 15, 14, dx=D)                                                                  # nook behind the cracked rocks
rows(open_, 47, [(8, 48), (8, 48), (8, 48), (8, 46), (8, 46), (8, 46), (8, 46), (8, 46)], D)           # coast shelf 47..54
rows(open_, 17, [(35, 49), (35, 49), (35, 49), (35, 49), (33, 49), (33, 49), (30, 49), (30, 49), (30, 48), (30, 48), (30, 47), (30, 47),
                 (36, 47), (36, 48), (36, 48), (36, 49), (37, 49), (37, 49), (38, 49), (38, 49), (40, 52), (40, 52), (40, 55),
                 (39, 55), (39, 57), (37, 57), (37, 57), (36, 57), (36, 57), (36, 57), (37, 57), (37, 56), (38, 56)], D)
rows(open_, 9, [[(38, 41), (44, 50), (53, 55)], [(37, 41), (44, 50), (53, 56)], [(36, 41), (44, 50), (53, 57)],
                (36, 57), (36, 57), (36, 57), (36, 56), (36, 53)], D)                               # forecourt of the ruins 9..16
rows(open_, 20, [(55, 58), (54, 58), (50, 58), (54, 58), (54, 58), (55, 58), (55, 58), (55, 57)], D)     # east nook 20..27
rows(sea, 47, [(0, 7), (0, 7), (0, 7), (0, 7), (0, 7), (0, 7), (0, 10), (0, 18), (0, 65), (0, 65), (0, 65), (0, 65), (0, 65)], D)
open_[sea] = True


def tidy():                                         # rock needs 2 x 2 at least, gaps too
    r = ~open_
    keep = np.zeros_like(r)
    for y in range(H - 1):
        for x in range(W - 1):
            if r[y:y + 2, x:x + 2].all(): keep[y:y + 2, x:x + 2] = True
    keep[:, -1] |= r[:, -1]
    open_[r & ~keep] = True


# --- walkable rock tops
box(open_, 3, 18, 10, 26, False); box(walk, 3, 18, 10, 26)                            # town lookout, west
box(open_, 25, 7, 32, 22, False, dx=D); box(walk, 25, 7, 34, 22, dx=D)              # north mesa
box(walk, 13, 29, 40, 46, dx=D)                                                       # south mesa
tidy()
walk &= ~open_


def levels():
    """Upper rock steps in big calm blocks: a 5 x 5 block rises when all rock around it (3 cells) is one step lower already."""
    lv = (~open_).astype(int)
    prev, Q = ~open_, 5
    for k in (2, 3):
        base = prev & ~walk
        cur = np.zeros_like(prev)
        for y in range(0, H, Q):
            for x in range(0, W, Q):
                m = 2 * k - 2
                around = base[max(0, y - m):y + Q + m, max(0, x - m):x + Q + m]
                if around.all(): cur[y:y + Q, x:x + Q] = True
        lv[cur] = k
        prev = cur
    return lv


LV = levels()


def raise_(x0, y0, x1, y1, k):                      # extra blocks by hand (world coordinates)
    LV[y0:y1 + 1, x0:x1 + 1] = k


raise_(3, 18, 6, 20, 2); raise_(12, 7, 28, 10, 1); raise_(33, 8, 41, 11, 1)   # quiet rock behind the gym and the Center
raise_(D + 13, 29, D + 40, 46, 0)
LV[29:47, D + 13:D + 41][~open_[29:47, D + 13:D + 41]] = 1
raise_(D + 18, 32, D + 28, 38, 2)                    # south mesa: upper steps
raise_(D + 20, 33, D + 24, 35, 3)
raise_(D + 31, 34, D + 35, 38, 2); raise_(D + 16, 41, D + 19, 43, 2); raise_(D + 30, 42, D + 33, 43, 2)
raise_(D + 25, 7, D + 34, 19, 1)                     # north mesa
raise_(D + 27, 12, D + 30, 14, 2)
raise_(D + 23, 3, D + 34, 6, 2)                      # the wall with the cave above the mesa
raise_(D + 37, 0, D + 57, 8, 1)                      # the great stepped face of the Aegis Ruins
for k, (a, b, c) in enumerate(((39, 55, 6), (41, 53, 5), (43, 51, 4), (45, 49, 2)), 2):
    raise_(D + a, 0, D + b, c, k)


class Map(gen4map.GMap):
    def __init__(self, w, h, dx, seed=1):
        super().__init__(w, h, SET, seed)
        self.lv = LV[:h, dx:dx + w].copy()
        self.walk = walk[:h, dx:dx + w]
        for y, x in zip(*np.nonzero(sea[:h, dx:dx + w])):
            self.g[y][x] = 'W'

    def _cliff(self, x, y):                         # corners of upper steps stand on rock, not on sand
        t = super()._cliff(x, y)
        d = {0xe8: (0xeb, -1, -1), 0xea: (0xec, 1, -1), 0xf8: (0xf3, -1, 1), 0xfa: (0xf4, 1, 1)}
        if t in d:
            at = lambda i, j: self.lv[min(max(j, 0), self.h - 1)][min(max(i, 0), self.w - 1)]
            if at(x + d[t][1], y) or at(x, y + d[t][2]): return d[t][0]
        return t

    def finish(self):
        for y in range(1, self.h):                  # dune sand starts with a soft edge under the ground above it
            for x in range(self.w):
                if self.lv[y][x] or (x, y) in self.fix: continue
                a, c = self.g[y - 1][x], self.g[y][x]
                lf, rt = (self.g[y][min(max(x + i, 0), self.w - 1)] for i in (-1, 1))
                if c == 'W':                        # sea right under or beside a cliff: no bank
                    near = [(x + i, y + j) for i, j in ((0, -1), (-1, 0), (1, 0), (0, 1)) if 0 <= x + i < self.w and 0 <= y + j < self.h]
                    if any(self.lv[j][i] for i, j in near) and all(self.lv[j][i] or self.g[j][i] == 'W' for i, j in near):
                        self.put(x, y, 0x11d9)
                elif self.lv[y - 1][x]: continue
                elif c == 'w' and 'w' != a: self.put(x, y, 0x1122 if lf != 'w' else 0x1124 if rt != 'w' else 0x1123)
                elif c == 'w' and lf != 'w': self.put(x, y, 0x1139 if self.g[y - 1][x - 1] == 'w' else 0x1195)
                elif c == 'w' and rt != 'w': self.put(x, y, 0x1138 if self.g[y - 1][x + 1] == 'w' else 0x1197)
                elif c == 'w' and self.g[y - 1][x - 1] != 'w': self.put(x, y, 0x1141)
                elif c == 'w' and self.g[y - 1][x + 1] != 'w': self.put(x, y, 0x1140)
                elif c == 's' and a in 'gt':
                    self.put(x, y, 0x316f if rt == 'W' else 0x316d if lf == 'W' else 0x317f)
                elif c == 'g' and a == 'w':         # south bank of a pond
                    l2, r2 = self.g[y - 1][x - 1], self.g[y - 1][x + 1]
                    self.put(x, y, 0x3132 if l2 != 'w' else 0x3134 if r2 != 'w' else 0x3133)
        for y in range(self.h):
            for x in range(self.w):
                k = self.lv[y][x]
                if k and (x, y) not in self.fix and self.walk[y][x]:
                    t = self._cliff(x, y)
                    if t == 0x71 or (k == 1 and t in (0xe9, 0x107, 0x10f)):
                        self.put(x, y, 0x4000 | {0x71: 0xf1}.get(t, t))

    def build(self, **kw):                          # small props count as the ground they stand on
        gr = dict.fromkeys([0x2f4, 0x39, 0xfb, 0x13, 0x1b, 0x23, 0x28e, 0x29c, 0x43, 0x4b, 0x5c, 0x64, 0x78f, 0x40, 0x46,
                            *range(0x310, 0x315), 0x318, 0x319, 0x31a, 0x30b, 0x306, 0x30c, 0x30e], 'g')
        gr.update({0x2a0: 'l', 0x291: 'l', 0x2a1: 'l'})
        gr.update({0x83: 's', 0x110: 'W', 0x111: 'W', 0x118: 'W', 0x119: 'W', 0x1cd: 'W', 0x1ce: 'W', 0x1d5: 'W', 0x1d6: 'W'})
        old = {k: gen4map.CL.get(k) for k in gr}
        gen4map.CL.update(gr)
        r = super().build(**kw)
        for k, v in old.items():
            if v is None: del gen4map.CL[k]
            else: gen4map.CL[k] = v
        self.dress(r[0], 'DuneScar' if self.w == TW else 'DuneScarDesert')
        return r

    def lawn(self, cx, cy, rx, ry, seed=0):
        """Pale sand with a soft round outline (never thinner than 2 cells, so every edge tile exists)."""
        n = random.Random(seed); a, c = n.uniform(0, 6.3), n.uniform(0, 6.3)
        def inside(x, y):
            if not (0 < x < self.w - 1 and 0 < y < self.h - 1) or any(self.g[y + j][x + i] not in 'gl' or (x + i, y + j) in self.fix or self.lv[y + j][x + i] for i in (-1, 0, 1) for j in (-1, 0, 1)): return False
            t = math.atan2((y - cy) / ry, (x - cx) / rx)
            return math.hypot((x - cx) / rx, (y - cy) / ry) < 1 + .14 * math.sin(2 * t + a) + .10 * math.sin(3 * t + c)
        want = {(x, y) for y in range(self.h) for x in range(self.w) if inside(x, y)}
        for _ in range(8):
            keep = {q for q in want if any(all((q[0] + i + u, q[1] + j + v) in want for u in (0, 1) for v in (0, 1)) for i in (-1, 0) for j in (-1, 0))}
            for x, y in list(keep):
                for i in (-1, 1):
                    if (x + i, y + 1) in keep and (x + i, y) not in keep and (x, y + 1) not in keep: keep.discard((x + i, y + 1))
            if keep == want: break
            want = keep
        self.cells(want, 'l')

    def dress(self, b, name):
        """Exact edges for the pale sand, and something small in every stretch of ground that is still empty."""
        for y in range(self.h):
            for x in range(self.w):
                if self.g[y][x] != 'l' or (x, y) in self.fix or self.lv[y][x]: continue
                e = lambda i, j: self.g[min(max(y + j, 0), self.h - 1)][min(max(x + i, 0), self.w - 1)] != 'l'
                u, d, l, q = e(0, -1), e(0, 1), e(-1, 0), e(1, 0)
                t = (0xbb if l else 0xbd if q else 0xbc) if u else (0xcb if l else 0xcd if q else 0xcc) if d else 0xc3 if l else 0xc5 if q else \
                    next((t for i, j, t in ((-1, -1, 0xb2), (1, -1, 0xc2), (-1, 1, 0xba), (1, 1, 0xca)) if e(i, j)), 0xc4)
                b[y, x] = refs.full(t, self.sec)
        m = json.load(open('data/maps/%s/map.json' % name))
        busy = {(o['x'], o['y']) for c in ('object_events', 'warp_events', 'bg_events', 'coord_events') for o in m[c]}
        F = 0x303a
        kinds = [[(0, 0, F), (1, 0, F), (0, 1, F), (-1, 1, F)], [(0, 0, BUSH), (1, 1, F)], [(0, 0, ROCK)], [(0, 0, F), (1, 1, F), (0, 1, F)],
                 [(0, -1, 0x3013), (0, 0, 0x301b), (0, 1, 0x423)], [(0, 0, BUSH), (1, 0, BUSH)], [(0, 0, ROCK), (1, 1, ROCK), (-1, 1, F)]]
        r = random.Random(self.w)
        plain = np.isin(b & 0x3ff, (0, 1, 8, 0xa, 0xb, 0x2a)) & ((b >> 10 & 3) == 0)
        spots = [(x, y) for y in range(2, self.h - 2) for x in range(2, self.w - 2)]
        r.shuffle(spots); n = 0
        for x, y in spots:
            if not plain[y - 2:y + 3, x - 2:x + 3].all(): continue
            kind = kinds[n % len(kinds)]
            if any(max(abs(x - p), abs(y - q)) < 3 or (max(abs(x - p), abs(y - q)) < 8 and min(abs(x - p), abs(y - q)) < 2 and any(v != F for _, _, v in kind)) for p, q in busy): continue
            for i, j, v in kind: b[y + j, x + i] = v; plain[y + j, x + i] = False
            n += 1
        for x, y in spots:                          # narrower strips: a few desert flowers
            if plain[y - 1:y + 3, x - 1:x + 3].all() and not any(max(abs(x - p), abs(y - q)) < 3 for p, q in busy):
                for i, j in ((0, 0), (1, 1)) if n % 2 else ((0, 1), (1, 0), (1, 1)): b[y + j, x + i] = F; plain[y + j, x + i] = False
                n += 1

    def stairs(self, x, y, n=4):                    # y = the face row
        for i in range(n):
            self.put(x + i, y, 0x7b5 if i == 0 else 0x7b7 if i == n - 1 else 0x3b6)
        self.put(x, y - 1, 0x43ad); self.put(x + n - 1, y - 1, 0x43af)

    def cave(self, x, y, foot=True):                # (x, y) = the black mouth; foot=False: on top of a mesa
        for j, r in enumerate(((0x4ed, 0x4ee, 0x4ef), (0x4f5, 0x30f6, 0x4f7), (0x30fd, 0x30fe, 0x30ff))[:3 if foot else 2]):
            for i, t in enumerate(r):
                self.put(x - 1 + i, y - 1 + j, t)
        if not foot: self.fix[(x, y)] = 0x00f6      # height 0: can be entered from the mesa

    def acacia(self, x, y):                         # 3 wide, 4 tall, top-left
        self.stamp('SAFARI_ZONE_NORTH_FRLG', 19, 7, 21, 10, x, y, ground=True)

    def cypress(self, x, y, n=1):                   # slim tree, 1 wide, 3 tall
        self.put(x, y, 0x3013); self.put(x, y + 1, 0x301b); self.put(x, y + 2, 0x423)

    def hoodoo(self, x, y, w=2, h=2):
        for j in range(h):
            for i in range(w):
                t = (0xe8, 0xe9, 0xea) if j == 0 else (0xf8, 0xf9, 0xfa) if j == h - 1 else (0xf0, 0x71, 0xf2)
                self.put(x + i, y + j, 0x400 | t[0 if i == 0 else 2 if i == w - 1 else 1])

    def fence(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.put(x, y, 0x74e if x == x0 else 0x74f if x == x1 else 0x740)

    def dots(self, t, *pts):
        for x, y in pts:
            self.put(x, y, t)

    def shape(self, y0, spans, c):
        for j, s in enumerate(spans):
            for p in ([] if s is None else [s] if isinstance(s, tuple) else s):
                self.rect(p[0], y0 + j, p[1], y0 + j, c)

    def searock(self, *pts):
        for x, y in pts:
            for i, j, t in ((0, 0, 0x510), (1, 0, 0x511), (0, 1, 0x518), (1, 1, 0x519)):
                self.put(x + i, y + j, t)

    def pebble(self, *pts):
        for x, y in pts:
            for i, j, t in ((0, 0, 0x5cd), (1, 0, 0x5ce), (0, 1, 0x5d5), (1, 1, 0x5d6)):
                self.put(x + i, y + j, t)

    def hut(self, x, y, door=False):                # little thatched shop, 5 x 4, top-left; no warp
        self.stamp('SAFARI_ZONE_NORTH_FRLG', 42, 5, 46, 8, x, y, ground=True)
        if not door:
            self.put(x + 1, y + 2, 0x6c5); self.put(x + 1, y + 3, 0x6c7)
        self.put(x + 2, y + 3, 0x6cd); self.put(x + 3, y + 3, 0x6c7 if not door else 0x6cd)


    def wall(self, x0, x1, y):                      # grey stone wall between two posts
        for x in range(x0, x1 + 1):
            self.put(x, y, 0x69c if x in (x0, x1) else 0x68e)

    def ruin(self, x, y, w, h, gaps=()):            # old walled hall, open to the sky
        for j in range(h):
            for i in range(w):
                e = 0 if i == 0 else 2 if i == w - 1 else 1
                t = ((0x32a0, 0x3291, 0x32a1) if j == 0 else (0x693, 0x694, 0x695) if j == 1 else
                     (0x69c, 0x68e, 0x69c) if j == h - 1 else (0x69b, None, 0x69b))[e]
                if t and i not in (gaps if j == h - 1 else ()): self.put(x + i, y + j, t)


BUSH, ROCK, TABLET = 0x6f4, 0x439, 0x4fb
FU = 'FUCHSIA_CITY'


def look(name, m, b, starts, surf=False):
    """Walk the map the way the game does (heights count); returns reachable cells."""
    h, w = b.shape
    col, el = (b >> 10) & 3, b >> 12
    ppl = {(o['x'], o['y']) for o in m['object_events'] if not o['script'].startswith('EventScript_')}
    seen, todo = set(starts), list(starts)
    while todo:
        x, y = todo.pop()
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + i, y + j)
            if not (0 <= p[0] < w and 0 <= p[1] < h) or p in ppl: continue
            t = b[p[1], p[0]] & 0x3ff
            if j == 1 and t in g4data.LEDGE and p[1] + 1 < h and not col[p[1] + 1, p[0]]:
                p = (x, y + 2)
            a, c = el[y, x], el[p[1], p[0]]
            wet = surf and {int(a), int(c)} == {1, 3}
            if p in seen or col[p[1], p[0]] or (c == 1 and not surf) or (a and c and a != c and not wet): continue
            seen.add(p); todo.append(p)
    return seen


# ================================================================== Dune Scar
def town():
    g = Map(TW, TH, 0, seed=4)
    # --- sea, beach, quay
    g.rect(28, 41, 31, 46, 'W')
    g.shape(41, [(9, 27), (9, 27), (9, 27), (9, 26), (9, 26), (9, 25), (11, 25), (11, 24), (12, 23), (15, 20)], 's')
    g.cells([(27, 44), (27, 45), (26, 46), (27, 46)], 'W')
    g.shape(47, [(33, 44), (33, 43), (35, 42)], 'g')
    g.rect(28, 51, 32, 53, 's')
    # --- streets
    g.rect(40, 22, 55, 25, 'p')
    g.rect(40, 16, 43, 36, 'p')
    g.shape(14, [(18, 20), (17, 22), (9, 43), (9, 43)], 'p')
    g.rect(36, 14, 38, 15, 'p')
    g.rect(12, 18, 14, 33, 'p')
    g.rect(6, 28, 13, 30, 'p'); g.rect(7, 27, 8, 27, 'p')
    g.shape(34, [(9, 43), (9, 43), (10, 42)], 'p')
    g.rect(24, 37, 26, 39, 'p')
    g.rect(41, 37, 43, 46, 'p')
    g.shape(45, [(35, 43), (34, 43), (34, 42)], 'p')
    # --- the oasis
    g.shape(19, [(25, 30), (22, 32), (21, 34), (20, 35), (20, 35), (20, 35), (20, 35), (20, 35), (23, 32), (23, 32)], 'w')
    g.shape(21, [(26, 30), (25, 30), (25, 30), (25, 30), (26, 29)], 'g')
    g.acacia(26, 22)
    g.acacia(16, 18); g.acacia(36, 21)
    g.dots(BUSH, (20, 19), (19, 20), (22, 18), (33, 18), (33, 19), (21, 28), (34, 28), (20, 29))
    g.dots(0x303a, (24, 18), (31, 18), (19, 22), (36, 25), (22, 29))
    g.lawn(17.4, 25.4, 2.4, 3.4, 2)
    g.dots(0x303a, (36, 19), (37, 19), (38, 20), (37, 20), (35, 20), (37, 27), (38, 27), (36, 28), (37, 28)); g.put(38, 28, BUSH)
    # --- buildings
    g.stamp(FU, 13, 28, 17, 31, 8, 12)              # house 1 under the cliff, door (9, 15)
    g.stamp(FU, 6, 27, 12, 32, 16, 8)               # gym in the rock, door (19, 13)
    g.stamp(FU, 5, 31, 5, 32, 15, 12)
    g.stamp(FU, 23, 27, 27, 31, 35, 9)              # Pokemon Center, door (37, 13)
    g.stamp(FU, 9, 12, 12, 15, 35, 30)              # Mart, door (37, 33)
    g.stamp(FU, 32, 28, 36, 31, 16, 30)             # house 2, door (17, 33)
    g.hut(22, 30); g.hut(28, 30)                    # market stalls
    for i, v in enumerate((0x32f0, 0x32f1, 0x32f1, 0x32f1, 0x32f1, 0x32f3)): g.put(34 + i, 39, v)
    g.stamp(FU, 22, 1, 27, 5, 34, 40)               # harbor, door (36, 44)
    # --- garden behind the hedge
    for x in range(23, 35):
        if x != 29: g.put(x, 14, BUSH)
    g.cypress(28, 10); g.cypress(32, 10); g.cypress(25, 11)
    g.dots(0x303a, (30, 10), (31, 11), (27, 12)); g.dots(BUSH, (33, 12), (34, 12))
    # --- props
    g.stairs(6, 26)
    g.wall(9, 22, 38); g.wall(28, 39, 37)
    g.dots(BUSH, (9, 32), (10, 32), (10, 33), (47, 21), (49, 21), (51, 21), (53, 21), (48, 26), (50, 26), (52, 26), (54, 26))
    g.put(45, 19, 0x3043); g.put(45, 20, 0x44b)
    g.tree(44, 15); g.tree(46, 15); g.tree(46, 17); g.tree(44, 27)
    g.cypress(33, 31); g.cypress(39, 31); g.cypress(21, 31); g.cypress(27, 31)
    g.put(34, 32, 0x305c); g.put(34, 33, 0x464)     # notice board by the Mart
    g.dots(0x483, (10, 43), (11, 45), (24, 44), (9, 44), (22, 48))
    g.dots(BUSH, (10, 39), (12, 39), (14, 39), (32, 40), (32, 42), (32, 44))
    g.searock((2, 49), (6, 51), (9, 52), (24, 50), (35, 52), (46, 48), (49, 50), (53, 49), (51, 53), (18, 53))
    g.pebble((8, 48), (4, 53), (21, 53), (29, 48), (38, 52), (45, 52), (0, 52), (13, 52))
    return g


def desert():
    g = Map(DW, DH, D, seed=5)
    # --- coast
    g.shape(50, [(8, 41), (8, 41), (8, 40), (11, 39), (19, 38)], 's')
    g.shape(50, [(42, 46), (42, 46), (41, 46), (40, 46), (39, 46)], 'W')
    # --- tracks
    for r in ((0, 22, 11, 25), (9, 23, 20, 26), (18, 24, 36, 27), (34, 23, 41, 27), (38, 18, 42, 27), (40, 17, 49, 20)): g.rect(*r, 'p')
    g.rect(9, 26, 13, 28, 'p')
    g.shape(28, [(9, 13), (9, 13), (9, 12), (9, 12), (9, 12)] + [(9, 11)] * 10 + [(9, 12), (9, 12), (9, 13), (10, 14), (10, 26), (11, 26)], 'p'); g.rect(28, 23, 29, 23, 'p')
    g.rect(45, 12, 49, 17, 'p')
    # --- brush
    g.shape(17, [(12, 16), (12, 18), (13, 19), (15, 20)], 't')
    g.shape(28, [(16, 22), (15, 21), (16, 21)], 't')
    g.shape(28, [(38, 41), (37, 42), (37, 42), (38, 42), (39, 41)], 't')
    g.shape(12, [(52, 55), (51, 56), (51, 56), (52, 55)], 't')
    g.shape(47, [(28, 34), (27, 36), (30, 35)], 't')
    # --- hidden oasis
    g.rect(38, 35, 49, 35, 'R')
    g.shape(40, [(45, 48), (43, 49), (42, 51), (42, 51), (42, 51), (44, 49)], 'w')
    g.acacia(53, 40); g.acacia(38, 42); g.acacia(53, 44); g.acacia(39, 46); g.acacia(50, 38)
    g.dots(BUSH, (43, 46), (45, 47), (47, 47), (50, 46), (41, 40), (52, 46))
    g.dots(0x303a, (42, 37), (43, 38), (44, 37), (44, 38), (47, 37), (48, 38), (47, 38), (41, 38)); g.dots(BUSH, (45, 38), (40, 37))
    # --- Aegis Ruins
    g.cave(47, 8)
    g.ruin(37, 12, 7, 5, gaps=(3,))
    for y in (10, 13): g.dots(TABLET, (44, y), (50, y))
    g.dots(0x68e, (54, 11), (55, 11))
    g.dots(0x68e, (37, 10), (38, 10), (41, 11))      # fallen blocks behind the old hall
    # --- mesas
    g.stairs(27, 22); g.cave(29, 6, foot=False)
    g.stairs(23, 46); g.stairs(22, 38)
    # --- stone circle
    g.dots(TABLET, (44, 29), (47, 29), (44, 32), (47, 32))
    # --- rocks and scrub
    g.hoodoo(19, 17)
    g.dots(ROCK, (10, 18), (21, 20), (22, 21), (23, 29), (36, 30), (13, 33), (36, 19), (47, 23), (46, 26), (57, 25), (55, 21), (39, 9), (55, 10), (49, 33))
    g.dots(BUSH, (8, 20), (9, 19), (2, 26), (5, 26), (7, 21), (24, 22), (35, 21), (44, 24), (8, 27), (8, 30), (20, 49), (43, 48))
    g.searock((1, 50), (4, 53), (13, 55), (24, 56), (33, 57), (43, 52), (45, 56), (52, 57), (60, 56))
    g.pebble((3, 48), (8, 57), (19, 57), (36, 56), (45, 51), (56, 56), (6, 55))
    return g


# ================================================================== the new cave
HOLLOW = '''
.............................
..............ooooo..........
.............ooocooo.........
.............ooooooo.........
.............ooooooo.........
..............ooooo..........
................o............
................o............
......ooooo...oooooooo.......
.....ooooooo..ooooooooo......
.....oooooooooooooooooooo....
.....ooorooooooooooooorooo...
......oooooooooooooooooooo...
......oooo..oooo....ooooooo..
.......oo....oo......oooooo..
.......oo....oo.......ooooo..
......ooo....oooo......ooo...
.....oooo....oooooo....ooo...
....ooooooo..ooooooo..oooo...
....ooroooo..ooooooooooooo...
....ooooooo...oooooorooooo...
.....ooooo....ooooooooooo....
..............ooo............
..............ooo............
............ooooooo..........
............ooooooo..........
............oooXooo..........
.............................
.............................
'''.strip('\n').split('\n')


# ================================================================== scripts
def ball(label, item):
    return '%s::\n\tfinditem %s\n\tend\n\n' % (label, item)


def shop(p, label, text, items):
    return '''%(p)s_EventScript_%(l)s::
	lock
	faceplayer
	msgbox %(p)s_Text_%(l)s
	pokemart %(p)s_%(l)s_Items
	msgbox gText_PleaseComeAgain
	release
	end

%(p)s_Text_%(l)s:
%(t)s

	.align 2
%(p)s_%(l)s_Items::
%(i)s
	.2byte ITEM_NONE
	release
	end

''' % {'p': p, 'l': label, 't': s_(text), 'i': '\n'.join('\t.2byte ' + i for i in items)}


def text(label, t):
    return '%s:\n%s\n\n' % (label, s_(t))


def tablet(p, label, t):
    return npc_block(p, label, t, 'MSGBOX_SIGN')


def favour(p, label, have, ask, thanks, done, flag, item, after=''):
    """One reward, once. have = script lines that jump to _<label>No when the player can't get it yet."""
    return '''%(p)s_EventScript_%(l)s::
	lock
	faceplayer
	goto_if_set %(f)s, %(p)s_EventScript_%(l)sDone
%(h)s
	msgbox %(p)s_Text_%(l)sThanks
	checkitemspace %(i)s
	goto_if_eq VAR_RESULT, FALSE, %(p)s_EventScript_%(l)sFull
%(a)s	giveitem %(i)s
	setflag %(f)s
	msgbox %(p)s_Text_%(l)sDone
	release
	end

%(p)s_EventScript_%(l)sNo::
	msgbox %(p)s_Text_%(l)sAsk
	release
	end

%(p)s_EventScript_%(l)sFull::
	msgbox %(p)s_Text_%(l)sFull
	release
	end

%(p)s_EventScript_%(l)sDone::
	msgbox %(p)s_Text_%(l)sDone
	release
	end

''' % {'p': p, 'l': label, 'f': flag, 'h': have, 'i': item, 'a': after} + \
        text('%s_Text_%sAsk' % (p, label), ask) + text('%s_Text_%sThanks' % (p, label), thanks) + \
        text('%s_Text_%sDone' % (p, label), done) + text('%s_Text_%sFull' % (p, label), 'Oh, but your BAG is full!/Make some room and come back.')


HID = 'FLAG_HIDDEN_ITEM_'
FLAGS = [('FLAG_ITEM_DUNE_SCAR_SUN_STONE', '4DC'), ('FLAG_ITEM_DUNE_SCAR_DESERT_WATER_STONE', '4DD'), ('FLAG_DUNE_SCAR_DESERT_GAVE_WATER', '4DE'),
         ('FLAG_ITEM_WHISPERING_HOLLOW_LIFE_ORB', '4DF'), ('FLAG_FOUND_DUNE_SCAR_LENS', '4E0'), ('FLAG_DUNE_SCAR_RETURNED_LENS', '4E1')]


def clean(name):
    """Take out what this script added last time, so it can run again."""
    import json
    f = 'data/maps/%s/' % name
    old = open(f + 'scripts.inc').read()
    if '@ --- gen4 additions ---' not in old: return
    mine = old.split('@ --- gen4 additions ---')[1]
    m = json.load(open(f + 'map.json'))
    m['object_events'] = [o for o in m['object_events'] if o['script'] + '::' not in mine]
    m['bg_events'] = [o for o in m['bg_events'] if o['type'] != 'hidden_item' and o['script'] + '::' not in mine]
    m['warp_events'] = [o for o in m['warp_events'] if o['dest_map'] != 'MAP_WHISPERING_HOLLOW']
    shmap._dump(f + 'map.json', m)


def main():
    clean('DuneScar'); clean('DuneScarDesert')
    for f, n in FLAGS:
        add_flag(f, 'FLAG_UNUSED_0x' + n)

    # -------------------------------------------------------------- town
    p = 'DuneScar'; ev = p + '_EventScript_'
    g = town(); g.finish()
    s = shop(p, 'DrinkSeller', 'Cold drinks, straight from the/oasis! The desert is no place to/go thirsty.',
             ['ITEM_FRESH_WATER', 'ITEM_SODA_POP', 'ITEM_LEMONADE', 'ITEM_ENERGY_ROOT', 'ITEM_HEAL_POWDER'])
    s += shop(p, 'CurioSeller', 'Curios! Trinkets! All dug out of/the sand by these two hands!',
              ['ITEM_HEAT_ROCK', 'ITEM_SMOOTH_ROCK', 'ITEM_HARD_STONE', 'ITEM_CHARCOAL', 'ITEM_DUSK_BALL', 'ITEM_QUICK_BALL'])
    s += npc_block(p, 'Girl', 'There is a little island in the/middle of the oasis.|I threw a coin at it and wished/for a POKéMON that can SURF.')
    s += npc_block(p, 'Lookout', 'From up here you can see the/whole town!|The old folks say LUGIA rested on/this rock and cried one tear.|And that tear became the oasis.')
    s += npc_block(p, 'Shopper', 'Take FRESH WATER with you if you/go east. You may meet somebody/who needs it more than you do.')
    s += npc_block(p, 'BeachKid', 'Ow! Ow! Ow! Hot sand!/Hot sand! Hot sand!')
    s += npc_block(p, 'Fisher', 'See the sandbar out there? Things/wash up on it all the time.|You would have to SURF to get/there, though.')
    s += tablet(p, 'NoticeBoard', 'DUNE SCAR NOTICE BOARD|“Lost in the desert: one antique/lens. Reward! Ask the old digger/by the west cliff.”|“HELIX trucks: stop driving over/our hedges!”')
    s += tablet(p, 'OasisStone', '“Take what you need./Leave what you can./The water remembers.”')
    s += favour(p, 'Digger', '\tgoto_if_unset FLAG_FOUND_DUNE_SCAR_LENS, DuneScar_EventScript_DiggerNo',
                'I dug in this desert for fifty/years, me and my old lens.|Then a sandstorm took it, up on/the big mesa south of the road.|The only stairs up there face the/sea. My knees can\'t do it now.',
                'That\'s my lens! Not a scratch!/Then you climbed the mesa!|You have a digger\'s heart. Take/this. I wore it for fifty years.',
                'With this lens I can read the/old stones again.|There is a hollow in the north/mesa too. It whispers. Go listen.',
                'FLAG_DUNE_SCAR_RETURNED_LENS', 'ITEM_EXPERT_BELT')
    s += ball(ev + 'ItemSunStone', 'ITEM_SUN_STONE')
    warps = [(37, 13), (37, 33), (36, 44), (19, 13), (9, 15), (17, 33)]
    shmap.set_heal('HEAL_LOCATION_CERULEAN_CITY', 'MAP_DUNE_SCAR', 37, 14, 'MAP_DUNE_SCAR_POKEMON_CENTER_1F')
    b, bad = g4data.apply(
        p, g, biome='Desert', border=g4data.SEA, warps=warps,
        at={ev + 'OldWoman': (23, 18, 'MOVEMENT_TYPE_FACE_DOWN'), ev + 'Kid': (22, 16), ev + 'Sailor': (39, 46, 'MOVEMENT_TYPE_FACE_LEFT'),
            ev + 'Hiker': (46, 23, 'MOVEMENT_TYPE_FACE_LEFT')},
        signs={ev + 'GymSign': (15, 13), ev + 'TownSign': (45, 20)},
        add_objects=[
            obj('OBJ_EVENT_GFX_FAT_MAN_FRLG', 24, 34, ev + 'DrinkSeller'), obj('OBJ_EVENT_GFX_BALDING_MAN', 30, 34, ev + 'CurioSeller'),
            obj('OBJ_EVENT_GFX_LITTLE_GIRL_FRLG', 19, 24, ev + 'Girl', 'MOVEMENT_TYPE_FACE_RIGHT'),
            obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 9, 21, ev + 'Lookout', 'MOVEMENT_TYPE_FACE_RIGHT', elevation=4),
            obj('OBJ_EVENT_GFX_WOMAN_2_FRLG', 27, 36, ev + 'Shopper', 'MOVEMENT_TYPE_FACE_UP'),
            obj('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', 17, 44, ev + 'BeachKid', 'MOVEMENT_TYPE_WANDER_AROUND', rx=3, ry=1),
            obj('OBJ_EVENT_GFX_FISHER', 37, 49, ev + 'Fisher', 'MOVEMENT_TYPE_FACE_LEFT'),
            obj('OBJ_EVENT_GFX_OLD_MAN_2', 7, 31, ev + 'Digger', 'MOVEMENT_TYPE_FACE_UP'),
            item_ball(31, 10, ev + 'ItemSunStone', 'FLAG_ITEM_DUNE_SCAR_SUN_STONE'), cut_tree(29, 14)],
        add_signs=[sign(34, 33, ev + 'NoticeBoard'), sign(20, 28, ev + 'OasisStone'),
                   hidden(24, 12, 'ITEM_PP_UP', HID + 'ROUTE13_PP_UP'), hidden(29, 23, 'ITEM_LEFTOVERS', HID + 'ROUTE16_LEFTOVERS'),
                   hidden(4, 24, 'ITEM_HYPER_POTION', HID + 'ROUTE12_HYPER_POTION', elevation=4), hidden(10, 45, 'ITEM_BIG_PEARL', HID + 'CELADON_CITY_GAME_CORNER_COINS_2'),
                   hidden(30, 52, 'ITEM_RARE_CANDY', HID + 'ROUTE12_RARE_CANDY'), hidden(33, 48, 'ITEM_PEARL', HID + 'CELADON_CITY_GAME_CORNER_COINS_3')],
        add_script=s, connections=[{'map': 'MAP_DUNE_SCAR_DESERT', 'offset': 0, 'direction': 'right'}])
    walk_test(p, b, [(55, 23)])

    # -------------------------------------------------------------- desert
    p = 'DuneScarDesert'; ev = p + '_EventScript_'
    g = desert(); g.finish()
    s = trainer_block(p, 'Stanly', 'TRAINER_RUIN_MANIAC_STANLY', 'Halt! These stones are older than/your whole family!', 'Older than my whole team, too…',
                      'HELIX broke the west hall when/they moved in. A thousand years/old, and they parked a truck in it!')
    s += trainer_block(p, 'Sebastian', 'TRAINER_BIRD_KEEPER_SEBASTIAN', 'The wind on this mesa is perfect/for flying. Look out below!', 'Grounded!',
                       'Hear that whistling? It comes out/of the hole in the rock behind me.')
    s += trainer_block(p, 'Aidan', 'TRAINER_SUPER_NERD_AIDAN', 'I climbed all this way to measure/the sand. You will do instead!', 'I measured wrong!',
                       'I saw something shine on the/upper step, behind the big rock.|I was too tired to go and look.')
    s += tablet(p, 'Stone1', '“When the sea forgot its shore,/we built a shield of stone.”')
    s += tablet(p, 'Stone2', '“The shield broke. Then came the/great wings, white as salt.”')
    s += tablet(p, 'Stone3', '“LUGIA stood where our wall had/stood, and the dark turned back.”')
    s += tablet(p, 'Stone4', 'Most of it is worn away…/“…keep the shield sleeping…”')
    s += tablet(p, 'Circle', 'The four stones all lean toward/the middle of the circle.')
    s += favour(p, 'Traveler', '\tcheckitem ITEM_FRESH_WATER\n\tgoto_if_eq VAR_RESULT, FALSE, DuneScarDesert_EventScript_TravelerNo',
                'My canteen… has a hole in it…|Would you have some FRESH WATER?/They sell it at the DUNE SCAR/market…',
                'FRESH WATER! For me? You are a/lifesaver! …Glug, glug, glug…|Aaah! Here, I don\'t need these./I\'m going home!',
                'Those goggles keep the sand out/of a POKéMON\'s eyes.|If you walk south, look for the/stairs on the sea side.',
                'FLAG_DUNE_SCAR_DESERT_GAVE_WATER', 'ITEM_SAFETY_GOGGLES', '\tremoveitem ITEM_FRESH_WATER\n')
    s += '''%(e)sLens::
	lock
	msgbox %(p)s_Text_Lens
	playse SE_SUCCESS
	waitse
	setflag FLAG_FOUND_DUNE_SCAR_LENS
	removeobject VAR_LAST_TALKED
	release
	end

''' % {'e': ev, 'p': p} + text(p + '_Text_Lens', '{PLAYER} dug an old brass LENS out/of the sand!|Somebody in DUNE SCAR must be/missing this.')
    s += ball(ev + 'ItemWaterStone', 'ITEM_WATER_STONE')
    set_party('TRAINER_RUIN_MANIAC_STANLY', [('Baltoy', 32), ('Nosepass', 32), ('Yamask', 33)])
    set_party('TRAINER_BIRD_KEEPER_SEBASTIAN', [('Vibrava', 33), ('Swellow', 33)])
    set_party('TRAINER_SUPER_NERD_AIDAN', [('Magneton', 32), ('Sandslash', 33)])
    b, bad = g4data.apply(
        p, g, biome='Desert', border=g4data.SEA, warps=[(47, 8)],
        at={ev + 'Alan': (18, 21, 'MOVEMENT_TYPE_FACE_DOWN'), ev + 'Sheila': (31, 51, 'MOVEMENT_TYPE_FACE_LEFT'), ev + 'Tyron': (43, 22, 'MOVEMENT_TYPE_FACE_LEFT'),
            ev + 'Guard': (47, 9), ev + 'ItemSoftSand': (54, 9), ev + 'ItemFullHeal': (57, 21)},
        signs={ev + 'Sign': (4, 21)},
        add_objects=[
            trainer('OBJ_EVENT_GFX_HIKER', 50, 14, ev + 'Stanly', 'MOVEMENT_TYPE_FACE_LEFT', 4),
            trainer('OBJ_EVENT_GFX_ROCKER', 32, 15, ev + 'Sebastian', 'MOVEMENT_TYPE_FACE_LEFT', 2, elevation=4),
            trainer('OBJ_EVENT_GFX_SCIENTIST', 27, 41, ev + 'Aidan', 'MOVEMENT_TYPE_FACE_LEFT', 4, elevation=4),
            obj('OBJ_EVENT_GFX_CAMPER_FRLG', 12, 37, ev + 'Traveler', 'MOVEMENT_TYPE_FACE_LEFT'),
            obj('OBJ_EVENT_GFX_ITEM_BALL', 19, 33, ev + 'Lens', flag='FLAG_FOUND_DUNE_SCAR_LENS', elevation=4),
            item_ball(56, 42, ev + 'ItemWaterStone', 'FLAG_ITEM_DUNE_SCAR_DESERT_WATER_STONE'),
            smash_rock(14, 14), smash_rock(15, 14), boulder(51, 22)],
        add_warps=[warp(29, 6, 'MAP_WHISPERING_HOLLOW', 0, elev=0)],
        add_signs=[sign(44, 10, ev + 'Stone1'), sign(50, 10, ev + 'Stone2'), sign(44, 13, ev + 'Stone3'), sign(50, 13, ev + 'Stone4')] +
                  [sign(x, y, ev + 'Circle') for x, y in ((44, 29), (47, 29), (44, 32), (47, 32))] +
                  [hidden(14, 11, 'ITEM_MAX_ELIXIR', HID + 'ROUTE17_MAX_ELIXIR'), hidden(46, 31, 'ITEM_RELIC_SILVER', HID + 'CELADON_CITY_PP_UP'),
                   hidden(38, 14, 'ITEM_RELIC_GOLD', HID + 'CELADON_CITY_GAME_CORNER_COINS'), hidden(56, 26, 'ITEM_RARE_CANDY', HID + 'ROUTE17_RARE_CANDY'),
                   hidden(9, 48, 'ITEM_STAR_PIECE', HID + 'CELADON_CITY_GAME_CORNER_COINS_4'), hidden(27, 34, 'ITEM_PP_UP', HID + 'ROUTE17_PP_UP', elevation=4),
                   hidden(37, 38, 'ITEM_FULL_RESTORE', HID + 'ROUTE17_FULL_RESTORE', elevation=4), hidden(51, 47, 'ITEM_MAX_REVIVE', HID + 'ROUTE17_MAX_REVIVE'),
                   hidden(26, 9, 'ITEM_ZINC', HID + 'ROUTE14_ZINC', elevation=4)],
        add_script=s, connections=[{'map': 'MAP_DUNE_SCAR', 'offset': 0, 'direction': 'left'}])
    walk_test(p, b, [(0, 23)])

    # -------------------------------------------------------------- Whispering Hollow
    p = 'WhisperingHollow'; ev = p + '_EventScript_'
    cb, err = cave.build(HOLLOW)
    assert not err, err
    lid = 'LAYOUT_WHISPERING_HOLLOW'
    os.makedirs('data/layouts/' + p, exist_ok=True)
    maptool.write_blocks('data/layouts/%s/map.bin' % p, cb)
    maptool.write_blocks('data/layouts/%s/border.bin' % p, [[cb[0][0]] * 2] * 2)
    shmap.add_layout(lid, p + '_Layout', len(cb[0]), len(cb), p, secondary='gTileset_RockTunnelDesert')
    m = shmap.header('MAP_WHISPERING_HOLLOW', p, lid, 'MUS_RG_MT_MOON', 'MAP_TYPE_UNDERGROUND', mapsec='MAPSEC_ROUTE_6')
    m['object_events'] = [
        trainer('OBJ_EVENT_GFX_HIKER', 20, 19, ev + 'Foster', 'MOVEMENT_TYPE_FACE_LEFT', 4),
        obj('OBJ_EVENT_GFX_OLD_MAN_1', 8, 19, ev + 'Listener', 'MOVEMENT_TYPE_FACE_UP'),
        item_ball(16, 1, ev + 'ItemLifeOrb', 'FLAG_ITEM_WHISPERING_HOLLOW_LIFE_ORB'), boulder(16, 7)]
    g4data._n[0] = 0
    m['warp_events'] = [warp(15, 26, 'MAP_DUNE_SCAR_DESERT', 1)]
    m['coord_events'], m['bg_events'] = [], [
        hidden(18, 3, 'ITEM_NUGGET', HID + 'CELADON_CITY_GAME_CORNER_COINS_5'), hidden(7, 9, 'ITEM_HARD_STONE', HID + 'CELADON_CITY_GAME_CORNER_COINS_6'),
        hidden(25, 13, 'ITEM_ESCAPE_ROPE', HID + 'ROUTE11_ESCAPE_ROPE')]
    s = p + '_MapScripts::\n\t.byte 0\n\n'
    s += trainer_block(p, 'Foster', 'TRAINER_RUIN_MANIAC_FOSTER', 'Shhh! The rock is whispering!/…It says: “Battle that kid!”', 'It didn\'t say I would lose…',
                       'The whisper is wind from a crack/in the north wall.|There is a room up there. The way/in is stuffed with a big boulder.')
    s += npc_block(p, 'Listener', '“…keep the shield sleeping…”|That\'s all it ever whispers to me./What does it whisper to you?')
    s += ball(ev + 'ItemLifeOrb', 'ITEM_LIFE_ORB')
    shmap.save_map(p, m, s.rstrip('\n') + '\n')
    shmap.add_to_group(p, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(p, 'AegisRuins')
    set_party('TRAINER_RUIN_MANIAC_FOSTER', [('Golett', 33), ('Onix', 33), ('Bronzor', 34)])
    shmap.set_encounters('MAP_WHISPERING_HOLLOW', 'sWhisperingHollow', land_mons={'encounter_rate': 7, 'mons': shmap.mons(
        [('SANDSHREW', 31, 33), ('WHISMUR', 31, 33), ('BALTOY', 31, 33), ('ROGGENROLA', 31, 33), ('YAMASK', 32, 34), ('LOUDRED', 32, 34),
         ('GOLETT', 32, 34), ('DRILBUR', 32, 34), ('SANDSLASH', 33, 35), ('SIGILYPH', 33, 35), ('EXCADRILL', 34, 36), ('GIBLE', 34, 36)])})
    c = np.array(cb).astype(int)
    g4data.check(p, c, m); walk_test(p, c, [(15, 26)], m)


def walk_test(name, b, start, m=None):
    """Heights included: who/what can really be reached, on foot and then with SURF."""
    import json
    m = m or json.load(open('data/maps/%s/map.json' % name))
    for surf in (False, True):
        seen = look(name, m, b, start, surf)
        near = lambda o: any((o['x'] + i, o['y'] + j) in seen for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        miss = [(o.get('script') or o.get('item') or o.get('dest_map'), o['x'], o['y']) for k in ('object_events', 'warp_events', 'bg_events') for o in m[k] if not near(o)]
        print('   walk test%s: %s' % (' with SURF' if surf else '', miss or 'everything reached'))
    el = b >> 12
    for k in ('object_events', 'bg_events'):
        for o in m[k]:
            e = el[o['y'], o['x']]
            if o['elevation'] and e and e != o['elevation'] and not o.get('type') == 'sign': print('   height mismatch', o.get('script') or o.get('item'), o['x'], o['y'], e, o['elevation'])


if __name__ == '__main__':
    main()
    if len(sys.argv) > 1:                           # a folder: write pictures there
        for n in ('DuneScar', 'DuneScarDesert'):
            g4data.picture(n, '%s/final_%s.png' % (sys.argv[1], n))
        L = maptool.layouts()['LAYOUT_WHISPERING_HOLLOW']
        maptool.render(L, maptool.read_blocks(L)).save(sys.argv[1] + '/final_WhisperingHollow.png')
