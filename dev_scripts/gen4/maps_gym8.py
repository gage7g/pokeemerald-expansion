#!/usr/bin/env python3
"""Shining Helix, gym 8: the road from Drakeshire, the harbor tunnel, the night city, its rooms and Tyler's gym.
Run from the repo root; safe to run again.   python3 dev_scripts/gen4/maps_gym8.py [picture folder]
The leader's name is a SECRET until the player meets him: signs and people only say LEADER: ???"""
import json, math, os, random, re, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import gen4map, g4data, refs, shmap, biomes, night_tiles as nt, import_tiles
import maps_drake as md
from shmap import obj, trainer, warp, sign, npc_block, trainer_block, set_party, mons, set_encounters, s_
from g4data import hidden, cut_tree, smash_rock, boulder, item_ball

# ================================================================ NAMES: change them here only, then run again
TOWN = 'NOXLIGHT'                      # as players read it
T, TID = 'NightfallCity', 'MAP_NIGHTFALL_CITY'          # map folder names / ids
ROAD, ROAD_NAME, RID = 'DuskRoad', 'DUSK ROAD', 'MAP_DUSK_ROAD'
TUN, TUN_NAME, NID = 'HarborTunnel', 'HARBOR TUNNEL', 'MAP_HARBOR_TUNNEL'
BADGE = 'SHADE BADGE'
SEC_TOWN, SEC_ROAD, HEAL = 'MAPSEC_VERMILION_CITY', 'MAPSEC_ROUTE_11', 'HEAL_LOCATION_VERMILION_CITY'     # unused Kanto entries


