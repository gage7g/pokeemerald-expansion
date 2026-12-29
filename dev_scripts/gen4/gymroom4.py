"""Dune Scar gym: a dig under a roof. Wind machines keep strips of sand flowing; stand on one and it carries you along."""
from gymart import *

W, H = 23, 28
SAND = [(160, 112, 88), (200, 152, 104), (224, 184, 128), (240, 208, 152), (255, 232, 184)]
DUST = [(176, 120, 80), (208, 152, 88), (232, 184, 104), (248, 216, 136), (255, 240, 184)]
ROCK = [(112, 64, 72), (160, 104, 88), (200, 144, 104), (232, 184, 136), (255, 224, 176)]
SCRUB = [(80, 72, 64), (120, 112, 64), (160, 152, 80), (200, 192, 112), (232, 224, 152)]
BONE = [(136, 112, 112), (184, 160, 136), (224, 208, 176), (248, 240, 216), (255, 255, 248)]
WOOD = [(88, 56, 64), (144, 96, 80), (184, 128, 96), (216, 160, 112), (240, 192, 144)]
IRON = [(56, 56, 88), (96, 104, 136), (136, 152, 176), (184, 200, 208), (232, 240, 240)]
RUST = [(104, 32, 56), (152, 48, 56), (200, 72, 56), (232, 120, 80), (255, 184, 128)]

PLAN = '''
.......................
.......................
.......................
.......ddddddddd.......
.......ddddddddd.......
.......ddddddddd.......
.......ddddddddd.......
.#######.......#######.
.########.....########.
.FFFFFFFF......v.....#.
.FFFFFFFF<<<<<<v.....#.
.FFFFFFFFo.....v.....#.
.FFFFFFFF..<<<<......#.
.###############...###.
.#...........<<<<v...#.
.#>>>>>>>........v...#.
.#...........>>>>v...#.
.####..###############.
.#.............>>>>.o#.
.#..<<<<<<....o......#.
.#.....o..<<<<<<.....#.
.###############...###.
.......................
.......................
.......................
.......................
.......................
.......................'''.strip('\n').split('\n')


def fossil():
    """an old long-necked swimmer, half dug out; 128 x 56"""
    im, d = new(128, 56); B = BONE
    def bone(pts, w):
        d.line(pts, fill=ti(B[0]), width=w + 2, joint='curve'); d.line(pts, fill=ti(B[2]), width=w, joint='curve'); d.line([(x, y - w / 3) for x, y in pts], fill=ti(B[4]), width=1)
    spine = [(18 + 92 * t, 27 + 7 * math.sin(t * 6.4 + .3) - 5 * t) for t in [i / 40 for i in range(41)]]
    for i in range(14, 29, 2):                                                        # ribs
        x, y = spine[i]; L = 15 * math.sin((i - 11) / 19 * math.pi) + 3
        for s in (-1, 1): bone([(x, y), (x + 3, y + s * L * .55), (x + 1, y + s * L)], 1)
    for (i, s, a) in ((15, 1, 1), (15, -1, 1), (28, 1, 0), (28, -1, 0)):              # paddles
        x, y = spine[i]; o = 8
        bone([(x, y + s * o), (x - 5, y + s * (o + 9))], 3); bone([(x - 5, y + s * (o + 9)), (x - 12, y + s * (o + 13))], 2); bone([(x - 5, y + s * (o + 9)), (x - 8, y + s * (o + 15))], 2)
    for i, (x, y) in enumerate(spine):
        w = 2.6 if 12 < i < 30 else 2.2 if i > 5 else 1.8
        if i % 2 == 0: d.ellipse((x - w - 1, y - w - 1, x + w + 1, y + w + 1), fill=ti(B[0])); d.ellipse((x - w, y - w, x + w, y + w), fill=ti(B[3])); d.point((x - 1, y - 1), fill=ti(B[4]))
    d.polygon([(2, 27), (8, 21), (18, 21), (21, 27), (18, 33), (9, 32)], fill=ti(B[3]), outline=ti(B[0])); d.line((4, 28, 14, 29), fill=ti(B[0])); d.ellipse((12, 23, 15, 26), fill=ti(B[0])); d.line((8, 22, 16, 22), fill=ti(B[4]))
    return im


