"""Cloud Ridge gym: a training hall on the summit, over a sea of clouds. Plank walks wind from rock to rock; the gong calls up the last stones."""
from gymart import *
import gymkit as K

W, H = 23, 30
PARTS = {'gong': 2}
STONE = [(72, 72, 104), (112, 112, 144), (152, 152, 176), (192, 192, 208), (232, 232, 232)]
TOP = [(120, 136, 136), (152, 168, 152), (176, 192, 168), (200, 216, 184), (232, 240, 208)]
CLOUD = [(120, 152, 224), (168, 192, 240), (200, 216, 248), (232, 236, 252), (255, 255, 255)]
WOOD = [(80, 48, 64), (136, 80, 72), (176, 112, 80), (208, 152, 104), (240, 200, 144)]
TATA = [(136, 144, 96), (176, 184, 120), (200, 208, 136), (216, 224, 160), (240, 240, 192)]
MIND = [(80, 40, 136), (128, 80, 200), (176, 128, 240), (216, 184, 255), (248, 240, 255)]
GOLD = [(120, 72, 56), (184, 120, 56), (232, 176, 72), (255, 216, 112), (255, 248, 192)]
GRAV = [(136, 136, 152), (176, 176, 184), (208, 208, 208), (228, 228, 224), (248, 248, 240)]
RED = [(104, 32, 56), (160, 48, 64), (208, 72, 72), (240, 128, 104), (255, 200, 168)]

PLAN = '''
.......................
.......................
.......................
.kkkkdddddddddddddkkkk.
.kkkkdddddddddddddkkkk.
.kkkkdddddddddddddkkkk.
.ckkcdddddddddddddckkc.
.cccccccccvvvccccccccc.
.cccccccccvvvccccccccc.
.cwwwwwwwwwwwccrrrrrcc.
.cvccccccccccccrrrrrww.
.cvccrrrrrcccccrrrrrcv.
.cwwwrrrrrcccccJJJJJcv.
.ccccrrrrrssssrrrrrrcv.
.ccccJJJJcccccrrrrrrww.
.crrrrrrrcccccrrrrrrcc.
.crrrrrrrwwccccvcccccc.
.crrrrrrrcvccccvcccccc.
.cJJJJJJJcvcwwwwcccccc.
.crrrrrrrcvcvccccccccc.
.crrrrrrrcvcwwwwwwcccc.
.crrrrrrrcvccccccvcccc.
.rrrrrrrrrvrrrrrrvrrrr.
.rrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrr.
.......................'''.strip('\n').split('\n')


