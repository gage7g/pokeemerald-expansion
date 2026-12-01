"""Rock Tunnel style caves, drawn from a floor plan.

Plan letters:  o floor   r small rock   c cracked floor (2x2, top-left letter)
               X cave exit (put it on a floor tile in the bottom row of floor; the wall below gets the opening)
Anything else is solid rock. Walls are worked out from where the floor is, the same way the
real Rock Tunnel and Altering Cave maps draw them (every wall tile is checked against its neighbours).
"""
import collections
import maptool

SRC = 'LAYOUT_SIX_ISLAND_ALTERING_CAVE'
FLOORISH = 'orcX'

# wall tile by which sides touch floor (U, D, L, R)
EDGE = {
    (0, 1, 0, 0): 0x299, (1, 0, 0, 0): 0x289, (0, 0, 0, 1): 0x292, (0, 0, 1, 0): 0x290,
    (0, 1, 0, 1): 0x29a, (0, 1, 1, 0): 0x298, (1, 0, 0, 1): 0x28a, (1, 0, 1, 0): 0x288,
}
# outer corners: only a diagonal touches floor
CORNER = {(1, 1): 0x29b, (-1, 1): 0x29c, (1, -1): 0x2a3, (-1, -1): 0x2a4}
VOID = 0x291


def _full():
    L = maptool.layouts()
    c = collections.defaultdict(collections.Counter)
    for row in maptool.read_blocks(L[SRC]):
        for v in row:
            c[v & 0x3ff][v] += 1
    return {m: cnt.most_common(1)[0][0] for m, cnt in c.items()}


def build(plan):
    full = _full()
    g = [list(r) for r in plan]
    H, W = len(g), max(len(r) for r in g)
    for r in g:
        r += ['.'] * (W - len(r))
    fl = lambda x, y: 0 <= x < W and 0 <= y < H and g[y][x] in FLOORISH
    out = [[full[VOID]] * W for _ in range(H)]
    errors = []
    for y in range(H):
        for x in range(W):
            ch = g[y][x]
            if ch in FLOORISH:
                if x in (0, W - 1) or y in (0, H - 1):
                    errors.append((x, y, 'floor on map edge'))
                m = {'o': 0x281, 'r': 0x283, 'c': 0x2d5, 'X': 0x287}[ch]
                out[y][x] = full[m]
                continue
            k = (int(fl(x, y - 1)), int(fl(x, y + 1)), int(fl(x - 1, y)), int(fl(x + 1, y)))
            if any(k):
                if k not in EDGE:
                    errors.append((x, y, 'wall between two floors'))
                    continue
                # an inside corner: the corner between its two rock sides must be rock
                u, dn, l, r = k
                if sum(k) == 2 and fl(x + (1 if l else -1), y + (1 if u else -1)):
                    errors.append((x, y, 'floor on far diagonal'))
                out[y][x] = full[EDGE[k]]
            else:
                d = [(dx, dy) for dx, dy in CORNER if fl(x + dx, y + dy)]
                if len(d) > 1:
                    errors.append((x, y, 'two floors touch one corner'))
                elif d:
                    out[y][x] = full[CORNER[d[0]]]
    # cracked floor is 2x2
    for y in range(H):
        for x in range(W):
            if g[y][x] == 'c':
                for (dx, dy), m in zip(((0, 0), (1, 0), (0, 1), (1, 1)), (0x2d5, 0x2d6, 0x2dd, 0x2de)):
                    if g[y + dy][x + dx] not in 'oc':
                        errors.append((x + dx, y + dy, 'crack needs floor'))
                    out[y + dy][x + dx] = full[m]
    # exits
    for y in range(H):
        for x in range(W):
            if g[y][x] == 'X':
                if fl(x, y + 1) or not (fl(x - 1, y) and fl(x + 1, y)):
                    errors.append((x, y, 'exit must sit on the bottom floor row with floor both sides'))
                for dx, m in zip((-1, 0, 1), (0x2c8, 0x2c9, 0x2ca)):
                    out[y + 1][x + dx] = full[m]
    return out, errors