def ammonite(d0=18):
    im, d = new(d0, d0); B = BONE; c = (d0 - 1) / 2; px = im.load()
    for y in range(d0):
        for x in range(d0):
            r = math.hypot(x - c, y - c); a = math.atan2(y - c, x - c)
            if r > c: continue
            s = (r / (c * .42) - a / PI2) % 1; ribs = int((a + r * .25) * 5) % 2
            px[x, y] = ti(B[0] if s < .2 or r > c - 1 else B[4] if s < .45 else B[3] if ribs else B[2]) + (255,)
    return im


def cactus(k=0):
    im, d = new(24, 32); G = [(40, 80, 72), (64, 120, 80), (96, 160, 88), (144, 200, 104), (208, 232, 144)]
    def limb(x0, y0, x1, y1): 
        d.rounded_rectangle((x0, y0, x1, y1), 4, fill=ti(G[2]), outline=INK); d.line((x0 + 2, y0 + 3, x0 + 2, y1 - 2), fill=ti(G[3])); d.line((x1 - 2, y0 + 3, x1 - 2, y1 - 2), fill=ti(G[1]))
        for y in range(y0 + 4, y1 - 2, 4): d.point((x0 + 4, y), fill=ti(G[4]))
    if k == 0: limb(1, 10, 7, 21); d.rectangle((5, 16, 10, 20), fill=ti(G[2])); d.line((5, 21, 9, 21), fill=INK); limb(16, 6, 22, 17); d.rectangle((13, 13, 18, 16), fill=ti(G[2])); d.line((14, 17, 18, 17), fill=INK); limb(8, 1, 15, 31); d.ellipse((9, 0, 13, 4), fill=(240, 128, 152), outline=INK)
    else: limb(6, 12, 17, 31); d.line((9, 14, 9, 29), fill=ti(G[3])); d.line((13, 14, 13, 29), fill=ti(G[1])); d.ellipse((9, 9, 14, 14), fill=(248, 200, 96), outline=INK)
    d.line((8, 31, 15, 31), fill=ti(G[0])); return im


def fan():
    """wind machine that moves the sand, 24 x 32"""
    im, d = new(24, 32); r = IRON
    d.rectangle((3, 24, 20, 31), fill=ti(r[1]), outline=INK); d.line((4, 25, 19, 25), fill=ti(r[3])); d.rectangle((10, 20, 13, 24), fill=ti(r[1]), outline=INK)
    d.ellipse((1, 0, 22, 21), fill=ti(r[2]), outline=INK); d.ellipse((3, 2, 20, 19), fill=(64, 72, 104), outline=INK)
    for k in range(4):
        a = k * math.pi / 2 + .5; d.pieslice((4, 3, 19, 18), math.degrees(a), math.degrees(a) + 48, fill=ti(r[4])); d.pieslice((4, 3, 19, 18), math.degrees(a) + 32, math.degrees(a) + 48, fill=ti(r[2]))
    d.ellipse((9, 8, 14, 13), fill=ti(RUST[2]), outline=INK); d.point((11, 10), fill=ti(RUST[4])); d.arc((2, 1, 21, 20), 190, 280, fill=ti(r[4])); d.point((6, 28), fill=(120, 232, 144)); d.point((7, 28), fill=(120, 232, 144)); d.rectangle((14, 27, 18, 29), fill=ti(r[0]))
    return im


def sunlamp():
    """tall heat lamp, 24 x 48"""
    im, d = new(24, 48); r = IRON
    d.polygon([(4, 47), (8, 42), (15, 42), (19, 47)], fill=ti(r[1]), outline=INK); d.rectangle((10, 18, 13, 44), fill=ti(r[2]), outline=INK); d.line((11, 19, 11, 43), fill=ti(r[4])); d.ellipse((1, 0, 22, 21), fill=ti(r[2]), outline=INK)
    d.ellipse((3, 2, 20, 19), fill=(248, 152, 72), outline=INK); d.ellipse((5, 4, 18, 17), fill=(255, 208, 104)); d.ellipse((7, 6, 16, 15), fill=(255, 248, 208)); d.arc((2, 1, 21, 20), 190, 280, fill=ti(r[4])); return im


