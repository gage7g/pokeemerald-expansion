"""Drakeshire gym: the clan's sanctuary. Three dragon heads wait for the orb of their own colour; then the stone claws let you pass."""
from gymart import *

W, H = 25, 28
PARTS = {'orb1': 2, 'orb2': 2, 'orb3': 2, 'head1': 2, 'head2': 2, 'head3': 2, 'gate': 2}
FLOOR = [(96, 72, 88), (136, 104, 104), (168, 136, 120), (192, 160, 136), (224, 200, 168)]
STONE = [(72, 64, 104), (112, 104, 136), (152, 144, 168), (192, 184, 192), (232, 228, 224)]
DARK = [(48, 32, 64), (80, 56, 88), (112, 80, 104), (144, 112, 128), (184, 152, 152)]
RED = [(96, 24, 48), (144, 32, 56), (184, 48, 64), (224, 88, 80), (248, 160, 128)]
GOLD = [(120, 72, 56), (184, 120, 56), (232, 176, 72), (255, 216, 112), (255, 248, 192)]
TEAL = [(24, 88, 120), (40, 128, 144), (72, 168, 168), (152, 224, 208)]
MOSS = [(48, 80, 72), (72, 120, 80), (104, 160, 88), (152, 200, 104)]
ORB = {1: [(120, 24, 48), (184, 40, 56), (240, 80, 72), (255, 152, 120), (255, 240, 224)], 2: [(24, 48, 136), (40, 88, 200), (72, 144, 248), (144, 208, 255), (240, 252, 255)], 3: [(24, 88, 64), (40, 136, 80), (80, 200, 104), (160, 240, 144), (240, 255, 232)]}
HEADS = {1: (18, 11), 2: (6, 11), 3: (12, 14)}         # orb number -> cell of the head that wants it (middle of three cells)
STANDS = {1: (3, 18), 2: (21, 18), 3: (12, 20)}

PLAN = '''
.........................
.........................
.........................
.nnnn...............nnnn.
.nnnn...............nnnn.
.n.....................n.
.........................
.w.....................w.
.ww...................ww.
.##########___##########.
.........................
.........................
.........................
.####...............####.
.wwww#.............#wwww.
.wwww#.............#wwww.
.#####..#########..#####.
.#.....#wwwwwwwww#.....#.
.#.....#www...www#.....#.
.#.....#ww.....ww#.....#.
.##..###ww.....ww###..##.
.#....#.www...www.#....#.
.#....#..www.www..#....#.
.#......................#
.........................
.........................
.........................
.........................'''.strip('\n').split('\n')
PLAN[23] = '.#.....................#.'