# ================================================================ the night city
class Night(md.Map):
    """Set 98. S = street, C = quay concrete, both with their own borders; parts() stamps things from night_tiles."""
    def __init__(self, w, h, seed=1):
        super().__init__(w, h, 98, seed)
        self.S = nt.nightfall()
        self.k = [['.'] * w for _ in range(h)]           # S / C / '.'
        self.obj = {}                                    # (x, y) -> block value, drawn last
        self.lay = {}                                    # (x, y) -> list of top-layer drawings waiting for their ground
        self.rng2 = random.Random(5)

    def pave(self, x0, y0, x1, y1, k='S'):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)): self.k[y][x] = k; self.g[y][x] = 'W' if k == 'C' and y > 30 and x > 26 else 'p'

    def green(self, x0, y0, x1, y1, c='g'):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.k[y][x] = '.'
        self.rect(x0, y0, x1, y1, c)

    def sea(self, x, y): return False

    def part(self, name, X, Y, x0=0, y0=0, x1=None, y1=None, coll=1, elev=0, cover=()):
        """cells (x0..x1, y0..y1) of a part; coll 0 / 1 for all of it; cover = rows that people walk behind"""
        g = self.S.names[name]
        for j in range(y0, (len(g) if y1 is None else y1 + 1)):
            for i in range(x0, (len(g[0]) if x1 is None else x1 + 1)):
                c = 0 if j in cover else coll
                self.set(X + i - x0, Y + j - y0, g[j][i], c)

    def set(self, x, y, m, coll):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.obj[(x, y)] = m | (coll << 10) | (0 if coll else 3 << 12); self.taken[y, x] = True

    # ---- buildings
    def tower(self, x, y, w, roof, floors, logo=False):
        t, lit = self.S.tw, self.S.lit
        P = lambda i, j, m: self.set(x + i, y + j, m, 1)
        def row(j, l, mid, r):
            for i in range(w): P(i, j, t[l if i == 0 else r if i == w - 1 else mid])
        row(0, 0x2a8, 0x2a9, 0x2aa)
        for j in range(roof): row(1 + j, 0x2b0, 0x2b1, 0x2b2)
        row(1 + roof, 0x2b8, 0x2b9, 0x2ba)
        for k in range(floors):
            for i in range(w):
                m = 0x2c8 if i == 0 else 0x2c9 if i == 1 else 0x2cc if i == w - 1 else 0x2cb if i == w - 2 else 0x2ca
                P(i, 2 + roof + k, lit[m] if m in lit and self.rng2.random() < .42 else t[m])
        j = 2 + roof + floors
        for i in range(w):
            P(i, j, t[{0: 0x2d0, 1: 0x2d1, w - 2: 0x2d2, w - 1: 0x2d3}.get(i, 0x2ca)]); P(i, j + 1, t[{0: 0x2d8, 1: 0x2d9, w - 2: 0x2da, w - 1: 0x2db}.get(i, 0x2d4)])
        if logo:
            self.part('sign_helix', x + w // 2 - 1, y + 2 + roof); self.part('wh_logo', x + 2, y + 3 + roof); self.part('wh_logo', x + w - 4, y + 3 + roof)
        return y + j + 1

    def house(self, x, y, front, floors=1, signs=()):
        """front: one letter per column. D door, Ss shop window, Xx boarded, w window, . wall. Returns the door cells."""
        b = self.S.names['br']; n = len(front); r = self.rng2
        c = lambda i: 0 if i == 0 else 2 if i == n - 1 else 1
        win = lambda i: 'br_win%d' % r.choice([0, 1, 1, 0])
        for i in range(n): self.set(x + i, y, b[0][c(i)], 1)
        for f in range(floors):
            for i in range(n):
                self.set(x + i, y + 1 + f, b[1 if f == 0 else 2][c(i)], 1)
                if f and 0 < i < n - 1: self.part(win(i), x + i, y + 1 + f)
        Y = y + 1 + floors; doors = []
        for i, ch in enumerate(front):
            self.set(x + i, Y, b[2][c(i)], 1); self.set(x + i, Y + 1, b[3][c(i)], 1)
            if ch == 'w': self.part(win(i), x + i, Y)
        for i, ch in enumerate(front):
            if ch == 'D':
                self.part('br_door', x + i, Y); self.set(x + i, Y + 1, self.S.names['br_door'][1][0], 0); doors.append((x + i, Y + 1))
            if ch == 'S': self.part('br_shop', x + i, Y)
            if ch == 'X': self.part('br_board', x + i, Y)
        for i, name in signs: self.part(name, x + i, y + floors)
        return doors

    def warehouse(self, x, y, w, front):
        """w wide, 5 tall. front letters: H shutter (2), L logo (2), w window, D door, . wall"""
        b = self.S.names['wh']; c = lambda i: 0 if i == 0 else 2 if i == w - 1 else 1; d = None
        for j in range(5):
            for i in range(w): self.set(x + i, y + j, b[j][c(i)], 1)
        for i, ch in enumerate(front):
            if ch == 'H': self.part('wh_shut', x + i, y + 3)
            if ch == 'L': self.part('wh_logo', x + i, y + 2)
            if ch == 'w': self.part('wh_win', x + i, y + 2)
            if ch == 'D': self.part('wh_door', x + i, y + 3); self.set(x + i, y + 4, self.S.names['wh_door'][1][0], 0); d = (x + i, y + 4)
        return d

    def gym(self, x, y):
        self.part('gym', x, y); self.set(x + 4, y + 6, self.S.names['gym'][6][4], 0)
        for i in (0, 8): self.obj.pop((x + i, y), None)
        return x + 4, y + 6

    # ---- street furniture (top layer: needs to know the ground below)
    def lamp(self, x, y, banner=False, pool=True):
        """foot at (x, y)"""
        c = 'c' if self.k[y][x] == 'C' else ''
        if pool: self.pools.append((x - 1, y + 1))
        self.lay[(x, y)] = ('lampfoot', 0, 1); self.lay[(x, y - 1)] = ('banner' if banner else 'lamp', 1, 0); self.lay[(x, y - 2)] = ('banner' if banner else 'lamp', 0, 0)
        self.taken[y, x] = True

    def prim(self, x, y, rows):
        """Center and Mart (shared tiles) standing on concrete"""
        con = self.S.names['con'][0][0]
        for j, r in enumerate(rows):
            for i, t in enumerate(r):
                v = refs.full(t, 98); self.obj[(x + i, y + j)] = v & ~0x3ff | self.S.on(t, con); self.taken[y + j, x + i] = True

    def thing(self, name, *cells):
        for x, y in cells: self.lay[(x, y)] = (name, 0, 1); self.taken[y, x] = True

    def crane(self, x0, x1, y, foot, legs, trol):
        for x in range(x0, x1 + 1): self.high[(x, y)] = 'trol' if x == trol else 'beam'
        for x in legs:
            for j in range(y + 1, foot): self.high[(x, j)] = 'leg'
            self.high[(x, foot)] = 'foot'
        for j in range(y + 1, foot): self.high[(trol, j)] = 'hook'

    # ---- ground
    def ground(self, x, y):
        W, H, k = self.w, self.h, self.k[y][x]
        def at(i, j):
            X, Y = min(max(x + i, 0), W - 1), min(max(y + j, 0), H - 1)
            if self.k[Y][X] != '.': return self.k[Y][X]
            if (X, Y) in self.obj or self.lv[Y, X]: return '='
            return 'W' if self.g[Y][X] in 'Ww' else 'g'
        if k == 'S':
            b = lambda i, j: at(i, j) == 'g'
            e = tuple(int(b(*d)) for d in ((0, -1), (0, 1), (-1, 0), (1, 0)))
            nine = {(1, 0, 1, 0): 0, (1, 0, 0, 0): 1, (1, 0, 0, 1): 2, (0, 0, 1, 0): 8, (0, 0, 0, 1): 10, (0, 1, 1, 0): 16, (0, 1, 0, 0): 17, (0, 1, 0, 1): 18}
            if any(e):
                if e not in nine: print('  odd kerb', x, y, e); return self.S.st[0x291]
                return self.S.st[0x288 + nine[e]]
            for d, t in {(-1, -1): 0x28b, (1, -1): 0x28c, (-1, 1): 0x293, (1, 1): 0x294}.items():
                if b(*d): return self.S.st[t]
            return self.S.st[0x291]
        n = self.S.names
        out = lambda i, j: at(i, j) in 'Sg'
        wet = lambda i, j: at(i, j) == 'W'
        if wet(0, 1): return n['lip_w' if wet(-1, 0) else 'lip_e' if wet(1, 0) else 'lip'][0][0]
        if wet(-1, 0): return n['edge_w'][0][0]
        if wet(1, 0): return n['edge_e'][0][0]
        s = ('n' if out(0, -1) else '') + ('s' if out(0, 1) else '') + ('w' if out(-1, 0) else '') + ('e' if out(1, 0) else '')
        if s: return n['con_' + s][0][0] if 'con_' + s in n else (print('  odd concrete', x, y, s), n['con'][0][0])[1]
        for d, t in {(-1, -1): 'inw', (1, -1): 'ine', (-1, 1): 'isw', (1, 1): 'ise'}.items():
            if out(*d): return n['con_' + t][0][0]
        return n['con'][0][0]

    def build(self):
        S = self.S; W, H = self.w, self.h
        own = set(self.fix)
        b, bad = super().build()
        plain = S.st[0x291]; r = random.Random(9)
        gr = {}
        for y in range(H):
            for x in range(W):
                if self.k[y][x] != '.' and (x, y) not in own: gr[(x, y)] = self.ground(x, y)
        for x, y in self.pools:
            for j in range(2):
                for i in range(3):
                    if gr.get((x + i, y + j)) == plain: gr[(x + i, y + j)] = S.names['pool'][j][i]
        for (x, y), t in list(gr.items()):
            if t == plain and gr.get((x + 1, y)) == plain and not self.taken[y, x]:
                q = r.random()
                if q < .035: gr[(x, y)], gr[(x + 1, y)] = S.st[0x2a3], S.st[0x2a4]
                elif q < .045: gr[(x, y)] = S.st[0x29c]
        for x, y in self.wet: gr[(x, y)], gr[(x + 1, y)] = S.names['puddle'][0]
        for x, y in self.dash:
            if gr.get((x, y)) == plain: gr[(x, y)] = S.names['dash'][0][0]
        for x, y in self.haz: gr[(x, y)] = S.names['hazard'][0][0]
        for (x, y), t in gr.items(): b[y, x] = 0x3000 | t
        # quay wall in the water under every lip
        for y in range(1, H):
            for x in range(W):
                if self.k[y][x] == '.' and self.g[y][x] in 'W' and self.k[y - 1][x] == 'C' and (x, y) not in self.obj:
                    w, e = self.k[y - 1][x - 1] != 'C', x + 1 < W and self.k[y - 1][x + 1] != 'C'
                    b[y, x] = 0x400 | S.names['wall_w' if w else 'wall_e' if e else 'tyre' if x % 4 == 1 else 'wall'][0][0]
        for (x, y), v in self.obj.items(): b[y, x] = v
        def base(x, y): return int(b[y, x]) & 0x3ff
        for (x, y), (name, row, coll) in self.lay.items():
            m = S.over(base(x, y), self.quad(name, row), 0) if (x, y) in gr else None
            assert m, 'nothing to stand on: %s %s' % (name, (x, y))
            if (x, y) in self.obj: coll |= int(b[y, x]) >> 10 & 3   # a lamp in front of a house: the wall stays a wall
            b[y, x] = m | (coll << 10) | 0x3000
        # contact shadow under everything built on street or concrete
        for (x, y), v in self.obj.items():
            if (x, y + 1) in gr and (x, y + 1) not in self.obj and (x, y + 1) not in self.lay and v >> 10 & 3:
                b[y + 1, x] = b[y + 1, x] & 0xfc00 | S.over(base(x, y + 1), S.shadow, 0, False)
        for (x, y), k in self.high.items():
            v = int(b[y, x]); low = v & 0x3ff
            if low >= 640 and any(e & 0x3ff for e in S.meta[low - 640][4:]): continue
            b[y, x] = v & 0xfc00 & ~(0xc00 if 0 else 0) | S.over(low, S.quads(S.crane[k], 'steel')) | (0x400 if k in ('foot', 'leg') and (x, y) in gr else 0)
        bad = [q for q in bad if not any((q[0] + i, q[1] + j) in gr or (q[0] + i, q[1] + j) in self.obj for i, j in ((0, 0), (int(q[2] == 'right'), int(q[2] == 'below'))))
               and int(q[3], 16) < 640 and int(q[4], 16) < 640]
        return b, bad

    def quad(self, name, row=0):
        m = self.S.meta[self.S.names[name][row][0] - 640]
        return m[4:]


NS = dict()                                              # places of people and things in the city


def city():
    W, H = 62, 60
    g = Night(W, H, seed=4); g.name = T; g.pools, g.haz, g.high, g.wet, g.dash = [], [], {}, [], []
    # ---- sea south and east, black hills north, woods west
    def shore(x):
        if x > 26: return 47
        return 46 if x < 4 else 45 if x < 9 else 44 if x < 14 else 45 if x < 19 else 46 if x < 23 else 47
    wet = lambda x, y: y >= shore(x) or x >= 57 or x == 56 and y < 32
    g.sea = wet
    for x in range(W):
        for y in range(H):
            if wet(x, y): g.g[y][x] = 'W'
    for k, ys in ((1, lambda x: 9 if 6 <= x <= 12 else 7 if x < 6 else 6 if x < 20 else 5), (2, lambda x: 5 if x < 14 else 3 if x < 44 else 2), (3, lambda x: 2 if x < 24 else 0)):
        for x in range(W):
            for y in range(H):
                if y <= ys(x) and x < 56 - 2 * k: g.lv[y, x] = k
    g.art(49, 52, ['...gggg..', '.ggggggg.', 'ggggggggg', '.gggggggg', '..ggggg..'])                 # islet
    # ---- streets (S) and pavements (C)
    g.pave(13, 7, 53, 14)
    g.pave(8, 10, 10, 41); g.pave(8, 17, 53, 19); g.pave(23, 17, 26, 41); g.pave(43, 17, 45, 30); g.pave(8, 28, 53, 30); g.pave(8, 39, 26, 41)
    g.pave(13, 15, 53, 16, 'C'); g.pave(11, 10, 13, 16, 'C')
    for x0, x1 in ((11, 22), (27, 42)): g.pave(x0, 20, x1, 27, 'C')
    g.pave(11, 31, 22, 38, 'C'); g.pave(27, 31, 56, 46, 'C'); g.pave(46, 20, 53, 20); g.pave(46, 21, 46, 27)
    g.part('portal', 8, 8); g.set(9, 9, g.S.names['portal'][1][1], 0); NS['tunnel'] = (9, 9)
    # ---- north side: HELIX towers and the gym
    g.tower(14, 6, 5, 1, 4); g.tower(21, 2, 11, 2, 7, logo=True); g.tower(34, 5, 5, 1, 5)
    NS['gym'] = g.gym(43, 8)
    # ---- market street
    g.prim(12, 22, [list(range(a, a + 5)) for a in (0x199, 0x1a1, 0x1a9, 0x1b1, 0x1b9)]); NS['pc'] = (14, 26)
    g.prim(18, 23, [list(range(a, a + 4)) for a in (0x161, 0x169, 0x171)] + [[0x179, 0x17a, 0x1bb, 0x17c]]); NS['mart'] = (20, 26)
    g.house(28, 22, 'SsDSs', 2, [(1, 'sign_shop')]); g.house(33, 23, 'XxXx.', 1); g.house(38, 22, 'SsD.', 2, [(0, 'sign_cafe')])
    # ---- the old shrine garden, walled in
    g.green(47, 21, 53, 27)
    md.crystal(g, 48, 22)
    for x in range(47, 54): g.block(x, 27, [[0x32]])
    for y in range(22, 27): g.block(53, y, [[0x32]])
    for y in range(22, 27): g.block(47, y, [[0x32]])
    for x in range(47, 54): g.block(x, 21, [[0x32]])
    # ---- houses
    NS['h1'], NS['h2'], NS['h3'] = g.house(11, 33, '.D.w', 2)[0], g.house(15, 33, 'w.D.', 2)[0], g.house(19, 34, '.Dw', 1)[0]
    # ---- harbor: warehouses, container yard, hidden hatch, crane, freighter
    g.warehouse(29, 32, 9, 'wH.L.wH.w'.replace('wH.w', 'wH.')); g.warehouse(44, 32, 10, '.wL.H.H.w')
    P = g.part
    for x in range(38, 44): g.thing('fencec', (x, 32))
    P('hatch', 41, 34, coll=0); NS['hatch'] = (41, 34)
    g.thing('cratec', (40, 34), (42, 34), (40, 33), (42, 33)); g.thing('barrelc', (41, 33))
    for name, x, y in (('box_red2', 37, 37), ('box_teal', 40, 38), ('box_plum2', 28, 40), ('box_teal2', 34, 42), ('box_red', 44, 40), ('box_plum', 39, 42), ('box_red', 31, 41), ('box_plum', 43, 43)): P(name, x, y)
    g.thing('cratec', (31, 38), (32, 38), (47, 40), (38, 44)); g.thing('barrelc', (37, 42), (48, 37), (28, 38), (42, 43)); g.thing('bollardc', *[(x, 45) for x in (28, 33, 38, 43, 48)])
    g.haz += [(x, 38) for x in range(50, 55)] + [(x, 45) for x in range(50, 55)]
    g.crane(47, 60, 39, 44, (50, 55), 58)
    P('ship', 30, 48)
    # ---- wooden fishing pier
    for y in range(43, 51): g.block(15, y, [[0x1c5, 0x1c6, 0x1c7]], 0)
    # ---- lamps and HELIX banners along the pavements
    for x, y, q in [(13, 16, 0), (20, 16, 1), (33, 16, 1), (40, 16, 0), (53, 16, 1), (17, 27, 1), (24, 0, 0), (35, 27, 0), (42, 27, 1), (11, 38, 0), (22, 38, 1), (18, 38, 0), (30, 31, 0), (52, 31, 1), (43, 31, 0)]:
        if y: g.lamp(x, y, bool(q), not q)
    g.wet += [(28, 18), (31, 28), (21, 40), (24, 34), (9, 25), (48, 19)]
    g.dash += [(x, y) for y in (18, 29) for x in range(9, 54) if x % 2 and not (22 < x < 27 or 42 < x < 46 or x < 12)]
    # ---- woods and rocks
    g.forest(lambda x, y: x < 8 and y < 43 or x > 53 and y < 31 or x < 8 and y < 44, 0, 0)
    for x, y in ((3, 50), (24, 49), (8, 53), (45, 57), (58, 44), (59, 12), (58, 27)): g.block(x, y, md.SEAROCKS[0])
    for x, y in ((11, 49), (20, 53), (5, 56), (59, 37), (45, 50), (59, 20), (28, 56), (60, 50)): g.block(x, y, md.SEAROCKS[2])
    return g


# ================================================================ the road (colours of Drakeshire: the two maps touch)
RS = dict(biker=(27, 12), cue=(25, 24), ace=(33, 36), biker2=(39, 44), hiker=(20, 6), girl=(14, 6), guard=(12, 48), guard2=(16, 49), angler=(41, 35), runaway=(26, 50),
          ball_cut=(11, 14), ball_bold=(43, 51), ball_surf=(44, 14), h1=(36, 9), h2=(9, 32), h3=(43, 40), cut=(7, 10), boulder=(39, 51))


def wall(g, x, y, hz, tile, reach=5):
    """close the gap round (x, y) with single bushes / rocks up to the next solid thing"""
    dx, dy = (1, 0) if hz else (0, 1)
    for s in (-1, 1):
        for n in range(1, reach + 1):
            X, Y = x + s * n * dx, y + s * n * dy
            if not (0 <= X < g.w and 0 <= Y < g.h) or (X, Y) in g.fix or g.g[Y][X] in 'BbKkW': break
            if g.g[Y][X] in 'Aa': g.solid.add((X, Y)); continue
            g.g[Y][X] = 'g'; g.block(X, Y, [[tile]])
    g.g[y][x] = 'g'


def road():
    W, H = 56, 60; S = RS
    g = md.Map(W, H, 61, seed=6); g.name = ROAD
    south = lambda x: 27 if x < 12 else 28 if x < 28 else 27 if x < 40 else 26
    def east(y): return 43 if y < 7 else 42 if y < 13 else 41 if y < 21 else 40
    for y in range(H):
        for x in range(W):
            k = 2 if x <= east(y) and y <= south(x) else 1 if x <= east(max(y - 1, 0)) + 1 and y <= south(min(x, 40)) + 1 else 0
            g.lv[y, x] = k; g.floor[y, x] = k == 2
    # ---- sea: east and south
    coast = lambda y: 56 if y < 3 else 48 if y < 6 else 48 if y < 12 else 46 if y < 20 else 47 if y < 30 else 46 if y < 36 else 47 if y < 40 else 48 if y < 50 else 46 if y < 53 else 41
    for y in range(H):
        for x in range(W):
            if x >= coast(y) or y >= round(56.6 + 1.1 * math.sin(x / 4.1) + .8 * math.sin(x / 2.3 + 1) - x / 28): g.g[y][x] = 'W'
    # ---- the massif with the tunnel
    for k, (x0, y0, x1, y1) in enumerate([(0, 36, 23, 46), (0, 37, 21, 45), (0, 38, 18, 44), (0, 39, 14, 43)], 1): g.lv[y0:y1 + 1, x0:x1 + 1] = np.maximum(g.lv[y0:y1 + 1, x0:x1 + 1], k)
    g.lv[46, 18:24] = 0; g.lv[45, 20:24] = 0; g.lv[46:48, 0:7] = 1
    # ---- brook: spring on the heights, fall, pool, out to sea
    g.blob(34, 14.6, 4.6, 3.3, 'W', 21, .12, 'g'); g.rect(33, 17, 35, 20, 'W'); g.rect(34, 19, 36, 22, 'W'); g.rect(33, 22, 35, 27, 'W'); g.blob(34, 31, 4.2, 1.9, 'W', 5, .12, 'g'); g.rect(36, 30, 41, 32, 'W'); g.rect(40, 31, 48, 33, 'W')
    g.smooth('W')
    # ---- the road and its side paths
    main = [(20, 0), (20, 6), (25, 11), (26, 15), (24, 21), (18, 24), (17, 28)]
    low = [(17, 30), (19, 33), (28, 36), (35, 38), (37, 42), (36, 47), (28, 49), (16, 49), (11, 48)]
    g.road(main, 'p', 3, 'g'); g.road(low, 'p', 3, 'g')
    g.rect(20, 0, 22, 3, 'p'); g.rect(17, 26, 18, 28, 'p'); g.rect(17, 30, 18, 33, 'p')
    g.road([(20, 5), (14, 4), (9, 6)], 'p', 2, 'g'); g.road([(37, 41), (43, 42)], 'p', 2, 'g'); g.road([(9, 6), (7, 7)], 'p', 2, 'g')
    g.smooth('p', 'g'); g.tidy_edges()
    # ---- bridge over the brook on the heights
    g.stairs(17, 18, 28, 29); g.waterfall(33, 27, 28); g.cave(12, 46)
    for a in [(29.5, 7, 3.4, 2.4), (9.5, 32, 3, 1.8), (43, 41, 2, 2.4), (23, 52.6, 3.6, 1.3)]: g.blob(*a, 'l', int(a[0]), .13, 'g')
    for a in [(32, 11, 3.2, 1.8), (12, 21, 3.4, 2.2), (29, 23, 2.4, 2), (24, 39.5, 2.6, 1.8), (30, 43, 3, 2.2), (12, 32, 2.6, 1.6), (32, 53, 3, 1.2)]: g.blob(*a, 't', int(a[0]), .13, 'g')
    g.smooth('tl', 'g')
    for v in S.values(): g.reserve(*[(v[0] + i, v[1] + j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])
    g.reserve(*[(x, y) for x in range(9, 18) for y in range(47, 50)], *[(x, y) for x in range(15, 21) for y in range(25, 34)])
    # ---- signs, fences, wreck of a wagon, checkpoint
    g.block(24, 3, [[0x4b]]); g.reserve((24, 4)); g.block(15, 47, [[0x4b]])
    g.block(7, 47, [[0x66, 0x66, 0x66]]) if g.lv[47, 9] == 0 and g.lv[47, 7] == 0 else None
    g.block(8, 50, [[0x2b3, 0x2b3]]); g.block(18, 47, [[0x2b3]]); g.block(19, 47, [[0x2b3]]); g.block(19, 48, [[0x2b3]])
    # ---- woods
    near = md.near
    lines = [(near(main), 3.8), (near(low), 3.8), (near([(20, 6), (14, 5), (8, 7)]), 2.4), (near([(7, 8), (7, 12)]), 1.6), (near([(38, 41), (43, 42)]), 2.6), (near([(36, 48), (43, 52)]), 1.8), (near([(19, 32), (9, 32.5)]), 2.4), (near([(45, 4), (43, 28)]), 1.6)]
    rooms = [(30, 8, 6, 4), (8, 13.5, 4.6, 2.9), (12, 21, 4.4, 3), (29, 23, 4, 3), (34, 17, 6, 5), (43, 41, 3, 3.6), (43, 51, 3, 2.4), (28, 41, 6, 4), (23, 53, 6, 2.6), (40, 36, 4, 1.8), (10, 32, 3.6, 2.6), (9, 6, 3, 2)]
    clear = lambda x, y: any(f(x, y) < r for f, r in lines) or any(((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1 for a, b, c, d in rooms)
    for y in range(H):                                      # the strip under the sea cliff stays open
        for x in range(42, 47):
            if 3 < y < 30: g.held.add((x, y)) if g.lv[y, x] == 0 and x in (45, 46) else None
    g.late = [(S['cut'], 1, 0x32), (S['boulder'], 0, 0x39)]
    g.forest(lambda x, y: not clear(x, y))
    # the two gates: a short row of bushes / rocks from the gap to the next tree on either side
    for (x, y), hz, t in g.late: wall(g, x, y, hz, t)
    g.scatter([0x3a, 0x39, 0x32, 0x3a], 30, 8, 'g', gap=4, where=clear)
    r = random.Random(3)
    g.props([[[0x110, 0x111], [0x118, 0x119]], [[0x1cd, 0x1ce], [0x1d5, 0x1d6]]], 16, 7, 'W', gap=5, margin=1, where=lambda x, y: x > 47 or y > 56)
    return g, clear


# ================================================================ rooms (set 99)
class Room:
    """rows of letters -> blocks. '#' wall, ' ' nothing, '.' floor; other letters: marks (self.at) or furniture (see use)"""
    FRONT = {'gym': ['gym_front'], 'cel': ['cel_up', 'cel_front'], 'tun': ['tun_up', 'tun_front']}
    sec = 99

    def __init__(self, S, style, rows, use={}):
        self.S, self.style = S, style
        self.w, self.h = max(map(len, rows)), len(rows)
        self.r = [list(q.ljust(self.w, '#')) for q in rows]
        self.at = {}
        self.over = {}
        for y, q in enumerate(self.r):
            for x, c in enumerate(q):
                if c not in '# ':
                    self.at.setdefault(c, []).append((x, y))
        self.use = use

    def wall(self, x, y): return not (0 <= x < self.w and 0 <= y < self.h) or self.r[y][x] in '# '

    def top(self, x, y):
        """part of the wall's top (not its front)"""
        return self.wall(x, y) and all(self.wall(x, y + k + 1) for k in range(len(self.FRONT[self.style])))

    def part(self, name, x, y, coll=1):
        for j, q in enumerate(self.S.names[name]):
            for i, m in enumerate(q): self.over[(x + i, y + j)] = (m, coll)

    def build(self):
        S, st = self.S, self.style; n = S.names; b = np.zeros((self.h, self.w), int); F = self.FRONT[st]
        for y in range(self.h):
            for x in range(self.w):
                if not self.wall(x, y):
                    v = 0x3000 | n[('gym' if st == 'gym' else st) + ('_shade' if self.wall(x, y - 1) else '_floor')][0][0]
                elif not self.top(x, y):
                    d = next(k for k in range(len(F)) if not self.wall(x, y + k + 1))          # 0 = lowest row
                    v = 0x400 | n[F[len(F) - 1 - d]][0][0]
                else:
                    o = lambda i, j: not self.top(x + i, y + j) and 0 <= x + i < self.w and 0 <= y + j < self.h
                    mask = ''.join(c for c, i, j in (('n', 0, -1), ('s', 0, 1), ('w', -1, 0), ('e', 1, 0)) if o(i, j))
                    mask += ''.join(c for c, i, j, a, d in (('1', -1, -1, 'n', 'w'), ('2', 1, -1, 'n', 'e'), ('3', -1, 1, 's', 'w'), ('4', 1, 1, 's', 'e')) if o(i, j) and a not in mask and d not in mask)
                    k = 'rim_%s_%s' % (st, mask)
                    if k not in n: S.add(k, nt.rim_art(st, mask), nt.STYLE[st][0])
                    v = 0x400 | n[k][0][0]
                b[y, x] = v
        for (x, y), (m, coll) in self.over.items(): b[y, x] = m | (coll << 10) | (0 if coll else 0x3000)
        return b, []


GYM = """
#######################
#######################
#####.............#####
#####P...........P#####
#####.............#####
#####.............#####
#####.............#####
#####P...........P#####
#####.............#####
###########T###########
###########a###########
##.....#.......#.....##
##.P...#...a...#...P.##
##..b..b..P.P..b.....##
##.....#...X...#..a..##
###b########C##########
###.###################
##.....#.a...b.#.....##
##.b.P.#...P...#.P.b.##
##....#a.......a......#
##X....#.b...a.#....X##
##.C.a.#...P...#.a.C.##
##.....#.......#.....##
####a#############b####
####.#############.####
##...................##
##.P...a.......b...P.##
##...................##
##..P.....P.P.....P..##
##........MMM........##
#######################
""".strip('\n').split('\n')
GYM[15] = '###b###################'; GYM[19] = '##.....a.......a.....##'
GYM[14] = '##.....#...X...#..a..##'; GYM[21] = '##...a.#...P...#.a...##'


def gym_room(S):
    g = Room(S, 'gym', GYM)
    n = S.names
    for l, name in (('a', 'spot_a1'), ('b', 'spot_b0'), ('X', 'switch_a'), ('P', 'gym_pillar'), ('M', 'gym_mat')):
        for x, y in g.at[l]: g.part(name, x, y, int(l in 'XP'))
    x0, y0, x1, y1 = 8, 3, 14, 7                                       # the stage: nine pieces stretched, moon in the middle
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g.over[(x, y)] = (n['stage'][0 if y == y0 else 2 if y == y1 else 1][0 if x == x0 else 2 if x == x1 else 1], 0)
    g.part('moon0', 10, 4, 0); g.moon = (10, 4)
    return g


def gym_solve(g, people):
    """walk + switches, lights are walls: can the stage be reached, and how many switches does it take?"""
    A, B, X = (set(g.at[k]) for k in 'abX')
    solid = {(x, y) for y in range(g.h) for x in range(g.w) if g.wall(x, y)} | set(g.at['P']) | X | set(people)
    start = (g.at['M'][1], 0); D = {start: 0}; todo = [start]
    while todo:                                                     # 0-1 search by number of switches
        (p, s) = todo.pop(0); d = D[(p, s)]
        for i, j in gen4map.N4:
            q = (p[0] + i, p[1] + j)
            if q in X and D.get((p, 1 - s), 99) > d + 1: D[(p, 1 - s)] = d + 1; todo.append((p, 1 - s))
            if q in solid or q in (B if s else A) or not (0 <= q[0] < g.w and 0 <= q[1] < g.h): continue
            if D.get((q, s), 99) > d: D[(q, s)] = d; todo.insert(0, (q, s))
    return D


CELLAR = """
###################
###################
###################
#U.......##.......#
#........##.......#
#........##.......#
#.................#
#.................#
#........##.......#
#........##.......#
#........##.......#
###################
""".strip('\n').split('\n')


def cellar_room(S):
    g = Room(S, 'cel', CELLAR); p = g.part
    p('cel_stairs', 1, 3, 0); p('cel_lamp', 4, 1); p('tide', 6, 1); p('radio', 12, 1); p('cel_lamp', 15, 1)
    p('rug', 3, 6, 0); p('table', 3, 8)
    for x in (11, 13, 15): p('bunk', x, 9)
    p('cel_crate', 8, 3); p('cel_crate', 8, 4); p('cel_barrel', 1, 10); p('cel_barrel', 17, 3); p('cel_crate', 17, 4); p('cel_barrel', 8, 10); p('cel_crate', 11, 5)
    p('cel_lamp', 8, 6) if 0 else None
    return g


TUNPLAN = """
########################################
########################################
########################################
#####...............................####
####.................................###
###..................................###
###..................................###
###..................................###
###..................................###
###..................................###
###......#############......############
###......#############......############
###......#############......############
###......####.......##......############
###......####.......##......############
###......####..........................#
###......####..........................#
###......####..........................#
###......#####.........................#
###......######......................###
####....#########################....###
####.MM.#########################.MM.###
########################################
""".strip('\n').split('\n')


def tunnel_room(S):
    g = Room(S, 'tun', TUNPLAN); p = g.part; r = random.Random(3)
    for x in range(7, 36):
        if not g.wall(x, 7) and x % 2: p('tun_line', x, 7, 0)
    for y in range(9, 20): p('tun_vline', 6, y, 0)
    for x, y in g.at['M']: p('tun_mat', x, y, 0)
    for x in (6, 13, 20, 27, 33): p('tun_lamp', x, 1); [g.over.__setitem__((x + i, 3), (g.over[(x + i, 3)][0], 0)) for i in range(3)]
    p('tun_lamp', 15, 11); [g.over.__setitem__((15 + i, 13), (g.over[(15 + i, 13)][0], 0)) for i in range(3)]
    p('tun_lamp', 32, 13); [g.over.__setitem__((32 + i, 15), (g.over[(32 + i, 15)][0], 0)) for i in range(3)]
    for x, y in ((27, 9), (24, 9), (4, 12), (22, 18), (31, 16)): p('barrier', x, y)
    for x, y in ((26, 9), (23, 8), (7, 16), (21, 18), (30, 16), (14, 17), (36, 9)): p('cone', x, y)
    return g


# ================================================================ putting the new tile sets into the game
def install(n, biome, ts):
    """like import_tiles.main(), for one of our own sets (its behaviours are the game's numbers already)"""
    import struct
    refs._s[n] = ts; it = import_tiles
    name = 'G4' + refs.SECS[n]; d = 'data/tilesets/secondary/g4_' + refs.SECS[n].lower()
    f = {k: open('src/data/tilesets/%s.h' % k).read() for k in ('graphics', 'metatiles', 'headers')}
    os.makedirs(d, exist_ok=True)
    it.tiles(d + '/tiles.png', ts)
    open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in ts.meta))
    open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % ts.count, *ts.attr))
    if 'gTilesetTiles_%s[]' % name not in f['graphics']: f['graphics'] += it.TILE % (name, d)
    if 'gMetatiles_%s[]' % name not in f['metatiles']: f['metatiles'] += it.META % (name, d, name, d)
    def palettes(sym, folder, pals, base, second):
        os.makedirs(folder, exist_ok=True)
        for i in range(16): it.pal('%s/%02d.pal' % (folder, i), pals[i] if i < 13 else [(0, 0, 0)] * 16)
        if 'gTilesetPalettes_%s[]' % sym not in f['graphics']:
            f['graphics'] += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (sym, ''.join('    INCGFX_U16("%s/%02d.pal", ".gbapal"),\n' % (folder, i) for i in range(16)))
        if 'gTileset_%s =' % sym not in f['headers']: f['headers'] += it.HEAD % ((sym, 'TRUE' if second else 'FALSE', base, sym, base, base) + (('NULL' if second else it.CALLBACK,) if hasattr(it, 'CALLBACK') else ()))    # moving water, if the animations are in
    if biome:
        fn = biomes.ALL[biome]
        palettes('G4Main' + biome, 'data/tilesets/primary/g4_main%s/palettes' % biome.lower(), [[fn(p, i, c) for i, c in enumerate(r)] for p, r in enumerate(refs.P.pals)], 'G4Main', False)
    palettes(name + biome, d + biome.lower() + '/palettes', ts.pals, name, True)
    for k, t in f.items(): open('src/data/tilesets/%s.h' % k, 'w').write(t)
    refs._img.clear()


