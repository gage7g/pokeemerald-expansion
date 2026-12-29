"""Lumara gym: a night club for trainers. Three reels over the stage; line up three bolts and the current at the stage steps goes off."""
from gymart import *

W, H = 25, 27
PARTS = {'reel1': 3, 'reel2': 3, 'reel3': 3, 'gate': 2}
SYM = ('star', 'coin', 'bolt')
NIGHT = [(24, 24, 56), (32, 32, 80), (40, 48, 104), (56, 72, 136), (88, 112, 176)]
WINE = [(64, 16, 64), (104, 32, 88), (144, 48, 104), (184, 72, 120), (224, 128, 160)]
RED = [(88, 16, 56), (136, 24, 64), (184, 40, 72), (224, 72, 88), (255, 144, 136)]
GOLD = [(120, 72, 56), (184, 120, 56), (232, 176, 72), (255, 216, 112), (255, 248, 192)]
STEEL = [(48, 48, 80), (80, 88, 128), (120, 136, 168), (168, 192, 208), (232, 244, 248)]
CYAN, PINK, YEL = (88, 232, 248), (248, 104, 200), (255, 240, 112)
WOOD = [(88, 48, 64), (136, 80, 72), (184, 120, 80), (216, 160, 104), (248, 208, 144)]

PLAN = '''
.........................
.........................
.........................
.xxxsssssssssssssssssxxx.
.xxxsssssssssssssssssxxx.
.xxxsssssssssssssssssxxx.
.xxxsssssssssssssssssxxx.
.xxxsssssssssssssssssxxx.
.xxxxxxxxxx___xxxxxxxxxx.
.nnnnnnnnnnnnnnnnnnnnnnn.
.nnnnnnnnnnnnnnnnnnnnnnn.
.CCCCCCCCCCCCCCCC..CCCCC.
.nnnnnnnnnnnnnnnnnnnnnnn.
.nnnnnnnnnnnnnnnnnnnnnnn.
.CCCCC..CCCCCCCCCCCCCCCC.
.nnnnnnnnnnnnnnnnnnnnnnn.
.nnnnnnnnnnnnnnnnnnnnnnn.
.CCCCCCCCCCCCCCCC..CCCCC.
.nnnnnnnnnnnnnnnnnnnnnnn.
.nnnnnnnnnnnnnnnnnnnnnnn.
.rrrrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrrrr.
.rrrrrrrrrrrrrrrrrrrrrrr.
.........................'''.strip('\n').split('\n')


def symbol(kind, n=20):
    """reel pictures: star, coin, bolt"""
    im, d = new(n, n); c = (n - 1) / 2
    if kind == 'star':
        p = [(c + (c - .5 if k % 2 == 0 else c * .45) * math.sin(k * math.pi / 5), c + .5 - (c - .5 if k % 2 == 0 else c * .45) * math.cos(k * math.pi / 5)) for k in range(10)]; d.polygon(p, fill=PINK, outline=INK); d.ellipse((c - 3, c - 3, c + 1, c + 1), fill=(255, 200, 232))
    if kind == 'coin':
        d.ellipse((1, 1, n - 2, n - 2), fill=ti(GOLD[2]), outline=INK); d.ellipse((3, 3, n - 4, n - 4), fill=ti(GOLD[3]), outline=ti(GOLD[1])); d.rectangle((c - 1, n * .3, c + 1, n * .65), fill=ti(GOLD[1])); d.arc((3, 3, n - 4, n - 4), 180, 270, fill=ti(GOLD[4]))
    if kind == 'bolt':
        d.polygon([(n * .55, 0), (n * .12, n * .55), (n * .42, n * .55), (n * .3, n - 1), (n * .88, n * .38), (n * .55, n * .38), (n * .8, 0)], fill=YEL, outline=INK); d.line((n * .55, 2, n * .3, n * .46), fill=(255, 255, 232))
    return im


