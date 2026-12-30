"""Kit for the gym rooms (gyms.py): a room is painted as a picture on three sheets, then cut into GBA tiles.

  lo   the floor and walls (no holes)        mid  things on the floor (people walk in front)      top  drawn over people
A Room has a draw(canvas, state) function. state holds the puzzle parts ({'raft': 0}); every part is painted in each of its
positions and the cells that change become the setmetatile lists of the scripts. TileSet packs colours into 13 palettes of 15
and tiles into 640 + 384, and writes gTileset_<Name> (primary) + gTileset_<Name>Two (secondary). Existing sets are only read."""
import json, os, re, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path[:0] = ['dev_scripts/maps', 'dev_scripts/gen4']
import shmap

FLOOR, WALL = 0, 1
MB = dict(ice=0x20, sand=0x21, puddle=0x16, shallow=0x17, exit=0x65, east=0x40, west=0x41, north=0x42, south=0x43, jump=0x3b, jumpE=0x38, jumpW=0x39, counter=0x80)


def snap(a): return np.clip(np.asarray(a).round().astype(int), 0, 255) // 8 * 8


class Canvas:
    def __init__(self, w, h, void=(16, 16, 32)):
        self.w, self.h = w, h
        self.lo = np.zeros((h * 16, w * 16, 3), float); self.lo[:] = void
        self.mid, self.top = (np.zeros((h * 16, w * 16, 4), float) for _ in range(2))
        self.solid = np.ones((h, w), int); self.beh = np.zeros((h, w), int)
        self.Y, self.X = np.mgrid[0:h * 16, 0:w * 16]
        self.marks = {}

    # ---- cells and masks
    def cells(self, art, chars, x0=0, y0=0):
        return {(x0 + i, y0 + j) for j, r in enumerate(art) for i, c in enumerate(r) if c in chars}
    def mask(self, cells):
        g = np.zeros((self.h, self.w), bool)
        for x, y in cells:
            if 0 <= x < self.w and 0 <= y < self.h: g[y, x] = True
        return g.repeat(16, 0).repeat(16, 1)
    def walk(self, cells, beh=None):
        for x, y in cells:
            self.solid[y, x] = 0
            if beh is not None: self.beh[y, x] = MB.get(beh, beh)
    def block(self, cells):
        for x, y in cells: self.solid[y, x] = 1; self.beh[y, x] = 0

    # ---- paint
    def paint(self, mask, col, layer='lo'):
        """col: one colour, or a picture (h, w, 3) the size of the room"""
        L = getattr(self, layer); col = np.asarray(col, float)
        L[mask, :3] = col[mask][:, :3] if col.ndim == 3 else col[:3]
        if layer != 'lo': L[mask, 3] = 255
        if layer == 'lo': self.mid[mask] = 0
    def shade(self, mask, k=(.76, .76, .86)):
        """darken the floor (things standing on it stay as they are)"""
        if np.isscalar(k): k = (k,) * 3
        self.lo[mask] *= k
    def glow(self, cx, cy, r, col, amt=(.16, .3), layer='lo', ry=None):
        """soft light in rings with a dithered edge"""
        d = np.hypot((self.X - cx + .5) / r, (self.Y - cy + .5) / (ry or r)); n = len(amt)
        dith = ((self.X + self.Y) % 2) * .5 / n * .5
        step = np.clip(((1 - d + dith) * n).astype(int), 0, n) * (d < 1)
        for i, a in enumerate(amt):
            m = step == i + 1 if i < n - 1 else step >= n
            self.lo[m] = self.lo[m] * (1 - a) + np.array(col) * a
    def put(self, im, px, py, foot=None, layer=None, shadow=None):
        """paste a small RGBA picture with its top left on pixel (px, py). foot: cells it stands on (made solid); what sticks out above them covers people."""
        a = np.array(im.convert('RGBA')).astype(float); H, W = a.shape[:2]
        x0, y0 = max(0, px), max(0, py); x1, y1 = min(self.w * 16, px + W), min(self.h * 16, py + H)
        if shadow is not None:
            sm = np.zeros(self.X.shape, bool); s = np.array(shadow.convert('L')) > 0 if isinstance(shadow, Image.Image) else shadow
            if isinstance(s, np.ndarray): sm[y0:y1, x0:x1] = s[y0 - py:y1 - py, x0 - px:x1 - px]
            self.shade(sm)
        m = np.zeros(self.X.shape, bool); m[y0:y1, x0:x1] = a[y0 - py:y1 - py, x0 - px:x1 - px, 3] > 127
        full = np.zeros(self.X.shape + (4,)); full[y0:y1, x0:x1] = a[y0 - py:y1 - py, x0 - px:x1 - px]
        if foot: self.block(foot)
        if layer: up = np.full(m.shape, layer == 'top')
        elif foot:
            solidcells = {(x, y) for y in range(self.h) for x in range(self.w) if self.solid[y, x]}
            up = ~self.mask(solidcells)
            low = max(y for _, y in foot) * 16 + 16 - 16 * len({y for _, y in foot}); up &= self.Y < low
        else: up = np.zeros(m.shape, bool)
        for M, L in ((m & ~up, self.mid), (m & up, self.top)):
            L[M] = full[M]; L[M, 3] = 255
        # what stood on the top sheet behind this thing is hidden by it
        self.top[m & ~up] = 0

    def flat(self):
        o = self.lo.copy()
        for L in (self.mid, self.top):
            m = L[..., 3] > 0; o[m] = L[m, :3]
        return Image.fromarray(np.uint8(snap(o)))


