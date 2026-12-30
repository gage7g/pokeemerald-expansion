"""Tile sets drawn by script for gym 8: set 98 'Nightfall' (night harbor city) and 99 'NightRooms' (gym, cellar, tunnel).
Set   = compiler: RGB(A) art -> 8x8 tiles (flips shared), palettes, 16x16 metatiles.   GameSet = reads a finished set back from data/tilesets.
Art is our own, except where noted (`old`): pieces of the pack's Saffron set, recoloured by biomes.Night."""
import os, struct
import numpy as np
from PIL import Image

SLOTS = list(range(7, 13))                      # palettes a secondary set owns
MB = dict(door=0x60, south=0x65, north=0x64, water=0x15, ladder=0x61)


def dist(c, p):
    return sum((a - b) ** 2 * w for a, b, w in zip(c, p, (3, 5, 2)))


class Set:
    """add(name, art, pal) cuts art (H*16 x W*16 RGBA) into metatiles; ids(name) = 2D list of metatile ids."""
    def __init__(self, seeds):
        self.pn = list(seeds)                   # palette names in slot order
        self.pals = {k: list(v) for k, v in seeds.items()}
        assert all(len(v) <= 15 for v in self.pals.values()), {k: len(v) for k, v in self.pals.items()}
        self.near = {}
        self.tiles = [np.zeros((8, 8), np.uint8)]
        self.look = {self.tiles[0].tobytes(): (0, 0, 0)}
        self.meta, self.attr, self.key, self.names = [], [], {}, {}
        self.metatile([0] * 4, [0] * 4)

    def color(self, pal, c):
        """nearest colour of the palette: index"""
        c = tuple(int(v) for v in c[:3]); k = (pal, c)
        if k not in self.near:
            p = self.pals[pal]; self.near[k] = 1 + min(range(len(p)), key=lambda i: dist(c, p[i]))
        return self.near[k]

    def miss(self, pal, cs):
        return sum(n * dist(c, self.pals[pal][self.color(pal, c) - 1]) for c, n in cs)

    def tile(self, a, pal):
        """a: 8x8x4 -> tilemap entry"""
        a = np.asarray(a)
        t = np.zeros((8, 8), np.uint8)
        for y in range(8):
            for x in range(8):
                if a[y, x, 3]: t[y, x] = self.color(pal, a[y, x])
        for h in (0, 1):
            for v in (0, 1):
                k = t[:, ::-1] if h else t
                k = k[::-1] if v else k
                if k.tobytes() in self.look:
                    n = self.look[k.tobytes()]
                    return 640 + n[0] | h << 10 | v << 11 | (SLOTS[self.pn.index(pal)] << 12) if n[0] else 0
        assert len(self.tiles) < 384, 'more than 384 tiles'
        self.look[t.tobytes()] = (len(self.tiles), 0, 0)
        self.tiles.append(t)
        return 640 + len(self.tiles) - 1 | SLOTS[self.pn.index(pal)] << 12

    def metatile(self, low, top, beh=0, cover=True):
        """low / top: 4 entries each. cover = the top layer is drawn over people."""
        k = (tuple(low), tuple(top), beh, cover and any(top))
        if k not in self.key:
            assert len(self.meta) < 384, 'more than 384 metatiles'
            self.key[k] = 640 + len(self.meta)
            self.meta.append(tuple(low) + tuple(top))
            self.attr.append(beh | (0 if cover and any(top) else 1 << 29))      # 0 = normal, 1 = covered (all below people)
        return self.key[k]

    def quads(self, art, pal, X=0, Y=0):
        """four entries of the 16x16 cell (X, Y); pal may be a list: the first palette that can hold the tile's colours wins"""
        out = []
        for j in (0, 1):
            for i in (0, 1):
                a = art[Y * 16 + j * 8:Y * 16 + j * 8 + 8, X * 16 + i * 8:X * 16 + i * 8 + 8]
                p = pal
                if isinstance(pal, (list, tuple)):
                    cs = {}
                    for q in a.reshape(-1, 4):
                        if q[3]: cs[tuple(int(v) for v in q[:3])] = cs.get(tuple(int(v) for v in q[:3]), 0) + 1
                    p = min(pal, key=lambda n: self.miss(n, cs.items()))
                out.append(self.tile(a, p))
        return out

    def add(self, name, art, pal, beh=None, on=None):
        """opaque art = ground/buildings (under people). on = metatile id of the ground: art with holes goes on the top layer, over people."""
        art = np.asarray(art); h, w = art.shape[0] // 16, art.shape[1] // 16
        g = []
        for y in range(h):
            g.append([])
            for x in range(w):
                q = self.quads(art, pal, x, y)
                b = (beh or {}).get((x, y), 0)
                g[-1].append(self.metatile(q, [0] * 4, b) if on is None else self.over(on, q, b))
        self.names[name] = g
        return g

    def over(self, ground, q, beh=0, cover=True):
        """put four top-layer entries on a ground tile; the ground's behaviour (water!) stays"""
        import refs
        m = self.meta[ground - 640] if ground >= 640 else refs.P.meta[ground]
        assert not any(e & 0x3ff for e in m[4:]), 'that ground already has two layers'
        beh = beh or (self.attr[ground - 640] if ground >= 640 else refs.P.attr[ground]) & 0x1fffffff
        return self.metatile(m[:4], q, beh, cover) if any(q) else ground

    def on(self, prim, ground):
        """a primary building tile that brings its own grass, on another ground"""
        import refs
        m = refs.P.meta[prim]
        if any(e & 0x3ff not in (1, 2) for e in m[:4]): return prim
        return self.metatile(self.meta[ground - 640][:4], m[4:], 0, cover=refs.P.attr[prim] >> 29 & 3 == 0)

    # what refs / import_tiles expect of a set
    def finish(self, lit=lambda c: c):
        n = len(self.tiles)
        blank = [[0] * 8] * 8
        self.count = 384
        out = type('TS', (), {})()
        out.count = 384
        out.tiles = [t.tolist() for t in self.tiles] + [blank] * (384 - n)
        out.meta = self.meta + [(0,) * 8] * (384 - len(self.meta))
        out.attr = self.attr + [0] * (384 - len(self.attr))
        none = (0, 0, 0)
        out.pals = [[none] * 16 for _ in range(13)]
        for k, s in zip(self.pn, SLOTS):
            out.pals[s] = [lit(none)] + [lit(c) for c in self.pals[k]] + [none] * (15 - len(self.pals[k]))
        out.stat = '%d tiles, %d metatiles, colours %s' % (n, len(self.meta), {k: len(v) for k, v in self.pals.items()})
        return out


