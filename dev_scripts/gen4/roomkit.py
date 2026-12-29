"""Room kit: builds original indoor maps out of FireRed's own indoor art.

FireRed draws every indoor tile in two layers: a floor or wall below, a piece of furniture on top. The kit keeps those
layers apart, so any furniture can stand on any floor. A Room is a floor plan plus a list of props. A TileSet collects the
tiles and colours its rooms use and writes them as a new secondary tile set (the stock sets are never changed; the one
exception is GenericBuilding1, see TileSet(stock=...)). Used by rooms.py. Run from the repo root.
"""
import colorsys, json, os, re, struct, sys
sys.path.insert(0, 'dev_scripts/maps')
from PIL import Image
import maptool

SETS = {'P': 'BuildingFrlg', 'GEN': 'General_Frlg', 'PC': 'PokemonCenterFrlg', 'M': 'Mart', 'G1': 'GenericBuilding1', 'G2': 'GenericBuilding2',
        'L': 'Lab_Frlg', 'MU': 'Museum', 'SC': 'School', 'SE': 'SeaCottage', 'RH': 'RestaurantHotel', 'DS': 'DepartmentStore',
        'FC': 'FanClubDaycare', 'SZ': 'SafariZoneBuilding', 'CO': 'Condominiums', 'BI': 'BikeShop_Frlg', 'GC': 'GameCorner', 'SS': 'SSAnne',
        'IH': 'IslandHarbor_Frlg', 'PG': 'PewterGym', 'TT': 'TrainerTower', 'HF': 'HallOfFame'}
PRIMARY_OF = {'IH': 'GEN'}
STOCK_G1 = (24, 64)      # metatiles and tiles FireRed ships in GenericBuilding1; anything after that is ours

# ------------------------------------------------------------------------------------------------ source art
_src = {}