# =================================================================================================== rooms
class Room:
    def __init__(self, mapname, tileset, w, h, draw, parts=None):
        assert (w + 15) * (h + 14) <= 10240
        self.map, self.ts, self.w, self.h, self.draw, self.parts = mapname, tileset, w, h, draw, parts or {}
        self.base = {k: 0 for k in self.parts}
        self.can = self.paint(self.base)
        self.alts = {}; owner = {}
        for k, n in self.parts.items():
            for v in range(1, n):
                c = self.alts[k, v] = self.paint({**self.base, k: v})
                for x, y in self.diff(self.can, c):
                    assert owner.setdefault((x, y), k) == k, 'cell %s changes with %s and %s' % ((x, y), owner[x, y], k)
        self.change = {k: sorted((c for c, o in owner.items() if o == k), key=lambda c: c[::-1]) for k in self.parts}

    def paint(self, st):
        c = Canvas(self.w, self.h); self.draw(c, dict(st)); return c

    @staticmethod
    def diff(a, b):
        d = (a.solid != b.solid) | (a.beh != b.beh)
        for A, B in ((a.lo, b.lo), (a.mid, b.mid), (a.top, b.top)):
            e = (snap(A) != snap(B)).any(2); d |= e.reshape(a.h, 16, a.w, 16).any((1, 3))
        return [(int(x), int(y)) for y, x in zip(*np.nonzero(d))]

    def cell(self, st, x, y):
        """canvas that shows cell (x, y) in state st"""
        for k in self.parts:
            if st.get(k) and (x, y) in self.change[k]: return self.alts[k, st[k]]
        return self.can


