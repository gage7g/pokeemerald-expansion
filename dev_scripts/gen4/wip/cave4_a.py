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
    if not os.path.exists(png): png = tp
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
def snap(c): return tuple(min(248, int(v) // 8 * 8) for v in c[:3])
def dist(a, b): return (a[0] - b[0]) ** 2 * 3 + (a[1] - b[1]) ** 2 * 6 + (a[2] - b[2]) ** 2


class CaveSet:
    ALL = {}

    def __init__(self, name, base, recolor, palette, props, free=(7,), stair=0x284, ground=None, stack=True):
        """palette: up to 15 colours for the props (goes in palette `free[0]`).
        props: name -> (picture, kinds) ; kinds: '#' blocks, '.' floor picture, '^' drawn over the player, one letter per tile."""
        self.stack = stack
        self.name, self.sym = name, 'gTileset_' + name
        self.base = src(base); self.prim = src(PRIM)
        self.pals = [list(p) for p in self.base.pals]
        for p in range(7, 13): self.pals[p] = [snap(recolor(c, p, i)) if i else (0, 0, 0) for i, c in enumerate(self.pals[p])]
        self.mypal = free[0]
        self.pals[self.mypal] = [(0, 0, 0)] + [snap(c) for c in palette] + [(0, 0, 0)] * (15 - len(palette))
        assert len(palette) <= 15
        px = self.base.tiles.load(); n = self.base.ntiles
        self.t = [tuple(px[i % 16 * 8 + x, i // 16 * 8 + y] for y in range(8) for x in range(8)) for i in range(n)]
        self.meta, self.attr = list(self.base.metatiles), list(self.base.attrs)
        self.props, self.made, self.used = props, {}, set()
        self.index, self.stair, self.ground, self.alias, self.real, self.rocky = {}, stair, ground, {}, {}, {}
        CaveSet.ALL[name] = self

    # -- making tiles
    def keep(self, mids):
        """Forget the base tiles we do not use, to make room."""
        self._holes()
        ok = {m for m in mids if m >= 640}
        refd = {e & 0x3ff for m in ok if m - 640 < len(self.meta) for e in self.meta[m - 640]}
        for i in range(len(self.meta)):
            if i + 640 not in ok: self.meta[i], self.attr[i] = None, 0
        for i in range(len(self.t)):
            if i + 640 not in refd: self.t[i] = None
        self.t[0] = (0,) * 64
        for i, t in enumerate(self.t):
            if t is not None: self.index.setdefault(t, i)
        for t, im in (self.ground or {}).items(): self.alias[t] = self.add(self.under(FLOOR) + self.pic(im), FLAT)

    def tile(self, img, pals):
        """8x8 RGBA picture -> tile entry (number, flips, palette)."""
        px = [img.getpixel((x, y)) for y in range(8) for x in range(8)]
        if all(p[3] < 128 for p in px): return 0
        best = None
        for p in pals:
            tab = self.pals[p] if p >= 7 else self.prim.pals[p]
            idx, err = [], 0
            for c in px:
                if c[3] < 128: idx.append(0); continue
                k = min(range(1, 16), key=lambda i: dist(c, tab[i]))
                idx.append(k); err += dist(c, tab[k])
            if best is None or err < best[0]: best = (err, p, tuple(idx))
        _, p, t = best
        g = [t[i * 8:i * 8 + 8] for i in range(8)]
        for hf in (0, 1):
            for vf in (0, 1):
                q = g[::-1] if vf else g
                q = tuple(v for r in q for v in (r[::-1] if hf else r))
                if q in self.index: return self.index[q] + 640 | hf << 10 | vf << 11 | p << 12
        slot = next((i for i, v in enumerate(self.t) if v is None), None)
        if slot is None:
            slot = len(self.t); self.t.append(None)
            assert slot < 384, self.name + ': too many tiles'
        self.t[slot] = t; self.index[t] = slot
        return slot + 640 | p << 12

    def pic(self, img, pals=None):
        pals = pals or (self.mypal, 8)
        return tuple(self.tile(img.crop((k % 2 * 8, k // 2 * 8, k % 2 * 8 + 8, k // 2 * 8 + 8)), pals) for k in range(4))

    def add(self, meta, attr):
        key = (meta, attr)
        if key not in self.made:
            i = next((i for i, v in enumerate(self.meta) if v is None and i), None)
            if i is None: i = len(self.meta); self.meta.append(None); self.attr.append(0)
            assert i < 384, self.name + ': too many metatiles'
            self.meta[i], self.attr[i] = meta, attr
            self.made[key] = i + 640
        return self.made[key]

    def under(self, mid):
        """The floor part of a tile (4 entries), or None if it uses both layers."""
        m = self.meta[mid - 640] if mid >= 640 else self.prim.metatiles[mid]
        if any(e & 0x3ff for e in m[4:]): return None
        return tuple(m[:4])

    def put(self, name, cx, cy, floor):
        """Tile for cell (cx, cy) of a prop standing on tile `floor`; returns (tile, kind)."""
        img, kinds = self.props[name]
        kind = kinds[cy][cx]
        if kind == ' ': return None, ' '
        key = (name, cx, cy)
        if key not in self.made:
            self.made[key] = self.pic(img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16)))
        bot = self.under(floor) or self.under(FLOOR)
        return self.add(bot + self.made[key], {'#': SOLID, '.': FLAT, '^': OVER, '-': 0x21000000}[kind]), kind

    def rock_on(self, rock, floor):
        """A boulder on any kind of floor."""
        bot = self.under(floor)
        if floor in (FLOOR, 0x2d9) or bot is None: return rock
        return self.add(bot + tuple(self.base.metatiles[rock - 640][4:]), SOLID)

    def base_new(self):
        """The base set in the new colours."""
        import copy
        b = copy.copy(self.base); b.pals = self.pals; return b

    def on_rock(self, t):
        """A cliff tile with rock (not floor) showing behind its rounded parts."""
        if t not in (0x288, 0x289, 0x28a, 0x290, 0x292):
            m, f = self.base.metatiles[t - 640], self.base.metatiles
            if m[:4] != f[FLOOR - 640][:4]: return t
            n = self.add(tuple(f[0x291 - 640][4:]) + tuple(m[4:]), 0x20000000); self.real[n] = t
            return n
        if t not in self.rocky:
            v = View(self.prim, self.base_new()); top, im = v.layer(t, 1), v.layer(0x291, 1)
            if not any(p[3] for p in top.getdata()): top = v.layer(t, 0)
            flr = {tuple(c) for c in self.pals[8][1:5]}
            for y in range(16):
                for x in range(16):
                    p = top.getpixel((x, y))
                    if p[3] and p[:3] not in flr: im.putpixel((x, y), p)
            n = self.rocky[t] = self.add(self.pic(im, (8,)) + (0,) * 4, 0x20000000); self.real[n] = t
        return self.rocky[t]

    def _holes(self):
        """The ladder hole without its square of old floor; the cave arch over a waterfall."""
        v = View(self.prim, self.base); old = v.layer(0x285, 0); old.alpha_composite(v.layer(0x285, 1)); flr = [self.base.pals[8][i] for i in range(1, 5)]
        for y in range(16):
            for x in range(16):
                p = old.getpixel((x, y))
                if (x in (0, 15) or y in (0, 15) or math.hypot(x - 7.5, y - 7.5) > 7) and max(p[:3]) > 70 or min(dist(p, f) for f in flr) < 500: old.putpixel((x, y), (0, 0, 0, 0))
        self.hole = old
        im = View(self.prim, self.base_new()).layer(0x299, 1); d = ImageDraw.Draw(im); d.polygon([(0, 15), (0, 12), (4, 9), (11, 9), (15, 12), (15, 15)], fill=min(self.pals[8][8:], key=sum))
        self.arch = im

    def ladder_hole(self, floor):
        return self.add((self.under(floor) or self.under(FLOOR)) + self.pic(self.hole, (self.mypal, 8, 9, 10)), 0x20000061)

    def cave_arch(self):
        n = self.add(self.under(FLOOR) + self.pic(self.arch, (8,)), 0x20000000); self.real[n] = 0x299
        return n

    def water_lip(self):
        n = self.add(tuple(self.prim.metatiles[0x12b][:4]) + tuple(self.base.metatiles[0x289 - 640][4:]), 0); self.real[n] = 0x289
        return n

    # -- writing
    def write(self):
        folder = re.sub(r'(?<!^)(?=[A-Z])', '_', self.name).lower()
        d = 'data/tilesets/secondary/' + folder
        os.makedirs(d + '/palettes', exist_ok=True)
        n = (len(self.t) + 15) // 16 * 16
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


# base tiles the drawing rules use
BASE = set(range(0x281, 0x28b)) | {0x28e, 0x28f, 0x290, 0x291, 0x292, 0x294, 0x296, 0x297} | set(range(0x298, 0x29d)) | {0x29f, 0x2a3, 0x2a4, 0x2a7} | \
    {0x2c8, 0x2c9, 0x2ca, 0x2cd, 0x2cf, 0x2d7, 0x2fa, 0x2fe, 0x2ff} | {0x2d0, 0x2d1, 0x2d2, 0x2d3, 0x2d4, 0x2d8, 0x2d9, 0x2da, 0x2db, 0x2dc, 0x2e0, 0x2e1, 0x2e2} | \
    {0x2f3, 0x2f4, 0x2f5, 0x2f8, 0x2f9, 0x2fb, 0x2fc, 0x2fd, 0x300, 0x301, 0x303, 0x304, 0x305}
CRATER = [[0x2d5, 0x2d6], [0x2dd, 0x2de]]
TRICKLE = [[0x2ee, 0x2ef], [0x2f6, 0x2f7]]


# ------------------------------------------------------------------ the map
class Cave:
    def __init__(self, w, h, ts, seed=1, tall=(2, 3)):
        self.w, self.h, self.ts, self.rng, self.tall = w, h, ts, random.Random(seed), tall
        self.lv = [[9] * w for _ in range(h)]
        self.patch = set(); self.keep = set(); self.st = set(); self.over = {}; self.log = []; self.nop = set()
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
                    wu = self.g(x, y - 1) == 0
                    if t == 0x289 and wu: t = ts.water_lip()
                    if t == 0x288 and wu and self.g(x - 1, y) == 0: t = 0x2fe
                    if t == 0x28a and wu and self.g(x + 1, y) == 0: t = 0x2ff
                    if k > 9: t = ts.on_rock(t)
                    if k == 9 and t == 0x289 and self.rng.random() < .06: t = 0x2d7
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
                T[y][x] = 0x2fa if self.g(x, y - 1) == 0 else FLOOR
                self.col[y][x] = 0; self.el[y][x] = 3
            else:
                soft = lambda i, up: self.g(x + i, y) >= 2 and self.g(x + i, y - 1) == 0        # rounded corner with water behind it
                land = lambda i, j: self.g(x + i, y + j) != 0
                u, l, r = land(0, -1), land(-1, 0) and not soft(-1, 1), land(1, 0) and not soft(1, 1)
                if l and r: self.log.append('water too thin at %s' % ((x, y),))
                if u: t = 0x120 if l else 0x121 if r else 0x123
                elif l: t = 0x12a if land(-1, -1) and not (self.g(x - 1, y - 1) >= 2 and self.g(x - 1, y - 2) == 0) else 0x129
                elif r: t = 0x12c if land(1, -1) and not (self.g(x + 1, y - 1) >= 2 and self.g(x + 1, y - 2) == 0) else 0x128
                else: t = 0x130 if land(1, -1) and not land(1, 0) else 0x131 if land(-1, -1) and not land(-1, 0) else 0x12b
                T[y][x] = t; self.col[y][x] = 0; self.el[y][x] = 1
        for x, y in self.st:
            if not (T[y][x] == 0x299 and self.g(x, y) == 2 and self.g(x, y + 1) == 1): self.log.append('stairs %s: %x' % ((x, y), T[y][x])); continue
            T[y][x] = ts.stair; self.col[y][x] = 0; self.el[y][x] = 0
        for x, y in self.exits:
            if not (all(T[y + 1][x + i] in (0x289, 0x2d7) for i in (-1, 0, 1))): self.log.append('exit %s %s' % ((x, y), [hex(T[y + 1][x + i]) for i in (-1, 0, 1)])); continue
            T[y][x] = 0x287
            for i, t in ((-1, 0x2c8), (0, 0x2c9), (1, 0x2ca)): T[y + 1][x + i] = t
        for x, y in self.ups:
            if not (T[y - 1][x] == 0x299): self.log.append('ladder %s %x' % ((x, y), T[y - 1][x])); continue
            T[y - 1][x], T[y][x] = 0x28f, 0x297
        for x, y in self.free: T[y - 1][x], T[y][x] = 0x28e, 0x296; self.col[y - 1][x] = 1; self.over[x, y - 1] = 'ladder'
        for i, (a, b) in enumerate(self.downs):
            x, y = min((q for q in self.cells() if T[q[1]][q[0]] == FLOOR and self.el[q[1]][q[0]]), key=lambda q: abs(q[0] - a) + abs(q[1] - b))
            if abs(x - a) + abs(y - b) > 2: self.log.append('ladder down moved %s %s' % ((a, b), (x, y)))
            self.downs[i] = (x, y); self.hold(x, y)
            for k, v in self.at.items():
                if v == (a, b): self.at[k] = (x, y)
        for x, y in self.doors:
            if not (T[y][x] == 0x299): self.log.append('door %s %x' % ((x, y), T[y][x])); continue
            T[y][x] = 0x294; self.col[y][x] = 0; self.el[y][x] = 3
        self._falls(); self.bare = [r[:] for r in self.T]
        self._patches()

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
        self.P = P
        for x, y in P:
            n = lambda i, j: (x + i, y + j) not in P
            u, d, l, r = n(0, -1), n(0, 1), n(-1, 0), n(1, 0)
            t = {(1, 0, 1, 0): 0x2f3, (1, 0, 0, 0): 0x2f4, (1, 0, 0, 1): 0x2f5, (0, 0, 1, 0): 0x2fb, (0, 0, 0, 1): 0x2fd, (0, 1, 1, 0): 0x303, (0, 1, 0, 0): 0x304, (0, 1, 0, 1): 0x305}.get(tuple(map(int, (u, d, l, r))))
            if t is None: t = 0x2f8 if n(-1, -1) else 0x2f9 if n(1, -1) else 0x300 if n(-1, 1) else 0x301 if n(1, 1) else 0x2fc
            self.T[y][x] = self.ts.alias.get(t, t)
            if self.ts.alias: self.nop.add((x, y))
        for x, y in self.downs: self.T[y][x] = self.ts.ladder_hole(self.T[y][x]); self.over[x, y] = 'ladder'

    # -- things (after draw)
    def prop(self, name, x, y, force=False):
        img, kinds = self.ts.props[name]
        for cy, row in enumerate(kinds):
            for cx, k in enumerate(row):
                if k == ' ': continue
                X, Y = x + cx, y + cy; t = self.T[Y][X]
                if self.el[Y][X] == 1: self.log.append('%s at %s is in the water' % (name, (X, Y))); continue
                if not force and (self.col[Y][X] and k != '^' or (X, Y) in self.over):
                    self.log.append('%s at %s is in the wall or on something' % (name, (X, Y)))
                new, kind = self.ts.put(name, cx, cy, t)
                self.T[Y][X] = new; self.over[X, Y] = name
                if kind == '#': self.col[Y][X] = 1
                self.keep.add((X, Y))

    def ladder_post(self, x, y):
        """A stone column behind a free-standing ladder (needs a prop 'post', 1 x 2)."""
        img = self.ts.props['post'][0].copy(); img.alpha_composite(View(self.ts.prim, self.ts.base_new()).layer(0x28e, 1), (0, 16))
        for k in (0, 1):
            im = img.crop((0, k * 16, 16, k * 16 + 16)); Y = y - 2 + k
            self.T[Y][x] = self.ts.add((self.ts.under(FLOOR) if k else self.ts.under(self.T[Y][x]) or self.ts.under(FLOOR)) + self.ts.pic(im, (self.ts.mypal, 8, 9, 10)), SOLID); self.col[Y][x] = 1; self.over[x, Y] = 'post'

    def post(self, x, y):
        """A wooden sign."""
        self.T[y][x] = 0x2cd; self.col[y][x] = 1; self.over[x, y] = 'sign'

    def on_wall(self, name, x, y):
        """Something painted on a wall tile."""
        img, kinds = self.ts.props[name]; v = View(self.ts.prim, self.ts.base_new())
        for cy, row in enumerate(kinds):
            for cx, k in enumerate(row):
                X, Y = x + cx, y + cy
                if k == '.': self.T[Y][X], _ = self.ts.put(name, cx, cy, self.T[Y][X]); self.over[X, Y] = name; self.keep.add((X, Y)); continue
                if self.T[Y][X] != 0x299: self.log.append('%s: no wall at %s' % (name, (X, Y))); continue
                im = v.layer(0x291, 1); im.alpha_composite(v.layer(0x299, 1)); im.alpha_composite(img.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16)))
                self.T[Y][X] = self.ts.add(self.ts.pic(im) + (0,) * 4, 0x20000000); self.over[X, Y] = name

    def on_walls(self, name, n, box=None, seed=7):
        """Put a wall picture on n good places, far from each other."""
        img, kinds = self.ts.props[name]; w = len(kinds[0]); two = len(kinds) > 1
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        ok = [(x, y) for x, y in self.cells() if x0 <= x <= x1 - w and y0 <= y < y1 and all(self.bare[y][x + i] == 0x299 and self.T[y][x + i] == 0x299 and self.walk(x + i, y + 1) and (not two or (self.T[y + 1][x + i] in (FLOOR, 0x2d9) and (x + i, y + 1) not in self.keep)) for i in range(w))]
        r = random.Random(seed); r.shuffle(ok); got = []
        for p in ok:
            if len(got) < n and all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 8 for q in got): got.append(p); self.on_wall(name, *p)
        return got

    def tiles(self, rows, x, y, solid=None):
        for j, r in enumerate(rows):
            for i, t in enumerate(r):
                if t is None: continue
                self.T[y + j][x + i] = t; self.over[x + i, y + j] = 'tile'
                if solid is not None: self.col[y + j][x + i] = int(solid)

    def walk(self, x, y): return 0 <= x < self.w and 0 <= y < self.h and not self.col[y][x]

    def waterfall(self, x, y, w=3, h=4):
        """Before settle: a groove in the wall above a lake; the lowest row of the fall is y + h - 1."""
        self.rect(x, y, x + w - 1, y + h, 0); self.rect(x - 2, y - 2, x + w + 1, y - 1, 9)
        for j in range(h - 1): self.rect(x - 2, y + j, x - 1, y + j, 9); self.rect(x + w, y + j, x + w + 1, y + j, 9)
        self.falls = getattr(self, 'falls', []) + [(x, y, w, h)]

    def _falls(self):
        for x, y, w, h in getattr(self, 'falls', []):
            for i in range(w):
                X = x + i; self.T[y - 1][X] = self.ts.cave_arch()
                for j in range(h): self.T[y + j][X] = 0x127 if j == 0 else 0x137 if j == h - 1 else 0x12f; self.col[y + j][X] = 1; self.el[y + j][X] = 0

    def bridge(self, name, cells):
        """Planks over water; walk on them at floor height."""
        for x, y in cells:
            assert self.lv[y][x] == 0, 'bridge on land %s' % ((x, y),)
            self.T[y][x] = self.ts.add(tuple(self.ts.prim.metatiles[0x12b][:4]) + self.ts.pic(self.ts.props[name][0]), 0x20000000)
            self.col[y][x] = 0; self.el[y][x] = 3; self.over[x, y] = name

    def _simple(self, x, y):
        """Can this floor tile be blocked without cutting the way?"""
        ring = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
        f = [self.walk(x + i, y + j) and self.el[y + j][x + i] in (self.el[y][x], 0) for i, j in ring]
        if sum(f) < 3: return False
        # floor sides must stay joined around the tile
        runs = sum(1 for i in range(8) if f[i] and not f[i - 1])
        side = [i for i in (0, 2, 4, 6) if f[i]]
        return runs == 1 and len(side) >= 1

    def rubble(self, much=.5, big=.45, scatter=.012, extra=None, seed=None):
        """Rocks heaped along the walls, a few loose ones. extra: {prop name: chance} for more small props."""
        r = random.Random(seed or self.rng.random()); ph = [r.uniform(0, 6.3) for _ in range(3)]
        busy = lambda x, y: (x, y) in self.keep or (x, y) in self.over or (x, y) in self.nop
        ok = lambda x, y: self.walk(x, y) and self.el[y][x] in (3, 4) and not busy(x, y) and self.T[y][x] not in (0x284, 0x91, 0x287, 0x285, 0x297, 0x2fa)
        cells = [p for p in self.cells() if ok(*p)]
        def rank(p):
            x, y = p
            wall = sum(self.col[y + j][x + i] and (x + i, y + j) not in self.over for i in (-1, 0, 1) for j in (-1, 0, 1))
            n = math.sin(x * .45 + ph[0]) + math.sin(y * .55 + ph[1]) + math.sin((x - y) * .33 + ph[2])
            return wall, n
        for p in sorted(cells, key=lambda p: -rank(p)[0]):
            x, y = p; wall, n = rank(p)
            go = (wall >= 2 and n > 1.6 - much * 2.6 and r.random() < .8) or r.random() < scatter
            if not go or not ok(x, y) or not self._simple(x, y): continue
            if self.el[y][x] == 4 and self.T[y][x] in (0x2d0, 0x2d1, 0x2d2) and r.random() < .5: continue
            if extra and r.random() < sum(extra.values()):
                name = r.choices(list(extra), list(extra.values()))[0]
                self.prop(name, x, y); continue
            t = BIG if r.random() < big else SMALL
            if self.ts.stack and t == BIG and ok(x, y - 1) and self._simple(x, y) and r.random() < .35:
                self.col[y][x] = 1
                if self._simple(x, y - 1):
                    a, b = self.ts.rock_on(STACK[0], self.T[y - 1][x]), self.ts.rock_on(STACK[1], self.T[y][x])
                    self.T[y - 1][x], self.T[y][x] = a, b; self.col[y - 1][x] = 1
                    self.over[x, y] = self.over[x, y - 1] = 'rock'; continue
            self.T[y][x] = self.ts.rock_on(t, self.T[y][x]); self.col[y][x] = 1; self.over[x, y] = 'rock'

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
    k = lambda x, y: norm(c.ts.real.get(c.bare[y][x], c.bare[y][x]))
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


# ------------------------------------------------------------------ pixel art for props (own drawings)
def canvas(tw, th):
    im = Image.new('RGBA', (tw * 16, th * 16)); return im, ImageDraw.Draw(im)


def outline(im, col, diag=False):
    """Dark line around a shape (inside the picture)."""
    o = im.copy(); w, h = im.size; a = im.load(); b = o.load()
    n8 = ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (-1, -1), (1, -1), (-1, 1)) if diag else ())
    for y in range(h):
        for x in range(w):
            if a[x, y][3] == 0 and any(0 <= x + i < w and 0 <= y + j < h and a[x + i, y + j][3] for i, j in n8): b[x, y] = tuple(col) + (255,)
    return o


def art(rows, pal, tw=None):
    """Picture from letters."""
    h = len(rows); w = max(map(len, rows)); im = Image.new('RGBA', ((w + 15) // 16 * 16, (h + 15) // 16 * 16))
    ox, oy = (im.width - w) // 2, im.height - h
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c not in ' .': im.putpixel((x + ox, y + oy), tuple(pal[c]) + (255,))
    return im


def solid(tw, th, k='#'): return [k * tw] * th


def fitted(im, k='#'):
    """Blocks only where there is something to see."""
    return im, [''.join(k if im.crop((x, y, x + 16, y + 16)).getbbox() else ' ' for x in range(0, im.width, 16)) for y in range(0, im.height, 16)]


def crater(C, seed=3):
    """Burned hole left by something that fell from the sky, 4 x 3. C: outline, rim light, rim, dark, glow."""
    im, d = canvas(4, 3); r = random.Random(seed)
    for i in range(7):
        a = i * 3.1416 / 6.5 + 1.62; q = r.uniform(.86, 1.0); d.line((31.5 + math.cos(a) * 16, 23.5 + math.sin(a) * 11, 31.5 + math.cos(a) * 31 * q, 23.5 + math.sin(a) * 23 * q), fill=C[3], width=2)
    d.ellipse((8, 7, 55, 42), fill=C[0]); d.ellipse((9, 7, 54, 40), fill=C[1]); d.ellipse((11, 10, 53, 40), fill=C[2]); d.ellipse((14, 13, 50, 39), fill=C[3]); d.ellipse((18, 17, 46, 38), fill=C[0])
    for x, y in ((24, 28), (31, 32), (38, 27), (29, 24), (35, 33)): d.point((x, y), fill=C[4]); d.point((x + 1, y), fill=C[4])
    im.paste(im.crop((0, 0, 32, 48)).transpose(Image.FLIP_LEFT_RIGHT), (32, 0))
    return im


def pillar(S, th=3, broken=False, seed=1):
    """S: outline, light, mid, shade, dark."""
    im, d = canvas(1, th); H = th * 16; r = random.Random(seed)
    top = 5 if not broken else 3
    for x in range(2, 14):
        c = S[1] if x in (3, 4) else S[3] if x in (10, 11) else S[4] if x >= 12 else S[2]
        y0 = top if not broken else top + r.choice((0, 1, 2, 3, 3)) + (x // 5)
        d.line((x, y0, x, H - 6), fill=c)
    for x in (6, 9): d.line((x, top + 3, x, H - 8), fill=S[3])
    for y in range(top + 9, H - 8, 12): d.line((2, y, 13, y), fill=S[3]); d.line((3, y + 1, 5, y + 1), fill=S[1])
    if not broken:
        d.rectangle((1, 1, 14, 5), fill=S[2]); d.line((1, 1, 14, 1), fill=S[1]); d.line((1, 2, 12, 2), fill=S[1]); d.line((2, 5, 13, 5), fill=S[4]); d.line((14, 2, 14, 5), fill=S[4])
    d.rectangle((1, H - 6, 14, H - 2), fill=S[2]); d.line((1, H - 6, 13, H - 6), fill=S[1]); d.line((1, H - 2, 14, H - 2), fill=S[4]); d.line((14, H - 5, 14, H - 2), fill=S[4]); d.line((3, H - 7, 12, H - 7), fill=S[4])
    return outline(im, S[0])


def guardian(S, A):
    """Stone keeper with a round shield, 2 x 3 tiles. A: shield colours (dark, mid, light)."""
    im, d = canvas(2, 3)
    d.rectangle((3, 38, 28, 45), fill=S[2]); d.line((3, 38, 28, 38), fill=S[1]); d.line((3, 45, 28, 45), fill=S[4]); d.rectangle((25, 39, 28, 45), fill=S[3]); d.line((5, 41, 24, 41), fill=S[3])
    d.polygon([(7, 37), (8, 18), (12, 14), (19, 14), (23, 18), (24, 37)], fill=S[2]); d.polygon([(20, 15), (23, 18), (24, 37), (20, 37)], fill=S[3]); d.line((9, 19, 8, 36), fill=S[1])
    d.polygon([(10, 13), (10, 6), (13, 3), (18, 3), (21, 6), (21, 13)], fill=S[2]); d.polygon([(18, 3), (21, 6), (21, 13), (18, 13)], fill=S[3]); d.line((11, 6, 13, 4), fill=S[1]); d.line((10, 7, 10, 12), fill=S[1])
    d.polygon([(6, 9), (9, 6), (9, 10)], fill=S[2]); d.polygon([(25, 9), (22, 6), (22, 10)], fill=S[3])                         # winged helmet
    d.line((3, 6, 8, 9), fill=S[1]); d.line((28, 6, 23, 9), fill=S[3])
    d.rectangle((12, 8, 19, 9), fill=S[0]); d.point([(13, 8), (18, 8)], fill=A[2])
    d.ellipse((7, 17, 24, 35), fill=S[0]); d.ellipse((8, 18, 23, 34), fill=S[1]); d.ellipse((10, 20, 22, 33), fill=A[1]); d.chord((10, 20, 22, 33), 300, 90, fill=A[0])
    d.polygon([(16, 21), (19, 26), (16, 32), (13, 26)], fill=S[1]); d.polygon([(16, 21), (19, 26), (16, 32)], fill=S[3]); d.point([(12, 23), (13, 22)], fill=A[2])
    return outline(im, S[0])


def stele(S, th=2, mark=None, seed=0):
    """Standing stone with a carving."""
    im, d = canvas(1, th); H = th * 16; r = random.Random(seed)
    lean = r.choice((-1, 0, 1))
    d.polygon([(3, H - 2), (3, 8), (5 + lean, 3), (9 + lean, 1), (12, 6), (13, H - 2)], fill=S[2])
    d.polygon([(10, 4), (12, 7), (13, H - 2), (10, H - 2)], fill=S[3]); d.line((12, 8, 13, H - 2), fill=S[4]); d.line((4, 8, 4, H - 4), fill=S[1]); d.line((5 + lean, 4, 8 + lean, 2), fill=S[1]); d.line((3, H - 2, 13, H - 2), fill=S[4])
    if mark:
        for x, y in mark: d.point((x + 5, y + 8), fill=S[4]); d.point((x + 5, y + 9), fill=S[1])
    return outline(im, S[0])


MARKS = {'eye': [(0, 3), (1, 2), (2, 1), (3, 2), (4, 3), (3, 4), (2, 5), (1, 4), (2, 3)],
         'wing': [(0, 0), (1, 1), (2, 2), (3, 1), (4, 0), (0, 3), (1, 4), (2, 5), (3, 4), (4, 3)],
         'shield': [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (0, 1), (4, 1), (0, 2), (4, 2), (1, 3), (3, 3), (2, 4), (2, 1), (2, 2)],
         'wave': [(0, 1), (1, 0), (2, 1), (3, 2), (4, 1), (0, 5), (1, 4), (2, 5), (3, 6), (4, 5)]}


def shield_floor(C, n=5):
    """Round floor mosaic: a shield between two wings. C: dark, stone, stone shade, blue, deep blue, gold, pale."""
    im, d = canvas(n, n); W = n * 16; m = W / 2 - .5
    for y in range(W):
        for x in range(W):
            q = math.hypot(x - m, y - m) / (W / 2); a = math.atan2(y - m, x - m)
            if q > .98: continue
            c = C[0] if q > .94 else C[5] if q > .89 else C[0] if q > .86 else None
            if c is None and q > .70: c = C[4] if int((a + math.pi) / (2 * math.pi) * 24) % 2 else C[3]
            if c is None: c = C[0] if q > .67 else C[1]
            im.putpixel((x, y), tuple(c) + (255,))
    k = W / 80
    X = lambda v: [(int(m + a * k + .5), int(m + b * k + .5)) for a, b in v]
    for s in (-1, 1):
        for i, (o, h) in enumerate(((25, -13), (24, -6), (21, 1), (17, 8))):
            d.polygon(X([(s * 9, h - 1), (s * o, h - 6 + i), (s * (o - 2), h + i), (s * 9, h + 6)]), fill=C[6], outline=C[0])
            d.line(X([(s * 11, h + 3), (s * (o - 4), h - 1 + i)]), fill=C[2])
    d.polygon(X([(-12, -17), (0, -21), (12, -17), (12, 3), (7, 14), (0, 21), (-7, 14), (-12, 3)]), fill=C[5], outline=C[0])
    d.polygon(X([(-9, -14), (0, -17), (9, -14), (9, 2), (5, 11), (0, 16), (-5, 11), (-9, 2)]), fill=C[3], outline=C[0])
    d.polygon(X([(0, -16), (8, -13), (8, 2), (4, 10), (0, 15)]), fill=C[4])
    d.polygon(X([(0, -9), (4, -2), (0, 6), (-4, -2)]), fill=C[6], outline=C[5])
    return im


def brazier(S, F):
    im, d = canvas(1, 2)
    d.polygon([(5, 29), (6, 21), (9, 21), (10, 29)], fill=S[3]); d.line((6, 22, 6, 29), fill=S[1]); d.rectangle((3, 28, 12, 30), fill=S[2]); d.line((3, 30, 12, 30), fill=S[4])
    d.polygon([(2, 16), (13, 16), (11, 21), (4, 21)], fill=S[2]); d.line((2, 16, 13, 16), fill=S[1]); d.line((9, 21, 12, 17), fill=S[4])
    im = outline(im, S[0]); d = ImageDraw.Draw(im)
    d.polygon([(3, 15), (2, 11), (5, 8), (6, 3), (9, 6), (12, 9), (13, 12), (12, 15)], fill=F[0]); d.polygon([(5, 15), (4, 12), (7, 7), (10, 11), (11, 15)], fill=F[1]); d.polygon([(6, 15), (7, 11), (9, 13), (9, 15)], fill=F[2])
    return im


def skeleton(B, tw=7, th=4):
    """A huge sea lizard lying in the ground. B: outline, light, mid, dark."""
    im, d = canvas(tw, th); W, H = tw * 16, th * 16
    pt = lambda t: (26 + t * (W - 38), H * .40 + math.sin(t * 4.6 + .4) * H * .15 + t * 6)
    ribs = []
    for i in range(9):                                              # ribs
        t = .09 + i * .062; x, y = pt(t); l = [8, 11, 14, 16, 16, 15, 13, 10, 7][i]
        for s in (-1, 1):
            pts = [(x, y + s * 2), (x + 3, y + s * l * .55), (x + 1, y + s * l * .85), (x - 3, y + s * l)]
            ribs.append(pts)
    for i in range(27):                                             # spine
        t = i / 26; x, y = pt(t); r = 3.4 - 2.4 * max(0, t - .35)
        d.ellipse((x - r, y - r, x + r, y + r), fill=B[2]); d.line((x - r * .4, y - r * .7, x + r * .3, y - r * .7), fill=B[1]); d.line((x + r, y - r * .5, x + r, y + r), fill=B[3])
    for t, s, a in ((.14, 1, 11), (.14, -1, 9), (.60, 1, 10), (.60, -1, 8)):          # flippers
        x, y = pt(t); y += s * (12 if t < .3 else 3)
        d.polygon([(x - 2, y), (x + 4, y), (x + a, y + s * a * .8), (x + a - 4, y + s * a)], fill=B[2]); d.line((x + 1, y, x + a - 3, y + s * a * .8), fill=B[1]); d.line((x + 3, y, x + a - 1, y + s * a * .7), fill=B[3])
    x, y = pt(.02)                                                  # skull
    d.polygon([(1, y + 1), (8, y - 6), (17, y - 9), (24, y - 6), (26, y), (24, y + 6), (17, y + 8), (8, y + 6)], fill=B[2]); d.line([(2, y), (9, y - 5), (17, y - 8), (23, y - 5)], fill=B[1], width=2)
    d.line([(8, y + 5), (17, y + 7), (24, y + 5)], fill=B[3]); d.ellipse((15, y - 5, 20, y), fill=B[0]); d.line((2, y + 1, 14, y + 2), fill=B[0])
    for i in range(3, 14, 2): d.point((i, y + 2), fill=B[1]); d.point((i, y), fill=B[1])
    im = outline(im, B[0]); top = im.copy(); d = ImageDraw.Draw(im)
    for pts in ribs:
        d.line([(a + 1, b) for a, b in pts], fill=B[0]); d.line(pts, fill=B[2]); d.line(pts[:3], fill=B[1])
    im.alpha_composite(top)
    return im


def scaffold(C, tw=3, th=3):
    """Wooden staging: posts, planks and a ladder. C: outline, light, mid, dark."""
    im, d = canvas(tw, th); W, H = tw * 16, th * 16
    for x in (2, W - 5):
        d.rectangle((x, 8, x + 2, H - 2), fill=C[2]); d.line((x, 8, x, H - 2), fill=C[1]); d.line((x + 2, 8, x + 2, H - 2), fill=C[3])
    d.line((4, H - 4, W - 5, 18), fill=C[3], width=2); d.line((4, 18, W - 5, H - 4), fill=C[2], width=2)
    for y in (3, 14):
        d.rectangle((0, y, W - 1, y + 5), fill=C[2]); d.line((0, y, W - 1, y), fill=C[1]); d.line((0, y + 5, W - 1, y + 5), fill=C[3])
        for x in range(11, W, 13): d.line((x, y, x, y + 5), fill=C[3])
    x = W // 2 - 4
    for a in (x, x + 7): d.line((a, 10, a, H - 1), fill=C[1])
    for y in range(12, H, 4): d.line((x, y, x + 7, y), fill=C[2])
    return outline(im, C[0])


def fence(C, kind='h'):
    """Posts and rope: h, v or a single post p."""
    im, d = canvas(1, 1)
    if kind == 'h':
        d.line([(0, 8), (4, 10), (8, 8), (12, 10), (15, 8)], fill=C[4]); d.line([(0, 9), (4, 11), (8, 9), (12, 11), (15, 9)], fill=C[0])
    if kind == 'v': d.line((8, 0, 8, 15), fill=C[4]); d.line((9, 0, 9, 15), fill=C[0])
    d.rectangle((7, 3, 9, 14), fill=C[2]); d.line((7, 3, 7, 14), fill=C[1]); d.line((9, 4, 9, 14), fill=C[3]); d.line((6, 15, 10, 15), fill=C[0]); d.line((7, 2, 9, 2), fill=C[0]); d.line((6, 3, 6, 14), fill=C[0]); d.line((10, 3, 10, 14), fill=C[0])
    return im


def rails(C, kind):
    """Mine track pieces: h, v, or end e. C: outline, light(steel), mid(steel), wood, wood dark."""
    im, d = canvas(1, 1)
    if kind == 'h':
        for x in (2, 7, 12): d.rectangle((x, 2, x + 2, 14), fill=C[3]); d.line((x + 2, 2, x + 2, 14), fill=C[4])
        for y in (4, 11): d.line((0, y, 15, y), fill=C[1]); d.line((0, y + 1, 15, y + 1), fill=C[2])
    else:
        for y in (2, 7, 12): d.rectangle((1, y, 14, y + 2), fill=C[3]); d.line((1, y + 2, 14, y + 2), fill=C[4])
        for x in (3, 11): d.line((x, 0, x, 15), fill=C[1]); d.line((x + 1, 0, x + 1, 15), fill=C[2])
    return im


def cart(C, G):
    im, d = canvas(1, 1)
    d.polygon([(1, 5), (14, 5), (12, 13), (3, 13)], fill=C[2]); d.line((1, 5, 14, 5), fill=C[1]); d.line((2, 6, 4, 12), fill=C[1]); d.line((9, 12, 13, 6), fill=C[4]); d.line((3, 9, 12, 9), fill=C[4])
    d.ellipse((2, 1, 7, 6), fill=G[0]); d.ellipse((6, 0, 12, 6), fill=G[1]); d.point([(4, 2), (8, 1), (9, 2)], fill=G[2])
    d.line((1, 6, 14, 6), fill=C[0]); d.ellipse((3, 12, 6, 15), fill=C[4]); d.ellipse((9, 12, 12, 15), fill=C[4])
    return outline(im, C[0])


def lamp(C, G):
    """Work light on a pole."""
    im, d = canvas(1, 2)
    d.line((7, 12, 7, 28), fill=C[1]); d.line((8, 12, 8, 28), fill=C[3]); d.line((4, 30, 7, 26), fill=C[2]); d.line((11, 30, 8, 26), fill=C[2])
    d.rectangle((3, 3, 12, 11), fill=C[2]); d.rectangle((4, 4, 11, 10), fill=G[0]); d.rectangle((5, 5, 8, 7), fill=G[1]); d.line((3, 11, 12, 11), fill=C[3])
    return outline(im, C[0])


def ammonite(B, r=6.5, turns=2.3):
    im, d = canvas(1, 1)
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5; q = math.hypot(dx, dy)
            if q > r + .4: continue
            a = math.atan2(dy, dx) / (2 * math.pi) % 1; s = (q / r * turns - a) % 1
            c = B[0] if q > r - .5 else B[3] if s < .22 else B[1] if s < .6 and dx + dy < 2 else B[2]
            im.putpixel((x, y), tuple(c) + (255,))
    return im


def bones(B):
    im, d = canvas(1, 1)
    for a, b in (((3, 11), (12, 5)), ((4, 4), (11, 12))):
        d.line(a + b, fill=B[2], width=2); d.line(a + b, fill=B[1])
        for x, y in (a, b): d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=B[1]); d.point((x + 1, y + 1), fill=B[3])
    return outline(im, B[0])


def crates(C, tw=2):
    """A wide wooden box, tw x 2 tiles."""
    im, d = canvas(tw, 2); W = tw * 16
    d.rectangle((1, 4, W - 2, 16), fill=C[2]); d.rectangle((1, 17, W - 2, 29), fill=C[3])
    d.rectangle((2, 5, W - 3, 15), outline=C[1]); d.line((3, 15, W - 3, 15), fill=C[3])
    for x in range(8, W - 4, 8): d.line((x, 6, x, 14), fill=C[3]); d.line((x, 19, x, 28), fill=C[0])
    d.line((1, 17, W - 2, 17), fill=C[1]); d.rectangle((1, 18, 4, 29), fill=C[2]); d.rectangle((W - 5, 18, W - 2, 29), fill=C[2]); d.line((5, 27, W - 6, 19), fill=C[2], width=2)
    half = im.crop((0, 0, W // 2, 32)).transpose(Image.FLIP_LEFT_RIGHT); im.paste(half, (W - W // 2, 0))
    return outline(im, C[0])


def tidepool(W, K, R, big=False, star=None):
    """Little pool in the rock. W: water light, mid, deep; K: rim light, dark."""
    n = 2 if big else 1; im, d = canvas(n, n); S = n * 16
    d.ellipse((0, 1 + n, S - 1, S - 2), fill=K[1]); d.ellipse((1, 1 + n, S - 2, S - 3), fill=K[0]); d.ellipse((2, 3 + n, S - 3, S - 4), fill=W[2]); d.ellipse((3, 5 + n, S - 4, S - 4), fill=W[1])
    d.line((S // 3, S // 2, S // 2, S // 2), fill=W[0]); d.line((S // 2 + 1, S * 2 // 3, S * 2 // 3 + 1, S * 2 // 3), fill=W[0])
    if star:
        x, y = (9, 19) if big else (8, 9)
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5; d.line((x, y, x + math.cos(a) * 3, y + math.sin(a) * 3), fill=star[0])
        d.point((x, y), fill=star[1])
    return im


def coral(C, kind=0):
    im, d = canvas(1, 1)
    br = [((7, 14), (7, 8), (4, 4)), ((7, 10), (11, 7), (12, 3)), ((7, 12), (3, 10), (2, 8)), ((8, 13), (12, 11), (13, 9)), ((7, 8), (8, 3))] if kind == 0 else \
        [((8, 14), (8, 5)), ((8, 11), (4, 8), (4, 4)), ((8, 9), (12, 6), (12, 2)), ((4, 8), (1, 7))]
    for b in br: d.line(b, fill=C[2], width=2)
    for b in br: d.line(b, fill=C[1])
    for b in br: d.point(b[-1], fill=C[3])
    return outline(im, C[0])


def shell(C):
    return art(['....oooo....', '..oolmlmoo..', '.olmlmlmlmo.', '.omlmlmlmlo.', 'olmlmlmlmlmo', '.oomlmlmloo.', '...oomloo...', '....oooo....', '............', '............'], {'o': C[0], 'l': C[1], 'm': C[2]})


def rowboat(C):
    im, d = canvas(3, 2)
    d.polygon([(1, 13), (6, 7), (40, 7), (46, 13), (40, 25), (8, 25)], fill=C[2]); d.polygon([(5, 13), (8, 10), (38, 10), (41, 13), (38, 18), (8, 18)], fill=C[3])
    d.line([(1, 13), (6, 7), (40, 7), (46, 13)], fill=C[1]); d.line([(6, 21), (42, 21)], fill=C[3]); d.line([(4, 17), (44, 17)], fill=C[1])
    for x in (14, 24, 33): d.rectangle((x, 10, x + 2, 18), fill=C[2]); d.line((x, 10, x, 18), fill=C[1])
    d.line((26, 3, 44, 22), fill=C[1]); d.polygon([(43, 20), (47, 25), (44, 27), (41, 23)], fill=C[2])
    return outline(im, C[0])


def mushrooms(C, kind=0):
    """Glowing mushrooms. C: outline, cap light, cap, cap dark, stem light, stem."""
    im, d = canvas(1, 1)
    def one(x, y, r):
        d.rectangle((x - 1, y, x + 1, y + r + 1), fill=C[4]); d.line((x + 1, y, x + 1, y + r + 1), fill=C[5])
        d.pieslice((x - r, y - r, x + r, y + r), 180, 360, fill=C[2]); d.line((x - r, y, x + r, y), fill=C[3]); d.point([(x - r + 2, y - 2), (x, y - r + 1), (x - 1, y - r + 2)], fill=C[1])
    for q in ([(5, 9, 4), (11, 11, 3)], [(10, 7, 5), (4, 12, 3)], [(8, 8, 6)])[kind]: one(*q)
    return outline(im, C[0])


def big_mushroom(C):
    im, d = canvas(2, 2)
    d.polygon([(12, 28), (13, 14), (19, 14), (21, 28)], fill=C[4]); d.polygon([(17, 14), (19, 14), (21, 28), (18, 28)], fill=C[5])
    d.pieslice((2, 2, 30, 28), 180, 360, fill=C[2]); d.pieslice((4, 3, 24, 22), 180, 300, fill=C[1]); d.pieslice((6, 5, 28, 26), 180, 360, fill=C[2]); d.rectangle((3, 14, 29, 16), fill=C[3])
    for x, y, r in ((9, 9, 2), (17, 6, 2), (23, 11, 2), (14, 12, 1)): d.ellipse((x - r, y - r, x + r, y + r), fill=C[1])
    return outline(im, C[0])


def spike(S, th=2, seed=0):
    """Stalagmite."""
    im, d = canvas(1, th); H = th * 16
    d.polygon([(2, H - 2), (5, H - 12), (7, 2), (9, 2), (11, H - 11), (13, H - 2)], fill=S[2]); d.polygon([(8, 2), (9, 2), (11, H - 11), (13, H - 2), (9, H - 2)], fill=S[3]); d.line((7, 4, 5, H - 10), fill=S[1])
    for y in range(9, H - 3, 6): d.line((6, y, 9, y + 1), fill=S[4])
    return outline(im, S[0])


def planks(C, kind='h'):
    """Foot bridge: h = walk left-right, v = walk up-down."""
    im, d = canvas(1, 1)
    if kind == 'h':
        d.rectangle((0, 2, 15, 13), fill=C[2])
        for x in (0, 5, 10): d.line((x, 2, x, 13), fill=C[3]); d.line((x + 1, 2, x + 1, 13), fill=C[1])
        for y in (1, 14): d.line((0, y, 15, y), fill=C[0])
        d.line((0, 2, 15, 2), fill=C[4]); d.line((0, 13, 15, 13), fill=C[4])
    else:
        d.rectangle((2, 0, 13, 15), fill=C[2])
        for y in (0, 5, 10): d.line((2, y, 13, y), fill=C[3]); d.line((2, y + 1, 13, y + 1), fill=C[1])
        for x in (1, 14): d.line((x, 0, x, 15), fill=C[0])
        d.line((2, 0, 2, 15), fill=C[4]); d.line((13, 0, 13, 15), fill=C[4])
    return im


def slab(S, mark='shield'):
    """Low carved stone to read, 1 tile."""
    im, d = canvas(1, 1)
    d.polygon([(2, 14), (2, 4), (4, 2), (12, 2), (13, 4), (13, 14)], fill=S[2]); d.line((3, 4, 3, 13), fill=S[1]); d.line((4, 2, 11, 2), fill=S[1]); d.line((13, 5, 13, 14), fill=S[4]); d.line((2, 14, 13, 14), fill=S[4])
    for x, y in MARKS[mark]: d.point((x + 5, y + 5), fill=S[4])
    return outline(im, S[0])


def altar(S, A):
    im, d = canvas(3, 2)
    d.rectangle((2, 12, 45, 30), fill=S[3]); d.rectangle((1, 7, 46, 14), fill=S[2]); d.line((1, 7, 46, 7), fill=S[1]); d.line((2, 15, 45, 15), fill=S[4]); d.line((2, 30, 45, 30), fill=S[4])
    for x in (7, 19, 31): d.rectangle((x, 18, x + 9, 27), fill=S[2]); d.rectangle((x, 18, x + 9, 27), outline=S[4]); d.polygon([(x + 5, 20), (x + 8, 23), (x + 5, 26), (x + 2, 23)], fill=A[1])
    d.ellipse((17, 2, 30, 11), fill=A[0]); d.ellipse((18, 2, 29, 9), fill=A[1]); d.line((20, 4, 23, 4), fill=A[2])
    return outline(im, S[0])


def heap(C, tw=2):
    """Pile of dug-out earth."""
    im, d = canvas(tw, 1); W = tw * 16; r = random.Random(4)
    d.polygon([(1, 14), (W * .2, 7), (W * .38, 3), (W * .55, 4), (W * .8, 8), (W - 2, 14)], fill=C[2]); d.polygon([(W * .55, 4), (W * .8, 8), (W - 2, 14), (W * .5, 14)], fill=C[3]); d.line((W * .2, 7, W * .38, 4), fill=C[1])
    for _ in range(tw * 7): x, y = r.randrange(4, W - 5), r.randrange(8, 14); d.point((x, y), fill=r.choice((C[1], C[3])))
    return outline(im, C[0])


def ripples(C, tw=2, th=1, seed=0):
    """Wind lines in the sand (floor picture)."""
    im, d = canvas(tw, th); r = random.Random(seed)
    for y in range(3, th * 16, 5):
        o = r.uniform(0, 6)
        for x in range(1, tw * 16 - 1):
            yy = y + math.sin(x * .35 + o) * 1.3
            if math.sin(x * .13 + o * 2) > -.5: im.putpixel((x, min(th * 16 - 1, int(yy))), tuple(C[0]) + (255,)); im.putpixel((x, min(th * 16 - 1, int(yy) + 1)), tuple(C[1]) + (255,))
    return im


def beam(im_floor, C, tw, th):
    """Daylight falling on the floor: the floor picture, brighter, in a soft oval."""
    im, d = canvas(tw, th); W, H = im.size
    for y in range(H):
        for x in range(W):
            q = math.hypot((x - W / 2 + .5) / (W / 2), (y - H / 2 + .5) / (H / 2))
            if q > 1 or (q > .8 and (x + y) % 2): continue
            r, g, b, _ = im_floor.getpixel((x % 16, y % 16))
            v = (r + g + b) / 3; k = min(range(len(C)), key=lambda i: abs(sum(C[i]) / 3 - v - 34))
            im.putpixel((x, y), tuple(C[k]) + (255,))
    return im


def patch_family(floor, C, rng, edge=None):
    """The 13 tiles of a second kind of ground, for a set that has none. C: colours (light, mid, dark), edge colour."""
    r = random.Random(rng); tex = Image.new('RGBA', (16, 16)); T = tex.load()
    for y in range(16):
        for x in range(16): T[x, y] = tuple(C[1]) + (255,)
    for _ in range(5):
        x, y = r.randrange(16), r.randrange(16)
        for i in range(r.randrange(3, 6)): T[(x + i) % 16, y] = tuple(C[0]) + (255,)
        x, y = r.randrange(16), r.randrange(16)
        for i in range(r.randrange(2, 5)): T[(x + i) % 16, y] = tuple(C[2]) + (255,)
    out = {}
    names = {0x2f3: 'ul', 0x2f4: 'u', 0x2f5: 'ur', 0x2fb: 'l', 0x2fc: '', 0x2fd: 'r', 0x303: 'dl', 0x304: 'd', 0x305: 'dr', 0x2f8: 'A', 0x2f9: 'B', 0x300: 'C', 0x301: 'D'}
    wob = [2, 2, 3, 3, 2, 1, 1, 2, 3, 3, 2, 2, 1, 1, 2, 2]
    for t, s in names.items():
        im = tex.copy(); p = im.load()
        for y in range(16):
            for x in range(16):
                q = []
                if 'u' in s: q.append(y - wob[x])
                if 'd' in s: q.append(15 - y - wob[x])
                if 'l' in s: q.append(x - wob[y])
                if 'r' in s: q.append(15 - x - wob[y])
                if s in 'ABCD' and s:
                    cx, cy = (0 if s in 'AC' else 15), (0 if s in 'AB' else 15); q.append(math.hypot(x - cx, y - cy) - 3)
                if len(q) == 2 and min(q) < 5: q.append(5 - math.hypot(5 - min(q[0], 5), 5 - min(q[1], 5)))
                m = min(q) if q else 9
                if m < 0: p[x, y] = (0, 0, 0, 0)
                elif m < 1.01: p[x, y] = tuple(C[3]) + (255,)
        out[t] = im
    return out


def trickle(W):
    """Water running down a wall into a puddle, 2 x 2 (upper row lies on the wall)."""
    im, d = canvas(2, 2)
    d.line((15, 2, 15, 17), fill=W[1], width=3); d.line((15, 0, 15, 17), fill=W[2]); d.line((17, 6, 17, 16), fill=W[0])
    d.chord((2, 8, 29, 26), 0, 180, fill=W[1]); d.rectangle((3, 16, 28, 17), fill=W[1]); d.arc((2, 8, 29, 26), 0, 180, fill=W[0]); d.line((8, 19, 13, 19), fill=W[2]); d.line((18, 21, 22, 21), fill=W[2]); d.line((11, 17, 20, 17), fill=W[2])
    im.paste((0, 0, 0, 0), (0, 0, 13, 16)); im.paste((0, 0, 0, 0), (19, 0, 32, 16))
    return im


def console(C, screen, ok, bad):
    """Field computer, 3 x 2. C: outline, light, mid."""
    im, d = canvas(3, 2); dark = C[0]
    d.rectangle((1, 14, 46, 30), fill=C[2]); d.line((1, 14, 46, 14), fill=C[1]); d.rectangle((3, 20, 44, 28), outline=dark)
    for x in (16, 31): d.line((x, 20, x, 28), fill=dark)
    d.rectangle((4, 2, 25, 14), fill=C[2]); d.rectangle((6, 4, 23, 12), fill=dark); d.line([(7, 9), (10, 9), (12, 5), (14, 11), (16, 8), (22, 8)], fill=screen)
    d.rectangle((29, 5, 43, 14), fill=C[1]); d.rectangle((31, 7, 41, 10), fill=dark)
    for i, c in enumerate((ok, bad, ok, screen)): d.rectangle((31 + i * 3, 12, 32 + i * 3, 13), fill=c)
    for x, c in ((6, ok), (20, bad), (35, ok)): d.rectangle((x, 23, x + 2, 25), fill=c)
    d.line((5, 16, 42, 16), fill=C[1]); d.line((8, 17, 38, 17), fill=dark)
    return outline(im, dark)


def tank(C, fluid, B):
    """Glass tank with a fossil in it, 2 x 3."""
    im, d = canvas(2, 3); dark = C[0]
    d.rectangle((3, 9, 28, 38), fill=fluid); d.line((6, 11, 6, 36), fill=C[1]); d.line((7, 11, 7, 26), fill=C[1])
    for x in range(28, 29): d.line((x, 9, x, 38), fill=C[2])
    d.ellipse((11, 17, 22, 28), fill=B[2]); d.ellipse((13, 19, 20, 26), fill=B[1]); d.ellipse((15, 21, 18, 24), fill=B[3]); d.point([(10, 14), (24, 30), (22, 13), (11, 33)], fill=C[1])
    d.rectangle((1, 2, 30, 9), fill=C[2]); d.line((1, 2, 30, 2), fill=C[1]); d.line((1, 9, 30, 9), fill=dark); d.rectangle((1, 38, 30, 46), fill=C[2]); d.line((1, 38, 30, 38), fill=C[1]); d.line((4, 42, 14, 42), fill=dark); d.rectangle((22, 41, 26, 43), fill=B[1])
    return outline(im, dark)


def banner(C, red):
    """HELIX sign on a post."""
    im, d = canvas(1, 1)
    d.line((7, 10, 7, 14), fill=C[2]); d.line((8, 10, 8, 14), fill=C[2]); d.rectangle((2, 2, 13, 10), fill=C[1])
    for i in range(10):
        y = 6 + math.sin(i * .75) * 2.4; z = 6 - math.sin(i * .75) * 2.4
        d.point((3 + i, int(y + .5)), fill=red); d.point((3 + i, int(z + .5)), fill=C[0])
    return outline(im, C[0])


def crack(S):
    im, d = canvas(1, 1); d.line([(1, 5), (5, 7), (7, 5), (10, 9), (14, 11)], fill=S[4]); d.line([(7, 5), (8, 2)], fill=S[4]); d.line([(10, 10), (8, 13)], fill=S[4]); d.line([(1, 6), (5, 8)], fill=S[1])
    return im


def windgap(S, dark, wind):
    """A narrow split in the wall that breathes."""
    im, d = canvas(1, 1)
    d.polygon([(8, 0), (10, 4), (9, 8), (11, 15), (6, 15), (7, 9), (5, 5)], fill=dark); d.line([(10, 4), (9, 8), (11, 14)], fill=S[1]); d.line([(5, 5), (7, 9), (6, 14)], fill=S[4])
    d.line([(8, 9), (8, 13)], fill=wind); d.point([(7, 6), (9, 14)], fill=wind)
    return im


def shutter(C, stripe, vertical=False):
    """Steel gate with warning stripes: 1 x 2 across a corridor that runs left-right, or 3 x 1."""
    im, d = canvas(1, 2) if vertical else canvas(3, 1); W, H = im.size
    if vertical:
        d.rectangle((4, 1, 11, 30), fill=C[2]); d.line((5, 1, 5, 30), fill=C[1])
        for y in range(3, 28, 8): d.polygon([(5, y + 4), (10, y), (10, y + 3), (5, y + 7)], fill=stripe)
    else:
        d.rectangle((1, 2, W - 2, 14), fill=C[2]); d.line((1, 2, W - 2, 2), fill=C[1])
        for x in range(4, W - 8, 8): d.polygon([(x + 4, 4), (x + 7, 4), (x + 3, 12), (x, 12)], fill=stripe)
    return outline(im, C[0])


def stone_door(S, A):
    """Sealed temple door, 3 x 1."""
    im, d = canvas(3, 1)
    d.rectangle((1, 1, 46, 14), fill=S[2]); d.line((1, 1, 46, 1), fill=S[1]); d.line((1, 14, 46, 14), fill=S[4]); d.line((23, 2, 23, 13), fill=S[0]); d.line((24, 2, 24, 13), fill=S[1])
    for x in (10, 36): d.ellipse((x - 5, 3, x + 5, 12), fill=S[3]); d.polygon([(x, 4), (x + 3, 7), (x, 11), (x - 3, 7)], fill=A[1])
    return outline(im, S[0])


def small_tent(C, D):
    """Work tent, 3 x 2: canvas in colours C (light, mid, dark), D outline."""
    im, d = canvas(3, 2)
    d.polygon([(2, 30), (15, 4), (34, 4), (46, 30)], fill=C[1]); d.polygon([(2, 30), (15, 4), (25, 30)], fill=C[0]); d.polygon([(10, 30), (15, 11), (20, 30)], fill=D)
    for x in (30, 37): d.line((x - 4, 5, x + 3, 29), fill=C[2])
    d.line((15, 4, 34, 4), fill=C[0])
    return outline(im, D)