def scales(c, r):
    """floor of shield-shaped slabs, like the scales of a huge back"""
    row = c.Y // 8; x = c.X + (row % 2) * 8; u = x % 16 - 7.5; v = c.Y % 8; q = np.hypot(u / 8.2, (v + 1) / 9.); up = q > 1
    n = ((x // 16) * 3 + row * 5) % 4; ix = np.where(n == 0, 2, 3); edge_ = (q > .86) & (q <= 1.0); ix[edge_] = 1; ix[up] = 2; ix[(v == 0) & ~up] = 2; ix[(np.abs(u) < .6) & (v < 5)] = np.maximum(ix[(np.abs(u) < .6) & (v < 5)] - 1, 1); return pick(ix, r)


def head(k, full):
    """carved dragon head on a plinth, jaws open for an orb; 48 x 50"""
    h, d = new(20, 44); r = STONE; o = ORB[k]
    d.polygon([(3, 0), (6, 2), (12, 13), (7, 15), (4, 8)], fill=ti(r[3]), outline=INK); d.line((4, 2, 8, 12), fill=ti(r[4]))
    d.polygon([(0, 14), (8, 16), (9, 25), (5, 22), (1, 22), (2, 18)], fill=ti(r[1]), outline=INK); d.line((2, 16, 7, 19), fill=ti(r[2]))
    d.polygon([(7, 14), (12, 9), (19, 7), (19, 40), (13, 40), (9, 32), (7, 24)], fill=ti(r[2]), outline=INK)
    d.polygon([(9, 14), (13, 11), (19, 9), (19, 16), (12, 18)], fill=ti(r[3])); d.line((13, 11, 19, 9), fill=ti(r[4])); d.line((9, 15, 9, 24), fill=ti(r[3]))
    d.polygon([(9, 18), (15, 21), (14, 23), (10, 22)], fill=ti(o[3] if full else r[0]), outline=INK); d.line((8, 17, 16, 20), fill=ti(r[4]))
    d.line((17, 12, 17, 26), fill=ti(r[4])); d.line((18, 12, 18, 26), fill=ti(r[3])); d.line((19, 12, 19, 26), fill=ti(r[3])); d.ellipse((14, 25, 16, 27), fill=ti(r[0]))
    d.polygon([(11, 29), (19, 28), (19, 38), (13, 38)], fill=(56, 24, 48), outline=INK); 
    for x in (12, 16): d.polygon([(x, 29), (x + 2, 29), (x + 1, 33)], fill=(255, 252, 236))
    d.polygon([(9, 33), (12, 39), (19, 39), (19, 43), (12, 43), (8, 38)], fill=ti(r[2]), outline=INK); d.line((13, 40, 19, 40), fill=ti(r[4])); d.polygon([(13, 38), (15, 38), (14, 35)], fill=(255, 252, 236))
    a = np.array(h); a[:, 19][a[:, 19, 3] > 0] = np.where((a[:, 19, :3] == INK).all(-1)[:, None], a[:, 18], a[:, 19])[a[:, 19, 3] > 0]; h = Image.fromarray(a)
    im = Image.new('RGBA', (48, 52)); base = block3(44, 9, 11, STONE); im.alpha_composite(base, (2, 32)); im.alpha_composite(h, (4, 0)); f = np.array(flip(h)); im.alpha_composite(Image.fromarray(f), (24, 0))
    d = ImageDraw.Draw(im); d.rectangle((16, 45, 31, 50), fill=ti(o[2]), outline=INK); d.line((17, 46, 30, 46), fill=ti(o[3]))
    for x in (7, 38): d.polygon([(x, 47), (x + 2, 45), (x + 4, 47), (x + 2, 49)], fill=ti(GOLD[2]), outline=ti(STONE[0]))
    if full: im.alpha_composite(outline(pad(ball(12, o))), (17, 27))
    return im


def orbstand(k, full):
    """claw-footed stand, 18 x 30"""
    im, d = new(18, 32); r = GOLD; d.rectangle((2, 24, 15, 31), fill=ti(STONE[2]), outline=INK); d.line((3, 25, 14, 25), fill=ti(STONE[4])); d.line((3, 30, 14, 30), fill=ti(STONE[1])); d.rectangle((6, 16, 11, 24), fill=ti(r[1]), outline=INK); d.line((7, 17, 7, 23), fill=ti(r[3]))
    if full: im.alpha_composite(outline(pad(ball(11, ORB[k]))), (2, 1))
    d = ImageDraw.Draw(im); d.polygon([(2, 9), (4, 13), (13, 13), (15, 9), (14, 16), (3, 16)], fill=ti(r[2]), outline=INK); d.line((4, 14, 13, 14), fill=ti(r[4])); return im


def brazier(col=None):
    im, d = new(20, 36); r = DARK; d.polygon([(6, 34), (9, 22), (11, 22), (14, 34)], fill=ti(r[2]), outline=INK); d.line((9, 24, 8, 33), fill=ti(r[4])); d.rectangle((4, 32, 15, 35), fill=ti(r[2]), outline=INK); d.polygon([(1, 16), (18, 16), (15, 23), (4, 23)], fill=ti(GOLD[1]), outline=INK); d.line((3, 18, 16, 18), fill=ti(GOLD[3])); d.ellipse((1, 13, 18, 19), fill=ti(GOLD[2]), outline=INK); d.ellipse((3, 14, 16, 18), fill=(120, 40, 48))
    for s, cl in ((1., (224, 80, 56)), (.72, (248, 152, 56)), (.42, (255, 232, 128))):
        for cx, h, w in ((6, 9, 3), (10, 15, 4), (14, 8, 3)):
            for y in range(int(h * s) + 1): q = w * s * (1 - y / (h * s + 1)) ** .6; o = math.sin(y * .8 + cx) * .8; d.line((cx - q + o, 16 - y, cx + q + o, 16 - y), fill=cl)
    return im


def nest(k=0):
    """reed nest with eggs, 48 x 32"""
    im, d = new(48, 34); S = [(112, 72, 72), (160, 112, 80), (208, 160, 96), (240, 208, 136)]; r = random.Random(k)
    d.ellipse((0, 8, 47, 33), fill=ti(S[1]), outline=INK); d.ellipse((6, 10, 41, 26), fill=ti(S[0]))
    for i in range(60): 
        a = r.uniform(0, PI2); x, y = 23.5 + 20.5 * math.cos(a), 20.5 + 10 * math.sin(a); b = a + math.pi / 2 + r.uniform(-.5, .5); d.line((x - 4 * math.cos(b), y - 2.4 * math.sin(b), x + 4 * math.cos(b), y + 2.4 * math.sin(b)), fill=ti(S[r.choice((1, 2, 2, 3))]))
    for x, y, c1, c2 in ((8, 4, (232, 224, 240), (152, 112, 200)), (26, 3, (224, 240, 232), (72, 168, 160)), (17, 7, (255, 236, 208), (224, 120, 88))):
        e, q = new(14, 17); q.ellipse((0, 0, 13, 16), fill=ti(mix(c1, (120, 96, 136), .3)), outline=INK); q.ellipse((1, 1, 10, 13), fill=ti(c1)); 
        for u, v in ((4, 3), (8, 7), (3, 9), (9, 12)): q.rectangle((u, v, u + 1, v + 1), fill=ti(c2))
        q.point((3, 2), fill=(255, 255, 255)); im.alpha_composite(e, (x, y))
    d = ImageDraw.Draw(im); m = np.array(im)
    for i in range(26): x = 4 + i * 1.6; y = 24 + 5.5 * math.sin(math.pi * i / 25); d.line((x - 3, y + r.uniform(-1, 1), x + 3, y + r.uniform(-1, 1)), fill=ti(S[r.choice((1, 2, 3))]))
    return im


def claws(shut):
    """three stone claws rise out of the threshold, 48 x 36; open: only their tips show"""
    im, d = new(48, 40); r = STONE
    for x in (0, 16, 32):
        if shut: d.polygon([(x + 1, 39), (x + 1, 20), (x + 4, 8), (x + 10, 1), (x + 9, 10), (x + 14, 20), (x + 14, 39)], fill=ti(r[2]), outline=INK); d.line((x + 3, 37, x + 3, 20), fill=ti(r[4])); d.line((x + 4, 19, x + 7, 8), fill=ti(r[4])); d.line((x + 12, 37, x + 12, 21), fill=ti(r[1])); d.line((x + 11, 20, x + 8, 11), fill=ti(r[1])); d.line((x + 2, 30, x + 13, 30), fill=ti(r[1])); d.line((x + 2, 24, x + 13, 24), fill=ti(r[1])); d.rectangle((x + 1, 34, x + 14, 39), fill=ti(GOLD[2]), outline=INK); d.line((x + 2, 35, x + 13, 35), fill=ti(GOLD[4]))
        else: d.ellipse((x + 3, 29, x + 12, 34), fill=(56, 32, 64), outline=ti(FLOOR[0])); d.polygon([(x + 6, 32), (x + 8, 28), (x + 9, 32)], fill=ti(r[3]), outline=INK)
    return im


def banner():
    """clan cloth: a flame between two wings"""
    im, d = new(24, 36); d.rectangle((0, 0, 23, 2), fill=ti(GOLD[3]), outline=INK); d.polygon([(2, 3), (21, 3), (21, 28), (12, 34), (11, 34), (2, 28)], fill=ti(RED[2]), outline=INK); d.line((3, 4, 3, 27), fill=ti(RED[3])); d.line((20, 4, 20, 27), fill=ti(RED[1])); d.line((4, 6, 19, 6), fill=ti(GOLD[2]))
    d.polygon([(11, 9), (14, 15), (14, 19), (11, 22), (9, 19), (9, 15)], fill=ti(GOLD[3])); d.polygon([(11, 15), (12, 18), (11, 20), (10, 18)], fill=ti(RED[2]))
    for s in (-1, 1):
        for i, (l, y) in enumerate(((7, 11), (6, 14), (4, 17))): d.line((11.5 + s * 3, y + 5, 11.5 + s * l, y), fill=ti(GOLD[2]), width=2 if i == 0 else 1)
    d.line((6, 26, 11, 29), fill=ti(GOLD[2])); d.line((12, 29, 17, 26), fill=ti(GOLD[2])); return im


def glass():
    """round coloured window, 40 x 38"""
    im, d = new(38, 38); d.ellipse((0, 0, 37, 37), fill=ti(GOLD[2]), outline=INK); d.ellipse((3, 3, 34, 34), fill=(64, 96, 184), outline=INK); C = [ORB[1][2], GOLD[3], ORB[2][2], ORB[3][2]]
    for k in range(12): d.pieslice((4, 4, 33, 33), k * 30, k * 30 + 30, fill=ti(C[k % 4]), outline=INK)
    d.ellipse((10, 10, 27, 27), fill=ti(GOLD[4]), outline=INK); d.polygon([(18, 11), (23, 18), (23, 22), (18, 26), (14, 22), (14, 18)], fill=ti(RED[3]), outline=INK); d.polygon([(18, 17), (20, 21), (18, 24), (16, 21)], fill=ti(GOLD[3])); d.arc((1, 1, 36, 36), 180, 280, fill=ti(GOLD[4])); return im


def fern(k=0):
    im, d = new(18, 16); G = MOSS
    for a in (-2.75, -2.2, -1.57, -.95, -.4):
        for i in range(18): t = i / 18; L = 9.5; x = 8.5 + math.cos(a) * L * t; y = 14 + math.sin(a) * L * t * 1.25 + 4 * t * t; w = 1.8 * math.sin(math.pi * min(1, t + .12)); d.line((x - w, y, x + w, y), fill=ti(G[2])); d.point((x - w, y), fill=ti(G[3])); d.point((x + w, y), fill=ti(G[1]))
    return outline(im, ti(G[0]))


def face(c, wall, V):
    a = slabs(c, DARK, 16, 12, joint=0, wear=.02); r = lambda lo, hi, col, m=True: a.__setitem__((V >= lo) & (V <= hi) & m, col)
    r(0, 7, DARK[3]); r(7, 7, DARK[4]); r(8, 8, DARK[0]); r(0, 0, DARK[0]); a[(V < 7) & (V > 0) & (c.X % 16 == 0)] = DARK[1]; p = c.X % 64; col = (p < 10); r(8, 35, 0, col)
    b = pick(np.select([p == 0, p < 3, p < 5, p < 7, p < 9], [0, 3, 4, 3, 2], 0), DARK); m = (V >= 1) & (V < 35) & col; a[m] = b[m]; r(34, 34, DARK[0]); r(35, 39, GOLD[1]); r(39, 39, GOLD[4]); r(35, 35, GOLD[0]); a[(V == 37) & (c.X % 8 < 4)] = GOLD[3]
    return a


def draw(c, st):
    P = lambda ch: c.cells(PLAN, ch); room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}; low, pool, nests, gate = P('#'), P('w'), P('n'), P('_')
    shell(c, room, face, [DARK[0], DARK[1], DARK[2], DARK[3], DARK[4]]); c.solid[:] = 1; F = c.mask(room); c.walk(room - low - pool - nests)
    c.paint(F, scales(c, FLOOR))
    # inner sanctum and entry: dressed stone
    in_ = c.mask({(x, y) for x, y in room if y < 9}); c.paint(in_, slabs(c, [STONE[0], STONE[1], STONE[2], (176, 168, 184), STONE[3]], 16, 16, joint=1, wear=.03))
    # carpet
    def carpet(x0, y0, x1, y1):
        m = c.mask({(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}); lx = c.X - x0 * 16; w = (x1 - x0 + 1) * 16; q = np.minimum(lx, w - 1 - lx); c.shade(moved(m, 1, 1) & ~m & F); c.paint(m, RED[2]); c.paint(m & (c.Y % 2 == 0) & (c.X % 4 == 0), RED[1]); c.paint(m & (q == 0), RED[0]); c.paint(m & (q >= 2) & (q < 4), GOLD[2]); c.paint(m & (q == 2), GOLD[3]); d_ = np.abs(c.X - (x0 * 16 + w / 2 - .5)) + np.abs((c.Y - y0 * 16) % 32 - 15.5); d_[(c.Y - y0 * 16) // 32 >= ((y1 + (y1 < 26) - y0) * 16) // 32] = 99; c.paint(m & (d_ < 9) & (d_ > 6), GOLD[2]); c.paint(m & (d_ < 3), GOLD[3]); t_ = c.Y - y0 * 16; c.paint(m & (t_ < 3), GOLD[2]); c.paint(m & (t_ == 0), GOLD[4]); c.paint(m & (t_ == 3), RED[0])
    carpet(11, 4, 13, 8); carpet(11, 23, 13, 26)
    # pools with a stone lip
    B = rounded(c.mask(pool), 5) & F; lip = outset(B, 3) & ~B & F; c.paint(lip, STONE[3]); c.paint(outset(B, 3) & ~outset(B, 2) & F, STONE[0]); c.paint(outset(B, 2) & ~outset(B, 1) & F, STONE[4]); wl = down(~B, 5) & B; c.paint(B, water(c, TEAL, seed=9)); c.paint(wl, STONE[1]); c.paint(wl & (c.X % 16 == 0), STONE[0]); c.paint(B & down(~B, 6) & ~wl, TEAL[0]); c.paint(B & down(~B, 1), STONE[0])
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)), (.76, .74, .86))
    # low walls
    L = c.mask(low); f = down(L, 9) & ~L & F; 
    for q in range(1, 9): f |= down(L, q) & ~L & F
    c.shade(down(L, 14) & ~L & ~f & F); c.shade(moved(L | f, 3, 2) & ~L & ~f & F)
    c.paint(f, slabs(c, STONE, 16, 8, joint=0)); c.paint(f & ~down(L, 8), STONE[0]); c.paint(f & down(L, 1), INK); c.paint(L, STONE[3]); c.paint(L & ((c.X % 16 == 0) | (c.Y % 16 == 0)), STONE[2]); c.paint(L & ~inset(L, 1), INK); c.paint(L & inset(L, 1) & ~inset(L, 2), STONE[4]); c.paint(L & inset(L, 4) & ~inset(L, 5), STONE[2])
    stand = lambda *a, **k: K_stand(c, F, *a, **k)
    # fire light first
    FIRE = [(8, 9), (16, 9), (9, 5), (15, 5), (8, 24), (16, 24), (9, 16), (15, 16)]
    for x, y in FIRE: c.glow(x * 16 + 8, y * 16 - 4, 30, (255, 176, 88), (.14, .3))
    for k, (x, y) in HEADS.items():
        if st['head%d' % k]: c.glow(x * 16 + 8, y * 16 + 14, 23, ORB[k][3], (.4,), ry=14)
        stand(head(k, st['head%d' % k]), x - 1, y, [(x - 1, y), (x, y), (x + 1, y)], sw=52, sh=4, dy=1)
    for k, (x, y) in STANDS.items(): stand(orbstand(k, not st['orb%d' % k]), x, y, [(x, y)], sw=18)
    # gate
    G = c.mask(gate); c.paint(G, slabs(c, STONE, 16, 16, joint=1)); c.paint(G & ((c.X == 176) | (c.X == 223)), STONE[0]); c.paint(G & (c.Y % 16 == 0), STONE[4])
    im = claws(not st['gate']); c.put(im, 176, 10 * 16 - 40, sorted(gate) if not st['gate'] else None, layer=None if not st['gate'] else 'mid')
    if st['gate']: c.walk(gate)
    # fires, nests, columns
    for x, y in FIRE: stand(brazier(), x, y, [(x, y)], sw=18, dy=-3 if y in (9, 16) else 0)
    stand(nest(1), 1, 4, [(1, 4), (2, 4), (3, 4)], sw=50, dy=-2); stand(nest(2), 21, 4, [(21, 4), (22, 4), (23, 4)], sw=50, dy=-2)
    c.block(nests)
    for x, y, k in ((4, 3, 0), (20, 3, 1), (4, 4, 1), (20, 4, 0), (1, 5, 0), (23, 5, 1), (1, 6, 1), (23, 6, 0)): stand(fern(k), x, y, [(x, y)], sw=16)
    pil = column(18, 60, STONE, 6, 7)
    for x, y in ((6, 6), (18, 6), (3, 12), (21, 12), (4, 24), (20, 24)): stand(pil, x, y, [(x, y)], sw=22)
    for x, y in ((2, 17), (22, 17), (6, 19), (18, 19), (2, 21), (22, 21), (5, 22), (19, 22), (7, 21), (17, 21), (1, 24), (23, 24), (1, 26), (23, 26), (1, 10), (23, 10), (8, 22), (16, 22)): stand(fern(), x, y, [(x, y)], sw=16)
    for x, y in ((2, 14), (22, 15), (9, 18), (15, 17), (9, 20), (15, 21), (1, 8), (23, 8)): c.put(lotus((x + y) % 2), x * 16, y * 16 + 6)
    s = statue(STONE, ORB[1])
    for x in (10, 14): stand(s, x, 25, [(x, 25)], sw=20)
    doorway(c, 11, 13, 26, [ti(v) for v in GOLD], (255, 224, 168))
    c.put(glass(), 200 - 19, 9)
    for x in (3, 7, 15, 19): c.put(banner(), x * 16 + 4, 11)


def lotus(k):
    im, d = new(16, 11); d.ellipse((0, 1, 15, 10), fill=ti(MOSS[2]), outline=ti(MOSS[0])); d.ellipse((2, 2, 12, 7), fill=ti(MOSS[3])); d.polygon([(8, 6), (15, 3), (15, 7)], fill=ti(TEAL[1]))
    if k:
        for x, y in ((3, 2), (7, 0), (10, 2), (5, 4), (8, 4)): d.ellipse((x, y, x + 3, y + 4), fill=ti(RED[4]))
        d.ellipse((6, 2, 9, 5), fill=ti(GOLD[3]))
    return im