class TileSet:
    def __init__(self, room):
        self.room, self.name = room, room.ts
        cans = [room.can] + list(room.alts.values())
        keys, order = {}, []
        def key(c, x, y):
            s = np.s_[y * 16:y * 16 + 16, x * 16:x * 16 + 16]
            lo, mid, top = snap(c.lo[s]), c.mid[s], c.top[s]
            code = lambda a, on: np.where(on, (a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]) + 1, 0)      # 0 = see-through
            lo = code(lo, np.ones((16, 16), bool)); mid = code(snap(mid[..., :3]), mid[..., 3] > 0); top = code(snap(top[..., :3]), top[..., 3] > 0)
            if top.any(): a, b, layer = np.where(mid, mid, lo), top, 2
            else: a, b, layer = lo, mid, 1
            q = []
            for L in (a, b):
                for k in range(4): q.append(L[k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8])
            for k in range(4):
                if (q[4 + k] > 0).all(): q[k] = np.zeros((8, 8), int)
            return tuple(t.astype(np.int32).tobytes() for t in q) + (int(c.beh[y, x]) | layer << 29,)
        self.at = {}
        for i, c in enumerate(cans):
            for y in range(room.h):
                for x in range(room.w):
                    k = key(c, x, y)
                    if k not in keys: keys[k] = len(keys)
                    self.at[i, x, y] = keys[k]
        self.keys = list(keys); self.canindex = {id(c): i for i, c in enumerate(cans)}
        self._pack()

    def _pack(self):
        raw = {t for k in self.keys for t in k[:8]}
        pix = {t: np.frombuffer(t, np.int32).reshape(8, 8) for t in raw}
        rgb = lambda c: np.array([(c - 1) >> 16, (c - 1) >> 8 & 255, (c - 1) & 255])
        use = {}
        for p in pix.values():
            for c, n in zip(*np.unique(p, return_counts=True)):
                if c: use[int(c)] = use.get(int(c), 0) + int(n)
        remap = {c: c for c in use}; self.nraw = len(use); joined = 0
        def dist(a, b):
            a, b = rgb(a).astype(float), rgb(b).astype(float); return 2 * (a[0] - b[0]) ** 2 + 4 * (a[1] - b[1]) ** 2 + 3 * (a[2] - b[2]) ** 2
        sets0 = {frozenset(int(c) for c in np.unique(p) if c) for p in pix.values()} - {frozenset()}
        while True:
            sets = {frozenset(remap[c] for c in s) for s in sets0}
            sets = [s for s in sets if not any(s < t for t in sets)]
            big = [s for s in sets if len(s) > 15]
            pals = None if big else self._bins(sets)
            if pals is not None: break
            pool = set().union(*big) if big else set(remap.values())
            live = sorted(pool); P = np.array([rgb(c) for c in live], float); U = np.array([use[c] for c in live], float)
            D = ((P[:, None] - P[None]) ** 2 * np.array([2, 4, 3])).sum(2) * (1 + np.minimum(U[:, None], U[None]) ** .35)
            D[np.tril_indices(len(live))] = 1e18
            for _ in range(1 if big else max(1, len(live) // 60)):
                i, j = np.unravel_index(D.argmin(), D.shape); a, b = live[i], live[j]
                if use[a] > use[b]: a, b = b, a
                use[b] += use[a]; joined += 1
                remap = {k: (b if v == a else v) for k, v in remap.items()}
                D[i, :] = D[:, i] = D[j, :] = D[:, j] = 1e18
        self.worst = max([dist(k, v) ** .5 / 3 for k, v in remap.items()] or [0])
        self.pals = [sorted(p) for p in pals] + [[] for _ in range(13 - len(pals))]
        self.tiles = [np.zeros((8, 8), np.uint8)]; known = {self.tiles[0].tobytes(): (0, 0)}; ent = {}
        for t in sorted(pix):
            p = pix[t]
            if not p.any(): ent[t] = 0; continue
            q = np.array([remap.get(int(c), 0) for c in p.flat]); s = set(q.tolist()) - {0}
            best = None
            for n, pal in enumerate(self.pals):                      # a palette that lets us use a tile we already have, if there is one
                if not s <= set(pal): continue
                ix = np.array([pal.index(c) + 1 if c else 0 for c in q], np.uint8).reshape(8, 8)
                if ix.tobytes() in known: best = known[ix.tobytes()], n, None; break
                best = best or (None, n, ix)
            hit, n, ix = best
            if hit is None:
                i = len(self.tiles); self.tiles.append(ix); hit = (i, 0)
                for f in range(4):
                    g = ix[:, ::-1] if f & 1 else ix; g = g[::-1] if f & 2 else g
                    known.setdefault(g.tobytes(), (i, f))
            ent[t] = hit[0] | hit[1] << 10 | n << 12
        metas = {}; self.meta, self.attr, self.num = [(0,) * 8], [0], {}
        for i, k in enumerate(self.keys):
            m = tuple(ent[t] for t in k[:8]), k[8]
            if m not in metas: metas[m] = len(self.meta); self.meta.append(m[0]); self.attr.append(k[8])
            self.num[i] = metas[m]
        self.stats = '%s: %d tiles of 1024, %d metatiles of 1024, %d palettes, %d colours (%d joined, worst step %d)' % (
            self.name, len(self.tiles), len(self.meta), len(pals), sum(map(len, pals)), joined, self.worst)
        assert len(self.tiles) <= 1024 and len(self.meta) <= 1024, self.stats

    @staticmethod
    def _bins(sets, n=13):
        """join colour sets that overlap most until they fit into n palettes of 15 (None if they do not)"""
        import heapq
        ids = {c: i for i, c in enumerate(sorted(set().union(*sets)))}; back = list(ids)
        for power in (1.0, 1.6, .7, 2.2, .5):
            g = {i: sum(1 << ids[c] for c in s) for i, s in enumerate(sorted(sets, key=sorted))}; heap = []; nxt = len(g)
            def offer(a, b):
                u = (g[a] | g[b]).bit_count()
                if u <= 15: heapq.heappush(heap, (-((g[a] & g[b]).bit_count() + .3) / (u ** power) + min(g[a].bit_count(), g[b].bit_count()) * .002, a, b))
            k = list(g)
            for i, a in enumerate(k):
                for b in k[i + 1:]: offer(a, b)
            while heap:
                _, a, b = heapq.heappop(heap)
                if a not in g or b not in g: continue
                g[nxt] = g.pop(a) | g.pop(b); nxt += 1
                for c in list(g):
                    if c != nxt - 1: offer(c, nxt - 1)
            if len(g) <= n: return [{c for c, i in ids.items() if v >> i & 1} for v in g.values()]
        return None

    def block(self, st, x, y, elev=3):
        c = self.room.cell(st, x, y)
        return self.num[self.at[self.canindex[id(c)], x, y]] | int(c.solid[y, x]) << 10 | elev << 12

    def write(self):
        r, n = self.room, self.name
        snake = lambda s: re.sub(r'(?<!^)(?=[A-Z])', '_', s).lower()
        dirs = ('data/tilesets/primary/' + snake(n), 'data/tilesets/secondary/' + snake(n + 'Two'))
        T = self.tiles + [np.zeros((8, 8), np.uint8)] * (1024 - len(self.tiles))
        M = self.meta + [(0,) * 8] * (1024 - len(self.meta)); A = self.attr + [0] * (1024 - len(self.attr))
        A[0] = 1 << 29     # the empty block must be 'covered', or the game draws a junk tile behind it
        for d, a, b in ((dirs[0], 0, 640), (dirs[1], 640, 1024)):
            os.makedirs(d + '/palettes', exist_ok=True)
            last = max([i for i in range(a, b) if T[i].any()] or [a]); cnt = (last - a) // 16 * 16 + 16
            g = np.zeros((cnt // 2, 128), np.uint8)
            for i in range(cnt): g[i // 16 * 8:i // 16 * 8 + 8, i % 16 * 8:i % 16 * 8 + 8] = T[a + i]
            im = Image.new('P', (128, g.shape[0])); im.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); im.frombytes(g.tobytes()); im.save(d + '/tiles.png', bits=4)
            lm = max([i for i in range(a, b) if i < len(self.meta)] or [a]) + 1
            open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in M[a:lm]))
            open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % (lm - a), *A[a:lm]))
            for i in range(16):
                p = self.pals[i] if i < 13 else []
                cols = [(0, 0, 0)] + [((c - 1) >> 16, (c - 1) >> 8 & 255, (c - 1) & 255) for c in p]; cols += [(0, 0, 0)] * (16 - len(cols))
                open('%s/palettes/%02d.pal' % (d, i), 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))
        register(n, dirs)
        b = np.array([[self.block({}, x, y) for x in range(r.w)] for y in range(r.h)])
        d = 'data/layouts/' + r.map; os.makedirs(d, exist_ok=True)
        b.astype('<u2').tofile(d + '/map.bin'); v = 0x400     # block 0 is empty: plain black round the room
        np.array([v] * 4).astype('<u2').tofile(d + '/border.bin')
        self.blocks = b