FLAGS = ['FLAG_GOT_TM_FROM_TYLER', 'FLAG_ITEM_DUSK_ROAD_GROVE', 'FLAG_ITEM_DUSK_ROAD_POINT', 'FLAG_ITEM_DUSK_ROAD_COVE', 'FLAG_ITEM_NIGHTFALL_ISLET', 'FLAG_NIGHTFALL_FOUND_RADIO_PART',
         'FLAG_NIGHTFALL_RADIO_DONE', 'FLAG_ITEM_NIGHTFALL_GYM']


def flags():
    p = 'include/constants/flags_frlg.h'; t = open(p).read()
    head = '// Shining Helix gym8 (made by dev_scripts/gen4/maps_gym8.py)\n'
    t = re.sub(re.escape(head) + r'(#define .*\n)+', '', t)
    block = head + ''.join('#define %-40s FLAG_0x%03X\n' % (f, 0x370 + i) for i, f in enumerate(FLAGS))
    a = '// Shining Helix\n#include "constants/flags_helix.h"\n'
    assert a in t; open(p, 'w').write(t.replace(a, block + a))


# ================================================================ people, items, words
F, W_, R_, L_, U, A_ = ('MOVEMENT_TYPE_' + k for k in ('FACE_DOWN', 'WANDER_AROUND', 'FACE_RIGHT', 'FACE_LEFT', 'FACE_UP', 'LOOK_AROUND'))
G = 'OBJ_EVENT_GFX_'
HF = 'FLAG_HIDDEN_ITEM_'
INSIDE = 'gMapGroup_IndoorTidemark'