def reel(kind):
    im, d = new(28, 30); d.rectangle((0, 0, 27, 29), fill=ti(GOLD[2]), outline=INK); d.rectangle((1, 1, 26, 1), fill=ti(GOLD[4])); d.rectangle((3, 3, 24, 26), fill=(248, 248, 248), outline=INK)
    for y, col in ((4, (152, 160, 192)), (5, (184, 192, 216)), (6, (216, 224, 240)), (25, (152, 160, 192)), (24, (184, 192, 216)), (23, (216, 224, 240))): d.line((4, y, 23, y), fill=col)
    im.alpha_composite(symbol(kind, 18), (5, 6)); return im


def slot(kind):
    """floor console with one reel and a lever, 20 x 34"""
    im, d = new(22, 34); d.rounded_rectangle((1, 0, 17, 12), 5, fill=ti(RED[2]), outline=INK); d.rectangle((1, 8, 17, 33), fill=ti(RED[2]), outline=INK); d.line((2, 9, 2, 32), fill=ti(RED[3])); d.line((16, 9, 16, 32), fill=ti(RED[1]))
    d.ellipse((6, 1, 12, 5), fill=YEL, outline=INK); d.rectangle((3, 7, 15, 20), fill=(248, 248, 248), outline=INK); im.alpha_composite(symbol(kind, 12), (3, 8)); d = ImageDraw.Draw(im); d.rectangle((2, 22, 16, 25), fill=ti(GOLD[2]), outline=INK); d.line((3, 23, 15, 23), fill=ti(GOLD[4])); d.point((5, 28), fill=CYAN); d.point((9, 28), fill=PINK); d.point((13, 28), fill=YEL); d.line((2, 31, 16, 31), fill=ti(RED[0]))
    d.line((19, 12, 19, 24), fill=INK, width=3); d.line((19, 12, 19, 23), fill=ti(STEEL[3])); d.ellipse((17, 8, 21, 12), fill=YEL, outline=INK); return im


def coil(big=False):
    """copper coil with a glowing ball, 16 x 32 (big: 20 x 42)"""
    h = 42 if big else 32; w = 20 if big else 16; im, d = new(w, h); m = w // 2
    d.rectangle((1, h - 7, w - 2, h - 1), fill=ti(STEEL[1]), outline=INK); d.line((2, h - 6, w - 3, h - 6), fill=ti(STEEL[3])); d.rectangle((3, h - 10, w - 4, h - 7), fill=ti(STEEL[2]), outline=INK)
    d.rectangle((m - 4, 9, m + 3, h - 10), fill=ti(GOLD[1]), outline=INK)
    for y in range(11, h - 11, 3): d.line((m - 5, y, m + 4, y), fill=ti(GOLD[3])); d.line((m - 5, y + 1, m + 4, y + 1), fill=ti(GOLD[0])); d.point((m - 3, y), fill=ti(GOLD[4]))
    im.alpha_composite(outline(pad(ball(12 if big else 9, [(120, 88, 200), (176, 144, 240), (224, 208, 255), (248, 248, 200), (255, 255, 255)]))), (m - (7 if big else 6), 0)); return im


def arc(w, seed=0):
    """spark between two coils"""
    im, d = new(w, 14); r = random.Random(seed); pts = [(0, 7)] + [(x, r.randrange(2, 12)) for x in range(5, w - 3, 5)] + [(w - 1, 7)]
    d.line(pts, fill=(168, 88, 232), width=5); d.line(pts, fill=(248, 200, 72), width=3); d.line(pts, fill=(255, 255, 224), width=1)
    for x, y in pts[2:-1:3]: d.line((x, y, x + 2, y + (4 if y < 7 else -4)), fill=(255, 240, 152))
    return im


def speaker():
    im, d = new(24, 44); d.rectangle((0, 0, 23, 43), fill=ti(NIGHT[2]), outline=INK); d.rectangle((1, 1, 22, 3), fill=ti(NIGHT[4])); d.line((1, 4, 1, 42), fill=ti(NIGHT[3]))
    for y, q in ((6, 7), (22, 9)): 
        d.ellipse((12 - q, y, 11 + q, y + 2 * q), fill=ti(STEEL[1]), outline=INK); d.ellipse((14 - q, y + 2, 9 + q, y + 2 * q - 2), fill=ti(NIGHT[0])); d.ellipse((10, y + q - 2, 13, y + q + 1), fill=ti(STEEL[3])); d.arc((13 - q, y + 1, 10 + q, y + 2 * q - 1), 190, 280, fill=ti(STEEL[4]))
    d.line((2, 41, 21, 41), fill=CYAN); return im


