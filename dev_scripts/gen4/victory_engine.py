"""Copy of cave engine B (cave4_b.py) for victory.py, plus: broken marble floors, still water beside lava, bridges, gates that a script opens,
and Hall: rooms drawn as one picture and cut into a tile set of their own.

Cave engine B: floor heights -> FRLG cave tiles, plus our own primary tile sets with machines, crates and cells for bases in caves.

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
        im = src if isinstance(src, Image.Image) else grab(src, rows, floors, **kw)
        a = np.array(im.convert('RGBA')); a[(a[..., 3] > 0) & (a[..., :3].sum(2) < 100)] = (40, 36, 52, 255)       # soft dark outlines, never pure black
        self.props[name] = Image.fromarray(a, 'RGBA')
        return self.props[name]

    def raw(self, im, floor, layer=1, attr=0):
        """metatile number for a 16 x 16 picture lying on the metatile `floor`"""
        k = (im.tobytes(), floor, layer, attr)
        if k not in self.ids:
            self.ids[k] = i = self.nextid.pop(0); self.want.append((i, im, floor, layer, attr)); self.made[i] = self.want[-1]
        return self.ids[k]

    def attr(self, mid):
        """behaviour + wild POKeMON bits, without the layer bits"""
        if mid in self.made: return self.made[mid][4] & 0x1fffffff
        a = self.base.a[0] if mid < 640 else self.base.a[1]
        return a[mid if mid < 640 else mid - 640] & 0x1fffffff

    # ---- soft edges: every patch, pool and ice sheet is drawn from which of a cell's four corners lie inside it
    bank = ((80, 72, 96), (104, 96, 128), (240, 240, 248), None, None)       # dark, middle, light, glow, bright glow
    step = ((240, 240, 248), (184, 192, 224), (96, 120, 168))                 # light, middle, dark
    foam = ((248, 248, 248), (184, 216, 248))
    bank_s = ((80, 72, 96), (104, 96, 128), (240, 240, 248), None, None)     # shore of still water ('s')
    cracks = .05                                                             # share of cracked marble slabs
    still = None                                                             # 16 x 16 picture of still water
    slab = ((56, 52, 64), (248, 244, 232))                                    # marble floor: shadow of a broken edge, lit edge
    shade = shade_m = (72, 80, 112)
    def edge(self, kind, bits, land=0x281):
        """overlay picture; bits = corners inside (top left, top right, bottom left, bottom right)"""
        k = ('edge', kind, bits, land)
        if k in self.imgs: return self.imgs[k]
        a, b, c, d = bits; v, u = np.mgrid[0:16, 0:16]; u = (u + .5) / 16; v = (v + .5) / 16
        w = 2 * math.pi
        f = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v + .022 * (np.sin(w * (u + v)) + .6 * np.sin(w * (2 * u - v)))
        gx = (b - a) * (1 - v) + (d - c) * v; gy = (c - a) * (1 - u) + (d - b) * u; g = np.maximum(np.hypot(gx, gy), .35) / 16
        e = (.30 - f) / g                                                        # pixels outside the edge (+) or inside (-)
        o = Image.new('RGBA', (16, 16)); px = o.load(); D, M, L, G1, G2 = self.bank_s if kind == 's' else self.bank
        full = {'w': None, 's': None, 'd': 0x2fc, 'h': 0x291, 'i': 0x34b}[kind]
        fl = self.picture(land).load(); pt = self.picture(full).load() if full else None
        tones = sorted({pt[x, y][:3] for x in range(16) for y in range(16)}, key=sum) if full else None
        for y in range(16):
            for x in range(16):
                q = e[y, x]; lit = gx[y, x] + gy[y, x]; col = None                      # lit > 0: this edge faces the light (top left)
                if kind in 'ws':
                    if q <= 0:
                        if G2 and q > -1: col = G2
                    elif gy[y, x] > .45: col = D if q < 1 else M if q < 3 else L if q < 4 else 0
                    elif q < 1: col = D
                    elif q < 2: col = L if lit < 0 else M
                    else: col = 0
                    if col == 0: col = G1 if G1 and (q < 3 or q < 5.2 and (x + y) % 2) else fl[x, y][:3]
                elif q <= 0:
                    col = pt[x, y][:3]
                    if kind == 'h' and lit < 0 and q > -1.3: col = self.base_shade
                    if kind == 'i' and q > -1.3: col = tones[-1]
                    if kind == 'd' and lit > 0 and q > -1: col = tones[0]
                elif kind == 'd' and q < 1.6 and (x + y) % 2: col = pt[x, y][:3]
                if col: px[x, y] = (*col, 255)
        self.imgs[k] = o
        return o

    def broken(self, im, bits):
        """marble floor picture that ends in a jagged break; bits = corners that still have marble"""
        k = ('broken', im.tobytes(), bits)
        if k in self.imgs: return self.imgs[k]
        a, b, c, d = bits; v, u = np.mgrid[0:16, 0:16]; u = (u + .5) / 16; v = (v + .5) / 16
        r = np.random.RandomState(sum(p << i for i, p in enumerate(bits)) * 7 + 3); n = np.repeat(np.repeat(r.rand(8, 8), 2, 0), 2, 1)
        n[0] = n[-1] = .5; n[:, 0] = n[:, -1] = .5
        f = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v + .34 * (n - .5)
        on = f > .30; o = Image.new('RGBA', (16, 16)); px = o.load(); ip = im.convert('RGBA').load()
        P = np.pad(on, 1, mode='edge')
        for y in range(16):
            for x in range(16):
                if on[y, x]: px[x, y] = (*(self.slab[1] if not P[y, x + 1] or not P[y + 1, x] else ip[x, y][:3]), 255)
                elif P[y, x + 1] or P[y + 1, x] or y > 1 and on[y - 2, x]: px[x, y] = (*self.slab[0], 255)
        self.imgs[k] = o
        return o

    def stair(self, left, right):
        """four broad steps; cheeks at the ends of the flight"""
        L, M, D = self.step; o = Image.new('RGBA', (16, 16)); px = o.load()
        for y in range(16):
            for x in range(16): px[x, y] = (*((L, M, M, D)[y % 4]), 255)
        for y in range(16):
            for on, xs in ((left, (0, 1)), (right, (14, 15))):
                if on: px[xs[0], y] = (*(L if xs[0] == 0 else D), 255); px[xs[1], y] = (*D, 255)
        return o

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
        cells, ready = {}, {}
        for k in self.want:
            im = k[1]
            for q in range(4):
                c = im.crop((q % 2 * 8, q // 2 * 8, q % 2 * 8 + 8, q // 2 * 8 + 8))
                v = [snap(p[:3]) if p[3] else None for p in c.getdata()]; cs = {c for c in v if c}
                h = next((p for p in range(13) if p not in self.free and cs and cs <= {snap(c) for c in self.pals[p][1:]}), None)
                if h is None: cells[k[0], q] = v
                else: ready[k[0], q] = (h, v)                              # has all its colours in a palette of the rock already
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
        tiles2 = np.zeros((192, 128), tiles.dtype); n2 = self.base.t[1].shape[0]; tiles2[:n2] = self.base.t[1]
        free = [t for t in range(1, 640) if t not in used] + list(range(640 + n2 * 2, 1024)); known = {}         # the rock set has some room left, too
        for p, cs in zip(self.free, pals): self.pals[p] = [(0, 0, 0)] + sorted(cs) + [(0, 0, 0)] * (15 - len(cs))
        def entry(v):
            v = [remap.get(c, c) if c else None for c in v]
            if not any(v): return 0
            s = {c for c in v if c}
            p = next(f for f, cs in zip(self.free, pals) if s <= cs)
            idx = np.array([self.pals[p].index(c, 1) if c else 0 for c in v]).reshape(8, 8)
            return store(idx, p)
        def store(idx, p):
            for fl in range(4):
                g = idx[:, ::-1] if fl & 1 else idx
                g = g[::-1] if fl & 2 else g
                if g.tobytes() in known: return known[g.tobytes()] | fl << 10 | p << 12
            t = free.pop(0); known[idx.tobytes()] = t
            A, k = (tiles, t) if t < 640 else (tiles2, t - 640)
            A[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8] = idx
            return t | p << 12
        def put(i, q):
            if (i, q) not in ready: return entry(cells[i, q])
            p, v = ready[i, q]; pal = [None] + [snap(c) for c in self.pals[p][1:]]
            return store(np.array([pal.index(c) if c else 0 for c in v]).reshape(8, 8), p)
        for i, _, fl, layer, at in sorted(self.want, key=lambda k: (k[2] is not None, k[2] is not None and k[2] < 640 and k[2] in self.made, k[0])):
            mine = tuple(put(i, q) for q in range(4))
            if fl is None: meta[i] = mine + (0,) * 4
            else:
                low = meta[fl] if fl < 640 else self.base.m[1][fl - 640]
                assert fl == 0x291 or not any(e & 0x3ff for e in low[4:]), 'floor %x has two layers' % fl
                meta[i] = tuple(low[4:] if any(e & 0x3ff for e in low[4:]) else low[:4]) + mine      # 0x291: the rock lies in the upper layer
            attr[i] = at if at >= 1 << 29 else at | layer << 29
        self.stats = '%s: %d metatiles, %d prop tiles (%d left), %s' % (self.name, len(self.want), len(known), len(free), self.colours)
        d = 'data/tilesets/primary/' + re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower()
        os.makedirs(d + '/palettes', exist_ok=True)
        def png(a, path):
            im = Image.new('P', (128, a.shape[0])); im.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); im.frombytes(a.astype(np.uint8).tobytes()); im.save(path, bits=4)
        png(tiles, d + '/tiles.png')
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in meta))
        open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<640I', *attr))
        d2 = 'data/tilesets/secondary/' + re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower() + '_rock'
        os.makedirs(d2 + '/palettes', exist_ok=True)
        png(tiles2, d2 + '/tiles.png')
        for dd in (d, d2):
            for i in range(16):
                open('%s/palettes/%02d.pal' % (dd, i), 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in (self.pals[i] if i < 13 else [(0, 0, 0)] * 16)))
        gf, mf, hf, nf = 'src/data/tilesets/graphics.h', 'src/data/tilesets/metatiles.h', 'src/data/tilesets/headers.h', 'include/tilesets.h'
        g, m, h, inc = map(_read, (gf, mf, hf, nf)); n = self.name; s2 = _files(self.sec0)['sym']
        att = re.search(r'^const (u\d+) gMetatileAttributes_General_Frlg', m, re.M).group(1)
        for sym, dd in ((n, d), (n + 'Rock', d2)):
            if 'gTilesetTiles_%s[]' % sym not in g: g += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (sym, dd)
        for sym, dd in ((n, d), (n + 'Rock', d2)):
            if 'gTilesetPalettes_%s[]' % sym not in g:
                g += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (sym, ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (dd, i) for i in range(16)))
        if 'gMetatiles_%s[]' % n not in m:
            m += '\nconst u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\nconst %s gMetatileAttributes_%s[] = INCBIN_%s("%s/metatile_attributes.bin");\n' % (n, d, att, n, att.upper(), d)
        for sym, second, t, p, mm, aa, cb in ((n, 'FALSE', 'gTilesetTiles_' + n, 'gTilesetPalettes_' + n, 'gMetatiles_' + n, 'gMetatileAttributes_' + n, 'InitTilesetAnim_General_Frlg'),
                                              (n + 'Rock', 'TRUE', 'gTilesetTiles_%sRock' % n, 'gTilesetPalettes_%sRock' % n, s2['metatiles'], s2['metatileAttributes'], s2['callback'])):
            h = re.sub(r'\nconst struct Tileset gTileset_%s =\n\{.*?\n\};\n' % sym, '', h, flags=re.S)
            if True:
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
        # patches keep one cell away from walls, water and other patches and are never thin
        for _ in range(8):
            ch = 0
            for k in 'dhi':
                m = (self.g == k) & (self.lev > 0)
                for y, x in zip(*np.nonzero(m)):
                    if any(H[y + j, x + i] != H[y, x] or self.g[y + j, x + i] not in k + 'fn' for i, j in N8 if 0 <= x + i < w and 0 <= y + j < h): self.g[y, x] = 'f'; ch += 1
                m = (self.g == k) & (self.lev > 0); q = np.pad(m, 1); z = q[:-1, :-1] & q[1:, :-1] & q[:-1, 1:] & q[1:, 1:]
                o = np.zeros_like(q); o[:-1, :-1] |= z; o[1:, :-1] |= z; o[:-1, 1:] |= z; o[1:, 1:] |= z
                bad = m & ~o[1:-1, 1:-1]; self.g[bad] = 'f'; ch += int(bad.sum())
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
            pass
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

    def _bits(self, x, y, into):
        """which corners of the cell have all four cells round them inside"""
        t = [[into(x + i, y + j) for i in (-1, 0, 1)] for j in (-1, 0, 1)]
        return tuple(int(t[j][i] and t[j][i + 1] and t[j + 1][i] and t[j + 1][i + 1]) for j in (0, 1) for i in (0, 1))
    def _shore(self, x, y):
        wet = lambda X, Y: self.at(min(max(X, 0), self.w - 1), min(max(Y, 0), self.h - 1)) in 'ws' or (X, Y) in self.falls
        bits = self._bits(x, y, wet); land = 0x281
        if self.g[y, x] == 's':
            if all(bits): return 0x1000 | self.th.raw(self.th.still, None, 1, 0x02000410)
            im = self.th.still.copy(); im.alpha_composite(self.th.edge('s', bits)); return 0x1000 | self.th.raw(im, None, 1, 0x02000410)
        near = [(x + i, y + j) for i, j in N8 if self.at(x + i, y + j) == 'm']
        if near: land = self.metal(x, y)
        t = 0x12b if all(bits) else self.th.raw(self.th.edge('w', bits, land), 0x12b, 1, self.th.attr(0x12b))
        return 0x1000 | t | (SOLID if self.dry_water and self.g[y, x] == 'w' else 0)
    dry_water = False                                         # lava: nobody surfs on it

    def _floor(self, x, y):
        c = self.g[y, x]; e = self._elev(x, y) << 12
        G = lambda i, j: self.at(x + i, y + j)
        if c in 'ws': return self._shore(x, y)
        if c == 'm': return e | self.metal(x, y)
        if c in 'dhi':
            bits = self._bits(x, y, lambda X, Y: self.at(X, Y) == c)
            full = {'d': 0x2fc, 'h': 0x291, 'i': 0x34b}[c]
            return e | (full if all(bits) else self.th.raw(self.th.edge(c, bits), 0x281, 1, self.th.attr(full)))
        line = self.low(x, y, 0, -1)
        raised = self.lev[y, x] > 1
        if raised or self.ring or line:
            W = lambda i, j: G(i, j) in '#|' and (x + i, y + j) not in self.stair
            l, r, D = W(-1, 0), W(1, 0), W(0, 1)
            if raised or self.ring:
                if line: return e | (0x2d0 if l else 0x2d2 if r else 0x2d1)
                if D: return e | (0x2e0 if l else 0x2e2 if r else 0x2e1)
                if l or r: return e | (0x2d8 if l else 0x2da)
                for p, t in (((-1, -1), 0x2d3), ((1, -1), 0x2d4), ((-1, 1), 0x2db), ((1, 1), 0x2dc)):
                    if W(*p) and (t > 0x2d4 or G(*p) == 'h' or self.low(x + p[0], y, 0, -1) or self.low(x, y - 1, p[0], 0)): return e | t
            elif line: return e | self.th_line
        return e | 0x281
    th_line = 0x2d1

    def pave(self, x, y):
        """which picture of the marble floor lies here: (prop, cell x, cell y)"""
        k = self.r2(x * 3 + 1, y * 5 + 2)
        return 'plate', (2 if k < self.th.cracks / 2 else 3) if k < self.th.cracks else (x + y) % 2, 0
    def metal(self, x, y):
        name, i, j = self.pave(x, y)
        bits = self._bits(x, y, lambda X, Y: self.at(X, Y) in 'm|#' or (X, Y) in self._stepcells())
        if all(bits): return self.th.tile(name, i, j, None)
        if name == 'plate': i = (x + y) % 2                                      # no cracks at the broken edge: saves tiles
        return self.th.raw(self.th.broken(self.th.props[name].crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)), bits), 0x281, 1, 0)

    # ---- things that change the picture
    def stairs(self, x0, x1, y):
        """steps through all wall rows from y downwards (y = first wall row below the upper floor)"""
        self._heights(); ok = lambda Y: all(self.at(x, Y) in '#|' and self.at(x, Y - 1) not in '#|_ws' for x in range(x0, x1 + 1))
        c = [Y for Y in range(3, self.h - 2) if ok(Y)]; assert c, 'no wall for stairs at %d' % x0
        y = min(c, key=lambda Y: abs(Y - y))
        self.steps = getattr(self, 'steps', []) + [(x0, x1, y)]
    def fall(self, x0, x1, y0, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self.falls[x, y] = 0x1000 | (0x127 if y == y0 else 0x12f); self.foam = getattr(self, 'foam', set()) | {(x0, x1, y1)}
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
    def bridge(self, x, y, name):
        """planks over a pit, water or lava: every opaque cell can be walked on"""
        im = self.th.props[name]; self.planks = getattr(self, 'planks', set())
        full = lambda i, j: (np.array(im.crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)))[..., 3] > 0).mean() > .8
        self.put(x, y, name, solid=lambda i, j: not full(i, j))
        for j in range(im.height // 16):
            for i in range(im.width // 16):
                if full(i, j): self.planks.add((x + i, y + j))
    def tileat(self, x, y, t, solid=True): self.fix[x, y] = (SOLID if solid else 0, t); self.busy.add((x, y))
    def plug(self, x, y, across=True, t=0x282):
        """close the passage through (x, y) with boulders on both sides; (x, y) itself stays open for the gate"""
        self._heights(); dx, dy = (1, 0) if across else (0, 1)
        for s in (-1, 1):
            X, Y = x + s * dx, y + s * dy; n = 0
            while self.at(X, Y) not in '#|_ws' and n < 9: self.fix[X, Y] = SOLID | (0x282, 0x283)[(n + (s > 0)) % 2]; self.busy.add((X, Y)); X += s * dx; Y += s * dy; n += 1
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
            k = r.randint(*run); cl = [(x, y)]; last = None
            for _ in range(k * 6):
                if len(cl) >= k: break
                a, b = r.choice(cl); i, j = r.choice(N4); q = (a + i, b + j)
                if q not in cl and self._free(*q) and not (len(cl) > 1 and (all(p[1] == q[1] for p in cl[-2:]) or all(p[0] == q[0] for p in cl[-2:]))) and any(self.at(q[0] + s, q[1] + t) in '#|' for s, t in N8): cl.append(q)
            if any(len(self._walk(set(), q)) - len(self._walk(set(cl), q)) != len(set(cl) & self._walk(set(), q)) for q in self._seeds()): continue
            made.append((x, y))
            for a, b in cl:
                t = r.choice(tiles)
                if t == 'T': t = 0x283
                near = [self.fix.get((a + i, b + j)) for i, j in N4]
                if SOLID | t in near: t = 0x282 + 0x283 - t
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
        return self._sc | getattr(self, 'planks', set())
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
                for x in range(x0, x1 + 1): b[y, x] = self.th.raw(self.th.stair(x == x0, x == x1), None, 1, self.th.attr(0x284))
                y += 1
            assert y - y0 <= 3 and (b[y, x0] & SOLID) == 0 and (b[y0 - 1, x0] & SOLID) == 0, 'stairs %s lead nowhere' % ((x0, x1, y0),)
        for x, y in getattr(self, 'exits', []):
            assert self.at(x, y) != '#' and self.at(x, y + 1) == '#', 'exit %s' % ((x, y),)
            b[y, x] = 0x3287
            for i in (-1, 0, 1): b[y + 1, x + i] = SOLID | 0x2c9 + i
        for (x, y), v in self.fix.items():
            t0 = v[1] if isinstance(v, tuple) else v & 0x3ff
            if self.at(x, y) == 'm' and t0 in (0x285, 0x28e, 0x296, 0x2c0, 0x282, 0x283, 0x29f, 0x2a7):       # ladders, plates and boulders on marble
                f0, t1 = self.th.picture(0x281).load(), self.th.picture(t0).copy(); q = t1.load()
                for j in range(16):
                    for i in range(16):
                        if q[i, j] == f0[i, j] or t0 == 0x285 and math.hypot(i - 7.5, j - 7.5) > 7.2: q[i, j] = (0, 0, 0, 0)
                o = self.th.picture(self.metal(x, y)).copy(); o.alpha_composite(t1); hard = SOLID if not isinstance(v, tuple) else 0
                b[y, x] = hard | self._elev(x, y) << 12 | self.th.raw(o, None, 1, 0 if hard else self.th.attr(t0)); continue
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
        canvas = Image.new('RGBA', (w * 16, h * 16)); mask = np.zeros((h * 16, w * 16), bool); info = {}
        for x0, x1, y1 in sorted(getattr(self, 'foam', set())):                      # rock beside the fall, foam at its foot
            D, M, L = self.th.bank[:3]; F1, F2 = self.th.foam
            y = y1
            while (x0, y) in self.falls:
                for v in range(16):
                    for X, cs in ((x0 * 16, (D, M)), (x1 * 16 + 14, (M, D))):
                        for i in (0, 1): canvas.putpixel((X + i, y * 16 + v), (*cs[i], 255))
                for x in range(x0, x1 + 1): info[x, y] = (False, 0)
                y -= 1
            for px in range(x0 * 16, x1 * 16 + 16):
                a = abs(math.sin(math.pi * (px - x0 * 16 + .5) / 8)); top = y1 * 16 + 11 - int(3 * a); bot = y1 * 16 + 17 + int(4 * a)
                for py in range(top, bot + 1): canvas.putpixel((px, py), (*(F2 if py <= top + 1 or py >= bot - 1 or (px * 5 + py * 3) % 11 == 0 else F1), 255))
            for x in range(x0, x1 + 1): info[x, y1 + 1] = (False, 0)
        for x, y, name, solid, layer, on, attr, cells in getattr(self, 'wait', []):
            im = self.th.props[name]; W, Hh = im.width // 16, im.height // 16
            if name[:3] in ('gem', 'rub') and (self.at(x, y) not in 'fdnm' or (b[y, x] & SOLID) or (x, y) in self._stepcells() or (x, y) in self.warpset or (x, y) in self._people()): self.log.append('no crystal at %d,%d' % (x, y)); continue
            flat = re.match('bridge|gate|mark|carpet|stripe|sun|glow|pw|wall|up$|down$|door|beam', name)
            for j in range(Hh):
                for i in range(W):
                    if cells and (i, j) not in cells: continue
                    X, Y = x + i, y + j
                    if not (0 <= X < w and 0 <= Y < h): continue
                    c = im.crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)); al = np.array(c)[..., 3] > 0
                    if not al.any(): continue
                    if self.at(X, Y) in 'ws' and (X, Y) not in getattr(self, 'planks', ()): self.log.append('PROP %s ON WATER %d,%d' % (name, X, Y)); continue
                    canvas.alpha_composite(c, (X * 16, Y * 16))
                    if not flat: mask[Y * 16:Y * 16 + 16, X * 16:X * 16 + 16] |= al
                    if not flat and self.at(X, Y) == '#' and j == Hh - 1: self.log.append('PROP %s IN ROCK %d,%d' % (name, X, Y))
                    hard = solid is True or (solid and j >= Hh - solid) if not callable(solid) else solid(i, j)
                    if not hard and not callable(solid) and solid is not False and b[Y, X] & SOLID: hard = True
                    ph, pa = info.get((X, Y), (False, 0))
                    info[X, Y] = (hard or (ph and not callable(solid)), attr if attr and (not hard or attr == 0x80) else pa)
        # a soft contact shadow below and to the right of everything that stands on the floor
        sh = np.zeros_like(mask)
        for i, j in ((1, 1), (2, 1), (1, 2), (2, 2)): sh[j:, i:] |= mask[:-j, :-i]
        sh &= ~(np.array(canvas)[..., 3] > 0); sc = {k: (*getattr(self.th, 'shade_m' if k else 'shade'), 255) for k in (0, 1)}
        for Y in range(h):
            for X in range(w):
                part = sh[Y * 16:Y * 16 + 16, X * 16:X * 16 + 16]
                if part.any() and self.at(X, Y) in 'fdnmhi' and ((X, Y) in info or not b[Y, X] & SOLID) and (X, Y) not in self._stepcells():
                    for v, u in zip(*np.nonzero(part)): canvas.putpixel((X * 16 + int(u), Y * 16 + int(v)), sc[int(self.at(X, Y) == 'm')])
                    info.setdefault((X, Y), None)
        self.was = {}
        for (X, Y), k in sorted(info.items()):
            old = int(b[Y, X]); t = old & 0x3ff; c = canvas.crop((X * 16, Y * 16, X * 16 + 16, Y * 16 + 16)); m = self.th.made.get(t)
            fl = self._under(t)
            if m and m[2] is not None: o = m[1].copy(); o.alpha_composite(c); c = o
            elif t >= 640 and fl != t and self.at(X, Y) in 'fdnh':                    # keep the snow or line at the edge of the floor
                o = self.th.picture(t).copy(); o.alpha_composite(c); f0 = self.th.picture(fl); q, r, z = o.load(), f0.load(), c.load()
                for v in range(16):
                    for u in range(16):
                        if not z[u, v][3] and q[u, v] == r[u, v]: q[u, v] = (0, 0, 0, 0)
                c = o
            elif self.at(X, Y) in '#|_' and fl != t: o = self.th.picture(t).copy(); o.alpha_composite(c); c, fl = o, None      # a prop in front of a cliff
            if c.getextrema()[3][0]: fl = None
            hard, at = k if k else (bool(old & SOLID), 0)
            self.was[X, Y] = old & 0xf000 | t
            if (X, Y) in getattr(self, 'planks', ()):
                if self._under(t) != t: o = self.th.picture(t).copy(); o.alpha_composite(c); c, fl = o, None
                b[Y, X] = 0x3000 | self.th.raw(c, fl, 1, 0); continue
            if k and not hard and at == 0 and (X, Y) in self.falls: hard = bool(old & SOLID)
            if self.at(X, Y) in 'ws': hard = bool(old & SOLID)
            b[Y, X] = (old & 0xf000) | (SOLID if hard else 0) | self.th.raw(c, fl, 1, at or (0 if hard and self.at(X, Y) not in 'ws' and (X, Y) not in self.falls else self.th.attr(t)))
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
        inner = {p for p in ice0 if all(self._bits(*p, lambda X, Y: self.at(X, Y) == 'i'))}; assert item in inner, 'item too near the shore'
        free = sorted(inner - {item} - {(item[0] + i, item[1] + j) for i, j in N4})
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
        ice = lambda p: self.th.behaviour(int(self.b[p[1], p[0]]) & 0x3ff) == 0x20 and p not in ppl; ppl = self._people()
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


def register(sym, d, second, attr_type=None):
    """headers for a tile set of our own in folder d (tiles.png, palettes, metatiles.bin, metatile_attributes.bin)"""
    gf, mf, hf, nf = 'src/data/tilesets/graphics.h', 'src/data/tilesets/metatiles.h', 'src/data/tilesets/headers.h', 'include/tilesets.h'
    g, m, h, inc = map(_read, (gf, mf, hf, nf)); att = re.search(r'^const (u\d+) gMetatileAttributes_General_Frlg', m, re.M).group(1)
    if 'gTilesetTiles_%s[]' % sym not in g:
        g += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (sym, d)
        g += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (sym, ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16)))
    if 'gMetatiles_%s[]' % sym not in m:
        m += '\nconst u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\nconst %s gMetatileAttributes_%s[] = INCBIN_%s("%s/metatile_attributes.bin");\n' % (sym, d, att, sym, att.upper(), d)
    if 'gTileset_%s =' % sym not in h:
        h += '\nconst struct Tileset gTileset_%s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = %s,\n    .tiles = gTilesetTiles_%s,\n    .palettes = gTilesetPalettes_%s,\n    .metatiles = gMetatiles_%s,\n    .metatileAttributes = gMetatileAttributes_%s,\n    .callback = NULL,\n};\n' % (sym, second, sym, sym, sym, sym)
    if 'gTileset_%s;' % sym not in inc:
        a = 'extern const struct Tileset gTileset_General_Frlg;'; assert a in inc; inc = inc.replace(a, a + '\nextern const struct Tileset gTileset_%s;' % sym)
    for f, t in ((gf, g), (mf, m), (hf, h), (nf, inc)):
        if _read(f) != t: open(f, 'w', newline='').write(t)


class Hall:
    """A room drawn as one picture and cut into a tile set of its own (primary; the secondary holds palettes 7 to 12 and whatever does not fit).
    base: the floor and walls; top: things on it; over: parts drawn in front of the player. solid[y, x], attr[y, x] (behaviour).
    alt(label, x0, y0, x1, y1) gives a copy of that part to repaint: tiles a script can swap in."""
    def __init__(self, name, w, h, back=(0, 0, 0)):
        self.name, self.w, self.h = name, w, h
        self.base = Image.new('RGBA', (w * 16, h * 16), (*back, 255)); self.top = Image.new('RGBA', self.base.size); self.over = Image.new('RGBA', self.base.size)
        self.solid = np.ones((h, w), int); self.attr = np.zeros((h, w), int); self.alts = {}; self.objects, self.warps, self.signs = [], [], []; self.clip = ((w - 1) * 16, h * 16); self.fixed = {}      # fixed: metatile number -> (x, y) or Hall of one cell: tiles the game code asks for by number

    def open(self, x0, y0, x1, y1): self.solid[y0:y1 + 1, x0:x1 + 1] = 0
    def floor(self, im, x, y): self.base.alpha_composite(im.convert('RGBA'), (x * 16, y * 16))
    def put(self, im, x, y, solid=1, over=0, shade=None, dx=0, dy=0):
        """prop with its top-left cell at (x, y). solid = rows (from the bottom) that block; over = rows (from the top) in front of the player; shade = colour of its shadow on the floor"""
        W, H = -(-im.width // 16), -(-im.height // 16); X, Y = x * 16 + dx, y * 16 + dy
        if shade: self.shadow(im, X, Y, shade)
        for j in range(H):
            part = im.crop((0, j * 16, im.width, min(im.height, j * 16 + 16)))
            (self.over if j < over else self.top).alpha_composite(part, (X, Y + j * 16))
        for j in range(H - solid, H):
            for i in range(W):
                if y + j < self.h and x + i < self.w and np.array(im.crop((i * 16, j * 16, i * 16 + 16, j * 16 + 16)))[..., 3].any(): self.solid[y + j, x + i] = 1
    def shadow(self, im, X, Y, k=.72, dx=3, dy=2):
        """darkens the floor to the right of and below a prop"""
        a = np.array(im)[..., 3] > 0; h, w = a.shape; b = np.array(self.base)
        for y in range(max(0, h - 14), h):
            for x in range(w):
                if a[y, x]:
                    for j in range(dy + 1):
                        for i in range(dx + 1):
                            u, v = X + x + i, Y + y + j
                            if u < min(b.shape[1], self.clip[0]) and v < min(b.shape[0], self.clip[1]) and not (0 <= x + i < w and y + j < h and a[y + j, x + i]): b[v, u, 3] = 254
        m = b[..., 3] == 254; b[m, :3] = (b[m, :3] * k).astype(np.uint8); b[..., 3] = 255; self.base = Image.fromarray(b, 'RGBA')
    def alt(self, label, x0, y0, x1, y1):
        c = (x0 * 16, y0 * 16, x1 * 16 + 16, y1 * 16 + 16); a = Hall('', x1 - x0 + 1, y1 - y0 + 1)
        a.base, a.top, a.over = self.base.crop(c), self.top.crop(c), self.over.crop(c); a.solid, a.attr = self.solid[y0:y1 + 1, x0:x1 + 1].copy(), self.attr[y0:y1 + 1, x0:x1 + 1].copy(); a.at = (x0, y0)
        self.alts[label] = a; return a
    def picture(self):
        o = self.base.copy(); o.alpha_composite(self.top); o.alpha_composite(self.over); return o

    def _cells(self, r):
        """per cell: (bottom colours, top colours, in front of the player?)"""
        T = r.top.copy(); T.alpha_composite(r.over); ov = np.array(r.over)[..., 3] > 0
        q = lambda im: (np.array(im.convert('RGBA')).astype(int) // 8 * 8)
        B, T = q(r.base), q(T)
        for y in range(r.h):
            for x in range(r.w):
                s = np.s_[y * 16:y * 16 + 16, x * 16:x * 16 + 16]; b, t, o = B[s], T[s], ov[s].any()
                a = t[..., 3] >= 128
                yield x, y, b[..., :3], np.where(a[..., None], t[..., :3], -1), o, int(r.attr[y, x])

    def compile(self):
        parts = [self] + list(self.alts.values()); cells = [[] for _ in parts]; quads = {}
        def key(c): return tuple(None if v[0] < 0 else tuple(int(k) for k in v) for v in c.reshape(-1, 3))
        for i, r in enumerate(parts):
            for x, y, b, t, o, at in self._cells(r):
                e = []
                for lay in (b, t):
                    for k in range(4):
                        v = key(lay[k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8]); quads[v] = 1; e.append(v)
                if all(v is None for v in e[4 + 0]) and all(all(p is None for p in q) for q in e[4:]): o = False
                elif not o and all(p is not None for q in e[4:] for p in q): e = e[4:] + [(None,) * 64] * 4      # top hides the floor completely
                cells[i].append((x, y, e, o, at))
        # colours -> palettes: join the closest pair until everything fits in 13 palettes of 15
        use = defaultdict(int)
        for v in quads:
            for c in v:
                if c: use[c] += 1
        remap = {c: c for c in use}
        while True:
            sets = {frozenset(remap[c] for c in v if c) for v in quads} - {frozenset()}; big = max(map(len, sets)); sets = [s for s in sets if not any(s < t for t in sets)]
            pals = self._pack(sets) if big <= 15 else None
            if pals is not None: break
            if big > 15: cs = sorted(max((s for s in sets), key=lambda s: (len(s), sorted(s))))
            else: cs = sorted(set(remap.values()))
            a, b = min(((a, b) for i, a in enumerate(cs) for b in cs[i + 1:]), key=lambda t: Theme._far(*t) * (1 + min(use[t[0]], use[t[1]]) ** .25))
            if use[a] > use[b]: a, b = b, a
            for k, v in remap.items():
                if v == a: remap[k] = b
            use[b] += use[a]
        self.pals = [[(0, 0, 0)] + sorted(p) + [(0, 0, 0)] * (15 - len(p)) for p in pals] + [[(0, 0, 0)] * 16] * (13 - len(pals))
        tiles = [np.zeros((8, 8), np.uint8)]; known = {tiles[0].tobytes(): 0}; done = {}
        def entry(v):
            if v in done: return done[v]
            s = {remap[c] for c in v if c}
            if not s: return 0
            p = next(i for i, q in enumerate(pals) if s <= q); g = np.array([self.pals[p].index(remap[c], 1) if c else 0 for c in v], np.uint8).reshape(8, 8)
            for f in range(4):
                t = g[:, ::-1] if f & 1 else g; t = t[::-1] if f & 2 else t
                if t.tobytes() in known: done[v] = known[t.tobytes()] | f << 10 | p << 12; return done[v]
            known[g.tobytes()] = len(tiles); tiles.append(g); done[v] = len(tiles) - 1 | p << 12
            return done[v]
        meta, attr, ids = [(0,) * 8], [0], {}; self.grids = []; keep = sorted(self.fixed)
        for i, r in enumerate(parts):
            G = np.zeros((r.h, r.w), int)
            for x, y, e, o, at in cells[i]:
                m = tuple(entry(v) for v in e); a = at | (0 if o else 1) << 29
                if (m, a) not in ids:
                    while len(meta) in self.fixed: meta.append((0,) * 8); attr.append(0)
                    ids[m, a] = len(meta); meta.append(m); attr.append(a)
                G[y, x] = ids[m, a]
            self.grids.append(G)
        for n in keep:                                                          # move them to their numbers
            while len(meta) <= n: meta.append((0,) * 8); attr.append(0)
            f = self.fixed[n]; i = int(self.grids[0][f[1], f[0]] if isinstance(f, tuple) else self.grids[parts.index(f)][0, 0]); meta[n], attr[n] = meta[i], attr[i]
            if isinstance(f, tuple): self.grids[0][f[1], f[0]] = n
        self.meta, self.attrs, self.tiles = meta, attr, tiles
        self.b = self.grids[0] | (self.solid << 10) | 3 << 12
        for (l, a), g in zip(self.alts.items(), self.grids[1:]): a.ids = g
        assert len(tiles) <= 1024 and len(meta) <= 1024, '%s: %d tiles, %d metatiles' % (self.name, len(tiles), len(meta))
        self.stats = '%-26s %dx%d  %d tiles, %d metatiles, %d colours (%d joined)' % (self.name, self.w, self.h, len(tiles), len(meta), len(set(remap.values())), sum(k != v for k, v in remap.items()))
        return self.b

    def _pack(self, sets):
        for t in range(8):
            r = random.Random(t); pals = []; ok = True
            for s in sorted(sets, key=lambda s: (-len(s) + (r.random() * 3 if t else 0), sorted(s))):
                fit = [p for p in pals if len(p | s) <= 15]
                if fit: min(fit, key=lambda p: (len(p | s) - len(p), -len(p))).update(s)
                elif len(pals) < 13: pals.append(set(s))
                else: ok = False; break
            if ok: return pals
        return None

    def save(self):
        n = self.name; low = re.sub(r'(?<!^)(?=[A-Z])', '_', n).lower()
        for sym, d, second in (('V' + n, 'data/tilesets/primary/v_' + low, 'FALSE'), ('V' + n + 'Two', 'data/tilesets/secondary/v_' + low, 'TRUE')):
            os.makedirs(d + '/palettes', exist_ok=True); first = second == 'FALSE'; T = self.tiles[:640] if first else self.tiles[640:] or [self.tiles[0]] * 16
            rows = -(-len(T) // 16); a = np.zeros((rows * 8, 128), np.uint8)
            for i, t in enumerate(T): a[i // 16 * 8:i // 16 * 8 + 8, i % 16 * 8:i % 16 * 8 + 8] = t
            im = Image.new('P', (128, rows * 8)); im.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); im.frombytes(a.tobytes()); im.save(d + '/tiles.png', bits=4)
            meta, attr = (self.meta[:640], self.attrs[:640]) if first else (self.meta[640:] or [(0,) * 8] * 8, self.attrs[640:] or [0] * 8)
            if not any(meta[0]) and not attr[0]: attr[0] = 1 << 29     # empty block: 'covered', or the game draws a junk tile behind it
            open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in meta)); open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % len(attr), *attr))
            for i in range(16): open('%s/palettes/%02d.pal' % (d, i), 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % tuple(c) for c in (self.pals[i] if i < 13 else [(0, 0, 0)] * 16)))
            register(sym, d, second)
        print(self.stats)

    def swap(self, label, indent='\t'):
        """script lines that put the repainted part on the map"""
        a = self.alts[label]; x0, y0 = a.at
        return ''.join('%ssetmetatile %d, %d, 0x%x, %d\n' % (indent, x0 + x, y0 + y, a.ids[y, x], a.solid[y, x]) for y in range(a.h) for x in range(a.w))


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
    class T:
        behaviour = attr = staticmethod(lambda m: 0)
        picture = staticmethod(lambda m, c={}: c[m] if m in c else c.setdefault(m, p.image(m)))
    keep, cave.th = cave.th, T
    im = draw(cave, scale, **kw); cave.th = keep
    return im