def register(n, dirs):
    """add the two tile sets to the shared headers (only our own entries are touched)"""
    fs = 'src/data/tilesets/graphics.h', 'src/data/tilesets/metatiles.h', 'src/data/tilesets/headers.h', 'include/tilesets.h'
    g, m, h, inc = old = [open(f, newline='').read() for f in fs]
    att = re.search(r'^const (u\d+) gMetatileAttributes_General_Frlg', m, re.M).group(1)
    for s, d, sec in ((n, dirs[0], 'FALSE'), (n + 'Two', dirs[1], 'TRUE')):
        if 'gTilesetTiles_%s[]' % s not in g:
            g += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (s, d)
            g += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (s, ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16)))
        if 'gMetatiles_%s[]' % s not in m:
            m += '\nconst u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\nconst %s gMetatileAttributes_%s[] = INCBIN_%s("%s/metatile_attributes.bin");\n' % (s, d, att, s, att.upper(), d)
        if 'const struct Tileset gTileset_%s =' % s not in h:
            h += ('\nconst struct Tileset gTileset_%s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = %s,\n    .tiles = gTilesetTiles_%s,\n    .palettes = gTilesetPalettes_%s,\n'
                  '    .metatiles = gMetatiles_%s,\n    .metatileAttributes = gMetatileAttributes_%s,\n    .callback = NULL,\n};\n') % (s, sec, s, s, s, s)
        if 'gTileset_%s;' % s not in inc:
            a = 'extern const struct Tileset gTileset_General_Frlg;'; assert a in inc
            inc = inc.replace(a, a + '\nextern const struct Tileset gTileset_%s;' % s)
    for f, a, b in zip(fs, old, (g, m, h, inc)):
        if a != b: open(f, 'w', newline='').write(b)


