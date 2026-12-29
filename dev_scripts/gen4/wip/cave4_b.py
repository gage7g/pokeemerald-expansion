"""Cave engine B: floor heights -> FRLG cave tiles, plus our own primary tile sets with machines, crates and cells for bases in caves.

  th = Theme('CaveBIce', secondary='SeafoamIslands', ...)     one primary (tiles made on demand) + recoloured palettes
  th.prop('crate', source, rows of metatiles, floor colours)  take a prop out of any tile set of the game
  c = Cave(th, 48, 40, seed)                                  everything starts as solid rock
  c.room/c.tunnel/c.rect/c.blob(..., level, ground)           carve; level 1 low floor, 2 raised, 3 raised twice; ground letters:
        f floor   d dirt/moss patch   w deep water or lava   s still water   i slippery ice   m metal plates   n no wild POKeMON floor
  c.stairs / fall / ladder_up / ladder_down / exit / mouth / put / boulders / rubble ...
  blocks, notes = c.build()       th.save() after all maps of the theme are built
Every wall, rim and shore is worked out from the heights; notes lists tile pairs FRLG's own caves never use."""
import json, math, os, random, re, struct, sys
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw

ROCK = 10
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))
SOLID = 0x400


# =================================================================================================== tile sets
def _read(f): return open(f, newline='').read()
def _files(name):
    h = _read('src/data/tilesets/headers.h'); g = _read('src/data/tilesets/graphics.h') + _read('src/graphics.c'); m = _read('src/data/tilesets/metatiles.h')
    b = re.search(r'const struct Tileset gTileset_%s =\s*\{(.*?)\};' % name, h, re.S).group(1)
    k = lambda f: re.search(r'\.%s\s*=\s*(\w+)' % f, b).group(1)
    one = lambda sym, t: re.search(re.escape(sym) + r'\[\]\s*=\s*INC\w*\("([^"]+)"', t).group(1)
    pal = re.search(re.escape(k('palettes')) + r'\[\]\[16\]\s*=\s*\{\s*INC\w+\("([^"]+)/\d\d\.\w+"', g).group(1)
    return dict(tiles=one(k('tiles'), g), pal=pal, meta=one(k('metatiles'), m), attr=one(k('metatileAttributes'), m), sym={f: k(f) for f in ('tiles', 'palettes', 'metatiles', 'metatileAttributes', 'callback')})


def read_pal(p):
    w = open(p).read().split()
    return [tuple(map(int, w[3 + i * 3:6 + i * 3])) for i in range(16)]