def spot(col):
    """stage lamp on a stand, 18 x 34"""
    im, d = new(18, 34); d.line((9, 14, 9, 30), fill=INK, width=4); d.line((9, 14, 9, 30), fill=ti(STEEL[2]), width=2); d.line((3, 33, 9, 27), fill=INK, width=2); d.line((14, 33, 9, 27), fill=INK, width=2)
    d.rounded_rectangle((1, 1, 16, 15), 3, fill=ti(STEEL[1]), outline=INK); d.line((2, 2, 15, 2), fill=ti(STEEL[3])); d.ellipse((3, 4, 14, 14), fill=ti(col), outline=INK); d.ellipse((5, 5, 10, 10), fill=(255, 255, 255)); return im


def table(kind):
    """round card table or wheel table, 48 x 34"""
    im, d = new(48, 36); G = [(16, 72, 80), (24, 104, 88), (40, 144, 104), (104, 200, 136)]
    d.rectangle((18, 24, 29, 34), fill=ti(WOOD[1]), outline=INK); d.ellipse((0, 4, 47, 31), fill=ti(WOOD[1]), outline=INK); d.ellipse((0, 0, 47, 27), fill=ti(WOOD[3]), outline=INK); d.arc((1, 1, 46, 26), 180, 300, fill=ti(WOOD[4])); d.ellipse((4, 3, 43, 24), fill=ti(G[2]), outline=ti(WOOD[0])); d.arc((5, 4, 42, 23), 190, 330, fill=ti(G[1]))
    if kind == 'wheel':
        for k in range(16): a = k * 22.5; d.pieslice((11, 5, 36, 22), a, a + 22.5, fill=ti(RED[2] if k % 2 else NIGHT[1]))
        d.ellipse((11, 5, 36, 22), outline=ti(GOLD[2])); d.ellipse((17, 9, 30, 18), fill=ti(WOOD[2]), outline=ti(GOLD[1])); d.ellipse((21, 11, 26, 15), fill=ti(GOLD[3]), outline=INK); d.point((14, 13), fill=(255, 255, 255)); d.point((15, 13), fill=(255, 255, 255))
    else:
        for x, y, q in ((12, 7, 0), (19, 6, 1), (30, 8, 0), (15, 16, 1), (27, 17, 0)): d.rectangle((x, y, x + 5, y + 6), fill=(250, 250, 250), outline=INK); d.rectangle((x + 2, y + 2, x + 3, y + 4), fill=ti(RED[2]) if q else ti(NIGHT[1]))
        for x, y, q in ((22, 14, RED[3]), (34, 14, CYAN), (9, 14, GOLD[3])): d.ellipse((x, y, x + 5, y + 3), fill=ti(q), outline=INK); d.ellipse((x, y - 2, x + 5, y + 1), fill=ti(q), outline=INK)
    return im


def stool(col=RED):
    im, d = new(14, 16); d.rectangle((5, 8, 8, 14), fill=ti(STEEL[2]), outline=INK); d.line((3, 15, 10, 15), fill=INK); d.ellipse((0, 1, 13, 10), fill=ti(col[1]), outline=INK); d.ellipse((0, 0, 13, 8), fill=ti(col[2]), outline=INK); d.arc((2, 1, 11, 7), 180, 280, fill=ti(col[4])); return im


def dice():
    im, d = new(18, 20); d.polygon([(8, 0), (17, 4), (17, 14), (8, 19), (0, 14), (0, 4)], fill=(248, 248, 252), outline=INK); d.polygon([(1, 5), (8, 9), (8, 18), (1, 13)], fill=(208, 216, 240)); d.polygon([(9, 9), (16, 5), (16, 13), (9, 18)], fill=(168, 176, 216)); d.line((1, 4, 8, 8), fill=(255, 255, 255)); d.line((9, 8, 16, 4), fill=(224, 232, 248))
    d.ellipse((7, 3, 10, 5), fill=ti(RED[2])); 
    for x, y in ((3, 9), (5, 13), (11, 14), (14, 8), (12, 11)): d.rectangle((x, y, x + 1, y + 1), fill=ti(RED[2]))
    return im


