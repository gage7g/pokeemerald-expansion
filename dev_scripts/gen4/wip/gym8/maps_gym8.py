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
TOWN = 'NIGHTFALL'                      # as players read it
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
            for x in range(max(0, x0), min(self.w, x1 + 1)): self.k[y][x] = k; self.g[y][x] = 'p' if k == 'S' else 'W' if self.sea(x, y) else 'p'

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
    g = Night(W, H, seed=4); g.pools, g.haz, g.high, g.wet, g.dash = [], [], {}, [], []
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
    g.art(51, 53, ['.ggg.', 'ggggg', 'ggggg', '.ggg.'])                 # islet
    # ---- streets (S) and pavements (C)
    g.pave(13, 7, 53, 14)
    g.pave(8, 10, 10, 41); g.pave(8, 17, 53, 19); g.pave(23, 17, 26, 41); g.pave(43, 17, 45, 30); g.pave(8, 28, 53, 30); g.pave(8, 39, 26, 41)
    g.pave(13, 15, 53, 16, 'C'); g.pave(11, 10, 12, 16, 'C'); g.pave(11, 15, 14, 16, 'C')
    for x0, x1 in ((11, 22), (27, 42)): g.pave(x0, 20, x1, 27, 'C')
    g.pave(11, 31, 22, 38, 'C'); g.pave(27, 31, 56, 46, 'C'); g.pave(46, 20, 53, 20); g.pave(46, 21, 46, 27)
    # ---- north side: HELIX towers and the gym
    g.tower(14, 6, 5, 1, 4); g.tower(21, 2, 11, 2, 7, logo=True); g.tower(34, 5, 5, 1, 5)
    NS['gym'] = g.gym(43, 8)
    # ---- market street
    NS['pc'], NS['mart'] = md.center(g, 12, 22), md.mart(g, 19, 23)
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
    g.warehouse(29, 32, 9, '.H.LwwH.'); g.warehouse(44, 32, 10, '.wL.H.H.w')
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
    for x, y, q in [(13, 16, 0), (20, 16, 1), (33, 16, 1), (40, 16, 0), (53, 16, 1), (17, 27, 1), (24, 0, 0), (33, 27, 0), (42, 27, 1), (11, 38, 0), (22, 38, 1), (18, 38, 0), (30, 31, 0), (52, 31, 1), (43, 31, 0)]:
        if y: g.lamp(x, y, bool(q), not q)
    g.wet += [(20, 18), (31, 29), (13, 40), (24, 34)]
    g.dash += [(x, y) for y in (18, 29) for x in range(9, 54) if x % 2 and not (22 < x < 27 or 42 < x < 46 or x < 12)]
    # ---- woods and rocks
    g.forest(lambda x, y: x < 8 and y < 43 or x > 53 and y < 31 or x < 8 and y < 44, 0, 0)
    for x, y in ((3, 50), (24, 49), (8, 53), (47, 56), (58, 44), (59, 12), (58, 27)): g.block(x, y, md.SEAROCKS[0])
    for x, y in ((11, 49), (20, 53), (5, 56), (59, 37), (45, 50), (59, 20), (28, 56), (57, 51)): g.block(x, y, md.SEAROCKS[2])
    return g


# ================================================================ the road (colours of Drakeshire: the two maps touch)
RS = dict(biker=(27, 12), cue=(25, 24), ace=(33, 36), biker2=(39, 44), hiker=(20, 6), girl=(9, 13), guard=(12, 48), guard2=(16, 49), angler=(40, 33), runaway=(26, 50),
          ball_cut=(7, 11), ball_bold=(43, 51), ball_surf=(44, 14), h1=(36, 9), h2=(6, 32), h3=(42, 41), cut=(13, 14), boulder=(38, 52))