def stub(name):
    """the drawing helpers may ask where the people of a map stand: give a new map an empty file first"""
    p = 'data/maps/%s/map.json' % name
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump({'object_events': [], 'warp_events': [], 'bg_events': [], 'coord_events': []}, open(p, 'w'))


def road_data():
    P = ROAD; E = P + '_EventScript_'; S = RS
    stub(P); g, _ = road()
    objs = [trainer(G + 'BIKER', *S['biker'], E + 'Jaxon', L_, 4), trainer(G + 'BALDING_MAN', *S['cue'], E + 'Corey', F, 3),
            trainer(G + 'BIKER', *S['ace'], E + 'Lao', L_, 4), trainer(G + 'BIKER', *S['biker2'], E + 'Ruben', L_, 4),
            obj(G + 'HIKER', *S['hiker'], E + 'Hiker', R_), obj(G + 'LITTLE_GIRL_FRLG', *S['girl'], E + 'Girl', A_),
            obj(G + 'ROCKET_M', *S['guard'], E + 'Guard', R_), obj(G + 'ROCKET_F', *S['guard2'], E + 'Guard2', L_),
            obj(G + 'FISHER', *S['angler'], E + 'Angler', U), obj(G + 'GENTLEMAN_FRLG', *S['runaway'], E + 'Runaway', U),
            item_ball(*S['ball_cut'], E + 'ItemGrove', FLAGS[1]), item_ball(*S['ball_bold'], E + 'ItemPoint', FLAGS[2]), item_ball(*S['ball_surf'], E + 'ItemCove', FLAGS[3])]
    signs = [sign(24, 3, E + 'RoadSign'), sign(15, 47, E + 'TunnelSign'), hidden(*S['h1'], 'ITEM_PP_MAX', HF + 'SSANNE_B1F_CORRIDOR_HYPER_POTION'),
             hidden(*S['h2'], 'ITEM_FULL_RESTORE', HF + 'SAFARI_ZONE_WEST_REVIVE'), hidden(*S['h3'], 'ITEM_BIG_PEARL', HF + 'SAFARI_ZONE_CENTER_LEAF_STONE')]
    for t, team in (('BIKER_JAXON', [('Weezing', 58), ('Garbodor', 58), ('Toxtricity', 59)]), ('CUE_BALL_COREY', [('Scrafty', 58), ('Machamp', 59)]),
                    ('BIKER_LAO', [('Umbreon', 59), ('Mienshao', 59), ('Pelipper', 59)]), ('BIKER_RUBEN', [('Revavroom', 59), ('Skuntank', 60)])):
        set_party('TRAINER_' + t, team)
    script = (P + '_MapScripts::\n\t.byte 0\n\n'
        + npc_block(P, 'RoadSign', '%s/North: DRAKESHIRE/South: %s' % (ROAD_NAME, TOWN), 'MSGBOX_SIGN')
        + npc_block(P, 'TunnelSign', '%s/HELIX toll road. Keep moving.|Somebody scratched below it:/“Look for the tide.”' % TUN_NAME, 'MSGBOX_SIGN')
        + npc_block(P, 'Hiker', 'Two years ago this road was/full of families.|Now it\'s bikers and HELIX/trucks. Watch your step.')
        + npc_block(P, 'Girl', 'There\'s a secret grove right/behind those bushes!|You need something sharp to/get in. I\'m too small.')
        + npc_block(P, 'Guard', 'State your business in/%s!|…Shopping? Good answer. HELIX/shops are the only shops.' % TOWN)
        + npc_block(P, 'Guard2', 'My shift ended six hours ago.|HELIX says tired people don\'t/ask questions. Yawn…')
        + npc_block(P, 'Angler', 'This brook runs into the sea.|If you SURF out there, turn/north. There\'s a quiet beach/under the cliffs.')
        + npc_block(P, 'Runaway', 'I used to own a bakery in/%s.|HELIX doubled the rent until/I gave them the keys.|If you go there, be kind to/people. They\'re worn out.' % TOWN)
        + trainer_block(P, 'Jaxon', 'TRAINER_BIKER_JAXON', 'This road\'s ours after dark!/And it\'s always getting dark!', 'My engine stalled…', 'HELIX pays us to scare folks/off. You don\'t look scared.')
        + trainer_block(P, 'Corey', 'TRAINER_CUE_BALL_COREY', 'Nobody walks past my rock!', 'You rolled right over me!', 'There\'s a boulder down by the/shore I can\'t move. Can you?')
        + trainer_block(P, 'Lao', 'TRAINER_BIKER_LAO', 'I train here for the last gym./Help me warm up!', 'And I thought I was ready…', 'I got lost in that gym twice./The lights catch everyone.')
        + trainer_block(P, 'Ruben', 'TRAINER_BIKER_RUBEN', 'Toll time! Pay with a battle!', 'I\'m broke!', 'The tunnel\'s just west. Don\'t/breathe the truck fumes.')
        + md.s_block(P, 'ItemGrove', 'ITEM_DUSK_STONE') + md.s_block(P, 'ItemPoint', 'ITEM_RAZOR_CLAW') + md.s_block(P, 'ItemCove', 'ITEM_PEARL_STRING'))
    b, bad = g4data.new_map(P, RID, g, 'Autumn', 'MUS_RG_ROUTE11', 'MAP_TYPE_ROUTE', SEC_ROAD, objs + [cut_tree(*S['cut']), boulder(*S['boulder'])],
                            [warp(12, 46, NID, 0)], signs, script, 'Drakeshire', [{'map': 'MAP_DRAKESHIRE', 'offset': -10, 'direction': 'up'}], border=g4data.SEA)
    set_encounters(RID, 's' + P, land_mons={'encounter_rate': 18, 'mons': mons(
        [('MIGHTYENA', 56, 58), ('WEEZING', 56, 58), ('MURKROW', 56, 58), ('LIEPARD', 56, 58), ('SKUNTANK', 57, 59), ('GOLBAT', 57, 59), ('THIEVUL', 57, 59), ('GRAFAIAI', 57, 59),
         ('HOUNDOOM', 58, 60), ('SCRAFTY', 58, 60), ('ABSOL', 59, 61), ('HONCHKROW', 59, 61)])},
        water_mons={'encounter_rate': 4, 'mons': mons([('WINGULL', 52, 56), ('TENTACOOL', 52, 56), ('PELIPPER', 55, 59), ('TENTACRUEL', 55, 59), ('SHARPEDO', 57, 60)])})
    md.gates(P, b, (21, 0), [('grove behind the Cut tree', S['ball_cut'], [S['cut']]), ('point behind the boulder', S['ball_bold'], [S['boulder']]), ('tunnel without gates', (12, 47), [S['cut'], S['boulder']])])