def rope(n):
    """gold posts with a velvet rope over n cells"""
    im, d = new(n * 16, 20)
    for k in range(n - 1):
        for x in range(16): y = 6 + 5 * math.sin(math.pi * (x + .5) / 16); d.line((k * 16 + 8 + x, y - 1, k * 16 + 8 + x, y + 2), fill=INK); d.line((k * 16 + 8 + x, y, k * 16 + 8 + x, y + 1), fill=ti(RED[2])); d.point((k * 16 + 8 + x, y), fill=ti(RED[3]))
    for k in range(n): x = k * 16 + 6; d.rectangle((x, 3, x + 3, 17), fill=ti(GOLD[2]), outline=INK); d.line((x + 1, 4, x + 1, 16), fill=ti(GOLD[4])); d.ellipse((x - 1, 0, x + 4, 5), fill=ti(GOLD[3]), outline=INK); d.ellipse((x - 2, 15, x + 5, 19), fill=ti(GOLD[1]), outline=INK)
    return im


def neon(kind):
    """light sign for the wall, 32 x 28"""
    im, d = new(32, 28); d.rounded_rectangle((0, 0, 31, 27), 4, fill=ti(NIGHT[0]), outline=INK); col = {'bolt': YEL, 'dice': PINK, 'cards': (136, 248, 168)}[kind]; dk = mix(col, NIGHT[1], .6)
    d.rounded_rectangle((2, 2, 29, 25), 3, outline=ti(dk)); d.rounded_rectangle((3, 3, 28, 24), 3, outline=ti(col))
    if kind == 'bolt': p = [(18, 5), (10, 15), (15, 15), (13, 22), (22, 12), (17, 12), (20, 5)]; d.line(p + p[:1], fill=ti(col)); d.line([(x + 1, y) for x, y in p + p[:1]], fill=ti(mix(col, (255, 255, 255), .5)))
    if kind == 'dice':
        d.rectangle((7, 9, 16, 18), outline=ti(col)); d.rectangle((17, 7, 25, 15), outline=ti(mix(col, (255, 255, 255), .5)))
        for x, y in ((9, 11), (13, 15), (21, 11), (11, 13)): d.rectangle((x, y, x + 1, y + 1), fill=(255, 255, 255))
    if kind == 'cards':
        d.rectangle((8, 7, 15, 19), outline=ti(col)); d.rectangle((15, 9, 23, 21), fill=ti(NIGHT[0]), outline=ti(mix(col, (255, 255, 255), .4))); d.polygon([(19, 12), (21, 15), (19, 18), (17, 15)], fill=PINK); d.rectangle((11, 11, 12, 14), fill=YEL)
    return im


