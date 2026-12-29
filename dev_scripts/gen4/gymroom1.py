"""Tidemark gym: a boathouse over a tide pool. Two rafts on cranks join the sand banks."""
from gymart import *

W, H = 23, 28
PARTS = {"raft1": 2, "raft2": 2}
SAND = [(168, 128, 104), (208, 168, 120), (232, 200, 144), (248, 224, 168), (255, 240, 200)]
WOOD = [(88, 56, 64), (144, 96, 80), (184, 128, 96), (216, 160, 112), (240, 192, 144)]
AQUA = [(24, 72, 128), (48, 128, 176), (88, 184, 208), (152, 224, 232), (224, 248, 248)]
SEA = [(24, 88, 200), (40, 112, 224), (80, 152, 240), (152, 208, 248)]
SHOAL = [(64, 152, 232), (96, 184, 240), (136, 208, 248), (208, 240, 248)]
WHITE = [(96, 104, 144), (152, 168, 200), (200, 216, 232), (232, 240, 248), (255, 255, 255)]
RED = [(120, 32, 56), (184, 48, 56), (224, 80, 72), (248, 136, 112), (255, 200, 176)]


def palm(seed=0):
    """small beach palm, 48 x 56"""
    im, d = new(48, 56); r = random.Random(seed)
    T = ramp((176, 120, 80)); G = [(24, 80, 72), (40, 120, 72), (80, 168, 72), (136, 208, 80), (200, 240, 128)]
    pts = [(24 + 3 * math.sin((53 - y) / 30), y) for y in range(18, 53)]
    for x, y in pts:
        w = 3 if y < 44 else 4
        d.line((x - w, y, x + w - 1, y), fill=INK); d.line((x - w + 1, y, x + w - 2, y), fill=ti(T[2] if y % 4 else T[0])); d.point((x - w + 1, y), fill=ti(T[4])); d.point((x + w - 2, y), fill=ti(T[1]))
    d.ellipse((19, 48, 30, 54), fill=ti(T[1]), outline=INK)
    def frond(ang, L, droop):
        prev = None
        for i in range(L + 1):
            t = i / L; x = 25 + math.cos(ang) * L * t; y = 17 + math.sin(ang) * L * t * .75 + droop * t * t * 10
            wd = 3.6 * math.sin(math.pi * min(1, t * .85 + .12)) + .6
            for s in range(-int(wd + 1), int(wd + 2)):
                if abs(s) <= wd:
                    q = 0 if abs(s) > wd - 1 else 4 if s < 0 and t > .15 else 3 if s == 0 else 2 if s < 2 else 1
                    if (i + abs(s)) % 4 == 3 and s > 0: q = min(q, 1)
                    d.point((x - math.sin(ang) * s, y + abs(math.cos(ang)) * s + .3), fill=G[q]); d.point((x - math.sin(ang) * s + 1, y + abs(math.cos(ang)) * s + .3), fill=G[q])
    for a, L, k in ((-2.5, 19, .7), (-.65, 19, .7), (-1.9, 17, .2), (-1.2, 17, .2), (3.3, 20, .9), (-.15, 20, .9), (2.6, 17, .8), (.55, 17, .8), (1.6, 11, .5)): frond(a, L, k)
    d.ellipse((21, 16, 25, 20), fill=ti(T[1]), outline=INK); d.ellipse((26, 17, 30, 21), fill=ti(T[2]), outline=INK)
    return outline(im)