def clouds(c, per=(64, 48)):
    """sea of clouds seen from above: heaps of soft lobes, lit from the top left, blue sky in the gaps"""
    pw, ph = per; r = random.Random(12); a = np.zeros((ph, pw, 3)); a[:] = CLOUD[0]; y, x = np.mgrid[0:ph, 0:pw]
    for i in range(0, ph, 4):
        a[i, (x[0] + i * 3) % 24 < 9] = mix(CLOUD[0], CLOUD[1], .5)
    lobes = sorted([(r.randrange(0, ph), r.randrange(0, pw), r.randrange(6, 12)) for _ in range(22)])
    for cy, cx, q in lobes:
        dx = (x - cx + pw // 2) % pw - pw // 2; dy = (y - cy + ph // 2) % ph - ph // 2; d = np.hypot(dx, dy * 1.45) / q; l = (-dx - dy * 1.6) / q
        m = d < 1; k = np.select([(d > .86) & (l < .2), l > .75, l > -.15, l > -.8], [1, 4, 3, 2], 1); low = dy > q * .32; k = np.where(low & (k > 2), 2, k); a[m] = np.array(CLOUD, float)[k[m]]
    return a[c.Y % ph, c.X % pw]


def dim(c, m):
    """shadow on the clouds: every tone goes one step down, so no new colours are needed"""
    old = K.snap(c.lo); C = [K.snap(v) for v in CLOUD]
    for i in range(1, 5): c.lo[m & (old == C[i]).all(-1)] = CLOUD[i - 1]


def cliff(c, r, seed=0):
    """broken rock wall: upright blocks of different width with lit left sides"""
    col = np.array([4, 3, 3, 2, 2, 1, 4, 3, 3, 3, 2, 1, 0, 4, 3, 2, 4, 3, 2, 2, 1, 0, 4, 3, 3, 2, 2, 1, 4, 3, 2, 1])
    s = (c.Y // 8) % 2 * 5; k = col[(c.X + s + seed) % 32].copy(); z = (c.Y + ((c.X + s) % 32) // 8 * 5) % 16; k[z == 0] = 0; k[z == 1] = np.minimum(k[z == 1] + 1, 4)
    return pick(k, r)


def screen(w=32, h=32):
    """paper wall panel in a wooden frame"""
    im, d = new(w, h); d.rectangle((0, 0, w - 1, h - 1), fill=ti(WOOD[1]), outline=INK); d.rectangle((2, 2, w - 3, h - 9), fill=(255, 248, 224)); d.rectangle((2, h - 7, w - 3, h - 2), fill=ti(WOOD[2])); d.line((2, h - 7, w - 3, h - 7), fill=ti(WOOD[4]))
    for x in range(2, w - 2, 7): d.line((x, 2, x, h - 9), fill=ti(WOOD[2]))
    for y in range(2, h - 8, 7): d.line((2, y, w - 3, y), fill=ti(WOOD[2]))
    d.line((2, 3, w - 3, 3), fill=(232, 216, 192)); return im


def scroll():
    """hanging scroll with one brushed ring"""
    im, d = new(28, 36); d.rectangle((0, 0, 27, 3), fill=ti(WOOD[2]), outline=INK); d.rectangle((2, 3, 25, 32), fill=ti(MIND[1]), outline=INK); d.rectangle((5, 6, 22, 29), fill=(255, 252, 236)); d.ellipse((7, 9, 20, 22), outline=(56, 48, 72), width=3); d.rectangle((17, 9, 20, 12), fill=(255, 252, 236)); d.point((17, 11), fill=(136, 128, 152)); d.rectangle((17, 25, 20, 28), fill=ti(RED[2])); d.rectangle((0, 32, 27, 35), fill=ti(WOOD[2]), outline=INK); d.line((1, 33, 26, 33), fill=ti(WOOD[4])); return im


def gong(hit=False):
    im, d = new(32, 40); 
    for x in (1, 26): d.rectangle((x, 4, x + 4, 39), fill=ti(RED[2]), outline=INK); d.line((x + 1, 5, x + 1, 38), fill=ti(RED[3])); d.rectangle((x - 1 if x > 1 else 0, 36, x + 5, 39), fill=ti(STONE[1]), outline=INK)
    d.rectangle((0, 2, 31, 7), fill=ti(RED[2]), outline=INK); d.line((1, 3, 30, 3), fill=ti(RED[3])); d.line((0, 1, 4, 1), fill=INK); d.line((27, 1, 31, 1), fill=INK)
    for x in (11, 20): d.line((x, 7, x, 12), fill=(248, 240, 216))
    d.ellipse((6, 10, 25, 29), fill=ti(GOLD[2]), outline=INK); d.ellipse((8, 12, 23, 27), outline=ti(GOLD[1])); d.arc((7, 11, 24, 28), 180, 280, fill=ti(GOLD[4])); d.ellipse((12, 16, 19, 23), fill=ti(GOLD[3]), outline=ti(GOLD[1])); d.point((14, 18), fill=ti(GOLD[4]))
    if hit: d.ellipse((13, 17, 18, 22), fill=ti(MIND[3]), outline=ti(MIND[2]))
    return im


def drum():
    im, d = new(30, 34); d.line((4, 33, 10, 22), fill=INK, width=4); d.line((25, 33, 19, 22), fill=INK, width=4); d.line((4, 33, 10, 22), fill=ti(WOOD[2]), width=2); d.line((25, 33, 19, 22), fill=ti(WOOD[2]), width=2)
    d.ellipse((1, 0, 28, 27), fill=ti(RED[1]), outline=INK); d.ellipse((3, 2, 26, 25), fill=(248, 240, 216), outline=INK); d.arc((4, 3, 25, 24), 180, 280, fill=(255, 255, 255)); d.pieslice((9, 8, 20, 19), 0, 180, fill=ti(MIND[1])); d.pieslice((9, 8, 20, 19), 180, 360, fill=ti(RED[2])); d.ellipse((12, 11, 17, 16), fill=(248, 240, 216))
    for k in range(12): a = k * PI2 / 12; d.point((14.5 + 12.4 * math.cos(a), 13.5 + 12.4 * math.sin(a)), fill=ti(GOLD[2]))
    return im


def dummy():
    """straw training post, 18 x 32"""
    im, d = new(20, 32); S = [(144, 104, 72), (192, 152, 88), (232, 200, 120), (255, 232, 168)]
    d.rectangle((8, 20, 11, 31), fill=ti(WOOD[2]), outline=INK); d.line((1, 13, 18, 13), fill=INK, width=4); d.line((1, 13, 18, 13), fill=ti(WOOD[3]), width=2); d.rounded_rectangle((4, 8, 15, 26), 3, fill=ti(S[2]), outline=INK); d.ellipse((5, 0, 14, 9), fill=ti(S[2]), outline=INK); d.line((6, 10, 6, 24), fill=ti(S[3])); d.line((13, 10, 13, 24), fill=ti(S[1]))
    for x in (8, 11): d.line((x, 10, x, 25), fill=ti(S[1]))
    for y in (12, 20): d.rectangle((4, y, 15, y + 1), fill=ti(RED[2])); 
    d.point((7, 3), fill=ti(S[3])); return im


def toro():
    """stone garden lantern, 18 x 32"""
    im, d = new(18, 32); r = STONE; d.polygon([(0, 9), (8, 2), (9, 2), (17, 9), (15, 11), (2, 11)], fill=ti(r[2]), outline=INK); d.line((3, 9, 8, 4), fill=ti(r[4])); d.rectangle((7, 0, 10, 2), fill=ti(r[3]), outline=INK); d.rectangle((3, 11, 14, 18), fill=ti(r[3]), outline=INK); d.rectangle((6, 12, 11, 17), fill=(255, 224, 128), outline=INK); d.rectangle((8, 13, 9, 16), fill=(255, 255, 224)); d.rectangle((1, 18, 16, 21), fill=ti(r[2]), outline=INK); d.line((2, 19, 15, 19), fill=ti(r[4])); d.rectangle((6, 21, 11, 28), fill=ti(r[2]), outline=INK); d.line((7, 22, 7, 27), fill=ti(r[4])); d.rectangle((3, 28, 14, 31), fill=ti(r[2]), outline=INK); d.line((4, 29, 13, 29), fill=ti(r[4])); return im


def incense():
    im, d = new(18, 26); d.ellipse((2, 12, 15, 22), fill=ti(GOLD[1]), outline=INK); d.ellipse((2, 10, 15, 16), fill=ti(GOLD[2]), outline=INK); d.ellipse((4, 11, 13, 15), fill=(96, 88, 104)); d.arc((3, 13, 14, 21), 120, 200, fill=ti(GOLD[4])); 
    for x in (3, 8, 13): d.rectangle((x, 21, x + 1, 25), fill=INK)
    for x, y in ((8, 9), (9, 7), (9, 6), (8, 4), (7, 3), (7, 2), (8, 0)): d.rectangle((x, y, x + 1, y + 1), fill=ti(MIND[3]))
    return im


def face(c, wall, V):
    a = cliff(c, STONE); r = lambda lo, hi, col, m=True: a.__setitem__((V >= lo) & (V <= hi) & m, col); hall = (c.X >= 80) & (c.X < 288)
    a[hall] = WOOD[1]; p = c.X % 32; b = np.where(hall[..., None], planks(c, [WOOD[0], WOOD[1], WOOD[1], WOOD[2], WOOD[3]], w=8, L=64, nails=False), a); a = np.where(((V >= 0) & hall)[..., None], b, a)
    r(0, 5, WOOD[2], hall); r(5, 5, WOOD[4], hall); r(6, 6, WOOD[0], hall); r(0, 0, WOOD[0], hall); r(33, 38, WOOD[2], hall); r(38, 39, WOOD[4], hall); r(33, 33, WOOD[0], hall); r(35, 35, WOOD[1], hall)
    out = (V >= 0) & ~hall; sky = out & (V > 24 + np.round(5 * np.sin(c.X / 9.) + 3 * np.sin(c.X / 4.)).astype(int)); a[sky] = CLOUD[1]; a[sky & ((c.Y + c.X // 5) % 11 < 2)] = CLOUD[3]; ed = sky & moved(~sky & out, 0, -1); a[ed] = STONE[0]
    return a


def draw(c, st):
    P = lambda ch: c.cells(PLAN, ch); room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}; rock, walk, jump, dojo, peak, slab = P('r'), P('wv'), P('J'), P('d'), P('k'), P('s')
    shell(c, room, face, WOOD); c.solid[:] = 1; F = c.mask(room); c.walk(rock | walk | dojo)
    c.paint(F, clouds(c))
    dim(c, F & (down(~F, 5) | moved(~F, 3, 0)))
    # rock terraces
    mass = rock | jump; R = rounded(c.mask(mass), 4); f = np.zeros_like(R)
    for q in range(1, 23): f |= down(R, q) & ~R
    f &= F; fh = c.Y.copy()
    dim(c, down(R, 28) & ~R & ~f & F & (((c.X + c.Y) % 2) == 0))
    c.paint(f, cliff(c, STONE)); 
    dep = np.zeros(R.shape, int)
    for q in range(22, 0, -1): dep[down(R, q) & ~R] = q
    c.paint(f & (dep == 1), STONE[0]); m = f & (dep > 15); wis = (dep - 15) > 3.5 + 3.5 * np.sin(c.X / 5.1) ; c.paint(m & wis, CLOUD[3]); c.paint(m & wis & down(~(m & wis), 1), CLOUD[4]); c.paint(f & ~inset(f | R, 1) & (dep > 1) & ~(m & wis), STONE[0])
    c.paint(R, speck(c, TOP[2], [TOP[3], TOP[1], TOP[3], TOP[4]], seed=9, n=16)); c.paint(R & ~inset(R, 1), STONE[0]); c.paint(inset(R, 1) & ~inset(R, 2), TOP[4]); rim = inset(R, 2) & ~inset(R, 5) & (((c.X * 3 + c.Y * 5) % 8) < 4); c.paint(rim, TOP[1])
    # ledges
    J = c.mask(jump); jy = c.Y % 16; c.paint(J & R & (jy >= 4) & (jy < 14), cliff(c, STONE, 7)); c.paint(J & R & (jy == 3), STONE[0]); c.paint(J & R & (jy == 2), TOP[4]); c.paint(J & R & (jy == 13), STONE[0]); c.shade(J & R & (jy >= 14), .8); c.paint(J & R & ~inset(R, 1), STONE[0])
    for x, y in jump: c.beh[y, x] = 0x3b
    # the summit on both sides of the hall
    pk = rounded(c.mask(peak), 5); pf = np.zeros_like(pk)
    for q in range(1, 13): pf |= down(pk, q) & ~pk
    pf &= F; c.paint(pf, cliff(c, STONE)); c.paint(pf & down(pk, 1), STONE[0]); c.paint(pf & ~inset(pf | pk, 1), STONE[0]); c.paint(pk, speck(c, TOP[2], [TOP[3], TOP[1], TOP[4]], seed=9, n=16)); c.paint(pk & ~inset(pk, 1), STONE[0]); c.paint(inset(pk, 1) & ~inset(pk, 2), TOP[4]); c.shade(pk & down(~F, 6), .8)
    # the hall floor
    D = c.mask(dojo); df = down(D, 14) & ~D & F; c.paint(df, planks(c, WOOD, w=8, L=64)); c.paint(df & down(D, 1), INK); c.paint(df & ~down(D, 13), WOOD[0]); c.paint(df & (c.X % 32 < 5), WOOD[2]); c.paint(df & (c.X % 32 == 0), WOOD[4]); c.paint(df & (c.X % 32 == 5), WOOD[0]); c.paint(D, planks(c, WOOD, w=8, L=48, vertical=False, nails=False)); c.paint(D & ~inset(D, 1), WOOD[0])
    T = c.mask({(x, y) for x in range(6, 17) for y in range(3, 7)}) & (c.Y < 7 * 16 - 7); lx, ly = c.X - 96, c.Y - 48; n = (lx // 32 + ly // 16) % 2; seam = (ly % 16 == 0) | (lx % 32 == 0); a = pick(np.where(ly % 2 == 0, 3, 2), TATA); a[(ly % 16 < 2) | (ly % 16 > 13)] = MIND[1]; a[(ly % 16 == 1)] = MIND[2]; a[lx % 32 == 0] = TATA[0]; c.paint(T, a); c.paint(T & ~inset(T, 1), WOOD[0])
    q = np.hypot(c.X - 183.5, (c.Y - 83.5) * 1.15); c.paint(T & (q < 24), (248, 244, 224)); c.paint(T & (q < 24) & (q > 22.4), MIND[0]); arc_ = (q < 17) & (q > 12) & ~((np.abs(np.arctan2(c.Y - 83.5, c.X - 183.5) + .6) < .28)); c.paint(T & arc_, MIND[1])
    c.shade(D & (down(~F, 6)), (.78, .76, .86))
    # plank walks
    B_ = c.mask(walk); B_ = B_ & ~(c.mask({(x, y) for x, y in walk if (x - 1, y) not in walk | rock | dojo}) & (c.X % 16 < 1)) & ~(c.mask({(x, y) for x, y in walk if (x + 1, y) not in walk | rock | dojo}) & (c.X % 16 > 14)); kf = np.zeros_like(B_)
    for q in range(1, 7): kf |= down(B_, q) & ~B_
    kf &= F & ~R & ~D; dim(c, down(B_, 16) & ~B_ & ~kf & ~R & ~D & ~f & F); c.paint(kf, WOOD[1]); c.paint(kf & ~moved(kf, 0, -1), INK); c.paint(kf & down(B_, 1), INK)
    hor = c.mask(P('w')); a = np.where(hor[..., None], planks(c, WOOD, w=8, L=48, vertical=True, nails=False), planks(c, WOOD, w=8, L=32, vertical=False, nails=False)); c.paint(B_, a); e = B_ & ~inset(B_ | R | D, 1); c.paint(e, INK); c.paint(B_ & ~inset(B_ | R | D, 2) & ~e, WOOD[4])
    for x, y in ((2, 9), (2, 12), (12, 9), (21, 10), (21, 14), (12, 18), (12, 20), (17, 20), (10, 16)):
        if (x, y) in walk:
            im, d = new(6, 14); d.rectangle((0, 0, 5, 13), fill=ti(RED[2]), outline=INK); d.line((1, 1, 1, 12), fill=ti(RED[3])); d.rectangle((0, 0, 5, 2), fill=ti(GOLD[2]), outline=INK)
            for px in ([0] if (x - 1, y) not in walk | rock else [10]): c.put(im, x * 16 + px, y * 16 + 5, layer='mid')
    # floating stones
    if st['gong']:
        c.walk(slab)
        for x, y in sorted(slab):
            cx, cy = x * 16 + 7.5, y * 16 + 6.5; g = np.maximum(np.abs(c.X - cx) / 7.6, np.abs(c.Y - cy) / 6.2); M = (g < 1) & (np.abs(c.X - cx) / 7.6 + np.abs(c.Y - cy) / 6.2 < 1.65); lo = np.zeros_like(M)
            for q in range(1, 6): lo |= down(M, q) & ~M
            dim(c, down(M, 11) & ~M & ~lo & F); c.paint(lo, STONE[1]); c.paint(lo & ~moved(lo, 0, -1), INK); c.paint(M, STONE[3]); c.paint(M & ~inset(M, 1), INK); c.paint(M & ~inset(M, 2) & inset(M, 1), STONE[4]); d_ = np.abs(c.X - cx) + np.abs(c.Y - cy); c.paint(M & (d_ < 4.2), MIND[2]); c.paint(M & (d_ < 2.2), MIND[4])
    else:
        for x, y in sorted(slab):                                            # tops of the sunken stones glimmer through the clouds
            cx, cy = x * 16 + 7.5, y * 16 + 8.5; d_ = np.abs(c.X - cx) + np.abs(c.Y - cy); c.paint((d_ < 4.2) & F, MIND[3]); c.paint((d_ < 2.2) & F, MIND[4]); c.paint((np.abs(d_ - 6) < .6) & F & ((c.X + c.Y) % 2 == 0), MIND[3])
    # raked garden at the door
    for gx0, gx1, gy0, gy1, rocks in ((2, 7, 24, 27, ((64, 412), (100, 428))), (15, 20, 24, 27, ((272, 412), (308, 428)))):
        G = rounded(c.mask({(x, y) for x in range(gx0, gx1 + 1) for y in range(gy0, gy1 + 1)}), 5); d_ = np.full(G.shape, 1e9)
        for rx, ry in rocks: d_ = np.minimum(d_, np.hypot(c.X - rx, (c.Y - ry) * 1.3))
        ring = (d_ < 20); ph = np.where(ring, d_.astype(int) % 4, c.Y % 4); c.paint(G, pick(np.select([ph == 0, ph == 1], [1, 4], 3), GRAV)); c.paint(outset(G, 3) & ~G, STONE[2]); c.paint(outset(G, 3) & ~outset(G, 2), STONE[0]); c.paint(outset(G, 1) & ~G, STONE[1]); c.paint(outset(G, 3) & ~G & ((c.X + c.Y) % 8 == 0), STONE[1])
        c.block({(x, y) for x in range(gx0, gx1 + 1) for y in range(gy0, gy1 + 1)})
        for i, (rx, ry) in enumerate(rocks):
            im = searock(i == 0); a = np.array(im); a[a[..., 2] > 225, 3] = 0; im = Image.fromarray(a); c.shade((np.hypot((c.X - rx) / (15 if i == 0 else 11), (c.Y - ry - 6) / 5) < 1) & F); c.put(im, rx - 16, ry - (22 if i == 0 else 16), layer='mid')
    pv = c.mask({(x, y) for x in range(10, 13) for y in range(23, 29)}); c.paint(pv, slabs(c, [STONE[1], STONE[2], STONE[3], (208, 208, 216), STONE[4]], 16, 16, stagger=True, joint=0, wear=.03)); c.paint(pv & ~inset(pv, 1), STONE[0]); c.shade(moved(pv, 1, 1) & ~pv & F)
    stand = lambda *a, **k: K_stand(c, F, *a, **k); bo = bonsai()
    # gong, hall and garden things
    stand(gong(st['gong'] == 1), 15, 9, [(15, 9), (16, 9)], sw=36)
    for x in (6, 15): stand(drum(), x, 3, [(x, 3), (x + 1, 3)], sw=30)
    stand(dummy(), 5, 5, [(5, 5)], sw=18); stand(dummy(), 17, 5, [(17, 5)], sw=18); stand(incense(), 8, 3, [(8, 3)], sw=16); stand(incense(), 14, 3, [(14, 3)], sw=16)
    stand(bo, 2, 5, [(2, 5), (3, 5)], sw=42, sh=6); stand(flip(bo), 19, 5, [(19, 5), (20, 5)], sw=42, sh=6)
    stand(bo, 3, 16, [(3, 16), (4, 16), (5, 16)], sw=46, sh=6)
    for x, y in ((8, 17), (2, 17), (9, 11), (5, 13), (19, 9), (14, 15), (2, 21), (8, 22), (14, 22)):
        if (x, y) != (5, 13): c.glow(x * 16 + 8, y * 16, 18, (255, 232, 152), (.2,)); stand(toro(), x, y, [(x, y)], sw=18)
    for x, y in ((19, 15), (18, 15), (5, 13), (1, 23), (21, 24)): stand(cairn(), x, y, [(x, y)], sw=18)
    stand(dummy(), 3, 21, [(3, 21)], sw=18); stand(dummy(), 5, 21, [(5, 21)], sw=18); stand(drum(), 19, 22, [(19, 22), (20, 22)], sw=30)
    r = random.Random(4)
    for x, y in ((6, 19), (8, 19), (2, 19), (7, 13), (18, 13), (15, 14), (19, 11), (6, 22), (19, 23), (14, 28), (8, 28), (4, 28), (18, 28), (6, 11), (4, 22)): c.put(tuft(r.randrange(2)), x * 16 + 1, y * 16 + 5)
    s = statue(STONE, MIND)
    for x in (9, 13): stand(s, x, 26, [(x, 26)], sw=20)
    doorway(c, 10, 12, 28, [ti(v) for v in MIND], (240, 232, 255))
    c.put(scroll(), 184 - 14, 9)
    for x in (7, 13): c.put(screen(), x * 16 + 8, 11)


def cairn():
    """balanced stones, 16 x 22"""
    im, d = new(16, 24)
    for x0, y0, x1, y1, k in ((1, 16, 14, 23, 2), (3, 11, 12, 17, 3), (4, 6, 11, 12, 2), (5, 2, 10, 7, 3)): d.ellipse((x0, y0, x1, y1), fill=ti(STONE[k]), outline=INK); d.arc((x0 + 1, y0 + 1, x1 - 1, y1 - 1), 190, 290, fill=ti(STONE[4])); d.arc((x0 + 1, y0 + 1, x1 - 1, y1 - 1), 20, 120, fill=ti(STONE[1]))
    return im


def tuft(k):
    im, d = new(14, 9); G = [(72, 104, 96), (104, 144, 104), (152, 192, 120)]
    for a, h in ((2, 5), (5, 7), (8, 6), (11, 4)): d.line((a, 8, a - 1, 8 - h), fill=ti(G[2])); d.line((a + 1, 8, a + 1, 9 - h), fill=ti(G[0]))
    if k: d.ellipse((3, 1, 6, 4), fill=(248, 248, 255)); d.point((4, 2), fill=(255, 216, 112)); d.point((5, 3), fill=(255, 216, 112))
    return im