def desk():
    """field desk with papers, flask and a small skull; 48 x 28"""
    im = block3(48, 14, 14, WOOD); d = ImageDraw.Draw(im); 
    for x in (4, 33): d.rectangle((x, 16, x + 10, 25), fill=ti(WOOD[3]), outline=ti(WOOD[0])); d.point((x + 5, 20), fill=INK); d.point((x + 6, 20), fill=INK)
    d.rectangle((16, 16, 31, 27), fill=ti(WOOD[0]))
    for x, y in ((4, 3), (13, 5)): d.rectangle((x, y, x + 8, y + 6), fill=(255, 252, 232), outline=ti(WOOD[1])); d.line((x + 2, y + 2, x + 6, y + 2), fill=(152, 152, 176)); d.line((x + 2, y + 4, x + 5, y + 4), fill=(152, 152, 176))
    o, e = new(48, 28); e.polygon([(29, 9), (33, 9), (35, 12), (27, 12)], fill=(120, 216, 200), outline=INK); e.rectangle((30, 5, 32, 9), fill=(224, 248, 248), outline=INK); im.alpha_composite(o)
    im.alpha_composite(ammonite(9), (37, 3)); return im


def shelf():
    """finds on a rack, 32 x 40"""
    im, d = new(32, 40); d.rectangle((0, 0, 31, 39), fill=ti(WOOD[1]), outline=INK); d.line((1, 1, 30, 1), fill=ti(WOOD[4]))
    for y in (3, 15, 27): d.rectangle((2, y, 29, y + 9), fill=ti(WOOD[0])); d.line((2, y + 10, 29, y + 10), fill=ti(WOOD[3]))
    im.alpha_composite(ammonite(9), (4, 4)); im.alpha_composite(ammonite(8), (20, 17))
    for x, y, col in ((15, 6, RUST[3]), (22, 5, IRON[3]), (4, 18, BONE[3]), (5, 30, RUST[2]), (14, 30, SAND[4]), (22, 29, IRON[2])): d.rectangle((x, y, x + 6, 12 if y < 14 else 24 if y < 26 else 36), fill=ti(col), outline=INK); d.line((x + 1, y + 1, x + 4, y + 1), fill=ti(mix(col, (255, 255, 255), .5)))
    return im


def tent():
    """canvas shelter, 48 x 40"""
    im, d = new(48, 40); c1 = [(144, 96, 80), (200, 168, 128), (232, 208, 168), (248, 236, 208)]
    d.polygon([(23, 1), (24, 1), (47, 37), (0, 37)], fill=ti(c1[2]), outline=INK); d.polygon([(24, 2), (46, 36), (34, 36)], fill=ti(c1[1])); d.polygon([(22, 4), (4, 35), (2, 36), (10, 36)], fill=ti(c1[3])); d.polygon([(23, 10), (24, 10), (32, 37), (15, 37)], fill=(88, 56, 72), outline=INK); d.polygon([(23, 13), (17, 36), (14, 37), (12, 37)], fill=ti(c1[0]))
    d.line((23, 0, 23, 6), fill=INK); d.line((0, 38, 47, 38), fill=ti(SAND[1])); d.line((8, 24, 12, 26), fill=ti(RUST[2])); return im


def tools():
    """bucket, brush and shovel, 16 x 22"""
    im, d = new(18, 24); d.line((13, 1, 13, 14), fill=INK, width=4); d.line((13, 1, 13, 14), fill=ti(WOOD[3]), width=2); d.polygon([(10, 13), (16, 13), (15, 21), (13, 23), (11, 21)], fill=ti(IRON[3]), outline=INK); d.line((12, 14, 12, 20), fill=ti(IRON[4]))
    d.polygon([(0, 13), (9, 13), (8, 23), (1, 23)], fill=ti(RUST[2]), outline=INK); d.ellipse((0, 11, 9, 15), fill=ti(SAND[2]), outline=INK); d.line((2, 16, 2, 21), fill=ti(RUST[4])); return im


