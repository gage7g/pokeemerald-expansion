"""Shining Helix: corner (vertex) based terrain painter for FRLG General tileset maps.
A map is painted from a vertex grid of terrain letters: G grass, S beach sand, W sea.
A second vertex mask paints sand paths on grass. Then chunks (buildings) are stamped on top."""
import maptool as m

# corner order: TL, TR, BL, BR (1 = the "inside" terrain)
SAND_WATER = {(0,0,0,1):0x10c,(0,0,1,0):0x10e,(0,0,1,1):0x10d,(0,1,0,0):0x11c,(0,1,0,1):0x114,(0,1,1,1):0x125,
              (1,0,0,0):0x11e,(1,0,1,0):0x116,(1,0,1,1):0x126,(1,1,0,0):0x11d,(1,1,0,1):0x12d,(1,1,1,0):0x12e,
              (1,1,1,1):0x115,(0,0,0,0):0x12b}
GRASS_SAND = {(0,0,0,1):0x1d5,(0,0,1,1):0x1d6,(0,0,1,0):0x1d7,(0,1,0,1):0x1dd,(1,0,1,0):0x1df,(0,1,0,0):0x1e5,
              (1,1,0,0):0x1e6,(1,0,0,0):0x1e7,(0,1,1,1):0x1e8,(1,0,1,1):0x1e9,(1,1,0,1):0x1ea,(1,1,1,0):0x1eb,
              (1,1,1,1):0x115}
PATH = {(0,0,0,1):0xd3,(0,0,1,1):0xd4,(0,0,1,0):0xd5,(0,1,0,1):0xdb,(1,0,1,0):0xdd,(0,1,0,0):0xe3,(1,1,0,0):0xe4,
        (1,0,0,0):0xe5,(0,1,1,1):0x102,(1,0,1,1):0x103,(1,1,0,1):0x104,(1,1,1,0):0x105,(1,1,1,1):0xdc}
# grass (1) next to water (0), as FRLG's own ponds and coasts do it (full block values).
# Inside corners where grass pokes into the water, (0,1,1,1) and (1,0,1,1), don't exist: keep ponds rectangular.
GRASS_WATER = {(0,0,0,1):0x1128,(0,0,1,0):0x1129,(0,0,1,1):0x3133,(0,1,0,0):0x1130,(0,1,0,1):0x112c,(1,0,0,0):0x1131,
               (1,0,1,0):0x112a,(1,1,0,0):0x1123,(1,1,0,1):0x1124,(1,1,1,0):0x1122}
GRASS = [[0x8, 0x9], [0x10, 0x11]]
TREE = [[0x14, 0x15], [0x1c, 0x1d]]
WATER_MTS = {0x273, 0x26f, 0x274, 0x276, 0x278, 0x26b, 0x26c, 0x12b}

def walk(mt):
    return 0x3000 | mt
def wall(mt):
    return 0x3400 | mt
def sea(mt):
    return 0x1000 | mt

