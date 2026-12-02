"""Brooks's gym (Tidemark): an original pool maze on the Cerulean gym tile set.

The frame (walls, pool edges, ladders, the leader's platform and the entrance landing) is laid
out for this room's own size; the walkway maze is new. Walkway pieces and the water shadows
they cast are picked by the same neighbour rules the real gym uses.
"""
import collections, os, sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool

SRC = 'LAYOUT_CERULEAN_CITY_GYM'
W, H = 19, 23
C = W // 2            # centre column
TOP, BOT = 5, H - 3   # pool top edge row, pool bottom edge row
LAND = BOT - 1        # entrance landing row

# walkway cells (x, y); the platform (C-1..C+1, rows 6-8) and the landing count as walkway too
WALK = set()
def hline(x0, x1, y):
    WALK.update((x, y) for x in range(x0, x1 + 1))
def vline(x, y0, y1):
    WALK.update((x, y) for y in range(y0, y1 + 1))

hline(4, C - 2, 7)            # left of the platform: dead end
hline(C + 2, 13, 7)           # right of the platform
vline(13, 7, 12)
hline(C + 1, 12, 10)          # side spur
hline(5, 13, 12)
vline(5, 12, 16)
hline(5, C + 1, 16)
vline(C + 1, 16, LAND - 1)

PIECE = {  # (up, down, left, right) -> walkway tile
    (0, 0, 1, 1): 0x2b2, (0, 0, 0, 1): 0x2b1, (1, 1, 0, 0): 0x29c, (0, 1, 0, 1): 0x2a1,
    (1, 0, 0, 1): 0x2a9, (0, 1, 1, 0): 0x2a2, (1, 0, 1, 0): 0x2aa, (0, 1, 1, 1): 0x2c5,
    (1, 1, 1, 0): 0x2c4,
}


def full():
    c = collections.defaultdict(collections.Counter)
    for row in maptool.read_blocks(maptool.layouts()[SRC]):
        for v in row:
            c[v & 0x3ff][v] += 1
    return {m: n.most_common(1)[0][0] for m, n in c.items()}


