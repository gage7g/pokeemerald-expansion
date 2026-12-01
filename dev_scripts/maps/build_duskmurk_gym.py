"""Marley's gym (Duskmurk): an original overgrown hedge maze.

Uses the Celadon gym tile set, but the floor plan is new. Tiles are picked by rules
taken from how the real gym uses each tile (sand edges, bush shadows, wall shading).
Letters: . floor   b bush (its top half is drawn on the tile above)   s sand   f flowers   U/V statue top/bottom
"""
import sys
sys.path.insert(0, 'dev_scripts/maps')
import maptool

PLAN = '''
.............
.bbb.sssss.b.
.....sssss...
.f.bb.sss.bb.
..b...sss...b
.bb.f.sss.f.b
......sss....
.bbbb.....bbb
.f...bbbbb...
.....b...b...
.bbb..f..bbb.
.....bbb.....
.f...b.b...f.
..bb.....bb..
sssssssssssss
sssUsssssUsss
sssVsssssVsss
sssssssssssss
sssssssssssss
'''.strip().split('\n')

W, H = 15, 22
SANDISH = 'sUV'


def build():
    g = ['W' * W, 'W' * W] + ['W' + r + 'W' for r in PLAN] + ['W' * W]
    assert len(g) == H and all(len(r) == W for r in g)
    for y in range(H):
        for x in range(W):
            if g[y][x] == 'b':
                # only places the real gym shows a bush
                assert x > 1 and y > 2 and g[y - 1][x] not in SANDISH and not (x == W - 2 and y == 3), (x, y)

    def at(x, y):
        if 0 <= x < W and 0 <= y < H:
            return g[y][x]
        return 'W'

    def sand(x, y):
        return at(x, y) in SANDISH or (at(x, y) == 'W' and y >= H - 2 and 0 < x < W - 1)

    c = W // 2
    out = [[0] * W for _ in range(H)]
    blk = lambda m, coll=0, elev=3: m | (coll << 10) | (elev << 12)
    wall = lambda m: blk(m, 1, 0)
    # top wall
    for x in range(W):
        d = abs(x - c)
        if x < 2 or x >= W - 2:
            t0 = [0x290, 0x291, 0x292, 0x293][x if x < 2 else x - (W - 4)]
            t1 = [0x298, 0x299, 0x29a, 0x29b][x if x < 2 else x - (W - 4)]
        else:
            t0 = 0x2b3 if d == 0 else (0x284 if d in (1, 2) else 0x283)
            t1 = 0x28c if t0 == 0x284 else 0x28b
        out[0][x] = wall(t0)
        out[1][x] = wall(t1)
        out[H - 1][x] = wall(0x008)
    for y in range(2, H - 1):
        m = 0x2a0 if y < H - 3 else (0x2a3 if y == H - 3 else 0x294)
        out[y][0] = out[y][W - 1] = wall(m)
    for i, m in enumerate((0x174, 0x175, 0x176)):
        out[H - 1][c - 1 + i] = wall(m)

    for y in range(2, H - 1):
        for x in range(1, W - 1):
            ch = g[y][x]
            par = (x + y) & 1
            bush_below = at(x, y + 1) == 'b'
            if ch == 'b':
                v = wall(0x28d if bush_below else 0x295)
            elif ch == 'U':
                v = wall(0x2b8)
            elif ch == 'V':
                v = wall(0x2b9)
            elif ch == 'f':
                v = blk(0x2b6 if par else 0x2b7)
            elif ch == 's':
                up, dn = sand(x, y - 1), sand(x, y + 1)
                lf, rt = sand(x - 1, y), sand(x + 1, y)
                lwall = at(x - 1, y) == 'W'
                rwall = at(x + 1, y) == 'W'
                if rwall:
                    rt = True
                if y == H - 2 and c - 1 <= x <= c + 1:
                    v = blk((0x2b0, 0x2b1, 0x2b2)[x - c + 1])
                elif lwall:
                    v = blk(0x2a4 if up else 0x29c)
                elif not up and not lf:
                    v = blk(0x2ab)
                elif not up and not rt:
                    v = blk(0x2ad)
                elif not up:
                    v = blk(0x29d)
                elif not dn and not lf:
                    v = blk(0x2a8)
                elif not dn and not rt:
                    v = blk(0x2aa)
                elif not dn:
                    v = blk(0x2a9)
                elif not lf:
                    v = blk(0x2a6)
                elif not rt:
                    v = blk(0x2a7)
                elif not sand(x - 1, y - 1):
                    v = blk(0x2ae)
                elif not sand(x + 1, y - 1) and not rwall:
                    v = blk(0x2af)
                elif not sand(x - 1, y + 1):
                    v = blk(0x29e)
                elif not sand(x + 1, y + 1) and not rwall:
                    v = blk(0x29f)
                else:
                    v = blk(0x2a5)
            else:  # floor
                if y == 2 and bush_below:
                    m = 0x287 if x & 1 else 0x297
                elif y == 2:
                    m = 0x2a1 if x == 1 else 0x2a2 if x == W - 2 else (0x28f if x & 1 else 0x288)
                elif x == 1:
                    m = 0x28a if y & 1 else 0x289
                elif bush_below:
                    m = 0x286 if par else 0x285
                else:
                    m = 0x281 if par else 0x282
                v = blk(m)
            out[y][x] = v
    return out


if __name__ == '__main__':
    import os
    b = build()
    if len(sys.argv) > 1:
        maptool.render(maptool.layouts()['LAYOUT_CELADON_CITY_GYM'], b).save(sys.argv[1])
    else:
        os.makedirs('data/layouts/DuskmurkTown_Gym', exist_ok=True)
        maptool.write_blocks('data/layouts/DuskmurkTown_Gym/map.bin', b)
        maptool.write_blocks('data/layouts/DuskmurkTown_Gym/border.bin', [[0x0408, 0x0408], [0x0408, 0x0408]])