def city_data():
    P = T; E = P + '_EventScript_'
    stub(P); g = city()
    I = lambda n: TID + '_' + n
    warps = [warp(*NS['pc'], I('POKEMON_CENTER_1F'), 0), warp(*NS['mart'], I('MART'), 0), warp(*NS['gym'], I('GYM'), 1), warp(*NS['h1'], I('HOUSE1'), 0),
             warp(*NS['h2'], I('HOUSE2'), 0), warp(*NS['h3'], I('HOUSE3'), 0), warp(*NS['hatch'], I('CELLAR'), 0), warp(*NS['tunnel'], NID, 2)]
    for x, y in ((12, 16), (42, 16), (27, 20), (46, 20), (28, 31)): g.thing('signc' if g.k[y][x] == 'C' else 'sign', (x, y))
    objs = [obj(G + 'ROCKET_M', 26, 16, E + 'TowerGuard', F), obj(G + 'ROCKET_F', 28, 16, E + 'TowerGuard2', F), obj(G + 'ROCKET_M', 34, 19, E + 'Patrol', W_, rx=4, ry=0),
            obj(G + 'ROCKET_M', 49, 36 + 1, E + 'DockGuard', F), obj(G + 'WORKER_M', 33, 39, E + 'Docker', L_), obj(G + 'WORKER_F', 47, 43, E + 'Docker2', W_, rx=1, ry=1),
            obj(G + 'SAILOR_FRLG', 40, 46, E + 'Sailor', F), obj(G + 'OLD_WOMAN_FRLG', 50, 28, E + 'ShrineLady', U), obj(G + 'LITTLE_BOY_FRLG', 44, 24, E + 'Boy', A_),
            obj(G + 'WOMAN_1_FRLG', 32, 27, E + 'Shopper', L_), obj(G + 'BALDING_MAN', 39, 27, E + 'CafeMan', F), obj(G + 'FAT_MAN_FRLG', 24, 24, E + 'Sleepy', A_),
            obj(G + 'BEAUTY_FRLG', 17, 19, E + 'Office', W_, rx=2, ry=1), obj(G + 'FISHER', 16, 50, E + 'Fisher', F), obj(G + 'OLD_MAN_1', 14, 40, E + 'OldMan', U),
            obj(G + 'COOLTRAINER_M', 45, 17, E + 'Challenger', U), obj(G + 'WOMAN_3_FRLG', 9, 34, E + 'Whisper', R_),
            item_ball(37, 45, E + 'RadioPart', FLAGS[5]), item_ball(53, 54, E + 'ItemIslet', FLAGS[4])]
    signs = [sign(12, 16, E + 'TownSign'), sign(42, 16, E + 'GymSign'), sign(27, 20, E + 'ShopSign'), sign(46, 20, E + 'ShrineSign'), sign(28, 31, E + 'DockSign'),
             sign(30, 26, E + 'ShopDoor'), sign(40, 26, E + 'CafeDoor'), sign(34, 26, E + 'Boards'),
             hidden(56, 34, 'ITEM_RARE_CANDY', HF + 'SSANNE_KITCHEN_PECHA_BERRY'), hidden(20, 45, 'ITEM_PEARL_STRING', HF + 'SSANNE_KITCHEN_CHERI_BERRY'), hidden(40, 11, 'ITEM_MAX_REVIVE', HF + 'SSANNE_KITCHEN_CHESTO_BERRY')]
    script = (P + '_MapScripts::\n\t.byte 0\n\n'
        + npc_block(P, 'TownSign', '%s CITY/A HELIX COMMUNITY|Under it, scratched out:/“Harbor of a thousand lamps.”' % TOWN, 'MSGBOX_SIGN')
        + npc_block(P, 'GymSign', '%s CITY POKéMON GYM/LEADER: ???|Stay out of the light.' % TOWN, 'MSGBOX_SIGN')
        + npc_block(P, 'ShopSign', 'HELIX MARKET STREET/One owner. One price. Ours.', 'MSGBOX_SIGN')
        + npc_block(P, 'ShrineSign', 'OLD TIDE SHRINE/Closed by order of HELIX.|People still leave flowers at/the hedge.', 'MSGBOX_SIGN')
        + npc_block(P, 'DockSign', 'HELIX DOCKS/Workers only. No resting.', 'MSGBOX_SIGN')
        + npc_block(P, 'ShopDoor', 'It\'s locked. A note says:|“HELIX members shop first./Everyone else: tomorrow.”', 'MSGBOX_SIGN')
        + npc_block(P, 'CafeDoor', 'CAFE/One cup per worker per shift.', 'MSGBOX_SIGN')
        + npc_block(P, 'Boards', 'The windows are boarded up.|A faded sign says BAKERY.', 'MSGBOX_SIGN')
        + npc_block(P, 'TowerGuard', 'HELIX TOWER is closed to/visitors. Smile and move on.')
        + npc_block(P, 'TowerGuard2', 'Every town on the mainland/flies our banner now.|Two years. That\'s all it took.')
        + npc_block(P, 'Patrol', 'No standing around! Standing/around costs 50 a minute.|…I don\'t make the rules.')
        + npc_block(P, 'DockGuard', 'These crates hold shinies for/rich folks. Hands off!')
        + npc_block(P, 'Docker', 'Load, unload, load, unload.|I haven\'t seen the sun since/I signed that contract.')
        + npc_block(P, 'Docker2', 'Psst. A grunt dropped some/shiny gadget by the bollards,/at the edge of the dock.|I didn\'t see it. You didn\'t/hear it.')
        + npc_block(P, 'Sailor', 'This freighter sails at dawn./It never says where to.|Whole crews come back pale/and won\'t say a word.')
        + npc_block(P, 'ShrineLady', 'We prayed to LUGIA here, for/safe boats and calm seas.|HELIX locked the garden. They/can\'t lock up a prayer.')
        + npc_block(P, 'Boy', 'I\'m counting the lit windows/in the tower.|They never, ever turn off.')
        + npc_block(P, 'Shopper', 'I\'ve been in line since noon.|The POTIONS cost triple, but/where else can I go?')
        + npc_block(P, 'CafeMan', 'Zzz… huh? Third shift already?')
        + npc_block(P, 'Sleepy', 'Everyone here has two jobs./Both of them are HELIX.')
        + npc_block(P, 'Office', 'The new GYM LEADER? Nobody has/seen a face. Not even HELIX.|All I know is that HELIX hates/whoever it is. Ha!')
        + npc_block(P, 'Fisher', 'The islet out there is the/only place with no cameras.|You\'d have to SURF, though.')
        + npc_block(P, 'OldMan', 'These three houses are all/that\'s left of the old town.|They keep offering me money./I keep my front door.')
        + npc_block(P, 'Challenger', 'I got caught by a spotlight/and thrown out. Again!|Flip a switch and the YELLOW/and BLUE lights trade places.')
        + npc_block(P, 'Whisper', 'Are you a friend of the tide?|Then look behind the red boxes/on the dock, between the two/warehouses. Mind the crates.')
        + md.s_block(P, 'ItemIslet', 'ITEM_ABILITY_CAPSULE')
        + '%(E)sRadioPart::\n\tlock\n\tplayfanfare MUS_RG_OBTAIN_KEY_ITEM\n\tmessage %(P)s_Text_RadioPart\n\twaitfanfare\n\twaitmessage\n\twaitbuttonpress\n\tclosemessage\n\tremoveobject VAR_LAST_TALKED\n\tsetflag %(f)s\n\trelease\n\tend\n\n%(P)s_Text_RadioPart:\n%(t)s\n\n' % dict(
            E=E, P=P, f=FLAGS[5], t=s_('You found a RADIO CRYSTAL/behind the bollard!|It hums very quietly.')))
    b, bad = g4data.new_map(P, TID, g, 'Night', 'MUS_RG_LAVENDER', 'MAP_TYPE_CITY', SEC_TOWN, objs, warps, signs, script, ROAD, None, border=g4data.SEA)
    ts = g.S.finish(biomes.Lit); print('  city tiles:', ts.stat); install(98, 'Night', ts)
    md.gates(P, b, (9, 10), [])
    shmap.set_heal(HEAL, TID, NS['pc'][0], NS['pc'][1] + 1, TID + '_POKEMON_CENTER_1F')
    names, _ = shmap.town_interiors(P, TID, TID, SEC_TOWN, HEAL, (0, 1, 0), P)
    names = names[:2]
    m = 'data/maps/%s_Mart/scripts.inc' % P; t = open(m).read()
    stock = ['ULTRA_BALL', 'DUSK_BALL', 'HYPER_POTION', 'MAX_POTION', 'FULL_RESTORE', 'REVIVE', 'FULL_HEAL', 'MAX_REPEL', 'ESCAPE_ROPE']
    t = re.sub(r'(_Mart_Items::\n)(\t\.2byte ITEM_\w+\n)+', lambda q: q.group(1) + ''.join('\t.2byte ITEM_%s\n' % i for i in stock + ['NONE']), t)
    open(m, 'w').write(t)
    for i, (gfx, text) in enumerate([('OLD_WOMAN_FRLG', 'HELIX buys up every house on/this street.|My grandson works nights at/the dock. He forgot his own/birthday.'),
                                     ('MAN_3', 'I turn the lamp off at nine and/listen at the floor.|Some nights there\'s a radio/humming under the dock.'),
                                     ('LASS_FRLG', 'I tried the gym. It\'s pitch/black in there!|The leader said one thing:/“You\'re better than that. Come/back.”')], 1):
        n = 'House%d' % i; q = '%s_%s' % (P, n)
        names.append(shmap.house(P, n, '%s_HOUSE%d' % (TID, i), TID, 2 + i, SEC_TOWN, 'LAYOUT_THREE_ISLAND_HOUSE1', [obj(G + gfx, 4, 4, q + '_EventScript_Person')],
                                 q + '_MapScripts::\n\t.byte 0\n\n' + npc_block(q, 'Person', text)))
    last = P
    for n in names: shmap.add_to_group(n, INSIDE); shmap.add_script_include(n, last); last = n
    return last


