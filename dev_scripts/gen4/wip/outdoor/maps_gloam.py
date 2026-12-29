#!/usr/bin/env python3
"""Gloamreach (island 2) in the Gen 4 look: DuskmurkTown, DuskmurkMarsh, HollowedCanyon.
Run from the repo root: python3 dev_scripts/gen4/maps_gloam.py   (safe to run again)."""
import json, os, random, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import refs, gen4map, g4data
from gen4map import GMap, cls, GROUND
from g4data import apply, hidden, item_ball, cut_tree, smash_rock, boulder
from shmap import obj, trainer, sign, npc_block, trainer_block, s_, add_flag, set_party, set_heal, _dump


# ---------------------------------------------------------------- helpers
def spans(g, rows, c):
    """rows: {y: [(x0, x1), ...]} painted with ground letter c."""
    for y, xs in rows.items():
        for a, b in xs:
            g.rect(a, y, b, y, c)


def isle(g, x0, y0, prof, c='g'):
    """A ragged island: prof = list of (left inset, right end) per row, from row y0."""
    for j, (a, b) in enumerate(prof):
        g.rect(x0 + a, y0 + j, x0 + b, y0 + j, c)


class Walk:
    """Wooden boardwalks of building set 5 (Lavender). h() is 2 high, v() is 2 or 3 wide."""
    def __init__(self, g):
        self.g, self.c, self.under = g, {}, []

    def h(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.c[(x, y)], self.c[(x, y + 1)] = 0x2f0, 0x300
        self.under.append((x0, x1, y + 2))

    def v(self, x, y0, y1, w=2):
        for y in range(y0, y1 + 1):
            for i in range(w):
                self.c[(x + i, y)] = 0x2f3 if i == 0 else 0x2f5 if i == w - 1 else 0x2f4
        self.under.append((x, x + w - 1, y1 + 1))

    def done(self):
        g = self.g
        g.boards = set(self.c)
        for (x, y), t in self.c.items():
            g.put(x, y, t)
        for x0, x1, y in self.under:            # posts standing in the water
            for x in range(x0, x1 + 1):
                if (x, y) in self.c or not (0 <= x < g.w and 0 <= y < g.h) or g.g[y][x] != 'W' or (x, y) in g.fix:
                    continue
                g.put(x, y, 0x308 if x == x0 else 0x30a if x == x1 else 0x2f6 if (x - x0) % 3 == 0 else 0x309)


def in_water(g, x, y):
    """True when a 2 x 2 rock at x, y stands in open water and touches nothing."""
    for j in range(-1, 3):
        for i in range(-1, 3):
            X, Y = x + i, y + j
            if 0 <= X < g.w and 0 <= Y < g.h:
                inner = i in (0, 1) and j in (0, 1)
                if g.g[Y][X] != 'W' or (inner and cls(g.fix.get((X, Y), 0x1d9) & 0x3ff) != 'W') or (X, Y) in g.boards:
                    return False
            elif i in (0, 1) and j in (0, 1):
                return False
    return True


def rock(g, x, y):                              # big rock in the water, 2 x 2
    for i, t in enumerate((0x110, 0x111, 0x118, 0x119)):
        g.put(x + i % 2, y + i // 2, t)


def pebble(g, x, y):                            # small rock in the water, 2 x 2
    for i, t in enumerate((0x1cd, 0x1ce, 0x1d5, 0x1d6)):
        g.put(x + i % 2, y + i // 2, t)


def rocks(g, seed, n, gap=3):
    """n rocks at random places in open water, never touching a shore, a board or each other."""
    rnd, done = random.Random(seed), []
    for k in range(4000):
        x, y = rnd.randrange(g.w - 1), rnd.randrange(g.h - 1)
        if len(done) < n and in_water(g, x, y) and all(abs(x - a) + abs(y - b) > gap for a, b in done):
            (rock if rnd.random() < .6 else pebble)(g, x, y); done.append((x, y))


def reed(g, x, y):                              # one narrow swamp pine, 1 x 3
    for j in range(3):
        if g.g[y + j][x] != 'g' or ((x, y + j) in g.fix and not (j == 0 and g.fix[(x, y)] & 0x3ff in (0x3a, 0x5a))) or (j == 0 and g.g[y - 1][x] in 'Ww'):
            print('no room for a swamp pine at', (x, y), g.w); return
    g.put(x, y, 0x13); g.put(x, y + 1, 0x1b); g.put(x, y + 2, 0x23)


def reeds(g, seed, n, area):
    """Swamp pines in loose pairs at random free places; at least one free cell is kept on every side."""
    rnd, k = random.Random(seed), 0
    x0, y0, x1, y1 = area
    free = lambda x, y: g.g[y][x] == 'g' and (x, y) not in g.fix and not g.lv[y][x]
    for t in range(6000):
        x, y = rnd.randint(x0, x1), rnd.randint(y0, y1)
        if k < n and all(free(x + i, y + j) for i in (-1, 0, 1) for j in range(-1, 4)):
            reed(g, x, y); k += 1
            if rnd.random() < .5 and all(free(x + i, y + 1 + j) for i in (1, 2) for j in range(-1, 4)):
                reed(g, x + 1, y + 1); k += 1


def pine(g, x, y):                              # one free-standing pine, 2 x 3
    for i, t in enumerate((0x16, 0x17, 0x1e, 0x1f, 0x26, 0x27)):
        g.put(x + i % 2, y + i // 2, t)


def people(name):
    """Where people, items, signs and doors of a map are: decoration keeps away from them."""
    m = json.load(open('data/maps/%s/map.json' % name))
    return {(o['x'], o['y']) for c in ('object_events', 'warp_events', 'bg_events', 'coord_events') for o in m[c]}


def ragged(g, seed, busy, free=lambda x, y: True):
    """Tall grass drawn as blocks gets a ragged outline: corners go, a few tufts step out."""
    r = random.Random(seed)
    G = lambda x, y: g.g[y][x] if 0 <= x < g.w and 0 <= y < g.h and (x, y) not in g.fix else '#'
    side = lambda x, y, c: [d for d in ((0, -1), (1, 0), (0, 1), (-1, 0)) if G(x + d[0], y + d[1]) == c]
    cells = [(x, y) for y in range(1, g.h - 1) for x in range(1, g.w - 1)]
    off = [q for q in cells if G(*q) == 't' and len(side(*q, 't')) == 2 and len(side(*q, 'g')) == 2 and side(*q, 'g')[0][0] != -side(*q, 'g')[1][0] and r.random() < .75]
    on = [q for q in cells if G(*q) == 'g' and len(side(*q, 't')) == 1 and len(side(*q, 'g')) == 3 and r.random() < .3 and free(*q)
          and not any((q[0] + i, q[1] + j) in busy for i in (-1, 0, 1) for j in (-1, 0, 1))]
    g.cells(off, 'g'); g.cells([q for q in on if side(*q, 't')], 't')


def dress(g, seed, busy, kinds):
    """Something small in every stretch of ground that is still empty; solid things keep a free ring around them."""
    old = g.build
    def build(*a, **k):
        b, bad = old(*a, **k)
        r = random.Random(seed)
        plain = [[int(v) & 0x3ff in (0, 1, 8, 0xa, 0xb, 0x2a) and not int(v) >> 10 & 3 for v in row] for row in b]
        spots = [(x, y) for y in range(2, g.h - 2) for x in range(2, g.w - 2)]
        r.shuffle(spots); n = 0
        for x, y in spots:
            if not all(plain[y + j][x + i] for i in range(-2, 3) for j in range(-2, 3)): continue
            kind = kinds[n % len(kinds)]
            if any(max(abs(x - p), abs(y - q)) < 3 or (max(abs(x - p), abs(y - q)) < 8 and min(abs(x - p), abs(y - q)) < 2 and any(v != 0x3a for _, _, v in kind)) for p, q in busy): continue
            for i, j, v in kind: b[y + j, x + i] = refs.full(v, g.sec); plain[y + j][x + i] = False
            n += 1
        return b, bad
    g.build = build


GREEN = [[(0, 0, 0x3a), (1, 0, 0x3a), (0, 1, 0x3a), (-1, 1, 0x3a)], [(0, 0, 0x32), (1, 0, 0x3a)], [(0, -1, 0x13), (0, 0, 0x1b), (0, 1, 0x23)], [(0, 0, 0x3a), (1, 1, 0x3a), (0, 1, 0x3a)], [(0, 0, 0x39)]]
DRY = [[(0, 0, 0x3a), (1, 0, 0x3a), (0, 1, 0x3a)], [(0, 0, 0x39), (1, 1, 0x39)], [(0, 0, 0x3a), (-1, 0, 0x3a), (0, 1, 0x3a), (1, 1, 0x3a)], [(0, 0, 0x32), (1, 0, 0x3a)]]


def pic(name):
    g4data.picture(name, '/tmp/gloam/final_%s.png' % name)


def sand(g):
    """Exact edges for every sand path cell. A path may run onto boards, doors and stairs (g.boards / g.open)."""
    w, h = g.w, g.h
    ok = getattr(g, 'boards', set()) | getattr(g, 'open', set())
    def p(x, y):
        x, y = min(max(x, 0), w - 1), min(max(y, 0), h - 1)
        return g.g[y][x] in 'pWw' or (x, y) in ok
    for y in range(h):
        for x in range(w):
            if g.g[y][x] != 'p' or (x, y) in g.fix or g.lv[y][x]:
                continue
            if y and g.g[y - 1][x] == 'W' and (x, y - 1) not in ok: continue        # water() draws the bank
            n, s, l, r = not p(x, y - 1), not p(x, y + 1), not p(x - 1, y), not p(x + 1, y)
            if (n and s) or (l and r):
                print('path 1 wide at', (x, y)); continue
            if n or s or l or r:
                t = (0xd0 if n else 0xe0 if s else 0xd8) + (0 if l else 2 if r else 1)
            else:
                t = 0xc6 if not p(x - 1, y - 1) else 0xc7 if not p(x + 1, y - 1) else 0xce if not p(x - 1, y + 1) else 0xcf if not p(x + 1, y + 1) else 0xd9
            g.put(x, y, t)


def water(g, skip=()):
    """Exact shore tiles for every water cell (W sea, w pond) and the ground just south of it. Call last."""
    w, h = g.w, g.h
    at = lambda x, y: g.g[min(max(y, 0), h - 1)][min(max(x, 0), w - 1)]
    wet = lambda x, y: at(x, y) in 'Ww'
    for y in range(h):
        for x in range(w):
            if (x, y) in g.fix or g.lv[y][x] or (x, y) in skip:
                if y and at(x, y) not in 'Ww' and wet(x, y - 1) and (x, y - 1) not in g.boards and cls(g.fix.get((x, y), 0) & 0x3ff) not in 'PpQq':
                    print('something stands on the shore line', (x, y))
                continue
            c = at(x, y)
            if c in 'Ww':
                n, l, r = not wet(x, y - 1), not wet(x - 1, y), not wet(x + 1, y)
                sand = all(k == 'p' for k in [at(x - 1, y)] * l + [at(x + 1, y)] * r + [at(x, y - 1)] * n)
                assert not (l and r), 'channel 1 wide at %s' % ((x, y),)
                if c == 'w':
                    t = 0x122 if n and l else 0x124 if n and r else 0x123 if n else 0x195 if l and not wet(x - 1, y - 1) else \
                        0x139 if l else 0x197 if r and not wet(x + 1, y - 1) else 0x138 if r else \
                        0x141 if not wet(x - 1, y - 1) else 0x140 if not wet(x + 1, y - 1) else 0x196
                else:
                    t = (0x180 if sand else 0x1ed) if n and l else (0x182 if sand else 0x1ee) if n and r else (0x181 if sand else 0x1d1) if n else \
                        (0x188 if sand else 0x1d8) if l and not wet(x - 1, y - 1) else (0x18e if sand else 0x1cb) if l else \
                        (0x18a if sand else 0x1da) if r and not wet(x + 1, y - 1) else (0x18d if sand else 0x1cc) if r else \
                        0x1d3 if not wet(x - 1, y - 1) else 0x1d4 if not wet(x + 1, y - 1) else 0x1d9
                g.put(x, y, t)
            elif c not in 'gp' and y and wet(x, y - 1) and (x, y - 1) not in g.boards:
                print('no bank possible under', (x, y), c)
            elif c in 'gp' and y and wet(x, y - 1) and (x, y - 1) not in g.boards:
                l, r = not wet(x - 1, y - 1), not wet(x + 1, y - 1)
                base = 0x132 if at(x, y - 1) == 'w' else 0x1e0 if c == 'g' else 0x190
                if c == 'p' and base == 0x132: continue
                g.put(x, y, base + (0 if l else 2 if r else 1))


def fence(g, x0, x1, y):                        # white picket fence of set 5
    for x in range(x0, x1 + 1):
        g.put(x, y, 0x365 if x == x0 else 0x364 if x == x1 else 0x363)


def posts(g, x0, x1, y):                        # old brown posts (shared tiles)
    for x in range(x0, x1 + 1):
        g.put(x, y, 0x55 if x == x0 else 0x65 if x == x1 else 0x66)


# ---------------------------------------------------------------- Duskmurk Town
def town():
    W, H = 58, 58
    g = GMap(W, H, 5, seed=5)
    g.boards = set()
    g.rect(0, 0, W - 1, H - 1, 'W')
    # north shore: the edge of the marsh (only shared tiles here: the marsh map shows this strip too)
    g.rect(0, 0, W - 1, 6, 'g')
    spans(g, {7: [(0, 7), (12, 41), (48, 57)], 8: [(0, 4), (15, 38), (51, 57)], 9: [(20, 36)]}, 'g')
    g.trees(0, 0, 25, 2); g.trees(0, 2, 19, 4); g.trees(0, 4, 5, 6); g.trees(12, 4, 15, 6)
    g.trees(32, 0, 57, 2); g.trees(38, 2, 57, 4); g.trees(52, 4, 57, 6); g.trees(40, 4, 45, 6)
    g.rect(28, 0, 29, 9, 'p')
    g.rect(16, 5, 19, 7, 't'); g.rect(17, 8, 19, 8, 't')
    for x, y in ((22, 5), (33, 6), (35, 5), (37, 6), (49, 5)): reed(g, x, y)
    posts(g, 23, 26, 9); posts(g, 31, 34, 9)

    # central islet: Pokemon Center, Mart, the old square
    isle(g, 19, 17, [(4, 17), (2, 19), (1, 20), (0, 21), (0, 21), (0, 21), (0, 21), (0, 21), (0, 21), (1, 20), (1, 20), (2, 18), (4, 16)])
    # west islet: the old bell tower; south-west islet: House 1
    g.rect(6, 9, 12, 9, 'g'); isle(g, 2, 10, [(3, 12)] + [(1, 14)] + [(0, 14)] * 14 + [(1, 14), (2, 13), (4, 11)])
    isle(g, 2, 33, [(2, 11), (1, 13), (0, 12), (0, 12), (0, 12), (0, 12), (0, 12), (0, 12), (1, 13), (1, 11), (3, 9)])
    # east: the gym garden, and the herbalist's islet
    isle(g, 43, 12, [(2, 11), (1, 12)] + [(0, 13)] * 9 + [(0, 13), (0, 13), (3, 10)])
    isle(g, 41, 31, [(3, 12), (1, 14)] + [(0, 15)] * 7 + [(0, 14), (1, 14), (3, 13)])
    # south islet with the ferry pier
    isle(g, 21, 36, [(3, 13), (1, 15), (0, 16), (0, 16), (0, 16), (0, 15), (1, 15), (2, 13)])
    # far islets
    isle(g, 50, 47, [(1, 5), (0, 6), (0, 6), (0, 6), (1, 5)])
    isle(g, 5, 49, [(1, 5), (0, 7), (0, 7), (0, 6), (1, 5)])

    w = Walk(g)
    w.v(28, 10, 16)
    w.h(30, 35, 12)                    # dead end: the lookout
    w.h(17, 18, 24); w.h(41, 42, 24)
    w.v(9, 29, 32)
    w.v(28, 30, 35)
    w.h(20, 27, 32)                    # fishing stage
    w.h(17, 20, 39); w.h(38, 40, 39)
    w.v(48, 26, 30)
    w.v(53, 43, 46)                    # behind the cut tree
    w.v(25, 44, 53); w.h(25, 39, 54)   # ferry pier
    g.stamp('ROUTE12', 12, 15, 16, 22, 30, 46)      # ferry house on stilts, door (32, 52)
    for (x, y), v in list(g.fix.items()):        # nobody walks or swims through the ferry house
        if y < 52 and x >= 30: g.fix[(x, y)] = v & ~0xC00 | 0x400
    w.done()
    for i, t in enumerate((0x399, 0x39a, 0x39b)): g.put(32 + i, 11, t)
    g.put(33, 12, 0x3a2)

    # streets
    g.rect(28, 17, 29, 29, 'p'); g.rect(22, 24, 37, 25, 'p'); g.rect(27, 23, 30, 26, 'p')
    g.rect(19, 24, 21, 25, 'p'); g.rect(38, 24, 40, 25, 'p')
    g.rect(9, 22, 10, 28, 'p'); g.rect(9, 24, 16, 25, 'p')
    g.rect(43, 24, 50, 25, 'p'); g.rect(49, 19, 50, 25, 'p')
    g.rect(48, 31, 49, 40, 'p'); g.rect(43, 38, 45, 38, 'p'); g.rect(41, 39, 49, 40, 'p')
    g.rect(28, 36, 29, 40, 'p'); g.rect(21, 39, 37, 40, 'p'); g.rect(25, 41, 26, 43, 'p')
    g.rect(4, 39, 16, 40, 'p'); g.rect(9, 33, 10, 40, 'p')

    # buildings
    g.stamp('ROUTE10', 11, 16, 15, 20, 22, 19)      # Center, door (24, 23)
    g.stamp('LAVENDER_TOWN', 18, 12, 21, 15, 33, 20)  # Mart, door (35, 23)
    g.stamp('VERMILION_CITY', 11, 20, 17, 25, 46, 13) # gym, door (49, 18)
    g.stamp('LAVENDER_TOWN', 8, 8, 12, 11, 3, 35)   # House 1, door (5, 38)
    g.stamp('LAVENDER_TOWN', 8, 8, 12, 11, 42, 34)  # House 2, door (44, 37)
    # the old bell tower in its rock
    g.cliff(5, 12, 13, 21); g.cliff(4, 14, 14, 21); g.cliff(3, 17, 15, 20)
    g.stamp('ROUTE10', 15, 72, 21, 77, 6, 10)
    g.stamp('LAVENDER_TOWN', 15, 1, 21, 6, 6, 16)
    g.put(9, 21, 0x2eb, 1)
    for x, y in ((4, 24), (6, 24), (4, 26), (6, 26)): g.put(x, y, 0xfb)      # memorial stones
    g.put(3, 25, 0x3a); g.put(5, 25, 0x3a); g.put(7, 26, 0x3a)
    posts(g, 11, 14, 27); posts(g, 5, 7, 27)
    reed(g, 2, 21); reed(g, 15, 21); reed(g, 3, 12); reed(g, 15, 12)
    # central square
    fence(g, 22, 25, 26); fence(g, 32, 37, 26); fence(g, 30, 32, 19)
    g.stamp('LAVENDER_TOWN', 12, 3, 12, 4, 31, 21)         # wooden town sign
    reed(g, 21, 20); reed(g, 20, 21); reed(g, 38, 20)
    for x, y in ((37, 21), (37, 22), (24, 28), (25, 28), (33, 28), (34, 28), (27, 18), (30, 18)): g.put(x, y, 0x32)
    g.put(34, 27, 0x3a); g.put(23, 27, 0x3a); g.put(35, 28, 0x3a)
    # gym garden: Marley's hedges and swamp flowers
    for x in (44, 45, 46, 47, 51, 52, 53, 54): g.put(x, 20, 0x32)
    for x, y in ((45, 21), (47, 22), (45, 23), (47, 20), (52, 21), (54, 21), (53, 22), (52, 23), (54, 23)): g.put(x, y, 0x3a)
    fence(g, 43, 48, 22); fence(g, 51, 55, 24)
    g.put(43, 17, 0x32); reed(g, 44, 14); reed(g, 55, 14); reed(g, 54, 15)
    # House 1: reed cutter's garden
    fence(g, 2, 4, 41); fence(g, 12, 15, 37); g.rect(12, 34, 13, 34, 't'); g.rect(12, 35, 15, 36, 't')
    g.rect(5, 42, 9, 42, 't'); g.put(11, 38, 0x32)
    reed(g, 2, 36); g.put(11, 34, 0x3a)
    # House 2: herbalist; the hedge on the right is only open where the thin tree stands
    g.tree(50, 33); g.tree(50, 35)
    g.rect(52, 34, 55, 37, 't')
    for x, y in ((41, 36), (41, 37), (47, 37), (47, 36)): g.put(x, y, 0x3a if y % 2 else 0x32)
    for x in (48, 49, 50, 51, 52, 54, 55, 56): g.put(x, 41, 0x32)
    fence(g, 43, 47, 42); g.put(45, 32, 0x3a); reed(g, 56, 35)
    # south islet
    
    posts(g, 30, 34, 41); g.put(32, 42, 0x3a); g.put(23, 42, 0x3a); g.put(28, 42, 0x32)
    for x, y, t in ((25, 37, 0x32), (26, 37, 0x32), (24, 38, 0x3a), (31, 37, 0x3a), (33, 37, 0x32), (34, 38, 0x32), (32, 38, 0x32), (30, 42, 0x32)): g.put(x, y, t)
    # far islets
    pine(g, 51, 48); g.put(55, 48, 0x32); g.rect(53, 49, 55, 50, 't'); g.put(50, 50, 0x3a)
    pine(g, 7, 50); g.rect(9, 52, 10, 52, 't')
    g.open = {(9, 21), (24, 23), (49, 18), (5, 38), (44, 37), (35, 23)}
    ragged(g, 4, people('DuskmurkTown')); dress(g, 5, people('DuskmurkTown'), GREEN)
    sand(g); water(g); rocks(g, 21, 46)      # rocks in the murk
    return g, w


# ---------------------------------------------------------------- Duskmurk Marsh
def round_trees(g, cells, red=(), berry=()):
    """Dark round trees of set 58. cells: set of (x, y) top-left corners, 3 wide, 2 rows apart, trunk row under the last one."""
    T, own = set(cells), {}
    for x, y in T:
        for j in range(2 if (x, y + 2) in T else 3):
            for i in range(3):
                if own.setdefault((x + i, y + j), (x, y)) != (x, y) or (0 <= y + j < g.h and x + i < g.w and g.g[y + j][x + i] in 'Ww'):
                    print('tree', (x, y), 'overlaps', own[(x + i, y + j)], (x + i, y + j))
    for x, y in T:
        up, dn, l, r = (x, y - 2) in T, (x, y + 2) in T, (x - 3, y) in T, (x + 3, y) in T
        ul, ur = (x - 3, y - 2) in T, (x + 3, y - 2) in T
        if (x, y) in red:
            top = (0x2c5, 0x2c6, 0x2c7) if up else (0x2b8, 0x2b9, 0x2ba)
            mid, bot = (0x2c0, 0x2c3, 0x2c4), (0x2c8, 0x2cb, 0x2cc)
        else:
            top = (0x288, 0x299, 0x28a) if not up else ((0x293 if l else 0x295) if ul else 0x298, 0x299, (0x294 if r else 0x296) if ur else 0x29a)
            m = 0x2be if (x, y + 2) in red else 0x291 if dn else 0x2a1
            mid = (0x28b if l else 0x290 if dn else 0x2a0, m, 0x28c if r else 0x292 if dn else 0x2a2)
            bot = (0x2d4 if l and up else 0x2a3, 0x2a4, 0x2d5 if r and up else 0x2a5)
            if (x, y) in berry and not dn and not r:
                mid, bot = (mid[0], 0x2ac, 0x2ad), (bot[0], 0x2b4, 0x2b5)
        for i in range(3):
            g.put(x + i, y, top[i]); g.put(x + i, y + 1, mid[i])
            if not dn: g.put(x + i, y + 2, bot[i])
        if not up and y and not g.lv[y - 1][x + 1] and g.g[y - 1][x + 1] == 'g' and (x + 1, y - 1) not in g.fix and g.g[y - 2][x + 1] not in 'Ww':
            g.put(x + 1, y - 1, 0x2b1 if (x, y) in red else 0x281)


def soften(g, letters, seed, area):
    """Nibble the corners of pools and grass patches so nothing stays a box."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    for c in letters:
        for rep in range(2):
            now = [r[:] for r in g.g]
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if now[y][x] != c: continue
                    n, s, l, r = (now[y - 1][x] == c, now[y + 1][x] == c, now[y][x - 1] == c, now[y][x + 1] == c)
                    if (n != s) and (l != r) and rnd.random() < (.75, .4)[rep]:
                        g.g[y][x] = 'g'
        for rep in range(4):                    # no slivers one cell thin
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if g.g[y][x] == c and ((g.g[y - 1][x] != c and g.g[y + 1][x] != c) or (g.g[y][x - 1] != c and g.g[y][x + 1] != c)):
                        g.g[y][x] = 'g'


def scatter(g, seed, area, kinds=((0x282, 5), (0x3a, 4), (0x2ae, 2), (0x2af, 2), (0x2b6, 1), (0x5a, 6)), n=60):
    """Little flower and weed clusters on free grass."""
    rnd = random.Random(seed)
    x0, y0, x1, y1 = area
    def free(x, y):
        return x0 <= x <= x1 and y0 <= y <= y1 and g.g[y][x] == 'g' and (x, y) not in g.fix and not g.lv[y][x] and g.g[y - 1][x] == 'g'
    for k in range(n):
        x, y = rnd.randint(x0, x1), rnd.randint(y0, y1)
        t = rnd.choices([a for a, b in kinds], [b for a, b in kinds])[0]
        for i in range({0x282: 6, 0x3a: 4, 0x5a: 3}.get(t, 1)):
            if free(x, y): g.put(x, y, t)
            x, y = x + rnd.choice((-1, 0, 1)), y + rnd.choice((-1, 0, 1))


MARSH = """
TTTTTTTTTTT......TTT
TTTT...TTTT.......TT
TTT.....TTTtt.....TT
TTT.....TTtttt..T.TT
TTT....TTTTtt...TTTT
TTTTT.TTTTTT..TTTTTT
TTTTT.TTTTT...TT...T
TT......TT....TT...T
TT..WWW......TTT...T
T..WWWWWW....TTTT..T
T..WWWWWWWWWWWT..WWT
T..WWWWWWWWWWWT..WWT
TT..WWWWWWWWWWTT..WT
TTt..WWWWWWWWWTTT..T
TTtt..WWWWWW..TTT..T
TTttt..WWW..tttTT..T
T..ttT......tttT...T
T...TTT...T...T....T
T.W..TT..TTTT....TTT
T.WW.....TTTTT.TT..T
T..W..T....TTT.WWW.T
TT...TTT...TTT.WWW.T
TTTTTTTT...TTTT....T
""".split()


def marsh():
    W, H = 60, 64
    g = GMap(W, H, 58, seed=8)
    g.boards, trees, Y0 = set(), set(), 8
    for r, row in enumerate(MARSH):
        for c, k in enumerate(row):
            if k == 'T': trees.add((c * 3, Y0 + r * 2))
            elif k != '.': g.rect(c * 3, Y0 + r * 2, c * 3 + 2, Y0 + r * 2 + 1, k)
    # more water: pools in the clearings, islets in the lake
    g.rect(47, 10, 50, 13, 'W'); g.rect(11, 13, 14, 16, 'W')
    soften(g, 'Wt', 4, (1, 9, W - 2, 53))
    g.rect(45, 48, 53, 48, 'g'); g.cells([(46, 49), (46, 51), (52, 49), (52, 50)], 'g'); g.rect(48, 52, 50, 52, 'W'); g.rect(38, 28, 41, 28, 'g'); g.rect(51, 23, 55, 23, 't'); g.rect(50, 24, 54, 25, 't')
    g.rect(3, 26, 5, 27, 't'); g.rect(4, 28, 5, 29, 't'); g.rect(52, 42, 55, 43, 't')
    isle(g, 29, 30, [(1, 4), (0, 6), (0, 6), (0, 6), (1, 5)])       # reached over the log
    isle(g, 14, 28, [(1, 3), (0, 5), (0, 5), (0, 5), (2, 4)])       # only by Surf
    # north wall and the tunnel mouth
    g.cliff(0, 0, W - 1, 7); g.cliff(0, 0, W - 1, 6, 2); g.cliff(0, 0, 38, 4, 3); g.cliff(50, 0, W - 1, 4, 3); g.cliff(39, 0, 49, 2, 3)
    g.cliff(33, 8, 37, 9)
    for i, t in enumerate((0xed, 0xee, 0xef, 0xf5, 0xf6, 0xf7, 0xfd, 0xfe, 0xff)): g.put(43 + i % 3, 6 + i // 3, t)
    # trees
    for x, y in ((6, 28), (36, 22), (21, 16), (39, 50), (54, 34), (49, 21), (31, 31), (15, 29), (30, 50), (39, 17)):
        trees.add((x, y))
    round_trees(g, trees, red={(21, 16), (15, 29), (31, 31), (54, 34), (36, 22)}, berry={(9, 10), (45, 40), (33, 18), (18, 20), (42, 42), (51, 44), (18, 48)})
    # rotten plank bridge over the lake and the log to the islet
    for y in range(27, 40):
        for i in range(3):
            g.put(23 + i, y, 0x1c5 + i, 0); g.boards.add((23 + i, y)); g.fix[(23 + i, y)] = 0x31c5 + i
    for x in range(26, 29):
        g.boards.add((x, 32)); g.fix[(x, 32)] = 0x31c1
    # south: the pines of the town shore (shared tiles only from here down)
    g.trees(0, 56, 19, 64); g.trees(20, 60, 25, 64); g.trees(32, 56, 59, 64)
    for x, y, t in ((40, 55, 0x32), (41, 55, 0x32), (42, 55, 0x32), (40, 56, 0x16), (41, 56, 0x17), (42, 56, 0x16), (43, 56, 0x17)): g.put(x, y, t, 1)   # no way round the thin tree
    g.rect(20, 56, 23, 58, 't')
    # the old trail
    g.rect(26, 26, 28, 27, 'g')
    g.rect(28, 50, 29, 63, 'p'); g.rect(24, 50, 29, 51, 'p'); g.rect(23, 40, 25, 49, 'p')
    g.rect(23, 25, 34, 26, 'p'); g.rect(33, 26, 36, 27, 'p')
    g.rect(43, 9, 45, 10, 'p'); g.rect(41, 11, 44, 12, 'p'); g.rect(41, 11, 42, 14, 'p')
    g.rect(40, 15, 43, 15, 't'); g.rect(41, 16, 44, 16, 't')       # the rest of the trail is overgrown
    # swamp pines, boulders, flowers
    for x, y in ((12, 48), (13, 47), (22, 23), (10, 23), (6, 24), (55, 24), (56, 25), (55, 50), (26, 55)):
        if g.g[y][x] == 'g' and (x, y) not in g.fix: reed(g, x, y)
    reeds(g, 6, 26, (3, 10, 56, 50))
    for x, y in ((41, 9), (47, 8), (42, 8), (39, 10)): g.put(x, y, 0x39)
    scatter(g, 11, (1, 8, W - 2, 52), ((0x282, 5), (0x3a, 6), (0x2ae, 2), (0x2af, 2), (0x2b6, 1)))
    ragged(g, 7, people('DuskmurkMarsh')); dress(g, 8, people('DuskmurkMarsh'), GREEN)
    sand(g); water(g)
    rocks(g, 3, 24, 3)
    return g


# ---------------------------------------------------------------- Hollowed Canyon
class Canyon:
    """Walkable terraces on several levels plus solid rock, drawn with the cliff pieces of set 61 (Sevii 1-2-3).
    flat(level, x0, y0, x1, y1) makes walkable ground, wall(level, ...) solid rock; everything else becomes the canyon wall by itself."""
    EDGE = {  # role: {top ground: {ground below: tile}}
        'S': {'g': 0x3b1, 'p': 0x3f9, 'R': 0xf9}, 'W': {'g': 0x3a8, 'p': 0x3f0, 'R': 0xf0}, 'E': {'g': 0x3aa, 'p': 0x3f2, 'R': 0xf2},
        'SW': {'g': {'g': 0x3b0, 'p': 0x3ad, 'R': 0x3ab}, 'p': {'g': 0x3f8, 'p': 0x368, 'R': 0x3fb}, 'R': {'g': 0xf8, 'p': 0x11a, 'R': 0xf3}},
        'SE': {'g': {'g': 0x3b2, 'p': 0x3ae, 'R': 0x3ac}, 'p': {'g': 0x3fa, 'p': 0x369, 'R': 0x3fc}, 'R': {'g': 0xfa, 'p': 0x11b, 'R': 0xf4}},
        'NW': {'R': {'g': 0xe8, 'p': 0xa0, 'R': 0xeb}, 'g': {'g': 0x3a0, 'p': 0x3a5, 'R': 0x3a3}, 'p': {'g': 0x360, 'p': 0x360, 'R': 0x3e8}},
        'NE': {'R': {'g': 0xea, 'p': 0xa2, 'R': 0xec}, 'g': {'g': 0x3a2, 'p': 0x3a6, 'R': 0x3a4}, 'p': {'g': 0x361, 'p': 0x361, 'R': 0x3ea}},
        'N': {'R': 0xe9, 'g': 0x3a1, 'p': 0x3e9},
        'csw': {'g': 0x3b6, 'p': 0x3ed, 'R': 0x101}, 'cse': {'g': 0x3b5, 'p': 0x3ec, 'R': 0x100},
        'cnw': {'R': 0x107, 'g': 0x3a8, 'p': 0x3f0}, 'cne': {'R': 0x10f, 'g': 0x3aa, 'p': 0x3f2}, 'in': {'R': 0x71}}

    def __init__(self, g):
        self.g, self.w, self.h = g, g.w, g.h
        self.L = [[None] * g.w for _ in range(g.h)]
        self.rock = [[True] * g.w for _ in range(g.h)]

    def flat(self, lv, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.L[y][x], self.rock[y][x] = lv, False

    def wall(self, lv, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.L[y][x], self.rock[y][x] = lv, True

    def heights(self):
        """Give the untouched rock a height: just above what lies next to it, rising in steps away from the floor."""
        w, h, L = self.w, self.h, self.L
        fixed = [(x, y) for y in range(h) for x in range(w) if L[y][x] is not None]
        new = {}
        for y in range(h):
            for x in range(w):
                if L[y][x] is None:
                    d = min(max(abs(x - a), abs(y - b)) for a, b in fixed)
                    near = max(L[b][a] for a, b in fixed if max(abs(x - a), abs(y - b)) <= max(d, 2) + 1)
                    new[(x, y)] = near + 1 + min(1, (d - 1) // 4)
        raw = dict(new)                         # long straight contours: every 4 x 4 block of rock shares one height
        for (x, y) in raw:
            new[(x, y)] = max(v for (a, b), v in ((q, raw.get(q)) for q in ((x // 4 * 4 + i, y // 4 * 4 + j) for i in range(4) for j in range(4))) if v is not None)
        top = max(new.values())
        for k in range(2, top + 1):             # no contour line thinner than two cells
            for rep in range(3):
                m = lambda x, y: (new.get((min(max(x, 0), w - 1), min(max(y, 0), h - 1)), 0) >= k) or (L[min(max(y, 0), h - 1)][min(max(x, 0), w - 1)] or 0) >= k
                for (x, y), v in list(new.items()):
                    if v >= k and ((not m(x - 1, y) and not m(x + 1, y)) or (not m(x, y - 1) and not m(x, y + 1))):
                        new[(x, y)] = k - 1
        for (x, y), v in new.items():
            L[y][x] = v

    def drops(self):
        """A drop of 2 or more to the south gets one more row of cliff per level."""
        for x in range(self.w):
            y = 0
            while y < self.h - 1:
                k, n = self.L[y][x], self.L[y + 1][x]
                if k - n >= 2 and y + 2 < self.h:
                    self.L[y + 1][x], self.rock[y + 1][x] = k - 1, True
                y += 1

    def role(self, x, y):
        w, h, L = self.w, self.h, self.L
        k = L[y][x]
        low = lambda i, j: L[min(max(y + j, 0), h - 1)][min(max(x + i, 0), w - 1)] < k
        u, d, l, r = low(0, -1), low(0, 1), low(-1, 0), low(1, 0)
        if (l and r) or (u and d): print('cliff 1 wide at', (x, y), k)
        for a, b, n, i, j in ((d, l, 'SW', -1, 1), (d, r, 'SE', 1, 1), (u, l, 'NW', -1, -1), (u, r, 'NE', 1, -1)):
            if a and b: return n, i, j
        for a, n in ((d, 'S'), (l, 'W'), (r, 'E'), (u, 'N')):
            if a: return n, 0, 0
        for i, j, n in ((-1, 1, 'csw'), (1, 1, 'cse'), (-1, -1, 'cnw'), (1, -1, 'cne')):
            if low(i, j): return n, 0, 0
        return 'in', 0, 0

    def under(self, x, y):
        x, y = min(max(x, 0), self.w - 1), min(max(y, 0), self.h - 1)
        return 'R' if self.rock[y][x] else 'p' if self.g.g[y][x] == 'p' else 'g'

    def draw(self):
        g = self.g
        for y in range(self.h):
            for x in range(self.w):
                n, i, j = self.role(x, y)
                T = self.under(x, y)
                if T != 'R':                      # the rim continues the ground behind it
                    a, b = {'S': (0, -1), 'W': (1, 0), 'E': (-1, 0), 'SW': (1, -1), 'SE': (-1, -1), 'csw': (1, -1), 'cse': (-1, -1)}.get(n, (0, 0))
                    if self.under(x + a, y + b) != 'R': T = self.under(x + a, y + b)
                if n == 'in' and T != 'R' or (x, y) in g.fix:
                    continue
                t = self.EDGE[n][T]
                if isinstance(t, dict): t = t['R' if j == 1 and self.under(x, y + 1) == 'R' and self.L[min(y + 1, self.h - 1)][x] else self.under(x + i, y + j)]
                if n == 'N' and T != 'R': print('walkable rim open to the north', (x, y))
                g.put(x, y, t, 1)
                g.open.add((x, y))

    def stairs(self, x0, x1, y0, y1):
        """Stairs through the cliff rows y0..y1; the posts stand on x0 and x1, you walk between them."""
        g = self.g
        if 'p' in g.g[y0 - 1][x0:x1 + 1]:         # a worn landing around the top and the foot
            for y in (y0 - 2, y0 - 1, y1 + 1, y1 + 2):
                for x in range(x0 - 1, x1 + 2):
                    if not self.rock[y][x]: g.g[y][x] = 'p'
        for y in range(y0, y1 + 1):
            top = 'R' if self.rock[y][x0] else self.under(x0, y0 - 1)
            a, b = {'g': (0x3b8, 0x3ba), 'p': (0x3f3, 0x3f4), 'R': (0x3e7, 0x3cf)}[top]
            g.put(x0, y, a, 1); g.put(x1, y, b, 1)
            for x in range(x0 + 1, x1): g.put(x, y, 0x3b9, 0)
        top = self.under(x0, y0 - 1)
        g.put(x0, y0 - 1, 0x39d if top == 'g' else 0x3ff); g.put(x1, y0 - 1, 0x39e if top == 'g' else 0x39c)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1): g.open.add((x, y))

    def cave(self, x, y):
        """Cave mouth: opening at x, y in the lower of two cliff rows."""
        s2 = 'p' in self.g.g[y + 1][x - 1:x + 2]
        for i, t in enumerate((0xed, 0xee, 0xef, 0xf5, 0xf6, 0xf7) + ((0x117, 0x11f, 0x2c3) if s2 else (0xfd, 0xfe, 0xff))):
            self.g.put(x - 1 + i % 3, y - 1 + i // 3, t)
            if s2 and i > 5: self.g.g[y + 1][x - 7 + i] = 'p'


def canyon():
    W, H = 64, 66
    g = GMap(W, H, 61, seed=3)
    g.boards, g.open = set(), set()
    c = Canyon(g)
    # canyon floor (0): entrance basin, river valley, the winding pass in the east, side pockets
    for r in ((6, 47, 30, 58), (9, 59, 26, 60), (4, 51, 6, 55), (24, 38, 55, 59), (30, 60, 57, 61), (52, 48, 59, 60),
              (48, 21, 57, 28), (48, 28, 53, 36), (42, 28, 47, 33), (48, 33, 57, 42), (48, 37, 56, 47), (30, 39, 50, 46)):
        c.flat(0, *r)
    # west shelf (1)
    for r in ((13, 37, 28, 44), (13, 45, 23, 46), (8, 38, 13, 41)): c.flat(1, *r)
    # long middle terrace (2)
    for r in ((9, 20, 41, 33), (12, 34, 30, 36), (31, 34, 41, 37), (6, 24, 9, 31), (42, 21, 47, 27)): c.flat(2, *r)
    # high ground: dig plateau (4), north-west ledge (4), north-east ledge (3)
    for r in ((21, 8, 38, 19), (25, 20, 33, 21), (23, 6, 30, 8)): c.flat(4, *r)
    for r in ((6, 10, 16, 16), (10, 17, 13, 19), (9, 8, 13, 10)): c.flat(4, *r)
    for r in ((43, 9, 57, 18), (43, 19, 52, 20), (47, 7, 54, 9)): c.flat(3, *r)
    # buttes left standing in the valley
    for x0, y0, x1, y1 in ((32, 44, 38, 49), (23, 49, 27, 53), (46, 47, 51, 51), (10, 51, 14, 54), (15, 25, 19, 29), (31, 26, 35, 29)):
        k = c.L[y0][x0]
        c.wall(k + 1, x0, y0, x1, y1); c.wall(k + 2, x0 + 1, y0 + 1, x1 - 1, y1 - (1 if y1 - y0 < 4 else 2))
    c.wall(3, 42, 34, 47, 36)
    c.heights()
    c.wall(2, 2, 42, 12, 45); c.wall(1, 6, 46, 12, 46)               # the tunnel wall
    c.wall(6, 23, 2, 32, 4); c.wall(5, 23, 5, 30, 5)                 # the wall of the dig site
    c.drops()
    # the dry riverbed
    def river(pts, w):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0))
            for i in range(n + 1):
                x, y = x0 + round((x1 - x0) * i / n), y0 + round((y1 - y0) * i / n)
                for j in range(y, y + w):
                    for k in range(x, x + w):
                        if not c.rock[j][k]: g.g[j][k] = 'p'
    river([(52, 21), (52, 27), (48, 30), (48, 34), (51, 38), (50, 42), (42, 42), (40, 40), (30, 41), (29, 47), (31, 53), (38, 55), (43, 53)], 4)
    g.rect(48, 36, 57, 38, 'p')
    river([(18, 47), (18, 48), (12, 48), (8, 47)], 2); river([(17, 45), (17, 43), (22, 40), (25, 38), (25, 37)], 3)          # worn trails
    river([(24, 35), (24, 33), (28, 29), (28, 23)], 4); river([(28, 20), (28, 14), (25, 10), (25, 6)], 4)
    g.rect(24, 6, 29, 9, 'p'); g.rect(33, 10, 36, 12, 'p'); g.rect(22, 15, 24, 17, 'p')
    river([(43, 22), (40, 22), (30, 24)], 3); river([(43, 18), (43, 15), (49, 12)], 3); isle(g, 9, 10, [(1, 4), (0, 5), (0, 6), (1, 6), (1, 5), (2, 4)], 'p')
    g.rect(8, 47, 10, 47, 'g'); g.rect(8, 48, 11, 49, 'p')
    c.stairs(17, 20, 46, 46); c.stairs(24, 27, 36, 36); c.stairs(28, 31, 21, 22); c.stairs(10, 13, 19, 20)
    c.stairs(43, 46, 20, 20); c.stairs(43, 46, 27, 28)
    c.cave(9, 46); c.cave(27, 5)
    # one-way ledge across the pass
    for x in range(48, 58): g.put(x, 37, 0x363 if x == 48 else 0x365 if x == 57 else 0x364)
    for x in (33, 36, 39): g.put(x, 42, 0x38)                        # three stones in a row: a hint in the story
    for x, y in ((10, 18), (13, 18)): g.put(x, y, 0x39)              # leaves a gap of two for the cracked rocks
    posts(g, 21, 24, 18); posts(g, 34, 37, 18); posts(g, 32, 36, 9)  # dig camp fences
    g.put(7, 48, 0x43); g.put(7, 49, 0x4b)
    # the oasis
    g.rect(50, 54, 56, 57, 'w'); g.rect(51, 53, 55, 58, 'w'); g.rect(49, 55, 49, 56, 'g')
    c.draw()
    for x, y in ((57, 52), (47, 57)): pine(g, x, y)
    for x, y in ((48, 53), (58, 56), (54, 50), (53, 49)): reed(g, x, y)
    for x, y in ((50, 52), (52, 51), (50, 60), (57, 55), (53, 52), (49, 58), (57, 57)): g.put(x, y, 0x3a)
    for x, y in ((49, 54), (57, 59), (56, 52), (52, 60)): g.put(x, y, 0x32)
    # dry scrub
    for q in ((7, 25, 11, 29), (12, 30, 16, 32), (53, 40, 57, 44), (16, 54, 22, 57), (18, 57, 24, 59), (45, 11, 50, 14), (49, 13, 54, 15), (22, 28, 26, 31), (42, 29, 43, 31), (15, 40, 19, 42), (36, 57, 41, 60),
              (7, 12, 9, 14), (54, 24, 57, 27)):
        for y in range(q[1], q[3] + 1):
            for x in range(q[0], q[2] + 1):
                if not c.rock[y][x] and g.g[y][x] == 'g' and (x, y) not in g.fix: g.g[y][x] = 't'
    soften(g, 't', 9, (1, 1, W - 2, H - 2))
    # loose rocks and small stone needles
    rnd = random.Random(12)
    free = lambda x, y: not c.rock[y][x] and (x, y) not in g.fix and g.g[y][x] in 'gp'
    n = 0
    for k in range(9000):
        x, y = rnd.randint(4, W - 5), rnd.randint(6, H - 5)
        big = rnd.random() < .3
        s2 = 2 if big else 1
        if n < 46 and all(free(x + i, y + j) for i in range(-1, s2 + 1) for j in range(-1, s2 + 1)) and len({g.g[y + j][x + i] for i in range(-1, s2 + 1) for j in range(-1, s2 + 1)}) == 1:
            p = g.g[y][x] == 'p'
            for i in range(4 if big else 1):
                g.put(x + i % 2, y + i // 2, ((0xa0, 0xa2, 0x11a, 0x11b) if p else (0xe8, 0xea, 0xf8, 0xfa))[i] if big else 0x38 if p else 0x39, 1)
            n += 1
    scatter(g, 5, (4, 6, W - 5, H - 5), ((0x3a, 9), (0x32, 1)), 50)
    ragged(g, 9, people('HollowedCanyon'), lambda x, y: not c.rock[y][x]); dress(g, 10, people('HollowedCanyon'), DRY)
    sand(g); water(g)
    return g


# ---------------------------------------------------------------- people, items, stories
def swap(prefix, label, want, have_text, give, n, flag, ask, thanks, after):
    """Small side quest: bring item `want`, get `give`. ask/have/thanks/after are s_() texts."""
    P = prefix + '_EventScript_' + label
    T = prefix + '_Text_' + label
    return '''%(P)s::
	lock
	faceplayer
	goto_if_set %(flag)s, %(P)sAfter
	checkitem %(want)s
	goto_if_eq VAR_RESULT, TRUE, %(P)sHave
	msgbox %(T)sAsk
	release
	end

%(P)sHave::
	msgbox %(T)sHave, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(P)sNo
	checkitemspace %(give)s, %(n)d
	goto_if_eq VAR_RESULT, FALSE, %(P)sFull
	removeitem %(want)s
	msgbox %(T)sThanks
	giveitem %(give)s, %(n)d
	setflag %(flag)s
	release
	end

%(P)sNo::
	msgbox %(T)sAsk
	release
	end

%(P)sFull::
	msgbox %(T)sFull
	release
	end

%(P)sAfter::
	msgbox %(T)sAfter
	release
	end

%(T)sAsk:
%(ask)s

%(T)sHave:
%(have)s

%(T)sThanks:
%(thanks)s

%(T)sFull:
%(full)s

%(T)sAfter:
%(after)s

''' % dict(P=P, T=T, want=want, give=give, n=n, flag=flag, ask=s_(ask), have=s_(have_text), thanks=s_(thanks),
           full=s_('Your BAG is full! Make some room/and come back.'), after=s_(after))


def gift(prefix, label, give, n, flag, text, after):
    P, T = prefix + '_EventScript_' + label, prefix + '_Text_' + label
    return '''%(P)s::
	lock
	faceplayer
	goto_if_set %(flag)s, %(P)sAfter
	msgbox %(T)s
	checkitemspace %(give)s, %(n)d
	goto_if_eq VAR_RESULT, FALSE, %(P)sFull
	giveitem %(give)s, %(n)d
	setflag %(flag)s
	release
	end

%(P)sFull::
	msgbox %(T)sFull
	release
	end

%(P)sAfter::
	msgbox %(T)sAfter
	release
	end

%(T)s:
%(t)s

%(T)sFull:
%(full)s

%(T)sAfter:
%(a)s

''' % dict(P=P, T=T, give=give, n=n, flag=flag, t=s_(text), full=s_('Your BAG is full! Make some room/and come back.'), a=s_(after))


def ball(prefix, label, item):
    return '%s_EventScript_%s::\n\tfinditem %s\n\tend\n\n' % (prefix, label, item)


def plaque(prefix, label, text):
    return npc_block(prefix, label, text, 'MSGBOX_SIGN')


FLAGS = {'FLAG_ITEM_DUSKMURK_TOWN_LEAF_STONE': 0x4D0, 'FLAG_DUSKMURK_HERBALIST_QUEST': 0x4D1, 'FLAG_ITEM_DUSKMURK_MARSH_BIG_ROOT': 0x4D2,
         'FLAG_DUSKMURK_MARSH_HERMIT_GIFT': 0x4D3, 'FLAG_ITEM_HOLLOWED_CANYON_FIRE_STONE': 0x4D4, 'FLAG_HOLLOWED_CANYON_PROSPECTOR_QUEST': 0x4D5}


KEEP = {'DuskmurkTown': ('OldWoman', 'Boy', 'Sailor', 'Fisher', 'TownSign'), 'DuskmurkMarsh': ('Sammy', 'Anthony', 'ItemGreatBall', 'ItemSuperPotion'),
        'HollowedCanyon': ('Hiker', 'Picnicker', 'Camper', 'Guard', 'ItemSuperPotion', 'ItemHyperPotion', 'Sign')}


def clean(name):
    """Back to the people and signs the map had before this script, so it can run again and again."""
    f = 'data/maps/%s/map.json' % name
    m = json.load(open(f))
    for k in ('object_events', 'bg_events'):
        m[k] = [o for o in m[k] if o.get('script', '').split('_EventScript_')[-1] in KEEP[name]]
    _dump(f, m)


def apply_town():
    p, e = 'DuskmurkTown', 'DuskmurkTown_EventScript_'
    g, _ = town()
    text = (swap(p, 'Herbalist', 'ITEM_TINY_MUSHROOM', 'Oh! Is that a TINYMUSHROOM?/May I have it?', 'ITEM_MIRACLE_SEED', 1, 'FLAG_DUSKMURK_HERBALIST_QUEST',
                 "I brew tea against the fog cough,/but I ran out of mushrooms.|A TINYMUSHROOM would do. They hide/in the marsh, under the red trees.",
                 'Wonderful! The whole town will/breathe easier tonight.|Please take this. It fell from the/oldest tree in the marsh.',
                 'The tea is brewing. Mind the hedge!/Only a thin tree blocks my old path.')
            + npc_block(p, 'BellKeeper', "This is the BELL TOWER. We rang it/for anyone lost in the fog.|Since the white coats came to the/island, the bell rings by itself.|I locked the door. I will not go/up there again.")
            + npc_block(p, 'Girl', "The fog ate the old boardwalk, so/nobody visits the west islet now.|You would need a POKéMON that can/SURF to get there!")
            + npc_block(p, 'Reedcutter', "I cut reeds, my wife weaves them./Everything here is made of reeds.|Well, except the GYM. That one is/made of vines and bad dreams.")
            + npc_block(p, 'Dockhand', "Mind the gaps between the planks.|I dropped a pearl near the lookout/sign up north. Never found it.")
            + plaque(p, 'TowerDoor', "BELL TOWER/The door is chained shut.")
            + plaque(p, 'Memorial', "To those the fog kept./May the guardian of the sea/carry them home.")
            + plaque(p, 'LookoutSign', "MURKWATER LOOKOUT/On clear days you can see the sea.|Someone scratched below:/There are no clear days.")
            + ball(p, 'ItemLeafStone', 'ITEM_LEAF_STONE'))
    apply(p, g, 'Marsh', border=g4data.SEA,
          at={e + 'OldWoman': (26, 8, 'MOVEMENT_TYPE_FACE_RIGHT'), e + 'Boy': (47, 23), e + 'Sailor': (28, 54), e + 'Fisher': (20, 32, 'MOVEMENT_TYPE_FACE_LEFT')},
          warps=[(24, 23), (35, 23), (5, 38), (44, 37), (49, 18), (32, 52)],
          signs={e + 'TownSign': (31, 22)},
          connections=[{'map': 'MAP_DUSKMURK_MARSH', 'offset': 0, 'direction': 'up'}],
          add_objects=[obj('OBJ_EVENT_GFX_WOMAN_2_FRLG', 46, 38, e + 'Herbalist', 'MOVEMENT_TYPE_FACE_LEFT'),
                       obj('OBJ_EVENT_GFX_OLD_MAN_1', 12, 23, e + 'BellKeeper', 'MOVEMENT_TYPE_FACE_LEFT'),
                       obj('OBJ_EVENT_GFX_LITTLE_GIRL_FRLG', 27, 38, e + 'Girl', 'MOVEMENT_TYPE_LOOK_AROUND'),
                       obj('OBJ_EVENT_GFX_FAT_MAN_FRLG', 11, 36, e + 'Reedcutter', 'MOVEMENT_TYPE_FACE_RIGHT'),
                       obj('OBJ_EVENT_GFX_SAILOR_FRLG', 38, 55, e + 'Dockhand', 'MOVEMENT_TYPE_FACE_RIGHT'),
                       item_ball(55, 51, e + 'ItemLeafStone', 'FLAG_ITEM_DUSKMURK_TOWN_LEAF_STONE'), cut_tree(53, 41)],
          add_signs=[sign(9, 21, e + 'TowerDoor')] + [sign(x, y, e + 'Memorial') for x, y in ((4, 24), (6, 24), (4, 26), (6, 26))] + [
                     sign(33, 12, e + 'LookoutSign'),
                     hidden(35, 12, 'ITEM_PEARL', 'FLAG_HIDDEN_ITEM_ROUTE4_GREAT_BALL'),
                     hidden(5, 25, 'ITEM_SPELL_TAG', 'FLAG_HIDDEN_ITEM_ROUTE3_ORAN_BERRY'),
                     hidden(10, 51, 'ITEM_RARE_CANDY', 'FLAG_HIDDEN_ITEM_CERULEAN_CITY_RARE_CANDY')],
          add_script=text)
    set_heal('HEAL_LOCATION_VIRIDIAN_CITY', 'MAP_DUSKMURK_TOWN', 24, 24, 'MAP_DUSKMURK_TOWN_POKEMON_CENTER_1F')


def apply_marsh():
    p, e = 'DuskmurkMarsh', 'DuskmurkMarsh_EventScript_'
    g = marsh()
    text = (trainer_block(p, 'Colton', 'TRAINER_BUG_CATCHER_COLTON', 'Shh! You scared off a SURSKIT!', 'Now you scared off my team too!', 'The bugs all sit on the west shore,/away from the plank bridge.')
            + trainer_block(p, 'Greg', 'TRAINER_BUG_CATCHER_GREG', 'That tunnel is dark. My bugs glow!/Want to see?', 'Lights out...', 'The tunnel goes right under the/island and out into the canyon.')
            + trainer_block(p, 'Mark', 'TRAINER_POKEMANIAC_MARK', 'You cut your way in here too?/Then you know what lives here!', 'Dragged under!', 'Slimy things live in this pool./I come to look at them. Quietly.')
            + gift(p, 'Hermit', 'ITEM_DUSK_BALL', 3, 'FLAG_DUSKMURK_MARSH_HERMIT_GIFT',
                   "Hm? A visitor. It has been years.|I left the city to get away from/HELIX and its shiny signs.|Take these. They work best where/the light does not reach.",
                   "Red trees mark the old burial/islands. The best things grow there.")
            + npc_block(p, 'Ranger', "The planks are old, but they hold./Straight over the lake, then east.|The long way round the west shore is/full of tall grass, but you may/find a clearing there.")
            + ball(p, 'ItemBigRoot', 'ITEM_BIG_ROOT'))
    set_party('TRAINER_BUG_CATCHER_COLTON', [('Surskit', 14), ('Spinarak', 15)])
    set_party('TRAINER_BUG_CATCHER_GREG', [('Volbeat', 15), ('Illumise', 15)])
    set_party('TRAINER_POKEMANIAC_MARK', [('Goomy', 20), ('Croagunk', 21)])
    apply(p, g, 'Marsh',
          at={e + 'Sammy': (22, 44, 'MOVEMENT_TYPE_FACE_RIGHT'), e + 'Anthony': (31, 24, 'MOVEMENT_TYPE_FACE_DOWN'),
              e + 'ItemGreatBall': (34, 32), e + 'ItemSuperPotion': (4, 48)},
          warps=[(44, 7)], connections=[{'map': 'MAP_DUSKMURK_TOWN', 'offset': 0, 'direction': 'down'}],
          add_objects=[trainer('OBJ_EVENT_GFX_BUG_CATCHER_FRLG', 13, 35, e + 'Colton', 'MOVEMENT_TYPE_FACE_LEFT', 4),
                       trainer('OBJ_EVENT_GFX_BUG_CATCHER_FRLG', 45, 13, e + 'Greg', 'MOVEMENT_TYPE_FACE_LEFT', 3),
                       trainer('OBJ_EVENT_GFX_POKE_MANIAC_FRLG', 54, 48, e + 'Mark', 'MOVEMENT_TYPE_FACE_DOWN', 3),
                       obj('OBJ_EVENT_GFX_OLD_MAN_2', 18, 11, e + 'Hermit'),
                       obj('OBJ_EVENT_GFX_CAMPER_FRLG', 26, 53, e + 'Ranger', 'MOVEMENT_TYPE_FACE_RIGHT'),
                       item_ball(55, 21, e + 'ItemBigRoot', 'FLAG_ITEM_DUSKMURK_MARSH_BIG_ROOT'), cut_tree(42, 45)],
          add_signs=[hidden(37, 25, 'ITEM_TINY_MUSHROOM', 'FLAG_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM'),
                     hidden(32, 34, 'ITEM_TINY_MUSHROOM', 'FLAG_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM_2'),
                     hidden(16, 32, 'ITEM_BIG_MUSHROOM', 'FLAG_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM'),
                     hidden(55, 37, 'ITEM_BIG_MUSHROOM', 'FLAG_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM_2'),
                     hidden(2, 55, 'ITEM_ETHER', 'FLAG_HIDDEN_ITEM_MT_MOON_B2F_ETHER'),
                     hidden(9, 14, 'ITEM_REVIVE', 'FLAG_HIDDEN_ITEM_ROUTE9_CHESTO_BERRY')],
          add_script=text)


def apply_canyon():
    p, e = 'HollowedCanyon', 'HollowedCanyon_EventScript_'
    g = canyon()
    text = (trainer_block(p, 'Liam', 'TRAINER_CAMPER_LIAM', 'I climbed down and now I cannot get/back up! Battle me!', 'Today is not my day.', 'The ledge in this pass only goes/one way: down to the river.')
            + trainer_block(p, 'Herman', 'TRAINER_POKEMANIAC_HERMAN', 'Fossils! Bones! Teeth!/This river bed has them all!', 'Extinct...', 'A long time ago this whole valley/was under water.')
            + swap(p, 'Prospector', 'ITEM_RED_SHARD', 'That is my lucky RED SHARD!/Can I have it back?', 'ITEM_HARD_STONE', 1, 'FLAG_HOLLOWED_CANYON_PROSPECTOR_QUEST',
                   "I lost my lucky RED SHARD down in/the dry river.|I was resting by three stones, all/in a row. It must be close to them.",
                   'You found it! My luck is back.|Here, this stone is no good for/digging, but it packs a punch.',
                   'With my luck back, I may find gold/before HELIX digs it all up!')
            + npc_block(p, 'Traveler', "Water! Real water!|The river dried up when the digging/started. Only this pool is left.")
            + npc_block(p, 'Worker', "I drive the drill for HELIX. Good/pay, no questions.|They want something that fell from/the sky, not gold.")
            + ball(p, 'ItemFireStone', 'ITEM_FIRE_STONE'))
    set_party('TRAINER_CAMPER_LIAM', [('Rockruff', 21), ('Sandile', 22)])
    set_party('TRAINER_POKEMANIAC_HERMAN', [('Cranidos', 21), ('Shieldon', 22)])
    apply(p, g, 'Canyon', border=[[0x471, 0x471], [0x471, 0x471]],
          at={e + 'Hiker': (23, 48, 'MOVEMENT_TYPE_FACE_LEFT'), e + 'Picnicker': (48, 18, 'MOVEMENT_TYPE_FACE_LEFT'), e + 'Camper': (22, 34, 'MOVEMENT_TYPE_FACE_RIGHT'),
              e + 'Guard': (27, 6), e + 'ItemSuperPotion': (4, 52), e + 'ItemHyperPotion': (56, 24)},
          warps=[(9, 46), (27, 5)], signs={e + 'Sign': (7, 49)},
          add_objects=[trainer('OBJ_EVENT_GFX_CAMPER_FRLG', 48, 31, e + 'Liam', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
                       trainer('OBJ_EVENT_GFX_POKE_MANIAC_FRLG', 36, 51, e + 'Herman', 'MOVEMENT_TYPE_FACE_LEFT', 4),
                       obj('OBJ_EVENT_GFX_HIKER_FRLG', 21, 39, e + 'Prospector', 'MOVEMENT_TYPE_FACE_DOWN'),
                       obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 51, 60, e + 'Traveler', 'MOVEMENT_TYPE_FACE_UP'),
                       obj('OBJ_EVENT_GFX_WORKER_M', 34, 13, e + 'Worker', 'MOVEMENT_TYPE_LOOK_AROUND'),
                       item_ball(11, 9, e + 'ItemFireStone', 'FLAG_ITEM_HOLLOWED_CANYON_FIRE_STONE'), smash_rock(11, 18), smash_rock(12, 18)],
          add_signs=[hidden(36, 43, 'ITEM_RED_SHARD', 'FLAG_HIDDEN_ITEM_ROUTE4_PERSIM_BERRY'),
                     hidden(57, 56, 'ITEM_STARDUST', 'FLAG_HIDDEN_ITEM_ROUTE4_RAZZ_BERRY'),
                     hidden(7, 15, 'ITEM_RARE_CANDY', 'FLAG_HIDDEN_ITEM_ROUTE9_RARE_CANDY'),
                     hidden(50, 7, 'ITEM_ETHER', 'FLAG_HIDDEN_ITEM_ROUTE9_ETHER'),
                     hidden(7, 25, 'ITEM_REVIVE', 'FLAG_HIDDEN_ITEM_MT_MOON_B1F_TINY_MUSHROOM_3'),
                     hidden(56, 33, 'ITEM_SOFT_SAND', 'FLAG_HIDDEN_ITEM_MT_MOON_B1F_BIG_MUSHROOM_3')],
          add_script=text)
    # the guard steps aside on open ground now (his old path went up into the wall)
    f = 'data/maps/HollowedCanyon/scripts.inc'
    t = open(f).read().replace('_GuardAside:\n\twalk_right\n\twalk_right\n\twalk_up\n', '_GuardAside:\n\twalk_right\n\twalk_right\n\twalk_down\n')
    open(f, 'w').write(t)


if __name__ == '__main__':
    for k, v in FLAGS.items(): add_flag(k, 'FLAG_UNUSED_0x%X' % v)
    for n in KEEP: clean(n)
    apply_town(); apply_marsh(); apply_canyon()
    os.makedirs('/tmp/gloam', exist_ok=True)
    for n in ('DuskmurkTown', 'DuskmurkMarsh', 'HollowedCanyon'): pic(n)