def road():
    W, H = 56, 60; S = RS
    g = md.Map(W, H, 61, seed=6)
    south = lambda x: 27 if x < 12 else 28 if x < 28 else 27 if x < 40 else 26
    def east(y): return 40 if y < 5 else 41 if y < 11 else 39 if y < 18 else 40
    for y in range(H):
        for x in range(W):
            k = 2 if x <= east(y) and y <= south(x) else 1 if x <= east(min(y, 26)) + 1 and y <= south(min(x, 40)) + 1 else 0
            g.lv[y, x] = k; g.floor[y, x] = k == 2
    # ---- sea: east and south
    coast = lambda y: 47 if y < 6 else 48 if y < 12 else 46 if y < 20 else 47 if y < 30 else 46 if y < 36 else 47 if y < 42 else 49 if y < 50 else 46 if y < 53 else 41
    for y in range(H):
        for x in range(W):
            if x >= coast(y) or y >= 57 - (1 if x > 30 else 0) - (1 if 8 < x < 18 else 0): g.g[y][x] = 'W'
    # ---- the massif with the tunnel
    for k, (x0, y0, x1, y1) in enumerate([(0, 36, 23, 46), (0, 37, 21, 45), (0, 38, 18, 44), (0, 39, 14, 43)], 1): g.lv[y0:y1 + 1, x0:x1 + 1] = np.maximum(g.lv[y0:y1 + 1, x0:x1 + 1], k)
    g.lv[36:38, 0:6] = 0; g.lv[46, 18:24] = 0; g.lv[45, 20:24] = 0; g.lv[36, 14:24] = 0; g.lv[46:48, 0:7] = 1
    # ---- brook: spring on the heights, fall, pool, out to sea
    g.blob(33, 17.5, 4.4, 2.8, 'W', 3, .1, 'g'); g.rect(33, 19, 35, 27, 'W'); g.rect(32, 30, 37, 31, 'W'); g.rect(33, 32, 36, 32, 'W'); g.rect(36, 30, 47, 31, 'W')
    g.smooth('W')
    # ---- the road and its side paths
    main = [(20, 0), (20, 6), (25, 11), (26, 15), (24, 21), (18, 24), (17, 28)]
    low = [(17, 30), (19, 33), (28, 35), (36, 37), (38, 42), (36, 47), (28, 49), (16, 49), (11, 48)]
    g.road(main, 'p', 3, 'g'); g.road(low, 'p', 3, 'g')
    g.rect(20, 0, 22, 3, 'p'); g.rect(17, 26, 18, 28, 'p'); g.rect(17, 30, 18, 33, 'p')
    g.road([(20, 5), (14, 4), (9, 6)], 'p', 2, 'g'); g.road([(37, 40), (43, 41)], 'p', 2, 'g')
    g.smooth('p', 'g'); g.tidy_edges()
    # ---- bridge over the brook on the heights
    g.stairs(17, 18, 28, 29); g.waterfall(33, 27, 28); g.cave(12, 46)
    for a in [(29.5, 7, 3.4, 2.4), (7, 32.5, 3.6, 2), (43, 41, 2, 2.4), (22, 53, 4, 1.4)]: g.blob(*a, 'l', int(a[0]), .13, 'g')
    for a in [(32, 11, 3.2, 1.8), (12, 21, 3.4, 2.2), (29, 23, 2.4, 2), (24, 39.5, 2.6, 1.8), (30, 43, 3, 2.2), (12, 32, 2.6, 1.6), (33, 52.5, 3, 1.2)]: g.blob(*a, 't', int(a[0]), .13, 'g')
    g.smooth('tl', 'g')
    for v in S.values(): g.reserve(*[(v[0] + i, v[1] + j) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))])
    g.reserve(*[(x, y) for x in range(9, 18) for y in range(47, 50)], *[(x, y) for x in range(15, 21) for y in range(25, 34)])
    # ---- signs, fences, wreck of a wagon, checkpoint
    g.block(24, 3, [[0x4b]]); g.reserve((24, 4)); g.block(15, 47, [[0x4b]])
    g.block(7, 47, [[0x66, 0x66, 0x66]]) if g.lv[47, 9] == 0 and g.lv[47, 7] == 0 else None
    g.block(8, 50, [[0x2b3, 0x2b3]]); g.block(18, 47, [[0x2b3]]); g.block(19, 47, [[0x2b3]]); g.block(19, 48, [[0x2b3]])
    # ---- woods
    near = md.near
    lines = [(near(main), 3.8), (near(low), 3.8), (near([(20, 6), (14, 5), (8, 7)]), 2.4), (near([(8, 7), (6, 12)]), 0), (near([(14, 14), (7, 12)]), 2.6), (near([(38, 41), (43, 42)]), 2.6), (near([(36, 48), (43, 52)]), 1.8), (near([(19, 32), (7, 33)]), 2.6), (near([(42, 0), (43, 28)]), 0)]
    rooms = [(30, 8, 6, 4), (7, 12.5, 4.4, 3.4), (12, 21, 4.4, 3), (29, 23, 4, 3), (34, 17, 6, 5), (43, 41, 3, 3.6), (43, 51, 3, 2.4), (28, 41, 6, 4), (23, 53, 6, 2.6), (39, 33, 4, 3), (7, 32.5, 5, 3), (9, 6, 3, 2)]
    clear = lambda x, y: any(f(x, y) < r for f, r in lines) or any(((x - a) / c) ** 2 + ((y - b) / d) ** 2 < 1 for a, b, c, d in rooms)
    for y in range(H):                                      # the strip under the sea cliff stays open
        for x in range(42, 47):
            if y < 30: g.held.add((x, y)) if g.lv[y, x] == 0 else None
    g.barrier(S['cut'][0], S['cut'][1], 0, 0x32); g.barrier(S['boulder'][0], S['boulder'][1], 0, 0x39)
    g.forest(lambda x, y: not clear(x, y))
    old = g._cliff
    g.scatter([0x3a, 0x39, 0x32, 0x3a], 30, 8, 'g', gap=4, where=clear)
    r = random.Random(3)
    g.props([[[0x110, 0x111], [0x118, 0x119]], [[0x1cd, 0x1ce], [0x1d5, 0x1d6]]], 16, 7, 'W', gap=5, margin=1, where=lambda x, y: x > 47 or y > 56)
    return g, clear


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else ''
    if what == 'city':
        g = city(); b, bad = g.build(); print(len(g.S.tiles)); T_ = g.S.finish(biomes.Lit); refs._s[98] = T_; print(T_.stat, bad[:20])
        refs._img.clear(); refs.render(b, 98, biomes.Night, coords=True).save('/tmp/gym8/city.png')
    if what == 'road':
        g, c = road(); b, bad = g.build(); print(len(bad), bad[:40]); refs.render(b, 61, biomes.Autumn, coords=True).save('/tmp/gym8/road.png')
