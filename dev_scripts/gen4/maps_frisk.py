#!/usr/bin/env python3
"""Friskhold (island 3) in the Gen 4 look: Glacia City, Frostbite Route, Snowmelt Grotto (new, optional), Glacia house 3 (new).
Run from the repo root; safe to run again."""
import json, math, os, random, sys
sys.path[:0] = ['dev_scripts/gen4', 'dev_scripts/maps']
import numpy as np
import refs, shmap
import gen4map
from gen4map import GMap
import g4data
from g4data import apply, new_map, hidden, item_ball, cut_tree, smash_rock, boulder, picture
from shmap import obj, trainer, warp, sign, npc_block, trainer_block, s_

OUT = '/tmp/frisk'
# props that stand on plain snow count as snow for their neighbours, so paths next to them keep their edges
for _t in (0x344, 0x34c, 0x32, 0x39, 0x38, 0x13, 0x1b, 0x23, 0x70, 0x6e, 0x72, 0x43, 0x4a, 0x4b, 0x52, 0x33e, 0x346, 0x34e, 0x309, 0x311, 0x312, 0x319, 0x31a, 0x31c, 0x321, 0x322, 0x327, 0x330, 0x331):
    gen4map.CL[_t] = 'g'


def reset(name, scripts, warps):
    """Forget what an earlier run of this script added, so a second run gives the same map."""
    p = 'data/maps/%s/map.json' % name
    m = json.load(open(p))
    m['object_events'] = [o for o in m['object_events'] if o['script'].replace(name + '_EventScript_', '') in scripts]
    m['bg_events'] = [s for s in m['bg_events'] if s.get('script', '').replace(name + '_EventScript_', '') in scripts]
    m['warp_events'] = m['warp_events'][:warps]
    shmap._dump(p, m)


# ================================================================== props of set 4 (Cerulean) used in the city
def hfence(g, x0, x1, y, left=0x321, right=0x322):
    for x in range(x0, x1 + 1):
        g.put(x, y, left if x == x0 else right if x == x1 else 0x309)


def yard(g, x0, y0, x1, y1, gaps=(), top=True):
    """White fence around a garden; gaps = open cells in the bottom or top row."""
    for y in range(y0, y1 + 1):
        g.put(x0, y, 0x330 if y == y0 and top else 0x31a if y == y1 else 0x312)
        g.put(x1, y, 0x331 if y == y0 and top else 0x327 if y == y1 else 0x319)
    for y in ((y0, y1) if top else (y1,)):
        for x in range(x0 + 1, x1):
            if (x, y) in gaps: continue
            g.put(x, y, 0x322 if (x + 1, y) in gaps else 0x321 if (x - 1, y) in gaps else 0x309)


def lamp(g, x, y):
    """Blue street lamp, 3 tall, y = the foot (on snow)."""
    def at(j): return g.g[y + j][x]
    path = lambda j: at(j) == 'p'
    g.put(x, y, 0x34e)
    g.put(x, y - 1, 0x347 if path(-1) and not path(0) else 0x346)
    g.put(x, y - 2, 0x33f if path(-2) else 0x33e)