def cellar_data(S, last):
    P = T + '_Cellar'; E = P + '_EventScript_'; g = cellar_room(S)
    objs = [obj(G + 'WOMAN_3_FRLG', 12, 4, E + 'Radio', U), obj(G + 'POLICEMAN', 7, 8, E + 'Detective', L_), obj(G + 'OLD_MAN_1', 5, 4, E + 'Keeper', F),
            obj(G + 'WORKER_M', 14, 8, E + 'Rester', F), obj(G + 'CAMPER_FRLG', 2, 7, E + 'Scout', R_)]
    signs = [sign(6, 2, E + 'Banner'), sign(7, 2, E + 'Banner'), sign(4, 8, E + 'Map'), sign(4, 9, E + 'Map'), sign(5, 9, E + 'Map'), sign(3, 9, E + 'Map')]
    script = (P + '_MapScripts::\n\t.byte 0\n\n'
        + npc_block(P, 'Banner', 'A silver-winged banner hangs/over the waves.|“The tide always comes back.”', 'MSGBOX_SIGN')
        + npc_block(P, 'Map', 'A map of MAREA, full of pins.|Red string leads from the dock/to a volcano island.', 'MSGBOX_SIGN')
        + npc_block(P, 'Detective', 'I hand in my HELIX reports by/day. By night I work here.|We need the CHAMPION and every/GYM LEADER with us before we/move on their island.')
        + npc_block(P, 'Keeper', 'You found us! Good. HELIX/never looks down.|We hide people who ran away/from the labs.')
        + npc_block(P, 'Rester', 'Real sleep. In a real bed./I\'d almost forgotten.')
        + npc_block(P, 'Scout', 'Somebody pays for all of this./Food, beds, boats, everything.|They never give a name. They/just say “Find the island.”')
        + """%(E)sRadio::
	lock
	faceplayer
	goto_if_set %(done)s, %(E)sRadioAfter
	goto_if_set %(found)s, %(E)sRadioThanks
	msgbox %(P)s_Text_RadioAsk
	release
	end

%(E)sRadioThanks::
	msgbox %(P)s_Text_RadioThanks
	giveitem ITEM_ASSAULT_VEST
	goto_if_eq VAR_RESULT, FALSE, %(E)sRadioNoRoom
	setflag %(done)s
	msgbox %(P)s_Text_RadioAfter
	release
	end

%(E)sRadioNoRoom::
	msgbox %(P)s_Text_RadioNoRoom
	release
	end

%(E)sRadioAfter::
	msgbox %(P)s_Text_RadioAfter
	release
	end

""" % dict(E=E, P=P, found=FLAGS[5], done=FLAGS[6])
        + ''.join('%s_Text_Radio%s:\n%s\n\n' % (P, k, s_(t)) for k, t in (
            ('Ask', 'This radio reaches every/island, if I had a crystal.|HELIX took ours. The grunt who/did it walked off along the/dock, by the bollards.'),
            ('Thanks', 'Our RADIO CRYSTAL! Listen…/there! Voices from TIDEMARK!|Take this. We sewed it down/here, one stitch a night.'),
            ('NoRoom', 'Your BAG is full. Make some/room and come back.'),
            ('After', 'TIDEMARK, GLOAMREACH, everyone/is still out there.|We\'re not alone anymore.'))))
    m = g4data.new_map(P, TID + '_CELLAR', g, '', 'MUS_RG_LAVENDER', 'MAP_TYPE_INDOOR', SEC_TOWN, objs, [warp(1, 3, TID, 6)], signs, script, last, None, INSIDE, show=False, border=[[g_void(S)] * 2] * 2)
    return P