def porthole(d=28):
    im, dr = new(d, d); dr.ellipse((0, 0, d - 1, d - 1), fill=ti(WOOD[3]), outline=INK); dr.ellipse((1, 1, d - 2, d - 2), outline=(255, 232, 184)); dr.ellipse((3, 3, d - 4, d - 4), fill=(160, 224, 248), outline=INK)
    dr.chord((4, 4, d - 5, d - 5), 20, 160, fill=(64, 144, 232)); dr.line((7, d * .62, d - 9, d * .62), fill=(208, 240, 248))
    dr.polygon([(8, 8), (11, 6), (8, 14), (6, 14)], fill=(240, 252, 255)); dr.line((13, 6, 9, 15), fill=(240, 252, 255))
    for x, y in ((d // 2, 1), (d // 2, d - 3), (1, d // 2), (d - 3, d // 2)): dr.point((x, y), fill=ti(WOOD[1])); dr.point((x + 1, y + 1), fill=ti(WOOD[1]))
    return im


def lifering():
    im, d = new(16, 16); d.ellipse((0, 0, 15, 15), fill=(248, 248, 248), outline=INK)
    for a in (20, 110, 200, 290): d.pieslice((1, 1, 14, 14), a, a + 45, fill=(232, 88, 72))
    d.arc((1, 1, 14, 14), 180, 280, fill=(255, 232, 224)); d.ellipse((4, 4, 11, 11), fill=(0, 0, 0, 0), outline=INK)
    a = np.array(im); a[5:11, 5:11] = 0; return Image.fromarray(a)


def net(w=40, h=24):
    """fishing net with cork floats, slung on the wall"""
    im, d = new(w, h)
    sag = lambda x: 3 + 9 * math.sin(math.pi * x / (w - 1))
    for x in range(w):
        for y in range(h):
            low = h - 7 + 5 * math.sin(math.pi * x / (w - 1))
            if sag(x) * .5 <= y <= low and ((x + y) % 5 == 0 or (x - y) % 5 == 0): d.point((x, y), fill=(232, 216, 176))
        d.point((x, sag(x) * .5), fill=(144, 104, 88)); d.point((x, sag(x) * .5 + 1), fill=INK)
    for x in range(3, w, 8):
        y = sag(x) * .5; d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(240, 160, 72) if x % 16 == 3 else (240, 248, 248), outline=INK)
    return im


def crank():
    """ship's wheel on a post, 16 x 32"""
    im, d = new(18, 32)
    d.rectangle((6, 14, 11, 30), fill=ti(WOOD[2]), outline=INK); d.line((7, 15, 7, 29), fill=ti(WOOD[4])); d.rectangle((3, 27, 14, 31), fill=ti(WOOD[1]), outline=INK); d.line((4, 28, 13, 28), fill=ti(WOOD[3]))
    for k in range(8):
        a = k * math.pi / 4 + .39; d.line((8.5 + 3 * math.cos(a), 8.5 + 3 * math.sin(a), 8.5 + 9 * math.cos(a), 8.5 + 9 * math.sin(a)), fill=INK, width=3)
    d.ellipse((1, 1, 16, 16), outline=INK, width=4); d.ellipse((2, 2, 15, 15), outline=ti(WOOD[3]), width=2); d.arc((2, 2, 15, 15), 170, 290, fill=ti(WOOD[4]))
    for k in range(8):
        a = k * math.pi / 4 + .39; d.line((8.5, 8.5, 8.5 + 7.6 * math.cos(a), 8.5 + 7.6 * math.sin(a)), fill=ti(WOOD[2])); d.point((8.5 + 8 * math.cos(a), 8.5 + 8 * math.sin(a)), fill=(255, 224, 120))
    d.ellipse((6, 6, 11, 11), fill=(240, 200, 88), outline=INK); d.point((8, 8), fill=(255, 248, 200))
    return im


def barrel(r=WOOD, hoop=(120, 128, 160)):
    im, d = new(16, 22); d.rounded_rectangle((1, 3, 14, 21), 4, fill=ti(r[2]), outline=INK); d.ellipse((1, 0, 14, 7), fill=ti(r[3]), outline=INK); d.ellipse((4, 2, 11, 5), fill=ti(r[2]))
    d.line((3, 8, 3, 18), fill=ti(r[4])); d.line((4, 8, 4, 19), fill=ti(r[3])); d.line((12, 8, 12, 19), fill=ti(r[1]))
    for x in (7, 10): d.line((x, 8, x, 20), fill=ti(r[1]))
    for y in (10, 17): d.line((2, y, 13, y), fill=ti(hoop)); d.line((2, y + 1, 13, y + 1), fill=INK)
    return im


def rowboat():
    im, d = new(48, 30); d.ellipse((0, 6, 47, 29), fill=ti(WOOD[1]), outline=INK); d.ellipse((0, 1, 47, 25), fill=ti(WHITE[3]), outline=INK); d.arc((1, 2, 46, 24), 180, 360, fill=(255, 255, 255))
    d.ellipse((3, 4, 44, 23), fill=ti(RED[2]), outline=INK); d.ellipse((5, 6, 42, 22), fill=ti(WOOD[2]), outline=ti(WOOD[0]))
    for y in (10, 14, 18): d.line((8 + abs(y - 14), y, 39 - abs(y - 14), y), fill=ti(WOOD[1]))
    for x in (14, 28): d.rectangle((x, 6, x + 5, 21), fill=ti(WOOD[3]), outline=ti(WOOD[0])); d.line((x + 1, 7, x + 1, 20), fill=ti(WOOD[4]))
    d.line((6, 18, 38, 8), fill=INK, width=3); d.line((6, 18, 38, 8), fill=ti(WOOD[4])); d.polygon([(36, 6), (43, 4), (44, 7), (38, 11)], fill=ti(WOOD[3]), outline=INK)
    return im


def umbrella():
    im, d = new(40, 40)
    d.pieslice((0, 0, 39, 38), 180, 360, fill=(248, 248, 248), outline=INK)
    for k in (0, 2, 4): d.pieslice((1, 1, 38, 37), 180 + k * 36, 216 + k * 36, fill=ti(RED[2]))
    d.arc((2, 2, 37, 36), 200, 260, fill=(255, 224, 208)); a = np.array(im)
    for x in range(40):                                                       # scalloped hem
        y = 16 + int(3 * abs(math.sin(math.pi * x / 8)))
        a[y + 1:, x] = 0
        if a[y, x, 3]: a[y, x] = INK + (255,)
    im = Image.fromarray(a); o, d = new(40, 40); d.rectangle((18, 12, 21, 39), fill=(232, 232, 248), outline=INK); o.alpha_composite(im)
    ImageDraw.Draw(o).ellipse((17, 0, 22, 3), fill=(255, 224, 120), outline=INK)
    return o


def surfboard(a, b):
    """stands in the sand, 16 x 40"""
    im, d = new(16, 40); d.ellipse((1, 0, 14, 48), fill=ti(a), outline=INK); d.arc((2, 1, 13, 47), 150, 270, fill=ti(mix(a, (255, 255, 255), .6)))
    d.line((7, 2, 7, 37), fill=ti(b)); d.line((8, 2, 8, 37), fill=ti(b)); d.rectangle((2, 14, 13, 17), fill=ti(b)); d.rectangle((2, 20, 13, 21), fill=ti(b)); d.line((1, 38, 14, 38), fill=ti(SAND[1])); d.line((0, 39, 15, 39), fill=ti(SAND[2]))
    return im


def castle():
    im, d = new(30, 26); s = SAND
    for x, y, w, h in ((1, 8, 8, 16), (21, 8, 8, 16), (9, 12, 12, 12), (11, 2, 8, 12)):
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=ti(s[2]), outline=ti(s[0])); d.line((x + 1, y + 1, x + 1, y + h - 2), fill=ti(s[4])); d.line((x + w - 2, y + 2, x + w - 2, y + h - 2), fill=ti(s[1]))
        for k in range(0, w, 3): d.point((x + k, y - 1), fill=ti(s[0])); d.point((x + min(w - 1, k + 1), y - 1), fill=ti(s[0]))
    d.rectangle((13, 17, 16, 23), fill=ti(s[0])); d.line((14, 0, 14, 2), fill=INK); d.polygon([(15, 0), (19, 1), (15, 2)], fill=ti(RED[2]))
    return im