def add_layout(lid, w, h, folder, prim, sec):
    """change our entry where it stands (its place in the list never moves)"""
    p = 'data/layouts/layouts.json'; j = json.load(open(p))
    l = next(l for l in j['layouts'] if l.get('id') == lid); new = dict(l, width=w, height=h, primary_tileset=prim, secondary_tileset=sec,
             border_filepath='data/layouts/%s/border.bin' % folder, blockdata_filepath='data/layouts/%s/map.bin' % folder, border_width=2, border_height=2, layout_version='frlg')
    if new != l: l.update(new); shmap._dump(p, j)


# =================================================================================================== pictures
def person(gfx, facing='DOWN'):
    """first standing frame of a character sprite (pictures only)"""
    rd = lambda f: open('src/data/object_events/object_event_%s.h' % f).read()
    info, tab = rd('graphics_info'), rd('pic_tables')
    ptr = dict(re.findall(r'\[(OBJ_EVENT_GFX_\w+)\]\s*=\s*&(\w+)', rd('graphics_info_pointers'))); pic = dict(re.findall(r'(gObjectEventPic_\w+)\[\]\s*=\s*INC\w+\("([^"]+\.png)"', rd('graphics')))
    body = info[info.index('%s = ' % ptr[gfx]):][:1200]
    w, h = (int(re.search(r'\.%s = (\d+)' % k, body).group(1)) for k in ('width', 'height')); t = re.search(r'\.images = (\w+)', body).group(1)
    im = Image.open(pic[re.search(r'gObjectEventPic_\w+', tab[tab.index(t + '['):]).group(0)]); n = im.width // w
    f = {'DOWN': 0, 'UP': 1, 'LEFT': 2, 'RIGHT': 2}[facing]; f = f if f < n and n >= 3 else 0
    a = np.array(im.crop((f * w, 0, f * w + w, h))); pal = np.array(im.getpalette() + [0] * 768)[:768].reshape(-1, 3)
    o = Image.fromarray(np.dstack([pal[a], (a > 0) * 255]).astype(np.uint8), 'RGBA')
    return o.transpose(Image.FLIP_LEFT_RIGHT) if facing == 'RIGHT' else o


def picture(name, scale=1, people=True, marks=False, state=None):
    """from the written game files, layer by layer"""
    import maptool
    maptool.TILESET_DIRS.clear()
    m = json.load(open('data/maps/%s/map.json' % name)); l = maptool.layouts()[m['layout']]; b = maptool.read_blocks(l)
    for x, y, i, s in state or (): b[y][x] = i | s << 10 | 0x3000
    r = maptool.Renderer(l); im = Image.new('RGBA', (l['width'] * 16, l['height'] * 16)); att = lambda i: r.p.attrs[i] if i < 640 else r.s.attrs[i - 640]
    def layer(k):
        for y, row in enumerate(b):
            for x, v in enumerate(row):
                i = v & 0x3ff; e = (r.p if i < 640 else r.s).metatiles[i if i < 640 else i - 640]; lt = att(i) >> 29
                for L in ((0,) if k == 0 else (1,)):
                    if k == 1 and lt == 1 or k == 2 and lt != 1 or k == 0:
                        for q in range(4):
                            t = e[L * 4 + q]
                            if t & 0x3ff: im.alpha_composite(r.tile_img(t & 0x3ff, t >> 12, t & 0x400, t & 0x800), (x * 16 + q % 2 * 8, y * 16 + q // 2 * 8))
    layer(0); layer(1)
    if people:
        for o in sorted(m['object_events'], key=lambda o: o['y']):
            f = re.search(r'FACE_(UP|DOWN|LEFT|RIGHT)$', o['movement_type']); s = person(o['graphics_id'], f.group(1) if f else 'DOWN')
            im.alpha_composite(s, (max(0, o['x'] * 16 + 8 - s.width // 2), max(0, o['y'] * 16 + 16 - s.height)))
    layer(2)
    im = im.convert('RGB').resize((im.width * scale, im.height * scale), 0)
    if marks:
        from PIL import ImageDraw
        d = ImageDraw.Draw(im, 'RGBA'); c = 16 * scale
        for y, row in enumerate(b):
            for x, v in enumerate(row):
                if v & 0xc00: d.rectangle((x * c + c // 3, y * c + c // 3, x * c + c // 2, y * c + c // 2), fill=(255, 0, 0, 160))
                if x % 5 == 0 and y % 5 == 0: d.text((x * c, y * c), '%d,%d' % (x, y), fill=(255, 255, 0))
        for w in m['warp_events']: d.rectangle((w['x'] * c, w['y'] * c, w['x'] * c + c - 1, w['y'] * c + c - 1), outline=(255, 0, 255))
    return im
