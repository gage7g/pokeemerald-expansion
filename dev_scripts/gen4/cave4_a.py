"""Shining Helix: cave engine A. Run from the repo root (used by caves_a.py).

A cave is a height field: 0 water, 1 low floor, 2 raised floor, 9 rock, 10+ taller rock behind the rock.
settle() makes the shapes legal, draw() turns every cell into a tile with the same rules FRLG's own caves use
(tile numbers 0x280-0x305 mean the same thing in Cave, Rock Tunnel, Cerulean Cave, Seafoam and Navel Rock).

CaveSet is a new secondary tile set: a FRLG cave set in new colours plus props (own pixel art or borrowed from
other FRLG rooms). Props are laid over whatever floor they stand on; the needed tiles are made on demand.
"""
import json, math, os, random, re, struct, sys
sys.path.insert(0, 'dev_scripts/maps')
from collections import deque
from PIL import Image, ImageDraw
import maptool, shmap

W4 = ((0, -1), (0, 1), (-1, 0), (1, 0))
PRIM = 'gTileset_General_Frlg'
FLOOR, BIG, SMALL, STACK = 0x281, 0x282, 0x283, (0x29f, 0x2a7)
SOLID, FLAT, OVER = 0x20000000, 0x21000008, 0x01000008       # tile kinds: blocks / floor picture / drawn over the player