def awning(w=48, a=RUST, b=SAND):
    """striped cloth hung on the wall, w x 20"""
    im, d = new(w, 22)
    for x in range(w):
        k = x // 6 % 2; h = 13 + int(4 * math.sin(math.pi * ((x % 6) + .5) / 6)); r = a if k else b
        d.line((x, 2, x, h), fill=ti(r[3] if not k else r[2])); d.line((x, 2, x, 4), fill=ti(r[4])); d.point((x, h), fill=INK); d.point((x, h - 1), fill=ti(r[1] if k else r[2]))
    d.rectangle((0, 0, w - 1, 2), fill=ti(WOOD[3]), outline=INK); d.line((0, 3, 0, 13), fill=INK); d.line((w - 1, 3, w - 1, 13), fill=INK); return im


def carving():
    """old sun sign cut into the wall, 32 x 24"""
    im, d = new(32, 26); d.rectangle((0, 0, 31, 25), fill=ti(ROCK[3]), outline=INK); d.rectangle((2, 2, 29, 23), outline=ti(ROCK[1])); d.line((1, 1, 30, 1), fill=ti(ROCK[4]))
    for k in range(12): a = k * PI2 / 12; d.line((15.5 + 6 * math.cos(a), 12.5 + 6 * math.sin(a), 15.5 + 9.5 * math.cos(a), 12.5 + 9.5 * math.sin(a)), fill=ti(ROCK[1]))
    d.ellipse((10, 7, 21, 18), fill=ti(RUST[3]), outline=ti(ROCK[0])); d.arc((12, 9, 19, 16), 180, 300, fill=ti(RUST[4])); d.ellipse((14, 11, 17, 14), fill=ti(ROCK[4])); return im


