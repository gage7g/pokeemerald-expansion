"""Duskmurk gym: a night garden under old glass. Lanterns that are lit make the brambles shrink back."""
from gymart import *

W, H = 23, 28
PARTS = {'lamp1': 2, 'lamp2': 2, 'lamp3': 2}
MOSS = [(40, 56, 72), (56, 88, 88), (72, 112, 96), (88, 136, 104), (120, 168, 112)]
HEDGE = [(24, 40, 56), (32, 72, 72), (48, 104, 80), (80, 144, 88), (136, 192, 104)]
BOG = [(40, 48, 80), (56, 72, 104), (72, 96, 120), (120, 152, 152)]
PUD = [(64, 88, 112), (88, 120, 128), (112, 152, 144), (168, 208, 184)]
WOOD = [(48, 40, 64), (88, 64, 80), (120, 88, 88), (152, 112, 96), (192, 152, 120)]
PATH = [(112, 96, 96), (144, 128, 104), (176, 160, 120), (200, 184, 136), (224, 208, 160)]
STONE = [(56, 56, 88), (88, 88, 120), (120, 128, 152), (160, 168, 184), (208, 216, 216)]
BRAM = [(56, 24, 72), (96, 40, 104), (144, 64, 136), (192, 96, 160), (240, 168, 200)]
WARM = (255, 200, 104)

PLAN = '''
.......................
.......................
.......................
.wwww##.........##wwww.
.ww###...sssss...###ww.
.w##w#...sssss...#w##w.
.##www#...sss...#www##.
.#..w##...sss...##w..#.
.#...##..#sss#..##...#.
.#....#.##sss##.#....#.
.#....###w333w###....#.
.##.####ww.s.ww####.##.
.w#.#www##.s.##www#.#w.
.w#.##w##..s..##w##.#w.
.##..###...s...###..##.
.#..##.....s.....##..#.
.#.###..#######..###.#.
.#.#w##.#ppppp#.##w#.#.
.#.#ww#..ppppp..#ww#.#.
.#1#www#.ppppp.#www#2#.
.#.##w##.ppppp.##w##.#.
.#..###..##.##..###..#.
.#...#..##...##..#...#.
.##.......bbb.......##.
.w##......bbb......##w.
.www##....bbb....##www.
.wwww##...bbb...##wwww.
.......................'''.strip('\n').split('\n')


def lantern(lit, tall=True):
    """garden lantern on a post, 16 x 32"""
    im, d = new(16, 32); w = WOOD
    d.rectangle((6, 16, 9, 30), fill=ti(w[2]), outline=INK); d.line((7, 17, 7, 29), fill=ti(w[4])); d.rectangle((3, 28, 12, 31), fill=ti(STONE[2]), outline=INK); d.line((4, 29, 11, 29), fill=ti(STONE[4]))
    d.polygon([(7, 0), (8, 0), (15, 5), (0, 5)], fill=ti(BRAM[1]), outline=INK); d.line((3, 4, 12, 4), fill=ti(BRAM[2])); d.line((6, 2, 9, 2), fill=ti(BRAM[3]))
    d.rectangle((2, 6, 13, 15), fill=WARM if lit else (72, 88, 128), outline=INK); d.rectangle((1, 15, 14, 17), fill=ti(BRAM[1]), outline=INK)
    if lit: d.rectangle((4, 8, 11, 14), fill=(255, 232, 152)); d.ellipse((6, 8, 9, 14), fill=(255, 255, 240)); d.point((7, 7), fill=(255, 255, 240))
    else: d.line((4, 8, 4, 11), fill=(136, 160, 192)); d.line((5, 7, 7, 7), fill=(136, 160, 192)); d.line((7, 12, 7, 14), fill=(40, 40, 64)); d.line((8, 12, 8, 14), fill=(40, 40, 64))
    d.line((7, 6, 7, 15), fill=ti(w[1])) if False else None
    return im