def build(walkways=None):
    """walkways: set of (x, y) walkway cells (default: Brooks's maze)."""
    WALK = walkways if walkways is not None else globals()['WALK']
    F = full()
    out = [[F[0x291]] * W for _ in range(H)]
    put = lambda x, y, m: out[y].__setitem__(x, F[m])
    plat = {(x, y) for x in range(C - 1, C + 2) for y in (6, 7, 8)}
    land = {(x, LAND) for x in range(C - 2, C + 3)}
    walk = lambda x, y: (x, y) in WALK or (x, y) in plat or (x, y) in land
    # frame
    for y in range(H - 1):
        put(0, y, 0x2a6 if y == 0 else 0x2ae)
        put(W - 1, y, 0x2a7 if y == 0 else 0x2af)
    put(0, H - 1, 0x008)
    put(W - 1, H - 1, 0x008)
    for x in range(1, W - 1):
        put(x, 0, 0x294 if x == C else 0x285 if x == 1 else 0x287 if x == W - 2 else 0x286)
        if x == 1:
            m1 = 0x28d
        elif x == W - 2:
            m1 = 0x28f
        elif x == C:
            m1 = 0x2c2
        elif abs(x - C) in (1, 3):
            m1 = 0x2cb
        else:
            m1 = 0x28e
        put(x, 1, m1)
        put(x, 2, 0x295 if x == 1 else 0x297 if x == W - 2 else 0x296)
        put(x, 3, 0x29d if x == 1 else 0x29f if x == W - 2 else 0x29e)
    for y in range(4, H - 1):
        put(1, y, 0x28c)
        put(W - 2, y, 0x281)
    for x in range(2, W - 2):
        put(x, 4, 0x281)
        put(x, H - 2, 0x281)
        put(x, H - 1, 0x008)
    for i, m in enumerate((0x174, 0x175, 0x176)):
        put(C - 1 + i, H - 1, m)
    for i, m in enumerate((0x2c8, 0x2c9, 0x2ca)):
        put(C - 1 + i, H - 2, m)
    for x in (3, W - 4):
        put(x, 4, 0x2a0)
        put(x, TOP, 0x2a8)
        put(x, BOT, 0x2c6)
        put(x, H - 2, 0x2ce)
    put(2, TOP, 0x288)
    put(W - 3, TOP, 0x28a)
    for x in range(4, W - 4):
        put(x, TOP, 0x289)
    for y in range(TOP + 1, BOT):
        put(2, y, 0x290)
        put(W - 3, y, 0x292)
    put(2, BOT, 0x298)
    put(W - 3, BOT, 0x29a)
    # leader's platform and the notch above it
    for i, m in enumerate((0x288, 0x289, 0x28a)):
        put(C - 1 + i, 4, m)
    for i, m in enumerate((0x2b0, 0x2d3, 0x291)):
        put(C - 1 + i, TOP, m)
    for r, ms in enumerate(((0x2a3, 0x2a4, 0x2a5), (0x2ab, 0x2ac, 0x2ad), (0x2b3, 0x2b4, 0x2b5))):
        for i, m in enumerate(ms):
            put(C - 1 + i, 6 + r, m)
    # landing
    for i, m in enumerate((0x2d0, 0x2b9, 0x2b9, 0x2b9, 0x2d1)):
        put(C - 2 + i, LAND, m)
    for x in range(C - 2, C + 3):
        if (x, LAND - 1) in WALK:
            assert C - 1 <= x <= C + 1
            put(x, LAND, 0x2ba)
    # pool water, walkways and shadows
    for y in range(TOP + 1, BOT):
        for x in range(3, W - 3):
            if (x, y) in plat or (x, y) in land:
                continue
            if (x, y) in WALK:
                k = (int(walk(x, y - 1)), int(walk(x, y + 1)), int(walk(x - 1, y)), int(walk(x + 1, y)))
                assert k in PIECE, ('walkway shape the real gym never uses', x, y, k)
                put(x, y, PIECE[k])
                continue
            A, L = walk(x, y - 1), walk(x - 1, y)
            AL, AR = walk(x - 1, y - 1), walk(x + 1, y - 1)
            if y == 9 and C - 1 <= x <= C + 1:
                m = (0x2bb, 0x2bc, 0x2bd)[x - C + 1]
            elif (x, y) == (C + 2, 6):
                m = 0x291
            elif A and L:
                m = 0x2c3
            elif A:
                assert AL or AR, ('single-cell walkway end', x, y)
                m = 0x2be if not AL else 0x2c7 if not AR else (0x2bd if x & 1 else 0x2bc)
            elif L:
                m = 0x293 if AL else 0x2b7
            elif AL:
                m = 0x2bf
            else:
                m = 0x291
            put(x, y, m)
    # bottom edge (with the shadow line where one reaches it) and the steps off the landing
    for x in range(4, W - 4):
        if C - 2 <= x <= C + 2:
            put(x, BOT, 0x2d2 if abs(x - C) == 2 else 0x2c1)
        else:
            above = out[BOT - 1][x] & 0x3ff
            put(x, BOT, 0x29b if above in (0x293, 0x2b7) else 0x299)
    return out


if __name__ == '__main__':
    b = build()
    if len(sys.argv) > 1:
        maptool.render(maptool.layouts()[SRC], b).save(sys.argv[1])
    else:
        os.makedirs('data/layouts/TidemarkTown_Gym', exist_ok=True)
        maptool.write_blocks('data/layouts/TidemarkTown_Gym/map.bin', b)
        maptool.write_blocks('data/layouts/TidemarkTown_Gym/border.bin', [[b[H - 1][0]] * 2] * 2)