def face(c, wall, V):
    a = pick((c.X // 8 % 2) + 1, NIGHT); a[c.X % 8 == 0] = NIGHT[0]; r = lambda lo, hi, col: a.__setitem__((V >= lo) & (V <= hi), col)
    r(0, 7, WINE[1]); r(7, 7, GOLD[2]); r(8, 8, GOLD[0]); r(0, 0, NIGHT[0]); a[(V == 4) & (c.X % 8 < 4)] = GOLD[1]
    cur = (c.X >= 64) & (c.X < 336); f = (c.X - 64) % 12; k = np.select([f == 0, f < 3, f < 6, f < 9], [0, 2, 3, 2], 1); hem = V < 3 + np.abs(f - 6) // 3; b = pick(k, RED); a[cur & (V >= 0)] = b[cur & (V >= 0)]; a[cur & (V >= 0) & (V < 3)] = GOLD[2]; a[cur & (V == 3)] = GOLD[0]; a[cur & (V == 0)] = GOLD[0]
    sw = 9 + np.round(5 * np.sin(math.pi * ((c.X - 64) % 34) / 34)); q = cur & (V > 39 - sw); a[q] = pick(np.select([f < 2, f < 7], [1, 3], 2), RED)[q]; a[cur & (V == 39 - sw)] = GOLD[3]; a[cur & (V == 38 - sw)] = GOLD[1]
    a[(V >= 0) & ((c.X == 63) | (c.X == 336))] = INK; r(37, 39, GOLD[2]); r(39, 39, GOLD[4]); r(36, 36, GOLD[0]); a[(V == 38) & (c.X % 8 < 2)] = (255, 255, 240)
    return a


CONSOLE = {'reel1': (21, 15), 'reel2': (3, 12), 'reel3': (21, 9)}


def draw(c, st):
    P = lambda ch: c.cells(PLAN, ch); room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}
    shell(c, room, face, [GOLD[0], GOLD[1], GOLD[1], GOLD[2], GOLD[4]]); c.solid[:] = 1; F = c.mask(room); c.walk(room - P('xC'))
    # club floor: dark glossy tiles, thin neon joints, some of them lit
    gx, gy = c.X // 16, c.Y // 16; n = ((gx * gx * 3 + gx * 5 + gy * gy * 7 + gx * gy * 11 + gy) % 31) // 2; u, v = c.X % 16, c.Y % 16
    a = pick(1 + ((c.X // 16 + c.Y // 16) % 2), NIGHT); a[(u + v > 6) & (u + v < 10)] = NIGHT[3]; a[(u == 15) | (v == 15)] = NIGHT[0]; a[(u == 0) | (v == 0)] = (72, 88, 192)
    for k, col in ((0, CYAN), (5, PINK)):
        L = n == k; a[L] = mix(col, NIGHT[2], .45); a[L & (u > 1) & (u < 14) & (v > 1) & (v < 14)] = mix(col, NIGHT[3], .2); a[L & (u + v > 6) & (u + v < 10)] = mix(col, (255, 255, 255), .45); a[L & ((u == 0) | (v == 0))] = mix(col, (255, 255, 255), .3)
    c.paint(F, a)
    # carpet at the door
    R = c.mask(P('r')); d1 = np.abs(c.X % 32 - 15.5) + np.abs(c.Y % 32 - 15.5); a = np.zeros(c.lo.shape); a[:] = WINE[1]; a[(d1 > 13) & (d1 < 15)] = WINE[2]; a[d1 < 5] = GOLD[1]; a[d1 < 3] = GOLD[2]; a[(d1 > 27)] = WINE[3]; a[(c.X + c.Y) % 4 == 0] *= .93; c.paint(R, a); c.paint(R & ~down(R, 1), GOLD[0]); c.paint(R & ~down(R, 4) & down(R, 1), GOLD[2]); c.paint(R & ~down(R, 5) & down(R, 4), GOLD[0]); c.paint(R & ~down(R, 2) & down(R, 1), GOLD[4])
    # stage: polished boards, lit edge, steps
    S = c.mask(P('s')); c.paint(S, planks(c, WOOD, w=8, L=48, vertical=False, nails=False)); c.paint(S & (c.X < 66), WOOD[0]); c.paint(S & (c.X > 333), WOOD[0])
    cx, cy = 200, 92; r0 = np.hypot((c.X - cx + .5), (c.Y - cy + .5) * 1.25)
    c.paint(S & (r0 < 34), NIGHT[1]); c.paint(S & (r0 < 34) & (r0 > 32), GOLD[3]); c.paint(S & (r0 < 30) & (r0 > 28.6), GOLD[1])
    big = symbol('bolt', 40); m = np.zeros(F.shape, bool); m[72:112, 181:221] = np.array(big)[..., 3] > 0; c.paint(m & S, GOLD[2]); m2 = np.zeros(F.shape, bool); m2[72:112, 181:221] = (np.array(big)[..., :3] == INK).all(-1) & (np.array(big)[..., 3] > 0); c.paint(m2 & S, GOLD[0])
    front = c.mask({(x, 8) for x in range(4, 21)}) & (c.Y < 8 * 16 + 11); c.paint(front, NIGHT[1]); y8 = c.Y - 128; c.paint(front & (y8 == 0), WOOD[4]); c.paint(front & (y8 == 1), WOOD[1]); c.paint(front & (y8 == 2), INK); c.paint(front & (y8 > 4) & (y8 < 8) & (c.X % 8 < 4), YEL); c.paint(front & (y8 == 4) & (c.X % 8 < 4), (255, 255, 240)); c.paint(front & (y8 == 10), INK); c.shade(F & (y8 >= 11) & (y8 < 15) & (c.X >= 64) & (c.X < 336), .7)
    c.paint(F & (c.Y >= 128) & (c.Y < 139) & ((c.X == 64) | (c.X == 335)), INK)
    stp = c.mask(P('_')); c.walk(P('_')); q = c.Y - 128; c.paint(stp, pick(np.select([q % 5 == 0, q % 5 == 4], [4, 0], 2), WOOD)); c.paint(stp & (c.X > 198 - 14) & (c.X < 214), pick(np.select([q % 5 == 0, q % 5 == 4], [4, 0], 2), RED)); c.paint(stp & ((c.X == 176) | (c.X == 223)), INK)
    # wings beside the stage
    wing = c.mask({(x, y) for x, y in P('x') if y < 8 or y == 8 and not 4 <= x <= 20}); a = pick(np.zeros(c.X.shape, int) + 1, WINE); a[(c.X + c.Y) % 8 == 0] = WINE[2]; c.paint(wing, a); lw = F & (c.Y >= 8 * 16 + 14) & (c.Y < 9 * 16) & ((c.X < 64) | (c.X >= 336)); c.paint(lw, GOLD[2]); c.paint(lw & (c.Y == 8 * 16 + 14), GOLD[4]); c.paint(lw & (c.Y == 8 * 16 + 15), GOLD[0])
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)), (.72, .7, .85))
    for x, col in ((6, PINK), (12, YEL), (18, CYAN)): c.glow(x * 16 + 8, 88, 40, col, (.10, .22), ry=26) if x != 12 else c.glow(200, 88, 52, YEL, (.12, .25), ry=30)
    stand = lambda *a, **k: K_stand(c, F, *a, **k)
    # the three reels hang over the stage
    fr, d = new(116, 38); d.rectangle((0, 0, 115, 37), fill=ti(RED[1]), outline=INK); d.rectangle((1, 1, 114, 36), outline=ti(GOLD[2]))
    for x in range(4, 112, 6): d.rectangle((x, 2, x + 1, 3), fill=YEL if x % 12 == 4 else (255, 255, 255)); d.rectangle((x, 34, x + 1, 35), fill=(255, 255, 255) if x % 12 == 4 else YEL)
    c.put(fr, 200 - 58, 10)
    for i, k in enumerate(('reel1', 'reel2', 'reel3')): c.put(reel(SYM[st[k]]), 146 + i * 40, 14)
    # coils and sparks
    rows = {}
    for x, y in sorted(P('C')): rows.setdefault(y, []).append(x)
    runs = [(y, a, b) for y, a, b in ((11, 1, 16), (11, 19, 23), (14, 1, 5), (14, 8, 23), (17, 1, 16), (17, 19, 23))]
    for y, a, b in runs:
        xs = list(range(a, b + 1, 3)); xs[-1:] = [b] if b - xs[-1] < 2 else [xs[-1], b]
        c.shade(c.mask({(x, y) for x in range(a, b + 1)}) & (c.Y % 16 > 10) & (c.Y % 16 < 15), .7)
        for i, (p, q) in enumerate(zip(xs, xs[1:])): c.put(arc((q - p) * 16 - 6, (y * 7 + i) % 3 + (q - p) * 10), p * 16 + 11, y * 16 - 17 + 2, layer='top'); 
        for p, q in zip(xs, xs[1:]):
            m = (c.Y >= y * 16 + 8) & (c.Y < y * 16 + 12) & (c.X >= p * 16 + 14) & (c.X < q * 16 + 2); c.paint(m, STEEL[1], 'mid'); c.paint(m & (c.Y == y * 16 + 8), STEEL[3], 'mid'); c.paint(m & (c.Y == y * 16 + 11), INK, 'mid')
        for x in xs: stand(coil(), x, y, [(x, y)], sw=18)
    for k, (x, y) in CONSOLE.items(): stand(slot(SYM[st[k]]), x, y, [(x, y)], sw=22, dx=1)
    for x in (10, 14): stand(coil(True), x, 8, [(x, 8)], sw=20)
    if st['gate'] == 0: c.put(arc(52, 3), 174, 8 * 16 - 22, layer='top'); c.put(arc(52, 8), 174, 8 * 16 - 8, layer='top'); c.block(P('_'))
    # on and beside the stage
    for x in (4, 19): stand(speaker(), x, 4, [(x, 4), (x + 1, 4)], sw=30)
    stand(spot(PINK), 5, 7, [(5, 7)], sw=16); stand(spot(CYAN), 19, 7, [(19, 7)], sw=16)
    box = lambda x, y, col, w=16: stand(crate(w, 8 if w == 16 else 10, 12 if w == 16 else 14, STEEL, col), x, y, [(x + i, y) for i in range((w + 15) // 16)], sw=w + 4)
    for x, y, col, w in ((1, 4, PINK, 16), (2, 4, None, 16), (1, 5, YEL, 24), (23, 4, CYAN, 16), (22, 4, None, 16), (22, 5, YEL, 24)): box(x, y, col, w)
    for x in (2, 23): stand(plant(), x, 8, [(x, 8)], sw=18, dy=-4, dx=-4 if x == 23 else 0)
    stand(dice(), 3, 7, [(3, 7)], sw=18); c.block([(21, 7)])
    # lounge
    for x, y, k in ((4, 23, 'cards'), (18, 23, 'wheel')):
        stand(table(k), x, y, [(x + i, y + j) for i in range(3) for j in (0,)], sw=50, sh=6)
        for sx, sy in ((x - 1, y), (x + 3, y), (x, y + 1), (x + 2, y + 1)): stand(stool(), sx, sy, [(sx, sy)], sw=14, sh=3, dy=-1)
    stand(rope(3), 7, 20, [(7, 20), (8, 20), (9, 20)], sw=0); stand(rope(3), 15, 20, [(15, 20), (16, 20), (17, 20)], sw=0)
    for x, y in ((1, 21), (23, 21), (1, 25), (23, 25)): stand(plant(), x, y, [(x, y)], sw=18, dx=4 if x == 1 else -4)
    stand(dice(), 3, 25, [(3, 25)], sw=18); stand(dice(), 21, 25, [(21, 25)], sw=18)
    s = statue([STEEL[0], STEEL[1], STEEL[2], STEEL[3], STEEL[4]], [GOLD[0], GOLD[1], GOLD[2], YEL, (255, 255, 240)])
    for x in (10, 14): stand(s, x, 24, [(x, 24)], sw=20)
    doorway(c, 11, 13, 25, [ti(v) for v in GOLD], YEL)
    for x, k in ((1, 'cards'), (22, 'dice')): c.put(neon(k), x * 16 + (6 if x == 1 else -6), 12)


def plant():
    im, d = new(24, 34); G = [(24, 64, 72), (32, 104, 80), (64, 152, 88), (128, 208, 112), (208, 240, 152)]
    for a, L in ((-2.7, 11), (-2.2, 14), (-1.57, 15), (-.95, 14), (-.45, 11), (2.9, 9), (.25, 9)):
        for i in range(L * 2):
            t = i / (L * 2); x, y = 12 + math.cos(a) * L * t, 20 + math.sin(a) * L * t * 1.1 + 5 * t * t; w = 2.4 * math.sin(math.pi * min(1, t + .1)); d.line((x - w, y, x + w, y), fill=ti(G[2])); d.point((x - w, y), fill=ti(G[3])); d.point((x + w, y), fill=ti(G[1]))
    im = outline(im); d = ImageDraw.Draw(im); d.polygon([(6, 21), (17, 21), (15, 33), (8, 33)], fill=ti(GOLD[2]), outline=INK); d.line((8, 23, 9, 31), fill=ti(GOLD[4])); d.rectangle((5, 20, 18, 22), fill=ti(GOLD[3]), outline=INK); return im