def bridge(g, x, y0, y1):
    """The big ice bridge, 5 wide (3 to walk on), y0 = the row with the top balls, y1 = last row (pedestals)."""
    rows = [(0x341, None, None, None, 0x343), (0x349, 0x34a, 0x342, 0x352, 0x34b)]
    n = y1 - y0 - 3
    body = [(0x359, 0x34a, 0x342, 0x352, 0x35b), (0x361, 0x34a, 0x342, 0x352, 0x363)] * (n // 2 + 1)
    rows += ([(0x351, 0x34a, 0x342, 0x352, 0x353)] if n % 2 else []) + body[:n - n % 2]
    rows += [(0x369, 0x34a, 0x342, 0x352, 0x36b), (0x371, 0x34a, 0x342, 0x352, 0x373)]
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            if t: g.put(x + i, y0 + j, t)
    for i, t in enumerate((0x360, 0x36a, 0x358)): g.put(x + 1 + i, y1 + 1, t)
    for j, t in ((0, 0x344), (1, 0x34c), (y1 - y0 - 1, 0x344), (y1 - y0, 0x34c)): g.put(x + 5, y0 + j, t)


def bush(g, *pts):
    for x, y in pts: g.put(x, y, 0x32)


def rock(g, *pts):
    for x, y in pts: g.put(x, y, 0x39)


def sea_rock(g, x, y):
    for i, t in enumerate((0x110, 0x111, 0x118, 0x119)): g.put(x + i % 2, y + i // 2, t)


def small_rock(g, x, y):
    for i, t in enumerate((0x1cd, 0x1ce, 0x1d5, 0x1d6)): g.put(x + i % 2, y + i // 2, t)


def grove(g, x0, y0, x1, y1, holes=()):
    """Ragged wood: trees on a 2 x 2 grid; holes = (col, row) of missing trees. y1 is the trunk row."""
    for y in range(y0, y1 - 1, 2):
        for x in range(x0, x1, 2):
            if (x, y) not in holes: g.tree(x, y)


def people(name):
    """Where people, items, signs and doors of a map are: decoration keeps away from them."""
    m = json.load(open('data/maps/%s/map.json' % name))
    return {(o['x'], o['y']) for c in ('object_events', 'warp_events', 'bg_events', 'coord_events') for o in m[c]}


def lawn(g, cx, cy, rx, ry, seed=0):
    """Bright snow with a soft round outline (never thinner than 2 cells, so every edge tile exists)."""
    n = random.Random(seed); a, c = n.uniform(0, 6.3), n.uniform(0, 6.3)
    def inside(x, y):
        if not (0 < x < g.w - 1 and 0 < y < g.h - 1) or any(g.g[y + j][x + i] not in 'gl' or (x + i, y + j) in g.fix or g.lv[y + j][x + i] for i in (-1, 0, 1) for j in (-1, 0, 1)): return False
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
    G = lambda x, y: g.g[y][x] if 0 <= x < g.w and 0 <= y < g.h and (x, y) not in g.fix and not g.lv[y][x] else '#'
    side = lambda x, y, c: [d for d in ((0, -1), (1, 0), (0, 1), (-1, 0)) if G(x + d[0], y + d[1]) == c]
    cells = [(x, y) for y in range(1, g.h - 1) for x in range(1, g.w - 1)]
    off = [q for q in cells if G(*q) == 't' and len(side(*q, 't')) == 2 and len(side(*q, 'g')) == 2 and side(*q, 'g')[0][0] != -side(*q, 'g')[1][0] and r.random() < .75]
    on = [q for q in cells if G(*q) == 'g' and len(side(*q, 't')) == 1 and len(side(*q, 'g')) == 3 and r.random() < .3
          and not any((q[0] + i, q[1] + j) in busy for i in (-1, 0, 1) for j in (-1, 0, 1))]
    g.cells(off, 'g'); g.cells([q for q in on if side(*q, 't')], 't')


FOOT, PINE = 0x3a, [(0, -1, 0x16), (1, -1, 0x17), (0, 0, 0x1e), (1, 0, 0x1f), (0, 1, 0x26), (1, 1, 0x27)]
SNOWY = [[(0, 0, FOOT), (1, 0, FOOT), (0, 1, FOOT)], PINE, [(0, 0, 0x32), (1, 0, 0x32)], [(0, -1, 0x13), (0, 0, 0x1b), (0, 1, 0x23)], [(0, 0, 0x39), (1, 1, FOOT)], [(0, 0, 0x32), (-1, 1, FOOT), (0, 1, FOOT)]]


def dress(g, seed, busy, kinds=SNOWY):
    """Exact lawn edges, and something small in every stretch of snow that is still empty; solid things keep a free ring around them."""
    old = g.build
    def build(*a, **k):
        b, bad = old(*a, **k)
        for y in range(g.h):
            for x in range(g.w):
                if g.g[y][x] != 'l' or (x, y) in g.fix: continue
                e = lambda i, j: g.g[min(max(y + j, 0), g.h - 1)][min(max(x + i, 0), g.w - 1)] != 'l'
                u, d, l, q = e(0, -1), e(0, 1), e(-1, 0), e(1, 0)
                t = (0xbb if l else 0xbd if q else 0xbc) if u else (0xcb if l else 0xcd if q else 0xcc) if d else 0xc3 if l else 0xc5 if q else \
                    next((t for i, j, t in ((-1, -1, 0xb2), (1, -1, 0xc2), (-1, 1, 0xba), (1, 1, 0xca)) if e(i, j)), 0xc4)
                b[y, x] = refs.full(t, g.sec)
        G = lambda x, y: '#' if (x, y) in g.fix else g.g[min(max(y, 0), g.h - 1)][min(max(x, 0), g.w - 1)]
        for y in range(1, g.h):                  # banks of the lake and the canal where the shore steps
            for x in range(1, g.w - 1):
                c, l, q, u, ul, ur = G(x, y), G(x - 1, y), G(x + 1, y), G(x, y - 1), G(x - 1, y - 1), G(x + 1, y - 1)
                t = None
                if u != 'w': continue
                if c == 'w' and l == 'g' and q == 'w': t = 0x139 if ul == 'w' else 0x195
                elif c == 'w' and q == 'g' and l == 'w': t = 0x138 if ur == 'w' else 0x197
                elif c == 'g': t = 0x132 if ul != 'w' else 0x134 if ur != 'w' else 0x133
                if t: b[y, x] = refs.full(t, g.sec)
        r = random.Random(seed)
        plain = np.isin(b & 0x3ff, (0, 1, 8, 0xa, 0xb, 0x2a)) & ((b >> 10 & 3) == 0)
        spots = [(x, y) for y in range(2, g.h - 2) for x in range(2, g.w - 2)]
        r.shuffle(spots); n = 0
        for x, y in spots:
            if not plain[y - 2:y + 3, x - 2:x + 3].all(): continue
            kind = kinds[n % len(kinds)]
            if any(max(abs(x - p), abs(y - q)) < 3 or (max(abs(x - p), abs(y - q)) < 8 and min(abs(x - p), abs(y - q)) < 2 and any(v != FOOT for _, _, v in kind)) for p, q in busy): continue
            for i, j, v in kind: b[y + j, x + i] = refs.full(v, g.sec); plain[y + j, x + i] = False
            n += 1
        for x, y in spots:                      # narrower strips: a small pine or footprints
            if plain[y - 1:y + 3, x - 1:x + 3].all() and not any(max(abs(x - p), abs(y - q)) < 3 for p, q in busy):
                for i, j in ((0, 0), (1, 1)) if n % 2 else ((0, 1), (1, 0), (1, 1)): b[y + j, x + i] = refs.full(FOOT, g.sec); plain[y + j, x + i] = False
                n += 1
        return b, bad
    g.build = build


def bench(g, x, y):                             # 3 wide, (x, y) = left end
    g.put(x, y, 0x70); g.put(x + 1, y, 0x6e, 1); g.put(x + 2, y, 0x72)


PC = ('CERULEAN_CITY', 20, 15, 24, 19)          # door +2, +4
MART = ('CERULEAN_CITY', 27, 25, 30, 28)        # door +2, +3
GYM = ('CERULEAN_CITY', 28, 16, 34, 21)         # door +3, +5
HOUSE = ('CERULEAN_CITY', 13, 14, 18, 17)       # door +2, +3
WIDE = ('CERULEAN_CITY', 21, 25, 26, 28)        # door +2, +3
SMALL = ('CERULEAN_CITY', 31, 25, 35, 28)       # dark (locked) door +2, +3
LODGE = ('ROUTE5', 21, 21, 25, 25)              # door +2, +4
HARBOR = ('ROUTE5', 22, 32, 27, 39)             # door +2, +6, steps in the row below


def put_at(g, b, x, y):
    g.stamp(*b, x, y)


def sign2(g, x, y):
    """Wooden sign, 2 tall, y = the board."""
    g.put(x, y - 1, 0x333 if g.g[y - 1][x] == 'p' else 0x43); g.put(x, y, 0x4b)


def gym(g, x, y):
    """The gym without the railing Cerulean has beside it; door +3, +5."""
    put_at(g, GYM, x, y)
    for j in (0, 1): g.fix.pop((x + 6, y + j), None)
    g.put(x + 6, y + 1, 0x1f6); g.put(x, y + 2, 0x1f8)
    g.put(x - 1, y + 4, 0x4a); g.put(x - 1, y + 5, 0x52)              # gym statue = gym sign


def glacia():
    W, H = 58, 67
    g = GMap(W, H, 4, seed=5)
    R = g.rect
    # ---- mountains behind the city, with the pass up to Frostbite Route
    for a in [(0, 0, 21, 5, 1), (0, 0, 18, 7, 1), (0, 0, 7, 8, 1), (0, 0, 19, 2, 2), (0, 0, 15, 5, 2), (0, 0, 5, 6, 2), (0, 0, 12, 3, 3), (0, 0, 4, 1, 4),
              (32, 0, 57, 5, 1), (35, 0, 57, 7, 1), (46, 0, 57, 9, 1), (34, 0, 57, 2, 2), (38, 0, 57, 5, 2), (48, 0, 57, 7, 2), (41, 0, 57, 3, 3), (51, 0, 57, 5, 3), (46, 0, 57, 1, 4)]:
        g.cliff(*a)
    g.cliff(0, 25, 4, 31); g.cliff(0, 26, 2, 29, 2); g.cliff(0, 54, 3, 66); g.cliff(0, 56, 1, 64, 2); g.cliff(54, 57, 57, 66); g.cliff(56, 59, 57, 64, 2)                   # the canal comes out from under this rock
    # ---- water: lake, canal, sea
    R(8, 11, 15, 15, 'w'); R(10, 10, 14, 10, 'w'); R(6, 13, 16, 14, 'w'); R(7, 15, 16, 15, 'w'); R(9, 16, 14, 16, 'w')
    R(5, 27, 47, 29, 'w'); R(45, 27, 47, 58, 'w')
    R(0, 59, 57, 66, 'W'); R(0, 58, 8, 58, 'W'); R(55, 58, 57, 58, 'W'); R(0, 57, 6, 57, 'W'); R(0, 56, 3, 56, 'W')
    # ---- streets
    R(25, 0, 27, 25, 'p')
    R(25, 9, 31, 10, 'p')                                              # side path to the lookout behind the gym
    R(19, 13, 21, 20, 'p'); R(19, 13, 27, 14, 'p')                      # lake walk
    R(7, 18, 46, 20, 'p'); R(39, 17, 41, 18, 'p')
    R(8, 24, 23, 25, 'p'); R(30, 24, 43, 25, 'p'); R(19, 20, 21, 25, 'p'); R(42, 20, 44, 25, 'p'); R(23, 24, 30, 24, 'p')
    R(39, 25, 41, 26, 'p')
    R(5, 34, 43, 36, 'p'); R(38, 31, 42, 34, 'p')
    R(21, 34, 32, 46, 'p')
    R(5, 34, 6, 46, 'p'); R(5, 44, 43, 46, 'p'); R(41, 34, 43, 57, 'p')
    R(10, 55, 44, 57, 'p'); R(23, 46, 25, 57, 'p')
    R(48, 56, 53, 57, 'p')
    # ---- square: a snow garden with a basin and bright snow
    R(23, 37, 30, 43, 'g'); R(25, 39, 28, 41, 'w')
    # ---- bright snow patches
    # ---- ledges: the terraces of the city
    R(8, 22, 17, 22, 'R'); R(31, 22, 40, 22, 'R')
    # ---- woods
    grove(g, 0, 9, 4, 24, holes={(2, 13), (2, 19)}); grove(g, 52, 10, 58, 27, holes={(52, 14), (52, 18), (52, 12)}); grove(g, 50, 20, 52, 29, holes={(50, 20)})
    grove(g, 0, 32, 4, 54, holes={(2, 38), (2, 44), (2, 50)}); grove(g, 54, 26, 58, 55, holes={(54, 36), (54, 38)}); grove(g, 52, 26, 54, 32)
    grove(g, 50, 42, 54, 47)
    for x, y in ((49, 14), (5, 9), (52, 32), (22, 15)): g.tree(x, y)
    # ---- the ice bridge, plank bridges, pier
    bridge(g, 24, 25, 32); g.fix.pop((29, 25)); R(29, 25, 29, 25, 'p')      # the street runs right up to the bridge
    planks = [(45, 57, 58), (39, 27, 29), (23, 58, 61), (36, 58, 60)]
    for x, y0, y1 in planks:
        for y in range(y0, y1 + 1):
            for i in range(3): g.put(x + i, y, 0x31c5 + i)
    # ---- buildings
    gym(g, 37, 11); put_at(g, SMALL, 31, 13)
    put_at(g, PC, 8, 38); put_at(g, WIDE, 14, 39); put_at(g, MART, 35, 39)
    put_at(g, LODGE, 9, 48); put_at(g, WIDE, 15, 49); put_at(g, HARBOR, 29, 47)
    for i, t in enumerate((0xc6, 0xd9, 0xd9, 0xc7)): g.put(30 + i, 55, t)
    put_at(g, SMALL, 49, 50)
    # ---- fences and gardens
    hfence(g, 8, 18, 37)
    hfence(g, 7, 9, 53); hfence(g, 13, 15, 53); hfence(g, 19, 21, 53)
    hfence(g, 27, 28, 53); hfence(g, 36, 39, 53)
    hfence(g, 5, 22, 26); hfence(g, 31, 37, 26)
    hfence(g, 5, 20, 31); hfence(g, 32, 37, 31)
    for y in range(34, 44): g.put(44, y, 0x319 if y < 43 else 0x31c)
    for y in range(47, 53): g.put(44, y, 0x319 if y < 52 else 0x31c)
    # ---- bright snow patches
    for i, a in enumerate(((36, 9.8, 3.6, 1.7), (47.5, 12.4, 3.2, 2.6), (50.4, 35.6, 2.4, 3), (37, 50, 2.6, 1.7), (20, 9.6, 2.6, 1.6))): lawn(g, *a, i + 3)
    bench(g, 25, 38); bench(g, 11, 23); bench(g, 33, 23); bench(g, 49, 40); bench(g, 33, 33)
    # ---- lamps
    for x, y in ((23, 11), (30, 4), (18, 17), (5, 21), (23, 23), (30, 23), (36, 17), (45, 17), (23, 40), (30, 40),
                 (13, 41), (34, 41), (39, 41), (22, 52), (26, 52), (40, 52), (8, 52), (14, 52), (48, 54)):
        lamp(g, x, y)
    sign2(g, 30, 17); sign2(g, 27, 53) if 0 else None
    g.put(35, 54, 0x4c) if 0 else None
    # ---- snowy bushes, boulders, footprints
    bush(g, (22, 1), (22, 2), (31, 1), (31, 7), (22, 9), (5, 12), (5, 13), (17, 11), (24, 17), (18, 22), (41, 22), (6, 22), (7, 22), (46, 22), (47, 23), (48, 23), (49, 23),
         (23, 37), (30, 37), (23, 43), (30, 43), (25, 43), (28, 43), (9, 43), (11, 43), (15, 43), (17, 43), (36, 43), (38, 43), (4, 48), (6, 50),
         (22, 48), (27, 48), (26, 48), (39, 48), (40, 48), (36, 48), (48, 45), (48, 49), (53, 55), (49, 41), (53, 41), (48, 31))
    rock(g, (20, 7), (33, 7), (16, 9), (34, 8), (51, 11), (5, 24), (6, 32), (48, 28), (48, 38), (5, 55), (8, 56))
    for x, y in ((20, 12),  (24, 13), (16, 23), (38, 23), (49, 36), (12, 46), (51, 34)): g.put(x, y, 0x303a) if g.g[y][x] == 'g' else None
    for x, y in ((7, 61), (13, 60), (33, 61), (41, 62), (50, 61), (18, 63), (29, 63)): sea_rock(g, x, y)
    for x, y in ((10, 63), (20, 60), (37, 64), (46, 63), (48, 64), (44, 60)): small_rock(g, x, y)
    g.put(4, 57, 0x1ed); g.put(4, 58, 0x1d8)                            # shore corner beside the cliff
    dress(g, 12, people('GlaciaCity'))
    return g


# ================================================================== the ice zone of Frostbite Route (set 38 = Seafoam)
class Ice:
    """Snow terraces, 1 row of ice cliff per level. lv = height, 0 = leave to GMap. ground letters:
       s snow   f trodden grey path   d snowdrift with wild POKeMON (inside f)   i slippery ice (inside f)   W pool (snow or f around)"""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.lv = np.zeros((h, w), int)
        self.g = np.full((h, w), 's')
        self.fix = {}

    def up(self, x0, y0, x1, y1, k):
        """raise to height k (never lowers); k < 0 cuts down to -k"""
        a = self.lv[max(0, y0):y1 + 1, max(0, x0):x1 + 1]
        a[...] = -k if k < 0 else np.maximum(a, k)
    def rect(self, x0, y0, x1, y1, c): self.g[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = c

    def tile(self, x, y):
        w, h = self.w, self.h
        L = lambda i, j: self.lv[min(max(y + j, 0), h - 1), min(max(x + i, 0), w - 1)]
        G = lambda i, j: self.g[min(max(y + j, 0), h - 1), min(max(x + i, 0), w - 1)]
        k = L(0, 0)
        lo = lambda i, j: L(i, j) < k
        u, d, l, r = lo(0, -1), lo(0, 1), lo(-1, 0), lo(1, 0)
        solid = lambda t: 0x400 | t
        walk = lambda t: 0x3000 | t
        assert not (u and d) and not (l and r), 'terrace only 1 wide at %d,%d' % (x, y)
        if d: return solid(0x29a if r else 0x298 if l and G(-1, 0) in 'fd' else 0x33e if l else 0x299)
        if u: return solid(0x2a2 if r else 0x2a0 if l else 0x289)
        if r: return solid(0x292)
        if l: return solid(0x290 if G(-1, 0) in 'fdi' and L(-1, 0) > 0 else 0x2c6)
        if lo(1, 1): return solid(0x29b)
        if lo(-1, 1): return solid(0x29c)
        if lo(1, -1): return solid(0x2a3)
        if lo(-1, -1): return solid(0x2a4)
        c = G(0, 0)
        same = lambda i, j, s: G(i, j) in s or (L(i, j) != k and s != 'i')
        if c == 's':
            if G(0, -1) == 'W' and L(0, -1) == k: return walk(0x30b if 0 else 0x2df)
            return walk(0x291)
        if c == 'W':
            U, l, r = G(0, -1) != 'W', G(-1, 0) != 'W', G(1, 0) != 'W'
            t = (0x393 if l else 0x395 if r else 0x394) if U else 0x39b if l else 0x39d if r else 0x3a3 if G(-1, -1) != 'W' else 0x3a5 if G(1, -1) != 'W' else 0x39c
            return 0x1000 | t
        if c == 'i': return walk(0x34b)
        if c == 'd':
            U, D, l, r = [G(*p) != 'd' for p in ((0, -1), (0, 1), (-1, 0), (1, 0))]
            row = 0 if U else 2 if D else 1
            if U or D or l or r: return walk(((0x2f3, 0x2f4, 0x2f5), (0x2fb, 0x2fc, 0x2fd), (0x303, 0x304, 0x305))[row][0 if l else 2 if r else 1])
            for p, t in (((-1, -1), 0x2f8), ((1, -1), 0x2f9), ((-1, 1), 0x300), ((1, 1), 0x301)):
                if G(*p) != 'd': return walk(t)
            return walk(0x2fc)
        # grey path: next to ice it shows a frozen fringe
        ic = lambda i, j: G(i, j) == 'i'
        for p, t in (((0, -1), 0x353), ((0, 1), 0x343), ((1, 0), 0x34a), ((-1, 0), 0x34c), ((1, 1), 0x360), ((-1, 1), 0x361), ((1, -1), 0x368), ((-1, -1), 0x369)):
            if ic(*p): return walk(t)
        F = 'fdi'
        # a cliff foot or a cliff top next to the path does not need a snow seam
        n = lambda i, j: G(i, j) in F or L(i, j) != k or self.wall(x + i, y + j)
        U, D, l, r = not n(0, -1), not n(0, 1), not n(-1, 0), not n(1, 0)
        if U or D or l or r:
            if U: return walk(0x2e3 if l else 0x2e5 if r else 0x2e4)
            if D: return walk(0x2e0 if l else 0x2e2 if r else 0x2e1)
            return walk(0x2d8 if l else 0x2da)
        for p, t in (((-1, -1), 0x2d3), ((1, -1), 0x2d4), ((-1, 1), 0x2db), ((1, 1), 0x2dc)):
            if not n(*p): return walk(t)
        return walk(0x281)

    def wall(self, x, y):
        """cell is part of the cliff at the rim of its own terrace"""
        x, y = min(max(x, 0), self.w - 1), min(max(y, 0), self.h - 1)
        k = self.lv[y, x]
        return any(0 <= x + i < self.w and 0 <= y + j < self.h and self.lv[y + j, x + i] < k for i in (-1, 0, 1) for j in (-1, 0, 1))

    def stairs(self, x0, x1, y):
        for x in range(x0, x1 + 1): self.fix[(x, y)] = 0x3284

    def mouth(self, x, y):
        """cave mouth: y = the row you walk into; needs cliff rows y-1 and y"""
        for i, (a, b) in enumerate(((0x28b, 0x293), (0x28c, 0x294), (0x28d, 0x295))):
            self.fix[(x - 1 + i, y - 1)] = 0x400 | a
            self.fix[(x - 1 + i, y)] = (0x3000 if i == 1 else 0x400) | b

    def rocks(self, t, *pts):
        for x, y in pts: self.fix[(x, y)] = 0x400 | t

    def onto(self, gm):
        for y in range(self.h):
            for x in range(self.w):
                if self.lv[y, x]: gm.fix[(x, y)] = self.fix.get((x, y)) or self.tile(x, y)


def route():
    W, H = 58, 66
    g = GMap(W, H, 38, seed=9)
    R = g.rect
    z = Ice(W, H)
    U, F = z.up, z.rect
    # ================= height of the upper mountain (higher number wins)
    # level 1: first shelf above the tree line, with a notch for the first stairs (wall row 38)
    U(0, 0, 57, 38, 1); U(0, 0, 19, 40, 1); U(0, 0, 17, 42, 1); U(0, 0, 9, 44, 1); U(29, 0, 57, 40, 1); U(33, 0, 57, 42, 1); U(47, 0, 57, 44, 1)
    # level 2: middle shelf; the hollow is cut into it
    U(0, 0, 20, 27, 2); U(21, 0, 34, 25, 2); U(35, 0, 57, 28, 2); U(0, 0, 6, 32, 2); U(0, 0, 5, 37, 2); U(0, 0, 3, 40, 2)
    U(49, 0, 57, 31, 2); U(51, 0, 57, 37, 2); U(54, 0, 57, 40, 2)
    U(17, 18, 31, 22, -1); U(15, 19, 16, 21, -1); U(32, 18, 33, 20, -1)
    # level 3: summit shelf
    U(0, 0, 57, 12, 3); U(0, 0, 6, 19, 3); U(0, 0, 5, 24, 3); U(0, 0, 3, 30, 3); U(0, 0, 2, 35, 3)
    U(52, 0, 57, 19, 3); U(50, 0, 57, 15, 3); U(53, 0, 57, 27, 3); U(55, 0, 57, 34, 3)
    # level 4 and up: the peak
    U(0, 0, 57, 5, 4); U(0, 0, 10, 7, 4); U(0, 0, 7, 9, 4); U(0, 0, 4, 16, 4); U(0, 0, 3, 21, 4); U(0, 0, 1, 27, 4); U(42, 0, 57, 11, 4); U(54, 0, 57, 16, 4); U(55, 0, 57, 24, 4)
    U(0, 0, 57, 4, 5); U(0, 0, 7, 5, 5); U(0, 0, 5, 7, 5); U(0, 0, 2, 13, 5); U(44, 0, 57, 9, 5); U(55, 0, 57, 13, 5)
    U(0, 0, 57, 1, 6); U(0, 0, 13, 2, 6); U(16, 0, 28, 3, 6); U(0, 0, 4, 4, 6); U(47, 0, 57, 6, 6); U(36, 0, 57, 2, 6); U(54, 0, 57, 8, 6)
    U(51, 0, 57, 3, 7); U(19, 0, 25, 1, 7); U(0, 0, 2, 1, 7)
    # ================= ground of the shelves
    # first shelf: path west to the stairs, icy pond in the east, drifts
    F(21, 33, 29, 37, 'f'); F(9, 33, 29, 35, 'f'); F(9, 28, 13, 35, 'f'); F(15, 29, 22, 35, 'f'); F(16, 30, 19, 31, 'd'); F(18, 31, 21, 32, 'd'); F(17, 32, 20, 33, 'd')
    F(7, 36, 14, 40, 'f'); F(8, 37, 11, 38, 'd'); F(10, 38, 13, 39, 'd'); F(9, 40, 12, 41, 'f')
    F(28, 32, 31, 36, 'f'); F(30, 29, 45, 39, 'f'); F(33, 40, 45, 40, 'f'); F(43, 29, 48, 33, 'f'); F(45, 34, 49, 40, 'f'); F(46, 36, 48, 39, 'd'); F(47, 35, 48, 35, 'd'); F(32, 31, 43, 38, 'i')
    # middle shelf: path north, along the ridge, down into the hollow, east meadow with the pool
    F(9, 13, 13, 27, 'f'); F(9, 14, 41, 16, 'f'); F(35, 13, 41, 16, 'f'); F(18, 18, 30, 22, 'f')
    F(35, 17, 41, 27, 'f'); F(36, 19, 38, 21, 'd'); F(37, 20, 40, 23, 'd'); F(36, 23, 38, 24, 'd'); F(40, 25, 48, 28, 'f'); F(46, 13, 49, 27, 'f')
    F(42, 11, 44, 19, 'W'); F(41, 14, 45, 19, 'W')
    F(41, 13, 41, 13, 's')
    # summit: path from the stairs to the cavern, frozen tarn, drifts
    F(20, 6, 26, 11, 'f'); F(20, 7, 40, 11, 'f'); F(27, 9, 33, 10, 'i')
    z.stairs(23, 25, 38); z.stairs(10, 12, 27); z.stairs(45, 46, 28); z.stairs(21, 22, 17); z.stairs(37, 39, 12)
    z.mouth(22, 5); z.mouth(48, 12)
    # ice fall from the peak into the pool
    for y, r in ((10, (0x378, 0x379, 0x37a)), (11, (0x39e, 0x381, 0x39f)), (12, (0x39e, 0x381, 0x39f)), (13, (0x3a8, 0x3a9, 0x3aa))):
        for i, t in enumerate(r): z.fix[(42 + i, y)] = 0x1400 | t
    # rocks on the ice: the sliding puzzle (4 slides to the item, never a trap)
    z.rocks(0x33f, *POND_ROCKS); z.rocks(0x33f, (29, 9), (32, 10))
    z.rocks(0x2cf, (7, 28), (8, 29), (25, 30), (27, 29), (24, 27), (31, 28), (17, 20), (18, 39), (50, 33), (7, 34),
            (7, 22), (8, 24), (15, 13), (19, 13), (31, 13), (51, 22), (50, 29), (15, 26), (18, 25),
            (12, 7), (13, 6), (13, 7), (13, 8), (13, 9), (13, 11), (16, 6), (18, 10), (15, 11), (31, 6), (36, 6), (39, 6), (41, 7), (28, 27), (46, 41), (15, 41), (35, 41))
    z.rocks(0x282, (14, 34), (26, 34), (10, 18), (27, 18), (27, 19), (27, 21), (27, 22), (30, 15), (47, 16), (25, 7), (36, 8))
    z.rocks(0x283, (22, 36), (12, 23), (19, 21), (29, 18), (40, 24), (48, 23), (36, 11), (47, 31))
    # a ledge of packed snow down into the south-west pocket, and the HELIX sign at the cavern
    for x in range(15, 20): z.fix[(x, 36)] = 0x3400 | (0x2be if x == 15 else 0x2bf if x == 19 else 0x2c2)
    z.fix[(21, 7)] = 0x6cd
    z.onto(g)
    # ================= the pine foothills
    for a in [(0, 61, 21, 65, 1), (0, 59, 17, 65, 1), (0, 63, 19, 65, 2), (0, 61, 12, 65, 2), (0, 63, 12, 65, 3), (0, 64, 4, 65, 4),
              (32, 61, 57, 65, 1), (37, 59, 57, 65, 1), (34, 63, 57, 65, 2), (42, 61, 57, 65, 2), (41, 64, 57, 65, 3), (47, 63, 57, 65, 3), (46, 65, 57, 65, 4),
              (27, 49, 33, 53, 1), (29, 50, 32, 52, 2)]:
        g.cliff(*a)
    R(25, 55, 27, 65, 'p'); R(14, 54, 27, 56, 'p'); R(14, 46, 16, 56, 'p'); R(14, 45, 25, 47, 'p'); R(23, 39, 25, 47, 'p')
    R(25, 56, 40, 57, 'p'); R(38, 47, 40, 57, 'p')
    R(18, 49, 24, 52, 't'); R(20, 48, 23, 48, 't'); R(30, 55, 35, 55, 't'); R(29, 54, 33, 54, 't'); R(31, 44, 35, 47, 't'); R(29, 45, 37, 46, 't'); R(27, 45, 30, 46, 't'); R(10, 48, 12, 51, 't'); R(42, 54, 45, 56, 't')
    R(8, 57, 21, 57, 'g'); R(17, 58, 23, 58, 'R')
    grove(g, 0, 46, 8, 60, holes={(6, 52), (6, 54), (4, 54)}); grove(g, 8, 46, 10, 50); grove(g, 10, 55, 12, 60); grove(g, 44, 45, 46, 51)
    grove(g, 48, 45, 58, 60, holes={(48, 49), (48, 51), (48, 53)}); grove(g, 42, 45, 44, 49); grove(g, 46, 45, 48, 51); grove(g, 46, 53, 48, 60)
    for x, y in ((18, 41), (30, 41)): g.tree(x, y)
    sign2(g, 23, 62)
    rock(g, (22, 40), (28, 42), (21, 59), (30, 62), (12, 45), (36, 49), (42, 52), (9, 52))
    bush(g, (22, 61), (22, 60), (29, 60), (31, 59), (18, 48), (13, 53), (13, 44), (27, 43), (37, 54), (41, 50), (24, 49))
    bench(g, 38, 45)
    ragged(g, 6, people('FrostbiteRoute')); dress(g, 13, people('FrostbiteRoute'))
    return g


POND_ROCKS = [(34, 37), (35, 34), (37, 31), (37, 38), (38, 33), (39, 34), (40, 32), (40, 38), (41, 34), (41, 37),
              (32, 31), (33, 31), (43, 31), (32, 38), (43, 38), (42, 38), (43, 37)]        # item at (40, 34)



def pond_ok(g, item, area=(32, 31, 43, 38)):
    """the ice puzzle: item takes at least 4 slides and no stop is a trap"""
    X0, Y0, X1, Y1 = area
    blk = set(POND_ROCKS) | {item}
    ice = lambda p: X0 <= p[0] <= X1 and Y0 <= p[1] <= Y1 and p not in blk
    D = ((1, 0), (-1, 0), (0, 1), (0, -1))
    def slide(p, d):
        while True:
            q = (p[0] + d[0], p[1] + d[1])
            if q in blk: return p
            p = q
            if not ice(p): return 'out'
    rim = [((x, y), d) for x in range(X0, X1 + 1) for y, d in ((Y0 - 1, D[2]), (Y1 + 1, D[3]))] + [((x, y), d) for y in range(Y0, Y1 + 1) for x, d in ((X0 - 1, D[0]), (X1 + 1, D[1]))]
    dist, todo, go = {}, [], {}
    for p, d in rim:
        r = slide(p, d)
        assert (p[0] + d[0], p[1] + d[1]) != item
        if r != p and r != 'out' and r not in dist: dist[r] = 1; todo.append(r)
    for p in todo:
        go[p] = {slide(p, d) for d in D}
        for r in go[p] - {'out'} - set(dist): dist[r] = dist[p] + 1; todo.append(r)
    free = {'out'}
    for _ in go: free |= {p for p in go if go[p] & free}
    assert set(go) <= free, 'trap on the ice'
    assert min(dist[p] for p in dist if abs(p[0] - item[0]) + abs(p[1] - item[1]) == 1) >= 4


# ================================================================== Snowmelt Grotto (new, optional, cave.py)
GROTTO = """
............................
............................
.....................ooo....
..........ooo.......ooooo...
.........ooooo......ooroo...
........ooooooo.....ooooo...
........oorccoo......ooo....
.........occooo......ooo....
..........ooo........ooo....
..........ooo....ooooooo....
....ooo...ooo...oooooooo....
...ooooo..ooooooooorooo.....
...oorooooooooooooooo.......
...ooooooooo....ooo.........
....ooo..ooo....ooo.........
.........ooo....ooooo.......
.........ooo....oooooo......
........oooooooooooooo......
........oorooooooooroo......
.........oooooooooooo.......
..........oXo....ooo........
............................
............................
""".strip('\n').split('\n')


def grotto():
    import cave, maptool
    b, err = cave.build(GROTTO)
    assert not err, err
    d = 'data/layouts/SnowmeltGrotto'
    os.makedirs(d, exist_ok=True)
    maptool.write_blocks(d + '/map.bin', b); maptool.write_blocks(d + '/border.bin', [[b[0][0]] * 2] * 2)
    shmap.add_layout('LAYOUT_SNOWMELT_GROTTO', 'SnowmeltGrotto_Layout', len(b[0]), len(b), 'SnowmeltGrotto', secondary='gTileset_RockTunnelIce')
    P = 'SnowmeltGrotto'
    m = shmap.header('MAP_SNOWMELT_GROTTO', P, 'LAYOUT_SNOWMELT_GROTTO', 'MUS_RG_MT_MOON', 'MAP_TYPE_UNDERGROUND', mapsec='MAPSEC_ROUTE_5')
    g4data._n[0] = 0
    m['object_events'] = [
        trainer('OBJ_EVENT_GFX_COOLTRAINER_F', 13, 12, P + '_EventScript_Alexa', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
        obj('OBJ_EVENT_GFX_OLD_MAN_2', 5, 11, P + '_EventScript_Hermit', 'MOVEMENT_TYPE_FACE_DOWN'),
        item_ball(22, 3, P + '_EventScript_ItemLeftovers', 'FLAG_ITEM_SNOWMELT_GROTTO_LEFTOVERS'),
        smash_rock(11, 9), smash_rock(10, 9), smash_rock(12, 9)]
    m['warp_events'] = [warp(11, 20, 'MAP_FROSTBITE_ROUTE', 1)]
    m['coord_events'] = []
    m['bg_events'] = [hidden(12, 5, 'ITEM_BIG_PEARL', 'FLAG_HIDDEN_ITEM_SEAFOAM_ISLANDS_B3F_NUGGET'), hidden(21, 17, 'ITEM_MAX_ETHER', 'FLAG_HIDDEN_ITEM_ROUTE10_MAX_ETHER')]
    shmap.save_map(P, m, P + '_MapScripts::\n\t.byte 0\n\n' + trainer_block(P, 'Alexa', 'TRAINER_COOLTRAINER_ALEXA',
        'Not many people find the way/behind the ice fall. Impress me!', 'You climbed well. You battle/even better.',
        'The old man over there has lived/in this grotto for forty winters.|His fire is the warmest place/on all of FRISKHOLD.') +
        """%(p)s_EventScript_Hermit::
	lock
	faceplayer
	msgbox %(p)s_Text_Hermit
	closemessage
	fadescreen FADE_TO_BLACK
	playfanfare MUS_RG_HEAL
	waitfanfare
	special HealPlayerParty
	fadescreen FADE_FROM_BLACK
	msgbox %(p)s_Text_HermitAfter
	release
	end

%(p)s_EventScript_ItemLeftovers::
	finditem ITEM_LEFTOVERS
	end

%(p)s_Text_Hermit:
%(a)s

%(p)s_Text_HermitAfter:
%(b)s
""" % dict(p=P, a=s_('Oh! A visitor. Sit by my fire./You and your POKéMON look frozen.'),
           b=s_('There. Warm to the bones.|When the ice fall roars at night,/it sounds just like singing.|Folks say it is LUGIA. I say it/is LUGIA, too.')))
    shmap.add_to_group(P, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(P, 'FrostbiteCavern')
    shmap.set_party('TRAINER_COOLTRAINER_ALEXA', [('Glaceon', 30), ('Mamoswine', 30), ('Weavile', 31)])
    shmap.set_encounters('MAP_SNOWMELT_GROTTO', 'sSnowmeltGrotto', land_mons={'encounter_rate': 7, 'mons': shmap.mons(
        [('SWINUB', 28, 30), ('SNORUNT', 28, 30), ('BERGMITE', 28, 30), ('SPHEAL', 28, 30), ('SMOOCHUM', 28, 30), ('CRYOGONAL', 29, 31),
         ('SNEASEL', 29, 31), ('SEALEO', 32, 32), ('FROSMOTH', 30, 32), ('JYNX', 30, 32), ('LAPRAS', 30, 32), ('LAPRAS', 31, 33)])})
    g4data.check(P, np.array(b), m)
    maptool.render(dict(maptool.layouts()['LAYOUT_SNOWMELT_GROTTO']), b).save(OUT + '/final_SnowmeltGrotto.png')


# ================================================================== put it all in the game
def seafoam_attributes():
    """Seafoam tiles are cave tiles: without this every step on the open mountain could start a battle, stairs count as water and
    ice does not slide. import_tiles.py does the same when it is run again."""
    import struct, import_tiles
    open('data/tilesets/secondary/g4_seafoamislands/metatile_attributes.bin', 'wb').write(
        struct.pack('<%dI' % refs.sec(38).count, *import_tiles.attributes(38)))


def do_glacia():
    P, E = 'GlaciaCity', 'GlaciaCity_EventScript_'
    reset(P, {'OldMan', 'Girl', 'Sailor', 'Hiker', 'GymSign', 'CitySign'}, 6)
    script = (npc_block(P, 'Lamplighter', 'I light every blue lamp in GLACIA/before the sun goes down.|Forty lamps, no ladder./My GALLADE is very tall.') +
              npc_block(P, 'Fisher', 'The MAGIKARP freeze solid out/here in winter. In spring they/swim off like nothing happened.') +
              npc_block(P, 'Dockworker', 'Those HELIX crates came in on the/night ferry, a dozen at a time.|They were cold as ice, and one/of them was scratching back.') +
              npc_block(P, 'Kid', "I'm building a snow SNORLAX!/It will be done when I'm grown up.") +
              npc_block(P, 'Woman', 'The terraces keep the snow from/sliding into our kitchens.|Hop off the ledges if you are/in a hurry. Everyone does!') +
              npc_block(P, 'Man', 'There is an old pine blocking the/trail on the east bank.|A POKéMON that knows CUT could/get through.') +
              npc_block(P, 'LockedGym', "It's locked. A note says:/“Training on the lake. GIDEON.”", 'MSGBOX_SIGN') +
              npc_block(P, 'LockedBank', "It's locked. A HELIX CORPORATION/offer is nailed to the door.|Someone wrote NO across it.", 'MSGBOX_SIGN') +
              E + 'ItemGrove::\n\tfinditem ITEM_RARE_CANDY\n\tend\n')
    people = [obj('OBJ_EVENT_GFX_MAN_3', 24, 21, E + 'Lamplighter'),
              obj('OBJ_EVENT_GFX_FISHER', 24, 61, E + 'Fisher', 'MOVEMENT_TYPE_FACE_DOWN'),
              obj('OBJ_EVENT_GFX_WORKER_M', 38, 56, E + 'Dockworker', 'MOVEMENT_TYPE_FACE_LEFT'),
              obj('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', 37, 10, E + 'Kid', 'MOVEMENT_TYPE_LOOK_AROUND'),
              obj('OBJ_EVENT_GFX_WOMAN_3_FRLG', 22, 36, E + 'Woman', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=1),
              obj('OBJ_EVENT_GFX_BALDING_MAN', 51, 56, E + 'Man', 'MOVEMENT_TYPE_FACE_LEFT'),
              item_ball(51, 32, E + 'ItemGrove', 'FLAG_ITEM_GLACIA_GROVE')]
    g4data._n[0] = 0
    trees = [cut_tree(49, 45)]
    apply(P, glacia(), 'Snow',
          at={E + 'OldMan': (17, 18), E + 'Girl': (12, 19), E + 'Sailor': (34, 56), E + 'Hiker': (24, 4)},
          warps=[(10, 42), (37, 42), (31, 53), (40, 16), (16, 42), (11, 52)],
          signs={E + 'GymSign': (36, 16), E + 'CitySign': (30, 17)},
          add_objects=people + trees, add_warps=[warp(17, 52, 'MAP_GLACIA_CITY_HOUSE3', 0), warp(32, 53, 'MAP_GLACIA_CITY_HARBOR', 0)],
          add_signs=[sign(33, 16, E + 'LockedGym'), sign(51, 53, E + 'LockedBank'),
                     hidden(4, 55, 'ITEM_STAR_PIECE', 'FLAG_HIDDEN_ITEM_VERMILION_CITY_MAX_ETHER'), hidden(47, 13, 'ITEM_PP_UP', 'FLAG_HIDDEN_ITEM_ROUTE6_RARE_CANDY'),
                     hidden(50, 38, 'ITEM_HEART_SCALE', 'FLAG_HIDDEN_ITEM_ROUTE7_WEPEAR_BERRY'), hidden(21, 9, 'ITEM_REVIVE', 'FLAG_HIDDEN_ITEM_ROUTE8_LUM_BERRY')],
          add_script=script, connections=[{'map': 'MAP_FROSTBITE_ROUTE', 'offset': 0, 'direction': 'up'}])
    m = json.load(open('data/maps/%s/map.json' % P))
    x, y = m['warp_events'][0]['x'], m['warp_events'][0]['y'] + 1
    shmap.set_heal('HEAL_LOCATION_PEWTER_CITY', 'MAP_GLACIA_CITY', x, y, 'MAP_GLACIA_CITY_POKEMON_CENTER_1F')
    # house 3: the silver bell (small quest)
    Q = 'GlaciaCity_House3'
    n = shmap.house('GlaciaCity', 'House3', 'MAP_GLACIA_CITY_HOUSE3', 'MAP_GLACIA_CITY', 6, 'MAPSEC_PEWTER_CITY', 'LAYOUT_HOUSE2_FRLG',
        [obj('OBJ_EVENT_GFX_OLD_WOMAN_FRLG', 4, 4, Q + '_EventScript_OldWoman')], (Q + """_MapScripts::
	.byte 0

QQ_EventScript_OldWoman::
	lock
	faceplayer
	goto_if_set FLAG_GOT_GLACIA_BELL_REWARD, QQ_EventScript_Done
	goto_if_set FLAG_FOUND_GLACIA_BELL, QQ_EventScript_Give
	msgbox QQ_Text_Quest
	release
	end

QQ_EventScript_Give::
	msgbox QQ_Text_Found
	giveitem ITEM_SHELL_BELL
	goto_if_eq VAR_RESULT, FALSE, QQ_EventScript_NoRoom
	setflag FLAG_GOT_GLACIA_BELL_REWARD
QQ_EventScript_Done::
	msgbox QQ_Text_Done
	release
	end

QQ_EventScript_NoRoom::
	msgbox QQ_Text_NoRoom
	release
	end

QQ_Text_Quest:
%s

QQ_Text_Found:
%s

QQ_Text_Done:
%s

QQ_Text_NoRoom:
%s
""" % (s_('My sister and I each had a silver/bell. We rang them to thank LUGIA.|She lost hers on FROSTBITE ROUTE,/down in the hollow with the stairs.|If you see something shining in the/snow there, would you bring it?'),
       s_("That sound! That's her bell!|She will cry when she hears it./Please, take mine. We only need one."),
       s_('We ring it together every evening./Thank you, dear.'), s_('Oh, your BAG is full. I will wait/right here.'))).replace('QQ', Q))
    shmap.add_to_group(n, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(n, 'GlaciaCity_House2')


def do_route():
    P, E = 'FrostbiteRoute', 'FrostbiteRoute_EventScript_'
    reset(P, {'Nob', 'Lola', 'Jovan', 'ItemIceHeal', 'ItemNeverMeltIce', 'Sign'}, 1)
    script = (trainer_block(P, 'Dudley', 'TRAINER_HIKER_DUDLEY', 'I ate three hot buns before this/climb. I feel unstoppable!', 'I feel… very full.',
                            'Walk around the pond or slide/across it. Your choice!') +
              trainer_block(P, 'Dawn', 'TRAINER_LASS_DAWN', 'My mittens match my POKéMON!/Want to see?', 'We still look the cutest!',
                            'I saw someone walk in right next/to the ice fall and not come out.') +
              trainer_block(P, 'Warren', 'TRAINER_COOLTRAINER_WARREN', 'Past me is the cavern, and it is/crawling with HELIX.|Prove you can handle it!', 'All right. You can handle it.',
                            'Heal up before you go in. The/people in there do not play fair.') +
              npc_block(P, 'Guide', 'The grey snow is trodden flat, so/it is safe to walk on.|Wild POKéMON hide in the bright,/deep drifts.|And once you step on blue ice, you/slide until something stops you!') +
              npc_block(P, 'SummitSign', 'FROSTBITE CAVERN/KEEP OUT!|It is signed HELIX CORPORATION.', 'MSGBOX_SIGN') +
              E + 'ItemDawnStone::\n\tfinditem ITEM_DAWN_STONE\n\tend\n\n' + E + 'ItemIceStone::\n\tfinditem ITEM_ICE_STONE\n\tend\n\n' +
              """%(p)s_EventScript_Bell::
	lockall
	goto_if_set FLAG_FOUND_GLACIA_BELL, %(p)s_EventScript_BellGone
	msgbox %(p)s_Text_Bell
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	waitfanfare
	setflag FLAG_FOUND_GLACIA_BELL
	releaseall
	end

%(p)s_EventScript_BellGone::
	msgbox %(p)s_Text_BellGone
	releaseall
	end

%(p)s_Text_Bell:
%(a)s

%(p)s_Text_BellGone:
%(b)s
""" % dict(p=P, a=s_('Something shines in the ice chunk…|It is a small silver bell!/Someone in GLACIA must miss it.'), b=s_('Just a chunk of clear ice.')))
    g4data._n[0] = 0
    ice_item = (40, 34)
    g = route()
    pond_ok(g, ice_item)
    apply(P, g, 'Snow',
          at={E + 'Nob': (13, 52, 'MOVEMENT_TYPE_FACE_RIGHT'), E + 'Lola': (22, 32, 'MOVEMENT_TYPE_FACE_DOWN'), E + 'Jovan': (24, 13, 'MOVEMENT_TYPE_FACE_DOWN'),
              E + 'ItemIceHeal': (5, 55), E + 'ItemNeverMeltIce': (11, 41)},
          warps=[(22, 5)], signs={E + 'Sign': (23, 62)},
          add_objects=[trainer('OBJ_EVENT_GFX_HIKER', 30, 34, E + 'Dudley', 'MOVEMENT_TYPE_FACE_LEFT', 3),
                       trainer('OBJ_EVENT_GFX_LASS_FRLG', 43, 23, E + 'Dawn', 'MOVEMENT_TYPE_FACE_DOWN', 4),
                       trainer('OBJ_EVENT_GFX_COOLTRAINER_M', 25, 11, E + 'Warren', 'MOVEMENT_TYPE_FACE_UP', 4),
                       obj('OBJ_EVENT_GFX_MAN_4', 21, 43 - 1, E + 'Guide', 'MOVEMENT_TYPE_FACE_RIGHT'),
                       item_ball(9, 10, E + 'ItemDawnStone', 'FLAG_ITEM_FROSTBITE_ROUTE_DAWN_STONE'),
                       item_ball(*ice_item, E + 'ItemIceStone', 'FLAG_ITEM_FROSTBITE_ROUTE_ICE_STONE'),
                       boulder(13, 10), smash_rock(27, 20), cut_tree(46, 52)],
          add_warps=[warp(48, 12, 'MAP_SNOWMELT_GROTTO', 0)],
          add_signs=[sign(17, 20, E + 'Bell'), sign(21, 7, E + 'SummitSign'),
                     hidden(30, 21, 'ITEM_RARE_CANDY', 'FLAG_HIDDEN_ITEM_SEAFOAM_ISLANDS_B4F_WATER_STONE'),
                     hidden(33, 24, 'ITEM_STAR_PIECE', 'FLAG_HIDDEN_ITEM_ROUTE10_SUPER_POTION'),
                     hidden(49, 50, 'ITEM_NUGGET', 'FLAG_HIDDEN_ITEM_ROUTE6_SITRUS_BERRY'), hidden(48, 54, 'ITEM_ULTRA_BALL', 'FLAG_HIDDEN_ITEM_ROUTE8_LEPPA_BERRY'),
                     hidden(47, 41, 'ITEM_SNOWBALL', 'FLAG_HIDDEN_ITEM_ROUTE8_RAWST_BERRY'), hidden(40, 6, 'ITEM_ICY_ROCK', 'FLAG_HIDDEN_ITEM_ROUTE10_PERSIM_BERRY')],
          add_script=script, connections=[{'map': 'MAP_GLACIA_CITY', 'offset': 0, 'direction': 'down'}], border=[[0x691, 0x691], [0x691, 0x691]])
    shmap.set_party('TRAINER_HIKER_DUDLEY', [('Cubchoo', 28), ('Swinub', 28), ('Sealeo', 29)])
    shmap.set_party('TRAINER_LASS_DAWN', [('Snom', 28), ('Snover', 28), ('Delibird', 29)])
    shmap.set_party('TRAINER_COOLTRAINER_WARREN', [('Sneasel', 30), ('Glalie', 30), ('Piloswine', 31)])


if __name__ == '__main__':
    for n, f in (('FLAG_FOUND_GLACIA_BELL', '6'), ('FLAG_GOT_GLACIA_BELL_REWARD', '7'), ('FLAG_ITEM_GLACIA_GROVE', '8'),
                 ('FLAG_ITEM_FROSTBITE_ROUTE_DAWN_STONE', '9'), ('FLAG_ITEM_FROSTBITE_ROUTE_ICE_STONE', 'A'), ('FLAG_ITEM_SNOWMELT_GROTTO_LEFTOVERS', 'B')):
        shmap.add_flag(n, 'FLAG_UNUSED_0x4D' + f)
    seafoam_attributes()
    do_glacia(); do_route(); grotto()
    os.makedirs(OUT, exist_ok=True)
    for n in ('GlaciaCity', 'FrostbiteRoute'):
        picture(n, OUT + '/final_%s.png' % n, scale=1)
        picture(n, OUT + '/big_%s.png' % n, scale=2, coords=True)