def tiny(kind):
    """beach finds, up to 11 x 11"""
    im, d = new(12, 11)
    if kind == 'star':
        for k in range(5):
            a = -math.pi / 2 + k * PI2 / 5; d.line((5.5, 5.5, 5.5 + 5 * math.cos(a), 5.5 + 5 * math.sin(a)), fill=(240, 128, 80), width=3)
        d.ellipse((4, 4, 7, 7), fill=(255, 184, 120)); d.point((3, 4), fill=(255, 224, 176))
    if kind == 'shell':
        d.pieslice((1, 1, 10, 11), 180, 360, fill=(248, 200, 208)); d.polygon([(1, 6), (10, 6), (7, 9), (4, 9)], fill=(248, 200, 208))
        for x in (3, 6, 8): d.line((x, 2, 5.5, 8), fill=(216, 136, 160))
        d.point((3, 3), fill=(255, 255, 255))
    if kind == 'conch':
        d.polygon([(1, 8), (4, 2), (9, 4), (10, 7), (5, 9)], fill=(248, 232, 200)); d.line((4, 3, 6, 8), fill=(208, 152, 120)); d.line((7, 4, 8, 8), fill=(208, 152, 120)); d.point((3, 5), fill=(255, 255, 255))
    if kind == 'pebble': d.ellipse((1, 4, 6, 8), fill=(168, 176, 200)); d.ellipse((6, 6, 10, 9), fill=(136, 144, 176)); d.line((2, 5, 4, 5), fill=(216, 224, 240))
    return outline(im, (120, 80, 88))