# ------------------------------------------------------------------ reading FRLG tile sets
def src(name):
    if name not in maptool.TILESET_DIRS: maptool._scan_tilesets()
    tp, mp, pp = maptool.TILESET_DIRS[name]
    t = maptool.Tileset.__new__(maptool.Tileset)
    d = os.path.dirname(mp); png = d + '/tiles.png'
    pd = pp or d
    if tp and tp.endswith('.png') and os.path.exists(tp): png = tp
    if not os.path.isdir(pd + '/palettes'): pd = os.path.dirname(png)
    t.dir, t.tiles = d, Image.open(png)
    t.ntiles = t.tiles.width // 8 * (t.tiles.height // 8)
    raw = open(d + '/metatiles.bin', 'rb').read()
    t.metatiles = [struct.unpack_from('<8H', raw, i * 16) for i in range(len(raw) // 16)]
    raw = open(d + '/metatile_attributes.bin', 'rb').read()
    t.attrs = [struct.unpack_from('<I', raw, i * 4)[0] for i in range(len(raw) // 4)]
    t.pals = [maptool.read_pal(pd + '/palettes/%02d.pal' % i) if os.path.exists(pd + '/palettes/%02d.pal' % i) else [(0, 0, 0)] * 16 for i in range(16)]
    return t


class View:
    """Pictures of the tiles of a (primary, secondary) pair."""
    def __init__(self, prim, sec):
        self.r = maptool.Renderer.__new__(maptool.Renderer)
        self.r.p, self.r.s, self.r.cache = prim, sec, {}
        self.r.pals = prim.pals[:7] + sec.pals[7:13] + [[(0, 0, 0)] * 16] * 3

    def layer(self, mid, which):
        ts, i = (self.r.p, mid) if mid < 640 else (self.r.s, mid - 640)
        im = Image.new('RGBA', (16, 16))
        for k in range(4):
            e = ts.metatiles[i][which * 4 + k]
            im.alpha_composite(self.r.tile_img(e & 0x3ff, e >> 12, e & 0x400, e & 0x800), (k % 2 * 8, k // 2 * 8))
        return im


def room(sec, rows, prim='gTileset_BuildingFrlg', both=()):
    """Borrow furniture: rows of tile numbers; top layers only (numbers in `both`: the whole tile)."""
    v = View(src(prim), src(sec))
    im = Image.new('RGBA', (len(rows[0]) * 16, len(rows) * 16))
    for y, r in enumerate(rows):
        for x, k in enumerate(r):
            if k is None: continue
            if k in both: im.alpha_composite(v.layer(k, 0), (x * 16, y * 16))
            im.alpha_composite(v.layer(k, 1), (x * 16, y * 16))
    return im


# ------------------------------------------------------------------ tile sets
def snap(c): return tuple(max(0, min(248, int(v) // 8 * 8)) for v in c[:3])
def dist(a, b): return (a[0] - b[0]) ** 2 * 3 + (a[1] - b[1]) ** 2 * 6 + (a[2] - b[2]) ** 2
def mixc(a, b, t): return snap(tuple(p + (q - p) * t + 4 for p, q in zip(a, b)))


class CaveSet:
    """One secondary tile set. Maps are composed as pictures; finish() packs palettes, 8x8 tiles and blocks for the maps that use it."""
    ALL = {}

    def __init__(self, name, base, recolor, props, ground=None, bank=None, floor=None, stair=0x284, stack=True, tones=4):
        self.melt = {'CaveGloam': 1400, 'CaveAegisLow': 1000}.get(name, 700)                                               # how unlike two colours may be and still become one
        self.tones = tones; self.name, self.sym, self.props, self.ground, self.bank, self.stair, self.stack = name, 'gTileset_' + name, props, ground, bank, stair, stack
        self.base = src(base); self.prim = src(PRIM); self.log = []
        self.pals = [list(p) for p in self.base.pals]
        for p in range(7, 13): self.pals[p] = [snap(recolor(c, p, i)) if i else (0, 0, 0) for i, c in enumerate(self.pals[p])]
        self.base.pals = self.pals
        im = self.base.tiles.copy(); px = im.load()
        if floor:                                   # 16 x 16 rows of floor colour numbers 1-4 instead of the set's own floor
            for k, e in enumerate(self.base.metatiles[FLOOR - 640][:4]):
                i = (e & 0x3ff) - 640
                for y in range(8):
                    for x in range(8): px[i % 16 * 8 + x, i // 16 * 8 + y] = floor[k // 2 * 8 + y][k % 2 * 8 + x]
            for t in (0x2d0, 0x2d1, 0x2d2, 0x2d3, 0x2d4, 0x2d8, 0x2da, 0x2db, 0x2dc, 0x2e0, 0x2e1, 0x2e2):      # raised floor: same change inside its edges
                for k, e in enumerate(self.base.metatiles[t - 640]):
                    i = (e & 0x3ff) - 640; k %= 4
                    if i <= 0 or e & 0xc00: continue
                    for y in range(8):
                        for x in range(8):
                            if 1 <= px[i % 16 * 8 + x, i // 16 * 8 + y] <= tones: px[i % 16 * 8 + x, i // 16 * 8 + y] = floor[k // 2 * 8 + y][k % 2 * 8 + x]
        self.base.tiles = im; self.view = View(self.prim, self.base); self._pic = {}
        CaveSet.ALL[name] = self

    def pic(self, t):
        """The whole block as one picture."""
        if t not in self._pic:
            im = Image.new('RGBA', (16, 16), tuple(self.prim.pals[0][0]) + (255,)); im.alpha_composite(self.view.layer(t, 0)); im.alpha_composite(self.view.layer(t, 1)); self._pic[t] = im
        return self._pic[t].copy()

    def rock(self, t): return self.view.layer(t, 1)
    def attr_of(self, t): return (self.base.attrs[t - 640] if t >= 640 else self.prim.attrs[t]) & ~0x60000000 | 0x20000000

    # -- packing
    def finish(self, caves):
        for c in caves:
            c.light()
            for x, y in c.cells():                                    # odd FRLG blocks that would tie up a palette of their own
                t = c.T[y][x]
                if t >= 640 and (x, y) not in c.B and any(e & 0x3ff and e >> 12 >= 7 and e >> 12 != 8 for e in self.base.metatiles[t - 640]): c.bot(x, y)
        used = {FLOOR, 0x291} | {t for c in caves for x, y in c.cells() for t in [c.T[y][x]] if t >= 640 and (x, y) not in c.B and (x, y) not in c.P and (x, y) not in c.A}
        meta, attr = [None] * 384, [0] * 384; tiles, index = [None] * 384, {}
        px = self.base.tiles.load(); tiles[0] = (0,) * 64; index[tiles[0]] = 0
        fixed = {8}
        for t in used:
            meta[t - 640], attr[t - 640] = self.base.metatiles[t - 640], self.base.attrs[t - 640]
            for e in meta[t - 640]:
                i = (e & 0x3ff) - 640
                if i > 0:
                    tiles[i] = tuple(px[i % 16 * 8 + x, i // 16 * 8 + y] for y in range(8) for x in range(8)); index.setdefault(tiles[i], i); fixed.add(e >> 12) if e >> 12 >= 7 else 0
        # every 8x8 picture we need
        need, cells = {}, []
        def cut(im, hid=(0, 0, 0, 0)):
            out = []
            for k in range(4):
                if hid[k]: out.append(None); continue
                q = im.crop((k % 2 * 8, k // 2 * 8, k % 2 * 8 + 8, k // 2 * 8 + 8)); p = tuple(snap(v) if v[3] > 127 else None for v in q.getdata())
                out.append(p)
                if any(p): need.setdefault(p, None)
            return out
        for c in caves:
            for q in c.cells():
                if q in c.B or q in c.P or q in c.A:
                    t = c.T[q[1]][q[0]]; b = c.B.get(q)
                    top = cut(c.P[q]) if q in c.P else [None] * 4; bot = b if isinstance(b, tuple) else cut(b or self.pic(t), [bool(p) and all(p) for p in top])
                    cells.append((c, q, bot, top, c.A.get(q, self.attr_of(t))))
        # melt nearly equal colours together
        cnt = {}
        for p in need:
            for v in p:
                if v: cnt[v] = cnt.get(v, 0) + 1
        have = [v for v in self.pals[8][1:] if v != (248, 0, 248)]; same = {v: v for v in have}
        for v in sorted(cnt, key=lambda v: -cnt[v]):
            if v in same: continue
            near = min(have, key=lambda h: dist(v, h)); same[v] = near if dist(v, near) < self.melt else v
            if same[v] == v: have.append(v)
        sets_ = {p: frozenset(same[v] for v in p if v) for p in need}
        order = [p for p in (7, 12, 11, 10, 9) if p not in fixed]; rock = set(self.pals[8][1:]); many = {}
        for p, v in sets_.items(): many[v] = many.get(v, 0) + 1
        jobs = [v for v in many if not v <= rock and len(v) <= 15]; big = [v for v in many if len(v) > 15]
        def pack(js):
            bins, left = [], 0
            for v in js:
                fit = [b for b in bins if len(b | v) <= 15]
                b = min(fit, key=lambda b: (len(v - b), -len(b)), default=None)
                if any(v <= q for q in bins): continue
                if b is not None and (len(v - b) <= 3 or len(bins) == len(order)): b |= v
                elif len(bins) < len(order): bins.append(set(v))
                else: left += many[v] * min(len(v - q) for q in bins)
            return left, bins
        rr = random.Random(1); best = None
        for k in range(400):
            js = sorted(jobs, key=lambda v: (-len(v) - (rr.uniform(0, 7) if k else 0), sorted(v))); t = pack(js)
            if best is None or t[0] < best[0]: best = t
            if not best[0]: break
        best_left = best[0]; open_ = order[:len(best[1])]; pal = {p: sorted(b, key=sum) for p, b in zip(open_, best[1])}
        for p in open_: self.pals[p] = [(0, 0, 0)] + pal[p] + [(0, 0, 0)] * (15 - len(pal[p]))
        worst, poor = (0, 0), 0
        for p in need:
            best = None
            for k in [8] + open_ + [q for q in fixed if q != 8]:
                tab = self.pals[k]; m = {None: 0}; err = 0
                for v in p:
                    if v and v not in m: w = same[v]; m[v] = min((i for i in range(1, 16) if tab[i] != (248, 0, 248)), key=lambda i: dist(w, tab[i])); err += dist(w, tab[m[v]]) * p.count(v)
                if best is None or err < best[0]: best = (err, k, tuple(m[v] for v in p))
                if err == 0: break
            err, k, t = best
            poor += err > 6000; worst = max(worst, (err, 0))
            g = [t[i * 8:i * 8 + 8] for i in range(8)]; e = None
            for hf in (0, 1):
                for vf in (0, 1):
                    q = g[::-1] if vf else g; q = tuple(v for r in q for v in (r[::-1] if hf else r))
                    if q in index: e = (index[q], hf << 10 | vf << 11 | k << 12); break
                if e: break
            if e is None:
                slot = next((i for i, v in enumerate(tiles) if v is None), None)
                if slot is None: tiles.append(None); slot = len(tiles) - 1
                tiles[slot] = t; index[t] = slot; e = (slot, k << 12)
            need[p] = e
        self.count = sum(v is not None for v in tiles)
        # more than fits: the rest goes into a copy of the primary set, over building and tree graphics no cave uses (never over animated or used ones)
        self.main = {}; busy = set(range(416, 482)) | set(range(508, 512)) | {0} | {e & 0x3ff for t in (0x91, 0x12b, 0x127, 0x12f, 0x137) for e in self.prim.metatiles[t]} | {e & 0x3ff for m in meta if m for e in m}
        slots = [i for i in range(1, 640) if i not in busy]
        for i in range(384, len(tiles)): self.main[slots[i - 384]] = tiles[i]
        need = {p: (e[0] + 640 if e[0] < 384 else slots[e[0] - 384]) | e[1] for p, e in need.items()}; self.main = {k: v for k, v in self.main.items() if v}; del tiles[384:]
        made = {}; free = [i for i in range(1, 384) if meta[i] is None]; full = 0
        for c, q, bot, top, at in cells:
            m = tuple(v if isinstance(v, int) else need.get(v, 0) for v in bot) + tuple(need.get(v, 0) for v in top)
            if (m, at) not in made:
                if not free: full += 1; made[m, at] = FLOOR; continue
                i = free.pop(0); made[m, at] = i + 640; meta[i], attr[i] = m, at
            c.T[q[1]][q[0]] = made[m, at]
        self.meta, self.attr, self.t = meta, attr, tiles
        while self.meta[-1] is None: self.meta.pop(); self.attr.pop()
        print('%-14s %3d tiles (%d in the primary copy), %3d of 384 blocks, %d colours, palettes %s, worst tile %d, %d poor, %d unfit' % (self.name, self.count, len(self.main), len(made) - full + len(used), len(have), sorted(open_), worst[0] // 64, poor, best_left))
        if full: self.log.append('%s is too big: %d tiles, %d blocks over' % (self.name, self.count, full))

    # -- writing
    def write_main(self):
        """The copy of the primary set: same blocks, colours and water animation, other graphics in the unused slots."""
        folder = re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower() + '_main'; d = 'data/tilesets/primary/' + folder; s = self.name + 'Main'
        os.makedirs(d, exist_ok=True); im = self.prim.tiles.copy(); px = im.load()
        for i, t in self.main.items():
            for k, v in enumerate(t): px[i % 16 * 8 + k % 8, i // 16 * 8 + k // 8] = v
        im.save(d + '/tiles.png', bits=4)
        gp, hp = 'src/data/tilesets/graphics.h', 'src/data/tilesets/headers.h'; g, h = open(gp).read(), open(hp).read()
        if 'gTilesetTiles_%s[]' % s not in g: open(gp, 'w').write(g + '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (s, d))
        if 'gTileset_%s =' % s not in h:
            open(hp, 'w').write(h + '\nconst struct Tileset gTileset_%s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = FALSE,\n    .tiles = gTilesetTiles_%s,\n    .palettes = gTilesetPalettes_General_Frlg,\n    .metatiles = gMetatiles_General_Frlg,\n    .metatileAttributes = gMetatileAttributes_General_Frlg,\n    .callback = InitTilesetAnim_General_Frlg,\n};\n' % (s, s))

    primary = property(lambda self: 'gTileset_%sMain' % self.name if self.main else PRIM)

    def write(self):
        if self.main: self.write_main()
        folder = re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower()
        d = 'data/tilesets/secondary/' + folder
        os.makedirs(d + '/palettes', exist_ok=True)
        n = (len(self.t) + 15) // 16 * 16; assert n <= 384, self.log
        im = Image.new('P', (128, n // 2)); im.putpalette(sum(([i * 17] * 3 for i in range(16)), []))
        px = im.load()
        for i, t in enumerate(self.t):
            for k, v in enumerate(t or ()): px[i % 16 * 8 + k % 8, i // 16 * 8 + k // 8] = v
        im.save(d + '/tiles.png', bits=4)
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *(m or (0,) * 8)) for m in self.meta))
        open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % len(self.attr), *self.attr))
        for i in range(16):
            open(d + '/palettes/%02d.pal' % i, 'w', newline='\r\n').write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % tuple(c) for c in (self.pals[i] if i < 13 else [(0, 0, 0)] * 16)))
        gp, mp, hp = ['src/data/tilesets/%s.h' % f for f in ('graphics', 'metatiles', 'headers')]
        gfx, met, hdr = (open(f).read() for f in (gp, mp, hp))
        s = self.name
        if 'gTilesetTiles_%s[]' % s not in gfx:
            gfx += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (s, d)
            gfx += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (s, ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16)))
        if 'gMetatiles_%s[]' % s not in met:
            line = re.search(r'^.*gMetatiles_RockTunnel\[\].*$', met, re.M).group(0), re.search(r'^.*gMetatileAttributes_RockTunnel\[\].*$', met, re.M).group(0)
            met += '\n' + '\n'.join(l.replace('RockTunnel', s).replace('rock_tunnel_frlg', folder) for l in line) + '\n'
        if self.sym + ' =' not in hdr:
            hdr += '\nconst struct Tileset %s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = TRUE,\n    .tiles = gTilesetTiles_%s,\n    .palettes = gTilesetPalettes_%s,\n    .metatiles = gMetatiles_%s,\n    .metatileAttributes = gMetatileAttributes_%s,\n    .callback = NULL,\n};\n' % (self.sym, s, s, s, s)
        for f, v in ((gp, gfx), (mp, met), (hp, hdr)): open(f, 'w').write(v)


# ------------------------------------------------------------------ the map
class Cave:
    def __init__(self, w, h, ts, seed=1, tall=(2, 3)):
        self.w, self.h, self.ts, self.rng, self.tall = w, h, ts, random.Random(seed), tall
        self.lv = [[9] * w for _ in range(h)]
        self.patch = set(); self.keep = set(); self.st = set(); self.over = {}; self.log = []; self.nop = set()
        self.B, self.P, self.A, self.shade, self.glow, self.seen = {}, {}, {}, {}, [], {}
        self.turn, self.shore, self.pat, self.bits = {}, set(), set(), []
        self.exits, self.ups, self.downs, self.doors, self.want, self.at, self.free, self.corr = [], [], [], [], [], {}, [], []

    def cells(self): return ((x, y) for y in range(self.h) for x in range(self.w))
    def inside(self, x, y, m=1): return m <= x < self.w - m and m <= y < self.h - m

    # -- shapes
    def _set(self, x, y, lv, only):
        if self.inside(x, y) and (only is None or self.lv[y][x] in only): self.lv[y][x] = lv

    def rect(self, x0, y0, x1, y1, lv=1, only=None):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): self._set(x, y, lv, only)

    def blob(self, cx, cy, rx, ry, lv=1, rough=.22, only=None):
        ph = [(self.rng.uniform(0, 6.3), self.rng.uniform(.4, 1)) for _ in range(4)]
        for x, y in self.cells():
            dx, dy = (x - cx) / (rx + .01), (y - cy) / (ry + .01)
            a = math.atan2(dy, dx)
            r = 1 + rough * sum(k * math.sin((i + 2) * a + p) for i, (p, k) in enumerate(ph)) / 2.2
            if math.hypot(dx, dy) <= r: self._set(x, y, lv, only)

    def path(self, pts, wide=3, lv=1, only=None, wob=.6):
        r = wide / 2
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
            for i in range(n + 1):
                t = i / n; o = math.sin(t * 5 + x0) * wob
                cx, cy = x0 + (x1 - x0) * t + (o if abs(y1 - y0) > abs(x1 - x0) else 0), y0 + (y1 - y0) * t + (0 if abs(y1 - y0) > abs(x1 - x0) else o)
                for y in range(int(cy - r - 1), int(cy + r + 2)):
                    for x in range(int(cx - r - 1), int(cx + r + 2)):
                        if abs(x + .5 - cx - .5) < r and abs(y - cy) < r: self._set(x, y, lv, only)

    def sand(self, cx, cy, rx, ry, rough=.3):
        ph = [self.rng.uniform(0, 6.3) for _ in range(4)]
        for x, y in self.cells():
            dx, dy = (x - cx) / rx, (y - cy) / ry; a = math.atan2(dy, dx)
            if math.hypot(dx, dy) <= 1 + rough * sum(math.sin((i + 2) * a + p) for i, p in enumerate(ph)) / 2.5: self.patch.add((x, y))

    # -- entrances (call before settle)
    def exit(self, x, y, clear=True):
        """A way out at the bottom: (x, y) is the floor tile, the opening is drawn in the rock below."""
        if clear:
            self.rect(x - 2, y - 2, x + 2, y, 1); self.rect(x - 4, y + 1, x + 4, y + 2, 9)
        self.exits.append((x, y)); self.hold(x, y, 2)

    def up(self, x, y, lv=1, free=False):
        """Ladder up: on a wall, or leaning on a boulder in the open (free)."""
        if free: self.rect(x - 1, y - 1, x + 1, y + 1, lv); self.free.append((x, y)); self.hold(x, y); return
        self.rect(x - 1, y, x + 1, y + 1, lv); self.rect(x - 2, y - 2, x + 2, y - 1, 9)
        self.ups.append((x, y)); self.hold(x, y, 1)

    def down(self, x, y): self.downs.append((x, y)); self.hold(x, y, 1)

    def door(self, x, y, lv=1):
        """An opening in a wall: stand on (x, y), the door tile itself is (x, y - 1)."""
        self.rect(x - 1, y, x + 1, y + 1, lv); self.rect(x - 2, y - 2, x + 2, y - 1, 9)
        self.doors.append((x, y - 1)); self.hold(x, y, 1)

    def narrow(self, x, y0, y1): self.corr.append((x, y0, y1, True))
    def narrowh(self, y, x0, x1): self.corr.append((y, x0, x1, False))

    def hold(self, x, y, r=1):
        """No rubble here."""
        for j in range(-r, r + 1):
            for i in range(-r, r + 1): self.keep.add((x + i, y + j))

    # -- making shapes legal
    def g(self, x, y, d=9): return self.lv[y][x] if 0 <= x < self.w and 0 <= y < self.h else d

    def low(self, x, y, i, j):
        k = self.lv[y][x]
        return 0 <= x + i < self.w and 0 <= y + j < self.h and self.lv[y + j][x + i] < k

    def lows(self, x, y):
        k = tuple(int(self.low(x, y, i, j)) for i, j in W4)
        return k, [d for d in ((1, 1), (-1, 1), (1, -1), (-1, -1)) if self.low(x, y, *d)]

    def _open(self, lo, w, h, to):
        """Every cell of level >= lo must be part of a w x h block of such cells."""
        good = lambda x, y: not (0 <= x < self.w and 0 <= y < self.h) or self.lv[y][x] >= lo
        ok = set()
        for y in range(-h + 1, self.h):
            for x in range(-w + 1, self.w):
                bl = [(x + i, y + j) for j in range(h) for i in range(w)]
                if all(good(*p) for p in bl): ok.update(bl)
        n = 0
        for x, y in self.cells():
            if self.lv[y][x] >= lo and (lo == 9 or self.lv[y][x] < 9) and (x, y) not in ok: self.lv[y][x] = to(x, y); n += 1
        return n

    def nearlow(self, x, y, lo):
        c = [self.lv[y + j][x + i] for i in (-1, 0, 1) for j in (-1, 0, 1) if 0 <= x + i < self.w and 0 <= y + j < self.h and self.lv[y + j][x + i] < lo]
        c = [v for v in c if v] or c or [1]
        return max(set(c), key=c.count)

    def settle(self):
        for a, b0, b1, up in self.corr:
            for b in range(b0, b1 + 1):
                for k in (-3, -2, -1, 1, 2, 3): self.rect(*((a + k, b) if up else (b, a + k)) * 2, 9)
            for b in range(b0 - 1, b1 + 2): self.rect(*((a, b) if up else (b, a)) * 2, 1); self.hold(*((a, b) if up else (b, a)))
        for x, y, w in self.want:
            self.rect(x - 1, y - 3, x + w, y, 2); self.rect(x - 1, y + 1, x + w, y + 2, 1)
        for x, y in self.exits: self.rect(x - 2, y - 2, x + 2, y, 1); self.rect(x - 4, y + 1, x + 4, y + 2, 9)
        for x, y in self.ups + [(a, b + 1) for a, b in self.doors]: self.rect(x - 1, y, x + 1, y + 1, max(1, min(2, self.lv[y][x]))); self.rect(x - 2, y - 2, x + 2, y - 1, 9)
        for _ in range(4):
            self._settle()
            if not self._pockets(): break
        for x, y, w in self.want: self._stairs(x, y, w)

    def stairs(self, x, y, w=1):
        """Steps in a cliff: (x, y) is the left step, floor above and below is made (call before settle)."""
        self.want.append((x, y, w))

    def _pockets(self):
        """Fill tiny low spots shut in by cliffs."""
        seen, n = set(), 0
        for q in list(self.cells()):
            if q in seen or self.lv[q[1]][q[0]] > 1: continue
            comp, todo, edge = {q}, [q], []
            while todo:
                x, y = todo.pop()
                for i, j in W4:
                    v = (x + i, y + j); k = self.g(*v)
                    if k > 1: edge.append(k)
                    elif v not in comp: comp.add(v); todo.append(v)
            seen |= comp
            if len(comp) < 14 and all(self.lv[y][x] == 1 for x, y in comp):
                for x, y in comp: self.lv[y][x] = 2 if 2 in edge else 9
                n += 1
        return n

    def _settle(self):
        for it in range(60):
            n = self._open(9, 3, 2, lambda x, y: self.nearlow(x, y, 9))
            n += self._open(2, 4, 3, lambda x, y: self.nearlow(x, y, 2))
            # water at least two wide and two high
            for x, y in list(self.cells()):
                if self.lv[y][x] == 0:
                    if (self.g(x - 1, y) and self.g(x + 1, y)) or (self.g(x, y - 1) and self.g(x, y + 1)): self.lv[y][x] = 1; n += 1
            for x, y in self.cells():
                k = self.lv[y][x]
                if k < 2: continue
                (u, d, l, r), dg = self.lows(x, y)
                bad = (u and d) or (l and r)
                if not bad:
                    if u + d + l + r == 0: bad = len(dg) > 1
                    else:
                        far = [q for q in dg if not ((q[1] == -1 and u) or (q[1] == 1 and d) or (q[0] == -1 and l) or (q[0] == 1 and r))]
                        bad = bool(far) and not (k == 2 and u and not (d or l or r) and all(q[1] == -1 for q in far))
                if bad:
                    self.lv[y][x] = self.nearlow(x, y, k); n += 1
            if not n: return
        self.log.append('settle did not finish')

    def ring(self, x, y):
        """Cliff cell of the raised floor?"""
        if self.g(x, y) != 2: return False
        (u, d, l, r), dg = self.lows(x, y)
        return bool(d or l or r or [q for q in dg if q[1] == 1 and not u])

    def terraces(self):
        """Taller rock behind the walls."""
        r = self.rng; base = {p for p in self.cells() if self.lv[p[1]][p[0]] >= 9}
        self.t10 = []
        cur = base
        for depth in self.tall:
            nxt = set()
            wave = [r.uniform(0, 6.3) for _ in range(4)]
            for x, y in cur:
                d = depth + (1 if math.sin(x * .55 + wave[0]) + math.sin(y * .7 + wave[1]) + math.sin((x + y) * .31 + wave[2]) > .9 else 0)
                if all((x + i, y + j) in cur or not (0 <= x + i < self.w and 0 <= y + j < self.h) for i in range(-d, d + 1) for j in range(-d, d + 1)): nxt.add((x, y))
            for _ in range(3):         # 3x3 opening
                ok = set()
                has = lambda q: q in nxt or not (0 <= q[0] < self.w and 0 <= q[1] < self.h)
                for x in range(-2, self.w):
                    for y in range(-2, self.h):
                        bl = [(x + i, y + j) for i in range(4) for j in range(3)]
                        if all(has(q) for q in bl): ok.update(bl)
                nxt &= ok
            top = max(self.lv[y][x] for x, y in self.cells())
            for x, y in nxt: self.lv[y][x] = top + 1
            for _ in range(8):
                n = 0
                for x, y in list(nxt):
                    if self.lv[y][x] != top + 1: continue
                    (u, d, l, rr), dg = self.lows(x, y)
                    far = [q for q in dg if not ((q[1] == -1 and u) or (q[1] == 1 and d) or (q[0] == -1 and l) or (q[0] == 1 and rr))]
                    if (u and d) or (l and rr) or (len(dg) > 1 if u + d + l + rr == 0 else far): self.lv[y][x] = top; nxt.discard((x, y)); n += 1
                if not n: break
            cur = nxt

    # -- drawing
    def draw(self):
        ts = self.ts; T = self.T = [[0x291] * self.w for _ in range(self.h)]
        self.col = [[1] * self.w for _ in range(self.h)]; self.el = [[0] * self.w for _ in range(self.h)]
        corner = {(1, 1): 0x29b, (-1, 1): 0x29c, (1, -1): 0x2a3, (-1, -1): 0x2a4}
        ringt = {(1, 0, 1, 0): 0x288, (1, 0, 0, 1): 0x28a, (0, 1, 1, 0): 0x298, (0, 1, 0, 1): 0x29a, (0, 1, 0, 0): 0x299, (0, 0, 1, 0): 0x290, (0, 0, 0, 1): 0x292, (1, 0, 0, 0): 0x289}
        for x, y in self.cells():
            k = self.lv[y][x]; lw, dg = self.lows(x, y)
            if k >= 9 or self.ring(x, y):
                if any(lw):
                    t = ringt.get(lw)
                    if t is None: self.log.append('bad cliff at %s %s' % ((x, y), lw)); t = 0x291
                    if k > 9: self.on_rock(x, y, t)
                    elif t == 0x289 and self.rng.random() < .06 and (self.g(x, y - 1), self.g(x, y + 1)) != (0, 9): t = 0x2d7
                elif dg:
                    q = [d for d in dg if k >= 9 or d[1] == 1]
                    t = corner[q[0]]
                    if len(q) > 1: self.log.append('two corners at %s' % ((x, y),))
                else:
                    t = 0x291
                    if self.rng.random() < .07: t = 0x2cf
                T[y][x] = t
            elif k == 2:
                R = lambda i, j: self.ring(x + i, y + j)
                u, d, l, r = lw[0] or R(0, -1), R(0, 1), R(-1, 0), R(1, 0)
                if (l and r) or (u and d): self.log.append('raised floor too thin at %s' % ((x, y),))
                t = {(1, 0, 1, 0): 0x2d0, (1, 0, 0, 0): 0x2d1, (1, 0, 0, 1): 0x2d2, (0, 0, 1, 0): 0x2d8, (0, 0, 0, 1): 0x2da, (0, 1, 1, 0): 0x2e0, (0, 1, 0, 0): 0x2e1, (0, 1, 0, 1): 0x2e2}.get(tuple(map(int, map(bool, (u, d, l, r)))), None)
                if t is None:
                    t = 0x2d4 if R(1, -1) else 0x2d3 if R(-1, -1) else 0x2db if R(-1, 1) else 0x2dc if R(1, 1) else FLOOR
                T[y][x] = t; self.col[y][x] = 0; self.el[y][x] = 4
            elif k == 1:
                T[y][x] = FLOOR
                self.col[y][x] = 0; self.el[y][x] = 3
            else:
                t = 0x12b
                if self.g(x - 1, y) and self.g(x + 1, y): self.log.append('water too thin at %s' % ((x, y),))
                T[y][x] = t; self.col[y][x] = 0; self.el[y][x] = 1
        for x, y in self.st:
            if not (T[y][x] == 0x299 and self.g(x, y) == 2 and self.g(x, y + 1) == 1): self.log.append('stairs %s: %x' % ((x, y), T[y][x])); continue
            T[y][x] = ts.stair; self.col[y][x] = 0; self.el[y][x] = 0
        for x, y in self.exits:
            if not (all(T[y + 1][x + i] in (0x289, 0x2d7) for i in (-1, 0, 1))): self.log.append('exit %s %s' % ((x, y), [hex(T[y + 1][x + i]) for i in (-1, 0, 1)])); continue
            T[y][x] = 0x287
            for i, t in ((-1, 0x2c8), (0, 0x2c9), (1, 0x2ca)): T[y + 1][x + i] = t
            self.opening(x, y)
        for x, y in self.ups:
            if not (T[y - 1][x] == 0x299): self.log.append('ladder %s %x' % ((x, y), T[y - 1][x])); continue
            T[y - 1][x], T[y][x] = 0x28f, 0x297; self.ladder(x, y, ts.pic(0x299))
        for x, y in self.free: T[y - 1][x], T[y][x] = FLOOR, 0x296; self.ladder(x, y, ts.pic(FLOOR)); self.col[y - 1][x] = 1; self.over[x, y - 1] = 'ladder'
        for i, (a, b) in enumerate(self.downs):
            x, y = min((q for q in self.cells() if T[q[1]][q[0]] == FLOOR and self.el[q[1]][q[0]]), key=lambda q: abs(q[0] - a) + abs(q[1] - b))
            if abs(x - a) + abs(y - b) > 2: self.log.append('ladder down moved %s %s' % ((a, b), (x, y)))
            self.downs[i] = (x, y); self.hold(x, y)
            for k, v in self.at.items():
                if v == (a, b): self.at[k] = (x, y)
        for x, y in self.doors:
            if not (T[y][x] == 0x299): self.log.append('door %s %x' % ((x, y), T[y][x])); continue
            T[y][x] = 0x294; self.col[y][x] = 0; self.el[y][x] = 3; self.B[x, y] = ts.pic(0x299); self.paint(x, y, ts.props['mouth'][0])
        self._falls(); self.bare = [r[:] for r in self.T]
        self._banks(); self._patches()
        for x, y in sorted(self.st): self.paint(x, y, ts.props['steps'][0].crop((((1 if (x + 1, y) in self.st else 2) if (x - 1, y) in self.st else 0 if (x + 1, y) in self.st else 3) * 16, 0, ((1 if (x + 1, y) in self.st else 2) if (x - 1, y) in self.st else 0 if (x + 1, y) in self.st else 3) * 16 + 16, 16)))

    def _stairs(self, x, y, w=1):
        for d in range(0, 9):
            for yy in (y + d, y - d):
                if all(0 < yy < self.h - 1 and self.g(x + i, yy) == 2 and self.g(x + i, yy + 1) == 1 and self.lows(x + i, yy)[0] == (0, 1, 0, 0) and self.g(x + i, yy - 1) == 2 for i in range(w)):
                    for i in range(w):
                        self.st.add((x + i, yy)); self.hold(x + i, yy, 1); self.keep.update({(x + i, yy + 2), (x + i, yy - 2)})
                    return yy
        self.log.append('no cliff for stairs near %s' % ((x, y),))

    def _patches(self):
        P = {p for p in self.patch if self.inside(*p) and self.T[p[1]][p[0]] in (FLOOR, 0x2d9)}
        for _ in range(6):
            ok = set()
            for x, y in P:
                for i in (0, -1):
                    for j in (0, -1):
                        bl = [(x + i + a, y + j + b) for a in (0, 1) for b in (0, 1)]
                        if all(q in P for q in bl): ok.update(bl)
            bad = set()
            for x, y in ok:
                dg = [(i, j) for i in (-1, 1) for j in (-1, 1) if (x + i, y + j) not in ok and (x + i, y) in ok and (x, y + j) in ok]
                side = [(i, j) for i, j in W4 if (x + i, y + j) not in ok]
                if len(dg) > 1 or (dg and side): bad.add((x, y))
            if ok - bad == P: break
            P = ok - bad
        self.pat = P
        if self.ts.ground: self.spread(P, self.ts.ground, lambda x, y: self.T[y][x] in (FLOOR, 0x2d9))
        if self.ts.ground and self.ts.ground.wet: self.nop |= P
        for x, y in self.downs:
            self.top(x, y, self.ts.props['hole'][0]); self.A[x, y] = 0x20000061; self.over[x, y] = 'ladder'

    # -- things (after draw)
    # A cell is a floor picture (B), a picture on top of it (P) and an attribute (A); cells without them keep their FRLG block.
    def bot(self, x, y):
        q = (x, y)
        if q not in self.B: self.B[q] = self.ts.pic(self.T[y][x])
        return self.B[q]

    def paint(self, x, y, im):
        """Lay a picture into the floor or wall picture of a cell."""
        b = self.bot(x, y)
        if not isinstance(b, tuple): b.alpha_composite(im)

    def top(self, x, y, im):
        if (x, y) in self.P: self.P[x, y].alpha_composite(im)
        else: self.P[x, y] = im.copy()

    def on_rock(self, x, y, t):
        """Terrace wall: rock, not floor, shows behind its rounded parts."""
        im = self.ts.rock(0x291); r = self.ts.rock(t); b = self.ts.view.layer(t, 0)
        if t in (0x29b, 0x29c) or not any(p[3] for p in r.getdata()): r = b
        flr = set(tuple(v) for v in self.ts.pals[8][1:self.ts.tones + 1])
        for v in range(16):
            for u in range(16):
                p = r.getpixel((u, v))
                if p[3] and p[:3] not in flr: im.putpixel((u, v), p)
        self.B[x, y] = im

    def flr(self, x, y): return self.inside(x, y, 0) and self.T[y][x] >= 640 and (self.walk(x, y) or (x, y) in self.over and self.bare[y][x] != 0x299) and self.el[y][x] in (3, 4)

    def cast(self, im, x, y):
        """Contact shadow of a picture whose top left cell is (x, y): its foot, slid to the lower right."""
        w, h = im.size; a = im.load(); m = [[a[i, j][3] > 127 for i in range(w)] for j in range(h)]
        foot = {}
        for i in range(w):
            js = [j for j in range(h) if m[j][i]]
            if js: foot[i] = js[-1]
        if not foot: return
        low = max(foot.values()); pts = set()
        for i, f in foot.items():
            tall = f - min(j for j in range(h) if m[j][i])
            n = 1 + min(3, tall // 5)
            if f < low - 12: continue
            for k in range(1, n + 1):
                for j in range(max(0, f - 5 + k // 2), f + 1):
                    if m[j][i]: pts.add((i + k, min(h - 1, j + (1 if k < 3 else 0))))
        for i, j in pts:
            if i < w and m[j][i]: continue
            self.shade.setdefault((x + i // 16, y + j // 16), set()).add((i % 16, j % 16))

    def light(self):
        """Livelier ground where nothing stands, then lamp glow, then shadows; called once when the map is complete."""
        G = self.ts.ground
        if G and self.pat:
            lit = lambda x, y: any(abs(x * 16 + 8 - a) < rx + 9 and abs(y * 16 + 8 - b) < ry + 9 for a, b, rx, ry, _ in self.glow)
            plain = [q for q in sorted(self.pat) if q not in self.over and q not in self.shade and not lit(*q) and (G.square or all((q[0] + i, q[1] + j) in self.pat for i in (-1, 0, 1) for j in (-1, 0, 1)))]
            var = {q: v for q in plain for v in [self.rng.choice(G.variants)] if v}
            if G.square:                                              # sand drifts never side by side
                for x, y in sorted(var):
                    if var[x, y] > 2 and any(var.get((x + i, y + j), 0) > 2 for i, j in ((-1, 0), (0, -1), (-2, 0), (0, -2))): var[x, y] = 0
                var = {q: v for q, v in var.items() if v}
            if var: self.spread(self.pat, G, lambda x, y: False, var)
        for name, much, seed in self.bits: self.litter(name, much, seed)
        for gx, gy, rx, ry, col in self.glow:
            for y in range(int((gy - ry) // 16), int((gy + ry) // 16) + 1):
                for x in range(int((gx - rx) // 16), int((gx + rx) // 16) + 1):
                    if not self.flr(x, y) or (x, y) in self.downs or self.T[y][x] in (0x287, 0x296, 0x297): continue
                    b = self.bot(x, y)
                    if isinstance(b, tuple): continue
                    for j in range(16):
                        for i in range(16):
                            q = math.hypot((x * 16 + i + .5 - gx) / rx, (y * 16 + j + .5 - gy) / ry)
                            if q > 1 or (q > .86 and (i + j) % 2): continue
                            if (i, j) in self.seen.setdefault((x, y), set()): continue
                            self.seen[x, y].add((i, j)); b.putpixel((i, j), mixc(b.getpixel((i, j)), col, .42 if q < .5 else .2) + (255,))
        for (x, y), pts in self.shade.items():
            if not self.flr(x, y) or (x, y) in self.downs: continue
            b = self.bot(x, y)
            if isinstance(b, tuple): continue
            for q in pts: r, g, bl, _ = b.getpixel(q); b.putpixel(q, snap((r * .66, g * .66, bl * .74)) + (255,))
        self.glow, self.shade = [], {}

    # -- soft edged ground and water
    def spread(self, cells, G, can, var={}):
        """Draw an area of ground G. can(x, y): floor beside it that may take the rounded inner corners."""
        mem = lambda x, y: (x, y) in cells
        todo = set(cells) | {(x + i, y + j) for x, y in cells for i in (-1, 0, 1) for j in (-1, 0, 1) if (x + i, y + j) not in cells and self.inside(x + i, y + j) and can(x + i, y + j) and not G.square}
        for x, y in sorted(todo):
            if var and (x, y) not in var: continue
            key = tuple(mem(x + i, y + j) for j in (-1, 0, 1) for i in (-1, 0, 1)); full = all(key)
            v = var.get((x, y), 0)
            if G.square: v = (v, x % 2, y % 2)
            if (key, v) not in G.cache:
                im = Image.new('RGBA', (16, 16)); F = box_field(key) if G.square else edge_field(key, G)
                for k, (d, nx, ny) in enumerate(F):
                    c = G.paint(d, nx, ny, k % 16, k // 16, v)
                    if c: im.putpixel((k % 16, k // 16), tuple(c) + (255,))
                G.cache[key, v] = im
            if var: self.B[x, y] = self.ts.pic(self.T[y][x])
            if G.cache[key, v].getbbox(): self.paint(x, y, G.cache[key, v])

    def _banks(self):
        """A proper shore all round every lake; the water below stays FRLG's moving water."""
        G = self.ts.bank
        if not G: return
        fall = {(X, Y) for x, y, w, h in getattr(self, 'falls', []) for X in range(x, x + w) for Y in range(y, y + h)}
        wat = lambda x, y: self.g(x, y) == 0
        for x, y in list(self.cells()):
            w = wat(x, y)
            if (x, y) in fall or not (w or self.T[y][x] in (FLOOR, 0x2d9)): continue
            key = tuple(wat(x + i, y + j) for j in (-1, 0, 1) for i in (-1, 0, 1))
            if all(key) or not any(key): continue
            if key not in G.cache:
                im = Image.new('RGBA', (16, 16)); fl = self.ts.pic(FLOOR)
                for k, (d, nx, ny) in enumerate(edge_field(key, G)):
                    q = (k % 16, k // 16)
                    c = fl.getpixel(q)[:3] if d < 0 else G.paint(d, nx, ny, *q, 0)
                    if c: im.putpixel(q, tuple(c) + (255,))
                G.cache[key] = im
            im = G.cache[key]
            if not w and im.getextrema()[3][0] == 255 and list(im.convert('RGB').getdata()) == list(self.ts.pic(FLOOR).convert('RGB').getdata()): continue
            at = self.ts.attr_of(self.T[y][x])
            self.B[x, y] = tuple(self.ts.prim.metatiles[0x12b][:4]); self.P[x, y] = im.copy(); self.A[x, y] = at
            if not w: self.nop.add((x, y)); self.shore.add((x, y))

    # -- things (after draw)
    def prop(self, name, x, y, force=False):
        turn = self.ts.props.get(name + '*')                             # several looks for one thing: take turns
        if turn: self.turn[name] = self.turn.get(name, -1) + 1; img, kinds = turn[self.turn[name] % len(turn)]
        else: img, kinds = self.ts.props[name]
        flat = all(k in ' .' for r in kinds for k in r)
        for cy, row in enumerate(kinds):
            for cx, k in enumerate(row):
                if k == ' ': continue
                X, Y = x + cx, y + cy
                if self.el[Y][X] == 1: self.log.append('%s at %s is in the water' % (name, (X, Y))); continue
                if not force and (self.col[Y][X] or (X, Y) in self.over): self.log.append('%s at %s is in the wall or on something' % (name, (X, Y)))
                if (X, Y) in self.shore: self.log.append('%s at %s is on the shore edge' % (name, (X, Y))); continue
                im = img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16)); self.over[X, Y] = name; self.keep.add((X, Y))
                if k == '#': self.col[Y][X] = 1; self.top(X, Y, im); self.A[X, Y] = SOLID
                else: self.top(X, Y, im)
        if name not in self.ts.props.get('noshadow', ()): self.cast(img, x, y)
        g = self.ts.props.get('glow', {}).get(name)
        if g: self.glow.append((x * 16 + g[0], y * 16 + g[1], g[2], g[3], g[4]))

    def ladder_post(self, x, y):
        """A stone column behind a free-standing ladder (needs a prop 'post', 1 x 2)."""
        img = self.ts.props['post'][0].copy(); img.alpha_composite(self.ts.props['ladder'][0].crop((0, 0, 16, 16)), (0, 16))
        for k in (0, 1):
            Y = y - 2 + k
            if k: self.T[Y][x] = FLOOR
            self.P[x, Y] = img.crop((0, k * 16, 16, k * 16 + 16)); self.col[Y][x] = 1; self.over[x, Y] = 'post'; self.A[x, Y] = SOLID
        self.cast(img.crop((0, 0, 16, 28)), x, y - 2)

    def post(self, x, y):
        """A wooden sign."""
        self.A[x, y] = self.ts.attr_of(0x2cd); self.top(x, y, self.ts.props['sign'][0]); self.col[y][x] = 1; self.over[x, y] = 'sign'; self.cast(self.ts.props['sign'][0], x, y)

    def on_wall(self, name, x, y):
        """Something painted on a wall tile."""
        img, kinds = self.ts.props[name]
        for cy, row in enumerate(kinds):
            for cx, k in enumerate(row):
                X, Y = x + cx, y + cy
                self.paint(X, Y, img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16))); self.over[X, Y] = name; self.keep.add((X, Y))

    def ladder(self, x, y, wall):
        im = self.ts.props['ladder'][0]; self.B[x, y - 1] = wall; self.B[x, y] = self.ts.pic(FLOOR); self.P[x, y - 1] = im.crop((0, 0, 16, 16)); self.P[x, y] = im.crop((0, 16, 16, 32))
        self.shade.setdefault((x, y), set()).update((i, j) for j in range(1, 13) for i in range(12, 15 - j // 6))

    def opening(self, x, y):
        """Way out: a gap in the front rock with daylight falling in (prop 'opening', 3 x 2)."""
        img = self.ts.props['opening'][0]
        for j in (0, 1):
            for i in (-1, 0, 1):
                self.paint(x + i, y + j, img.crop(((i + 1) * 16, j * 16, (i + 1) * 16 + 16, j * 16 + 16)))
                if not j and i: self.nop.add((x + i, y))

    def on_walls(self, name, n, box=None, seed=7):
        """Put a wall picture on n good places, far from each other."""
        img, kinds = self.ts.props[name]; w = len(kinds[0]); two = len(kinds) > 1
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        ok = [(x, y) for x, y in self.cells() if x0 <= x <= x1 - w and y0 <= y < y1 and all(self.bare[y][x + i] == 0x299 and (x + i, y) not in self.over and (x + i, y) not in self.B and self.walk(x + i, y + 1) and (not two or (self.T[y + 1][x + i] in (FLOOR, 0x2d9) and (x + i, y + 1) not in self.keep and (x + i, y + 1) not in self.over and (x + i, y + 1) not in self.pat)) for i in range(w))]
        r = random.Random(seed); r.shuffle(ok); got = []
        for p in ok:
            if len(got) < n and all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 8 for q in got): got.append(p); self.on_wall(name, *p)
        return got

    def walk(self, x, y): return 0 <= x < self.w and 0 <= y < self.h and not self.col[y][x]

    def waterfall(self, x, y, w=3, h=4):
        """Before settle: a groove in the wall above a lake; the lowest row of the fall is y + h - 1."""
        self.rect(x, y, x + w - 1, y + h, 0); self.rect(x - 2, y - 2, x + w + 1, y - 1, 9)
        for j in range(h - 1): self.rect(x - 2, y + j, x - 1, y + j, 9); self.rect(x + w, y + j, x + w + 1, y + j, 9)
        self.falls = getattr(self, 'falls', []) + [(x, y, w, h)]

    def _falls(self):
        for x, y, w, h in getattr(self, 'falls', []):
            for i in range(w):
                X = x + i; self.paint(X, y - 1, self.ts.props['arch'][0])
                for j in range(h): self.T[y + j][X] = 0x127 if j == 0 else 0x137 if j == h - 1 else 0x12f; self.col[y + j][X] = 1; self.el[y + j][X] = 0

    def bridge(self, cells):
        """Planks with rope rails over water, west to east (props 'deck' 2 x 3, 'deckl' and 'deckr' 1 x 3); walk on it at floor height."""
        run = sorted(cells); y = run[0][1]; W = tuple(self.ts.prim.metatiles[0x12b][:4])
        for n, (x, _) in enumerate(run):
            l, r = (x - 1, y) not in cells, (x + 1, y) not in cells
            img = self.ts.props['deckl' if l else 'deckr' if r else 'deck'][0]; ox = 0 if l or r else x % 2 * 16
            for j in (-1, 0, 1):
                q = (x, y + j); im = img.crop((ox, (j + 1) * 16, ox + 16, (j + 1) * 16 + 16))
                assert self.lv[y + j][x] == 0 or j, 'bridge on land %s' % ((x, y),)
                if self.lv[y + j][x]: continue
                if q not in self.P: self.A[q] = self.ts.attr_of(0x12b); self.B[q] = W
                self.top(*q, im)
            self.A[x, y] = 0x20000000; self.col[y][x] = 0; self.el[y][x] = 3; self.over[x, y] = 'bridge'

    def _simple(self, x, y):
        """Can this floor tile be blocked without cutting the way?"""
        ring = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
        f = [self.walk(x + i, y + j) and self.el[y + j][x + i] in (self.el[y][x], 0) for i, j in ring]
        if sum(f) < 3: return False
        # floor sides must stay joined around the tile
        runs = sum(1 for i in range(8) if f[i] and not f[i - 1])
        side = [i for i in (0, 2, 4, 6) if f[i]]
        return runs == 1 and len(side) >= 1

    def litter(self, names, much, seed=1):
        """Flat bits on the floor (moss, pebbles, cracks), kept apart."""
        r = random.Random(seed); got = []
        for x, y in r.sample(list(self.cells()), self.w * self.h):
            if len(got) >= much: break
            img, kinds = self.ts.props[r.choice(names)]; box = [(x + i, y + j) for j in range(len(kinds)) for i in range(len(kinds[0]))]
            if all(self.inside(*q) and self.T[q[1]][q[0]] in (FLOOR, 0x2d9) and q not in self.B and q not in self.over and q not in self.shade and not self.col[q[1]][q[0]] and not any(abs(q[0] * 16 + 8 - a) < rx + 9 and abs(q[1] * 16 + 8 - b) < ry + 9 for a, b, rx, ry, _ in self.glow) for q in box) and all(abs(x - a) + abs(y - b) > 3 for a, b in got):
                got.append((x, y))
                for i, q in enumerate(box): n = len(kinds[0]); self.paint(*q, img.crop((i % n * 16, i // n * 16, i % n * 16 + 16, i // n * 16 + 16)))

    def rubble(self, much=.5, big=.45, scatter=.012, extra=None, seed=None):
        """Rocks in loose groups along the walls, never in rows. extra: {prop name: chance} for more small props."""
        r = random.Random(seed or self.rng.random()); ph = [r.uniform(0, 6.3) for _ in range(3)]
        busy = lambda q: q in self.keep or q in self.over or q in self.nop or q in self.shore
        ok = lambda q: self.walk(*q) and self.el[q[1]][q[0]] in (3, 4) and not busy(q) and self.bare[q[1]][q[0]] in self.STAND
        def rank(q):
            x, y = q
            return (sum(self.col[y + j][x + i] and (x + i, y + j) not in self.over for i in (-1, 0, 1) for j in (-1, 0, 1)), math.sin(x * .45 + ph[0]) + math.sin(y * .55 + ph[1]) + math.sin((x - y) * .33 + ph[2]))
        rocks = [n for n in self.ts.props if n.startswith('rocks')]; cells = [q for q in self.cells() if ok(q)]; near = set(); last = None
        r.shuffle(cells)
        for size in (4, 2, 1):
            pool = [n for n in rocks if sum(k == '#' for w in self.ts.props[n][1] for k in w) in ((3, 4, 5, 6) if size == 4 else (size,))]
            for q in sorted(cells, key=lambda q: -rank(q)[0]):
                wall, n = rank(q)
                go = wall >= 2 and n > 1.6 - much * 2.6 and r.random() < {4: .3, 2: .22, 1: .55}[size] or size == 1 and r.random() < scatter
                if not go: continue
                if size == 1 and extra and r.random() < sum(extra.values()) * 1.6:
                    name = r.choices(list(extra), list(extra.values()))[0]
                    if ok(q) and q not in near and self._simple(*q): self.prop(name, *q); near |= {(q[0] + i, q[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
                    continue
                name = r.choice([p for p in pool if p != last] or pool); kinds = self.ts.props[name][1]
                box = [(q[0] + i, q[1] + j) for j, w in enumerate(kinds) for i, k in enumerate(w) if k == '#']
                if not all(self.inside(*b) and ok(b) and b not in near for b in box): continue
                done = []
                for b in box:                                             # block one by one; take back if it would cut a way
                    if not self._simple(*b): break
                    self.col[b[1]][b[0]] = 1; done.append(b)
                for b in done: self.col[b[1]][b[0]] = 0
                if len(done) < len(box): continue
                last = name; self.prop(name, *q)
                for b in box: near |= {(b[0] + i, b[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    STAND = {0x281, 0x2d0, 0x2d1, 0x2d2, 0x2d3, 0x2d4, 0x2d8, 0x2d9, 0x2da, 0x2db, 0x2dc, 0x2e0, 0x2e1, 0x2e2}

    def blocks(self):
        return [[t | c << 10 | e << 12 for t, c, e in zip(a, b, d)] for a, b, d in zip(self.T, self.col, self.el)]


# ------------------------------------------------------------------ checks
SETS = ('Cave_Frlg', 'RockTunnel', 'CeruleanCave', 'SeafoamIslands', 'MtEmber', 'NavelRock_Frlg', 'DiglettsCave')
_pairs = []
_same = {0x2d9: 0x281, 0x287: 0x281, 0x2cf: 0x291, 0x2d7: 0x289, 0x282: 0x281, 0x283: 0x281, 0x29f: 0x281, 0x2a7: 0x281, 0x285: 0x281, 0x286: 0x281, 0x2af: 0x281, 0x2c0: 0x281, 0x297: 0x281, 0x296: 0x281,
         0x28f: 0x299, 0x28e: 0x281, 0x284: 0x299, 0x309: 0x299, 0x30f: 0x292, 0x2cd: 0x281, 0x30b: 0x289, 0x308: 0x2d0, 0x30a: 0x2d2, 0x2f6: 0x281, 0x2f7: 0x281, 0x2ee: 0x299, 0x2ef: 0x299, 0x294: 0x299, 0x293: 0x299, 0x295: 0x299}
for _t in (0x2f3, 0x2f4, 0x2f5, 0x2f8, 0x2f9, 0x2fb, 0x2fc, 0x2fd, 0x300, 0x301, 0x303, 0x304, 0x305, 0x2d5, 0x2d6, 0x2dd, 0x2de): _same[_t] = 0x281
def norm(t): return _same.get(t, t)


def pairs():
    if not _pairs:
        V, H = set(), set()
        for l in maptool.layouts().values():
            if l.get('primary_tileset') != PRIM or l['secondary_tileset'][9:] not in SETS: continue
            b = maptool.read_blocks(l); cer = l['secondary_tileset'].endswith('CeruleanCave')
            nn = lambda v: norm({0x2f3: 0x2d0, 0x2f4: 0x2d1, 0x2f5: 0x2d2}.get(v & 0x3ff, v & 0x3ff) if cer else v & 0x3ff)
            for y, r in enumerate(b):
                for x, v in enumerate(r):
                    if y + 1 < len(b): V.add((nn(v), nn(b[y + 1][x])))
                    if x + 1 < len(r): H.add((nn(v), nn(r[x + 1])))
        # joins the real maps do not happen to use but which are made of the same parts:
        flat = {0x281, 0x2d0, 0x2d1, 0x2d2, 0x2d3, 0x2d4, 0x2d8, 0x2da, 0x2db, 0x2dc, 0x2e0, 0x2e1, 0x2e2, 0x2fa}
        _pairs.extend([V, H, flat])
    return _pairs


def odd_pairs(c):
    """Tile pairs never seen in FRLG's caves (before props)."""
    V, H, flat = pairs(); out = []
    k = lambda x, y: norm(c.bare[y][x])
    for x, y in c.cells():
        for i, j, S in ((0, 1, V), (1, 0, H)):
            if x + i < c.w and y + j < c.h:
                a, b = k(x, y), k(x + i, y + j)
                if (a, b) not in S and not (a in flat and b in flat): out.append((x, y, 'V' if j else 'H', '%x' % a, '%x' % b))
    return out


def reach(c, start, blocked=(), surf=False):
    """Tiles you can walk to. Heights: 3 and 4 only meet through 0 (stairs)."""
    seen, todo = {start}, deque([start])
    while todo:
        x, y = todo.popleft(); e = c.el[y][x]
        for i, j in W4:
            q = (x + i, y + j)
            if not c.walk(*q) or q in seen or q in blocked: continue
            f = c.el[q[1]][q[0]]
            if (f == 1) != (e == 1):
                if not surf or 3 not in (e, f): continue
            elif e and f and e != f: continue
            seen.add(q); todo.append(q)
    return seen


def picture(name, path, scale=1, people=True, coords=False):
    m = json.load(open('data/maps/%s/map.json' % name)); lay = maptool.layouts()[m['layout']]
    v = View(src(lay['primary_tileset']), src(lay['secondary_tileset'])); b = maptool.read_blocks(lay); c = {}
    im = Image.new('RGBA', (lay['width'] * 16, lay['height'] * 16), 'black')
    for y, r in enumerate(b):
        for x, t in enumerate(r):
            t &= 0x3ff
            if t not in c: c[t] = Image.new('RGBA', (16, 16), 'black'); c[t].alpha_composite(v.layer(t, 0)); c[t].alpha_composite(v.layer(t, 1))
            im.paste(c[t], (x * 16, y * 16))
    im = im.resize((im.width * scale, im.height * scale), 0); d = ImageDraw.Draw(im); s = 16 * scale
    if people:
        for lst, col in ((m['object_events'], None), (m['bg_events'], 'purple'), (m['warp_events'], 'white')):
            for o in lst:
                k = col or ('yellow' if 'ITEM_BALL' in o['graphics_id'] else 'lime' if o['script'].startswith('EventScript_') else 'orange' if o['trainer_type'] == 'TRAINER_TYPE_NONE' else 'red')
                if col == 'purple' and o['type'] != 'hidden_item': k = 'cyan'
                d.ellipse([o['x'] * s + s * .25, o['y'] * s + s * .25, o['x'] * s + s * .75, o['y'] * s + s * .75], fill=k, outline='black')
    if coords:
        for x in range(0, lay['width'], 5): d.line((x * s, 0, x * s, im.height), fill=(255, 255, 0, 90)); d.text((x * s + 2, 0), str(x), fill='red')
        for y in range(0, lay['height'], 5): d.line((0, y * s, im.width, y * s), fill=(255, 255, 0, 90)); d.text((0, y * s + 1), str(y), fill='red')
    im.convert('RGB').save(path)


# ------------------------------------------------------------------ pixel art (own drawings). Light comes from the top left.
# A ramp is a list of colours from dark to light; its first colour is the outline.
def _noise(seed, step=4):
    r = random.Random(seed); n = 16 // step; g = [[r.uniform(-1, 1) for _ in range(n)] for _ in range(n)]
    def at(x, y):
        u, v = x / step, y / step; i, j = int(u), int(v); fu, fv = u - i, v - j; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        G = lambda a, b: g[b % n][a % n]
        return (G(i, j) * (1 - fu) + G(i + 1, j) * fu) * (1 - fv) + (G(i, j + 1) * (1 - fu) + G(i + 1, j + 1) * fu) * fv
    return [[at(x, y) for x in range(16)] for y in range(16)]
NOISE, NOISE2 = _noise(3), _noise(8)


def edge_field(key, G):
    """Distance to the edge of an area for every pixel of a cell, and the direction into the area. key: the 3 x 3 cells around, True = inside.
    Corners are cut round and the line wavers a little."""
    S = lambda a, b: 1 if key[max(0, min(2, b)) * 3 + max(0, min(2, a))] else -1
    m = {}
    for y in range(-8, 24):
        for x in range(-8, 24):
            gx, gy = x + 8.5, y + 8.5; a, b = int(gx // 16), int(gy // 16); u, v = gx % 16 / 16, gy % 16 / 16
            A, B, C, D = S(a, b), S(a + 1, b), S(a, b + 1), S(a + 1, b + 1); f = (A * (1 - u) + B * u) * (1 - v) + (C * (1 - u) + D * u) * v
            g = math.hypot(((B - A) * (1 - v) + (D - C) * v) / 16, ((C - A) * (1 - u) + (D - B) * u) / 16)
            m[x, y] = f / max(g, .06) + NOISE[y % 16][x % 16] * G.rough - G.inset > 0
    m = {q: v if sum(m.get((q[0] + i, q[1] + j), v) == v for i, j in W4) >= 2 else not v for q, v in m.items()}            # no stray dots
    out = []
    for y in range(16):
        for x in range(16):
            here = m[x, y]; best = (81, 0, 0)
            for j in range(-8, 9):
                for i in range(-8, 9):
                    q = i * i + j * j
                    if q < best[0] and m[x + i, y + j] != here: best = (q, i, j)
            d = math.sqrt(best[0]) - .5; vx = vy = 0
            for j in range(-7, 8):
                for i in range(-7, 8):
                    if m.get((x + i, y + j), here): vx += i; vy += j
            n = max(1, math.hypot(vx, vy)); out.append((d if here else -d, vx / n, vy / n))
    return out


def box_field(key):
    """Distance to the edge with square corners. key: the 3 x 3 cells around, True = inside."""
    out = []
    for y in range(16):
        for x in range(16):
            d, n = 9, (0, 0)
            for i, (a, b) in enumerate((a, b) for b in (-1, 0, 1) for a in (-1, 0, 1)):
                if key[i]: continue
                dx = (x + .5 if a < 0 else 15.5 - x if a > 0 else 0); dy = (y + .5 if b < 0 else 15.5 - y if b > 0 else 0)
                q = max(dx, dy) if a and b else dx + dy
                if q < d: d = q; n = (-a, 0) if dx >= dy and a else (0, -b)
            out.append((d, n[0], n[1]))
    return out


class Ground:
    def __init__(self, paint, variants=(0,), rough=1.2, inset=2.2, square=False, wet=False):
        self.paint, self.variants, self.rough, self.inset, self.square, self.wet, self.cache = paint, variants, rough, inset, square, wet, {}


def specks(seed, n, long=(1, 4), up=.0):
    """16 x 16 sheet of little strokes that wraps round: 0 = base, 1 = light, 2 = dark."""
    r = random.Random(seed); t = [[0] * 16 for _ in range(16)]
    for k in range(n):
        x, y, v = r.randrange(16), r.randrange(16), 1 + k % 2
        for i in range(r.randint(*long)): t[y % 16][(x + i) % 16] = v
        if v == 2: t[(y - 1) % 16][x] = t[(y - 1) % 16][x] or 1
    return t


def shore(E, W, foam):
    """Lake bank. E: earth ramp dark to light; W: water in the shade; foam: light water."""
    def paint(d, nx, ny, x, y, v):
        o = nx * .55 + ny * .83
        if o > .05:                                                     # north and west: we look at the bank, its shade falls on the water
            h = 3.2 + 2.4 * max(0, ny)
            if d < 1: return E[-1]
            if d < h: return E[1 + (NOISE2[y][x] > .1) + (d < 2.2 and NOISE[y][x] > 0)]
            if d < h + 1: return E[0]
            if d < h + 3: return W
        else:                                                           # south and east: wet edge and a line of foam
            if d < 1: return E[-1]
            if d < 2: return E[2]
            if d < 3: return E[1]
            if d < 4 and NOISE2[(y + 3) % 16][(x * 2) % 16] > -.35: return foam
        return None
    return Ground(paint, rough=.9, inset=.6)


def dirt(D, n=3):
    """Shallow dug-out pit. D: dark to light, 5 colours."""
    T = [specks(20 + k, 7 + 2 * k, (1, 3)) for k in range(n)]
    def paint(d, nx, ny, x, y, v):
        if d < 0: return None
        o = nx * .55 + ny * .83
        if o > .02:
            if d < 1: return D[4]
            if d < 3 + 2.2 * max(0, ny): return D[0]
            if d < 5 + 2.2 * max(0, ny): return D[1]
        else:
            if d < 1: return D[4]
            if d < 2.2: return D[3]
        if v == 1:                                                      # spade cuts
            for a, b in ((3, 4), (9, 10)):
                if y == b and a <= x < a + 5: return D[0]
                if y == b + 1 and a <= x < a + 5: return D[3]
                if y == b - 1 and a + 1 <= x < a + 4: return D[1]
        if v == 2:                                                      # pebbles
            for a, b in ((4, 11), (11, 4), (12, 5)):
                if (x, y) in ((a, b), (a + 1, b)): return D[4]
                if (x, y) in ((a, b + 1), (a + 1, b + 1), (a + 2, b)): return D[0]
        return {0: D[2], 1: D[3], 2: D[1]}[T[v % n][y][x]]
    return Ground(paint, variants=(0, 0, 0, 1, 2), rough=2.2, inset=2.4)


def sandy(D):
    """Blown sand with soft waves. D: 5 colours."""
    def paint(d, nx, ny, x, y, v):
        if d < 0: return None
        o = nx * .55 + ny * .83
        if d < 1.2: return D[4] if o > 0 else D[0]
        if d < 2.4 and o < 0: return D[1]
        if d < 3.2 and NOISE2[y][x] > .1: return D[2 if o > 0 else 1]
        w = math.sin((y + 1.5 * math.sin(x * math.pi / 8)) * math.pi / 4)
        n = (NOISE, NOISE2, NOISE)[v][y if v < 2 else 15 - y][x]
        return D[4] if w > .9 and n > .1 else D[1] if w < -.9 and n > -.05 else D[3] if w > .35 else D[2]
    return Ground(paint, variants=(0, 0, 1, 2), rough=2.8, inset=3)


def algae(D):
    """Seaweed carpet: small leaves, ragged edge. D: 4 colours."""
    T = specks(31, 26, (1, 3))
    def paint(d, nx, ny, x, y, v):
        d += [0, .9, 1.7, .4, 1.2, 2.1, .2, 1.4][(x * 3 + y * 5) % 8] - 1
        if d < 0: return None
        o = nx * .55 + ny * .83
        if d < 1.4: return D[0] if o < 0 else D[3]
        if d < 2.6 and o < 0: return D[1]
        return {0: D[2], 1: D[3], 2: D[1]}[T[y][(x + 5 * v) % 16]]
    return Ground(paint, variants=(0, 1), rough=3.2, inset=3.2)


def puddle(K, W):
    """Still water a finger deep. K: stone rim (dark, light); W: dark, mid, light, glint."""
    def paint(d, nx, ny, x, y, v):
        if d < 0: return None
        o = nx * .55 + ny * .83
        if d < 1: return K[0] if o > 0 else K[1]
        if d < 2: return W[0] if o > 0 else K[0]
        if d < 4 and o > 0: return W[0]
        if d < 3.2 and o <= 0: return W[2]
        for a, b, n in {0: (), 1: ((3, 5, 5), (10, 11, 3)), 2: ((8, 4, 4), (2, 12, 4))}[v]:
            if y == b and a <= x < a + n: return W[3]
            if y == b + 1 and a + 1 <= x < a + n + 1: return W[2]
        return W[1]
    return Ground(paint, variants=(0, 1, 2), rough=2.1, inset=2.8, wet=True)


def flags(S, F):
    """Worn flagstones with a carved border and sand blown over the edge. S: 6 stone colours dark to light; F: floor colour lookup."""
    slabs = [(0, 0, 18, 13), (18, 0, 14, 13), (0, 13, 11, 19), (11, 13, 21, 9), (11, 22, 12, 10), (23, 22, 9, 10)]
    G = {}
    for k, (a, b, w, h) in enumerate(slabs):
        for y in range(h):
            for x in range(w):
                c = 4 if k % 3 else 3
                if x == w - 1 or y == h - 1: c = 2
                elif x == 0 or y == 0: c = 5 if c == 4 else 4
                G[a + x, b + y] = c
    r = random.Random(5)
    for _ in range(26): G[r.randrange(32), r.randrange(32)] = 3
    cr = {}
    def crack(pts, v):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0))
            for i in range(n + 1): q = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)); cr[q + (v,)] = 1; cr.setdefault((q[0], q[1] + 1, v), 5)
    crack([(2, 3), (6, 6), (7, 10), (12, 12)], 1); crack([(7, 10), (4, 13)], 1); crack([(13, 1), (10, 5), (11, 9)], 2)
    def paint(d, nx, ny, x, y, vv):
        v, px, py = vv; o = nx * .55 + ny * .83
        along = y if nx else x
        if d < 9 and v in (3, 4):                                       # drifted sand
            if d < (h := (11 if v == 3 else 8.5) * math.sin(math.pi * (along + .5) / 16) ** .45 + NOISE2[y][x] * 1.6 - 1.4): return None if d < h - 1.3 else F
        if d < 1: return S[1]
        if d < 2: return S[5] if o > 0 else S[2]
        if d < 5:
            m = (along + 4) % 8
            if m in (3, 4) and 3 <= d < 4 or m == (3 if d < 3 else 4) and d < 5 and False: return S[1]
            return S[4] if d < 4 else S[3]
        if d < 6: return S[1] if o > 0 else S[2]
        if (x, y, v) in cr: return S[cr[x, y, v]]
        return S[G[px * 16 + x, py * 16 + y]]
    return Ground(paint, variants=(0, 0, 0, 0, 0, 1, 2, 3, 3, 4, 4), square=True)


# ------------------------------------------------ drawing helpers
def canvas(tw, th, extra=0):
    im = Image.new('RGBA', (tw * 16, th * 16)); return im, ImageDraw.Draw(im)
def solid(tw, th, k='#'): return [k * tw] * th
def fitted(im, k='#'):
    """Blocks only where there is something to see."""
    n = lambda x, y: sum(p[3] > 0 for p in im.crop((x, y, x + 16, y + 16)).getdata())
    return im, [''.join(k if n(x, y) > 14 else '.' if n(x, y) else ' ' for x in range(0, im.width, 16)) for y in range(0, im.height, 16)]
def pick(R, l, lo=1):
    """Light -1..1 to a ramp colour."""
    n = len(R) - lo; return R[lo + max(0, min(n - 1, int((l + .55) / 1.5 * n)))]


def ell(im, cx, cy, rx, ry, R, keep=None, bias=0, tex=0):
    """Shaded ball or egg."""
    for y in range(max(0, int(cy - ry)), min(im.height, int(cy + ry) + 2)):
        for x in range(max(0, int(cx - rx)), min(im.width, int(cx + rx) + 2)):
            u, v = (x - cx) / rx, (y - cy) / ry; q = u * u + v * v
            if q > 1 or keep and not keep(x, y): continue
            im.putpixel((x, y), tuple(pick(R, -.5 * u - .62 * v + .6 * math.sqrt(1 - q) + bias + tex * NOISE2[y % 16][x % 16])) + (255,))


def tube(im, x0, x1, y0, y1, R, tex=0, bias=0):
    """Upright column, lit from the left."""
    for x in range(x0, x1 + 1):
        u = (x - (x0 + x1) / 2) / ((x1 - x0 + 1) / 2)
        for y in range(y0, y1 + 1): im.putpixel((x, y), tuple(pick(R, -.75 * u + .55 * math.sqrt(max(0, 1 - u * u)) - .12 + bias + tex * NOISE2[y % 16][x % 16])) + (255,))


def line(im, pts, R, w=2):
    """Round bar: light on top/left, dark below/right."""
    d = ImageDraw.Draw(im)
    if w > 2: d.line([(x + 1, y + 1) for x, y in pts], fill=R[1])
    d.line([(x + (w > 1), y) for x, y in pts], fill=R[2]); d.line(pts, fill=R[3])


def rim(im, R, soft=True):
    """Outline in the darkest colour, one step lighter where the light falls."""
    o = im.copy(); w, h = im.size; a, b = im.load(), o.load()
    for y in range(h):
        for x in range(w):
            if a[x, y][3]: continue
            n = [(i, j) for i, j in ((1, 0), (0, 1), (-1, 0), (0, -1)) if 0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3]]
            if n: b[x, y] = tuple(R[1] if soft and all(q in ((1, 0), (0, 1)) for q in n) else R[0]) + (255,)
    return o


def box(im, x, y, w, top, front, R, joints=()):
    """Wooden or stone block: lit top, darker front."""
    d = ImageDraw.Draw(im); n = len(R) - 1
    d.rectangle((x, y, x + w - 1, y + top - 1), fill=R[n - 1]); d.line((x, y, x + w - 1, y), fill=R[n]); d.line((x, y, x, y + top - 1), fill=R[n]); d.line((x + w - 1, y + 1, x + w - 1, y + top - 1), fill=R[n - 2])
    d.rectangle((x, y + top, x + w - 1, y + top + front - 1), fill=R[n - 2]); d.line((x, y + top, x + w - 1, y + top), fill=R[1]); d.line((x + w - 1, y + top, x + w - 1, y + top + front - 1), fill=R[1]); d.line((x, y + top + front - 1, x + w - 1, y + top + front - 1), fill=R[1])


# ------------------------------------------------ rocks: groups made of the set's own boulders, off the grid
def rock_props(view):
    big, small = view.layer(0x282, 1), view.layer(0x283, 1)
    def group(tw, th, items):
        im = Image.new('RGBA', (tw * 16, th * 16))
        for k, x, y in sorted(items, key=lambda i: i[2] + (2 if i[0] == 'b' else 0)):
            p = big if k == 'b' else small; q = Image.new('RGBA', im.size); q.paste(p, (x, y)); im.alpha_composite(q)
        return im
    out = {'rocks1a': (big, ['#']), 'rocks1b': (small, ['#']),                 # pieces sit on half tiles, so groups cost no new graphics
           'rocks2a': (group(2, 1, [('b', 0, 0), ('s', 16, 0)]), ['##']), 'rocks2b': (group(2, 2, [('s', 0, 0), ('b', 8, 16)]), ['# ', '##']), 'rocks2c': (group(1, 2, [('b', 0, 0), ('s', 0, 16)]), ['#', '#']),
           'rocks4a': (group(2, 2, [('b', 8, 0), ('b', 0, 16), ('s', 16, 16)]), ['##', '##']), 'rocks4b': (group(2, 2, [('s', 0, 0), ('b', 16, 8), ('b', 0, 16)]), ['##', '##']),
           'rocks4c': (group(3, 2, [('b', 8, 0), ('s', 24, 8), ('b', 8, 16)]), ['###', '###'])}
    peb = Image.new('RGBA', (16, 16)); cols = sorted({p[:3] for p in big.getdata() if p[3]}, key=sum); R = [cols[0], cols[len(cols) // 3], cols[-2], cols[-1]]
    for x, y, r in ((4, 6, 1.7), (10, 10, 2.1), (12, 4, 1.2)): ell(peb, x, y, r, r * .8, R)
    out['pebbles'] = (rim(peb, R), ['.'])
    return out


# ------------------------------------------------ parts every cave has
def hole(K):
    """Way down: a stone-lipped hole with a ladder."""
    im, d = canvas(1, 1); d.ellipse((0, 1, 15, 15), fill=K[2]); d.arc((0, 1, 15, 15), 150, 300, fill=K[4]); d.arc((0, 1, 15, 15), 330, 130, fill=K[1]); d.ellipse((2, 3, 13, 13), fill=K[1]); d.ellipse((2, 4, 13, 13), fill=K[0])
    L = [(88, 56, 40), (168, 112, 56), (232, 192, 112)]
    for x in (5, 10): d.line((x, 3, x, 12), fill=L[2] if x == 5 else L[1]); d.point((x, 11), fill=L[0]); d.point((x, 12), fill=L[0])
    for y, c in ((5, L[2]), (8, L[1]), (11, L[0])): d.line((6, y, 9, y), fill=c)
    return im


def ladder(W):
    """Wooden ladder leaning on a wall, 1 x 2."""
    im, d = canvas(1, 2)
    for y in range(4, 29, 4): d.rectangle((4, y, 11, y + 1), fill=W[3]); d.line((4, y, 11, y), fill=W[4]); d.line((4, y + 2, 11, y + 2), fill=W[0])
    for x in (2, 11): d.rectangle((x, 1, x + 2, 29), fill=W[2]); d.line((x, 1, x, 29), fill=W[4] if x == 2 else W[3]); d.line((x + 2, 1, x + 2, 29), fill=W[1]); d.line((x, 0, x + 1, 0), fill=W[4]); d.line((x, 30, x + 2, 30), fill=W[0])
    return im


def mouth(K):
    """Dark doorway in a wall."""
    im, d = canvas(1, 1); d.rectangle((1, 6, 14, 15), fill=K[1]); d.ellipse((1, 0, 14, 13), fill=K[1]); d.rectangle((3, 7, 12, 15), fill=K[0]); d.ellipse((3, 2, 12, 12), fill=K[0])
    d.line([(1, 14), (1, 6), (4, 1), (7, 0)], fill=K[3]); d.line((13, 6, 13, 15), fill=K[2]); d.line((4, 15, 11, 15), fill=K[1])
    return im


def arch(K):
    """Shadow at the top of a waterfall."""
    im, d = canvas(1, 1)
    for x in range(16): h = [5, 4, 4, 3, 3, 4, 5, 5, 4, 3, 3, 4, 4, 5, 6, 5][x]; d.line((x, 16 - h, x, 15), fill=K[0]); d.point((x, 15 - h), fill=K[1])
    return im


def steps(R):
    """Rock steps, 4 tiles: left end, middle, right end, single. R: ramp dark to light."""
    im, d = canvas(4, 1); n = len(R)
    for k in range(4):
        x0 = k * 16; a, b = x0 + (3 if k in (0, 3) else 0), x0 + (12 if k in (2, 3) else 15)
        for s in range(4):
            y = s * 4; d.line((a, y, b, y), fill=R[n - 1]); d.line((a, y + 1, b, y + 1), fill=R[n - 2] if s else R[n - 1]); d.line((a, y + 2, b, y + 2), fill=R[2]); d.line((a, y + 3, b, y + 3), fill=R[1])
            for i in range(a + 2 + (s * 5) % 7, b, 9): d.point((i, y + 1), fill=R[n - 3]); d.point((i, y + 2), fill=R[1])
        if k in (0, 3): d.rectangle((x0, 0, x0 + 2, 15), fill=R[2]); d.line((x0, 0, x0, 15), fill=R[n - 2]); d.line((x0 + 2, 0, x0 + 2, 15), fill=R[0])
        if k in (2, 3): d.rectangle((x0 + 13, 0, x0 + 15, 15), fill=R[2]); d.line((x0 + 13, 0, x0 + 13, 15), fill=R[0]); d.line((x0 + 15, 0, x0 + 15, 15), fill=R[1]); d.line((x0 + 14, 0, x0 + 14, 2), fill=R[n - 2])
    return im


def opening(floor, K, sun):
    """Cave mouth seen from inside, 3 x 2: daylight on the floor (upper row), the gap itself (lower row). sun: 3 colours, bright first."""
    im = Image.new('RGBA', (48, 32)); r = random.Random(2)
    for y in range(32):
        for x in range(48):
            u = abs(x - 23.5)
            if y < 16:
                w = 13 + y * .3; q = (u / w) ** 2 * .75 + ((16 - y) / 15.5) ** 2               # pool of light
                if u < w and q < 1 and not (q > .8 and (x + y) % 2): im.putpixel((x, y), mixc(floor.getpixel((x % 16, y)), sun[1], .62 if q < .32 else .4 if q < .62 else .2) + (255,))
            else:
                j = y - 16; w = 15 - 3.2 * min(1, j / 5) - (NOISE[j][x % 16] > .3)
                if u < w - 3: im.putpixel((x, y), tuple(sun[0] if j > 5 or u < w - 7 and j > 1 else sun[1]) + (255,))
                elif u < w - 2: im.putpixel((x, y), tuple(sun[2]) + (255,))
                elif u < w: im.putpixel((x, y), tuple(K[0] if x > 24 else K[1]) + (255,))
                elif u < w + 1.5: im.putpixel((x, y), tuple(K[4] if x > 24 else K[2]) + (255,))
    return im


def signpost(W):
    im, d = canvas(1, 1)
    tube(im, 7, 8, 9, 14, W); d.rectangle((2, 2, 13, 9), fill=W[3]); d.line((2, 2, 13, 2), fill=W[4]); d.line((2, 9, 13, 9), fill=W[1]); d.line((13, 3, 13, 9), fill=W[2])
    for y, a, b in ((4, 4, 11), (6, 4, 9)): d.line((a, y, b, y), fill=W[1])
    return rim(im, W)


# ------------------------------------------------ sea grotto
def tidepool(K, W, E, view, n=1, seed=0, weed=None, star=None):
    """Rock pool: an uneven hollow full of sea water with boulders on one side. K rock ramp, W water, E earth ramp."""
    im, d = canvas(n, n); S = n * 16; r = random.Random(seed); c = S / 2 - .5; ph = [r.uniform(0, 6.3) for _ in range(4)]
    def inside(x, y):
        a = math.atan2(y - c, x - c); return math.hypot((x - c) / (S * .47), (y - c) / (S * .40)) < 1 + .13 * math.sin(2 * a + ph[0]) + .1 * math.sin(3 * a + ph[1]) + .06 * math.sin(5 * a + ph[2]) - .12
    m = [[inside(x, y) for x in range(S)] for y in range(S)]
    far = lambda x, y, i, j, k: all(0 <= x + i * q < S and 0 <= y + j * q < S and m[y + j * q][x + i * q] for q in range(1, k + 1))
    for y in range(S):
        for x in range(S):
            if m[y][x]:
                up = next((q for q in range(1, 9) if y - q < 0 or not m[y - q][x]), 9); le = next((q for q in range(1, 9) if x - q < 0 or not m[y][x - q]), 9); dn = next((q for q in range(1, 9) if y + q >= S or not m[y + q][x]), 9); ri = next((q for q in range(1, 9) if x + q >= S or not m[y][x + q]), 9)
                u = min(up, le + 1); v = min(dn, ri); b = 2 * n - 1
                c_ = E[1] if u <= b and u < v + 2 else E[0] if u == b + 1 and u < v + 2 else W[0] if u <= b + 2 + n else W[3] if v == 1 else W[2] if v == 2 else W[1]
                im.putpixel((x, y), tuple(c_) + (255,))
    im = rim(im, [E[2], E[4]], True); d = ImageDraw.Draw(im)
    if n > 1:
        for x, y, l in ((12, 15, 5), (17, 20, 4), (15, 13, 2)): d.line((x, y, x + l, y), fill=W[3])
        for x, y in ((21, 17), (23, 15)): d.line((x, y + 3, x + 1, y), fill=weed[1]) if weed else 0; d.line((x + 1, y + 3, x + 3, y + 1), fill=weed[2]) if weed else 0
        if star: t = shell(star, 1).resize((9, 9), 0); im.alpha_composite(t, (9, 18))
        big, small = view.layer(0x282, 1), view.layer(0x283, 1)
        for p, x, y in ([(small, 17, 1), (big, 16, 15)] if seed % 2 else [(big, -1, 0), (small, 0, 15)]): q = Image.new('RGBA', im.size); q.paste(p, (x, y)); im.alpha_composite(q)
    else:
        d.line((7, 8, 9, 8), fill=W[3])
        for x, y, z in ((3, 11, 2.2), (12, 5, 1.8), (13, 11, 1.5)): t = Image.new('RGBA', im.size); ell(t, x, y, z, z * .85, K); im.alpha_composite(rim(t, K))
    return im


def coral(C, kind=0):
    """C: 5 colours. 0 staghorn, 1 fan, 2 tubes, 3 brain."""
    im, d = canvas(1, 1)
    if kind == 0:
        for b in ([(8, 14), (8, 9), (5, 6), (5, 3)], [(8, 11), (11, 8), (12, 4)], [(5, 6), (2, 4)], [(11, 8), (14, 7)], [(8, 9), (9, 5), (8, 2)]): line(im, b, C, 3)
        for q in ((5, 2), (12, 3), (2, 3), (14, 6), (8, 1)): d.point(q, fill=C[4])
    elif kind == 1:
        d.line((8, 10, 8, 14), fill=C[1], width=2)
        for y in range(1, 12):
            for x in range(1, 15):
                u, v = (x - 7.5) / 6.8, (y - 11) / 10
                if u * u + v * v < 1 + .12 * math.sin(x * 2.1):
                    a = int(math.degrees(math.atan2(-v * 10, u * 6.8)) // 11); im.putpixel((x, y), tuple(C[1] if a % 3 == 0 else C[3] if x + y < 13 else C[2]) + (255,))
    elif kind == 2:
        for x, y in ((9, 3), (3, 6), (12, 8), (7, 8)): tube(im, x - 1, x + 2, y + 1, 14 if x != 12 else 13, C); d.line((x - 1, y, x + 2, y), fill=C[4]); d.line((x, y + 1, x + 1, y + 1), fill=C[0])
    else:
        ell(im, 7.5, 8.5, 6.6, 5.6, C)
        for y in range(3, 14):
            for x in range(1, 15):
                if im.getpixel((x, y))[3] and math.sin(x * 1.1 + 1.6 * math.sin(y * .9)) > .72: im.putpixel((x, y), tuple(C[1]) + (255,))
    return rim(im, C)


def shell(C, kind=0):
    im, d = canvas(1, 1)
    if kind == 0:
        for y in range(5, 12):
            for x in range(3, 13):
                u, v = (x - 7.5) / 4.8, (y - 11) / 6.2
                if u * u + v * v < 1: im.putpixel((x, y), tuple(C[1] if int(math.degrees(math.atan2(-v, u)) // 18) % 2 == 0 and v < -.25 else C[3] if x < 8 else C[2]) + (255,))
        d.line((7, 12, 8, 12), fill=C[1])
    else:
        for i in range(5): a = -1.57 + i * 1.257; line(im, [(7.5, 8.5), (7.5 + math.cos(a) * 5, 8.5 + math.sin(a) * 5)], C, 3)
        d.point([(7, 8), (6, 7), (8, 6)], fill=C[4])
    return rim(im, C)


def rowboat(W):
    im, d = canvas(3, 2); d.polygon([(1, 11), (7, 5), (39, 5), (46, 11), (41, 26), (37, 28), (11, 28), (7, 26)], fill=W[2])
    d.polygon([(4, 12), (9, 8), (38, 8), (43, 12), (39, 18), (8, 18)], fill=W[1]); d.polygon([(8, 14), (11, 11), (37, 11), (40, 14), (37, 18), (10, 18)], fill=W[0])
    for y, c in ((20, W[3]), (24, W[3])): d.line((6 + (y - 18) // 3, y, 42 - (y - 18) // 3, y), fill=c); d.line((6 + (y - 17) // 3, y + 2, 42 - (y - 17) // 3, y + 2), fill=W[1])
    d.line([(1, 11), (7, 5), (39, 5), (46, 11)], fill=W[4]); d.line([(1, 12), (7, 6), (39, 6), (46, 12)], fill=W[3]); d.line([(4, 18), (43, 18)], fill=W[4]); d.line([(4, 19), (43, 19)], fill=W[3])
    for x in (13, 23, 33): d.rectangle((x, 9, x + 3, 17), fill=W[3]); d.line((x, 9, x, 17), fill=W[4]); d.line((x + 3, 9, x + 3, 17), fill=W[1])
    d.line((21, 2, 43, 22), fill=W[1], width=3); d.line((20, 2, 42, 22), fill=W[4]); d.polygon([(41, 20), (46, 25), (44, 28), (39, 23)], fill=W[3]); d.line((41, 21, 45, 26), fill=W[4])
    return rim(im, W)


# ------------------------------------------------ mossy tunnel
def mushrooms(C, S, kind=0):
    """C: cap ramp of 5; S: stem ramp of 4. 0 pair of round caps, 1 tall pointed one with a young one, 2 flat shelf caps, 3 three small ones."""
    im = Image.new('RGBA', (16, 16))
    def one(x, y, rx, ry, foot, point=0):
        t = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(t); tube(t, x - 1, x + 1, y, foot, S)
        d.ellipse((x - rx + 1, y - 1, x + rx - 1, y + 1.6), fill=C[1])
        if point:
            for yy in range(int(y - ry), y + 1):
                w = rx * ((yy - (y - ry) + 1) / (ry + 1)) ** .7
                for xx in range(int(x - w), int(x + w) + 1): t.putpixel((xx, yy), tuple(pick(C, -.75 * (xx - x) / max(1, w) + .05)) + (255,))
        else: ell(t, x, y, rx + .4, ry + .4, C, keep=lambda a, b: b <= y, bias=-.2)
        for a, b in ((-.45, -.5), (.25, -.65), (.5, -.2)):
            if rx > 2: t.putpixel((int(x + a * rx), int(y + b * ry)), tuple(C[4]) + (255,))
        im.alpha_composite(rim(t, C))
    if kind == 0: one(11, 7, 3, 4, 13); one(5, 9, 4, 5, 14)
    if kind == 1: one(9, 9, 4, 8, 14, 1); one(3, 12, 2, 3, 14, 1)
    if kind == 2: one(8, 6, 7, 3, 13); one(4, 11, 3, 2, 14)
    if kind == 3: one(4, 8, 2, 3, 12); one(11, 9, 3, 3, 13); one(7, 12, 2, 2, 14)
    return im


def big_mushroom(C, S, kind=0):
    im, d = canvas(2, 2); tube(im, 12, 19, 14, 28, S, tex=.25); d.line((11, 29, 20, 29), fill=S[1]); d.rectangle((13, 19, 18, 20), fill=S[2]); d.line((12, 21, 19, 21), fill=S[0])
    d.ellipse((3, 11, 28, 19), fill=C[1]); d.ellipse((6, 13, 25, 18), fill=C[0])
    for x in range(7, 26, 3): d.line((x, 14, 16 + (x - 16) * .6, 17), fill=C[1])
    if kind == 0: ell(im, 15.5, 14, 14.5, 12.5, C, keep=lambda x, y: y <= 14 + 1.6 * math.sqrt(max(0, 1 - ((x - 15.5) / 14.5) ** 2)), bias=-.22)
    else: ell(im, 15.5, 13, 14.8, 8, C, keep=lambda x, y: y <= 14, bias=-.2); ell(im, 15.5, 7.5, 6.5, 5.5, C, keep=lambda x, y: y < 8, bias=-.2)
    for x, y, a, b in ((9, 8, 2.4, 1.7), (17, 5, 2.2, 1.3), (22, 10, 2, 1.6), (14, 11, 1.4, 1)): ell(im, x, y + kind, a, b, [C[3], C[3], C[4], C[4]])
    return rim(im, C)


def spike(S, th=2, seed=0):
    """Stalagmite."""
    im, d = canvas(1, th); H = th * 16; r = random.Random(seed)
    for part in ((8, 1, 5.2),) + (((3, H * .55, 2.4),) if th > 1 else ((12, 6, 2.6),)):
        cx, top, w0 = part; t = Image.new('RGBA', im.size)
        for y in range(int(top), H - 1):
            w = max(.7, w0 * ((y - top + 1) / (H - top)) ** .8 + .7 * math.sin(y * 1.25 + seed))
            for x in range(int(cx - w), int(cx + w) + 1):
                if 0 <= x < 16: t.putpixel((x, y), tuple(pick(S, -.85 * (x - cx) / max(1, w) + .1 - (.3 if y % 6 == 5 and x > cx - w * .4 else 0) + .12 * NOISE[y % 16][x % 16])) + (255,))
        im.alpha_composite(rim(t, S))
    return im


def deck(W, side=''):
    """Foot bridge over water, 3 rows high: far rail, planks, near rail and its shade. side: l / r end piece."""
    n = 1 if side else 2; im, d = canvas(n, 3); w = n * 16; sh, W = W[5], W[:5]
    d.rectangle((0, 34, w - 1, 42), fill=sh)
    d.rectangle((0, 15, w - 1, 31), fill=W[2])
    for x in range(0, w, 4):
        c = [W[3], W[2], W[3], W[3], W[2], W[3], W[2], W[3]][x // 4 % 8]; d.rectangle((x, 15, x + 3, 31), fill=c); d.line((x, 15, x, 31), fill=W[4]); d.line((x + 3, 15, x + 3, 31), fill=W[1])
        d.point([(x + 1, 17), (x + 1, 29)], fill=W[1]); y = 20 + x * 5 % 7; d.line((x + 2, y, x + 2, y + 3), fill=W[2])
    d.line((0, 14, w - 1, 14), fill=W[1]); d.line((0, 32, w - 1, 32), fill=W[1]); d.line((0, 33, w - 1, 33), fill=W[0])
    P = {'': (7,), 'l': (3,), 'r': (11,)}[side]
    for base in (15, 34):                                               # ropes, then posts
        for x in range(w):
            q = P[0]; per = 32; u = ((x - q) % per) / per if not side else (x - q) / 32 if side == 'l' else (x - q) / 32 + 1
            if side == 'l' and x < q or side == 'r' and x > q: continue
            y = base - 8 + 3.4 * (1 - (2 * u - 1) ** 2); im.putpixel((x, int(y)), W[4] + (255,)); im.putpixel((x, int(y) + 1), W[1] + (255,))
        for x in P:
            t = Image.new('RGBA', im.size); tube(t, x - 1, x + 1, base - 10, base + (0 if base == 15 else 2), W); ImageDraw.Draw(t).line((x - 1, base - 11, x + 1, base - 11), fill=W[4]); im.alpha_composite(rim(t, W))
    return im


def trickle(K, W):
    """Spring in the wall and its basin, 2 x 2. W: deep, mid, light, glint."""
    im, d = canvas(2, 2); d.polygon([(12, 3), (15, 1), (18, 2), (20, 5), (19, 9), (12, 9)], fill=K[0]); d.line((13, 2, 18, 2), fill=K[1])
    for x, c in ((14, W[1]), (15, W[2]), (16, W[3]), (17, W[1])): d.line((x, 5 + abs(x - 15), x, 19), fill=c)
    d.ellipse((4, 16, 27, 28), fill=K[1]); d.arc((4, 16, 27, 28), 20, 160, fill=K[4]); d.ellipse((6, 17, 25, 26), fill=W[0]); d.ellipse((7, 19, 24, 26), fill=W[1])
    d.arc((10, 18, 21, 23), 0, 360, fill=W[2]); d.line((13, 20, 18, 20), fill=W[3])
    for x, c in ((14, W[1]), (15, W[2]), (16, W[3]), (17, W[1])): d.line((x, 16, x, 19), fill=c)
    return im


def moss(D, seed=0):
    """Flat clump of moss."""
    im = Image.new('RGBA', (16, 16)); r = random.Random(seed)
    for _ in range(3 + seed % 2):
        cx, cy, a = r.uniform(5, 11), r.uniform(6, 10), r.uniform(2.8, 4.6)
        for y in range(16):
            for x in range(16):
                q = math.hypot((x - cx) / a, (y - cy) / (a * .7)) + NOISE[y][x] * .4
                if q < 1: im.putpixel((x, y), tuple(D[2] if q < .6 and (x + 2 * y) % 5 == 0 else D[1] if (x + y + seed) % 3 or q < .5 else D[0]) + (255,))
    return im


# ------------------------------------------------ dig site
def fossil(B, D, tw=9, th=5):
    """Long-necked sea giant, half out of the ground. B: bone ramp of 5 (outline first); D: dirt ramp of 5."""
    im, d = canvas(tw, th); W, H = im.size; r = random.Random(7)
    spine = lambda t: (30 + t * (W - 46), H * .40 + math.sin(t * 4.4 + .5) * H * .13 + t * 8)
    def part(f):
        t = Image.new('RGBA', im.size); f(t); t = rim(t, B); s = Image.new('RGBA', im.size)
        a = t.load(); o = s.load()
        for y in range(H - 2):
            for x in range(W - 2):
                if a[x, y][3]: o[x + 2, y + 2] = tuple(D[0]) + (255,)
        im.alpha_composite(s); im.alpha_composite(t)
    def paddle(x, y, a, n):
        def f(t):
            c, s = math.cos(a), math.sin(a)
            ell(t, x, y, 3.4, 3, B); line(t, [(x, y), (x + c * 7, y + s * 7)], B, 3)
            for k in range(-1, 2):
                for j in range(3): ell(t, x + c * (10 + j * 4) - s * k * 3.2, y + s * (10 + j * 4) + c * k * 3.2, 2.1 - j * .25, 1.7 - j * .2, B)
        part(f)
    paddle(*[v + o for v, o in zip(spine(.24), (0, -13))], -.7, 3); paddle(*[v + o for v, o in zip(spine(.70), (2, -7))], -.55, 2)
    def ribs(side):
        def f(t):
            for i in range(10):
                q = .22 + i * .043; x, y = spine(q); l = [9, 13, 16, 18, 19, 18, 17, 14, 11, 8][i]
                pts = [(x + math.sin(k / 6 * 2.4) * 5.5 - k * .25, y + side * k / 6 * l) for k in range(7)]
                dr = ImageDraw.Draw(t); dr.line([(a + 1, b) for a, b in pts], fill=B[1]); dr.line(pts, fill=B[4] if side < 0 else B[3])
        part(f)
    ribs(-1); ribs(1); paddle(*[v + o for v, o in zip(spine(.22), (-2, 15))], 2.2, 3); paddle(*[v + o for v, o in zip(spine(.68), (0, 9))], .9, 2)
    def back(t):
        for i in range(34):
            q = i / 33; x, y = spine(q); s = 3.6 * (1 - .72 * max(0, (q - .3) / .7)) * (.72 if q < .12 else 1); ell(t, x, y, s * .78, s, B)
    part(back)
    def skull(t):
        x, y = spine(0); y += 1; dr = ImageDraw.Draw(t)
        ell(t, x - 6, y, 8.5, 7, B); dr.polygon([(x - 26, y + 1), (x - 12, y - 6), (x - 8, y + 5), (x - 20, y + 5)], fill=B[3]); dr.line([(x - 25, y), (x - 12, y - 5)], fill=B[4]); dr.line([(x - 20, y + 5), (x - 6, y + 6)], fill=B[2])
        dr.ellipse((x - 11, y - 4, x - 6, y), fill=B[0]); dr.point((x - 6, y - 1), fill=B[2]); dr.ellipse((x - 3, y - 2, x, y + 2), fill=B[1]); dr.line((x - 25, y + 2, x - 11, y + 3), fill=B[0]); dr.point((x - 19, y - 1), fill=B[0])
        for k in range(6): dr.point((x - 24 + k * 2, y + 3), fill=B[4])
    part(skull)
    for x, y, a, b in ((W * .47, H * .80, 13, 5), (W * .60, H * .25, 8, 3), (W * .90, H * .66, 10, 4.5), (W * .20, H * .74, 7, 3)):        # earth still over it
        for yy in range(int(y - b), int(y + b) + 1):
            for xx in range(int(x - a), int(x + a) + 1):
                q = math.hypot((xx - x) / a, (yy - y) / b) + NOISE[yy % 16][xx % 16] * .22
                if q < 1 and 0 <= xx < W and 0 <= yy < H and True: im.putpixel((xx, yy), tuple(D[3] if yy < y - b * .35 else D[1] if q > .8 and yy > y else D[2]) + (255,))
    return im


def heap(D, kind=0):
    """Dug-out earth, 2 x 1; 1 = with a spade, 2 = two small piles."""
    im, d = canvas(2, 1); r = random.Random(kind)
    for cx, w, top in (((15.5, 14.5, 2.5),) if kind != 2 else ((9, 8, 5), (21.5, 9.5, 3.5))):
        t = Image.new('RGBA', im.size)
        for x in range(int(cx - w), int(cx + w) + 1):
            u = (x - cx) / w; y0 = 14.6 - (14 - top) * max(0, 1 - abs(u) ** 1.7) ** .8 + NOISE[3][x % 16] * .8
            for y in range(max(0, int(y0)), 15): t.putpixel((x, y), tuple(pick(D, -.7 * u + .35 - (y - y0) * .05 + .7 * NOISE2[y % 16][x % 16], 1)) + (255,))
        im.alpha_composite(rim(t, D))
    if kind == 1: d.line((22, 0, 19, 8), fill=(136, 88, 56)); d.line((23, 0, 20, 8), fill=(200, 144, 88)); d.polygon([(17, 6), (21, 7), (19, 11), (16, 9)], fill=(144, 152, 168)); d.line((17, 6, 16, 9), fill=(216, 224, 232))
    return im


def bones(B, kind=0):
    im = Image.new('RGBA', (16, 16))
    for a, b in ((((3, 11), (12, 5)), ((4, 5), (11, 11))) if kind == 0 else (((3, 7), (12, 10)),)):
        t = Image.new('RGBA', (16, 16)); line(t, [a, b], B, 3)
        for x, y in (a, b): ell(t, x, y - .8, 1.6, 1.5, B); ell(t, x + .8, y + .9, 1.6, 1.5, B)
        im.alpha_composite(rim(t, B))
    return im


def ammonite(B, R=6.3):
    """Coiled shell: a dark groove winding in to the middle, ribs on the outer turn."""
    im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im); ell(im, 7.5, 7.5, R, R * .96, B, bias=.05)
    for k in range(20):                                                 # ribs
        a = k * math.pi / 10 + .1; x, y = 7.5 + math.cos(a) * R * .84, 7.5 + math.sin(a) * R * .8; p = im.getpixel((int(x + .5), int(y + .5)))[:3]
        if p in B: d.point((int(x + .5), int(y + .5)), fill=B[max(1, B.index(p) - 1)])
    pts = [(7.5 + math.cos(a) * q, 7.5 + math.sin(a) * q * .95) for k in range(60) for a in [.35 + k * .19] for q in [R * math.exp(-k * .19 * .115) * (1 if k > 6 else 1.03)]]
    q = [(x, y) for x, y in pts if math.hypot(x - 7.5, y - 7.5) < R * .8]; d.line(q, fill=B[1]); d.point([(7, 7), (8, 8)], fill=B[4]); d.point((8, 7), fill=B[3])
    return rim(im, B)


def crates(W, kind=0, tw=2):
    """kind 0 lidded box, 1 open box with straw and a fossil, 2 two boxes stacked, 3 box under a tarp; tw=1: tall box / barrel."""
    im, d = canvas(tw, 2); w = tw * 16 - 3
    def plain(t, x, y, w, top, front, cross=True):
        dr = ImageDraw.Draw(t); box(t, x, y, w, top, front, W)
        for k in range(1, max(2, w // 7)): a = x + k * w // max(2, w // 7); dr.line((a, y + 1, a, y + top - 2), fill=W[2]); dr.line((a, y + top + 1, a, y + top + front - 2), fill=W[1])
        dr.rectangle((x, y + top + 1, x + 2, y + top + front - 2), fill=W[3]); dr.rectangle((x + w - 3, y + top + 1, x + w - 2, y + top + front - 2), fill=W[3]); dr.line((x + 3, y + top + 2, x + 3, y + top + front - 2), fill=W[1])
        if cross: dr.line((x + 4, y + top + front - 3, x + w - 5, y + top + 2), fill=W[4]); dr.line((x + 4, y + top + front - 2, x + w - 5, y + top + 3), fill=W[1])
        for a, b in ((x + 1, y + top + 2), (x + w - 2, y + top + 2), (x + 1, y + top + front - 3), (x + w - 2, y + top + front - 3)): dr.point((a, b), fill=W[0])
    if tw == 1 and kind == 1:                                           # barrel
        for y in range(6, 30):
            u = 5.2 + 1.2 * math.sin((y - 6) / 23 * math.pi); tube(im, int(8 - u), int(7 + u), y, y, W, bias=-.05)
        for y in (11, 12, 23, 24): u = 5.2 + 1.2 * math.sin((y - 6) / 23 * math.pi); d.line((int(8 - u), y, int(7 + u), y), fill=(96, 104, 120) if y % 2 == 0 else (176, 184, 200))
        d.ellipse((3, 3, 12, 8), fill=W[3]); d.arc((3, 3, 12, 8), 150, 330, fill=W[4]); d.line((5, 5, 10, 5), fill=W[2])
    elif kind == 0 or tw == 1: plain(im, 1, 5, w, 10, 15)
    elif kind == 1:
        plain(im, 1, 8, w, 9, 13, False); d.rectangle((3, 10, w - 2, 15), fill=W[0])
        r = random.Random(1)
        for _ in range(46): x, y = r.randrange(3, w - 4), r.randrange(8, 15); d.line((x, y, x + r.choice((2, 3)), y - r.choice((0, 1))), fill=r.choice(((232, 184, 120), (192, 136, 80), (248, 200, 80))))
        a = ammonite([(72, 56, 48), (152, 128, 104), (200, 176, 144), (232, 216, 184), (248, 240, 216)], 5.2).crop((0, 0, 16, 13)); im.alpha_composite(a, (9, 2))
    elif kind == 2: plain(im, 1, 14, w, 6, 11); t = Image.new('RGBA', im.size); plain(t, 5, 2, 19, 6, 10, False); im.alpha_composite(rim(t, W)); d.rectangle((11, 10, 17, 13), fill=(240, 240, 232)); d.line((12, 11, 16, 11), fill=(200, 56, 48)); d.line((12, 12, 15, 12), fill=(200, 56, 48))
    else:
        T = [(56, 56, 72), (96, 104, 120), (136, 144, 160), (176, 184, 200), (224, 232, 240)]; plain(im, 1, 8, w, 7, 15)
        for x in range(1, w + 1):
            h = 20 + 2.4 * math.sin(x * .7) + (x > w - 6) * 3
            for y in range(4 + (abs(x - 15) > 11), int(h)): d.point((x, y), fill=pick(T, (.55 if y < 13 else -.1) + .5 * math.sin(x * .7 + .8) * (y > 11) - (x > w - 3) * .5))
        d.line((1, 15, w, 13), fill=W[4]); d.line((1, 16, w, 14), fill=W[1])
    return rim(im, W)


def rails(S, W, kind='h'):
    """Mine track: h piece; l / r = its end with a buffer stop."""
    im, d = canvas(1, 1)
    for x in (1, 9):
        d.rectangle((x, 2, x + 3, 14), fill=W[2]); d.line((x, 2, x, 14), fill=W[3]); d.line((x + 3, 3, x + 3, 14), fill=W[0]); d.line((x, 15, x + 3, 15), fill=W[0])
    for y in (4, 11): d.line((0, y, 15, y), fill=S[4]); d.line((0, y + 1, 15, y + 1), fill=S[2]); d.line((0, y + 2, 15, y + 2), fill=S[0])
    if kind in 'lr':
        im.paste((0, 0, 0, 0), (0, 0, 5, 16) if kind == 'l' else (11, 0, 16, 16)); t = Image.new('RGBA', (16, 16)); x = 3 if kind == 'l' else 9
        for y in (3, 11): tube(t, x + 1, x + 3, y, y + 4 - (y > 9), W)
        box(t, x, 1, 5, 11, 3, W); dd = ImageDraw.Draw(t); dd.rectangle((x, 4, x + 4, 5), fill=(200, 56, 48)); dd.rectangle((x, 8, x + 4, 9), fill=(200, 56, 48)); im.alpha_composite(rim(t, W))
    return im


def cart(S, B, W):
    im = Image.new('RGBA', (16, 16)); r = random.Random(3)
    for x, y, z in ((4, 4, 2.4), (11, 4, 2.6), (7, 3, 2.8), (9, 5, 2.2), (6, 6, 2)): t = Image.new('RGBA', (16, 16)); ell(t, x, y, z, z * .9, B); im.alpha_composite(rim(t, B))
    t = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(t)
    for y in range(6, 13): a = 1 + (y - 6) // 3; tube(t, a, 14 - a, y, y, S)
    d.line((0, 6, 15, 6), fill=S[4]); d.line((1, 7, 14, 7), fill=S[1]); d.line((5, 8, 5, 12), fill=S[1]); d.line((10, 8, 10, 12), fill=S[1])
    for x in (4, 11): ell(t, x, 13, 1.9, 1.9, S); d.point((x, 13), fill=S[0])
    im.alpha_composite(rim(t, S)); return im


def lamp(S, G):
    """Work light on a tripod."""
    im, d = canvas(1, 2)
    for a, b in ((3, 30), (13, 30)): d.line((8, 21, a, b), fill=S[1], width=2); d.line((7, 21, a - 1, b), fill=S[3])
    tube(im, 7, 8, 11, 27, S); d.rectangle((2, 3, 13, 11), fill=S[2]); d.line((2, 3, 13, 3), fill=S[4]); d.line((2, 4, 2, 11), fill=S[3]); d.line((3, 11, 13, 11), fill=S[1])
    d.rectangle((4, 5, 11, 9), fill=G[1]); d.rectangle((5, 5, 9, 8), fill=G[2]); d.line((4, 9, 11, 9), fill=G[0]); d.line((5, 2, 10, 2), fill=S[2])
    return rim(im, S)


def scaffold(W, S):
    im, d = canvas(3, 3)
    d.line((5, 43, 42, 20), fill=W[1], width=2); d.line((5, 42, 41, 19), fill=W[2]); d.line((5, 20, 42, 43), fill=W[1], width=2); d.line((5, 19, 42, 42), fill=W[3])
    for x in (2, 41): tube(im, x, x + 3, 4, 45, W, tex=.2)
    for x in (18, 27): tube(im, x, x + 1, 9, 45, W)
    for y in range(18, 44, 5): d.line((20, y, 26, y), fill=W[4]); d.line((20, y + 1, 26, y + 1), fill=W[1])
    for y in (2, 13):
        box(im, 0, y, 47, 5, 3, W); r = random.Random(y)
        for x in range(10, 46, 12): d.line((x, y, x, y + 4), fill=W[1]); d.point((x + 1, y + 1), fill=W[4])
        for x in (3, 42): d.point((x, y + 6), fill=S[4])
    return rim(im, W)


def fence(W, kind='h'):
    im, d = canvas(1, 1)
    if kind != 'v':
        for x in range(16):
            y = 7 + 2.6 * (1 - ((x - 7.5) / 7.5) ** 2 if False else math.sin(math.pi * abs(x - 7.5) / 7.5) * .9)
            if kind == 'l' and x < 7 or kind == 'r' and x > 8: continue
            d.point((x, int(y)), fill=W[4]); d.point((x, int(y) + 1), fill=W[1])
    else: d.line((7, 0, 7, 15), fill=W[4]); d.line((8, 0, 8, 15), fill=W[1])
    t = Image.new('RGBA', (16, 16)); tube(t, 6, 9, 3, 14 if kind != 'v' else 11, W); dd = ImageDraw.Draw(t); dd.line((6, 2, 9, 2), fill=W[4]); dd.line((6, 7, 9, 7), fill=(200, 56, 48)); dd.line((6, 8, 8, 8), fill=(200, 56, 48)); im.alpha_composite(rim(t, W)); return im


def console(S, screen, G):
    """Field computer, 3 x 2. screen: dark, light; G: green, red, yellow."""
    im, d = canvas(3, 2); box(im, 1, 13, 46, 5, 13, S)
    for x in (3, 18, 33): d.rectangle((x, 20, x + 11, 28), fill=S[2]); d.line((x, 20, x + 11, 20), fill=S[4]); d.line((x, 21, x, 28), fill=S[3]); d.line((x, 29, x + 11, 29), fill=S[1]); d.line((x + 4, 24, x + 7, 24), fill=S[0])
    d.rectangle((4, 1, 25, 14), fill=S[3]); d.line((4, 1, 25, 1), fill=S[4]); d.line((4, 1, 4, 14), fill=S[4]); d.line((25, 2, 25, 14), fill=S[1]); d.rectangle((6, 3, 23, 12), fill=screen[0])
    d.line([(7, 9), (10, 9), (12, 5), (14, 11), (16, 8), (22, 8)], fill=screen[1]); d.line((7, 4, 11, 4), fill=screen[1]); d.line((20, 3, 23, 6), fill=mixc(screen[0], screen[1], .4))
    d.rectangle((29, 5, 43, 14), fill=S[3]); d.line((29, 5, 43, 5), fill=S[4]); d.line((43, 6, 43, 14), fill=S[1]); d.rectangle((31, 7, 41, 9), fill=screen[0]); d.line((32, 8, 36, 8), fill=screen[1])
    for i, c in enumerate((G[0], G[1], G[2], G[0])): d.rectangle((31 + i * 3, 11, 32 + i * 3, 12), fill=c)
    d.line((6, 16, 22, 16), fill=S[1]); d.line((7, 15, 21, 15), fill=S[4]); d.rectangle((28, 15, 33, 16), fill=(240, 240, 232))
    return rim(im, S)


def tank(S, F, B):
    """Glass tank with a fossil in it, 2 x 3. F: fluid dark, mid, light, glint."""
    im, d = canvas(2, 3); tube(im, 3, 28, 8, 39, [F[0], F[0], F[1], F[1], F[2]])
    for x, y in ((9, 14), (22, 30), (21, 12), (11, 34), (14, 11)): d.point((x, y), fill=F[3]); d.point((x + 1, y), fill=F[2])
    im.alpha_composite(ammonite(B), (8, 17)); d.line((6, 12, 6, 34), fill=F[3]); d.line((7, 12, 7, 20), fill=F[3]); d.line((26, 14, 26, 30), fill=F[0])
    for y, h in ((2, 7), (38, 8)): tube(im, 1, 30, y, y + h - 1, S); d.line((1, y, 30, y), fill=S[4]); d.line((1, y + h - 1, 30, y + h - 1), fill=S[1])
    d.rectangle((19, 41, 26, 43), fill=(240, 240, 232)); d.line((20, 42, 24, 42), fill=S[1]); d.point((6, 42), fill=(88, 200, 104)); d.point((9, 42), fill=(200, 56, 48))
    return rim(im, S)


def banner(S, red):
    """HELIX sign on a post."""
    im, d = canvas(1, 1); tube(im, 7, 8, 11, 14, S); d.rectangle((1, 2, 14, 11), fill=(240, 240, 232)); d.line((1, 11, 14, 11), fill=S[3]); d.line((14, 3, 14, 11), fill=S[3])
    for i in range(11):
        a, b = 6.5 + math.sin(i * .66) * 2.7, 6.5 - math.sin(i * .66) * 2.7; d.point((3 + i, round(a)), fill=red); d.point((3 + i, round(b)), fill=S[1])
        if i % 2 and abs(a - b) > 2: d.line((3 + i, min(a, b) + 1, 3 + i, max(a, b) - 1), fill=S[3])
    return rim(im, S)


def shutter(S, yellow):
    """Steel gate with warning stripes, 1 x 2, across a corridor that runs left-right."""
    im, d = canvas(1, 2); tube(im, 3, 11, 1, 29, S)
    for y in range(2, 29):
        for x in range(5, 10):
            if (x + y) % 8 < 4: d.point((x, y), fill=yellow if x < 8 else mixc(yellow, S[0], .3))
            else: d.point((x, y), fill=S[1])
    for y in (0, 15, 28): d.rectangle((2, y, 12, y + 1), fill=S[3]); d.line((2, y, 11, y), fill=S[4])
    return rim(im, S)


def tent(C):
    """Work tent, 3 x 2. C: canvas ramp of 5."""
    im, d = canvas(3, 2); d.polygon([(1, 29), (14, 4), (34, 3), (46, 28)], fill=C[2])
    for x in range(14, 47):                                             # long side with folds
        for y in range(3, 30):
            e = 34 + (y - 3) * .48; s = 14 + (y - 4) * .5
            if s <= x <= e: d.point((x, y), fill=pick(C, .1 - (y - 3) * .012 + .35 * math.sin((x - y * .45) * .75)))
    d.polygon([(1, 29), (14, 4), (27, 29)], fill=C[4]); d.polygon([(14, 4), (20, 16), (17, 29), (27, 29)], fill=C[3]); d.polygon([(8, 29), (14, 11), (20, 29)], fill=C[0]); d.polygon([(8, 29), (14, 11), (12, 29)], fill=C[1])
    d.line((14, 4, 34, 3), fill=C[4]); d.line((14, 5, 34, 4), fill=C[3]); d.line((0, 30, 3, 27), fill=C[1]); d.line((47, 30, 44, 26), fill=C[1])
    return rim(im, C)


def crater(D, G):
    """Burned hole left by something that fell from the sky, 4 x 3. G: glow dark, light."""
    im, d = canvas(4, 3); r = random.Random(3)
    for y in range(48):
        for x in range(64):
            u, v = (x - 31.5) / 27, (y - 24) / 19.5; q = math.hypot(u, v) + NOISE[y % 16][x % 16] * .05; l = -.55 * u - .83 * v; a = math.atan2(v, u)
            if q > 1.12: continue
            c = D[1] if q > 1 and u + v > -.5 else None
            if q <= 1: c = pick(D, l * .9 + .3) if q > .82 else pick(D, -l * 1.1 - .1) if q > .5 else D[0]
            if c: im.putpixel((x, y), tuple(c) + (255,))
    for x, y in ((25, 27), (33, 30), (38, 24), (30, 21), (36, 28), (27, 23)): d.line((x, y, x + 1, y), fill=G[1]); d.point((x + 2, y + 1), fill=G[0]); d.point((x - 1, y + 1), fill=G[0])
    return im


# ------------------------------------------------ temple
def pillar(S, th=3, broken=False, seed=1):
    """Fluted column. S: ramp of 6."""
    im, d = canvas(1, th); H = th * 16; r = random.Random(seed); top = 7 if not broken else 5 if th > 1 else 2
    tube(im, 3, 12, top, H - 7, S)
    for x, c in ((5, 1), (8, 1), (11, 0)): d.line((x, top + 1, x, H - 9), fill=S[2 if c else 1]); d.line((x + 1, top + 1, x + 1, H - 9), fill=S[4 if x < 10 else 2]) if x < 10 else 0
    for y in range(top + 11, H - 9, 13): d.line((3, y, 12, y), fill=S[1]); d.line((3, y + 1, 7, y + 1), fill=S[5])
    if broken:
        for x in range(16):
            h = [0, 0, 5, 5, 4, 2, 1, 1, 2, 4, 4, 5, 7, 7, 0, 0][x] // (2 if th == 1 else 1)
            for y in range(top + h): im.putpixel((x, y), (0, 0, 0, 0))
            if im.getpixel((x, top + h))[3]: im.putpixel((x, top + h), tuple(S[5]) + (255,)); im.putpixel((x, top + h + 1), tuple(S[4]) + (255,))
    else:
        for y0, x0, h in ((1, 1, 3), (4, 2, 2)): tube(im, x0, 15 - x0, y0, y0 + h - 1, S, bias=.12); d.line((x0, y0, 14 - x0, y0), fill=S[5]); d.line((x0, y0 + h - 1, 15 - x0, y0 + h - 1), fill=S[1])
    tube(im, 2, 13, H - 7, H - 6, S, bias=.1); tube(im, 1, 14, H - 5, H - 3, S, bias=.05); d.line((1, H - 5, 11, H - 5), fill=S[5]); d.line((1, H - 3, 14, H - 3), fill=S[1])
    im = rim(im, S)
    if broken and th > 1:
        t = Image.new('RGBA', im.size); ell(t, 13, H - 3.4, 2.3, 1.9, S); im.alpha_composite(rim(t, S))
    return im


def guardian(S, A):
    """Kneeling stone knight behind a round shield, 2 x 3 tiles. S: ramp of 6; A: inlay dark, mid, light."""
    im = Image.new('RGBA', (32, 48)); d = ImageDraw.Draw(im)
    box(im, 3, 37, 26, 3, 6, S); d.line((6, 42, 25, 42), fill=S[2]); d.line((6, 41, 25, 41), fill=S[1])
    def part(f): t = Image.new('RGBA', im.size); f(t, ImageDraw.Draw(t)); im.alpha_composite(rim(t, S[1:]))
    def cloak(t, d):
        for y in range(15, 37):
            w = 6 + min(5, (y - 14) * .8) + (y > 32) * .6
            for x in range(int(15.5 - w), int(15.5 + w) + 1): t.putpixel((x, y), tuple(pick(S, -.72 * (x - 15.5) / w + .22 + (.28 * math.sin(x * 1.5) if y > 22 else 0))) + (255,))
    def shoulder(x): return lambda t, d: (ell(t, x, 17.5, 4.4, 3.6, S), d.arc((x - 4, 14, x + 4, 21), 40, 140, fill=S[1]))
    def helm(t, d):
        ell(t, 15.5, 8.6, 5.6, 6.4, S); d.rectangle((11, 9, 20, 13), fill=S[3]); d.line((11, 9, 11, 13), fill=S[4]); d.rectangle((18, 9, 20, 13), fill=S[2])
        d.line((11, 9, 20, 9), fill=S[0]); d.line((12, 10, 19, 10), fill=S[0]); d.line((15, 9, 15, 14), fill=S[5]); d.line((16, 9, 16, 14), fill=S[1]); d.point([(13, 10), (18, 10)], fill=A[2])
        d.line((15, 1, 15, 7), fill=S[5]); d.line((16, 1, 16, 7), fill=S[2])                                                                  # crest
    def wing(s):
        def f(t, d):
            for k in range(3): x = 15.5 + s * 6; d.line((x, 8 + k * 2, x + s * (5 - k), 4 + k * 2.4), fill=S[5 - k] if s < 0 else S[4 - k], width=2)
        return f
    part(cloak); part(wing(-1)); part(wing(1)); part(shoulder(7)); part(shoulder(24)); part(helm)
    def shield(t, d):
        ell(t, 15.5, 26, 9.6, 9.6, S, bias=.1)
        for y in range(17, 36):
            for x in range(6, 26):
                q = math.hypot(x - 15.5, y - 26); l = (-(x - 15.5) * .5 - (y - 26) * .62) / max(1, q)
                if 7 < q <= 7.9: t.putpixel((x, y), tuple(S[1] if l > 0 else S[4]) + (255,))
                elif q <= 7: t.putpixel((x, y), tuple(A[1] if l * q > -1.5 else A[0]) + (255,))
        d.polygon([(15.5, 20), (19, 26), (15.5, 32), (12, 26)], fill=S[4]); d.polygon([(16, 20), (19, 26), (16, 32)], fill=S[2]); d.line((15, 21, 13, 25), fill=S[5]); d.point([(11, 22), (12, 21)], fill=A[2])
    part(shield); return rim(im, S)


def brazier(S, F):
    """F: fire dark, mid, light, core."""
    im, d = canvas(1, 2); tube(im, 6, 9, 22, 27, S); tube(im, 4, 11, 27, 29, S, bias=.1); d.line((4, 27, 9, 27), fill=S[5]); d.line((4, 29, 11, 29), fill=S[1])
    for y in range(16, 22): w = 6.4 - (y - 16) * .75; tube(im, int(8 - w), int(7 + w), y, y, S)
    d.line((2, 16, 13, 16), fill=S[5]); d.line((2, 17, 13, 17), fill=S[1]); im = rim(im, S); d = ImageDraw.Draw(im)
    H = [0, 4, 7, 6, 10, 13, 11, 14, 10, 8, 11, 7, 5, 3, 0, 0]
    for x in range(2, 14):
        for y in range(15 - H[x], 16): q = (15 - y) / max(1, H[x]) + abs(x - 7.5) * .1; d.point((x, y), fill=F[3] if q < .35 else F[2] if q < .62 else F[1] if q < .95 else F[0])
    d.point([(4, 2), (11, 1)], fill=F[1]); return im


def altar(S, A):
    im, d = canvas(3, 2); box(im, 3, 13, 42, 3, 14, S); box(im, 1, 6, 46, 5, 3, S)
    for x in (7, 19, 31):
        d.rectangle((x, 18, x + 9, 26), fill=S[2]); d.line((x, 18, x + 9, 18), fill=S[1]); d.line((x, 18, x, 26), fill=S[1]); d.line((x, 27, x + 9, 27), fill=S[4]); d.polygon([(x + 5, 19), (x + 8, 22), (x + 5, 25), (x + 2, 22)], fill=A[1]); d.line((x + 5, 19, x + 2, 22), fill=A[2]); d.line((x + 5, 25, x + 8, 22), fill=A[0])
    im = rim(im, S); t = Image.new('RGBA', im.size); dd = ImageDraw.Draw(t); dd.rectangle((18, 8, 29, 9), fill=S[2]); ell(t, 23.5, 5, 5.4, 4.6, [A[0], A[0], A[1], A[1], A[2]]); dd.line((20, 3, 22, 2), fill=(240, 248, 248)); im.alpha_composite(rim(t, S)); return im


MARKS = {'wave': ['..11.....', '.1..1...1', '1....1.1.', '......1..', '.........', '..11.....', '.1..1...1', '1....1.1.', '......1..'],
         'wing': ['1.......1', '11.....11', '.11...11.', '1.11.11.1', '11.111.11', '.11.1.11.', '..11.11..', '...111...', '....1....'],
         'shield': ['111111111', '1.......1', '1...1...1', '1..111..1', '1...1...1', '.1..1..1.', '.1.....1.', '..1...1..', '...111...'],
         'eye': ['...111...', '.11...11.', '1...1...1', '1..111..1', '1...1...1', '.11...11.', '...111...', '....1....', '....1....']}


def carve(im, x0, y0, mark, S, big=False):
    """Cut a mark into a stone: dark groove, lit lower edge."""
    for y, r in enumerate(MARKS[mark]):
        for x, c in enumerate(r):
            if c == '1':
                im.putpixel((x0 + x, y0 + y), tuple(S[0]) + (255,))
                if im.getpixel((x0 + x, y0 + y + 1))[:3] != tuple(S[0]) and (y + 1 >= len(MARKS[mark]) or MARKS[mark][y + 1][x] != '1'): im.putpixel((x0 + x, y0 + y + 1), tuple(S[-1]) + (255,))


def slab(S, mark='shield'):
    """Low carved stone to read, 1 tile."""
    im, d = canvas(1, 1); d.rectangle((1, 2, 14, 12), fill=S[4]); d.line((2, 1, 13, 1), fill=S[5]); d.line((1, 2, 1, 12), fill=S[5]); d.line((14, 3, 14, 12), fill=S[2]); d.rectangle((1, 13, 14, 14), fill=S[2]); carve(im, 3, 2, mark, S); return rim(im, S)


def stele(S, th=2, mark=None, seed=0):
    """Rough standing stone, with a carving if asked. S: ramp of 6."""
    im, d = canvas(1, th); H = th * 16; r = random.Random(seed); lean = r.choice((-1, 0, 1)); cut = r.choice((3, 5, 4))
    for y in range(1, H - 2):
        w = 6.4 + .5 * math.sin(y * .45 + seed) - max(0, cut + 3 - y) * .75; cx = 7.5 + lean * (1 - y / H) * 1.2
        for x in range(max(0, int(cx - w + .5)), min(15, int(cx + w)) + 1):
            u = (x - cx) / w; im.putpixel((x, y), tuple(S[5] if y < 3 or u < -.8 else S[2] if u > .72 else S[1] if u > .9 else S[4] if NOISE2[(y + seed * 3) % 16][x] > -.12 and u < .45 else S[3]) + (255,))
    for x, y in ((4, H - 9), (9, H - 15), (6, H - 5)): d.line((x, y, x + 2, y + 1), fill=S[2]); d.point((x, y + 1), fill=S[5])
    if mark: carve(im, 3, 9, mark, S); d.line((4, 24, 11, 24), fill=S[1]); d.line((4, 25, 11, 25), fill=S[5]); d.line((5, 28, 9, 28), fill=S[1]); d.line((5, 29, 9, 29), fill=S[5])
    im = rim(im, S)
    for x, z in ((2, 1.9), (13, 2.2)): t = Image.new('RGBA', im.size); ell(t, x, H - 3, z, 1.6, S); im.alpha_composite(rim(t, S))
    return im


def stone_door(S, A):
    """Sealed temple door, 3 x 1."""
    im, d = canvas(3, 1); box(im, 1, 1, 46, 3, 11, S)
    for x0 in (4, 26):
        d.rectangle((x0, 5, x0 + 17, 13), fill=S[4]); d.line((x0, 5, x0 + 17, 5), fill=S[1]); d.line((x0, 5, x0, 13), fill=S[1]); d.line((x0 + 1, 13, x0 + 17, 13), fill=S[5]); x = x0 + 9
        d.ellipse((x - 5, 6, x + 5, 12), fill=S[2]); d.polygon([(x, 6), (x + 4, 9), (x, 12), (x - 4, 9)], fill=A[1]); d.line((x, 6, x - 4, 9), fill=A[2]); d.line((x, 12, x + 4, 9), fill=A[0])
    d.line((23, 1, 23, 14), fill=S[0]); d.line((24, 1, 24, 14), fill=S[5]); return rim(im, S)


def crack(K, seed=0):
    """Split in the floor."""
    im, d = canvas(1, 1); p = [[(1, 6), (5, 8), (8, 6), (11, 10), (14, 11)], [(3, 2), (6, 6), (5, 9), (9, 12), (10, 14)]][seed % 2]; q = [[(8, 6), (9, 3)], [(6, 6), (11, 5)]][seed % 2]
    for l in (p, q): d.line([(x, y + 1) for x, y in l], fill=K[1])
    for l in (p, q): d.line(l, fill=K[0])
    return im


def rift(K, wind):
    """Crack in a rock wall that lets air through: a dark split, wider at the foot, with one lit edge. K: rock ramp."""
    im = Image.new('RGBA', (16, 16)); deep = mixc(K[0], (0, 0, 16), .45)
    gap = ['', '9', '9', '89', '89', '78', '78', '678', '6789', '789', '789a', '89ab', '89ab', '789ab', '789a', '6789a']
    G = {(int(c, 16), y) for y, r in enumerate(gap) for c in r}
    for x, y in G:
        for i, j, c in ((1, 0, K[4]), (0, 1, K[3]), (-1, 0, K[0])):
            if (x + i, y + j) not in G and y + j < 16: im.putpixel((x + i, y + j), tuple(c) + (255,))
    for x, y in G: im.putpixel((x, y), deep + (255,))
    return im


def ripples(C, tw=2, th=1, seed=0):
    """Wind lines in the sand (floor picture)."""
    im, d = canvas(tw, th); r = random.Random(seed); H = th * 16
    for y in range(3, H - 2, 6):
        o = r.uniform(0, 6); a, b = r.randrange(1, 7), tw * 16 - r.randrange(2, 8)
        for x in range(a, b):
            yy = int(y + math.sin(x * .3 + o) * 1.4); im.putpixel((x, yy), tuple(C[0]) + (255,))
            if a + 1 < x < b - 1: im.putpixel((x, yy + 1), tuple(C[1]) + (255,))
    return im


def shield_floor(C, n=5):
    """Round floor mosaic: a shield between two wings. C: dark, stone, stone shade, blue, deep blue, gold, pale."""
    im, d = canvas(n, n); W = n * 16; m = W / 2 - .5
    for y in range(W):
        for x in range(W):
            q = math.hypot(x - m, y - m) / (W / 2); a = math.atan2(y - m, x - m); k = int((a + math.pi) / (2 * math.pi) * 24); part = (a + math.pi) / (2 * math.pi) * 24 % 1
            if q > .99: continue
            c = C[0] if q > .955 else C[5] if q > .89 else C[0] if q > .865 else None
            if c is None and q > .70: c = C[0] if part < .07 else C[4] if k % 2 else C[3]
            if c is None: c = C[0] if q > .675 else C[2] if q > .64 or int(q * 40 + NOISE[y % 16][x % 16] * 2) % 9 == 0 else C[1]
            if q > .89 and q <= .955 and x + y > W * 1.25: c = C[7]
            im.putpixel((x, y), tuple(c) + (255,))
    k = W / 80
    X = lambda v: [(int(m + a * k + .5), int(m + b * k + .5)) for a, b in v]
    for s in (-1, 1):
        for i, (o, h) in enumerate(((25, -13), (24, -6), (21, 1), (17, 8))):
            d.polygon(X([(s * 9, h - 1), (s * o, h - 6 + i), (s * (o - 2), h + i), (s * 9, h + 6)]), fill=C[6], outline=C[0]); d.line(X([(s * 11, h + 3), (s * (o - 4), h - 1 + i)]), fill=C[2])
    d.polygon(X([(-12, -17), (0, -21), (12, -17), (12, 3), (7, 14), (0, 21), (-7, 14), (-12, 3)]), fill=C[5], outline=C[0]); d.polygon(X([(-9, -14), (0, -17), (9, -14), (9, 2), (5, 11), (0, 16), (-5, 11), (-9, 2)]), fill=C[3], outline=C[0])
    d.polygon(X([(1, -16), (8, -13), (8, 2), (4, 10), (1, 15)]), fill=C[4]); d.polygon(X([(0, -9), (4, -2), (0, 6), (-4, -2)]), fill=C[6], outline=C[5])
    d.line(X([(-30, 14), (-22, 9), (-17, 13), (-9, 18)]), fill=C[0]); d.line(X([(20, -27), (16, -19), (19, -14)]), fill=C[0])                    # old cracks
    return im