class Source:
    def __init__(self, key):
        t = maptool.Tileset('gTileset_' + SETS[key])
        n, nt = (STOCK_G1 if key == 'G1' else (len(t.metatiles), t.ntiles))
        self.meta, self.attr, self.pals, self.dir = t.metatiles[:n], t.attrs[:n], t.pals, t.dir
        px = t.tiles.load()
        self.tiles = [tuple(tuple(px[i % 16 * 8 + x, i // 16 * 8 + y] & 15 for x in range(8)) for y in range(8)) for i in range(nt)]


def src(key):
    if key not in _src:
        _src[key] = Source(key)
    return _src[key]


UNDER = 0x20000000        # tile type 'covered': both layers are drawn below people
BLANK = tuple((0,) * 8 for _ in range(8))
PIX = {}            # tile key -> 8x8 colour numbers
PALS = {}           # palette key (without tint) -> 16 colours


def flip(t, h, v):
    if h: t = tuple(tuple(reversed(r)) for r in t)
    if v: t = tuple(reversed(t))
    return t


def quads(key, mid, layer, tint=None):
    """The four 8x8 pieces of one layer: None or (tile key, palette key, hflip, vflip)."""
    prim = PRIMARY_OF.get(key, key if key in ('P', 'GEN') else 'P')
    s, k = (src(prim), mid) if mid < 640 else (src(key), mid - 640)
    out = []
    for e in s.meta[k][layer * 4:layer * 4 + 4]:
        t, p = e & 0x3ff, e >> 12
        ts, ti = (prim, t) if t < 640 else (key, t - 640)
        if ti >= len(src(ts).tiles) or src(ts).tiles[ti] == BLANK:
            out.append(None)
            continue
        PIX[(ts, ti)] = src(ts).tiles[ti]
        pk = (prim, p) if p < 7 else (key, p)
        PALS[pk] = src(pk[0]).pals[p]
        out.append(((ts, ti), pk + (tint,), bool(e & 0x400), bool(e & 0x800)))
    return out


def attr_of(key, mid):
    prim = PRIMARY_OF.get(key, key if key in ('P', 'GEN') else 'P')
    return src(prim).attr[mid] if mid < 640 else src(key).attr[mid - 640]


_walk = None


def blocked(key, mid):
    """Is this tile solid in FireRed's own rooms? (rooms_walkable.json: read once from the untouched maps, because some of them are ours now)"""
    global _walk
    if _walk is None:
        _walk = {k: {int(m, 16) for m in v.split()} for k, v in json.load(open('dev_scripts/gen4/rooms_walkable.json')).items()}
    return mid not in _walk.get(key if mid >= 640 else 'P', ())


def full_block(key, mid):
    """The block value (with height) FireRed uses most for a primary tile in rooms of this set."""
    from collections import Counter
    c = Counter(b for l in maptool.layouts().values() if l['secondary_tileset'] == 'gTileset_' + SETS[key]
                for row in maptool.read_blocks(l) for b in row if b & 0x3ff == mid)
    return c.most_common(1)[0][0] if c else mid | 0x400


# ------------------------------------------------------------------------------------------------ hand-drawn extras
ART = {}


def art(name, im, solid=None):
    """A small RGBA picture (sizes in steps of 16, up to 15 colours) as a prop. solid: cells (x, y) you cannot walk on (default all)."""
    im = im.convert('RGBA')
    px = im.load()
    cols = []
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][3] and snap(px[x, y][:3]) not in cols: cols.append(snap(px[x, y][:3]))
    assert len(cols) <= 15 and im.width % 16 == im.height % 16 == 0, (name, len(cols), im.size)
    PALS[('ART', name)] = [(0, 0, 0)] + cols + [(0, 0, 0)] * (15 - len(cols))
    cells = {}
    for cy in range(im.height // 16):
        for cx in range(im.width // 16):
            q = []
            for k in range(4):
                ox, oy = cx * 16 + k % 2 * 8, cy * 16 + k // 2 * 8
                t = tuple(tuple(cols.index(snap(px[ox + x, oy + y][:3])) + 1 if px[ox + x, oy + y][3] else 0 for x in range(8)) for y in range(8))
                tk = ('ART', name, cx, cy, k)
                PIX[tk] = t
                q.append(None if t == BLANK else (tk, ('ART', name, None), False, False))
            cells[cx, cy] = q
    ART[name] = (cells, im.width // 16, im.height // 16, solid)


# ------------------------------------------------------------------------------------------------ layers -> metatile
def pixels(q):
    return flip(PIX[q[0]], q[2], q[3])


def without(qs, key, floors):
    """The same pieces without the colours of these floor tiles."""
    bad = set()
    for f in floors.split():
        for q in quads(key, int(f, 16), 0):
            if q: bad |= {(q[1][:2], c) for r in PIX[q[0]] for c in r}
    out = []
    for q in qs:
        if q is None: out.append(None); continue
        t = tuple(tuple(0 if (q[1][:2], c) in bad else c for c in r) for r in pixels(q))
        k = ('MIX', t)
        PIX[k] = t
        out.append(None if t == BLANK else (k, q[1], False, False))
    return out


def opaque(q):
    return q is not None and all(all(r) for r in pixels(q))


def mix(a, b):
    """b drawn over a (same palette) as one new tile."""
    pa, pb = pixels(a), pixels(b)
    t = tuple(tuple(pb[y][x] or pa[y][x] for x in range(8)) for y in range(8))
    k = ('MIX', t)
    PIX[k] = t
    return (k, a[1], False, False)


def flatten(a, b, where=''):
    """b drawn over a when they use different palettes: one new tile with a palette made of both."""
    ent = []
    def num(q, i):
        e = (q[1], i) if q[1][0] != 'V' else q[1][1][i - 1]
        if e not in ent: ent.append(e)
        return ent.index(e) + 1
    pa, pb = pixels(a), pixels(b)
    t = tuple(tuple(num(b, pb[y][x]) if pb[y][x] else num(a, pa[y][x]) if pa[y][x] else 0 for x in range(8)) for y in range(8))
    assert len(ent) <= 15, ('too many colours in one tile', where)
    k = ('MIX', t)
    PIX[k] = t
    return (k, ('V', tuple(ent), None), False, False)


def stack(l0, l1, q, where=''):
    """Put piece q on top of a two-layer cell quarter."""
    if q is None:
        return l0, l1
    if l0 is None and l1 is None:
        return q, None
    if l1 is None or opaque(q):
        return l0, q
    if opaque(l1):
        return l1, q
    if l1[1] == q[1]:
        return l0, mix(l1, q)
    if l0 is not None and l0[1] == l1[1]:
        return mix(l0, l1), q
    return (flatten(l0, l1, where), q) if l0 is not None else (l1, q)


class Cell:
    def __init__(self):
        self.q = [[None, None] for _ in range(4)]
        self.attr, self.block, self.fixed, self.names, self.high = 0, False, None, [], 3

    def base(self, qs, attr, block):
        for k in range(4):
            self.q[k] = [qs[k], None]
        self.attr, self.block = attr, block

    def put(self, qs, attr, block, where):
        for k in range(4):
            self.q[k] = list(stack(self.q[k][0], self.q[k][1], qs[k], where))
        old = self.attr & 0x1ff
        self.attr = attr if attr & 0x1ff else (attr & ~0x1ff) | old
        self.block = self.block or block

    def key(self):
        return tuple(self.q[k][0] for k in range(4)) + tuple(self.q[k][1] for k in range(4)) + (self.attr,)


# ------------------------------------------------------------------------------------------------ props
PROPS = {}


def prop(name, key, rows, shadow=False, walk=None, full=False, wall=0, cut=''):
    """rows: tile numbers in hex, '/' = next row, '..' = nothing, '*2ec' = this tile with both its layers. full: use both layers of the source tile.
    cut: floor tiles whose colours are baked into the prop's last row and must go.
    wall: how many of the top rows hang on a wall. walk: rows (from the top) that stay walkable whatever FireRed does."""
    g = [[None if c == '..' else int(c.strip('*'), 16) for c in r.split()] for r in rows.split('/')]
    both = {(x, y) for y, r in enumerate(rows.split('/')) for x, c in enumerate(r.split()) if full or c[0] == '*'}
    PROPS[name] = dict(key=key, g=g, shadow=shadow, walk=walk or (), full=both, wall=wall, cut=cut)


def rug(name, key, rows, floors):
    """3x3 edge/centre pieces; floors: tile numbers of the floor the source rug lies on (that part is left out)."""
    g = [[int(c, 16) for c in r.split()] for r in rows.split('/')]
    fl = set()
    for f in floors.split():
        fl |= {q[0] for q in quads(key, int(f, 16), 0) if q}
    PROPS[name] = dict(rug=True, key=key, g=g, floor=fl)


STYLES = {}


def style(name, wall, floor, cap=None):
    """wall: 'SET top bottom [left_top right_top left_bottom right_bottom]'; floor: 'SET plain top left [corner]'."""
    w, f = wall.split(), floor.split()
    STYLES[name] = dict(wall=(w[0], [int(c, 16) for c in w[1:]]), floor=(f[0], [int(c, 16) for c in f[1:]]))


# ------------------------------------------------------------------------------------------------ rooms
class Room:
    """plan: rows of text. '.' floor, ' ' nothing (black), 'w' (wall, 2 rows) is added by itself above every top floor edge."""

    def __init__(self, layout, name, st, plan, tint=None, wall_rows=2, floors=None):
        self.layout, self.name, self.st, self.tint = layout, name, STYLES[st], dict(tint or {})
        self.H, self.W = len(plan) + wall_rows + 1, max(len(r) for r in plan)
        rows = [' ' * self.W] * wall_rows + [r.ljust(self.W) for r in plan] + [' ' * self.W]
        self.floor = {(x, y) for y in range(self.H) for x in range(self.W) if rows[y][x] != ' '}
        self.alt = {(x, y): rows[y][x] for (x, y) in self.floor if rows[y][x] != '.'}     # other floors by letter
        self.floors = {k: STYLES[v]['floor'] for k, v in (floors or {}).items()}
        self.wall = {}
        for (x, y) in self.floor:
            if (x, y - 1) not in self.floor:
                assert (x, y - 2) not in self.floor, ('no room for a wall', name, x, y)
                self.wall[x, y - 1], self.wall[x, y - 2] = 1, 0
        self.cells = {}
        self.events = []          # filled by rooms.py
        self.used = {}            # which prop covers a cell (to find overlaps)
        self.shades = []
        self._base()

    @classmethod
    def raw(cls, layout, name, key, grid, tint=None):
        """A room given tile by tile (hex numbers of tile set key); props can still be added on the open tiles."""
        r = cls.__new__(cls)
        r.layout, r.name, r.tint = layout, name, dict(tint or {})
        g = [[int(c, 16) for c in row.split()] for row in grid]
        r.H, r.W, r.wall, r.alt, r.floors, r.cells, r.used, r.shades = len(g), len(g[0]), {}, {}, {}, {}, {}, []
        r.st, r.floor = {'floor': (key, [0x282, 0x282, 0x282])}, set()
        for y, row in enumerate(g):
            assert len(row) == r.W, (name, y, len(row), r.W)
            for x, m in enumerate(row):
                c = r.cells[x, y] = Cell()
                b = blocked(key, m)
                if m < 640:
                    c.fixed = full_block(key, m)
                else:
                    c.base(quads(key, m, 0, r.tint.get('all')), attr_of(key, m), b)
                    if any(quads(key, m, 1)): c.put(quads(key, m, 1, r.tint.get('all')), attr_of(key, m), b, (x, y))
                    if b: r.wall[x, y] = 0
                    else: r.floor.add((x, y))
        return r

    def _floor_ids(self, x, y):
        return self.floors.get(self.alt.get((x, y)), self.st['floor'])

    def shade(self, x, y):
        """Which quarters of a floor cell lie in the shadow of a wall."""
        t, l = (x, y - 1) not in self.floor, (x - 1, y) not in self.floor
        return t, l

    def _base(self):
        for y in range(self.H):
            for x in range(self.W):
                c = self.cells[x, y] = Cell()
                if (x, y) in self.floor:
                    key, ids = self._floor_ids(x, y)
                    t, l = self.shade(x, y)
                    m = ids[3] if t and l and len(ids) > 3 else ids[1] if t else ids[2] if l else ids[0]
                    c.base(quads(key, m, 0, self.tint.get('floor' + self.alt.get((x, y), ''), self.tint.get('floor'))), attr_of(key, m), False)
                    over = quads(key, m, 1, self.tint.get('floor'))
                    if any(over): c.put(over, attr_of(key, m), False, (x, y))
                elif (x, y) in self.wall:
                    key, ids = self.st['wall']
                    r = self.wall[x, y]
                    m = ids[r]
                    if len(ids) > 2 and (x - 1, y) not in self.wall: m = ids[2 + r * 2]
                    if len(ids) > 2 and (x + 1, y) not in self.wall: m = ids[3 + r * 2]
                    c.base(quads(key, m, 0, self.tint.get('wall')), attr_of(key, m) & ~0x1ff, True)
                    over = quads(key, m, 1, self.tint.get('wall'))
                    if any(over): c.put(over, attr_of(key, m) & ~0x1ff, True, (x, y))
                    for n, dx in (('edgeL', -1), ('edgeR', 1)):
                        if (x + dx, y) in self.floor: c.put(ART[n][0][0, 0], c.attr, True, (x, y))
                else:
                    c.fixed = 8 | 0x400

    def half(self, x, y, which):
        """Shadow on part of a floor cell: which = quarters 0-3."""
        if (x, y) not in self.floor or (x, y) in self.used: return
        key, ids = self._floor_ids(x, y)
        s = quads(key, ids[1], 0, self.tint.get('floor' + self.alt.get((x, y), ''), self.tint.get('floor')))
        c = self.cells[x, y]
        for k in which:
            if c.q[k][1] is None: c.q[k][0] = s[k]

    def add(self, name, x, y, tint=None, solid=None, over=False, shadow=None):
        """Place a prop with its top left corner on (x, y). over: may lie on another prop (a book on a table)."""
        a = name in ART
        p = PROPS.get(name)
        if a:
            cells, w, h, hard = ART[name]
            todo = [(cx, cy, [q and (q[0], q[1][:2] + (tint,)) + q[2:] for q in cells[cx, cy]], 0x20000000, hard is None or (cx, cy) in hard) for cy in range(h) for cx in range(w)]
        else:
            assert 'rug' not in p, name
            todo = []
            for cy, r in enumerate(p['g']):
                for cx, m in enumerate(r):
                    if m is None: continue
                    qs, at = quads(p['key'], m, 1, tint), attr_of(p['key'], m)
                    b = blocked(p['key'], m) and cy not in p['walk']
                    if (cx, cy) in p['full']:
                        qs = list(zip(quads(p['key'], m, 0, tint), qs))
                    elif not any(qs):
                        qs = quads(p['key'], m, 0, tint)
                        at |= UNDER                      # it was below the player there, so it must be here too
                    if p['cut'] and cy == len(p['g']) - 1: qs = without(qs, p['key'], p['cut'])
                    todo.append((cx, cy, qs, at, b))
        for cx, cy, qs, at, b in todo:
            X, Y = x + cx, y + cy
            where = (self.name, name, X, Y)
            assert (X, Y) in self.floor or (X, Y) in self.wall or (X, Y) in getattr(self, 'mat_cells', ()), ('prop outside the room', where)
            assert over or (X, Y) not in self.used, ('two props on one tile', where, self.used.get((X, Y)))
            if not any(qs): continue
            c = self.cells[X, Y]
            if qs and isinstance(qs[0], tuple) and len(qs[0]) == 2:      # full: both layers
                for k in range(4): c.q[k] = list(qs[k])
                c.attr, c.block = at, b or c.block
            else:
                c.put(qs, at, b if solid is None else solid, where)
            if solid is not None: c.block = solid or (X, Y) in self.wall
            self.used[X, Y] = name
            c.names.append(name)
        if (shadow if shadow is not None else (p or {}).get('shadow')) and not a or (a and shadow):
            solid_cells = {(x + cx, y + cy) for cx, cy, _, _, b in todo if b and (x + cx, y + cy) in self.floor}
            self.shades.append(solid_cells)
        return self

    def cast(self):
        """Soft shadows on the floor to the right of and below big furniture, like FireRed's shops."""
        for cells in self.shades:
            for (x, y) in cells:
                if (x + 1, y) not in cells: self.half(x + 1, y, (0, 2) if (x, y - 1) in cells else (2,))
                if (x, y + 1) not in cells: self.half(x, y + 1, (0, 1))
                if (x + 1, y) not in cells and (x, y + 1) not in cells and (x + 1, y + 1) not in cells: self.half(x + 1, y + 1, (0,))

    def rug(self, name, x, y, w, h, tint=None):
        p = PROPS[name]
        for j in range(h):
            for i in range(w):
                m = p['g'][0 if j == 0 else 2 if j == h - 1 else 1][0 if i == 0 else 2 if i == w - 1 else 1]
                c = self.cells[x + i, y + j]
                assert (x + i, y + j) in self.floor and not c.names, ('rug under something', self.name, x + i, y + j, c.names)
                lo, hi = quads(p['key'], m, 0, tint), quads(p['key'], m, 1, tint)
                for k in range(4):
                    if lo[k] and lo[k][0] not in p['floor']: c.q[k] = [lo[k], None]
                    c.q[k] = list(stack(c.q[k][0], c.q[k][1], hi[k], (self.name, name)))
                if any(q[1] for q in c.q): c.attr |= UNDER
        return self

    def fixed(self, x, y, block):
        """A FireRed tile that the game itself looks for by number."""
        self.cells[x, y].fixed = block
        self.used[x, y] = 'fixed'
        return self

    def mat(self, x, tint=None, y=None, wide=False):
        """wide: all three tiles lead out, not only the middle one.  Doormat in the middle of (x-1 .. x+1) on the bottom floor row; the warp goes on x."""
        y = self.H - 2 if y is None else y
        for i, (a, b) in enumerate(((0x12, 0x1a), (0x13, 0x1b), (0x14, 0x1c))):
            self.cells[x - 1 + i, y].put(quads('P', a, 1, tint), attr_of('P', 0x13 if wide else a), False, 'mat')
            self.used[x - 1 + i, y] = 'mat'
            if (x - 1 + i, y + 1) not in self.floor:
                c = self.cells[x - 1 + i, y + 1]
                c.fixed = None
                c.base(quads('P', 8, 0), 0, True)
                c.put(quads('P', b, 1, tint), attr_of('P', b), True, 'mat')
        return self


# ------------------------------------------------------------------------------------------------ tile sets
class TileSet:
    """name -> gTileset_<name>. variants: {suffix: colour function(palette key, 16 colours)}: same tiles, other colours.
    pins: ({tile number: (tile key)}, {slot: palette key}) that must keep FireRed's place (the Center's PC uses them).
    stock: extend this FireRed set instead of making a new one (its own tiles, palettes and numbers stay)."""

    def __init__(self, name, folder, prim='P', variants=None, pin_tiles=None, pin_pals=None, stock=None, lift=()):
        self.name, self.folder, self.prim, self.stock = name, folder, prim, stock
        self.variants = variants or {'': None}
        self.pin_tiles, self.pin_pals, self.lift = pin_tiles or {}, pin_pals or {}, set(lift)
        self.rooms = []

    def build(self):
        keys = []
        for r in self.rooms:
            r.cast()
            for c in r.cells.values():
                if c.fixed is None and c.key() not in keys: keys.append(c.key())
        # palettes: used colour numbers of every palette that cannot be a primary one
        use = {}
        for k in keys:
            for q in k[:8]:
                if q is None: continue
                if self.direct_pal(q[1]): continue
                use.setdefault(q[1], set()).update(c for r in PIX[q[0]] for c in r if c)
        base_tiles, base_meta, base_attr, base_pals = [], [], [], {}
        slots = {}                                   # slot -> list of 15 entries (palette key, number)
        if self.stock:
            s = src(self.stock)
            base_tiles, base_meta, base_attr = list(s.tiles), [list(m) for m in s.meta], list(s.attr)
            for p in range(7, 13):
                if any(e >> 12 == p and e & 0x3ff for m in s.meta for e in m):
                    self.pin_pals[p] = (self.stock, p, None)
        for sl, pk in self.pin_pals.items():
            PALS.setdefault(pk[:2], src(pk[0]).pals[pk[1]])
            slots[sl] = [(pk, i) for i in range(1, 16)]
            use.pop(pk, None)
        where = {pk: (sl, {i: i for i in range(16)}) for sl, pk in self.pin_pals.items()}
        colour = lambda e: tuple(self.colours(e[0], v)[e[1]] for v in self.variants)
        for sl in slots: slots[sl] = list(slots[sl])
        free = [sl for sl in range(7, 13) if sl not in slots]
        for pk in sorted(use, key=lambda p: (p[0] == 'V', -len(use[p]), str(p))):
            need = {colour((pk, i)): (pk, i) for i in sorted(use[pk])}
            best = None
            for sl, ent in slots.items():
                have = {colour(e) for e in ent if e}
                extra = [c for c in need if c not in have]
                room = sum(e is None for e in ent) + 15 - len(ent)
                if len(extra) <= room and (best is None or len(extra) < best[0]): best = (len(extra), sl)
            if best is None or (best[0] == len(need) and free):
                if free:
                    sl = free.pop(0)
                    slots[sl] = [None] * 15
                else:
                    assert best, ('too many colours', self.name, {str(k): len(v) for k, v in use.items()})
                    sl = best[1]
            else:
                sl = best[1]
            ent, mp = slots[sl], {0: 0}
            have = {colour(e): i for i, e in enumerate(ent) if e}
            for i in sorted(use[pk]):
                c = colour((pk, i))
                if c not in have:
                    j = i - 1 if ent[i - 1] is None else ent.index(None)      # same number when possible
                    ent[j] = (pk, i)
                    have[c] = j
                mp[i] = have[c] + 1
            where[pk] = (sl, mp)
        # tiles
        pinned = {i: src(k[0]).tiles[k[1]] for i, k in self.pin_tiles.items()}
        tiles = base_tiles or [BLANK]
        taken = {}
        for i, t in pinned.items():
            while len(tiles) <= i: tiles.append(None)
            tiles[i] = t
        for i, t in enumerate(tiles):
            if t is not None:
                for h in (0, 1):
                    for v in (0, 1): taken.setdefault(flip(t, h, v), (i, h, v))

        def entry(q):
            if q is None: return 0
            tk, pk, h, v = q
            if self.direct_pal(pk):
                sl, mp = pk[1], None
            else:
                sl, mp = where[pk]
            t = PIX[tk]
            if tk[0] == self.prim and (mp is None or all(mp[c] == c for r in t for c in r)):
                return tk[1] | h << 10 | v << 11 | sl << 12
            if mp: t = tuple(tuple(mp[c] for c in r) for r in t)
            t = flip(t, h, v)
            if t not in taken:
                i = tiles.index(None) if None in tiles else len(tiles)
                if i == len(tiles): tiles.append(None)
                tiles[i] = t
                for h2 in (0, 1):
                    for v2 in (0, 1): taken.setdefault(flip(t, h2, v2), (i, h2, v2))
            i, h2, v2 = taken[t]
            return 640 + i | h2 << 10 | v2 << 11 | sl << 12
        self.meta, self.attr, ids = list(base_meta), list(base_attr), {}
        if not self.stock:
            self.meta.append([0] * 8); self.attr.append(0)
        for k in keys:
            m, a = [entry(q) for q in k[:8]], k[8]
            hit = next((i for i, (mm, aa) in enumerate(zip(self.meta, self.attr)) if mm == m and aa == a), None)
            if hit is None:
                hit = len(self.meta)
                self.meta.append(m); self.attr.append(a)
            ids[k] = 640 + hit
        assert len(tiles) <= 384 and len(self.meta) <= 384, ('tile set too big', self.name, len(tiles), len(self.meta))
        self.tiles, self.slots = [t or BLANK for t in tiles], slots
        for r in self.rooms:
            r.blocks = [[self.block(r.cells[x, y], ids) for x in range(r.W)] for y in range(r.H)]
        return self

    def block(self, c, ids):
        if c.fixed is not None: return c.fixed
        return ids[c.key()] | (0x400 if c.block else c.high << 12)

    def direct_pal(self, pk):
        return pk[0] != 'V' and pk[0] == self.prim and pk[1] < 7 and pk[2] is None and pk[1] not in self.lift

    def colours(self, pk, variant):
        if pk[0] == 'V':
            cols = [(0, 0, 0)] + [self.colours(e[0], variant)[e[1]] for e in pk[1]]
            return cols + [(0, 0, 0)] * (16 - len(cols))
        cols = PALS[pk[:2]]
        if pk[2]: cols = [TINTS[pk[2]](*c) for c in cols]
        f = self.variants[variant]
        return [snap(c) for c in (f(pk, cols) if f else cols)]

    def write(self):
        if self.stock: self.folder = os.path.basename(src(self.stock).dir)
        d = 'data/tilesets/secondary/' + self.folder
        os.makedirs(d, exist_ok=True)
        n = (len(self.tiles) + 15) // 16 * 16
        im = Image.new('P', (128, n // 16 * 8))
        im.putpalette(sum(([i * 17] * 3 for i in range(16)), []))
        px = im.load()
        for k, t in enumerate(self.tiles):
            for y in range(8):
                for x in range(8): px[k % 16 * 8 + x, k // 16 * 8 + y] = t[y][x]
        im.save(d + '/tiles.png', bits=4)
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in self.meta))
        open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % len(self.attr), *self.attr))
        for v in self.variants:
            pd = 'data/tilesets/secondary/%s%s/palettes' % (self.folder, '_' + v.lower() if v else '')
            os.makedirs(pd, exist_ok=True)
            for i in range(16):
                if self.stock and i not in self.slots: continue
                cols = [(0, 0, 0)] * 16
                if i in self.slots:
                    if self.stock and i in self.pin_pals: continue
                    for j, e in enumerate(self.slots[i]):
                        if e: cols[j + 1] = self.colours(e[0], v)[e[1]]
                open('%s/%02d.pal' % (pd, i), 'w', newline='\r\n').write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in cols))
        if not self.stock: self.register(d)

    def register(self, d):
        gfx, meta, hdr = (open('src/data/tilesets/%s.h' % f).read() for f in ('graphics', 'metatiles', 'headers'))
        inc = open('include/tilesets.h').read()
        old = (gfx, meta, hdr, inc)
        if 'gTilesetTiles_%s[]' % self.name not in gfx:
            gfx += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (self.name, d)
        if 'gMetatiles_%s[]' % self.name not in meta:
            meta += ('\nconst u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\n'
                     'const u16 gMetatileAttributes_%s[] = INCBIN_U16("%s/metatile_attributes.bin");\n') % (self.name, d, self.name, d)
        for v in self.variants:
            s = self.name + v
            pd = 'data/tilesets/secondary/%s%s/palettes' % (self.folder, '_' + v.lower() if v else '')
            if 'gTilesetPalettes_%s[]' % s not in gfx:
                gfx += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (
                    s, ''.join('    INCGFX_U16("%s/%02d.pal", ".gbapal"),\n' % (pd, i) for i in range(16)))
            if 'gTileset_%s =' % s not in hdr:
                hdr += ('\nconst struct Tileset gTileset_%s =\n{\n    .isCompressed = TRUE,\n    .isSecondary = TRUE,\n    .tiles = gTilesetTiles_%s,\n'
                        '    .palettes = gTilesetPalettes_%s,\n    .metatiles = gMetatiles_%s,\n    .metatileAttributes = gMetatileAttributes_%s,\n    .callback = NULL,\n};\n'
                        ) % (s, self.name, s, self.name, self.name)
            if 'gTileset_%s;' % s not in inc:
                inc = inc.replace('extern const struct Tileset gTileset_GenericBuilding1;\n',
                                  'extern const struct Tileset gTileset_GenericBuilding1;\nextern const struct Tileset gTileset_%s;\n' % s)
        for f, a, b in zip(('src/data/tilesets/graphics.h', 'src/data/tilesets/metatiles.h', 'src/data/tilesets/headers.h', 'include/tilesets.h'), old, (gfx, meta, hdr, inc)):
            if a != b: open(f, 'w').write(b)


def snap(c):
    return tuple(min(248, max(0, int(v)) // 8 * 8) for v in c)


def hsv(fn):
    def go(r, g, b):
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        h, s, v = fn(h * 360, s, v)
        return tuple(int(x * 255) for x in colorsys.hsv_to_rgb((h % 360) / 360, min(1, max(0, s)), min(1, max(0, v))))
    return go


TINTS = {}


# ------------------------------------------------------------------------------------------------ previews
_people = None


def person(gfx, facing='DOWN'):
    """First frame of a character sprite as an RGBA picture (for the previews only)."""
    global _people
    if _people is None:
        ptr = open('src/data/object_events/object_event_graphics_info_pointers.h').read()
        info = open('src/data/object_events/object_event_graphics_info.h').read()
        tab = open('src/data/object_events/object_event_pic_tables.h').read()
        pic = open('src/data/object_events/object_event_graphics.h').read()
        _people = (dict(re.findall(r'\[(OBJ_EVENT_GFX_\w+)\]\s*=\s*&(\w+)', ptr)), info, tab, dict(re.findall(r'(gObjectEventPic_\w+)\[\]\s*=\s*INC\w+\("([^"]+\.png)"', pic)))
    m = re.match(r'OBJ_EVENT_GFX_SPECIES\((\w+)\)', gfx)
    if m:
        path, w, h = 'graphics/pokemon/%s/overworld.png' % m.group(1).lower(), 32, 32
    else:
        ptr, info, tab, pic = _people
        body = info[info.index('%s = ' % ptr[gfx]):][:1200]
        w, h = (int(re.search(r'\.%s = (\d+)' % k, body).group(1)) for k in ('width', 'height'))
        t = re.search(r'\.images = (\w+)', body).group(1)
        path = pic[re.search(r'gObjectEventPic_\w+', tab[tab.index(t + '['):]).group(0)]
    im = Image.open(path)
    n = im.width // w
    f = {'DOWN': 0, 'UP': 1, 'LEFT': 2, 'RIGHT': 2}[facing]
    f = f if f < n and n >= 3 else 0
    im = im.crop((f * w, 0, f * w + w, h))
    px = im.load()
    pal = im.getpalette()
    out = Image.new('RGBA', im.size)
    o = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y]: o[x, y] = tuple(pal[px[x, y] * 3:px[x, y] * 3 + 3]) + (255,)
    return out.transpose(Image.FLIP_LEFT_RIGHT) if facing == 'RIGHT' else out


def picture(mapname, people=True, marks=False):
    """The room as the written game files draw it."""
    from PIL import ImageDraw
    m = json.load(open('data/maps/%s/map.json' % mapname))
    lay = maptool.layouts()[m['layout']]
    im = maptool.render(lay)
    if people:
        for o in sorted(m['object_events'], key=lambda o: o['y']):
            f = re.search(r'FACE_(UP|DOWN|LEFT|RIGHT)$', o['movement_type'])
            s = person(o['graphics_id'], f.group(1) if f else 'DOWN')
            im.alpha_composite(s, (max(0, o['x'] * 16 + 8 - s.width // 2), max(0, o['y'] * 16 + 16 - s.height)))
    if marks:
        d = ImageDraw.Draw(im)
        b = maptool.read_blocks(lay)
        for y, r in enumerate(b):
            for x, v in enumerate(r):
                if v & 0xc00 and v & 0x3ff != 8: d.rectangle((x * 16 + 6, y * 16 + 6, x * 16 + 8, y * 16 + 8), fill=(255, 0, 0))
        for w in m['warp_events']: d.rectangle((w['x'] * 16 + 1, w['y'] * 16 + 1, w['x'] * 16 + 14, w['y'] * 16 + 14), outline=(255, 0, 255))
    return im