def g_void(S): return 0x400 | S.names['void'][0][0]


def tunnel_data(S):
    P = TUN; E = P + '_EventScript_'; g = tunnel_room(S)
    objs = [trainer(G + 'BIKER', 17, 6, E + 'Virgil', L_, 5), trainer(G + 'BALDING_MAN', 30, 8, E + 'Raul', L_, 4), obj(G + 'WORKER_M', 25, 13, E + 'Worker', F),
            obj(G + 'ROCKET_M', 33, 18, E + 'Guard', L_), obj(G + 'OLD_MAN_1', 14, 15, E + 'Hider', R_)]
    signs = [sign(4, 12, E + 'Barrier'), hidden(13, 18 - 1, 'ITEM_MAX_ELIXIR', HF + 'UNDERGROUND_PATH_NORTH_SOUTH_TUNNEL_POTION'), hidden(38, 16, 'ITEM_FULL_HEAL', HF + 'SAFFRON_CITY_COPYCATS_HOUSE_2F_NUGGET')]
    set_party('TRAINER_BIKER_VIRGIL', [('Muk', 60), ('Weezing', 60)]); set_party('TRAINER_CUE_BALL_RAUL', [('Pangoro', 60), ('Obstagoon', 61)])
    script = (P + '_MapScripts::\n\t.byte 0\n\n'
        + npc_block(P, 'Barrier', 'WALL UNDER REPAIR/Since last year.', 'MSGBOX_SIGN')
        + npc_block(P, 'Worker', 'We dug this for the trams. Now/only HELIX trucks may use it.')
        + npc_block(P, 'Guard', '%s is through here.|Lights off means nothing in/that town. Keep walking.' % TOWN)
        + npc_block(P, 'Hider', 'I sleep in this side room. The/guards never check it.|If a woman by the west street/asks about the tide, say yes.')
        + trainer_block(P, 'Virgil', 'TRAINER_BIKER_VIRGIL', 'Hear that echo? That\'s me/winning!', 'That echo was me losing.', 'It\'s loud in here. Good. HELIX/can\'t hear us complain.')
        + trainer_block(P, 'Raul', 'TRAINER_CUE_BALL_RAUL', 'End of the line, kid!', 'End of my line…', 'The gym up ahead beat our whole/gang. In the dark!'))
    g4data.new_map(P, NID, g, '', 'MUS_RG_ROCKET_HIDEOUT', 'MAP_TYPE_UNDERGROUND', SEC_TUN, objs, [warp(5, 21, RID, 0), warp(6, 21, RID, 0), warp(34, 21, TID, 7), warp(35, 21, TID, 7)],
                   signs, script, ROAD, None, INSIDE, border=[[g_void(S)] * 2] * 2)