def hanging(lit=True):
    """paper lantern on a hook, 14 x 22, for the wall"""
    im, d = new(14, 22); d.line((6, 0, 6, 4), fill=INK); d.line((7, 0, 7, 4), fill=INK); d.ellipse((1, 4, 12, 18), fill=(248, 160, 80), outline=INK); d.ellipse((3, 6, 10, 16), fill=(255, 208, 120)); d.ellipse((5, 8, 8, 14), fill=(255, 248, 208))
    d.rectangle((4, 3, 9, 5), fill=ti(WOOD[1]), outline=INK); d.rectangle((4, 17, 9, 19), fill=ti(WOOD[1]), outline=INK); d.point((6, 21), fill=(232, 88, 88)); d.point((7, 20), fill=(232, 88, 88)); d.point((7, 21), fill=(232, 88, 88)); d.point((6, 20), fill=(232, 88, 88))
    for y in (8, 14): d.line((3, y, 10, y), fill=(232, 136, 72))
    return im


def bramble(seed=0):
    """thorny tangle, 16 x 24"""
    im, d = new(18, 26); r = random.Random(seed)
    for k in range(6):
        x0, x1 = r.randrange(1, 17), r.randrange(1, 17); y0 = 24 - r.randrange(4); top = r.randrange(2, 9); pts = []
        for i in range(17):
            t = i / 16; pts.append((x0 + (x1 - x0) * t + 2.5 * math.sin(t * 6 + k), y0 - (y0 - top) * math.sin(t * math.pi) ** .8))
        d.line(pts, fill=INK, width=4)
        d.line(pts, fill=ti(BRAM[1 + k % 2]), width=2); d.line([(x - .6, y - .8) for x, y in pts[2:9]], fill=ti(BRAM[3]))
        for i in range(2, 16, 4): x, y = pts[i]; d.line((x, y, x + (2 if i % 8 else -2), y - 3), fill=ti(BRAM[4]))
    for x, y in ((4, 9), (12, 14), (8, 20)): d.ellipse((x, y, x + 3, y + 3), fill=(232, 72, 104)); d.point((x + 1, y + 1), fill=(255, 200, 208))
    a = np.array(im); a[25] = 0; return outline(Image.fromarray(a))


def cattail(k=0):
    im, d = new(18, 26); G = HEDGE
    for i, (x, lean, h) in enumerate(((4, -2, 14), (7, 0, 22), (10, 1, 18), (13, 3, 15), (8, -4, 12))):
        d.line((x, 25, x + lean, 25 - h), fill=ti(G[3 if i % 2 else 4]), width=1); d.line((x + 1, 25, x + lean + 1, 25 - h), fill=ti(G[2]))
    for x, y in ((6, 2), (11, 7)): d.rounded_rectangle((x, y, x + 3, y + 7), 1, fill=(144, 88, 72)); d.line((x + 1, y + 1, x + 1, y + 5), fill=(200, 144, 104))
    im = outline(im, ti(G[0])); return flip(im) if k else im


def lily(fl=False):
    im, d = new(16, 11); d.ellipse((0, 0, 15, 10), fill=(72, 136, 96), outline=ti(HEDGE[0])); d.ellipse((2, 1, 12, 7), fill=(104, 176, 104)); d.polygon([(8, 5), (15, 2), (15, 6)], fill=ti(BOG[1])); d.line((3, 5, 8, 5), fill=(72, 136, 96)); d.line((8, 5, 6, 1), fill=(72, 136, 96))
    if fl:
        for x, y in ((3, 1), (7, 0), (10, 2), (5, 3), (8, 3)): d.ellipse((x, y, x + 3, y + 4), fill=(240, 168, 208))
        d.ellipse((6, 2, 9, 5), fill=(255, 224, 144)); d.point((4, 2), fill=(255, 232, 240)); d.point((8, 1), fill=(255, 232, 240))
    return im


def shroom(col=(120, 224, 216), big=True):
    """glowing mushrooms"""
    im, d = new(16, 16); r = ramp(col, 5, .5, .7)
    def one(x, y, w, h):
        d.rectangle((x - 1, y, x + 1, y + h), fill=(224, 232, 232)); d.point((x + 1, y + h - 1), fill=(160, 168, 200)); d.pieslice((x - w, y - w, x + w, y + w), 180, 360, fill=ti(r[2])); d.arc((x - w + 1, y - w + 1, x + w - 1, y + w), 190, 280, fill=ti(r[4])); d.line((x - w, y, x + w, y), fill=ti(r[1]))
    one(10, 8, 5, 6)
    if big: one(4, 11, 3, 3)
    return outline(im)