def buoy():
    im, d = new(14, 18); d.ellipse((0, 6, 13, 17), fill=ti(RED[2]), outline=INK); d.chord((1, 7, 12, 16), 20, 160, fill=(248, 248, 248)); d.arc((1, 7, 12, 16), 180, 260, fill=ti(RED[4])); d.rectangle((5, 1, 8, 7), fill=(248, 248, 248), outline=INK); d.point((6, 0), fill=(255, 232, 120))
    return im


def coral(col):
    im, d = new(18, 16); r = ramp(col)
    for x0, y0, x1, y1, w in ((9, 15, 9, 6, 4), (9, 11, 3, 5, 3), (9, 9, 14, 3, 3), (4, 7, 4, 2, 3), (13, 6, 16, 6, 3), (9, 6, 8, 1, 3)): d.line((x0, y0, x1, y1), fill=ti(r[2]), width=w)
    for x, y in ((3, 2), (8, 1), (14, 3), (2, 5)): d.point((x, y), fill=ti(r[4]))
    d.line((8, 6, 8, 14), fill=ti(r[3])); d.line((10, 8, 10, 14), fill=ti(r[1]))
    return outline(im, ti(r[0]))


PLAN = '''
.......................
.......................
.......................
......sssssssssss......
.....sssssssssssss.....
....ssssssssssssssss...
....sssssssssssssss....
.....ssssssssssss......
.......sssssssss.......
..........ddd..........
..........ddd..........
..........ddd..........
..sss.....ddd....ssss..
.ssssss...ddd...sssss..
.ssssss...ddd...ssssss.
.sssssss..ddd...ssssss.
.ssssss.........sssss..
.ssssss........ssssss..
..sssss.........sssss..
.......................
.......................
.......................
....sssssssssssssss....
...sssssssssssssssss...
...sssssssssssssssss...
....sssssssssssssss....
.....sssssssssssss.....
.......................'''.strip('\n').split('\n')


def face(c, wall, V):
    a = planks(c, [AQUA[1], AQUA[2], AQUA[2], AQUA[3], AQUA[4]], w=8, L=96, nails=False)
    r = lambda lo, hi, col: a.__setitem__((V >= lo) & (V <= hi), col)
    r(0, 9, WHITE[3]); a[(V < 9) & (c.X % 16 == 0)] = WHITE[1]; a[(V < 9) & (c.X % 16 == 1)] = WHITE[4]; r(0, 0, WHITE[0]); r(1, 1, WHITE[1]); r(9, 9, WHITE[4]); r(10, 10, AQUA[0]); r(11, 11, AQUA[1])
    r(35, 35, AQUA[0]); r(36, 39, WHITE[3]); r(36, 36, WHITE[1]); r(39, 39, WHITE[4])
    return a