def gym_data(S, last):
    P = T + '_Gym'; E = P + '_EventScript_'; g = gym_room(S); n = S.names; I = lambda k: n[k][0][0]
    team = [('Berke', 'COOLTRAINER_M', 19, 17, L_, 3, 'TRAINER_COOLTRAINER_BERKE', 'You made it past the first/light. Lucky.', 'Not luck, then.', 'Yellow, blue, yellow, blue…/I see them in my sleep.',
             [('Liepard', 61), ('Drapion', 61)]),
            ('Julie', 'COOLTRAINER_F', 12, 17, F, 4, 'TRAINER_COOLTRAINER_JULIE', 'Shh! Hear that? Neither did I./That\'s how good I am.', 'You heard me coming…', 'DARK types hate BUG, FIGHTING/and FAIRY moves.|I shouldn\'t tell you that.',
             [('Umbreon', 61), ('Honchkrow', 62)]),
            ('Ernest', 'BIKER', 10, 21, U, 3, 'TRAINER_BIKER_ERNEST', 'I quit the road gang for this./Best choice I ever made!', 'Still worth it!', 'The leader took me in when/nobody else would.',
             [('Houndoom', 61), ('Mightyena', 61), ('Skuntank', 61)]),
            ('Leroy', 'COOLTRAINER_M', 4, 20, U, 3, 'TRAINER_COOLTRAINER_LEROY_2', 'The switch behind me? You\'ll/have to earn it.', 'Go on. Flip it.', 'The light you came through is/the one you turn back on.',
             [('Malamar', 62), ('Sharpedo', 62)]),
            ('Michelle', 'COOLTRAINER_F', 5, 11, F, 3, 'TRAINER_COOLTRAINER_MICHELLE_2', 'We train in the dark so HELIX/can\'t watch us.', 'I didn\'t see that coming.', 'Our leader never sleeps. Always/planning something.',
             [('Absol', 62), ('Scrafty', 62)]),
            ('Zeek', 'BLACK_BELT_FRLG', 19, 13, L_, 3, 'TRAINER_CUE_BALL_ZEEK', 'Wrong room! But I\'ll take a/battle!', 'You found the right fight.', 'One last light and you\'re on/the stage. Good luck, kid.',
             [('Incineroar', 63), ('Obstagoon', 63)])]
    lead = dict(gfx=G + 'RIVAL_TYLER', x=11, y=4, tid='TRAINER_LEADER_TYLER', badge_flag='FLAG_BADGE08_GET', badge=BADGE, name='TYLER', tm='ITEM_TM_TAUNT', tm_flag=FLAGS[0],
                intro='TYLER: Surprised? Good.|I sold everything I had to find/the island where they kept you.|Somebody had to blow the doors/open. You\'re welcome, loser.|Now show me those two years/didn\'t break you. No mercy!',
                defeat='TYLER: …Heh. There you are.|I knew HELIX couldn\'t crush/you. That\'s my job.|Take the %s./You earned it.' % BADGE,
                post='TYLER: Get some rest. Then we/finish HELIX.|Together. Don\'t make me say it/twice.',
                tm_text='TAUNT stops a foe from using/anything but attacks.|You\'d know. It always worked/on you.')
    names_ = shmap.gym_map(P, TID + '_GYM', 'LAYOUT_' + TID[4:] + '_GYM', g.w, g.h, TID, 2, SEC_TOWN, lead,
        [(a, G + b, *r) for a, b, *r in team], (13, 27, 'Yo, champ! It\'s dark in here,/so keep your voice down.|The leader is ??? to me, too./I only know the type: DARK!|Glowing lights are watched. If/one catches you, you\'re out.|A switch turns YELLOW lights/off and BLUE lights on. Then/it goes the other way round.',
        'You beat ???! And it was who?!|I should have known that voice!'), door_x=11)
    # ---- lights, switches and the reveal on top of the standard gym
    j = 'data/maps/%s/map.json' % P; m = json.load(open(j))
    V, V2 = 'VAR_TEMP_1', 'VAR_TEMP_2'                     # 0 = yellow lights on, 1 = blue on;  1 = stage lit
    trig = lambda x, y, var, val, sc: {'type': 'trigger', 'x': x, 'y': y, 'elevation': 3, 'var': var, 'var_value': str(val), 'script': sc}
    A, B, X = g.at['a'], g.at['b'], g.at['X']; (sx, sy), = g.at['T']
    m['coord_events'] = [trig(x, y, V, 0, E + 'Caught') for x, y in A] + [trig(x, y, V, 1, E + 'Caught') for x, y in B] + [trig(sx, sy, V2, 0, E + 'StageLights')]
    m['object_events'].append(item_ball(20, 11, E + 'ItemGym', FLAGS[7]))
    m['object_events'][0]['movement_type'] = U
    m['bg_events'] = [sign(x, y, E + 'Switch') for x, y in X]
    m['music'] = 'MUS_RG_GYM'
    setm = lambda cells, k, c=0: ''.join('\tsetmetatile %d, %d, 0x%X, %d\n' % (x, y, I(k), c) for x, y in cells)
    mx, my = g.moon
    moon = ''.join('\tsetmetatile %d, %d, 0x%X, 0\n' % (mx + i, my + k, n['moon1'][k][i]) for k in range(3) for i in range(3))
    q = 'data/maps/%s/scripts.inc' % P; t = open(q).read()
    t = t.replace(P + '_MapScripts::\n\t.byte 0\n', P + '_MapScripts::\n\tmap_script MAP_SCRIPT_ON_LOAD, %sOnLoad\n\tmap_script MAP_SCRIPT_ON_TRANSITION, %sOnTransition\n\t.byte 0\n' % (E, E), 1)
    t += '\n' + (
        E + 'OnTransition::\n\tcall_if_set FLAG_BADGE08_GET, ' + E + 'KeepLit\n\tend\n\n'
        + E + 'KeepLit::\n\tsetvar %s, 1\n\treturn\n\n' % V2
        + E + 'OnLoad::\n\tcall_if_eq %s, 1, %sBlueOn\n\tcall_if_eq %s, 1, %sMoonOn\n\tend\n\n' % (V, E, V2, E)
        + E + 'BlueOn::\n' + setm(A, 'spot_a0') + setm(B, 'spot_b1') + setm(X, 'switch_b', 1) + '\treturn\n\n'
        + E + 'YellowOn::\n' + setm(A, 'spot_a1') + setm(B, 'spot_b0') + setm(X, 'switch_a', 1) + '\treturn\n\n'
        + E + 'MoonOn::\n' + moon + '\treturn\n\n'
        + E + 'Switch::\n\tlockall\n\tplayse SE_SWITCH\n\tgoto_if_eq %s, 0, %sToBlue\n\tsetvar %s, 0\n\tcall %sYellowOn\n\tspecial DrawWholeMapView\n\twaitse\n\tmsgbox %s_Text_Yellow\n\treleaseall\n\tend\n\n' % (V, E, V, E, P)
        + E + 'ToBlue::\n\tsetvar %s, 1\n\tcall %sBlueOn\n\tspecial DrawWholeMapView\n\twaitse\n\tmsgbox %s_Text_Blue\n\treleaseall\n\tend\n\n' % (V, E, P)
        + E + 'Caught::\n\tlockall\n\tplayse SE_PIN\n\tmsgbox %s_Text_Caught\n\tclosemessage\n\twarp %s_GYM, 11, 27\n\twaitstate\n\treleaseall\n\tend\n\n' % (P, TID)
        + E + 'StageLights::\n\tlockall\n\tsetvar %s, 1\n\tmsgbox %s_Text_Voice\n\tclosemessage\n\tdelay 30\n\tplayse SE_SWITCH\n\tcall %sMoonOn\n\tspecial DrawWholeMapView\n\twaitse\n\tdelay 30\n\tapplymovement 1, Common_Movement_FaceDown\n\twaitmovement 0\n\tmsgbox %s_Text_Voice2\n\treleaseall\n\tend\n\n' % (V2, P, E, P)
        + md.s_block(P, 'ItemGym', 'ITEM_BLACK_GLASSES')
        + ''.join('%s_Text_%s:\n%s\n\n' % (P, k, s_(v)) for k, v in (
            ('Yellow', 'Click! The YELLOW lights are on/and the BLUE ones are off.'), ('Blue', 'Click! The BLUE lights are on/and the YELLOW ones are off.'),
            ('Caught', 'The spotlight caught you!|You were marched back to the/door.'),
            ('Voice', '???: Took you long enough.'), ('Voice2', '???: Come up here. I want to/see your face when you lose.'))))
    open(q, 'w').write(t.rstrip('\n') + '\n'); shmap._dump(j, m)
    b, _ = g.build()
    lid = m['layout']; g4data._write(P, lid, b, 99, '', [[g_void(S)] * 2] * 2)
    shmap.add_to_group(P); shmap.add_script_include(P, last)
    g4data.check(P, b, m)
    D = gym_solve(g, [(o['x'], o['y']) for o in m['object_events']])
    goal = min(D.get(((sx, sy), k), 99) for k in (0, 1)); assert goal < 99, 'the stage cannot be reached'
    print('  gym: %d switches at least; %d lights yellow, %d blue; from every reachable spot the exit stays reachable by getting caught' % (goal, len(A), len(B)))


def text_check(names):
    for n in names:
        t = open('data/maps/%s/scripts.inc' % n).read()
        for l in re.findall(r'\.string "(.*?)"', t):
            c = re.sub(r'\\[nlp]|\$', '', l).replace('{PLAYER}', 'PLAYERX')
            if len(c) > 34: print('  long line', n, len(c), c)


SEC_TUN = 'MAPSEC_DIGLETTS_CAVE'


def main():
    flags()
    for k, v in ((SEC_TOWN, TOWN + ' CITY'), (SEC_ROAD, ROAD_NAME), (SEC_TUN, TUN_NAME)): shmap.rename_mapsec(k, v)
    road_data()
    last = city_data()
    S = nt.nightrooms()
    tunnel_data(S); last = cellar_data(S, last); gym_data(S, last)
    ts = S.finish(biomes.Lit); print('  room tiles:', ts.stat); install(99, '', ts)
    maps = [ROAD, TUN, T, T + '_Cellar', T + '_Gym']
    text_check(maps + [T + k for k in ('_PokemonCenter_1F', '_Mart', '_House1', '_House2', '_House3')])
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gym8'
    if os.path.isdir(out):
        for n in maps: g4data.picture(n, '%s/final_%s.png' % (out, n)); g4data.picture(n, '%s/clean_%s.png' % (out, n), people=False)


if __name__ == '__main__':
    main()