def flowers(c1=(184, 136, 232), c2=(240, 200, 255)):
    im, d = new(16, 14)
    for x, y in ((3, 8), (8, 4), (12, 8), (7, 10)):
        d.line((x, y + 2, x, 13), fill=ti(HEDGE[2])); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=ti(c1)); d.point((x, y), fill=(255, 240, 160)); d.point((x - 1, y - 1), fill=ti(c2)); d.point((x + 1, y - 1), fill=ti(c2))
    return outline(im, ti(HEDGE[0]))


def arch(w=28, h=30):
    """tall arched window with the dusk behind it"""
    im, d = new(w, h); d.rounded_rectangle((0, 0, w - 1, h + 9), 13, fill=ti(WOOD[3]), outline=INK); d.rounded_rectangle((3, 3, w - 4, h + 6), 10, fill=(80, 72, 144), outline=INK)
    a = np.array(im); inn = (a[..., :3] == (80, 72, 144)).all(-1); y = np.arange(h)[:, None].repeat(w, 1)
    a[inn & (y > 10)] = (112, 88, 168, 255); a[inn & (y > 17)] = (160, 112, 184, 255); a[inn & (y > 23)] = (216, 144, 184, 255); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.ellipse((w - 13, 6, w - 7, 12), fill=(255, 248, 208)); d.point((7, 9), fill=(255, 255, 255)); d.point((10, 14), fill=(232, 224, 255))
    d.line((w // 2 - 1, 3, w // 2 - 1, h), fill=ti(WOOD[3])); d.line((w // 2, 3, w // 2, h), fill=INK); d.line((3, 15, w - 4, 15), fill=ti(WOOD[3])); d.line((3, 16, w - 4, 16), fill=INK); d.line((0, h - 1, w - 1, h - 1), fill=INK); d.line((1, h - 2, w - 2, h - 2), fill=ti(WOOD[4]))
    return im


def face(c, wall, V):
    a = planks(c, [WOOD[0], WOOD[0], WOOD[1], WOOD[1], WOOD[2]], w=8, L=48, nails=False)
    r = lambda lo, hi, col: a.__setitem__((V >= lo) & (V <= hi), col)
    r(0, 7, STONE[2]); a[(V < 7) & ((c.X + (V // 4) * 8) % 16 == 0) & (V >= 0)] = STONE[0]; r(3, 3, STONE[1]); r(7, 7, STONE[3]); r(0, 0, STONE[0]); r(8, 8, INK); r(9, 9, WOOD[0])
    r(35, 35, WOOD[0]); r(36, 39, WOOD[3]); r(36, 36, WOOD[1]); r(39, 39, WOOD[4])
    return a


def ivy(c, x0, x1, y, seed, lo=6, hi=18):
    """leaves hanging down over the wall"""
    r = random.Random(seed); m = np.zeros(c.X.shape, bool)
    for x in range(x0, x1, 5):
        L = r.randrange(lo, hi)
        for k in range(0, L, 3): m |= (np.abs(c.X - x - r.randrange(-2, 3)) + np.abs(c.Y - y - k)) < 4
    c.paint(outset(m, 1) & ~m, HEDGE[0], 'mid'); c.paint(m, leaves(c, HEDGE, 6, 4), 'mid')


def draw(c, st):
    P = lambda ch: c.cells(PLAN, ch)
    room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}; hedge, bog, pud, sand, board = P('#'), P('w'), P('p'), P('s') | {(x, 10) for x in (10, 11, 12)}, P('b')
    shell(c, room, face, STONE); c.solid[:] = 1; F = c.mask(room)
    c.walk(room - hedge - bog)
    edge = lambda m: m & (down(~F, 6) | moved(~F, 3, 0)) & F
    c.paint(F, speck(c, MOSS[2], [MOSS[3], MOSS[1], MOSS[3], MOSS[4]], seed=3, n=16)); 
    lp = soft(c, room - hedge - bog - pud, .1, cut=.7) & F; c.paint(lp & ((speck(c, (0, 0, 0), [(1, 1, 1)], seed=8, n=26, sizes=((3, 1), (2, 1), (1, 2)))[..., 0]) > 0), MOSS[3])
    # bog and puddles
    b = soft(c, bog, .06, grow=True, cut=.72) & F; c.paint(outset(b, 2) & F & ~b, MOSS[1]); c.paint(b, water(c, BOG, seed=6)); c.paint(b & ~down(b, 4) & F, BOG[0]); c.paint(outset(b, 1) & ~b & F, MOSS[0])
    p = soft(c, pud, .08, grow=True, cut=.5) & F; c.paint(outset(p, 1) & ~p, MOSS[1]); c.paint(p, water(c, PUD, seed=1)); c.paint(p & ~down(p, 2), PUD[0])
    for x, y in pud: c.beh[y, x] = 0x16
    # sand path
    s = soft(c, sand, .08, grow=True, cut=.42) & F & ~c.mask(hedge)
    c.paint(outset(s, 1) & ~s & F, MOSS[1]); c.paint(s, speck(c, PATH[2], [PATH[3], PATH[1], PATH[3]], seed=4, n=14)); c.paint(s & ~inset(s, 1), PATH[1]); c.paint(s & inset(s, 1) & ~inset(s, 2), PATH[3])
    # boardwalk at the door
    B = rounded(c.mask(board), 1); c.shade(moved(outset(B, 1), 1, 2) & ~B & F); c.paint(B, planks(c, WOOD, w=8, vertical=False)); e = B & ~inset(B, 1); c.paint(e, WOOD[0]); c.paint(B & ~inset(B, 2) & ~e, WOOD[4])
    c.shade(edge(F))
    # hedges
    h = rounded(c.mask(hedge), 4); body = down(h, 0); c.shade(moved(h, 2, 4) & ~h & F)
    lit = leaves(c, HEDGE, 8, 8); c.paint(h, lit); low = h & ~moved(h, 0, -7); c.paint(low, leaves(c, [HEDGE[0], HEDGE[0], HEDGE[1], HEDGE[1], HEDGE[2]], 8, 8)); c.paint(h & ~moved(h, 0, -1), HEDGE[0]); c.paint(h & ~inset(h, 1), HEDGE[0])
    hi = h & ~low & ~down(h, 5) & inset(h, 1); c.paint(hi & (c.Y % 8 < 4), leaves(c, [HEDGE[2], HEDGE[2], HEDGE[3], HEDGE[4], HEDGE[4]], 8, 8))
    r = random.Random(5)
    for x, y in sorted(hedge):
        if r.random() < .3 and (x, y + 1) in hedge | bog | room:
            q = (c.X - x * 16 - r.choice((4, 11))) ** 2 + (c.Y - y * 16 - 4) ** 2; col = r.choice((BRAM[3], (184, 136, 232), (248, 216, 136)))
            c.paint((q < 6) & h, col); c.paint((q < 1) & h, (255, 248, 216))
    # brambles, shut while their lantern is dark
    for part, cells in (('lamp1', P('1')), ('lamp2', P('2')), ('lamp3', P('3'))):
        for x, y in sorted(cells):
            if not st[part]: c.shade((np.hypot((c.X - x * 16 - 8) / 10, (c.Y - y * 16 - 14) / 4) < 1) & F); c.put(bramble(x), x * 16 - 1, y * 16 - 10, [(x, y)])
    stand = lambda *a, **k: K_stand(c, F, *a, **k)
    # light
    LIT = {(11, 17): st['lamp1'], (4, 8): st['lamp2'], (18, 8): st['lamp3']}
    for x, y in ((9, 23), (13, 23), (8, 5), (14, 5)): c.glow(x * 16 + 8, y * 16 + 6, 34, WARM, (.14, .3)); 
    for (x, y), on in LIT.items():
        if on: c.glow(x * 16 + 8, y * 16 + 4, 26, WARM, (.16, .32))
    for x, y in ((9, 23), (13, 23), (8, 5), (14, 5)): stand(lantern(True), x, y, [(x, y)], sw=16)
    for (x, y), on in LIT.items(): stand(lantern(on), x, y, [(x, y)], sw=16)
    # plants
    for x, y, k in ((2, 4, 0), (20, 4, 1), (4, 6, 0), (19, 6, 1), (5, 12, 0), (17, 12, 1), (4, 18, 1), (18, 18, 0), (5, 19, 0), (17, 19, 1), (1, 25, 0), (21, 25, 1), (8, 10, 0), (14, 10, 1), (3, 25, 1), (19, 25, 0)): stand(cattail(k), x, y, [], sw=0, dy=-3)
    for x, y, f in ((1, 3, 1), (4, 3, 0), (18, 3, 1), (21, 3, 0), (1, 5, 0), (21, 5, 1), (5, 6, 1), (18, 6, 0), (6, 12, 1), (16, 12, 0), (9, 11, 0), (13, 11, 1), (5, 18, 0), (17, 18, 1), (2, 26, 1), (4, 26, 0), (18, 26, 0), (20, 26, 1), (1, 13, 1), (21, 12, 0), (6, 19, 1), (16, 19, 0)): c.put(lily(f), x * 16, y * 16 + 3)
    for x, y, f in ((9, 17, 1), (13, 17, 0), (13, 20, 1)): c.put(lily(f), x * 16, y * 16 + 3); c.block([(x, y)])
    for x, y, k in ((7, 7, 0), (15, 6, 1), (2, 13, 1), (3, 10, 0), (19, 10, 1), (2, 22, 0), (20, 22, 1), (9, 13, 2), (9, 15, 1), (7, 5, 1), (6, 23, 2), (16, 23, 0), (8, 15, 0), (13, 13, 2), (7, 18, 1), (3, 12, 2), (19, 13, 0), (8, 21, 1), (20, 9, 2), (5, 9, 1), (17, 24, 1), (6, 25, 0)):
        if k == 2: c.put(flowers(), x * 16, y * 16 + 1); continue
        im, d = new(14, 8)
        for a, h in ((2, 5), (5, 7), (8, 6), (11, 4)): d.line((a, 7, a - 1, 7 - h), fill=ti(HEDGE[3])); d.line((a + 1, 7, a + 1, 8 - h), fill=ti(HEDGE[1]))
        c.put(im, x * 16 + 1 + 2 * k, y * 16 + 6)
    st_ = statue(STONE, [(56, 24, 88), (104, 56, 144), (152, 96, 200), (200, 152, 240), (248, 224, 255)])
    for x in (8, 14): stand(st_, x, 25, [(x, 25)], sw=20)
    for x, y, col in ((7, 26, (120, 224, 216)), (15, 26, (120, 224, 216)), (2, 7, (248, 152, 200)), (20, 7, (120, 224, 216)), (8, 9, (120, 224, 216)), (14, 9, (248, 152, 200))): 
        if c.solid[y, x] == 0: c.glow(x * 16 + 8, y * 16 + 8, 16, col, (.16, .3)); stand(shroom(col), x, y, [(x, y)], sw=14)
    doorway(c, 10, 12, 26, [(40, 24, 64), (80, 48, 104), (128, 80, 152), (176, 128, 192), (232, 200, 240)], WARM)
    # wall
    for x in (2, 7, 13, 18): c.put(arch(), x * 16 + 2, 11)
    for x in (5, 10, 11, 16): c.put(hanging(), x * 16 + (9 if x in (5, 10) else -6 if x == 11 else 1), 15) if x != 11 else None
    ivy(c, 18, 32, 14, 1); ivy(c, 64, 82, 14, 2); ivy(c, 142, 160, 14, 3); ivy(c, 186, 208, 14, 4); ivy(c, 240, 250, 14, 5, 5, 10); ivy(c, 280, 290, 14, 6); ivy(c, 320, 350, 14, 7)
