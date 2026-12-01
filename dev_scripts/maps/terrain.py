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

    def vrect(self, x0, y0, x1, y1, t):   # vertex rectangle (inclusive)
        for y in range(max(0, y0), min(self.h, y1) + 1):
            for x in range(max(0, x0), min(self.w, x1) + 1):
                self.V[y][x] = t

    def path(self, x0, y0, x1, y1):       # path over cells x0..x1, y0..y1
        for y in range(y0, y1 + 2):
            for x in range(x0, x1 + 2):
                self.P[y][x] = 1

    def build(self):
        out = [[0] * self.w for _ in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                c = (self.V[y][x], self.V[y][x+1], self.V[y+1][x], self.V[y+1][x+1])
                s = set(c)
                if s == {'G'}:
                    p = (self.P[y][x], self.P[y][x+1], self.P[y+1][x], self.P[y+1][x+1])
                    out[y][x] = walk(PATH.get(p, 0xdc)) if any(p) else walk(GRASS[y % 2][x % 2])
                elif s == {'W'}:
                    out[y][x] = sea(0x12b)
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
        # canopy: the tips of the top trees poke into the grass above them
        for y in range(1, self.h):
            for x in range(self.w):
                if self.trees[y][x] and not self.trees[y - 1][x] and self.cells[y - 1][x] in (None, walk(0x0d)):
                    above = out[y - 1][x] & 0x3FF
                    if above in (0x08, 0x09, 0x10, 0x11, 0x01, 0x0d):   # (tall grass gives way to the tips)
                        out[y - 1][x] = walk(0x0e + x % 2)
        return out

    def forest(self, x0, y0, x1, y1):
        """Trees are 2x2 metatiles on an even grid, so forests should start on even
        x/y and end on odd x/y, or the edge trees get cut in half."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.trees[y][x] = True

    def clear_forest(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.trees[y][x] = False

    def _is_tree(self, x, y):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return True       # the map edge counts as more forest
        return self.trees[y][x]

    def _tree_tile(self, x, y):
        """FRLG forest tiles, as used in Route 1 and the Kanto maps. Going down a column of trees:
        (canopy tips on the grass above) B, A, B, A, ..., B, trunks.  B rows right under the canopy
        use the open-topped 1e/1f; later B rows use 1c/1d. Open left/right sides use the grass-edged
        versions. Trees sit on an even grid: start forests on even x/y and end them on odd x/y."""
        px = x % 2
        ys = y
        while ys > 0 and self._is_tree(x, ys - 1):
            ys -= 1
        k = y - ys
        top_open = ys > 0
        left_open = not self._is_tree(x - 1, y) and px == 0
        right_open = not self._is_tree(x + 1, y) and px == 1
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
        if (k == 0 and top_open) or left_open or right_open:  # B row, open top or sides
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
                    out[y][x] = walk(PATH.get(p, 0xdc)) if any(p) else walk(GRASS[y % 2][x % 2])
                elif s == {'W'}:
                    out[y][x] = sea(0x12b)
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
        # canopy: the tips of the top trees poke into the grass above them
        for y in range(1, self.h):
            for x in range(self.w):
                if self.trees[y][x] and not self.trees[y - 1][x] and self.cells[y - 1][x] in (None, walk(0x0d)):
                    above = out[y - 1][x] & 0x3FF
                    if above in (0x08, 0x09, 0x10, 0x11, 0x01, 0x0d):   # (tall grass gives way to the tips)
                        out[y - 1][x] = walk(0x0e + x % 2)
        return out

    def forest(self, x0, y0, x1, y1):
        """Trees are 2x2 metatiles on an even grid, so forests should start on even
        x/y and end on odd x/y, or the edge trees get cut in half."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h:
                    self.trees[y][x] = True

    def clear_forest(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.trees[y][x] = False

    def _is_tree(self, x, y):
        if not (0 <= x < self.w and 0 <= y < self.h):
            return True       # the map edge counts as more forest
        return self.trees[y][x]

    def _tree_tile(self, x, y):
        px, py = x % 2, y % 2
        left, right, below = self._is_tree(x - 1, y), self._is_tree(x + 1, y), self._is_tree(x, y + 1)
        if not below:
            if not left and px == 0:
                return wall(0x26)              # bottom-left corner
            if not right and px == 1:
                return wall(0x27)              # bottom-right corner
            return wall(0x24 + px)             # trunks over the grass
        if not left and px == 0:
            return wall(0x16 if py == 0 else 0x1e)
        if not right and px == 1:
            return wall(0x17 if py == 0 else 0x1f)
        return wall(TREE[py][px])

    def stamp(self, ch, x0, y0, water_to_sea=False):
        for dy, row in enumerate(ch):
            for dx, b in enumerate(row):
                if water_to_sea and (b & 0x3FF) in WATER_MTS:
                    b = sea(0x12b)
                self.cells[y0 + dy][x0 + dx] = b

    def cell(self, x, y, b):
        self.cells[y][x] = b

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