class Map:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.V = [['G'] * (w + 1) for _ in range(h + 1)]
        self.P = [[0] * (w + 1) for _ in range(h + 1)]
        self.cells = [[None] * w for _ in range(h)]
        self.trees = [[False] * w for _ in range(h)]
        self.tall = [[False] * w for _ in range(h)]

    def vrect(self, x0, y0, x1, y1, t):   # vertex rectangle (inclusive)
        for y in range(max(0, y0), min(self.h, y1) + 1):
            for x in range(max(0, x0), min(self.w, x1) + 1):
                self.V[y][x] = t

    def path(self, x0, y0, x1, y1):       # path over cells x0..x1, y0..y1
        for y in range(y0, y1 + 2):
            for x in range(x0, x1 + 2):
                self.P[y][x] = 1

    def forest(self, x0, y0, x1, y1):
        """Trees are 2 metatiles wide on an even grid: start forests on even x and end them on odd x."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.trees[y][x] = True

    def tall_grass(self, x0, y0, x1, y1):
        """Tall grass only grows on plain grass (never on paths, sand or their edges)."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.tall[y][x] = True

    def clear_forest(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.trees[y][x] = False

    def _is_tree(self, x, y):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return True       # the map edge counts as more forest
        return self.trees[y][x]

    def _tree_tile(self, x, y):
        """FRLG forest tiles, copied from how Route 1 and Pallet Town are built. Going down a column:
        (canopy tips 0e/0f on the grass above) B, A, B, A, ..., B, trunks.
        B rows: 1c/1d inside, 1e/1f where the top or a side is open.  A rows: 14/15, 16/17 open sides.
        Trunks: 24/25, 26/27 open sides. A trunk row always comes right after a B row."""
        px = x % 2
        ys = y
        while ys > 0 and self._is_tree(x, ys - 1):
            ys -= 1
        k = y - ys
        top_open = ys > 0
        left_open = px == 0 and not self._is_tree(x - 1, y)
        right_open = px == 1 and not self._is_tree(x + 1, y)
        if not self._is_tree(x, y + 1):                      # trunks
            if left_open:
                return wall(0x26)
            if right_open:
                return wall(0x27)
            return wall(0x24 + px)
        if k % 2 == 1:                                        # A row
            if left_open:
                return wall(0x16)
            if right_open:
                return wall(0x17)
            return wall(0x14 + px)
        # a B row also holds the lower half of the tree above it, so it is open on a side
        # if either its own row or the row above is open there
        if k > 0:
            left_open = left_open or (px == 0 and not self._is_tree(x - 1, y - 1))
            right_open = right_open or (px == 1 and not self._is_tree(x + 1, y - 1))
        if left_open or right_open or (k == 0 and top_open):  # B row
            return wall(0x1e + px)
        return wall(0x1c + px)

    def build(self):
        out = [[0] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                c = (self.V[y][x], self.V[y][x+1], self.V[y+1][x], self.V[y+1][x+1])
                s = set(c)
                if s == {'G'}:
                    p = (self.P[y][x], self.P[y][x+1], self.P[y+1][x], self.P[y+1][x+1])
                    if any(p):
                        out[y][x] = walk(PATH.get(p, 0xdc))
                    elif self.tall[y][x]:
                        out[y][x] = walk(0x0d)
                    else:
                        out[y][x] = walk(GRASS[y % 2][x % 2])
                elif s == {'W'}:
                    out[y][x] = sea(0x12b)
                elif s == {'G', 'W'}:
                    k = tuple(1 if v == 'G' else 0 for v in c)
                    out[y][x] = GRASS_WATER.get(k, sea(0x12b))
                elif 'W' in s:
                    k = tuple(0 if v == 'W' else 1 for v in c)
                    mt = SAND_WATER.get(k, 0x115)
                    out[y][x] = walk(mt) if mt != 0x12b else sea(mt)
                else:
                    k = tuple(1 if v == 'S' else 0 for v in c)
                    out[y][x] = walk(GRASS_SAND.get(k, 0x115))
                if self.trees[y][x]:
                    out[y][x] = self._tree_tile(x, y)
                if self.cells[y][x] is not None:
                    out[y][x] = self.cells[y][x]
        self._canopy = set()
        self._repair(out)
        # canopy: the tips of the top trees poke into the grass above them
        for y in range(1, self.h):
            for x in range(self.w):
                if self.trees[y][x] and not self.trees[y - 1][x]:
                    above = out[y - 1][x] & 0x3FF
                    if above in (0x08, 0x09, 0x10, 0x11, 0x01, 0x0d):   # tall grass gives way to the tips
                        out[y - 1][x] = walk(0x0e + x % 2)
                        self._canopy.add((x, y - 1))
        self._repair_canopy(out)
        return out

    def _repair_canopy(self, out):
        import validate
        V, H = Map._pairs
        n = validate.norm
        fam = [0x0a, 0x0b, 0x0c, 0x0e, 0x0f]
        def cost(x, y, t):
            c = 0
            if y > 0 and (n(out[y-1][x] & 0x3FF), t) not in V: c += 1
            if y + 1 < self.h and (t, n(out[y+1][x] & 0x3FF)) not in V: c += 1
            if x > 0 and (n(out[y][x-1] & 0x3FF), t) not in H: c += 1
            if x + 1 < self.w and (t, n(out[y][x+1] & 0x3FF)) not in H: c += 1
            return c
        for _ in range(2):
            for (x, y) in sorted(self._canopy):
                t = out[y][x] & 0x3FF
                best = min(fam, key=lambda c: (cost(x, y, c), c != t))
                if cost(x, y, best) < cost(x, y, t):
                    out[y][x] = walk(best)

    def _repair(self, out):
        """Where a forest tile has a neighbor pair that never happens in the real FRLG maps
        (inside corners, mostly), swap in the forest tile that fits all four neighbors."""
        import validate
        if not hasattr(Map, '_pairs'):
            Map._pairs = validate.pairs()
        V, H = Map._pairs
        n = validate.norm
        fam = [0x14, 0x15, 0x16, 0x17, 0x1c, 0x1d, 0x1e, 0x1f, 0x24, 0x25, 0x26, 0x27]
        def cost(x, y, t):
            c = 0
            if y > 0 and (n(out[y-1][x] & 0x3FF), t) not in V: c += 1
            if y + 1 < self.h and (t, n(out[y+1][x] & 0x3FF)) not in V: c += 1
            if x > 0 and (n(out[y][x-1] & 0x3FF), t) not in H: c += 1
            if x + 1 < self.w and (t, n(out[y][x+1] & 0x3FF)) not in H: c += 1
            return c
        for _ in range(3):
            for y in range(self.h):
                for x in range(self.w):
                    if not self.trees[y][x] or self.cells[y][x] is not None:
                        continue
                    t = out[y][x] & 0x3FF
                    if cost(x, y, t) == 0:
                        continue
                    best = min(fam, key=lambda c: (cost(x, y, c), c != t, abs(c - t)))
                    if cost(x, y, best) < cost(x, y, t):
                        out[y][x] = wall(best)

    def stamp(self, ch, x0, y0, water_to_sea=False):
        for dy, row in enumerate(ch):
            for dx, b in enumerate(row):
                if water_to_sea and (b & 0x3FF) in WATER_MTS:
                    self.cells[y0 + dy][x0 + dx] = None     # let the terrain draw the sea and its shore
                    self.vrect(x0 + dx, y0 + dy, x0 + dx + 1, y0 + dy + 1, 'W')
                    continue
                self.cells[y0 + dy][x0 + dx] = b

    def cell(self, x, y, b):
        self.cells[y][x] = b

    def pond(self, x0, y0, x1, y1):
        """A small pond with a grass rim (FRLG's 3x3 pond set 1a0-1b2), cells x0..x1, y0..y1.
        It is an obstacle (marsh pool), not surfable water."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                r = 0 if y == y0 else 2 if y == y1 else 1
                c = 0 if x == x0 else 2 if x == x1 else 1
                self.cells[y][x] = 0x3400 | (0x1a0 + r * 8 + c)

    def ledge(self, x0, x1, y, gaps=(), stairs=()):
        """A one-way ledge (jump down south) across cells x0..x1 on row y. Gaps are open grass,
        stairs let you walk both ways. Ledge pieces next to a gap or stairs get the rounded ends."""
        holes = set(gaps) | set(stairs)
        for x in range(x0, x1 + 1):
            if x in stairs:
                self.cells[y][x] = walk(0x89)
            elif x in gaps:
                continue
            elif x + 1 in holes:
                self.cells[y][x] = 0x0400 | 0xb1
            elif x - 1 in holes:
                self.cells[y][x] = 0x0400 | 0xb0
            else:
                self.cells[y][x] = 0x0400 | 0x87


def mound(t, x0, y0, w, cave=None):
    """A rock mound (FRLG's own mound tiles), w wide (5 or more) and 4 tall, top-left at (x0, y0).
    cave: x of a cave mouth in the bottom row (the warp goes there)."""
    rows = [(0x68, 0x69, 0x6a), (0x70, 0x71, 0x72), (0x7b, 0x7c, 0x7d), (0x78, 0x79, 0x7a)]
    for dy, (l, mid, r) in enumerate(rows):
        for dx in range(w):
            mt = l if dx == 0 else r if dx == w - 1 else mid
            if dy == 3 and cave is not None and x0 + dx == cave:
                mt = 0xa9
            t.cell(x0 + dx, y0 + dy, m.full_block(mt))