class Pair:
    """A primary + secondary tile set, for drawing."""
    def __init__(self, prim, sec, frlg=True):
        self.n, self.np = (640, 7) if frlg else (512, 6)
        self.t, self.p, self.m, self.a = [], [], [], []
        for k in (prim, sec):
            f = _files(k)
            im = Image.open(f['tiles']); self.t.append(np.array(im) % 16)
            self.p.append([read_pal('%s/%02d.pal' % (f['pal'], i)) for i in range(16)])
            r = open(f['meta'], 'rb').read(); self.m.append([struct.unpack_from('<8H', r, i * 16) for i in range(len(r) // 16)])
            a = open(f['attr'], 'rb').read(); self.a.append(list(struct.unpack('<%dI' % (len(a) // 4), a)) if frlg else [])
        self.pals = self.p[0][:self.np] + self.p[1][self.np:13] + [[(0, 0, 0)] * 16] * 3

    def cell(self, e):
        """tile entry -> 8 x 8 colour numbers (flipped as asked)"""
        t = e & 0x3ff; k = 0
        if t >= self.n: k, t = 1, t - self.n
        a = self.t[k]; y, x = t // 16 * 8, t % 16 * 8
        c = a[y:y + 8, x:x + 8] if y + 8 <= a.shape[0] else np.zeros((8, 8), int)
        if e & 0x400: c = c[:, ::-1]
        if e & 0x800: c = c[::-1]
        return c

    def image(self, mid, layers=(0, 1)):
        k, i = (0, mid) if mid < self.n else (1, mid - self.n)
        o = Image.new('RGBA', (16, 16))
        if i >= len(self.m[k]): return o
        px = o.load()
        for l in layers:
            for q in range(4):
                e = self.m[k][i][l * 4 + q]; c = self.cell(e); p = self.pals[e >> 12]
                for y in range(8):
                    for x in range(8):
                        if c[y, x]: px[q % 2 * 8 + x, q // 2 * 8 + y] = (*p[c[y, x]], 255)
        return o


SRC = {}
def source(name):
    """'b:SilphCo' building primary (FRLG), 'g:MtEmber' outdoor primary (FRLG), 'e:Facility' Emerald outdoor, 'eb:Lab' Emerald building"""
    if name not in SRC:
        k, n = name.split(':')
        SRC[name] = Pair({'b': 'BuildingFrlg', 'g': 'General_Frlg', 'e': 'General', 'eb': 'Building'}[k], n, k in 'bg')
    return SRC[name]


def grab(src, rows, floors=(), layers=(0, 1), tint=None, crop=None):
    """Picture of a prop with the floor colours around it made see-through. floors = metatiles whose colours count as floor."""
    s = source(src)
    im = Image.new('RGBA', (16 * max(map(len, rows)), 16 * len(rows)))
    for y, r in enumerate(rows):
        for x, m in enumerate(r):
            if m is not None: im.paste(s.image(m, layers), (x * 16, y * 16))
    if crop: im = im.crop(crop)
    cols = {c for f in floors for _, c in s.image(f).getcolors(256) if sum(c[:3]) > 300 or c[1] > c[2] + 20}      # never the dark outlines
    px = im.load(); W, H = im.size
    todo = [(x, y) for x in range(W) for y in range(H) if x in (0, W - 1) or y in (0, H - 1)]; seen = set(todo)
    while todo:
        x, y = todo.pop()
        if px[x, y][3] and px[x, y] not in cols: continue
        px[x, y] = (0, 0, 0, 0)
        for i, j in N4:
            q = (x + i, y + j)
            if 0 <= q[0] < W and 0 <= q[1] < H and q not in seen: seen.add(q); todo.append(q)
    if tint:
        for y in range(H):
            for x in range(W):
                if px[x, y][3]: px[x, y] = (*tint(px[x, y][:3]), 255)
    return im


def grab_map(layout, x0, y0, x1, y1, floors=(), **kw):
    """the same, taken from where it stands on one of the game's maps"""
    import maptool
    l = maptool.layouts()['LAYOUT_' + layout]; b = maptool.read_blocks(l)
    p, s = l['primary_tileset'][9:], l['secondary_tileset'][9:]
    k = {'BuildingFrlg': 'b', 'General_Frlg': 'g', 'General': 'e', 'Building': 'eb'}[p]
    return grab(k + ':' + s, [[v & 0x3ff for v in r[x0:x1 + 1]] for r in b[y0:y1 + 1]], floors, **kw)


def snap(c): return tuple(min(248, int(v) // 8 * 8) for v in c)


class Theme:
    """name: new primary gTileset_<name>; sec: secondary it goes with (new recoloured copy <name>Rock if pals2 or shift is given).
    free: primary palettes the props may use; pals: {palette: {index: colour}} or {palette: function} for the primary; pals2 the same for the secondary."""
    KEEP = [*range(0x110, 0x114), *range(0x118, 0x11c), *range(0x120, 0x125), *range(0x127, 0x12d), *range(0x12f, 0x132), 0x137, *range(0x1a0, 0x1b5), *range(0x220, 0x227), 0x1cb, 0x1cd, 0x1ce, 0x1d5, 0x1d6, 0x276]

    def __init__(self, name, sec, free, pals=None, pals2=None, sec7=False):
        self.name, self.sec0, self.free = name, sec, list(free) + ([7] if sec7 else [])
        self.base = Pair('General_Frlg', sec)
        self.pals = [list(p) for p in self.base.pals]
        for d, rng in ((pals or {}, range(7)), (pals2 or {}, range(7, 13))):
            for p, ch in d.items():
                assert p in rng
                for i in range(1, 16):
                    if callable(ch): self.pals[p][i] = snap(ch(self.pals[p][i]))
                    elif i in ch: self.pals[p][i] = snap(ch[i])
        self.props, self.want, self.ids, self.made = {}, [], {}, {}
        self.nextid = [i for i in range(1, 640) if i not in self.KEEP]
        self.imgs = {}
        self.full = {}

    # ---- props
    def prop(self, name, src, rows, floors=(), **kw):
        self.props[name] = src if isinstance(src, Image.Image) else grab(src, rows, floors, **kw)
        return self.props[name]

    def tile(self, name, cx, cy, floor, layer=1, attr=0):
        """metatile number for cell (cx, cy) of a prop standing on the floor metatile `floor` (made when first asked for)"""
        im = self.props[name].crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))
        k = (im.tobytes(), floor, layer, attr)
        if k not in self.ids:
            self.ids[k] = i = self.nextid.pop(0); self.want.append((i, im, floor, layer, attr)); self.made[i] = self.want[-1]
        return self.ids[k]

    def picture(self, mid):
        if mid not in self.imgs:
            if mid in self.made:
                _, im, floor, _, _ = self.made[mid]
                o = Image.new('RGBA', (16, 16)) if floor is None else self.picture(floor).copy(); o.alpha_composite(im)
            else:
                keep, self.base.pals = self.base.pals, self.pals
                o = self.base.image(mid); self.base.pals = keep
            self.imgs[mid] = o
        return self.imgs[mid]

    def behaviour(self, mid):
        if mid in self.made: return self.made[mid][4] & 0x1ff
        a = self.base.a[0] if mid < 640 else self.base.a[1]
        return a[mid % 640 if mid < 640 else mid - 640] & 0x1ff

    # ---- write the tile set
    def save(self):
        """Packs all prop tiles used on the maps into tiles + palettes and registers the tile set."""
        used = {0} | set(range(416, 482)) | set(range(508, 512))           # animated by the game
        meta = [(0,) * 8] * 640; attr = [0] * 640
        for i in self.KEEP:
            meta[i] = self.base.m[0][i]; attr[i] = self.base.a[0][i]; used |= {e & 0x3ff for e in meta[i]}
        for m in self.base.m[1]: used |= {e & 0x3ff for e in m if e & 0x3ff < 640}
        tiles = self.base.t[0].copy()
        assert tiles.shape == (320, 128), tiles.shape
        # colours of every 8 x 8 bit
        cells = {}
        for k in self.want:
            im = k[1]
            for q in range(4):
                c = im.crop((q % 2 * 8, q // 2 * 8, q % 2 * 8 + 8, q // 2 * 8 + 8))
                cells[k[0], q] = [snap(p[:3]) if p[3] else None for p in c.getdata()]
        remap = {}
        while True:
            sets = {frozenset(remap.get(c, c) for c in v if c) for v in cells.values()} - {frozenset()}
            sets = [s for s in sets if not any(s < t for t in sets)]
            pals = self._pack(sets)
            if pals is not None: break
            use = defaultdict(int)                                       # too many colours: join the closest pair
            for v in cells.values():
                for c in v:
                    if c: use[remap.get(c, c)] += 1
            cs = sorted(use)
            a, b = min(((a, b) for i, a in enumerate(cs) for b in cs[i + 1:]), key=lambda t: self._far(*t) * (1 + min(use[t[0]], use[t[1]]) ** .3))
            if use[a] > use[b]: a, b = b, a
            remap = {k: (b if v == a else v) for k, v in remap.items()}; remap[a] = b
        self.colours = 'joined %d colours' % len(remap)
        free = [t for t in range(1, 640) if t not in used]; known = {}
        for p, cs in zip(self.free, pals): self.pals[p] = [(0, 0, 0)] + sorted(cs) + [(0, 0, 0)] * (15 - len(cs))
        def entry(v):
            v = [remap.get(c, c) if c else None for c in v]
            if not any(v): return 0
            s = {c for c in v if c}
            p = next(f for f, cs in zip(self.free, pals) if s <= cs)
            idx = np.array([self.pals[p].index(c, 1) if c else 0 for c in v]).reshape(8, 8)
            for fl in range(4):
                g = idx[:, ::-1] if fl & 1 else idx
                g = g[::-1] if fl & 2 else g
                if g.tobytes() in known: return known[g.tobytes()] | fl << 10 | p << 12
            t = free.pop(0); known[idx.tobytes()] = t
            tiles[t // 16 * 8:t // 16 * 8 + 8, t % 16 * 8:t % 16 * 8 + 8] = idx
            return t | p << 12
        for i, _, fl, layer, at in sorted(self.want, key=lambda k: (k[2] is not None, k[2] is not None and k[2] < 640 and k[2] in self.made, k[0])):
            mine = tuple(entry(cells[i, q]) for q in range(4))
            if fl is None: meta[i] = mine + (0,) * 4
            else:
                low = meta[fl] if fl < 640 else self.base.m[1][fl - 640]
                assert fl == 0x291 or not any(e & 0x3ff for e in low[4:]), 'floor %x has two layers' % fl
                meta[i] = tuple(low[:4]) + mine
            attr[i] = at if at >= 1 << 29 else at | layer << 29
        self.stats = '%s: %d metatiles, %d prop tiles (%d left), %s' % (self.name, len(self.want), len(known), len(free), self.colours)
        d = 'data/tilesets/primary/' + re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower()
        os.makedirs(d + '/palettes', exist_ok=True)
        im = Image.fromarray(tiles.astype(np.uint8)).convert('P'); im = Image.fromarray(tiles.astype(np.uint8), 'P') if im.mode != 'P' else im
        im.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); im.frombytes(tiles.astype(np.uint8).tobytes()); im.save(d + '/tiles.png', bits=4)
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in meta))
        open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<640I', *attr))
        d2 = 'data/tilesets/secondary/' + re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower() + '_rock'
        os.makedirs(d2 + '/palettes', exist_ok=True)
        for dd in (d, d2):
            for i in range(16):
                open('%s/palettes/%02d.pal' % (dd, i), 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in (self.pals[i] if i < 13 else [(0, 0, 0)] * 16)))
        gf, mf, hf, nf = 'src/data/tilesets/graphics.h', 'src/data/tilesets/metatiles.h', 'src/data/tilesets/headers.h', 'include/tilesets.h'
        g, m, h, inc = map(_read, (gf, mf, hf, nf)); n = self.name; s2 = _files(self.sec0)['sym']
        att = re.search(r'^const (u\d+) gMetatileAttributes_General_Frlg', m, re.M).group(1)
        if 'gTilesetTiles_%s[]' % n not in g: g += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (n, d)
        for sym, dd in ((n, d), (n + 'Rock', d2)):
            if 'gTilesetPalettes_%s[]' % sym not in g:
                g += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (sym, ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (dd, i) for i in range(16)))
        if 'gMetatiles_%s[]' % n not in m:
            m += '\nconst u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\nconst %s gMetatileAttributes_%s[] = INCBIN_%s("%s/metatile_attributes.bin");\n' % (n, d, att, n, att.upper(), d)
        for sym, second, t, p, mm, aa, cb in ((n, 'FALSE', 'gTilesetTiles_' + n, 'gTilesetPalettes_' + n, 'gMetatiles_' + n, 'gMetatileAttributes_' + n, 'InitTilesetAnim_General_Frlg'),
                                              (n + 'Rock', 'TRUE', s2['tiles'], 'gTilesetPalettes_%sRock' % n, s2['metatiles'], s2['metatileAttributes'], s2['callback'])):
            if 'gTileset_%s =' % sym not in h:
                h += '\nconst struct Tileset gTileset_%s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = %s,\n    .tiles = %s,\n    .palettes = %s,\n    .metatiles = %s,\n    .metatileAttributes = %s,\n    .callback = %s,\n};\n' % (sym, second, t, p, mm, aa, cb)
            if 'gTileset_%s;' % sym not in inc:
                a = 'extern const struct Tileset gTileset_General_Frlg;'; assert a in inc
                inc = inc.replace(a, a + '\nextern const struct Tileset gTileset_%s;' % sym)
        for f, t in ((gf, g), (mf, m), (hf, h), (nf, inc)):
            if _read(f) != t: open(f, 'w', newline='').write(t)
        print(self.stats)

    @staticmethod
    def _far(a, b): return 2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2

    def _pack(self, sets):
        best = None
        for t in range(12):
            r = random.Random(t); pals = [set() for _ in self.free]; ok = True
            for s in sorted(sets, key=lambda s: (-len(s) + (r.random() * 3 if t else 0), sorted(s))):
                if len(s) > 15: return None
                fit = [p for p in pals if len(p | s) <= 15]
                if not fit: ok = False; break
                min(fit, key=lambda p: (len(p | s) - len(p), -len(p))).update(s)
            if ok: return pals
        return None


# =================================================================================================== one floor
class Cave:
    def __init__(self, th, w, h, seed=1, ring=False, terraces=(3, 3, 3), base='f'):
        assert (w + 15) * (h + 14) <= 10240
        self.th, self.w, self.h, self.r = th, w, h, random.Random(seed)
        self.lev = np.zeros((h, w), int); self.g = np.full((h, w), base)
        self.extra = np.zeros((h, w), int)                  # push rock up (+) or keep it flat (-)
        self.fix, self.stair, self.falls, self.busy = {}, {}, {}, set()
        self.ring, self.terr, self.seed = ring, terraces, seed
        self.objects, self.warps, self.signs, self.log = [], [], [], []

    # ---- shapes
    def set(self, x, y, lev, g=None):
        if 1 <= x < self.w - 1 and 2 <= y < self.h - 1:
            if lev is not None: self.lev[y, x] = lev
            if g: self.g[y, x] = g
    def rect(self, x0, y0, x1, y1, lev=1, g='f'):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.set(x, y, lev, g)
    def blob(self, cx, cy, rx, ry, lev=1, g='f', rough=.14, seed=None, only=None):
        """rough ellipse; lev None keeps the level (ground only), only = ground letters it may paint over"""
        r = random.Random((self.seed, cx, cy, seed).__repr__()); a = [r.uniform(0, 6.3) for _ in range(3)]
        for y in range(self.h):
            for x in range(self.w):
                t = math.atan2(y - cy, x - cx); k = 1 + rough * (math.sin(2 * t + a[0]) + .8 * math.sin(3 * t + a[1]) + .6 * math.sin(5 * t + a[2]))
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= k * k and (only is None or (self.lev[y, x] and self.g[y, x] in only)): self.set(x, y, lev, g)
    def tunnel(self, pts, wd=3, lev=1, g='f', only=None):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0), 1)
            for i in range(n + 1):
                x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
                for b in range(wd):
                    for a in range(wd):
                        X, Y = x + a - wd // 2, y + b - wd // 2
                        if 0 <= X < self.w and 0 <= Y < self.h and (only is None or (self.lev[Y, X] and self.g[Y, X] in only)): self.set(X, Y, lev, g)
    def rock(self, x0, y0, x1, y1): self.rect(x0, y0, x1, y1, 0, 'f')

    def height(self, x, y):
        x, y = min(max(x, 0), self.w - 1), min(max(y, 0), self.h - 1)
        return self.H[y, x]

    def _H0(self): return np.where(self.lev == 0, ROCK, np.where(self.lev < 0, self.lev + 1, self.lev))
    def chasm(self, cx, cy, rx, ry, rough=.1):
        """bottomless pit (Mt. Ember tiles): three steps into the dark"""
        for k, d in ((-1, 0), (-2, 1.6), (-3, 3.4)):
            if rx > d + 1 and ry > d + 1: self.blob(cx, cy, rx - d, ry - d, k, 'f', rough, seed=5)

    # ---- heights
    def _open(self, m):
        """keep only cells that lie in a 2 x 2 block of the mask (the map edge counts as inside)"""
        p = np.pad(m, 1, constant_values=True, mode='constant')
        q = p[:-1, :-1] & p[1:, :-1] & p[:-1, 1:] & p[1:, 1:]
        o = np.zeros_like(p); o[:-1, :-1] |= q; o[1:, :-1] |= q; o[:-1, 1:] |= q; o[1:, 1:] |= q
        return o[1:-1, 1:-1]

    def _heights(self):
        h, w = self.h, self.w
        # 1. thin rock and thin shelves are worn away
        for _ in range(30):
            ch = 0
            for k in (ROCK, 3, 2, 1, 0, -1):
                H = self._H0(); M = H >= k; bad = M & ~self._open(M)
                P = np.pad(M, 1, constant_values=True)
                for y in range(h):                          # only two opposite corners open: no tile for that
                    for x in range(w):
                        if P[y + 1, x + 1] and all(P[y + 1 + j, x + 1 + i] for i, j in N4):
                            lo = [(i, j) for i, j in N8[4:] if not P[y + 1 + j, x + 1 + i]]
                            if len(lo) > 1: bad[y, x] = True
                for y, x in zip(*np.nonzero(bad)):
                    nb = [(self.lev[y + j, x + i], self.g[y + j, x + i]) for i, j in N8 if 0 <= x + i < w and 0 <= y + j < h and H[y + j, x + i] < k]
                    lv, g = max(nb, key=lambda t: sum(n == t for n in nb)) if nb else (1, 'f')
                    if lv: self.lev[y, x], self.g[y, x] = lv, g; ch += 1
            if not ch: break
        H = self._H0()
        # water: no one-cell notches and spits
        for _ in range(12):
            wet = np.isin(self.g, ['w', 's']) & (self.lev > 0); ch = 0
            for m, new in ((wet, None), (~wet, 'w')):
                bad = m & ~self._open(m)
                for y, x in zip(*np.nonzero(bad)):
                    if new is None: self.g[y, x] = 'f'; ch += 1
                    elif self.lev[y, x] > 0 and self.g[y, x] in 'fdhn': self.g[y, x] = next((self.g[y + j, x + i] for i, j in N4 if self.g[y + j, x + i] in 'ws'), 'w'); ch += 1
            if not ch: break
        # 2. rock rises in steps away from the rooms
        d = np.where(self.lev != 0, 0, 99)
        for _ in range(16):
            P = np.pad(d, 1, constant_values=99); d = np.minimum(d, np.min([P[1 + j:h + 1 + j, 1 + i:w + 1 + i] for i in (-1, 0, 1) for j in (-1, 0, 1)], axis=0) + 1)
        T = np.zeros((h, w), int); a, b, c = self.terr
        lim = 1 + a * np.clip(self._noise(9) * 1.8 - .45, 0, 1)
        for k in range(1, 5):
            M = (d > lim) & (T >= k - 1) & (self.extra != -1) | (self.extra >= k) & (self.lev == 0)
            for _ in range(5): M = self._open(M & ~self._pinch(M))
            M = self._big(M, 14)
            T[M & (H == ROCK)] = k
            lim = lim + 1 + (b if k == 1 else c) * np.clip(self._noise(9, k) * 1.8 - .3, 0, 1)
        self.H = np.where(H == ROCK, ROCK + T, H)

    def _big(self, M, n):
        """drops patches smaller than n cells and fills holes smaller than n"""
        for val in (True, False):
            M = M.copy(); seen = np.zeros_like(M)
            for y in range(self.h):
                for x in range(self.w):
                    if M[y, x] != val or seen[y, x]: continue
                    comp, todo = [(x, y)], [(x, y)]; seen[y, x] = True; edge = False
                    while todo:
                        a, b = todo.pop()
                        for i, j in N4:
                            p = (a + i, b + j)
                            if not (0 <= p[0] < self.w and 0 <= p[1] < self.h): edge = True
                            elif M[p[1], p[0]] == val and not seen[p[1], p[0]]: seen[p[1], p[0]] = True; comp.append(p); todo.append(p)
                    if len(comp) < n and not (edge and val is False) and (val or all(self.lev[b, a] == 0 for a, b in comp)):
                        for a, b in comp: M[b, a] = not val
        return M

    def _pinch(self, M):
        P = np.pad(M, 1, constant_values=True); o = np.zeros_like(M)
        for y in range(self.h):
            for x in range(self.w):
                if M[y, x] and all(P[y + 1 + j, x + 1 + i] for i, j in N4) and sum(not P[y + 1 + j, x + 1 + i] for i, j in N8[4:]) > 1: o[y, x] = True
        return o

    def _noise(self, step, salt=0):
        r = np.random.RandomState(self.seed * 31 + step * 7 + salt); g = r.rand(self.h // step + 3, self.w // step + 3)
        y, x = np.mgrid[0:self.h, 0:self.w] / step; y0, x0 = y.astype(int), x.astype(int); fy, fx = y - y0, x - x0
        return (g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy

    # ---- looks
    def at(self, x, y):
        """ground letter, '#' for rock, '|' for the solid rim of a raised floor"""
        if not (0 <= x < self.w and 0 <= y < self.h) or self.lev[y, x] == 0: return '#'
        if self.lev[y, x] < 0: return '_'
        if self.rim(x, y): return '|'
        return self.g[y, x]
    def low(self, x, y, i, j): return self.height(x + i, y + j) < self.H[y, x]
    def rim(self, x, y):
        """solid edge of a raised floor (its top edge can be walked on)"""
        if self.low(x, y, 0, 1) or self.low(x, y, -1, 0) or self.low(x, y, 1, 0): return True
        return not self.low(x, y, 0, -1) and (self.low(x, y, 1, 1) or self.low(x, y, -1, 1))
    def outside(self, x, y, i, j):
        X, Y = min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)
        if self.lev[Y, X] == 0: return '#'
        return self.g[Y, X]

    def _wall(self, x, y):
        """tile of a rock cell or of a raised floor's rim; None = flat"""
        lo = lambda i, j: self.low(x, y, i, j); o = lambda i, j: self.outside(x, y, i, j)
        u, d, l, r = lo(0, -1), lo(0, 1), lo(-1, 0), lo(1, 0)
        rk = lambda i, j: o(i, j) == '#'
        h0 = self.H[y, x]
        if h0 <= 1 and (h0 < 1 or any(self.height(x + i, y + j) < 1 for i, j in N8)):
            A = {1: (0x349, 0x348, 0x34a, 0x340, 0x342, 0x29b, 0x29c, None, 0x288, 0x28a), 0: (0x319, 0x318, 0x31a, 0x310, 0x312, 0x306, 0x307, 0x309, 0x308, 0x30a),
                 -1: (0x31c, 0x31b, 0x31d, 0x313, 0x315, 0x316, 0x317, 0x30c, 0x30b, 0x30d)}.get(h0)
            if not A: return 0x314
            if d: return A[1] if l else A[2] if r else A[0]
            if u: return A[8] if l else A[9] if r else A[7]
            if l: return A[3]
            if r: return A[4]
            if lo(1, 1): return A[5]
            if lo(-1, 1): return A[6]
            return {1: None, 0: 0x311, -1: 0x314}[h0]
        if d:
            if l: return 0x2c3 if rk(-1, 0) else 0x298
            if r: return 0x2c5 if rk(1, 0) else 0x29a
            return 0x2c4 if rk(0, 1) and self.r2(x, y) < .0 else 0x299
        if u and (l or r):
            c = o(-1 if l else 1, -1)
            if (c == 'w') + (o(0, -1) == 'w') + (o(-1 if l else 1, 0) == 'w') > 1: return 0x2fe if l else 0x2ff
            return (0x2a0 if l else 0x2a2) if c == '#' and o(0, -1) == '#' else (0x288 if l else 0x28a)
        if l: return 0x2c6 if rk(-1, 0) else 0x290
        if r: return 0x2c7 if rk(1, 0) else 0x292
        if u: return 0x289 if not self.lev[y, x] else None
        if lo(1, 1): return 0x29b
        if lo(-1, 1): return 0x29c
        if self.lev[y, x]: return None
        if lo(1, -1): return 0x2a3
        if lo(-1, -1): return 0x2a4
        return None

    def r2(self, x, y): return random.Random((x * 7919 + y * 104729 + self.seed)).random()

    def _elev(self, x, y): return 4 if self.lev[y, x] == 2 else 3

    def _shore(self, x, y):
        c = self.g[y, x]; wet = lambda i, j: (self.at(min(max(x + i, 0), self.w - 1), min(max(y + j, 0), self.h - 1)) in 'ws') or (x + i, y + j) in self.falls
        u, l, r = not wet(0, -1), not wet(-1, 0), not wet(1, 0)
        if c == 'w':
            t = (0x120 if l else 0x121 if r else 0x123) if u else ((0x12a if not wet(-1, -1) else 0x129) if l else (0x12c if not wet(1, -1) else 0x128) if r else 0x131 if not wet(-1, -1) else 0x130 if not wet(1, -1) else 0x12b)
        else:
            t = (0x1a3 if l else 0x1a4 if r else 0x1a6) if u else ((0x1ad if not wet(-1, -1) else 0x1ac) if l else (0x1af if not wet(1, -1) else 0x1ab) if r else 0x1b4 if not wet(-1, -1) else 0x1b3 if not wet(1, -1) else 0x1ae)
        return 0x1000 | t | (SOLID if self.dry_water else 0)
    dry_water = False                                         # lava: nobody surfs on it

    def _floor(self, x, y):
        c = self.g[y, x]; e = self._elev(x, y) << 12
        G = lambda i, j: self.at(x + i, y + j)
        if c in 'ws': return self._shore(x, y)
        if c == 'i': return e | 0x34b
        if c == 'm': return e | self.metal(x, y)
        if c == 'h': return e | (0x2df if self.low(x, y, 0, -1) or G(0, -1) in 'ws' else 0x291)
        line = self.low(x, y, 0, -1) or G(0, -1) in 'ws'
        raised = self.lev[y, x] > 1
        # frost fringe next to ice
        if not line:
            for (i, j), t in (((0, -1), 0x353), ((0, 1), 0x343), ((1, 0), 0x34a), ((-1, 0), 0x34c), ((1, 1), 0x360), ((-1, 1), 0x361), ((1, -1), 0x368), ((-1, -1), 0x369)):
                if G(i, j) == 'i': return e | t
        if c == 'd' and not line:
            n = lambda i, j: G(i, j) == 'd' and not (self.low(x + i, y + j, 0, -1) if 0 <= x + i < self.w and 0 <= y + j < self.h else False)
            U, D, l, r = not n(0, -1), not n(0, 1), not n(-1, 0), not n(1, 0)
            if (U and D) or (l and r): pass
            elif U: return e | (0x2f3 if l else 0x2f5 if r else 0x2f4)
            elif D: return e | (0x303 if l else 0x305 if r else 0x304)
            elif l or r: return e | (0x2fb if l else 0x2fd)
            else:
                for p, t in (((-1, -1), 0x2f8), ((1, -1), 0x2f9), ((-1, 1), 0x300), ((1, 1), 0x301)):
                    if not n(*p): return e | t
                return e | 0x2fc
        if raised or self.ring or line:
            W = lambda i, j: G(i, j) in '#|h' and (x + i, y + j) not in self.stair
            l, r, D = W(-1, 0), W(1, 0), W(0, 1)
            if raised or self.ring:
                if line: return e | (0x2d0 if l else 0x2d2 if r else 0x2d1)
                if G(0, -1) == 'h': return e | (0x2e3 if l else 0x2e5 if r else 0x2e4)
                if D: return e | (0x2e0 if l else 0x2e2 if r else 0x2e1)
                if l or r: return e | (0x2d8 if l else 0x2da)
                for p, t in (((-1, -1), 0x2d3), ((1, -1), 0x2d4), ((-1, 1), 0x2db), ((1, 1), 0x2dc)):
                    if W(*p) and (t > 0x2d4 or G(*p) == 'h' or self.low(x + p[0], y, 0, -1) or self.low(x, y - 1, p[0], 0)): return e | t
            elif line: return e | self.th_line
        return e | 0x281
    th_line = 0x2d1

    def metal(self, x, y):
        n = self.th.props['plate'].width // 16
        wet = y > 0 and self.at(x, y - 1) in 'ws' and 'plateN' in self.th.props
        return self.th.tile('plateN' if wet else 'plate', (x // 2 + y // 2) % n if n > 1 else 0, 0, None)

    # ---- things that change the picture
    def stairs(self, x0, x1, y):
        """steps through all wall rows from y downwards (y = first wall row below the upper floor)"""
        self._heights(); ok = lambda Y: all(self.at(x, Y) in '#|' and self.at(x, Y - 1) not in '#|_ws' for x in range(x0, x1 + 1))
        c = [Y for Y in range(3, self.h - 2) if ok(Y)]; assert c, 'no wall for stairs at %d' % x0
        y = min(c, key=lambda Y: abs(Y - y))
        self.steps = getattr(self, 'steps', []) + [(x0, x1, y)]
    def fall(self, x0, x1, y0, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.falls[x, y] = 0x1000 | (0x127 if y == y0 else 0x137 if y == y1 else 0x12f)
    def exit(self, x, y, dest, wid):
        """south exit at the bottom floor row nearest to y (three cells of floor over three of rock)"""
        self.rect(x - 1, y - 3, x + 1, y); self.lev[y + 1:y + 3, x - 2:x + 3] = 0
        self._heights(); ok = lambda Y: all(self.at(x + i, Y) not in '#|_ws' and self.at(x + i, Y + 1) == '#' for i in (-1, 0, 1))
        c = [Y for Y in range(3, self.h - 2) if ok(Y)]
        assert c, 'no room for an exit at x %d' % x
        y = min(c, key=lambda Y: abs(Y - y)); self.warp(x, y, dest, wid); self.exits = getattr(self, 'exits', []) + [(x, y)]
    def warp(self, x, y, dest, wid): self.warps.append(dict(x=x, y=y, elevation=0, dest_map=dest, dest_warp_id=str(wid))); self.busy.add((x, y))
    def ladder_down(self, x, y, dest, wid): self.warp(x, y, dest, wid); self.fix[x, y] = ('e', 0x285)
    def ladder_up(self, x, y, dest, wid, wall=True):
        """foot of the ladder at (x, y); it leans on the wall above, or on a boulder when wall is False"""
        self.warp(x, y, dest, wid); self.fix[x, y] = ('e', 0x297 if wall else 0x296); self.fix[x, y - 1] = SOLID | (0x28f if wall else 0x28e)
    def mouth(self, x, y, sealed=False):
        """dark doorway in a wall that is two rows tall; y = lower wall row"""
        for i in (-1, 0, 1):
            self.fix[x + i, y - 1] = SOLID | 0x28c + i; self.fix[x + i, y] = (0x3000 if i == 0 and not sealed else SOLID) | 0x294 + i
    def put(self, x, y, name, solid=True, layer=1, on=None, bot=None, attr=0, cells=None):
        """prop with its top-left cell at (x, y); see-through cells stay as they are. solid: True/False or number of solid rows from the bottom"""
        self.wait = getattr(self, 'wait', []) + [(x, y, name, solid, layer, on, attr, cells)]
        im = self.th.props[name]
        for j in range(im.height // 16):
            for i in range(im.width // 16):
                if im.crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)).getextrema()[3][1]: self.busy.add((x + i, y + j))
    def tileat(self, x, y, t, solid=True): self.fix[x, y] = (SOLID if solid else 0, t); self.busy.add((x, y))
    def plug(self, x, y, across=True, t=0x282):
        """close the passage through (x, y) with boulders on both sides; (x, y) itself stays open for the gate"""
        self._heights(); dx, dy = (1, 0) if across else (0, 1)
        for s in (-1, 1):
            X, Y = x + s * dx, y + s * dy; n = 0
            while self.at(X, Y) not in '#|_ws' and n < 9: self.fix[X, Y] = SOLID | (t if (X + Y) % 3 else 0x283); self.busy.add((X, Y)); X += s * dx; Y += s * dy; n += 1
        self.keep = getattr(self, 'keep', set()) | {(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    def ledge(self, x0, x1, y):
        """hop down southwards only; the row y must be floor between two walls"""
        for x in range(x0, x1 + 1): self.fix[x, y] = SOLID | 0x3000 | (0x2bc if x == x0 else 0x2bd if x == x1 else 0x2c1); self.busy.add((x, y))
    def boulders(self, *pts, tall=False):
        for x, y in pts:
            if tall: self.fix[x, y - 1] = SOLID | 0x29f; self.fix[x, y] = SOLID | 0x2a7; self.busy |= {(x, y), (x, y - 1)}
            else: self.fix[x, y] = SOLID | 0x282; self.busy.add((x, y))
    def rubble(self, *pts, t=0x283):
        for x, y in pts: self.fix[x, y] = SOLID | t; self.busy.add((x, y))
    def seep(self, x, y):
        """water running down a wall into a puddle: (x, y) = left of the two floor cells"""
        for i in (0, 1): self.fix[x + i, y - 1] = SOLID | 0x2ee + i; self.fix[x + i, y] = ('e', 0x2f6 + i); self.busy.add((x + i, y))

    def heap(self, n, seed=0, keep=(), tiles=(0x282, 0x283, 0x282, 0x283, 'T'), where=None, run=(1, 4), gap=2):
        """n clusters of boulders and rubble along the walls; never closes a passage (checked by walking)"""
        r = random.Random((self.seed, seed).__repr__()); keep = set(keep) | {(v['x'] + i, v['y'] + j) for v in self.warps for i in (-1, 0, 1) for j in (-1, 0, 1, 2)}
        self._heights(); self.keep = getattr(self, 'keep', set()) | keep
        cand = [(x, y) for y in range(2, self.h - 1) for x in range(1, self.w - 1) if self._free(x, y) and (where is None or where(x, y)) and
                any(self.at(x + i, y + j) in '#|' for i, j in N4)]
        r.shuffle(cand); made = []
        for x, y in cand:
            if len(made) >= n: break
            if any(abs(x - a) + abs(y - b) < gap for a, b in made): continue
            k = r.randint(*run); cl = [(x, y)]
            for _ in range(k * 6):
                if len(cl) >= k: break
                a, b = r.choice(cl); i, j = r.choice(N4); q = (a + i, b + j)
                if q not in cl and self._free(*q) and any(self.at(q[0] + s, q[1] + t) in '#|' for s, t in N8): cl.append(q)
            if any(len(self._walk(set(), q)) - len(self._walk(set(cl), q)) != len(set(cl) & self._walk(set(), q)) for q in self._seeds()): continue
            made.append((x, y))
            for a, b in cl:
                t = r.choice(tiles)
                if t == 'T': t = 0x283
                if (a, b + 1) in cl and r.random() < .7 and (a, b) not in self.fix: self.fix[a, b] = SOLID | 0x29f; self.fix[a, b + 1] = SOLID | 0x2a7
                elif (a, b) not in self.fix: self.fix[a, b] = SOLID | t
                self.busy.add((a, b))
        return self

    def _free(self, x, y): return (self.at(x, y) in 'fdn' and (x, y) not in self.busy and (x, y) not in self.fix and (x, y) not in self.keep and (x, y) not in self._people()
                                   and not self.low(x, y, 0, -1) and not any((x + i, y + j) in self._stepcells() for i, j in N4) and self.at(x, y - 1) not in 'ws')
    def _people(self): return {(o['x'], o['y']) for o in self.objects} | {(s['x'], s['y']) for s in self.signs}
    def _stepcells(self):
        if getattr(self, '_sc', None) is None or self._scn != len(getattr(self, 'steps', [])):
            self._sc = set(); self._scn = len(getattr(self, 'steps', []))
            for x0, x1, y in getattr(self, 'steps', []):
                while y < self.h and (self.at(x0, y) in '#|'):
                    self._sc |= {(x, y) for x in range(x0, x1 + 1)}; y += 1
                self._sc |= {(x, y) for x in range(x0, x1 + 1)}
        return self._sc
    def _seeds(self):
        self.warpset = {(v['x'], v['y']) for v in self.warps}
        return [q for v in self.warps for q in ((v['x'], v['y']), (v['x'], v['y'] + 1)) if self.at(*q) in 'fdnmih']
    def _walk(self, more, start):
        """cells reached on foot in the plan"""
        ok = lambda p: (self.at(*p) in 'fdnmih' and p not in more and not (p in self.busy and p not in self.warpset)) or p in sc
        self.warpset = {(v['x'], v['y']) for v in self.warps}; sc = self._stepcells(); st = {(o['x'], o['y']) for o in self.objects if o['script'].startswith('EventScript_')}
        seen = {start}; todo = [start]
        while todo:
            x, y = todo.pop()
            for i, j in N4:
                p = (x + i, y + j)
                if p not in seen and 0 <= p[0] < self.w and 0 <= p[1] < self.h and ok(p) and (self.lev[p[1], p[0]] == self.lev[y, x] or p in sc or (x, y) in sc): seen.add(p); todo.append(p)
        return seen

    def speckle(self, tiles, n, ok='f', seed=0, where=None):
        """single floor decorations on plain floor"""
        self.spk = getattr(self, 'spk', []) + [(tiles, n, ok, seed, where)]
    def top(self, tiles, n, seed=0): self.tops = getattr(self, 'tops', []) + [(tiles, n, seed)]

    # ---- put it all together
    def build(self):
        self._sc = None; self._heights(); w, h = self.w, self.h; self.warpset = {(v['x'], v['y']) for v in self.warps}
        b = np.zeros((h, w), int)
        for y in range(h):
            for x in range(w):
                t = self._wall(x, y)
                if t: b[y, x] = SOLID | t
                elif self.lev[y, x] == 0: b[y, x] = SOLID | 0x291
                else: b[y, x] = self._floor(x, y)
        for (x, y), v in self.falls.items(): b[y, x] = v | (SOLID if self.dry_water else 0)
        for x0, x1, y in getattr(self, 'steps', []):
            y0 = y
            assert self.at(x0, y) in '#|', 'stairs %s: %s is no wall' % ((x0, x1, y), (x0, y))
            while y < h and self.at(x0, y) in '#|':
                for x in range(x0, x1 + 1): b[y, x] = 0x284
                y += 1
            assert y - y0 <= 3 and (b[y, x0] & SOLID) == 0 and (b[y0 - 1, x0] & SOLID) == 0, 'stairs %s lead nowhere' % ((x0, x1, y0),)
        for x, y in getattr(self, 'exits', []):
            assert self.at(x, y) != '#' and self.at(x, y + 1) == '#', 'exit %s' % ((x, y),)
            b[y, x] = 0x3287
            for i in (-1, 0, 1): b[y + 1, x + i] = SOLID | 0x2c9 + i
        for (x, y), v in self.fix.items():
            if isinstance(v, tuple): b[y, x] = (self._elev(x, y) << 12 if v[0] == 'e' else v[0] | (0 if v[0] else self._elev(x, y) << 12)) | v[1]
            else: b[y, x] = v
        taken = set(self.busy) | self._people() | set(self.fix)
        for tiles, n, ok, seed, where in getattr(self, 'spk', []):
            r = random.Random((self.seed, seed, 's').__repr__()); c = [(x, y) for y in range(h) for x in range(w) if (b[y, x] & 0x3ff) in (0x281,) + ((0x2fc,) if 'd' in ok else ()) and (x, y) not in taken and (where is None or where(x, y))]
            r.shuffle(c)
            for x, y in c:
                if n <= 0: break
                t = r.choice(tiles)
                if isinstance(t[0] if isinstance(t, (list, tuple)) else None, (list, tuple)):
                    cells = [(x + i, y + j, v) for j, row in enumerate(t) for i, v in enumerate(row)]
                    if not all(0 <= X < w and 0 <= Y < h and (b[Y, X] & 0x3ff) == 0x281 and (X, Y) not in taken for X, Y, _ in cells): continue
                else: cells = [(x, y, t)]
                for X, Y, v in cells: b[Y, X] = b[Y, X] & 0xfc00 | v; taken.add((X, Y))
                n -= 1
        for tiles, n, seed in getattr(self, 'tops', []):
            r = random.Random((self.seed, seed, 't').__repr__()); c = [(x, y) for y in range(h) for x in range(w) if b[y, x] == SOLID | 0x291 and (x, y) not in taken]; r.shuffle(c); done = []
            for x, y in c:
                if len(done) >= n: break
                if any(abs(x - i) + abs(y - j) < 3 for i, j in done): continue
                t = r.choice(tiles)
                rows = t if isinstance(t, (list, tuple)) else [[t]]
                if all(y + j < h and x + i < w and b[y + j, x + i] == SOLID | 0x291 for j, row in enumerate(rows) for i in range(len(row))):
                    for j, row in enumerate(rows):
                        for i, v in enumerate(row): b[y + j, x + i] = SOLID | v
                    done.append((x, y))
        for x, y, name, solid, layer, on, attr, cells in getattr(self, 'wait', []):
            im = self.th.props[name]; W, Hh = im.width // 16, im.height // 16
            if name[:3] in ('gem', 'rub') and (self.at(x, y) not in 'fdnm' or (b[y, x] & SOLID) or b[y, x] == 0x284 or (x, y) in self.warpset or (x, y) in self._people()): self.log.append('no crystal at %d,%d' % (x, y)); continue
            for j in range(Hh):
                for i in range(W):
                    if cells and (i, j) not in cells: continue
                    X, Y = x + i, y + j
                    if not (0 <= X < w and 0 <= Y < h) or not im.crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)).getextrema()[3][1]: continue
                    full = im.crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)).getextrema()[3][0]
                    if 0x100 < (b[Y, X] & 0x3ff) < 0x280 and (b[Y, X] & 0x3ff) in self.th.KEEP: self.log.append('PROP %s ON WATER %d,%d' % (name, X, Y)); continue
                    old = b[Y, X]; fl = None if full else on if on is not None else self._under(old & 0x3ff)
                    hard = solid is True or (solid and j >= Hh - solid) if not callable(solid) else solid(i, j)
                    a = attr if attr and (not hard or attr == 0x80) else self.th.behaviour(old & 0x3ff) if not hard else 0
                    b[Y, X] = (old & 0xf000) | (SOLID if hard or (old & SOLID and not callable(solid) and solid is not False and not hard) else 0) | self.th.tile(name, i, j, fl, layer if hard or layer == 1 else 0, a)
        self.b = b
        return b, self.pairs(b)

    def _under(self, t):
        """a floor with one layer to stand props on"""
        if t in self.th.made and self.th.made[t][2] is not None: return self.th.made[t][2]
        if t < 640: return t
        m = self.th.base.m[1][t - 640]
        return t if not any(e & 0x3ff for e in m[4:]) or t == 0x291 else 0x281

    # ---- checks
    LEARN = {}
    def pairs(self, b):
        """neighbours FRLG's caves with the same tile numbers never have"""
        import maptool
        if not Cave.LEARN:
            V, Hh = set(), set()
            for k, l in maptool.layouts().items():
                if l.get('secondary_tileset', '')[9:] in ('SeafoamIslands', 'MtEmber', 'RockTunnel', 'NavelRock_Frlg', 'CeruleanCave', 'Cave_Frlg') and not re.search('TIDEMARK|GLOAM|HOLLOW|FROST|SNOWM|DRAKE|AEGIS|PYRO|MAGMAW|WHISP', k):
                    a = np.array(maptool.read_blocks(l)) & 0x3ff
                    V |= set(zip(a[:-1].ravel(), a[1:].ravel())); Hh |= set(zip(a[:, :-1].ravel(), a[:, 1:].ravel()))
            Cave.LEARN = dict(V=V, H=Hh)
        flat = lambda t: 0x281 if t in FLOORS else 0x291 if t in TOPS else 0x299 if t in FACES else 0x282 if t in STONES else t
        if 'v' not in Cave.LEARN:
            Cave.LEARN['v'] = {(flat(p), flat(q)) for p, q in Cave.LEARN['V']}; Cave.LEARN['h'] = {(flat(p), flat(q)) for p, q in Cave.LEARN['H']}
        a = b & 0x3ff; bad = []
        for y in range(self.h):
            for x in range(self.w):
                for (X, Y), s in (((x, y + 1), 'v'), ((x + 1, y), 'h')):
                    if X < self.w and Y < self.h:
                        p, q = flat(int(a[y, x])), flat(int(a[Y, X]))
                        if p in self.th.made or q in self.th.made: continue
                        if 0x282 in (p, q) or p == q or (p, q) in Cave.LEARN[s]: continue
                        bad.append((x, y, s, '%x/%x' % (int(a[y, x]), int(a[Y, X]))))
        return bad

    def walk(self, start, shut=(), surf=False, leaves=()):
        """tiles reached on the finished map, minding elevation (3 <-> 4 only over 0)"""
        b = self.b; people = {(o['x'], o['y']) for o in self.objects if not o['script'].startswith('EventScript_')} - set(leaves) | set(shut)
        e0 = b[start[1], start[0]] >> 12; seen = {(start, e0)}; todo = [(start, e0)]
        while todo:
            (x, y), e = todo.pop()
            for i, j in N4:
                p = (x + i, y + j)
                if not (0 <= p[0] < self.w and 0 <= p[1] < self.h) or p in people: continue
                v = b[p[1], p[0]]; f = v >> 12
                if v & 0xc00: continue
                if f == 1 and not surf: continue
                if not (f in (0, 15) or e in (0, 15) or f == e or (surf and 1 in (e, f) and 3 in (e, f)) or (surf and 1 in (e, f) and 4 in (e, f) and False)): continue
                s = (p, e if f == 15 else f)
                if s not in seen: seen.add(s); todo.append(s)
        return {p for p, _ in seen}

    def ice_puzzle(self, item, n, want, area, seed=0, only=None):
        """puts n boulders on the ice so that the item takes at least `want` slides and nobody gets stuck"""
        self._heights(); x0, y0, x1, y1 = area; ice0 = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if self.at(x, y) == 'i'}
        solid = {p for p, v in self.fix.items() if not isinstance(v, tuple) and v & SOLID} | self.busy | self._people()
        free = sorted(ice0 - {item} - {(item[0] + i, item[1] + j) for i, j in N4})
        for t in range(3000):
            r = random.Random((self.seed, seed, t).__repr__()); rk = set(r.sample(free, n)) | {item}
            hit = lambda p: p in rk or p in solid or self.at(*p) in '#|_ws'
            def go(p, d):
                while True:
                    q = (p[0] + d[0], p[1] + d[1])
                    if hit(q): return p
                    p = q
                    if p not in ice0: return p
            shore = {(x + i, y + j) for x, y in ice0 for i, j in N4 if (x + i, y + j) not in ice0 and not hit((x + i, y + j))}
            dist = {p: 0 for p in shore}; todo = sorted(shore); nxt = {}
            for p in todo:
                nxt[p] = {go(p, d) for d in N4}
                for q in sorted(nxt[p]):
                    if q in ice0 and q not in dist: dist[q] = dist[p] + 1; todo.append(q)
            near = [dist[q] for q in ((item[0] + i, item[1] + j) for i, j in N4) if q in dist]
            if not near or min(near) < want: continue
            out = {p for p in dist if p not in ice0}
            for _ in range(40): out |= {p for p in nxt if any(q in out or q not in ice0 for q in nxt[p])}
            if set(dist) <= out:
                for p in rk - {item}: self.fix[p] = SOLID | 0x33f; self.busy.add(p)
                return self
        raise AssertionError('no ice puzzle found')

    def slides(self, *goals):
        """ice puzzles: every goal can be stood next to after sliding, and no stop on the ice is a trap"""
        ice = lambda p: (int(self.b[p[1], p[0]]) & 0x3ff) == 0x34b and p not in ppl; ppl = self._people()
        hit = lambda p: bool(self.b[p[1], p[0]] & 0xc00) or p in ppl
        S = [p for p in self.walk((self.warps[0]['x'], self.warps[0]['y'])) if not ice(p)]
        def go(p, d):
            while True:
                q = (p[0] + d[0], p[1] + d[1])
                if hit(q): return p
                p = q
                if not ice(p): return p
        nxt, todo = {}, list(S); dist = {p: 0 for p in S}
        for p in todo:
            nxt[p] = {go(p, d) for d in N4}
            for q in nxt[p]:
                if q not in dist: dist[q] = dist[p] + 1; todo.append(q)
        out = {p for p in dist if not ice(p)}
        for _ in range(60): out |= {p for p in dist if nxt[p] & out}
        assert set(dist) <= out, 'trap on the ice %s' % (set(dist) - out)
        for g in goals:
            d = [dist[(g[0] + i, g[1] + j)] for i, j in N4 if (g[0] + i, g[1] + j) in dist]
            assert d, 'cannot slide to %s' % (g,)
            print('     ice: %s after %d slides' % (g, min(d)))

    def check(self, name, gates=(), alone=(), leaves=()):
        """gates: (what, place, cells that shut it, needs) - the place must be closed off while the gate is shut"""
        b = self.b; err = []
        soft = {(o['x'], o['y']) for o in self.objects if o['script'].startswith('EventScript_')}
        w0 = self.warps[0]; S = self.walk((w0['x'], w0['y']), leaves=leaves); near = lambda p, A: p in A or any((p[0] + i, p[1] + j) in A for i, j in N4)
        A = self.walk((w0['x'], w0['y']), soft, leaves=leaves); W = self.walk((w0['x'], w0['y']), surf=True, leaves=leaves)
        note = []
        for lst, what in ((self.objects, 'script'), (self.warps, 'dest_map'), (self.signs, None)):
            for o in lst:
                p = (o['x'], o['y']); lab = o.get(what) if what else o.get('script', o.get('item'))
                v = b[p[1], p[0]]
                if lst is self.objects and v & 0xc00: err.append('%s on a blocked tile %s' % (lab, p))
                if lst is self.objects and (v >> 12) not in (0, o['elevation']): err.append('%s elevation %d but floor %d %s' % (lab, o['elevation'], v >> 12, p))
                if lst is self.warps and self.th.behaviour(int(v & 0x3ff)) not in (0x60, 0x61, 0x65) and not (v & 0x3ff) in self.th.made: err.append('warp tile %x at %s' % (v & 0x3ff, p))
                if near(p, S):
                    if not near(p, A): note.append('%s %s: behind a rock/boulder' % (lab, p))
                elif near(p, W): note.append('%s %s: needs Surf' % (lab, p))
                elif p in alone: note.append('%s %s: reached from another floor' % (lab, p))
                else: note.append('NOT REACHED %s %s' % (lab, p)); err.append(note[-1])
        for what, p, shut in gates:
            if near(p, self.walk((w0['x'], w0['y']), shut)): err.append('gate %s does not close' % what)
        print('%-22s %dx%d %s' % (name, self.w, self.h, 'OK' if not err else 'PROBLEMS'))
        for e in err: print('    ', e)
        for e in note + self.log: print('     note:', e)
        return not err


FLOORS = {0x281, 0x287, 0x2d3, 0x2d4, 0x2d5, 0x2d6, 0x2d8, 0x2d9, 0x2da, 0x2db, 0x2dc, 0x2dd, 0x2de, 0x2e0, 0x2e1, 0x2e2, 0x2f3, 0x2f4, 0x2f5, 0x2f8, 0x2f9, 0x2fb, 0x2fc, 0x2fd, 0x300, 0x301, 0x303, 0x304, 0x305, 0x285, 0x286,
          0x320, 0x321, 0x322, 0x323, 0x343, 0x34a, 0x34c, 0x353, 0x360, 0x361, 0x368, 0x369, 0x34b, 0x2f6, 0x2f7, 0x346, 0x347, 0x34e, 0x34f, 0x358, 0x359, 0x35a, 0x296, 0x297, 0x2af, 0x2d0, 0x2d1, 0x2d2, 0x308, 0x309}
TOPS = {0x291, 0x2cf, 0x2d7, 0x328, 0x329, 0x32a, 0x32b, 0x2e8, 0x2e9, 0x2f0, 0x2f1, 0x2a3, 0x2a4, 0x2df}
FACES = {0x299, 0x2c4, 0x28f, 0x28b, 0x28d, 0x293, 0x295, 0x2ee, 0x2ef, 0x284, 0x28c, 0x294}
STONES = {0x282, 0x283, 0x29f, 0x2a7, 0x28e, 0x33f}


def draw(cave, scale=1, coords=False, marks=True):
    c = 16; im = Image.new('RGBA', (cave.w * c, cave.h * c)); b = cave.b
    for y in range(cave.h):
        for x in range(cave.w): im.paste(cave.th.picture(int(b[y, x]) & 0x3ff), (x * c, y * c))
    im = im.resize((im.width * scale, im.height * scale), 0); d = ImageDraw.Draw(im); c *= scale
    if coords:
        for x in range(0, cave.w, 5): d.line((x * c, 0, x * c, im.height), fill=(0, 0, 0, 255)); [d.text((x * c + 2, y * c), '%d,%d' % (x, y), fill=(255, 255, 0)) for y in range(0, cave.h, 5)]
        for y in range(0, cave.h, 5): d.line((0, y * c, im.width, y * c), fill=(0, 0, 0, 255))
    if marks:
        def dot(o, col): d.ellipse([o['x'] * c + c * .25, o['y'] * c + c * .25, o['x'] * c + c * .75, o['y'] * c + c * .75], fill=col, outline='black')
        for o in cave.objects: dot(o, 'yellow' if 'ITEM_BALL' in o['graphics_id'] else 'lime' if o['script'].startswith('EventScript_') else 'red')
        for o in cave.warps: dot(o, 'white')
        for o in cave.signs: dot(o, 'purple' if o['type'] == 'hidden_item' else 'cyan')
    return im


def disk(cave, scale=2, **kw):
    """the same picture, but from the files that go into the game"""
    p = Pair(cave.th.name, cave.th.name + 'Rock')
    class T: picture = staticmethod(lambda m, c={}: c[m] if m in c else c.setdefault(m, p.image(m)))
    keep, cave.th = cave.th, T
    im = draw(cave, scale, **kw); cave.th = keep
    return im