class GameSet:
    """A set of ours read back from the game's files, so any script can draw the maps."""
    def __init__(self, folder, plain=False):
        import biomes
        lit = (lambda c: tuple(c)) if plain else biomes.Lit
        d = 'data/tilesets/secondary/' + folder
        im = Image.open(d + '/tiles.png'); px = np.array(im)
        if px.max() > 15: px = px // 17
        self.tiles = [px[y:y + 8, x:x + 8].tolist() for y in range(0, px.shape[0], 8) for x in range(0, px.shape[1], 8)]
        r = open(d + '/metatiles.bin', 'rb').read()
        self.count = len(r) // 16
        self.meta = [struct.unpack_from('<8H', r, i * 16) for i in range(self.count)]
        r = open(d + '/metatile_attributes.bin', 'rb').read()
        self.attr = list(struct.unpack('<%dI' % (len(r) // 4), r))
        night = d + 'night' if os.path.isdir(d + 'night') else d
        self.pals = [[lit(int(v) for v in l.split()) for l in open('%s/palettes/%02d.pal' % (night, i)).read().split('\n')[3:19]] for i in range(13)]


# ================================================================ drawing
def canvas(w, h, c=None):
    a = np.zeros((h, w, 4), np.uint8)
    if c is not None: a[:] = tuple(c) + (255,)
    return a


def R(a, x0, y0, x1, y1, c):
    """filled rectangle, inclusive; c None = hole"""
    if x1 < x0 or y1 < y0: return
    a[max(0, y0):y1 + 1, max(0, x0):x1 + 1] = (0, 0, 0, 0) if c is None else tuple(c[:3]) + (255,)


def P(a, pts, c):
    for x, y in pts:
        if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]: a[y, x] = tuple(c[:3]) + (255,)


def art(a, x, y, rows, pal):
    """paint rows of letters"""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in pal: P(a, [(x + i, y + j)], pal[ch])


FONT = {'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110', 'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011',
        'H': '101101111101101', 'I': '111010010010111', 'K': '101101110101101', 'L': '100100100100111', 'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010',
        'P': '110101110100100', 'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010', 'U': '101101101101111', 'X': '101101010101101', 'Y': '101101010010010', '?': '110001010000010', '8': '111101111101111'}


def text(a, x, y, s, c, sh=None):
    for k, ch in enumerate(s):
        for i, b in enumerate(FONT.get(ch, '0' * 15)):
            if b == '1':
                if sh: P(a, [(x + k * 4 + i % 3 + 1, y + i // 3 + 1)], sh)
    for k, ch in enumerate(s):
        for i, b in enumerate(FONT.get(ch, '0' * 15)):
            if b == '1': P(a, [(x + k * 4 + i % 3, y + i // 3)], c)


def big(a, x, y, s, c, glow=None):
    """text at double height, bold: 6x10 letters"""
    cells = [(x + k * 8 + (i % 3) * 2 + dx, y + (i // 3) * 2 + dy) for k, ch in enumerate(s) for i, b in enumerate(FONT.get(ch, '0' * 15)) if b == '1' for dx in (0, 1) for dy in (0, 1)]
    if glow:
        P(a, [(px + i, py + j) for px, py in cells for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))], glow)
    P(a, cells, c)


# ================================================================ set 98: the city
OUT = (24, 16, 32)
RED = [OUT, (64, 24, 40), (96, 32, 48), (136, 48, 56), (176, 72, 64), (216, 120, 88)]
TEAL = [OUT, (16, 48, 72), (16, 72, 88), (24, 104, 112), (48, 136, 136), (112, 184, 176)]
PLUM = [OUT, (40, 32, 56), (56, 40, 72), (80, 56, 96), (104, 72, 112), (144, 104, 144)]
ST = [(16, 16, 32), (32, 40, 64), (48, 56, 88), (64, 80, 112), (88, 104, 144), (128, 144, 176), (184, 200, 216)]        # steel, dark to light
YEL, YED = (224, 176, 48), (136, 96, 40)
W1, W2, W3 = (248, 232, 160), (240, 184, 88), (168, 104, 56)          # lit windows
PINK, PINKD, CYAN, CYAND, VIO, VIOD = (248, 104, 184), (136, 40, 104), (120, 232, 248), (24, 104, 152), (184, 128, 248), (88, 48, 152)
CON = [(56, 64, 96), (72, 80, 112), (80, 88, 120), (96, 104, 136)]     # quay concrete
HOLE = (8, 8, 16)
TOWER = [(24, 32, 64), (32, 40, 72), (48, 56, 88), (56, 72, 112), (64, 80, 128), (80, 96, 144), (96, 112, 160), (40, 48, 88), (56, 64, 112), (72, 80, 136),
         (56, 88, 128), (72, 96, 152), W1, W2, W3]
HELIX = ['..a....b..', '..aa..bb..', '...a--b...', '....ab....', '....ba....', '...b--a...', '..bb..aa..', '..b----a..', '..bb..aa..', '...b--a...', '....ba....', '....ab....', '...a--b...', '..aa..bb..']


def near(c, pal):
    return min(pal, key=lambda p: dist(c, p))


def old(S, src, ids, remap=None):
    """bring metatiles of pack set `src` over, keeping both layers; colours through Night. remap: colour -> colour"""
    import refs, biomes
    t = refs.sec(src); out = {}
    pals = refs.P.pals[:7] + t.pals[7:13]
    for m in ids:
        es, warm = [], remap or {}
        for e in t.meta[m - 640]:
            k, p = e & 0x3ff, e >> 12
            if k < 640 and p < 7: es.append(e); continue             # primary tile with a primary palette
            idx = (refs.P.tiles[k] if k < 640 else t.tiles[k - 640])
            a = np.zeros((8, 8, 4), np.uint8)
            for y in range(8):
                for x in range(8):
                    i = idx[7 - y if e & 0x800 else y][7 - x if e & 0x400 else x]
                    if i:
                        c = biomes.Night(p, i, pals[p][i])
                        if p in (8, 9): c = near(warm.get(c, c), TOWER)
                        a[y, x] = tuple(c) + (255,)
            es.append(S.tile(a, 'tower' if p in (8, 9) else 'street'))
        S_attr = t.attr[m - 640]
        out[m] = S.metatile(es[:4], es[4:], 0, cover=(S_attr >> 29) & 3 != 1)
    return out


def container(ramp, stack=1, mark=None):
    o, s, d, m, l, h = ramp
    a = canvas(48, 16 + 16 * stack, o)
    R(a, 1, 1, 46, 14, m); R(a, 1, 1, 46, 1, l)
    for x in range(3, 46, 4): R(a, x, 3, x + 1, 13, l)
    R(a, 1, 14, 46, 14, d)
    for k in range(stack):
        y = 16 + 16 * k
        R(a, 1, y, 46, y + 14, m)
        for x in range(4, 44, 4): R(a, x, y + 2, x, y + 12, s); R(a, x + 1, y + 2, x + 1, y + 12, d); R(a, x + 2, y + 2, x + 2, y + 12, l)
        R(a, 1, y, 46, y + 1, l); R(a, 1, y + 13, 46, y + 14, s)
        R(a, 1, y, 3, y + 14, d); R(a, 44, y, 46, y + 14, d); R(a, 1, y, 1, y + 12, h); R(a, 44, y, 44, y + 12, h)
    return a


def warehouse_parts():
    """columns: L M R (16 px) of 5 rows: roof, roof edge, wall, wall, wall foot; plus inserts"""
    o, s0, s1, s2, s3, s4, s5 = ST
    base = canvas(48, 80, s2)
    # roof: ribs running down, ridge on top
    R(base, 0, 0, 47, 27, s2)
    for x in range(0, 48, 8): R(base, x, 2, x, 25, s3); R(base, x + 1, 2, x + 1, 25, s1)
    R(base, 0, 0, 47, 0, o); R(base, 0, 1, 47, 2, s4); R(base, 0, 25, 47, 26, s4); R(base, 0, 27, 47, 28, s0)
    # wall
    R(base, 0, 29, 47, 79, s1)
    for x in range(0, 48, 4): R(base, x, 31, x, 77, s2); R(base, x + 1, 31, x + 1, 77, s0)
    R(base, 0, 29, 47, 31, o); R(base, 0, 77, 47, 78, s0); R(base, 0, 79, 47, 79, o); R(base, 0, 72, 47, 73, s2); R(base, 0, 74, 47, 74, s0)
    R(base, 0, 0, 0, 79, o); R(base, 1, 1, 1, 26, s4); R(base, 1, 32, 2, 76, s3)
    R(base, 47, 0, 47, 79, o); R(base, 46, 1, 46, 26, s4); R(base, 45, 32, 46, 76, s0)
    win = canvas(16, 16); win[:] = base[32:48, 16:32]
    R(win, 1, 2, 14, 12, o); R(win, 2, 3, 13, 11, W2); R(win, 2, 3, 13, 5, W1); R(win, 7, 2, 8, 12, o); R(win, 1, 13, 14, 13, s3); R(win, 2, 10, 13, 11, W3)
    dark = win.copy()
    for c, n in ((W1, s2), (W2, s1), (W3, s0)): dark[(dark[..., :3] == c).all(-1)] = n + (255,)
    sh = canvas(32, 32); sh[:] = np.tile(base[48:80, 16:32], (1, 2, 1))
    R(sh, 0, 0, 31, 31, o)
    for x in range(-8, 32, 8):                          # hazard bar
        for i in range(4):
            for j in range(4):
                if 1 <= x + i + j <= 30: P(sh, [(x + i + j, 1 + j)], YEL)
    for y in range(6, 30, 3): R(sh, 2, y, 29, y + 1, s2); R(sh, 2, y, 29, y, s3)
    R(sh, 2, 29, 29, 30, s1); R(sh, 14, 28, 17, 28, YEL)
    door = canvas(16, 32); door[:] = base[48:80, 16:32]
    R(door, 5, 0, 10, 3, o); R(door, 6, 1, 9, 2, W1)                         # lamp
    R(door, 1, 8, 14, 31, o); R(door, 2, 9, 13, 30, s0); R(door, 3, 10, 12, 30, s1); R(door, 4, 12, 11, 17, W2); R(door, 4, 12, 11, 13, W1); R(door, 7, 12, 8, 17, o); R(door, 11, 21, 11, 23, YEL)
    vent = canvas(16, 16); vent[:] = base[4:20, 16:32]
    vent[:] = base[0:16, 16:32]
    R(vent, 3, 3, 12, 13, o); R(vent, 4, 4, 11, 7, s4); R(vent, 4, 8, 11, 12, s1); R(vent, 5, 9, 10, 9, o); R(vent, 5, 11, 10, 11, o)
    logo = canvas(32, 32); logo[:] = np.tile(base[32:64, 16:32], (1, 2, 1))
    return base, win, dark, sh, door, vent, logo


def emblem(a, x, y, c1, c2, link, rows=HELIX):
    art(a, x, y, rows, {'a': c1, 'b': c2, '-': link})


def brick_parts():
    """town houses: L M R columns, rows: roof, cornice + window floor, upper ground floor, ground floor"""
    o, s, d, m, l, h = PLUM
    b = canvas(48, 64, d)
    R(b, 0, 0, 47, 13, s); R(b, 0, 0, 47, 0, o); R(b, 0, 1, 47, 2, l); R(b, 0, 3, 47, 3, o)
    for x, y in ((5, 6), (11, 9), (21, 7), (27, 10), (37, 6), (43, 9)): R(b, x, y, x + 1, y, d)
    R(b, 0, 11, 47, 11, o); R(b, 0, 12, 47, 14, h); R(b, 0, 14, 47, 15, l); R(b, 0, 16, 47, 16, o)
    for y in range(17, 64):                                   # brick courses
        if y % 4 == 0: R(b, 0, y, 47, y, s)
        else:
            off = 0 if (y // 4) % 2 else 4
            for x in range(off, 48, 8): P(b, [(x, y)], s)
            if y % 4 == 1:
                for x in range(off + 1, 48, 8): R(b, x, y, x + 2, y, m)
    R(b, 0, 60, 47, 62, s); R(b, 0, 63, 47, 63, o)
    R(b, 0, 0, 0, 63, o); R(b, 1, 3, 2, 13, l); R(b, 1, 17, 1, 62, l)
    R(b, 47, 0, 47, 63, o); R(b, 45, 3, 46, 13, l); R(b, 46, 17, 46, 62, s)
    def window(base, lit):
        w = base.copy()
        R(w, 2, 2, 13, 13, o); R(w, 3, 3, 12, 11, {0: s, 1: W2, 2: W2}[lit]); R(w, 2, 13, 13, 13, h); R(w, 2, 12, 13, 12, l)
        if lit:
            R(w, 3, 3, 12, 5, W1)
            if lit == 2: R(w, 3, 3, 4, 11, W3); R(w, 11, 3, 12, 11, W3)          # curtains
            else: pass
        else: P(w, [(4, 9), (5, 8), (6, 7), (7, 6), (5, 9), (6, 8)], m)
        R(w, 7, 3, 8, 11, o); R(w, 3, 7, 12, 7, o)
        return w
    mid = b[16:32, 16:32]
    wins = [window(mid, k) for k in (0, 1, 2)]
    door = canvas(16, 32); door[:] = b[32:64, 16:32]
    R(door, 6, 1, 9, 4, o); R(door, 7, 2, 8, 3, W1); P(door, [(5, 5), (10, 5), (7, 5), (8, 5)], W3)
    R(door, 2, 9, 13, 31, o); R(door, 3, 10, 12, 31, W3); R(door, 3, 10, 12, 10, W2); R(door, 4, 12, 7, 18, W2); R(door, 8, 12, 11, 18, W2); R(door, 4, 12, 11, 13, W1)
    R(door, 7, 12, 8, 30, o); R(door, 4, 21, 6, 29, s); R(door, 9, 21, 11, 29, s); P(door, [(6, 20), (9, 20)], W1)
    R(door, 1, 31, 14, 31, h)
    # shop front, 2 wide: glass with shelves
    shop = canvas(32, 32); shop[:] = b[32:64, 8:40]
    R(shop, 1, 4, 30, 28, o); R(shop, 2, 8, 29, 27, W2); R(shop, 2, 8, 29, 11, W1); R(shop, 2, 17, 29, 17, W3); R(shop, 2, 26, 29, 27, W3)
    R(shop, 15, 8, 16, 27, o)
    for x in (4, 9, 19, 24): R(shop, x, 13, x + 3, 16, PLUM[3]); R(shop, x + 1, 12, x + 2, 12, PLUM[5]); R(shop, x, 22, x + 3, 25, PLUM[4])
    for x in range(0, 32, 8): R(shop, x + 2, 3, x + 5, 8, h); R(shop, x, 3, x + 1, 8, m); R(shop, x + 6, 3, x + 7, 8, m)
    R(shop, 0, 3, 0, 9, o); R(shop, 31, 3, 31, 9, o)
    R(shop, 1, 9, 30, 9, o); R(shop, 1, 3, 30, 3, o); R(shop, 1, 28, 30, 28, l)
    boards = canvas(32, 32); boards[:] = b[32:64, 8:40]       # closed shop: boarded up
    R(boards, 1, 8, 30, 28, o); R(boards, 2, 9, 29, 27, s)
    for y in (11, 19): R(boards, 2, y, 29, y + 4, W3); R(boards, 2, y, 29, y, YED); R(boards, 2, y + 4, 29, y + 4, PLUM[0]); P(boards, [(4, y + 2), (27, y + 2), (11, y + 2), (20, y + 2)], PLUM[0])
    R(boards, 1, 28, 30, 28, l)
    tank = b[0:16, 16:32].copy()
    R(tank, 3, 4, 12, 11, o); R(tank, 4, 5, 11, 7, l); R(tank, 4, 8, 11, 10, d); R(tank, 6, 5, 6, 10, h)
    return b, wins, door, shop, boards, tank


def neon_sign(w, s, c, dark, back=OUT):
    a = canvas(w, 16, back)
    R(a, 0, 0, w - 1, 0, dark); R(a, 0, 15, w - 1, 15, dark); R(a, 0, 0, 0, 15, dark); R(a, w - 1, 0, w - 1, 15, dark)
    big(a, (w - len(s) * 8 + 2) // 2, 3, s, c, dark)
    return a


def gym_art():
    """9 x 7: black glass hall with violet neon; corners left open"""
    a = canvas(144, 112)
    k0, k1, k2, k3 = (16, 16, 32), (32, 32, 56), (48, 48, 80), (80, 80, 120)
    def half(x0, y0, x1, y1, c):                      # mirrored
        R(a, x0, y0, x1, y1, c); R(a, 143 - x1, y0, 143 - x0, y1, c)
    # upper block, slanted shoulders
    for y in range(18, 62):
        x = max(20, 36 - (y - 18))
        half(x, y, 71, y, k1); half(x, y, x + 1, y, OUT); half(x + 2, y, x + 3, y, VIO if y > 19 else OUT); half(x + 4, y, x + 4, y, VIOD)
    half(36, 17, 71, 18, OUT); half(38, 19, 71, 20, VIO); half(39, 21, 71, 21, VIOD)
    for x in range(40, 70, 8): half(x + 2, 26, x + 5, 57, k0); half(x + 2, 26, x + 5, 27, k3)
    # crest: a closed eye / crescent on a round disc
    cy = 23
    for y in range(0, 48):
        for x in range(48, 96):
            d = ((x - 71.5) ** 2 + (y - cy) ** 2) ** .5
            if d < 22.5: P(a, [(x, y)], OUT)
            if d < 21: P(a, [(x, y)], VIO)
            if d < 18.5: P(a, [(x, y)], VIOD)
            if d < 17.2: P(a, [(x, y)], k0)
            e = ((x - 71.5) ** 2 + (y - cy + 6) ** 2) ** .5
            if d < 13.5 and e > 12.5: P(a, [(x, y)], PINK if e > 13.6 else VIO)
    R(a, 70, 12, 73, 15, CYAN); R(a, 71, 11, 72, 16, CYAN)
    # lower hall
    R(a, 0, 58, 143, 111, k1); R(a, 0, 58, 143, 59, OUT); R(a, 1, 60, 142, 61, VIO); R(a, 1, 62, 142, 62, VIOD); R(a, 1, 63, 142, 67, k2); R(a, 1, 68, 142, 68, OUT)
    R(a, 0, 58, 1, 111, OUT); R(a, 142, 58, 143, 111, OUT)
    for x in range(4, 52, 16):
        R(a, x, 74, x + 7, 103, OUT); R(a, x + 1, 75, x + 6, 102, k0); R(a, x + 1, 75, x + 6, 76, k3); R(a, x + 3, 80, x + 4, 95, VIOD)
        x = 136 - x; R(a, x, 74, x + 7, 103, OUT); R(a, x + 1, 75, x + 6, 102, k0); R(a, x + 1, 75, x + 6, 76, k3); R(a, x + 3, 80, x + 4, 95, VIOD)
    half(2, 106, 58, 107, k2); half(2, 108, 58, 108, VIOD); half(2, 109, 71, 111, k0)
    # entrance
    R(a, 54, 70, 89, 111, OUT); R(a, 56, 72, 87, 72, PINK); R(a, 56, 72, 56, 110, PINK); R(a, 87, 72, 87, 110, PINK); R(a, 57, 73, 86, 73, PINKD); R(a, 57, 73, 57, 110, PINKD); R(a, 86, 73, 86, 110, PINKD)
    R(a, 58, 74, 85, 86, k0); big(a, 61, 75, 'GYM', PINK, PINKD)
    R(a, 63, 88, 80, 111, VIOD); R(a, 64, 89, 79, 111, k0); R(a, 65, 92, 78, 111, (40, 24, 72)); R(a, 66, 98, 77, 111, VIOD); R(a, 68, 104, 75, 111, VIO)
    R(a, 71, 92, 72, 103, k0)
    R(a, 58, 88, 61, 110, k2); R(a, 82, 88, 85, 110, k2); R(a, 59, 90, 60, 94, CYAN); R(a, 83, 90, 84, 94, CYAN)
    return a


def double_helix(a, x, y, h, w=16, c1=VIO, c2=PINK, link=VIOD):
    """two strands, same left/right and up/down so its tiles are shared"""
    import math
    m = h / 2
    for j in range(h):
        d = abs(math.cos((j + .5 - m) / m * math.pi * 1.0)) * (w / 2 - 1.5)
        l, r = int(w / 2 - .5 - d), int(w / 2 + .5 + d)
        if j % 3 == 1 and r - l > 3: R(a, x + l, y + j, x + r, y + j, link)
        for q in (l, l + 1): P(a, [(x + q, y + j), (x + w - 1 - q, y + j)], c1 if (j < h / 4 or j >= h - h / 4) else c2)


def ship_art(n=6):
    """moored freighter seen from the side, bow to the right; (n + 7) wide x 6: bridge house, deck, hull, waterline. Drawn on water."""
    w = (n + 7) * 16; a = canvas(w, 96)
    o, s0, s1, s2, s3, s4, s5 = ST
    hull, hd, hl = PLUM[2], PLUM[1], PLUM[4]
    for y in range(40, 88):
        r = w - 2 - (y - 40)                          # bow rakes at 45 degrees, so its tiles repeat
        c = RED[2] if y > 75 else PLUM[0] if y == 75 else hull
        R(a, 1, y, r, y, c); P(a, [(1, y), (r, y)], PLUM[0]); P(a, [(2, y)], hl if y < 75 else RED[3])
        if y < 75: P(a, [(r - 1, y), (r - 2, y)], hl)
    R(a, 1, 40, w - 3, 40, PLUM[0]); R(a, 2, 41, w - 4, 42, PLUM[5]); R(a, 2, 43, w - 6, 44, hl); R(a, 2, 45, w - 8, 45, PLUM[0])
    for x in range(20, w - 60, 16): R(a, x, 50, x + 7, 55, PLUM[0]); R(a, x + 1, 51, x + 6, 54, W2); R(a, x + 1, 51, x + 6, 51, W1)
    R(a, 2, 66, w - 30, 66, hd); R(a, 1, 86, w - 49, 87, RED[1])
    for x, ramp in ((64, RED), (112, TEAL)): a[8:40, x:x + 48] = container(ramp)
    # bridge house at the stern
    R(a, 8, 0, 55, 39, o); R(a, 9, 1, 54, 39, s2); R(a, 9, 1, 54, 3, s4); R(a, 9, 16, 54, 17, o); R(a, 9, 18, 54, 19, s4); R(a, 9, 32, 54, 33, s1); R(a, 9, 37, 54, 39, s1)
    for y in (6, 22):
        for x in range(12, 52, 8): R(a, x, y, x + 5, y + 6, o); R(a, x + 1, y + 1, x + 4, y + 5, W2); R(a, x + 1, y + 1, x + 4, y + 2, W1)
    return a


def lamp_art():
    """1 x 3: warm head, post, foot"""
    a = canvas(16, 48); o = ST[0]
    R(a, 7, 10, 8, 44, ST[3]); R(a, 6, 10, 6, 44, o); R(a, 9, 10, 9, 44, o); R(a, 7, 10, 7, 44, ST[4])
    R(a, 3, 1, 12, 9, o); R(a, 4, 2, 11, 3, ST[4]); R(a, 4, 4, 11, 8, W2); R(a, 5, 4, 10, 6, W1); R(a, 6, 0, 9, 0, o)
    R(a, 4, 41, 11, 46, o); R(a, 5, 42, 10, 45, ST[3]); R(a, 5, 42, 10, 42, ST[5])
    return a


def banner_art():
    """1 x 2: HELIX cloth hanging from the lamp post (stands on a lampfoot)"""
    a = canvas(16, 32); o = OUT
    R(a, 1, 0, 14, 1, ST[4]); R(a, 1, 2, 14, 27, o); R(a, 2, 2, 13, 26, (32, 32, 56)); R(a, 2, 2, 2, 26, VIOD); R(a, 13, 2, 13, 26, VIOD)
    double_helix(a, 3, 4, 20, 10)
    R(a, 7, 28, 8, 31, ST[4]); R(a, 6, 28, 6, 31, ST[0]); R(a, 9, 28, 9, 31, ST[0]); R(a, 2, 26, 13, 26, VIO)
    return a


def things():
    o = OUT; d = {}
    a = d['barrel'] = canvas(16, 16); R(a, 3, 1, 12, 14, o); R(a, 4, 0, 11, 15, o); R(a, 4, 1, 11, 3, ST[4]); R(a, 5, 2, 10, 2, ST[3]); R(a, 4, 5, 11, 13, ST[2]); R(a, 4, 5, 5, 13, ST[4]); R(a, 10, 5, 11, 13, ST[1]); R(a, 4, 9, 11, 9, YEL); R(a, 4, 14, 11, 14, ST[1])
    a = d['crate'] = canvas(16, 16); R(a, 0, 1, 15, 15, o); R(a, 1, 2, 14, 14, W3); R(a, 1, 2, 14, 3, W2); R(a, 1, 13, 14, 13, YED); R(a, 1, 2, 2, 14, W2); R(a, 13, 4, 14, 14, YED)
    for i in range(9): P(a, [(3 + i, 4 + i), (4 + i, 4 + i), (12 - i, 4 + i), (11 - i, 4 + i)], YED)
    a = d['fence'] = canvas(16, 16); R(a, 0, 1, 15, 1, ST[5]); R(a, 0, 14, 15, 14, ST[1]); R(a, 0, 2, 0, 15, ST[5]); R(a, 15, 2, 15, 15, ST[1])
    for y in range(3, 14):
        for x in range(1, 15):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0: P(a, [(x, y)], ST[4])
    a = d['sign'] = canvas(16, 16); R(a, 1, 0, 14, 11, OUT); R(a, 2, 1, 13, 10, CYAND); R(a, 3, 2, 12, 9, (16, 16, 32)); R(a, 4, 3, 9, 3, CYAN); R(a, 4, 5, 11, 5, CYAN); R(a, 4, 7, 8, 7, PINK); R(a, 4, 12, 5, 15, ST[3]); R(a, 10, 12, 11, 15, ST[3]); R(a, 3, 12, 3, 15, OUT); R(a, 12, 12, 12, 15, OUT)
    a = d['bollard'] = canvas(16, 16); R(a, 4, 4, 11, 14, ST[0]); R(a, 3, 3, 12, 7, ST[0]); R(a, 4, 4, 11, 6, ST[4]); R(a, 5, 8, 10, 13, ST[2]); R(a, 5, 8, 6, 13, ST[4])
    return d


def pool_art(ground):
    """3 x 2 pool of lamp light on the street"""
    g = np.array(ground.convert('RGBA')); a = np.tile(g, (2, 3, 1))
    for y in range(32):
        for x in range(48):
            d = ((x - 23.5) / 22) ** 2 + ((y - 15.5) / 14) ** 2
            k = (min(x, 47 - x) + min(y, 31 - y)) % 2
            if d < .22 or d < .34 and k: c = GLOW[1]
            elif d < .72 or d < .98 and k: c = GLOW[0]
            else: continue
            P(a, [(x, y)], c)
    return a


def hatch_art():
    """open cellar hatch with steps going down, lantern light inside"""
    a = canvas(16, 16, CON[1]); R(a, 0, 0, 15, 15, ST[0]); R(a, 1, 1, 14, 2, ST[4]); R(a, 1, 1, 1, 14, ST[3]); R(a, 14, 1, 14, 14, ST[3])
    for k, c in enumerate((ST[0], YED, YED, W2)): R(a, 3, 3 + k * 3, 12, 4 + k * 3, c); R(a, 3, 5 + k * 3, 12, 5 + k * 3, ST[0])
    return a


def portal_art():
    """3 x 2 concrete tunnel mouth, lamps either side"""
    a = canvas(48, 32, ST[2]); o = ST[0]
    R(a, 0, 0, 47, 0, o); R(a, 0, 1, 47, 3, ST[4]); R(a, 0, 4, 47, 4, ST[1]); R(a, 0, 0, 0, 31, o); R(a, 47, 0, 47, 31, o); R(a, 1, 5, 2, 31, ST[3]); R(a, 45, 5, 46, 31, ST[3])
    for y in range(6, 32):
        w = 14 if y > 12 else 14 - (13 - y) * (13 - y) // 5
        R(a, 24 - w - 2, y, 23 + w + 2, y, ST[4])
    for y in range(8, 32):
        w = 13 if y > 13 else 13 - (14 - y) * (14 - y) // 4
        R(a, 24 - w, y, 23 + w, y, (8, 8, 16))
    for x in (4, 38): R(a, x, 9, x + 5, 14, o); R(a, x + 1, 10, x + 4, 13, W1); R(a, x + 1, 15, x + 4, 16, YED)
    for x in range(12, 36, 8): R(a, x, 30, x + 3, 31, YED)
    return a


GLOW = [(80, 72, 88), (120, 96, 88), (168, 128, 88)]                      # street under a lamp


def uniq(*ls):
    out = []
    for l in ls:
        for c in l:
            if tuple(c) not in out: out.append(tuple(c))
    return out


def nightfall():
    """-> Set with every city part by name"""
    import refs, biomes
    t = refs.sec(11)
    street = [c for c in uniq([biomes.Night(12, i, c) for i, c in enumerate(t.pals[12]) if i]) if c != (56, 80, 104)]
    S = Set({'street': uniq(street, GLOW), 'tower': TOWER, 'steel': uniq(ST, CON, [YEL, YED, W1, W2]), 'red': uniq(RED, [VIO, VIOD, W1, ST[1], ST[2], ST[3], ST[4], ST[5], ST[6]]),
             'brick': uniq(PLUM, [W1, W2, W3, RED[2], RED[4], YEL, YED, ST[2], ST[4]]), 'neon': uniq(TEAL, [PINK, PINKD, CYAN, CYAND, VIO, VIOD, (16, 16, 32), (32, 32, 56), (80, 80, 120)])})
    allp = ['steel', 'brick', 'red', 'neon']
    # ---- pieces of the pack's city set: street, kerbs, office towers
    ids = [0x288, 0x289, 0x28a, 0x290, 0x291, 0x292, 0x298, 0x299, 0x29a, 0x28b, 0x28c, 0x293, 0x294, 0x2a3, 0x2a4, 0x29c]
    S.st = old(S, 11, ids)
    tw = [0x2a8, 0x2a9, 0x2aa, 0x2b0, 0x2b1, 0x2b2, 0x2b8, 0x2b9, 0x2ba, 0x2c8, 0x2c9, 0x2ca, 0x2cb, 0x2cc, 0x2d0, 0x2d1, 0x2d2, 0x2d3, 0x2d4, 0x2d8, 0x2d9, 0x2da, 0x2db]
    S.tw = old(S, 11, tw)
    n = lambda c: biomes.Night(9, 0, c)
    S.lit = old(S, 11, [0x2c9, 0x2ca, 0x2cb], {n((216, 240, 248)): W1, n((168, 224, 248)): W2, n((120, 200, 208)): W3})
    road = S.st[0x291]
    # ---- quay concrete: 9 cells + inner corners are cut from one drawing
    c = canvas(48, 48, CON[1])
    for k in (0, 16, 32): R(c, k, 0, k, 47, CON[0]); R(c, 0, k, 47, k, CON[0]); R(c, k + 1, 1, k + 1, 47, CON[2]); R(c, 0, k + 1, 47, k + 1, CON[2])
    for k in (0, 16, 32): R(c, k, 0, k, 47, CON[0])
    S.add('con', c[16:32, 16:32], 'steel')
    m = c[16:32, 16:32].copy()
    q = {}
    for name, sides in dict(n='n', s='s', w='w', e='e', nw='nw', ne='ne', sw='sw', se='se').items():       # border towards the street
        a = m.copy()
        if 'n' in sides: R(a, 0, 0, 15, 0, ST[0]); R(a, 0, 1, 15, 3, CON[3]); R(a, 0, 4, 15, 4, CON[0])
        if 's' in sides: R(a, 0, 11, 15, 11, CON[0]); R(a, 0, 12, 15, 14, CON[3]); R(a, 0, 15, 15, 15, ST[0])
        if 'w' in sides: R(a, 0, 0 if 'n' not in sides else 1, 0, 15, ST[0]); R(a, 1, 1 if 'n' in sides else 0, 3, 14 if 's' in sides else 15, CON[3]); R(a, 4, 4 if 'n' in sides else 0, 4, 11 if 's' in sides else 15, CON[0])
        if 'e' in sides: R(a, 15, 0, 15, 15, ST[0]); R(a, 12, 1 if 'n' in sides else 0, 14, 14 if 's' in sides else 15, CON[3]); R(a, 11, 4 if 'n' in sides else 0, 11, 11 if 's' in sides else 15, CON[0])
        S.add('con_' + name, a, 'steel')
    for name, (x, y) in dict(inw=(0, 0), ine=(15, 0), isw=(0, 15), ise=(15, 15)).items():
        a = m.copy(); sx, sy = (1 if x == 0 else -1), (1 if y == 0 else -1)
        for i in range(5):
            for j in range(5): P(a, [(x + sx * i, y + sy * j)], ST[0] if i == j == 0 else CON[0] if max(i, j) == 4 else CON[3])
        S.add('con_' + name, a, 'steel')
    haz = m.copy()
    for x in range(-16, 16, 8):
        for j in range(6): P(haz, [(x + j + i, 5 + j) for i in range(4)], YEL)
    R(haz, 0, 4, 15, 4, CON[0]); R(haz, 0, 11, 15, 11, CON[0])
    S.add('hazard', haz, 'steel')
    # quay wall over the water: lip, wall with tyre, waterline. west/east ends and side edges
    sea = np.array(refs.tile_img(0x1d9, 11, biomes.Night)); deep, wave = tuple(sea[0, 0]), (48, 72, 144)
    lip = m.copy(); R(lip, 0, 6, 15, 6, CON[0]); R(lip, 0, 7, 15, 8, YEL); R(lip, 4, 7, 7, 8, ST[0]); R(lip, 12, 7, 15, 8, ST[0]); R(lip, 0, 9, 15, 11, CON[3]); R(lip, 0, 12, 15, 12, ST[5]); R(lip, 0, 13, 15, 15, ST[1])
    wall = canvas(16, 16, ST[1]); R(wall, 0, 0, 15, 1, ST[2]); R(wall, 0, 8, 15, 8, ST[0]); R(wall, 0, 9, 15, 10, ST[2]); R(wall, 0, 13, 15, 15, ST[0]); R(wall, 0, 0, 0, 13, ST[0])
    tyre = wall.copy(); R(tyre, 4, 1, 11, 10, ST[0]); R(tyre, 5, 0, 10, 11, ST[0]); R(tyre, 6, 3, 9, 8, ST[1]); P(tyre, [(5, 2), (6, 1), (7, 1), (4, 3)], ST[3])
    S.add('lip', lip, 'steel'); S.add('wall', wall, 'steel'); S.add('tyre', tyre, 'steel')
    for side in 'we':
        a = m.copy(); f = (lambda x: x) if side == 'w' else (lambda x: 15 - x)
        for x, cc in ((0, ST[0]), (1, ST[5]), (2, CON[3]), (3, CON[3]), (4, CON[0])): R(a, f(x), 0, f(x), 15, cc)
        S.add('edge_' + side, a, 'steel')
        l2 = lip.copy()
        for x, cc in ((0, ST[0]), (1, ST[5]), (2, CON[3]), (3, CON[3])): R(l2, f(x), 0, f(x), 12, cc)
        R(l2, f(0), 0, f(0), 15, ST[0]); S.add('lip_' + side, l2, 'steel')
        w2 = wall.copy(); R(w2, f(0), 0, f(0), 15, ST[0]); R(w2, min(f(1), f(2)), 0, max(f(1), f(2)), 12, ST[3]); S.add('wall_' + side, w2, 'steel')
    # ---- containers
    S.add('box_red', container(RED), 'red'); S.add('box_teal', container(TEAL), 'neon'); S.add('box_plum', container(PLUM), 'brick')
    S.add('box_red2', container(RED, 2), 'red'); S.add('box_teal2', container(TEAL, 2), 'neon'); S.add('box_plum2', container(PLUM, 2), 'brick')
    # ---- warehouses
    base, win, dark, sh, door, vent, logo = warehouse_parts()
    S.add('wh', base, 'steel'); S.add('wh_win', win, 'steel'); S.add('wh_shut', sh, 'steel'); S.add('wh_door', door, 'steel', {(0, 1): MB['door']})
    R(logo, 1, 1, 30, 30, OUT); R(logo, 2, 2, 29, 29, VIO); R(logo, 3, 3, 28, 28, (32, 32, 56)); double_helix(logo, 8, 5, 22)
    S.add('wh_logo', logo, ['neon', 'steel'])
    # ---- town houses
    b, wins, dr, shop, boards, tank = brick_parts()
    S.add('br', b, 'brick');
    for k, w in zip(('win0', 'win1'), wins): S.add('br_' + k, w, 'brick')
    S.add('br_door', dr, 'brick', {(0, 1): MB['door']}); S.add('br_shop', shop, 'brick'); S.add('br_board', boards, 'brick')
    S.add('sign_helix', neon_sign(48, 'HELIX', VIO, VIOD), 'neon'); S.add('sign_shop', neon_sign(48, 'SHOP', CYAN, CYAND), 'neon'); S.add('sign_cafe', neon_sign(48, 'CAFE', PINK, PINKD), 'neon')
    # ---- the gym
    S.add('gym', gym_art(), 'neon', {(4, 6): MB['door']}, on=road)
    # ---- small things on the street: top layer = drawn over people
    for name, ground in (('', road), ('c', S.names['con'][0][0])):
        S.add('lamp' + name, lamp_art()[:32], 'steel', on=ground); S.add('lampfoot' + name, lamp_art()[32:], 'steel', on=ground)
        S.add('banner' + name, banner_art(), ['neon', 'steel'], on=ground)
        for k, v in things().items():
            if name == 'c' or k in ('barrel', 'crate', 'sign', 'fence', 'fence_w', 'fence_e'): S.add(k + name, v, ['brick', 'steel'] if k != 'sign' else ['neon', 'steel'], on=ground)
    S.add('pool', pool_art(refs.tile_img(0x291, 11, biomes.Night)), 'street')
    S.add('hatch', hatch_art(), 'steel', {(0, 0): MB['door']})
    S.add('portal', portal_art(), 'steel', {(1, 1): MB['door']})
    pud = np.array(refs.tile_img(0x291, 11, biomes.Night).convert('RGBA')); pud = np.tile(pud, (1, 2, 1))
    for y in range(4, 13):
        for x in range(2, 30):
            d = ((x - 15.5) / 13) ** 2 + ((y - 8) / 4.2) ** 2
            if d < 1: P(pud, [(x, y)], OUT if d < .8 else (56, 72, 104))
    R(pud, 8, 7, 23, 7, (64, 56, 80)); R(pud, 10, 10, 21, 10, (72, 88, 128)); S.add('puddle', pud, 'street')
    # ---- gantry crane: beam and legs (top layer, over ship, water and quay)
    beam = canvas(16, 16); R(beam, 0, 2, 15, 13, ST[0]); R(beam, 0, 3, 15, 4, YEL); R(beam, 0, 11, 15, 12, YED)
    for i in range(8): P(beam, [(i, 5 + i * 6 // 8), (15 - i, 5 + i * 6 // 8), (i, 10 - i * 6 // 8), (15 - i, 10 - i * 6 // 8)], YED)
    leg = np.zeros_like(beam); R(leg, 3, 0, 12, 15, ST[0]); R(leg, 4, 0, 5, 15, YEL); R(leg, 10, 0, 11, 15, YED)
    for i in range(4): P(leg, [(6 + i, i), (9 - i, i + 4), (6 + i, i + 8), (9 - i, i + 12)], YED)
    foot = leg.copy(); R(foot, 1, 8, 14, 15, ST[0]); R(foot, 2, 9, 13, 13, ST[3]); R(foot, 2, 9, 13, 9, ST[4]); R(foot, 3, 12, 5, 15, ST[1]); R(foot, 10, 12, 12, 15, ST[1])
    hook = canvas(16, 16); R(hook, 7, 0, 8, 15, ST[0]); P(hook, [(7, y) for y in range(16)], ST[4])
    trol = canvas(16, 16); trol[:8] = beam[:8]; R(trol, 2, 5, 13, 15, ST[0]); R(trol, 3, 6, 12, 14, ST[4]); R(trol, 4, 9, 11, 12, W1)
    sh = canvas(16, 16); R(sh, 0, 0, 15, 2, ST[0]); P(sh, [(x, 3) for x in range(0, 16, 2)], ST[0]); S.shadow = S.quads(sh, 'steel')
    S.crane = dict(beam=beam, leg=leg, foot=foot, hook=hook, trol=trol)
    # ---- ship
    S.add('ship', ship_art(6), ['brick', 'steel', 'red', 'neon'], on=0x1d9)
    dash = canvas(16, 16); R(dash, 0, 7, 9, 8, YED); S.add('dash', dash, 'steel', on=road)
    return S


# ================================================================ set 99: rooms (gym, resistance cellar, harbor tunnel)
DK = [(8, 8, 16), (16, 16, 32), (24, 24, 48), (32, 32, 64), (40, 40, 80), (56, 56, 104), (80, 72, 136), (112, 104, 168)]
NEON = [(8, 8, 16), PINK, PINKD, CYAN, CYAND, VIO, VIOD, (24, 24, 48), (32, 32, 64), (40, 40, 80), (56, 56, 104), YEL, YED, (248, 248, 248), (16, 16, 32)]
LIGHT = [(24, 24, 48), (32, 32, 64), (40, 40, 80), (248, 248, 216), (248, 224, 128), (200, 152, 72), (120, 88, 72), (72, 56, 80),
         (208, 248, 248), (120, 216, 240), (56, 136, 184), (40, 80, 128), (40, 56, 104), (56, 56, 104), (16, 16, 32)]
STONE = [(16, 8, 16), (40, 24, 32), (64, 48, 48), (88, 64, 56), (112, 88, 72), (136, 112, 88), (168, 144, 112), (200, 176, 136), (248, 224, 152), (240, 176, 88), (168, 104, 56), (80, 56, 56), (104, 72, 56), (152, 88, 48), (56, 40, 48)]
WOOD = [(16, 8, 16), (72, 40, 32), (104, 64, 40), (144, 96, 56), (184, 136, 80), (224, 184, 120), (248, 232, 184), (56, 72, 120), (88, 112, 168), (144, 168, 208), (232, 232, 232), (160, 56, 56), (208, 96, 80), (64, 112, 88), (112, 160, 112)]
TUNNEL = [(8, 8, 16), (24, 24, 40), (40, 40, 56), (48, 48, 64), (56, 56, 72), (72, 72, 88), (96, 96, 104), (128, 128, 128), (168, 160, 144), (208, 200, 168), (248, 232, 160), (248, 176, 72), (184, 104, 48), (112, 72, 56), YEL]
STYLE = {   # name: palette, void, top, rim, front dark..light, floor a, floor b, floor line
    'gym': ('dark', DK[0], DK[3], DK[6], DK[1], DK[2], DK[4]),
    'cel': ('stone', STONE[0], STONE[0], STONE[4], STONE[1], STONE[3], STONE[5]),
    'tun': ('tunnel', TUNNEL[0], TUNNEL[0], TUNNEL[6], TUNNEL[5], TUNNEL[7], TUNNEL[9])}


def rim_art(style, mask):
    """top of a wall; mask letters n s w e = open ground on that side, 1..4 = open only at the corner nw ne sw se"""
    pal, void, top, rim, *_ = STYLE[style]
    a = canvas(16, 16, top)
    if style == 'gym': R(a, 7, 7, 8, 8, DK[4])
    lo = DK[5] if style == 'gym' else tuple(int(v * .7) for v in rim)
    for ch, (x0, y0, x1, y1), (u0, v0, u1, v1) in (('n', (0, 0, 15, 1), (0, 2, 15, 2)), ('s', (0, 14, 15, 15), (0, 13, 15, 13)), ('w', (0, 0, 1, 15), (2, 0, 2, 15)), ('e', (14, 0, 15, 15), (13, 0, 13, 15))):
        if ch in mask: R(a, u0, v0, u1, v1, lo)
    for ch, (x0, y0, x1, y1) in (('n', (0, 0, 15, 1)), ('s', (0, 14, 15, 15)), ('w', (0, 0, 1, 15)), ('e', (14, 0, 15, 15))):
        if ch in mask: R(a, x0, y0, x1, y1, rim)
    for ch, x, y in (('1', 0, 0), ('2', 14, 0), ('3', 0, 14), ('4', 14, 14)):
        if ch in mask: R(a, x - (x > 0), y - (y > 0), x + 1 + (x == 0), y + 1 + (y == 0), lo); R(a, x, y, x + 1, y + 1, rim)
    return a


def spot(kind, on):
    """round light on the gym floor"""
    a = gym_floor(); cols = LIGHT[3:8] if kind == 'a' else LIGHT[8:13]
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** .5
            if on:
                if d < 4.2: c = cols[0]
                elif d < 6.2: c = cols[1]
                elif d < 7.4: c = cols[2]
                elif d < 8.4 and (x + y) % 2: c = cols[3]
                else: continue
                P(a, [(x, y)], c)
            elif 5.6 < d < 6.8: P(a, [(x, y)], cols[4] if kind == 'a' else cols[3])
            elif d < 1.2: P(a, [(x, y)], cols[3])
    return a


def gym_floor():
    a = canvas(16, 16, DK[2]); R(a, 0, 0, 15, 0, DK[1]); R(a, 0, 0, 0, 15, DK[1]); R(a, 1, 1, 15, 1, DK[3]); R(a, 1, 1, 1, 15, DK[3])
    return a


def nightrooms():
    S = Set({'dark': uniq(DK, [VIO, VIOD, CYAN, CYAND, PINK, PINKD, (248, 248, 248)]), 'light': LIGHT, 'neon': NEON, 'stone': STONE, 'wood': WOOD, 'tunnel': TUNNEL})
    dn = ['dark', 'neon']
    S.add('void', canvas(16, 16, DK[0]), 'dark')
    # ---- gym
    f = gym_floor(); S.add('gym_floor', f, 'dark')
    sh = f.copy(); R(sh, 0, 0, 15, 3, DK[0]); R(sh, 0, 4, 15, 4, DK[1]); S.add('gym_shade', sh, 'dark')
    fr = canvas(16, 16, DK[1]); R(fr, 0, 0, 15, 0, VIO); R(fr, 0, 1, 15, 1, VIOD); R(fr, 0, 2, 15, 2, DK[0]); R(fr, 0, 4, 0, 14, DK[0]); R(fr, 8, 4, 8, 14, DK[0]); R(fr, 1, 4, 1, 13, DK[3]); R(fr, 9, 4, 9, 13, DK[3]); R(fr, 0, 14, 15, 15, DK[0])
    S.add('gym_front', fr, dn)
    for k in 'ab':
        for on in (1, 0): S.add('spot_%s%d' % (k, on), spot(k, on), 'light')
    for k, c, d in (('a', LIGHT[4], LIGHT[5]), ('b', LIGHT[9], LIGHT[10])):           # switch box, lamp shows which lights are on
        a = f.copy(); R(a, 1, 1, 14, 14, LIGHT[14]); R(a, 2, 2, 13, 12, LIGHT[13]); R(a, 2, 2, 13, 3, LIGHT[2]); R(a, 4, 4, 11, 8, LIGHT[14]); R(a, 5, 5, 10, 7, c); R(a, 5, 7, 10, 7, d)
        R(a, 4 if k == 'a' else 9, 10, 6 if k == 'a' else 11, 11, c); R(a, 7, 10, 8, 11, LIGHT[14]); S.add('switch_' + k, a, 'light')
    mat = f.copy(); R(mat, 0, 2, 15, 13, VIOD); R(mat, 0, 3, 15, 3, VIO); R(mat, 0, 12, 15, 12, VIO); art(mat, 4, 5, ['..xxxx..', '..xxxx..', 'xxxxxxxx', '.xxxxxx.', '..xxxx..', '...xx...'], {'x': PINK})
    S.add('gym_mat', mat, dn, {(0, 0): MB['south']})
    col = f.copy(); R(col, 2, 2, 13, 15, DK[0]); R(col, 3, 3, 12, 14, DK[3]); R(col, 3, 3, 12, 4, DK[6]); R(col, 6, 6, 9, 13, CYAND); R(col, 7, 6, 8, 13, CYAN); S.add('gym_pillar', col, dn)
    # stage: polished floor with neon border, 3x3 crescent, 3x3 floodlight
    st = canvas(48, 48, DK[1])
    for k in range(0, 48, 16): R(st, 0, k, 47, k, DK[0]); R(st, k, 0, k, 47, DK[0]); R(st, 0, k + 1, 47, k + 1, DK[2])
    b = st.copy(); R(b, 0, 0, 47, 1, VIOD); R(b, 0, 46, 47, 46, VIO); R(b, 0, 47, 47, 47, VIOD); R(b, 0, 0, 0, 47, VIOD); R(b, 1, 0, 1, 47, VIO); R(b, 46, 0, 46, 47, VIO); R(b, 47, 0, 47, 47, VIOD)
    S.add('stage', b, dn)
    def moon(a, on):
        for y in range(48):
            for x in range(48):
                d, e = ((x - 23.5) ** 2 + (y - 23.5) ** 2) ** .5, ((x - 23.5) ** 2 + (y - 17) ** 2) ** .5
                if on and d < 23 and (d < 21.5 or (x + y) % 2): P(a, [(x, y)], LIGHT[7] if d > 19 else LIGHT[6])
                if 19.4 < d < 21: P(a, [(x, y)], LIGHT[4] if on else VIOD)
                if d < 16 and e > 14: P(a, [(x, y)], LIGHT[3] if on else VIOD)
        return a
    S.add('moon0', moon(st.copy(), 0), dn); S.add('moon1', moon(st.copy(), 1), ['light', 'dark'])
    # ---- cellar
    c0, c1, c2, c3, c4, c5, c6, c7 = STONE[:8]
    fl = canvas(16, 16, c3)
    for x, y, w, h in ((0, 0, 9, 7), (10, 0, 5, 7), (0, 8, 5, 7), (6, 8, 9, 7)): R(fl, x, y, x + w - 1, y + h - 1, c3); R(fl, x, y, x + w - 1, y, c4); R(fl, x + w, y, x + w, y + h, c2); R(fl, x, y + h, x + w, y + h, c2)
    S.add('cel_floor', fl, 'stone')
    a = fl.copy(); R(a, 0, 0, 15, 3, c1); R(a, 0, 4, 15, 4, c2); S.add('cel_shade', a, 'stone')
    fr = canvas(16, 16, c2)
    for j in range(4):
        for i in range(-1, 3): x = i * 8 + (4 if j % 2 else 0); R(fr, x, j * 4, x + 6, j * 4 + 2, STONE[11]); R(fr, x, j * 4, x + 6, j * 4, c3)
    S.add('cel_up', fr, 'stone'); lo = fr.copy(); R(lo, 0, 13, 15, 15, c1); S.add('cel_front', lo, 'stone')
    a = canvas(16, 32); a[:16] = fr; a[16:] = lo                                       # wall lantern
    for y in range(4, 26):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 13) ** 2) ** .5
            if d < 9 and (d < 7 or (x + y) % 2): P(a, [(x, y)], STONE[10] if d > 5 else STONE[9])
    R(a, 5, 7, 10, 18, c0); R(a, 6, 9, 9, 16, STONE[8]); R(a, 7, 6, 8, 6, c0); S.add('cel_lamp', a, 'stone')
    a = canvas(16, 16, c0); R(a, 1, 0, 14, 15, c2)
    for k in range(4): R(a, 2, k * 4, 13, k * 4 + 2, STONE[4 + k]); R(a, 2, k * 4 + 3, 13, k * 4 + 3, c0)
    S.add('cel_stairs', a, 'stone', {(0, 0): MB['north']})
    w = WOOD
    t = np.tile(fl, (2, 3, 1)); R(t, 0, 4, 47, 26, w[0]); R(t, 1, 5, 46, 20, w[4]); R(t, 1, 5, 46, 5, w[5]); R(t, 1, 21, 46, 25, w[2]); R(t, 2, 27, 5, 31, w[0]); R(t, 42, 27, 45, 31, w[0]); R(t, 3, 27, 4, 30, w[2]); R(t, 43, 27, 44, 30, w[2])   # table with the island map
    R(t, 9, 7, 38, 18, w[6]); R(t, 10, 8, 37, 17, w[9]); art(t, 13, 8, ['...gg........gg......', '..gggg..gg..gggg.....', '...gg..gggg..gg..gg..', '......gggggg....gggg.', '.gg....gggg......gg..', 'gggg....g............', '.gg..........rr......', '............rrrr.....', '.............rr......'], {'g': w[14], 'r': w[11]})
    S.add('table', t, ['wood', 'stone'])
    bd = np.tile(fl, (2, 1, 1)); R(bd, 1, 1, 14, 30, w[0]); R(bd, 2, 2, 13, 4, w[3]); R(bd, 2, 5, 13, 11, w[10]); R(bd, 3, 6, 12, 10, w[6]); R(bd, 2, 12, 13, 26, w[7]); R(bd, 2, 12, 13, 14, w[9]); R(bd, 3, 16, 12, 25, w[8]); R(bd, 2, 27, 13, 29, w[2]); S.add('bunk', bd, ['wood', 'stone'])
    cr = fl.copy(); R(cr, 0, 1, 15, 15, w[0]); R(cr, 1, 2, 14, 14, w[3]); R(cr, 1, 2, 14, 3, w[5]); R(cr, 1, 13, 14, 14, w[1]); R(cr, 1, 7, 14, 8, w[2]); R(cr, 4, 4, 5, 12, w[2]); R(cr, 10, 4, 11, 12, w[2]); S.add('cel_crate', cr, 'wood')
    br = fl.copy(); R(br, 3, 1, 12, 15, w[0]); R(br, 4, 2, 11, 14, w[3]); R(br, 5, 2, 6, 14, w[4]); R(br, 4, 5, 11, 5, w[7]); R(br, 4, 11, 11, 11, w[7]); R(br, 4, 1, 11, 3, w[2]); S.add('cel_barrel', br, 'wood')
    ra = canvas(32, 32); ra[:16] = np.tile(fr, (1, 2, 1)); ra[16:] = np.tile(lo, (1, 2, 1))            # radio desk
    R(ra, 1, 14, 30, 31, w[0]); R(ra, 2, 15, 29, 17, w[5]); R(ra, 2, 18, 29, 30, w[2]); R(ra, 14, 19, 17, 30, w[0]); R(ra, 6, 4, 23, 15, w[0]); R(ra, 7, 5, 22, 14, w[7]); R(ra, 8, 6, 14, 12, w[10]); R(ra, 9, 7, 13, 11, w[13]); R(ra, 17, 7, 20, 8, w[12]); R(ra, 17, 11, 20, 12, w[9]); R(ra, 25, 0, 25, 14, w[9]); S.add('radio', ra, ['wood', 'stone'])
    fg = canvas(32, 32); fg[:16] = np.tile(fr, (1, 2, 1)); fg[16:] = np.tile(lo, (1, 2, 1))            # old tide banner: silver wings over a wave
    R(fg, 3, 2, 28, 26, w[0]); R(fg, 4, 3, 27, 25, w[7]); R(fg, 4, 3, 27, 4, w[9])
    art(fg, 7, 7, ['w................w', 'ww......ww......ww', '.www....ww....www.', '..wwww.wwww.wwww..', '...wwwwwwwwwwww...', '.....wwwwwwww.....', '........ww........', '........ww........', '..................', '..bb...bbb...bb...', 'bb..bbb...bbb..bbb'], {'w': w[10], 'b': w[9]}); S.add('tide', fg, ['wood', 'stone'])
    rg = canvas(48, 32, w[11]); R(rg, 0, 0, 47, 1, w[0]); R(rg, 0, 30, 47, 31, w[0]); R(rg, 0, 0, 1, 31, w[0]); R(rg, 46, 0, 47, 31, w[0]); R(rg, 3, 3, 44, 3, w[5]); R(rg, 3, 28, 44, 28, w[5]); R(rg, 3, 3, 3, 28, w[5]); R(rg, 44, 3, 44, 28, w[5]); R(rg, 8, 14, 39, 17, w[12]); S.add('rug', rg, 'wood')
    # ---- tunnel
    u = TUNNEL
    rd = canvas(16, 16, u[3]); P(rd, [(3, 4), (11, 9), (6, 13)], u[4]); P(rd, [(9, 3), (2, 10), (14, 14)], u[2]); S.add('tun_floor', rd, 'tunnel')
    a = rd.copy(); R(a, 0, 0, 15, 3, u[1]); R(a, 0, 4, 15, 4, u[2]); S.add('tun_shade', a, 'tunnel')
    a = rd.copy(); R(a, 0, 7, 9, 8, u[14]); S.add('tun_line', a, 'tunnel')
    a = rd.copy(); R(a, 7, 0, 8, 9, u[14]); S.add('tun_vline', a, 'tunnel')
    up = canvas(16, 16, u[6])
    for y in range(0, 16, 4):
        for x in range(0, 16, 8): X = x + (4 if y % 8 else 0); R(up, X, y, X + 6, y + 2, u[7]); R(up, X - 8, y, X - 2, y + 2, u[7])
    R(up, 0, 0, 15, 1, u[5]); S.add('tun_up', up, 'tunnel')
    lo = up.copy(); lo[:] = up[:, :]; R(lo, 0, 0, 15, 1, u[6]); R(lo, 0, 8, 15, 9, u[12]); R(lo, 0, 12, 15, 15, u[2]); R(lo, 0, 12, 15, 12, u[5]); S.add('tun_front', lo, 'tunnel')
    a = canvas(48, 48); a[:16] = np.tile(up, (1, 3, 1)); a[16:32] = np.tile(lo, (1, 3, 1)); a[32:] = np.tile(S_sh(rd, u), (1, 3, 1))
    for y in range(4, 48):                                                             # sodium lamp and its glow
        for x in range(48):
            d = ((x - 23.5) / 1.15) ** 2 + ((y - 8) * .75) ** 2
            k = (min(x, 47 - x) + y) % 2
            wall = y < 28
            if d < 150 or d < 230 and k: P(a, [(x, y)], u[9] if wall and d < 90 else u[8] if wall else u[13])
            elif (d < 330 or d < 440 and k) and not wall: P(a, [(x, y)], u[5])
    R(a, 14, 5, 33, 10, u[0]); R(a, 15, 6, 32, 9, u[11]); R(a, 16, 6, 31, 8, u[10]); S.add('tun_lamp', a, 'tunnel')
    a = rd.copy(); R(a, 1, 5, 14, 11, u[0]); R(a, 2, 6, 13, 10, u[9]); 
    for x in range(2, 14, 6): P(a, [(x + j + i, 6 + j) for j in range(5) for i in range(3) if x + i + j < 14], u[12])
    R(a, 3, 12, 4, 15, u[0]); R(a, 11, 12, 12, 15, u[0]); S.add('barrier', a, 'tunnel')
    a = rd.copy(); R(a, 7, 2, 8, 3, u[0]); [R(a, 7 - k // 3, 3 + k, 8 + k // 3, 3 + k, u[12] if k // 3 != 2 else u[10]) for k in range(10)]; R(a, 3, 13, 12, 14, u[0]); R(a, 4, 13, 11, 13, u[12]); S.add('cone', a, 'tunnel')
    a = rd.copy(); R(a, 0, 2, 15, 13, u[2]); art(a, 4, 5, ['..xxxx..', '..xxxx..', 'xxxxxxxx', '.xxxxxx.', '..xxxx..', '...xx...'], {'x': u[10]}); S.add('tun_mat', a, 'tunnel', {(0, 0): MB['south']})
    a = canvas(16, 16, u[0]); S.add('tun_void', a, 'tunnel')
    return S


def S_sh(rd, u):
    a = rd.copy(); R(a, 0, 0, 15, 3, u[1]); R(a, 0, 4, 15, 4, u[2]); return a