def draw(c, st):
    land = c.cells(PLAN, 's'); dock = c.cells(PLAN, 'd'); room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}
    shell(c, room, face, WHITE)
    c.solid[:] = 1
    F = c.mask(room)
    # water, brighter over the shallows
    c.paint(F, water(c, SEA, seed=4))
    sh = soft(c, land, .05, grow=True, cut=.14) & F; near = outset(sh, 9) & F
    c.paint(near, water(c, [SEA[1], SEA[2], SHOAL[0], SEA[3]], seed=4)); c.paint(outset(sh, 3) & F, water(c, SHOAL, seed=4))
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)), (.78, .8, .92))
    # sand banks
    s = soft(c, land, .07, grow=True, cut=.42) & F
    c.paint(outset(s, 3) & F & ~s, SHOAL[3]); c.paint(outset(s, 1) & F & ~s, (255, 255, 255))
    c.paint(s, SAND[1]); dry = inset(s, 3); c.paint(dry, speck(c, SAND[3], [SAND[2], SAND[4], SAND[2]], seed=5, n=14)); c.paint(inset(s, 1) & ~inset(s, 2), SAND[2]); rp = speck(c, SAND[3], [SAND[2]], seed=9, n=5, sizes=((6, 1), (4, 1))); inn = inset(s, 14); m = inn & (rp != np.array(SAND[3])).any(2); c.paint(m, rp)
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)) & s, (.8, .78, .86))
    c.walk(land)
    # tide pools in the sand
    for cells, dy in ((((2, 14), (3, 14), (2, 15), (3, 15)), 0), (((19, 16), (20, 16), (19, 15), (20, 15)), 0), (((4, 24), (5, 24), (4, 25), (5, 25)), 0), (((15, 5), (16, 5), (15, 6), (16, 6)), 0)):
        x0, y0 = min(cells)[0] * 16, min(y for _, y in cells) * 16; dx, dyy = (c.X - x0 - 15.5) / 15, (c.Y - y0 - 16) / 13
        q = np.hypot(dx, dyy) + .04 * np.sin(np.arctan2(dyy, dx) * 3 + 1)
        c.paint(q < 1, SAND[0]); c.paint(q < .93, SAND[1]); p = q < .82; c.paint(p, water(c, SHOAL, seed=2)); c.paint(p & ~down(p, 3), SHOAL[0]); c.paint((q < .9) & (q >= .82) & (c.Y > y0 + 18), SAND[4]); c.block(cells)
        c.put(coral((232, 104, 136) if x0 % 64 else (240, 152, 72)), x0 + 5, y0 + 6); c.put(tiny('star'), x0 + 18, y0 + 13)
    # docks
    def deck(cells, posts, vert=True, seed=0, hh=7):
        D = rounded(c.mask(cells), 2); f = down(D, hh) & ~D
        for q in range(1, hh): f |= down(D, q) & ~D
        c.shade(outset(down(D, hh + 3), 1) & ~D & ~f & F, (.74, .78, .9))
        c.paint(f, WOOD[1]); c.paint(f & (c.X % 8 == 0), WOOD[0]); c.paint(f & ~down(D | f, 1), WOOD[0]); c.paint(f & down(D, 1), INK); c.paint(f & ~moved(f, 0, -1), INK)
        c.paint(D, planks(c, WOOD, w=8, L=48, vertical=vert, seed=seed)); ed = D & ~inset(D, 1); c.paint(ed, WOOD[0]); c.paint(D & ~inset(D, 2) & ~ed, WOOD[4])
        for x, y in posts:
            im, d = new(8, 13); d.rounded_rectangle((0, 0, 7, 12), 2, fill=ti(WOOD[1]), outline=INK); d.ellipse((0, 0, 7, 5), fill=ti(WOOD[3]), outline=INK); d.line((2, 6, 2, 10), fill=ti(WOOD[3])); d.line((1, 8, 6, 8), fill=(248, 232, 192)); c.put(im, x, y, layer='mid')
    deck(dock, ((156, 236), (212, 236), (156, 152), (212, 170)), vert=False)
    c.walk(dock)
    # rafts
    def raft(cells, vert):
        xs, ys = [x for x, _ in cells], [y for _, y in cells]; M = c.mask(cells); D = rounded(inset(M | moved(M, 0, 0), 0), 3)
        f = np.zeros_like(D)
        for q in range(1, 8): f |= down(D, q) & ~D
        c.shade(outset(down(D, 10), 1) & ~D & ~f & F, (.74, .78, .9)); c.paint(f, AQUA[1]); c.paint(f & ((c.X % 16) < 2), INK); c.paint(f & ((c.X % 16) == 4), AQUA[3]); c.paint(f & ~moved(f, 0, -1), INK); c.paint(f & down(D, 1), INK)
        r = [(96, 72, 72), (176, 128, 88), (216, 168, 104), (240, 200, 128), (255, 228, 168)]
        c.paint(D, planks(c, r, w=8, L=48, vertical=not vert, nails=False)); e = D & ~inset(D, 1); c.paint(e, INK); c.paint(D & ~inset(D, 2) & ~e, r[4])
        for k in ((0, 1) if vert else (0, 1)):                       # ropes that hold the boards together
            b = (np.abs(c.X - (min(xs) * 16 + 5 if k == 0 else max(xs) * 16 + 10)) <= 1) if vert else (np.abs(c.Y - (min(ys) * 16 + 3 if k == 0 else max(ys) * 16 + 12)) <= 1)
            c.paint(D & b & ~e, (248, 240, 216)); c.paint(D & b & ~e & (((c.Y if vert else c.X) % 4) == 0), (184, 144, 120))
        c.walk(cells)
    raft([(x, y) for x in ((5, 6) if st['raft1'] == 0 else (16, 17)) for y in (19, 20, 21)], True)
    raft([(x, 17) for x in (13, 14)] if st['raft2'] == 0 else [(x, 15) for x in (8, 9)], False)
    # doorway, statues, props
    doorway(c, 10, 12, 26, [ti(v) for v in AQUA])
    st1 = statue(WHITE, AQUA, [(72, 80, 128), (112, 136, 176), (152, 184, 208), (192, 216, 232), (232, 248, 248)]); esh = ell(20, 8)
    for x in (7, 15): c.shade((np.hypot((c.X - x * 16 - 9) / 11, (c.Y - 25 * 16 - 13) / 5) < 1) & F); c.put(st1, x * 16, 24 * 16, [(x, 25)])
    stand = lambda *a, **k: K_stand(c, F, *a, **k)
    for x, y, k in ((5, 5, 0), (17, 5, 1), (4, 22, 2), (18, 22, 3), (2, 13, 1), (19, 13, 0)): stand(palm(k), x, y, [(x, y)], sw=22)
    stand(crank(), 7, 22, [(7, 22)]); stand(crank(), 17, 14, [(17, 14)])
    # beach towel, umbrella, boards
    def towel(x0, y0, x1, y1, a, b, w=6):
        m = (c.X >= x0) & (c.X < x1) & (c.Y >= y0) & (c.Y < y1); c.shade(moved(m, 1, 2) & ~m); c.paint(m, pick((c.X - x0) // w % 2, [a, b])); e = m & ~inset(m, 1); c.paint(e, mix(a, INK, .45)); c.paint(m & ((c.Y == y0 + 2) | (c.Y == y1 - 3)) & ~e, (255, 255, 255))
    towel(258, 395, 276, 418, RED[2], (248, 248, 248)); towel(8 * 16 + 8, 4 * 16 + 10, 14 * 16 + 8, 6 * 16 + 8, AQUA[1], AQUA[2], 8)
    stand(umbrella(), 17, 25, [(17, 25)], sw=24, dx=4); stand(barrel(), 10, 11, [(10, 11)], sw=18); stand(barrel(), 12, 14, [(12, 14)], sw=18); stand(barrel(), 18, 18, [(18, 18)], sw=18); stand(barrel(), 19, 18, [(19, 18)], sw=18)
    for x, a, b in ((6, (248, 200, 72), (232, 88, 72)), (7, (240, 248, 248), (56, 136, 216)), (15, (104, 208, 176), (248, 248, 248))): stand(surfboard(a, b), x, 4, [(x, 4)], sw=18)
    stand(castle(), 4, 17, [(4, 17), (5, 17)], sw=34)
    for k, x, y in (('shell', 12, 22), ('star', 13, 24), ('conch', 6, 7), ('pebble', 14, 7), ('shell', 2, 17), ('conch', 17, 17), ('pebble', 5, 14), ('star', 16, 15), ('pebble', 14, 26), ('shell', 16, 7), ('conch', 8, 26), ('star', 9, 8)): c.put(tiny(k), x * 16 + 2, y * 16 + 3)
    # out in the water
    big, small = searock(), searock(False)
    for im, x, y in ((big, 1, 9), (small, 19, 9), (small, 2, 20), (big, 19, 20), (small, 6, 10), (small, 13, 19)): c.put(im, x * 16, y * 16)
    c.put(rowboat(), 9 * 16 + 4, 20 * 16)
    for x, y in ((8, 11), (14, 10), (3, 25), (20, 24), (8, 18)): c.put(buoy(), x * 16, y * 16)
    # back wall
    for x in (3, 18): c.put(porthole(), x * 16 + 2, 14)
    c.put(net(), 5 * 16 + 4, 12); c.put(flip(net()), 14 * 16 + 4, 12)
    for x in (2, 20): c.put(lifering(), x * 16, 18)
    c.put(porthole(32), 9 * 16 + 8, 10); c.put(porthole(32), 11 * 16 + 8, 10)