def face(c, wall, V):
    a = slabs(c, ROCK, 32, 12, joint=1, wear=.02); r = lambda lo, hi, col: a.__setitem__((V >= lo) & (V <= hi), col)
    r(0, 8, ROCK[1]); r(8, 8, ROCK[4]); a[(V == 5) & (c.X // 4 % 2 == 0) | (V == 3) & (c.X // 4 % 2 == 1) | (V == 4) & (c.X % 4 == 3)] = ROCK[3]; r(0, 0, ROCK[0]); r(9, 9, ROCK[0]); r(34, 34, ROCK[0]); r(35, 39, ROCK[3]); r(39, 39, ROCK[4]); a[(V == 37) & (c.X % 8 < 4)] = RUST[2]
    return a


def draw(c, st):
    P = lambda ch: c.cells(PLAN, ch); room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}; scrub, pit, dais = P('#'), P('F'), P('d')
    shell(c, room, face, ROCK); c.solid[:] = 1; F = c.mask(room); c.walk(room - scrub - pit - P('o'))
    base = speck(c, SAND[3], [SAND[2], SAND[4], SAND[2]], seed=7, n=13); wv = np.round(1.6 * np.sin(PI2 * c.X / 32)).astype(int); m = ((c.Y + wv) % 16 == 3) & (c.X % 32 < 20); base[m] = SAND[2]; base[((c.Y + wv) % 16 == 4) & (c.X % 32 > 2) & (c.X % 32 < 18)] = SAND[4]
    c.paint(F, base)
    # flowing sand
    flow = {}
    for ch, d_, b in (('<', (-1, 0), 'west'), ('>', (1, 0), 'east'), ('v', (0, 1), 'south')):
        cells = P(ch); M = rounded(c.mask(cells), 5); u = c.X * d_[0] + c.Y * d_[1]; w = np.abs((c.Y if d_[0] else c.X) % 16 - 7.5); q = (u + w * .8).astype(int) % 16
        T = pick(np.select([q < 1, q < 4, (q >= 8) & (q < 10)], [4, 3, 1], 2), DUST); c.paint(outset(M, 1) & ~M & F, SAND[2]); c.paint(M, T); c.paint(M & (w > 6.4), DUST[1]); c.paint(M & (w > 5.4) & (w < 6.4), DUST[3])
        for x, y in cells: c.beh[y, x] = {'west': 0x41, 'east': 0x40, 'south': 0x43}[b]
    # the dig
    A = rounded(c.mask(pit) & ~c.mask({(x, 12) for x in range(1, 9)}), 3) | c.mask({(x, y) for x, y in pit}); A = inset(A | ~F, 3) & F & (c.X > 19) 
    c.paint(A, SAND[0]); E = np.minimum(edt(A), 99); c.paint(A & (E > 1), ROCK[1]); inner = down(A, 7) & inset(A, 2); c.paint(inner, SAND[1]); c.paint(inner, speck(c, SAND[1], [SAND[0], SAND[2]], seed=2, n=14)); c.paint(A & ~inner & (c.Y % 3 == 0), ROCK[2]); c.paint(outset(A, 1) & ~A & F, SAND[4]); c.shade(inner & ~down(inner, 3), .86)
    x0, y0 = 20, 9 * 16; 
    for gx in range(20, 144, 24): c.paint(inner & (c.X == gx + 4), BONE[2])
    for gy in (170, 190): c.paint(inner & (c.Y == gy), BONE[2])
    f = fossil(); c.shade(np.pad(np.array(f)[..., 3] > 0, ((150, c.h * 16 - 150 - 56), (17, c.w * 16 - 17 - 128))), (.7, .7, .8)); c.put(f, 15, 148, layer='mid')
    # stone dais
    D = c.mask(dais); f0 = down(D, 6) & ~D; c.shade(down(D, 9) & ~D & ~f0 & F); c.paint(D, slabs(c, ROCK, 16, 16, joint=1, wear=.03)); c.paint(f0, ROCK[1]); c.paint(f0 & (c.X % 16 == 0), ROCK[0]); c.paint(f0 & ~down(D, 5), ROCK[0]); c.paint(D & ~inset(D, 1), ROCK[0]); c.paint(D & ~inset(D, 2) & inset(D, 1), ROCK[4])
    rug = c.mask({(x, y) for x in range(9, 14) for y in (4, 5)}); rug = rug & inset(rug, 2); e = edt(rug); c.shade(moved(rug, 1, 1) & ~rug); c.paint(rug, RUST[2]); c.paint(rug & (e <= 1), RUST[0]); c.paint(rug & (e > 2) & (e <= 3.1), SAND[3]); z = np.abs(c.X % 16 - 7.5) + np.abs(c.Y - 79.5); z[(c.X < 152) | (c.X >= 216)] = 99; c.paint(z < 8, SAND[3]); c.paint(z < 5, RUST[1]); c.paint(z < 2, SAND[4])
    # paved way in
    pv = c.mask({(x, y) for x in range(10, 13) for y in range(23, 27)}); c.paint(pv, slabs(c, ROCK, 16, 16, stagger=False, joint=1, wear=.05)); c.shade(moved(pv, 1, 1) & ~pv & F)
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)) & ~A, (.78, .74, .84))
    # rows of scrub
    h = rounded(c.mask(scrub), 5); lump = (np.hypot((c.X % 16 - 7.5) / 9.2, (c.Y % 16 - 7.5) / 9.6) < 1); h = h & (lump | inset(h, 5)); c.shade(moved(h, 2, 3) & ~h & F); c.paint(h, leaves(c, SCRUB, 8, 8)); low = h & ~moved(h, 0, -5); c.paint(low, leaves(c, [SCRUB[0], SCRUB[0], SCRUB[1], SCRUB[1], SCRUB[2]], 8, 8)); c.paint(h & ~inset(h, 1), SCRUB[0]); hi = h & ~down(h, 5) & inset(h, 1); c.paint(hi & (c.Y % 8 < 4), leaves(c, [SCRUB[2], SCRUB[2], SCRUB[3], SCRUB[4], SCRUB[4]], 8, 8))
    for x, y in sorted(scrub):
        if (x * 7 + y * 5) % 9 == 0: q = (c.X - x * 16 - 11) ** 2 + (c.Y - y * 16 - 4) ** 2; c.paint((q < 6) & h, (248, 160, 136)); c.paint((q < 1) & h, (255, 240, 200))
    stand = lambda *a, **k: K_stand(c, F, *a, **k)
    # fence around the dig
    for x in range(1, 9):
        im, d = new(16, 14); d.rectangle((6, 1, 9, 13), fill=ti(WOOD[3]), outline=INK); d.line((0, 5, 6, 5 + 1), fill=ti(BONE[3])); d.line((9, 6, 15, 5), fill=ti(BONE[3])); d.line((0, 6, 6, 7), fill=ti(BONE[0])); d.line((9, 7, 15, 6), fill=ti(BONE[0])); c.put(im, x * 16, 12 * 16 + 2, layer='mid')
    lad, d = new(14, 22); d.rectangle((1, 0, 3, 21), fill=ti(WOOD[3]), outline=INK); d.rectangle((10, 0, 12, 21), fill=ti(WOOD[3]), outline=INK)
    for y in range(3, 20, 4): d.rectangle((3, y, 10, y + 1), fill=ti(WOOD[4])); d.line((3, y + 2, 10, y + 2), fill=INK)
    c.put(lad, 122, 142, layer='mid')
    br, d = new(14, 9); d.line((1, 7, 8, 2), fill=INK, width=4); d.line((1, 7, 8, 2), fill=ti(RUST[2]), width=2); d.polygon([(7, 1), (10, 0), (13, 4), (10, 5)], fill=ti(BONE[3]), outline=INK); c.put(br, 104, 176, layer='mid')
    a = np.array(searock(False).crop((4, 4, 28, 24))); a[a[..., 2] > 235, 3] = 0
    rock = outline(recolour(Image.fromarray(a), lambda v: mix((144, 84, 84), (255, 224, 176), max(0, min(1, (int(v[0]) + int(v[1]) + int(v[2]) - 270) / 360)))), ti(ROCK[0]))
    for x, y in P('o'): stand(rock, x, y, [(x, y)], sw=20)
    # dais things
    for x in (7, 15): c.glow(x * 16 + 8, 4 * 16, 34, (255, 224, 120), (.2, .4))
    stand(sunlamp(), 7, 5, [(7, 5)], sw=20); stand(sunlamp(), 15, 5, [(15, 5)], sw=20)
    stand(desk(), 17, 4, [(17, 4), (18, 4), (19, 4)]); stand(shelf(), 3, 3, [(3, 3), (4, 3)]); stand(shelf(), 5, 3, [(5, 3), (6, 3)]); stand(crate(16, 8, 12, WOOD), 20, 3, [(20, 3)]); stand(crate(16, 8, 12, WOOD, RUST[2]), 21, 3, [(21, 3)]); stand(crate(16, 8, 12, WOOD), 21, 4, [(21, 4)])
    stand(cactus(0), 1, 4, [(1, 4)], dx=4); stand(cactus(1), 1, 6, [(1, 6)]); stand(cactus(1), 21, 6, [(21, 6)]); stand(tools(), 2, 3, [(2, 3)], sw=16)
    # machines at the ends of the streams
    stand(fan(), 20, 14, [(20, 14)], dx=2); stand(fan(), 2, 16, [(2, 16)], dx=-2); stand(fan(), 20, 9, [(20, 9)], dx=2)
    # camp at the door
    stand(tent(), 2, 24, [(2, 24), (3, 24), (4, 24)]); stand(crate(16, 8, 12, WOOD, RUST[2]), 1, 26, [(1, 26)]); stand(crate(16, 8, 12, WOOD), 2, 26, [(2, 26)]); stand(tools(), 5, 25, [(5, 25)], sw=16)
    stand(cactus(0), 20, 23, [(20, 23)]); stand(cactus(1), 21, 24, [(21, 24)])
    stand(crate(24, 10, 14, WOOD), 17, 25, [(17, 25), (18, 25)]); c.put(ammonite(12), 17 * 16 + 9, 24 * 16 + 1, layer='top') ; stand(cactus(1), 21, 26, [(21, 26)])
    s = statue(ROCK, [(152, 72, 40), (208, 112, 48), (240, 160, 64), (255, 208, 112), (255, 244, 200)])
    for x in (9, 13): stand(s, x, 24, [(x, 24)], sw=20)
    doorway(c, 10, 12, 26, [ti(v) for v in RUST], (255, 240, 184))
    c.put(carving(), 11 * 16 - 8, 12); c.put(awning(48), 7 * 16, 10); c.put(awning(48), 13 * 16, 10)
    c.put(awning(48), 17 * 16 + 8, 10)
