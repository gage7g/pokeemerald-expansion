"""New-game opening, clip 1: MAP_HELIX_OPENING_SEA (storm, meteor) and MAP_HELIX_OPENING_CRATER (landing, crater).
Run from the repo root; safe to run again. Draws both maps by code (our own art), cuts them into tiles + palettes, writes the
tile animations (waves, breathing glow), both scripts, and adds our entries to the shared headers.
  python3 dev_scripts/gen4/opening_crater.py            build everything
  python3 dev_scripts/gen4/opening_crater.py --show DIR the same, then play the written scripts: checks, storyboard.png, final_map.png (--gif: preview.gif)
  python3 dev_scripts/gen4/opening_crater.py --art DIR  only save the pictures (quick look while painting)"""
import json, math, os, random, re, struct, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
sys.path[:0] = ['dev_scripts/maps', 'dev_scripts/gen4']

W, H = 17, 28                                   # both maps, in blocks. The camera stays on column 8: columns 1-15 are seen
PW, PH = W * 16, H * 16
Y, X = np.mgrid[0:PH, 0:PW]
N = 8                                           # animation frames
PI2 = 2 * math.pi
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47
DITH = BAYER[Y % 4, X % 4]


def snap(a): return np.clip(np.asarray(a).round().astype(int), 0, 255) // 8 * 8
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def pick(ix, cols): return np.array(cols, float)[np.clip(np.asarray(ix).astype(int), 0, len(cols) - 1)]
def level(f, n, d=.5): return np.clip(np.floor(f * n + DITH * d + .0), 0, n - 1).astype(int)     # 0..1 -> 0..n-1, lightly dithered
def edt(m): return nd.distance_transform_edt(m)
def shift(m, dx, dy):
    o = np.zeros_like(m); h, w = m.shape[:2]
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = m[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]; return o


def noise(seed, sx, sy, shape=(PH, PW), oct=3, per=None):
    """soft value noise 0..1; sx, sy = size of the largest blobs in pixels; per: it repeats every `per` pixels both ways"""
    r = np.random.RandomState(seed); out = np.zeros(shape); tot = 0; y, x = np.mgrid[0:shape[0], 0:shape[1]]
    for o in range(oct):
        a, b = sx / 2 ** o, sy / 2 ** o; gw = int(per / a) if per else int(shape[1] / a) + 3; gh = int(per / b) if per else int(shape[0] / b) + 3
        g = r.rand(gh, gw); u, v = x / a, y / b; i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        q = (g[j % gh, i % gw] * (1 - u) + g[j % gh, (i + 1) % gw] * u) * (1 - v) + (g[(j + 1) % gh, i % gw] * (1 - u) + g[(j + 1) % gh, (i + 1) % gw] * u) * v
        out += q / 2 ** o; tot += 1 / 2 ** o
    return out / tot


# =================================================================================================== clip 1a: the sea
HZ = 106                                                    # height of the horizon
SKY = [(8, 8, 24), (16, 16, 40), (24, 24, 56), (32, 40, 72), (48, 56, 96), (72, 80, 120), (112, 120, 152)]
SEA = [(0, 0, 0), (0, 0, 16), (8, 8, 32), (8, 24, 48), (16, 40, 72), (32, 64, 96), (72, 112, 136), (152, 184, 192)]
EMB = [(64, 24, 48), (120, 40, 48), (184, 72, 40), (240, 136, 56), (248, 208, 128)]
ISLE = (164, HZ)                                            # middle of the island on the horizon


def sky():
    gap = np.exp(-((Y - HZ + 4) / 13.) ** 2) * (.45 + .55 * np.exp(-((X - ISLE[0]) / 90.) ** 2))      # pale light under the clouds
    f = .10 + .20 * smooth(20, HZ, Y) + .55 * gap
    im = pick(level(f, 7, 1.0), SKY)
    # storm clouds: three rows of heaped banks, dark bodies with a pale lower rim
    for k, (base, amp, seed, lo) in enumerate(((44, 26, 5, 2), (66, 18, 9, 1), (84, 11, 14, 1))):
        r = np.random.RandomState(seed); top = np.full(PW, 999.); bot = np.zeros(PW)
        edge = base + 5 * np.sin(np.arange(PW) / (31. - 6 * k) + seed) + 3 * np.sin(np.arange(PW) / 11. + seed * 2)
        body = Y < edge[None] if k == 0 else np.zeros((PH, PW), bool)
        puffs = []
        for i in range(-1, 16 + 6 * k):
            cx = i * (22 - 4 * k) + r.randint(-6, 6); rr = r.randint(9, 17) * (1 - .22 * k); puffs.append((cx, edge[min(max(cx, 0), PW - 1)] - rr * .35, rr))
        d = np.full((PH, PW), -9.); lx = np.zeros((PH, PW))
        for cx, cy, rr in puffs:
            q = 1 - np.hypot((X - cx) / (rr * 1.5), (Y - cy) / (rr * .8)); m = q > d; d = np.where(m, q, d); lx = np.where(m, (Y - cy) / (rr * .8), lx)
        m = (d > 0) | body
        t = np.where(d > 0, .5 + .5 * lx, .25); n = noise(seed + 40, 26, 9)
        ix = lo + np.floor(t * 2.2 + (n - .5) * 2.4 + DITH * .35).astype(int)
        rim = m & ~shift(m, 0, -1); rim2 = m & ~shift(m, 0, -2) & ~rim
        ix = np.clip(ix, 0 if k == 0 else 1, 3); im[m] = pick(ix, SKY)[m]; glow = np.exp(-((X - ISLE[0]) / 80.) ** 2) * (.35 + .3 * k) + .15
        im[rim & (glow > .2 + DITH * .2)] = SKY[4]; im[rim & (glow > .55)] = SKY[5]; im[rim2 & (glow > .5)] = SKY[4]
    # far rain under the banks
    fall = (Y > 60) & (Y < HZ) & ((X * 2 + Y) % 23 < 1) & (noise(3, 60, 200, oct=1) > .52)
    im[fall] = SKY[4]
    im[Y < 16] = SKY[0]
    return im


def waves(t):
    """tone of the sea (float) at animation step t; the pattern repeats every 128 pixels"""
    d = np.maximum(Y - HZ, 0) + 1.; z = 150. / (d + 7)                       # far away = large z
    o = np.zeros((PH, PW)); L = np.log2(np.clip(z / 1.6, 1, 8)); a = np.floor(L); fr = L - a
    def layer(k):
        s = np.zeros((PH, PW)); m = 2. ** k
        for n, kz, ph, m_t, amp in ((2, 3.1, 0, 1, 1.), (-1, 4.3, 1.7, 1, .8), (3, 5.9, 4.1, 2, .55), (-4, 7.7, 2.2, 1, .45), (1, 2.3, 5.0, 1, .8), (5, 9.7, .6, 2, .25)):
            w = PI2 * n * m * X / 128 + kz * z * 1.9 + ph - PI2 * m_t * t / N + .9 * np.sin(PI2 * m * X / 128 + z * 1.3 + ph)
            s += amp * (1 - np.abs(np.sin(w / 2)) * 1.55)                    # sharp crests, wide troughs
        return s
    # |sin(w/2)| has period 2 pi in w, so every term loops after N steps
    A = [layer(k) for k in range(5)]
    for k in range(4): o += np.where(a == k, A[k] * (1 - fr) + A[k + 1] * fr, 0)
    return o


def sea(t):
    h = waves(t); d = Y - HZ
    near = 1 - smooth(70, 158, d)                                            # the water sinks into the dark towards the bottom
    f = 3.0 + h * .95 + 1.0 * np.exp(-(d / 9.) ** 2)
    path = np.exp(-(((X - ISLE[0]) / (26. + np.maximum(d, 0) * .5)) ** 2)) * np.exp(-d / 46.)          # light of the pale gap on the water
    f = f + path * 1.5
    f = np.where(f > 5.2, 5.2 + (f - 5.2) * .75, f)
    f = f * near ** .8 + DITH * .45
    cap = (h > 1.8) & (d > 12) & (d < 104) & ~shift(h > 1.8, 0, 2)          # foam on the steepest crests
    f = np.where(cap, np.where(d < 80, 6, 5), f)
    return pick(np.clip(np.floor(f), 0, 7), SEA)


def isle(im, hit):
    """the lonely island far away; hit: after the impact it burns"""
    cx, by = ISLE; x = np.arange(PW)
    r = np.random.RandomState(12); peaks = ((-44, 6, 9), (-30, 13, 10), (-15, 21, 11), (-3, 15, 8), (9, 27, 13), (22, 18, 11), (35, 9, 12), (47, 4, 8))
    top = np.zeros(PW)
    for px, h, w in peaks: top = np.maximum(top, h * np.clip(1 - np.abs(x - cx - px) / w, 0, 1) ** .8)
    top += r.randint(0, 3, PW) * (top > 3) * .8; top[(np.abs(x - cx) < 52)] = np.maximum(top[(np.abs(x - cx) < 52)], 2)
    if hit: top = np.where(np.abs(x - cx - 8) < 13, np.minimum(top, 9 + np.abs(x - cx - 8) * .55), top)              # the summit is gone
    m = (Y > by - top[None]) & (Y <= by + 1) & (top[None] > 0)
    if hit:
        gx, gy = cx + 8, by - 9
        # smoke column that leans with the wind, lit from below
        for i in range(30):
            q = i / 29; sx, sy, rr = gx - 2 + 26 * q ** 1.6 + 3 * math.sin(i * 1.3), gy - 2 - 62 * q, 4 + 13 * q
            b = np.hypot((X - sx) / rr, (Y - sy) / (rr * .8)) < 1; lit = (np.hypot((X - sx + rr * .3), (Y - sy - rr * .3)) < rr * .75)
            tone = lambda c, e: c if q > .55 else e
            im[b & (Y < by)] = SKY[2] if q > .3 else EMB[0]; im[b & lit & (Y < by)] = SKY[3] if q > .42 else (EMB[0] if q > .22 else EMB[1])
        g = 1 - np.hypot((X - gx) / 34., (Y - gy) / 20.) + DITH * .16
        for lv, c in ((.0, (48, 32, 72)), (.25, EMB[0]), (.45, EMB[1]), (.62, EMB[2]), (.76, EMB[3]), (.88, EMB[4])):
            k = (g > lv) & (Y <= by) & ((im.sum(2) < sum(c)) | (lv > .5)); im[k] = c
    im[m] = (8, 8, 24)
    rim = m & ~shift(m, 0, 1); im[rim & (X < cx + 6 if not hit else X > -1) & ((X + Y) % 3 > 0)] = SKY[3] if not hit else EMB[1]
    if hit:
        im[rim & (np.abs(X - gx) < 16)] = EMB[3]
        for a, b_, c in ((-1, 0, EMB[3]), (-4, 3, EMB[2]), (3, 2, EMB[2]), (-9, 5, EMB[1]), (8, 4, EMB[1])):              # glowing cracks run down the slope
            for q in range(0, 8 - b_): k = int(gx + a * (1 + q * .22)) + (q % 3 == 1); im[int(gy + 1 + b_ * .4 + q), k] = c
    # dead trees on the ridge
    if not hit:
        for tx, h in ((-34, 5), (-22, 6), (19, 6), (31, 5), (-9, 5)):
            y0 = int(by - top[cx + tx]); im[y0 - h:y0 + 2, cx + tx] = (8, 8, 24); im[y0 - h + 1, cx + tx + 1] = im[y0 - h + 3, cx + tx - 1] = (8, 8, 24)
    # surf at its foot
    s = (Y >= by + 1) & (Y <= by + 2) & (np.abs(X - cx) < 55 - 5 * (Y - by)) & (noise(8, 7, 3, oct=1) > .45); im[s] = SEA[6]
    if hit:
        d = Y - by; g = np.exp(-((X - gx) / (9. + np.maximum(d, 0) * .22)) ** 2) * np.exp(-np.maximum(d, 0) / 40.) * (d > 2)
        return im, g
    return im, None


def sea_picture(t, hit):
    im = np.zeros((PH, PW, 3)); im[:] = sky(); s = sea(t); w = Y >= HZ; im[w] = s[w]
    im, g = isle(im, hit)
    if hit:
        h = waves(t); wet = w & (Y > HZ + 2); r = g * 1.5 + np.clip(h, -1.5, 2) * .30 - .12 + DITH * .06      # the fire on the wave crests only
        for lv, c in ((.42, EMB[0]), (.72, EMB[1]), (.98, EMB[2]), (1.3, EMB[3])): im[wet & (r > lv) & (g > .2)] = c
    im[Y >= 17 * 16] = 0; im[(X < 16) | (X >= 256)] = 0                     # columns 0 and 16 are never on the screen
    return im


# =================================================================================================== clip 1b: the island
CX, CY = 136, 93                                            # middle of the crater
GR = [(16, 8, 32), (32, 24, 48), (48, 40, 64), (64, 56, 80), (80, 72, 96), (104, 96, 120), (136, 128, 152), (176, 176, 192)]      # scorched ground and rock
SA = [(48, 48, 80), (72, 72, 104), (96, 96, 128), (120, 120, 144), (152, 152, 168)]                                             # beach at night
VI = [(56, 24, 80), (96, 40, 128), (152, 72, 176), (208, 120, 216), (240, 200, 248)]                                            # light of the core
CR = [(8, 24, 56), (16, 48, 72), (32, 88, 112), (72, 144, 160), (152, 208, 208), (232, 248, 248)]                               # the crystal
CH = [(16, 8, 24), (32, 24, 40), (56, 40, 56), (80, 64, 80), (112, 96, 112)]                                                    # charred wood
LA = [(88, 64, 80), (136, 96, 88), (184, 136, 96), (240, 200, 120), (248, 240, 192)]                                            # lantern light


def glowground():
    """ground colours under the core's light: [strength][tone]; neighbouring tones share colours to keep the palettes small"""
    rows = [GR]
    for k, c, tones in ((.70, 1, (0, 1, 1, 3, 4, 4, 6, 6)), (.48, 1, (1, 1, 2, 2, 4, 4, 6, 6)), (.36, 2, (1, 1, 3, 3, 3, 5, 5, 5)), (.18, 2, (2, 2, 2, 2, 5, 5, 5, 5))): rows.append([tuple(np.array(GR[t]) * k + np.array(VI[c]) * (1 - k)) for t in tones])
    return snap(np.array(rows))


GLOW = lambda: {tuple(c) for c in VI + CR} | {tuple(int(v) for v in c) for r in glowground()[1:] for c in r}
def master():
    assert not GLOW() & {tuple(c) for r in (GR, SA, CH, EMB, SEA, LA) for c in r}, 'a glowing colour is also a plain one: it would breathe everywhere'
    """every colour the island may use"""
    m = [tuple(c) for r in (GR, SA, CR, CH, EMB, SEA[1:], LA) for c in r] + sorted(GLOW()); m += [(104, 80, 104)] + [c for c in map(tuple, np.array(boat())[..., :3].reshape(-1, 3).tolist()) if sum(c)]
    return np.array(sorted(set(tuple(int(v) for v in snap(c)) for c in m)))
def settle(im):
    """nearest colour of the master list for every pixel"""
    q = snap(im).reshape(-1, 3); u, inv = np.unique(q, axis=0, return_inverse=True); M = master(); d = ((u[:, None].astype(float) - M[None]) ** 2 * np.array([2, 4, 3])).sum(2); return M[d.argmin(1)][inv.ravel()].reshape(im.shape).astype(float)


def wobble(seed, n=5, amp=.05):
    r = np.random.RandomState(seed); k = [(r.randint(2, 12), r.rand() * 6.3, r.rand()) for _ in range(n)]; t = sum(q[2] for q in k)
    return lambda a: 1 + amp * sum(w * np.sin(f * a + p) for f, p, w in k) / t * 2


def crater_masks():
    """rim: the hole; floor: its bottom; ring: the thrown-up earth around it (0..1, highest at the edge)"""
    a = np.arctan2((Y - CY) * 1.9, X - CX); w = wobble(4, 7, .055)(a)
    q = np.hypot((X - CX) / 86., (Y - CY) / 45.) / w
    f = np.hypot((X - CX) / 66., (Y - CY - 10) / 29.) / (w * .6 + .4)
    return a, q, f


def cracks(seed=7):
    """list of (points, width): from the crystal outwards, over the rim, into the land"""
    r = random.Random(seed); out = []
    for i, (ang, ln, wd) in enumerate(((-.25, 118, 3), (.35, 104, 3), (.95, 92, 2), (2.05, 100, 3), (2.75, 112, 3), (3.4, 104, 2), (4.0, 66, 2), (4.75, 58, 2), (5.45, 70, 2))):
        x, y = CX + 12 * math.cos(ang), CY + 9 + 5 * math.sin(ang); p = [(x, y)]; a = ang; run = 0
        while run < ln:
            st = r.uniform(6, 12); a = ang + r.uniform(-.75, .75) * (1 if run > 10 else .3); x += st * math.cos(a); y += st * math.sin(a) * .62; run += st; p.append((x, y))
            if r.random() < .34 and run > 22:
                b = a + r.choice((-1, 1)) * r.uniform(.7, 1.2); q = [(x, y)]
                for _ in range(r.randint(1, 3)): q.append((q[-1][0] + 8 * math.cos(b), q[-1][1] + 5 * math.sin(b))); b += r.uniform(-.5, .5)
                out.append((q, 1))
        out.append((p, wd))
    return out


def crack_mask(lines, lo=0, hi=9):
    im = Image.new('L', (PW, PH)); d = ImageDraw.Draw(im)
    for p, w in lines:
        n = len(p) - 1
        for i in range(n):
            ww = max(1, round(w * (1 - i / (n + .01)) + .3))
            if lo <= ww <= hi: d.line((*p[i], *p[i + 1]), fill=255, width=ww)
    return np.array(im) > 0


def crystal(lit):
    """the thing that fell: a cluster of dark glassy shards around one tall one with the core inside (48 x 52)"""
    w, h = 56, 54; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); t = lambda c: tuple(c) + (255,)
    k = 1 if lit else 0
    def shard(pts_l, pts_r, l, r_, edge):
        d.polygon(pts_l, fill=t(CR[l])); d.polygon(pts_r, fill=t(CR[r_])); d.line([pts_l[0], pts_l[1]], fill=t(CR[edge]))
    # back shards
    shard([(13, 14), (10, 40), (17, 44)], [(13, 14), (17, 44), (21, 40)], 2 + k, 1, 4); shard([(43, 11), (37, 42), (43, 45)], [(43, 11), (43, 45), (49, 40)], 2 + k, 1, 4)
    # the tall one: three facets
    d.polygon([(28, 1), (19, 13), (18, 40), (24, 48)], fill=t(CR[3 + k])); d.polygon([(28, 1), (24, 48), (33, 48), (35, 14)], fill=t(CR[2 + k])); d.polygon([(28, 1), (35, 14), (39, 20), (39, 40), (33, 48)], fill=t(CR[1 + k]))
    d.line([(28, 1), (19, 13), (18, 40)], fill=t(CR[5])); d.line([(28, 1), (24, 47)], fill=t(CR[4])); d.line([(28, 2), (35, 14), (33, 47)], fill=t(CR[3 + k]))
    # front shards
    shard([(6, 27), (3, 44), (10, 50)], [(6, 27), (10, 50), (16, 44)], 3 + k, 1 + k, 5); shard([(50, 25), (42, 46), (47, 51)], [(50, 25), (47, 51), (54, 44)], 3 + k, 1 + k, 5)
    shard([(20, 35), (15, 47), (21, 52)], [(20, 35), (21, 52), (27, 47)], 2 + k, 1, 4); shard([(37, 36), (32, 48), (37, 52)], [(37, 36), (37, 52), (43, 47)], 2 + k, 1, 4)
    a = np.array(im); y, x = np.mgrid[0:h, 0:w]
    # the core: a round heart of light behind the glass, with two thin strands winding around it
    q = np.hypot(x - 28.5, (y - 23.5) / 1.12); on = a[..., 3] > 0; big = 1.8 if lit else 0
    for rad, c in ((10.5 + big, VI[0]), (9 + big, VI[1]), (7.2 + big, VI[2]), (5 + big, VI[3]), (2.8 + big, VI[4])):
        a[on & (q < rad + ((x + y) % 2) * .8 - .4) & (x > 18) & (x < 39)] = t(c)
    th = np.arctan2(y - 23.5, x - 28.5); swirl = np.abs((th * 1.2732 + q * .42) % 4 - 2) < .30                          # two arms turning inwards
    a[on & swirl & (q > 3.2) & (q < 7.6 + big)] = t(VI[4]); a[on & swirl & (q >= 7.6 + big) & (q < 9.5 + big)] = t(VI[3])
    m = a[..., 3] > 0; e = nd.binary_dilation(m) & ~m; a[e] = t(CR[0] if not lit else VI[1])
    return Image.fromarray(a)


def rock(w, h, seed, ramp=GR, glow=None):
    """boulder: a few flat faces, light from the top left. glow = 'l' / 'r' / 'u' side lit by the crater"""
    r = random.Random(seed); im = Image.new('RGBA', (w, h)); y, x = np.mgrid[0:h, 0:w]; u, v = (x + .5) / w * 2 - 1, (y + .5) / h * 2 - 1
    a = np.arctan2(v, u); q = np.hypot(u, v * np.where(v > 0, 1.0, 1.0)) / (.93 * wobble(seed, 4, .06)(a)); flat = v > .72
    m = (q < 1) & ~flat; sites = [(-.45, -.55, 6), (.25, -.6, 5), (-.6, .15, 4), (.05, .1, 4), (.6, -.05, 3), (-.2, .65, 2), (.45, .55, 2)]
    sites = [(p + r.uniform(-.14, .14), o + r.uniform(-.14, .14), t) for p, o, t in sites]
    D = np.stack([np.hypot(u - p, (v - o) * 1.1) for p, o, _ in sites]); k = D.argmin(0); s = np.sort(D, 0); ix = np.array([t for *_, t in sites])[k]
    ix = np.where((s[1] - s[0] < .06) & (k != 0), ix - 1, ix); top = m & ~shift(m, 1, 1); ix = np.where(top, np.minimum(ix + 1, 7), ix)
    c = pick(ix, ramp); e = m & ~nd.binary_erosion(m); c[e & ((u > .1) | (v > .1))] = ramp[0]
    if glow:
        g = {'l': m & ~shift(m, 1, 0) & (v > -.6), 'r': m & ~shift(m, -1, 0) & (v > -.6), 'u': m & ~shift(m, 0, 1), 'd': m & ~shift(m, 0, -1)}[glow]
        c[g] = VI[2]; g2 = shift(g, {'l': 1, 'r': -1}.get(glow, 0), {'u': 1, 'd': -1}.get(glow, 0)) & m & ~g; c[g2] = VI[1]
    return Image.fromarray(np.dstack([np.uint8(c), np.uint8(m * 255)]))


def limb(size, pts, wid, seed, splinter=(False, True), ember=.0, horizontal=False):
    """charred wood along a line of points; wid: thickness at every point; splinter: torn start / end"""
    w, h = size; y, x = np.mgrid[0:h, 0:w]; x = x + .5; y = y + .5; r = np.random.RandomState(seed)
    best = np.full((h, w), 1e9); off = np.zeros((h, w)); along = np.zeros((h, w)); th = np.ones((h, w)); L = 0
    seg = list(zip(pts[:-1], pts[1:], wid[:-1], wid[1:])); tot = sum(math.dist(a, b) for a, b, *_ in seg)
    for (x0, y0), (x1, y1), w0, w1 in seg:
        ln = math.dist((x0, y0), (x1, y1)); dx, dy = (x1 - x0) / ln, (y1 - y0) / ln; t = (x - x0) * dx + (y - y0) * dy; tc = np.clip(t, -2 if L == 0 else 0, ln + (2 if L + ln >= tot - .1 else 0))
        px, py = x - (x0 + dx * tc), y - (y0 + dy * tc); d = np.hypot(px, py); s = (x - x0) * dy - (y - y0) * dx; ww = w0 + (w1 - w0) * np.clip(t / ln, 0, 1)
        m = d / ww < best / th; best = np.where(m, d, best); off = np.where(m, s, off); along = np.where(m, L + t, along); th = np.where(m, ww, th); L += ln
    u = off / th * 2                                         # -1 .. 1 across
    teeth = r.rand(64) * 9 + (np.arange(64) % 3) * 2; k = np.clip(((u + 1) * th / 2 / 1.6).astype(int), 0, 63); m = best < th / 2
    if splinter[1]: m &= along < tot - teeth[k]
    if splinter[0]: m &= along > teeth[(k + 9) % 64]
    lit = -u if not horizontal else u                        # the light side: left, or the top of a lying trunk
    ix = np.select([lit > .55, lit > .05, lit > -.5], [3, 2, 1], 0)
    vein = np.sin(u * 7 + np.sin(along / 5. + seed) * 1.1) > .72; ix = np.where(vein, np.maximum(ix - 1, 0), ix); ix = np.where((lit > .3) & (np.sin(along * 1.1 + u * 4) > .93), 4, ix)
    c = pick(ix, CH)
    if ember:
        g = noise(seed, 7, 9, (h, w), 2) > 1 - ember; c[m & g & vein] = EMB[2]; c[m & g & vein & shift(g & vein, 0, 1)] = EMB[3]
    out = nd.binary_dilation(m) & ~m; c[out] = CH[0]
    return Image.fromarray(np.dstack([np.uint8(c), np.uint8((m | out) * 255)]))


def paste(im, *parts):
    for p in parts: im.alpha_composite(p)
    return im


def trunk_tall(seed=1, ember=.4):
    """a tree the blast snapped halfway up"""
    s = (44, 62); im = Image.new('RGBA', s)
    return paste(im, limb(s, [(17, 40), (8, 33), (5, 24)], [4, 3, 2], seed + 5), limb(s, [(24, 34), (33, 27), (37, 18)], [5, 3, 2], seed + 2, ember=ember * .6),
                 limb(s, [(15, 57), (9, 60)], [5, 2], seed), limb(s, [(26, 57), (34, 60)], [5, 2], seed), limb(s, [(21, 58), (20, 40), (23, 8)], [14, 10, 9], seed, ember=ember))
def trunk_lean(seed=2, ember=.3):
    s = (56, 50); im = Image.new('RGBA', s)
    return paste(im, limb(s, [(28, 28), (30, 18), (27, 9)], [4, 3, 2], seed + 3), limb(s, [(10, 46), (4, 48)], [5, 2], seed), limb(s, [(17, 46), (24, 48)], [5, 2], seed), limb(s, [(13, 46), (18, 34), (46, 14)], [12, 10, 7], seed, ember=ember))
def stump(seed=3, ember=.4):
    s = (30, 26); im = Image.new('RGBA', s)
    return paste(im, limb(s, [(9, 21), (3, 23)], [5, 2], seed), limb(s, [(20, 21), (27, 23)], [5, 2], seed), limb(s, [(15, 22), (15, 4)], [14, 11], seed, ember=ember))
def log_(seed=4, ln=70, ember=.3):
    s = (ln, 30); im = Image.new('RGBA', s)
    return paste(im, limb(s, [(ln * .55, 14), (ln * .62, 7), (ln * .7, 3)], [4, 3, 2], seed + 1), limb(s, [(5, 20), (ln * .5, 19), (ln - 4, 15)], [12, 11, 8], seed, splinter=(True, True), ember=ember, horizontal=True))


def boat():
    """the founders' launch, seen from its side: dark hull, gold line, lit cabin, lantern on the mast"""
    w, h = 118, 76; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); t = lambda c: tuple(c) + (255,)
    K, H1, H2, H3 = GR[0], (32, 32, 56), SA[0], SA[1]; GD, GD2 = LA[2], LA[1]; C1, C2, C3, C4 = SA[2], SA[3], SA[4], (208, 208, 216)
    # hull: bow to the right
    hull = [(4, 43), (92, 43), (115, 36), (104, 58), (98, 66), (12, 66), (6, 58)]; d.polygon(hull, fill=t(H1), outline=t(K))
    d.polygon([(5, 44), (92, 44), (113, 38), (110, 45), (92, 50), (5, 50)], fill=t(H2)); d.line([(5, 44), (92, 44), (113, 38)], fill=t(H3)); d.line([(6, 52), (93, 52), (109, 47)], fill=t(GD)); d.line([(6, 53), (93, 53), (108, 48)], fill=t(GD2))
    d.polygon([(8, 61), (102, 61), (98, 66), (12, 66)], fill=t(GR[1]))
    for x in range(14, 92, 13): d.line((x, 55, x, 60), fill=t(GR[1]))
    # emblem on the bow: two crossing strands
    for k in range(0, 13):
        for s in (1, -1): im.putpixel((84 + k, int(round(57 + s * 2.3 * math.sin(k / 2.1)))), t(GD))
    # deck and rail
    for x in list(range(66, 92, 6)) + [97, 103, 108]:
        yy = 44 if x < 93 else 44 - (x - 92) * .3; d.line((x, yy - 8, x, yy - 1), fill=t(C1))
    d.line([(64, 35), (93, 35), (109, 30)], fill=t(C3)); d.line([(64, 36), (93, 36), (109, 31)], fill=t(C1))
    # cabin with the wheelhouse on top
    d.rectangle((12, 25, 62, 43), fill=t(C2), outline=t(K)); d.rectangle((13, 26, 61, 28), fill=t(C4)); d.rectangle((13, 40, 61, 42), fill=t(C1)); d.line((13, 38, 61, 38), fill=t(GD))
    for x in (17, 29, 41): d.rectangle((x, 30, x + 8, 36), fill=t(LA[3]), outline=t(K)); d.line((x + 1, 31, x + 7, 31), fill=t(LA[4])); d.line((x + 1, 35, x + 7, 35), fill=t(LA[2])); d.line((x + 4, 31, x + 4, 35), fill=t(LA[2]))
    d.rectangle((52, 29, 59, 42), fill=t(H2), outline=t(K)); d.rectangle((54, 31, 57, 34), fill=t(LA[3])); im.putpixel((58, 37), t(GD))
    d.polygon([(26, 11), (56, 11), (60, 25), (24, 25)], fill=t(C2), outline=t(K)); d.rectangle((23, 8, 58, 11), fill=t(C3), outline=t(K)); d.line((24, 9, 57, 9), fill=t(C4))
    d.polygon([(29, 14), (53, 14), (56, 21), (28, 21)], fill=t(SEA[5]), outline=t(K)); d.line([(30, 15), (52, 15)], fill=t(SEA[6])); d.line([(38, 14), (37, 21)], fill=t(K)); d.line([(46, 14), (47, 21)], fill=t(K)); d.line([(32, 19), (35, 16)], fill=t(SEA[7]))
    # funnel, mast, lantern
    d.rectangle((14, 14, 21, 25), fill=t(H2), outline=t(K)); d.rectangle((15, 17, 20, 18), fill=t(GD)); d.line((15, 15, 15, 24), fill=t(H3))
    d.line((66, 6, 66, 43), fill=t(K), width=3); d.line((66, 6, 66, 43), fill=t(C1)); d.line((58, 12, 74, 12), fill=t(C1)); d.line((66, 5, 92, 35), fill=t(H3)); d.line((66, 5, 40, 8), fill=t(H3))
    d.rectangle((71, 13, 77, 20), fill=t(LA[3]), outline=t(K)); d.rectangle((73, 14, 75, 18), fill=t(LA[4])); d.line((74, 11, 74, 13), fill=t(K))
    # life ring and a coil of rope
    d.ellipse((99, 48, 104, 53), outline=t(C3)); d.ellipse((79, 40, 87, 44), fill=t(LA[0]), outline=t(K)); d.line((80, 42, 86, 42), fill=t(LA[1]))
    return im


def shadow(im, cx, cy, rx, ry, k=.62, on=None):
    m = np.hypot((X - cx) / rx, (Y - cy) / ry) < 1
    if on is not None: m &= on
    im[m] = im[m] * k


KEEP = np.zeros((PH, PW), bool); THINGS = np.zeros((PH, PW), bool)                            # where things stand: these tiles are never simplified


def put(im, pic, x, y):
    """top left at (x, y)"""
    a = np.array(pic); h, w = a.shape[:2]; y0, x0 = max(0, -y), max(0, -x); y1, x1 = min(h, PH - y), min(w, PW - x)
    q = a[y0:y1, x0:x1]; m = q[..., 3] > 0; im[y + y0:y + y1, x + x0:x + x1][m] = q[m][:, :3]; THINGS[y + y0:y + y1, x + x0:x + x1] |= m


def shore_y(t=0):
    x = np.arange(PW); return 352 + 5 * np.sin(x / 23. + .8) + 3 * np.sin(x / 9.5) + np.where(x > 176, (x - 176) * .22, 0) - np.where(x < 60, (60 - x) * .1, 0)


BLUFF = lambda x: 268 + np.round(3.2 * np.sin(x * PI2 / 128 + 1) + 2.4 * np.abs(np.sin(x * PI2 / 85.33 + 2.6)) + 1.6 * np.sin(x * PI2 / 32 + 2 * np.sin(x * PI2 / 128)))         # upper edge of the low cliff above the beach


def island_picture(t=0, lit=False):
    im = np.zeros((PH, PW, 3)); a, q, f = crater_masks(); n1, n2 = noise(21, 32, 16, per=64), noise(22, 8, 4, oct=2, per=64)
    lines = cracks(); C3_, C1_ = crack_mask(lines, 2), crack_mask(lines); far = np.hypot((X - CX) / 1., (Y - CY - 8) * 1.6)
    # ---- light of the core: strongest at the crystal, thrown over the rim, and along the cracks
    dc = edt(~C1_); e = np.clip(1.15 - far / 74., 0, 1) * (1.0 if lit else .78) + np.clip(1 - dc / 5.5, 0, 1) * .42 * np.clip(1.5 - far / 105., 0, 1) * (q < 1.12)
    # ---- scorched ground: rays of blown earth away from the crater
    ray = .5 + .5 * np.sin(a * 13 + 2.2 * np.sin(a * 5 + 1) + n1 * 2.4); burn = np.clip((q - 1) / 1.9, 0, 1)
    near = np.clip(1 - (q - 1.15) / .42, 0, 1); g = 3.0 + (n1 - .5) * 3.0 + (n2 - .5) * 1.1 + near * ((ray - .55) * 1.7 - .55)
    r = np.random.RandomState(3)
    for _ in range(330):                                                     # ash flakes and gravel
        if _ > 45: break
        x, y, k, v = r.randint(0, 60), r.randint(0, 64), r.randint(1, 4), r.choice((-1.6, 1.5)); g[y::64, :][:, np.isin(np.arange(PW) % 64, range(x, x + k))] += v
    ix = np.clip(np.floor(g + DITH * .32), 1, 5).astype(int)
    trail = np.round(np.exp(-((X - 136 - 3 * np.sin(Y * PI2 / 64)) / 16.) ** 2) * 4) / 4 * (Y > 144); ix = np.where(Y > 140, np.clip(np.floor(g + DITH * .32 + trail * 1.7), 1, 5).astype(int), ix)
    streak = (np.sin(a * 47 + 3 * np.sin(a * 6)) > .93) & (q > 1.35) & (q < 1.5 + n1 * .45) & (n2 > .42 + .10 * (q - 1.35)) & (Y > 60); ix = np.where(streak, np.maximum(ix - 1, 1), ix)                                # soot thrown outwards
    col = pick(ix, GR); lv = np.where(e > .04, level(np.clip(e * .85 + (n2 - .5) * .12, 0, .999), 5, .16), 0)
    glowground_ = glowground()
    im[:] = glowground_[np.minimum(lv, 2), ix]
    # ---- the raised ring
    ring = (q >= 1) & (q < 1.22 + .05 * np.sin(a * 9)); lip = (q >= 1) & (q < 1.055); up = np.sin(a)          # -1 far side, 1 near side
    n3 = noise(23, 13, 9, oct=2); k = np.clip(3.9 + (q < 1.12) * .8 - (q > 1.17) * 1.3 - np.cos(a) * 1.0 + (n3 - .5) * 4.2 + (n2 - .5) * 1.2, 1, 6).astype(int); im[ring] = glowground_[np.where(q + (n3 - .5) * .10 < 1.085, 1, 0), k][ring]
    out = (q >= 1.2 + .05 * np.sin(a * 9)) & (q < 1.27 + .05 * np.sin(a * 9)) & (Y > CY - 20); im[out] = im[out] * .68
    # ---- the wall inside: layers of earth that step down to the floor
    hole = q < 1; wall = hole & (f >= 1); depth = np.clip((1 - q) / np.maximum((1 - q) + np.maximum(f - 1, 0) * .7, .01), 0, 1)
    st = np.floor(depth * 4 + (n2 - .5) * .7 + .35 * np.sin(a * 21)).astype(int); far_side = np.clip(-up, 0, 1); beam = np.exp(-((X - CX) / 46.) ** 2)
    k = np.clip(2 + st * .5 + far_side * 1.6 + (np.sin(a * 34 + n1 * 5) > .3) * .8, 1, 6).astype(int); gl = np.clip(np.floor(.35 + depth * 1.1 + far_side * 1.5 * beam + beam * .5 + (n2 - .5) * .7 + DITH * .5 + (.9 if lit else 0)), 0, 4).astype(int)
    im[wall] = glowground_[gl, k][wall]
    edge = wall & (st != shift(st, 0, 1)) & (st > 0); im[edge] = im[edge] * .72
    im[hole & (q > .965)] = GR[1]; im[lip & (up > .1)] = glowground_[1, 5]; im[lip & (up <= .1)] = glowground_[1, 6]; bright = lip & (np.abs(X - CX) < 58) & (up < 0); im[bright] = glowground_[3, 6]
    # ---- the floor
    fl = hole & (f < 1); lvf = np.clip(1.6 + (1.25 - np.hypot((X - CX) / 50., (Y - CY - 11) / 21.)) * 2.7 + (n2 - .5) * 1.3 - .9 + DITH * .5 + (1.0 if lit else 0), 0, 4).astype(int); k = np.clip(2.2 + (n1 - .4) * 3 + (n2 - .5) * 1.5, 1, 5).astype(int)
    rp = np.hypot((X - CX) / 31., (Y - CY - 25) / 21.); pool = 4.1 - rp * 3.3 + (n2 - .5) * 1.5 + DITH * .75; gp = np.clip(np.floor(pool), 0, 3).astype(int); lvf = np.where(gp > 1, np.maximum(lvf, gp), lvf)
    k = np.where(gp > 1, np.clip(np.floor(3.6 + (n2 - .5) * 5 + (1 - rp) * 1.5), 2, 6).astype(int), k)
    im[fl] = glowground_[lvf, k][fl]; im[fl & (f > .93)] = im[fl & (f > .93)] * .7
    # ---- the slide: earth broke away here, the way down (people walk in)
    tt = (Y - CY - 30) / 26.; half = 10 + 9 * np.clip(tt, 0, 1) ** 1.5 + 2.6 * np.sin(Y / 3.3) * np.sin(X / 9.) + (n2 - .5) * 5
    sl = (np.abs(X - CX) < half) & (tt > 0) & (tt < .97 + (n2 - .5) * .3 - .16 * ((X - CX) / 18.) ** 2)
    k = np.clip(3.0 + tt * .9 + (n3 - .5) * 3.4 + (n2 - .5) * 2.2, 1, 6).astype(int); KEEP[sl] = True; im[sl] = glowground_[gp, np.clip(np.floor(3.3 + (n2 - .5) * 6 + tt * .8), 1, 6).astype(int)][sl]
    se = sl & ~(shift(sl, 1, 0) & shift(sl, -1, 0)) & (tt < .72); im[se] = GR[1]
    # ---- glowing cracks
    vis = Y < 262; rimcut = ~(wall & (up > .35)); c1 = C1_ & vis & rimcut; dark = nd.binary_dilation(C3_, iterations=1) & vis & rimcut & ~C1_
    THINGS[c1] = True; im[dark] = GR[0]; fade = far + (n2 - .5) * 20
    im[c1] = VI[1]; im[c1 & (fade < 118)] = VI[2]; im[c1 & (fade < (100 if lit else 84))] = VI[3]; core = C3_ & nd.binary_erosion(C3_ | shift(C3_, 0, 1)) & c1; im[core & (fade < (92 if lit else 66))] = VI[4]
    # ---- the low cliff and the beach
    x = np.arange(PW); top = BLUFF(x); hgt = 24; way = np.abs(X - 136 - 3 * np.sin(Y / 9.)) < 21; yb = Y - top[None]
    sand = Y >= top[None] + hgt; ns = noise(31, 32, 16, per=64); s_ = np.clip(1.6 + (ns - .5) * 2.6 + (n2 - .5) * 1.2 + DITH * .4, 0, 3).astype(int); im[sand] = pick(s_, SA)[sand]
    for _ in range(9):
        xx, yy, k = r.randint(0, 61), r.randint(0, 32), r.randint(1, 3); m = sand & (Y % 32 == yy) & (X % 64 >= xx) & (X % 64 < xx + k); im[m] = SA[r.choice((0, 3, 4))]
    face = (yb >= 0) & (yb < hgt) & ~way; fx = (X + 5 * np.sin(X * PI2 / 128 * 3) + (yb // 9) * 3) % 128; fc = np.searchsorted([0, 9, 21, 28, 41, 52, 60, 74, 83, 97, 105, 118], fx, side='right') - 1; col_ = np.array([.9, -.6, .3, -1.1, .8, -.2, -.9, 1., -.4, .5, -1.2, .1])[fc]; fe = fc != shift(fc, 1, 0); fe2 = fc != shift(fc, -1, 0); ledge = (yb == 9 + (fc * 5) % 7) & (fc % 3 != 1); k = np.clip(4.1 - yb / 10. + col_ * 1.25 + fe * 1.1 - fe2 * 1.6 - ledge * 1.5 + shift(ledge, 0, 1) * .9 + DITH * .3, 0, 6).astype(int); im[face] = pick(k, GR)[face]
    im[(yb >= 0) & (yb < 2) & ~way] = GR[6]; im[(yb >= -1) & (yb < 0) & ~way] = GR[5]; im[(yb >= 2) & (yb < 3) & ~way] = GR[1]; im[(yb >= hgt) & (yb < hgt + 4) & ~way] *= .66; im[(yb >= hgt - 1) & (yb < hgt) & ~way] = GR[0]
    # the way up: worn steps between the rocks
    ys = Y - 266 - np.round(1.6 * np.sin(X / 8. + (Y // 7) * 2)).astype(int); wy = way & (ys >= -3) & (ys < 33); ph = (ys + 3) % 7; k = np.where(ph < 1, 6, np.where(ph < 5, 4 + (n2 > .5), 2)); im[wy] = pick(k, GR)[wy]
    we = way & ~(shift(way, 2, 0) & shift(way, -2, 0)) & (ys >= 0) & (ys < 27); im[we] = GR[1]
    # ---- the sea at the shore
    sy = shore_y()[None]; wash = 2.2 * math.sin(PI2 * t / N) ; d = Y - sy - wash; wet = (Y - sy > -7) & (d < 0); im[wet] = pick(np.clip(s_ - 1, 0, 1), SA)[wet]
    w = d >= 0; h = np.zeros((PH, PW))
    for nn, ky, ph0, mt, amp in ((2, 2, 0, 1, 1), (-1, 3, 1.7, 1, .8), (3, 4, 4, 1, .6), (-4, 5, 2, 1, .5)): h += amp * (1 - 1.55 * np.abs(np.sin((PI2 * (nn * X + ky * Y) / 64 + ph0 - PI2 * mt * t / N + .8 * np.sin(PI2 * (X + Y) / 64)) / 2)))
    k = np.clip(3.35 + h * .42 + 1.0 * np.exp(-d / 9.) * (d < 24) + DITH * .3, 2, 5).astype(int); cr_ = h > .95; k = np.where(cr_ & ~shift(cr_, 0, 1), 5, k); im[w] = pick(k, SEA)[w]
    fo = 1.6 + 1.2 * np.sin(X / 7. + 2 * math.sin(PI2 * t / N)); im[w & (d < fo)] = SEA[7]; im[w & (d >= fo) & (d < fo + 2)] = SEA[6]; l2 = np.abs(d - 9 - 2 * np.sin(X / 11. + PI2 * t / N) - 1.5 * math.sin(PI2 * t / N + 1)); im[w & (l2 < .8) & (np.sin(X / 9. + 1) > -.3)] = SEA[6]
    return im


BX, BY = 14, 316                                            # the boat's top left
def lantern(im):
    """warm light on the sand and the water around the boat"""
    n = noise(41, 9, 6, oct=2); sand = Y < shore_y()[None] - 1; low = Y > BLUFF(np.arange(PW))[None] + 24
    d = np.hypot((X - 126) / 56., (Y - 341) / 23.) + (n - .5) * .16 + DITH * .10
    b = im.sum(2) / 3
    for lv, c, k in ((1., LA[0], .35), (.72, LA[1], .42), (.42, LA[2], .42)):
        m = sand & low & (d < lv); im[m] = snap(im[m] * (1 - k) + np.array(c) * k)
    return im


def moor(im, t):
    pic = boat(); x = np.arange(PW); wl = BY + 63 + (1 if math.sin(PI2 * t / N) > .3 else 0)
    put(im, pic.crop((0, 0, pic.width, 63)), BX, BY)
    s = np.abs(X - BX - 54); foam = (Y >= BY + 62) & (Y < BY + 65) & (X > BX + 9) & (X < BX + 104); im[foam] = SEA[1]; im[foam & (Y == wl) & (np.sin(X / 5. + PI2 * t / N) > -.4)] = SEA[6]
    for wx in (21, 33, 45, 74):                              # windows and lantern in the water
        for q in range(4, 20):
            if (q + t // 2 + wx) % 4 < 2: k = int(round(1.5 * math.sin(q * 1.3 + PI2 * t / N))); im[BY + 62 + q, BX + wx - 2 + k:BX + wx + 3 + k - q // 7] = LA[2] if q < 9 else LA[1] if q < 15 else LA[0]
    g = Image.new('RGBA', (52, 24)); d = ImageDraw.Draw(g)                   # gangplank with its two ropes
    d.polygon([(2, 18), (45, 3), (50, 7), (6, 23)], fill=LA[0] + (255,), outline=GR[0] + (255,))
    for i in range(1, 8): d.line((2 + i * 5.4 + 1, 17 - i * 1.88, 6 + i * 5.4, 21.5 - i * 1.88), fill=GR[1] + (255,))
    d.line([(3, 18), (45, 3)], fill=LA[1] + (255,))
    put(im, g, BX + 92, BY + 19)
    return im


def props(im, t=0, lit=False):
    a, q, f = crater_masks(); lantern(im)
    # the crystal, half sunk into the floor
    shadow(im, CX, CY + 13, 27, 5, .74); put(im, crystal(lit), CX - 28, CY - 37)
    r = random.Random(5)
    for i in range(13):                                                      # clods around its foot
        an = i / 13 * PI2; x, y = CX + 27 * math.cos(an), CY + 13 + 6 * math.sin(an)
        if math.sin(an) > -.3 and not (math.sin(an) > 0 and abs(x - CX) < 14): s = r.choice((6, 7, 9)); put(im, rock(s, s - 1, 60 + i, glow='u'), int(x - s / 2), int(y - s / 2))
    for i, (x, y, z) in enumerate(((115, 128, 9), (121, 134, 7), (112, 137, 6), (154, 127, 8), (160, 124, 6), (150, 132, 5))): put(im, rock(z + 2, z, 80 + i, glow='u' if y < 133 else None), x - z // 2, y - z // 2)
    def stand(pic, x, y, rx, ry=5, dx=4):
        """picture with the middle of its foot on (x, y)"""
        shadow(im, x + dx, y - 1, rx, ry); put(im, pic, x - pic.width // 2, y - pic.height + 2)
    # behind the crater
    stand(trunk_tall(1), 40, 58, 15); stand(trunk_lean(2), 226, 52, 20); stand(rock(34, 24, 11, glow='d'), 74, 40, 18); stand(rock(22, 16, 12, glow='d'), 100, 34, 12); stand(stump(23), 190, 38, 14); stand(rock(28, 20, 13, glow='d'), 168, 30, 15)
    # beside it
    stand(rock(30, 24, 14, glow='r'), 28, 104, 17); stand(rock(18, 14, 15, glow='r'), 46, 112, 10); stand(rock(32, 26, 16, glow='l'), 246, 116, 18); stand(rock(16, 12, 17, glow='l'), 230, 124, 9); stand(stump(6), 34, 148, 14)
    # the slope between crater and beach
    stand(log_(4, 74), 62, 176, 32, 4, 2); stand(trunk_tall(8, .5), 232, 216, 15); stand(rock(26, 20, 18), 204, 200, 14); stand(rock(16, 12, 19), 248, 226, 9); stand(trunk_tall(12, .25), 36, 250, 15); stand(rock(20, 15, 31), 88, 206, 11); stand(rock(11, 8, 32), 104, 212, 6); stand(rock(30, 22, 20), 66, 256, 16)
    stand(stump(9, .5), 200, 250, 14); stand(rock(20, 15, 21), 236, 252, 11); stand(log_(14, 58, .45), 225, 158, 25, 4, 2)
    # beach and sea
    stand(rock(34, 26, 22), 228, 318, 18); stand(rock(20, 15, 23), 204, 322, 11); stand(rock(14, 10, 24), 60, 312, 8); stand(log_(21, 50, 0), 216, 346, 22, 3, 2); stand(rock(24, 18, 27), 26, 318, 13)
    moor(im, t); im[(X < 16) | (X >= 256) | (Y >= 416)] = 0
    return im


def island(t=0, lit=False): return settle(props(island_picture(t, lit), t, lit))


# =================================================================================================== pictures -> tiles
import gymkit, shmap



def breathe(k):
    """colours of the core's light: 0-7 breathing (0 as painted, 7 dimmest), 8-15 flaring up -> function on a glow colour"""
    def go(c):
        c = np.array(c, float)
        if k < 8: q = (1 - math.cos(math.pi * k / 7)) / 2; c = c * (1 - .26 * q) + np.array((-6, -10, -2)) * q
        else: q = (k - 7) / 8; c = c + (np.minimum(c * 1.6 + np.array((40, 16, 40)), 255) - c) * q
        return tuple(int(v) for v in snap(c))
    return go


class Pack:
    """pics[state][frame]: pictures of the whole map. Finds the 8x8 tiles, packs palettes, puts moving tiles first, writes both tile sets,
    the frames of the moving tiles and the list of glowing palette entries. glow: colours that breathe."""
    def __init__(self, name, pics, glow=(), beh=None, room=0, keep=None):
        self.name = name; self.S = S = [[snap(p).astype(np.int64) for p in st] for st in pics]; beh = {} if beh is None else beh
        enc = [[(p[..., 0] << 16 | p[..., 1] << 8 | p[..., 2]) + 1 for p in st] for st in S]
        self.glow = {(c[0] << 16 | c[1] << 8 | c[2]) + 1 for c in map(tuple, snap(list(glow)).tolist())} if len(glow) else set()
        cut = lambda st, x, y: tuple(e[y:y + 8, x:x + 8] for e in enc[st])
        cells = {(st, x, y): cut(st, x * 8, y * 8) for st in range(len(S)) for y in range(H * 2) for x in range(W * 2)}
        if room: cells = self.thin(cells, room, keep)
        use = {}
        for q in cells.values():
            for c, n in zip(*np.unique(np.stack(q), return_counts=True)): use[int(c)] = use.get(int(c), 0) + int(n)
        sets0 = {frozenset(np.unique(np.stack(q)).tolist()) for q in cells.values()}
        rgb = lambda c: np.array([(c - 1) >> 16, (c - 1) >> 8 & 255, (c - 1) & 255]); self.rgb = rgb
        sets = [q for q in sets0 if not any(q < t for t in sets0)]; pals = None if max(map(len, sets)) > 15 else gymkit.TileSet._bins(sets); self.worst = 0; lut = None
        if pals is None: pals, lut = self.fit(cells, use)
        self.pals = [sorted(q) for q in pals] + [[] for _ in range(13 - len(pals))]
        moving, still, known, ent = [], [np.zeros((1, 8, 8), np.uint8)], {}, {}
        for key, q in cells.items():
            a = np.stack(q)
            if (a == a[:1]).all(): a = a[:1]
            v = a if lut is None else lut(a); cs = set(v.ravel().tolist()); hit = None
            for n, pal in enumerate(self.pals):
                if not cs <= set(pal): continue
                ix = np.vectorize({c: i + 1 for i, c in enumerate(pal)}.get)(v).astype(np.uint8)
                if ix.tobytes() in known: hit = known[ix.tobytes()], n; break
                hit = hit or (None, n, ix)
            if hit[0] is None:
                _, n, ix = hit; lst = moving if len(ix) > 1 else still; ref = (len(ix) > 1, len(lst)); lst.append(ix); hit = ((ref, 0), n)
                for f in range(4): g = ix[:, :, ::-1] if f & 1 else ix; g = g[:, ::-1] if f & 2 else g; known.setdefault(g.tobytes(), (ref, f))
            ent[key] = hit
        self.nm = len(moving); num = lambda r: (r[1] + 1) if r[0] else (0 if r[1] == 0 else r[1] + self.nm)          # tile 0 stays empty, then the moving ones
        self.moving = moving; self.tiles = [np.zeros((8, 8), np.uint8)] + [m[0] for m in moving] + [t[0] for t in still[1:]]
        metas, self.meta, self.attr = {}, [(0,) * 8], [1 << 29]; self.block = {}
        for st in range(len(S)):
            for y in range(H):
                for x in range(W):
                    e = tuple(num(r) | f << 10 | n << 12 for (r, f), n in (ent[st, x * 2 + i, y * 2 + j] for j in (0, 1) for i in (0, 1)))
                    m = e + (0,) * 4, beh.get((x, y), 0) | 1 << 29
                    if m not in metas: metas[m] = len(self.meta); self.meta.append(m[0]); self.attr.append(m[1])
                    self.block[st, x, y] = metas[m]
        self.change = [(x, y) for y in range(H) for x in range(W) if len(S) > 1 and self.block[0, x, y] != self.block[1, x, y]]
        self.stats = '%s: %d tiles of 1024 (%d moving), %d blocks, %d palettes, %d colours (mean error %.2f), %d blocks change' % (name, len(self.tiles), self.nm, len(self.meta), len(pals), len(use), self.worst, len(self.change))
        print(self.stats); assert len(self.tiles) <= 1024 and len(self.meta) <= 1024 and self.nm < 639, 'too much for one map'

    def fit(self, cells, use):
        """13 palettes of 15 chosen like k-means: every tile takes the palette that shows it best, every palette the colours its tiles need most"""
        cols = sorted(use); at = {c: i for i, c in enumerate(cols)}; C = np.array([self.rgb(c) for c in cols], float); G = np.array([c in self.glow for c in cols])
        D = ((C[:, None] - C[None]) ** 2 * np.array([2, 4, 3])).sum(2) + 90000. * (G[:, None] != G[None])
        rows = {}
        for q in cells.values():
            a = np.stack(q); a = a[:1] if (a == a[:1]).all() else a; rows.setdefault(a.tobytes(), a)
        A = np.zeros((len(rows), len(cols)))
        for r, a in enumerate(rows.values()):
            for c, n in zip(*np.unique(a, return_counts=True)): A[r, at[int(c)]] = (n / len(a)) ** .75
            if len(np.unique(a)) > 9: A[r] *= 2.                             # busy tiles (boat, crystal) matter most
        best = None
        for seed in range(6):
            rs = np.random.RandomState(seed); P = [list(np.argsort(-A[r])[:15]) for r in rs.choice(len(A), 13, replace=False)]; old = None
            for _ in range(40):
                cost = np.stack([A @ D[:, p].min(1) for p in P], 1); who = cost.argmin(1); tot = cost.min(1).sum()
                if old is not None and tot > old * .9995: break
                old = tot
                for k in range(13):
                    w = A[who == k].sum(0)
                    if not w.any(): P[k] = list(np.argsort(-A[cost.min(1).argmax()])[:15]); continue
                    pick_, cur = [], np.full(len(cols), 3e4)
                    for _i in range(15):
                        gain = (w[:, None] * np.maximum(cur[:, None] - D, 0)).sum(0); b = int(gain.argmax())
                        if gain[b] <= 0: break
                        pick_.append(b); cur = np.minimum(cur, D[:, b])
                    P[k] = pick_
            if best is None or tot < best[0]: best = tot, [list(p) for p in P]
        P = best[1]; self.worst = best[0] ** .5 / len(A); near = [np.array(p)[D[:, p].argmin(1)] for p in P]; carr = np.array(cols); idx = np.vectorize(at.get)
        def lut(a):
            v = np.zeros(len(cols)); cs, n = np.unique(a, return_counts=True)
            for c, m in zip(cs, n): v[at[int(c)]] = (m / len(a)) ** .75
            k = int(np.argmin([v @ D[:, p].min(1) for p in P])); return carr[near[k][idx(a)]]
        return [[cols[i] for i in p] for p in P], lut

    @staticmethod
    def thin(cells, room, keep):
        """too many different still tiles: let the most alike ones (gravel, ash, sand) become one"""
        still = {}
        for k, q in cells.items():
            if all((a == q[0]).all() for a in q[1:]): still.setdefault(q[0].tobytes(), []).append(k)
        other = len({b''.join(a.tobytes() for a in q) for q in cells.values()}) - len(still); keys = list(still); T = np.stack([np.frombuffer(k, np.int64).reshape(8, 8) for k in keys])
        rgb = np.stack([(T - 1) >> 16, (T - 1) >> 8 & 255, (T - 1) & 255], 1).astype(float) * np.sqrt(np.array([2, 4, 3]))[None, :, None, None]
        blur = nd.uniform_filter(rgb, (0, 0, 3, 3), mode='nearest'); edge = np.concatenate([rgb[:, :, 0], rgb[:, :, 7], rgb[:, :, :, 0], rgb[:, :, :, 7]], 2)             # borders count more: no seams
        V = np.concatenate([blur.reshape(len(T), -1), rgb.reshape(len(T), -1) * .55, edge.reshape(len(T), -1) * .8], 1); zone = np.array([0 if still[k][0][2] < 32 else 1 if still[k][0][2] < 37 else 2 for k in keys]); V = np.concatenate([V, np.eye(3)[zone] * 9000.], 1); q = (V ** 2).sum(1); D = q[:, None] + q[None] - 2 * V @ V.T; np.fill_diagonal(D, 1e18)
        U = np.array([len(still[k]) for k in keys], float); D *= np.minimum(U[:, None], U[None]) ** .5; alive = len(keys); to = {}; last = 0; own = np.array([any(keep[y * 8:y * 8 + 8, x * 8:x * 8 + 8].any() for _, x, y in still[k]) for k in keys]); D[own] = D[:, own] = 1e18
        while alive + other > room:
            i, j = np.unravel_index(D.argmin(), D.shape); a, b = (i, j) if U[i] <= U[j] else (j, i); last = D[i, j]; D[a] = D[:, a] = 1e18; to[a] = b; U[b] += U[a]; alive -= 1
        for a in to:
            b = a
            while b in to: b = to[b]
            for k in still[keys[a]]: cells[k] = (T[b],) * len(cells[k])
        print('   %d of %d still tiles replaced by a close one (largest difference %.0f)' % (len(to), len(keys), (last / 128) ** .5)); return cells

    def picture(self, st=0, t=0, glow=0):
        """the map as the game will show it (from the packed data)"""
        out = np.zeros((PH, PW, 3)); pal = np.zeros((16, 16, 3)); go = breathe(glow)
        for n, q in enumerate(self.pals):
            for i, c in enumerate(q): pal[n, i + 1] = go(self.rgb(c)) if c in self.glow and glow else self.rgb(c)
        for (s_, x, y), m in self.block.items():
            if s_ != st: continue
            for k, e in enumerate(self.meta[m][:4]):
                i = e & 1023; a = self.moving[i - 1][t % N] if 0 < i <= self.nm else self.tiles[i]
                a = a[:, ::-1] if e & 0x400 else a; a = a[::-1] if e & 0x800 else a; out[y * 16 + k // 2 * 8:y * 16 + k // 2 * 8 + 8, x * 16 + k % 2 * 8:x * 16 + k % 2 * 8 + 8] = pal[e >> 12][a]
        return out

    def write(self, folder):
        snake = lambda q: re.sub(r'(?<!^)(?=[A-Z])', '_', q).lower(); n = self.name
        dirs = 'data/tilesets/primary/' + snake(n), 'data/tilesets/secondary/' + snake(n + 'Two')
        def png(ts, path):
            ts = list(ts) + [np.zeros((8, 8), np.uint8)] * (-len(ts) % 16); a = np.zeros((len(ts) // 2, 128), np.uint8)
            for i, q in enumerate(ts): a[i // 16 * 8:i // 16 * 8 + 8, i % 16 * 8:i % 16 * 8 + 8] = q
            im = Image.new('P', (128, a.shape[0])); im.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); im.frombytes(a.tobytes()); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, bits=4)
        for d, a, b in ((dirs[0], 0, 640), (dirs[1], 640, 1024)):
            png(self.tiles[a:b] or [np.zeros((8, 8), np.uint8)], d + '/tiles.png'); os.makedirs(d + '/palettes', exist_ok=True)
            M, A = self.meta[a:b] or [(0,) * 8], self.attr[a:b] or [0]
            open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in M)); open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % len(A), *A))
            for i in range(16):
                cols = [(0, 0, 0)] + [tuple(int(v) for v in self.rgb(c)) for c in (self.pals[i] if i < 13 else [])]; cols += [(0, 0, 0)] * (16 - len(cols))
                open('%s/palettes/%02d.pal' % (d, i), 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))
        for t in range(N): png([m[t] for m in self.moving], '%s/anim/%d.png' % (dirs[0], t))
        self.dir = dirs[0]; gymkit.register(n, dirs)
        h = open('src/data/tilesets/headers.h', newline='').read(); i = h.index('const struct Tileset gTileset_%s =' % n); j = h.index('};', i)
        g = h[:i] + re.sub(r'\.callback = \w+', '.callback = InitTilesetAnim_' + n, h[i:j]) + h[j:]
        if g != h: open('src/data/tilesets/headers.h', 'w', newline='').write(g)
        d = 'data/layouts/' + folder; os.makedirs(d, exist_ok=True)
        b = np.array([[self.block[0, x, y] | 3 << 12 for x in range(W)] for y in range(H)]); b.astype('<u2').tofile(d + '/map.bin'); np.array([self.block[0, 0, H - 1] | 0x3400] * 4).astype('<u2').tofile(d + '/border.bin')

    def swap(self, label, st):
        """script part: put state st on the map"""
        return '%s::\n' % label + ''.join('\tsetmetatile %d, %d, 0x%X, FALSE\n' % (x, y, self.block[st, x, y]) for x, y in self.change) + '\tspecial DrawWholeMapView\n\treturn\n'

    def glowrows(self):
        rows = []
        for n, q in enumerate(self.pals):
            for i, c in enumerate(q):
                if c in self.glow:
                    v = [breathe(k)(self.rgb(c)) for k in range(16)]; rows.append((n * 16 + i + 1, [(r >> 3) | (g >> 3) << 5 | (b >> 3) << 10 for r, g, b in v]))
        return rows


def view(im, cx, cy):
    """what the screen shows with the camera on block (cx, cy)"""
    x, y = (cx - 7) * 16, cy * 16 - 72
    return im[y:y + 160, x:x + 240]


def save(a, path, k=3): Image.fromarray(np.uint8(snap(a))).resize((a.shape[1] * k, a.shape[0] * k), 0).save(path)


def build_art():
    sea_ = Pack('OpeningSea', [[sea_picture(t, h) for t in range(N)] for h in (False, True)])
    pics = [island(t) for t in range(N)]; land = Pack('OpeningCrater', [pics], glow=GLOW(), beh={(x, y): 0x21 for x in range(W) for y in range(19, 21)}, room=1015, keep=THINGS | KEEP)
    return sea_, land


# =================================================================================================== scripts
def moves(*w):
    """'walk_up*3' ... -> lines of a movement list"""
    out = []
    for q in w: n, _, k = q.partition('*'); out += [n] * int(k or 1)
    return out


SEA_START, SEA_END, LAND, RIM, LAST = 22, 6, 20, 7, 5           # block rows the camera stands on
MOVES = dict(
    Sea_CameraRise=moves('walk_up*4', 'walk_slow_up*12'),
    Sea_CameraBack=moves('walk_faster_down*16'),
    Crater_CameraFollow=moves('walk_slow_up*13'),
    Crater_CameraToCrystal=moves('walk_slow_up*2'),
    Crater_CameraBack=moves('walk_faster_down*15'),
    # Gene cannot wait: ahead, back over the shoulder, ahead again
    Crater_GeneRunsAhead=moves('walk_fast_up*5', 'walk_in_place_faster_down', 'delay_16*7', 'walk_fast_up*3', 'walk_in_place_faster_down', 'delay_16*8', 'walk_fast_up*3', 'face_up', 'delay_16*4', 'walk_fast_right*2', 'face_up'),
    # Locus lets the device lead: reads it, walks, stops, reads again
    Crater_LocusFollowsSignal=moves('delay_16*2', 'walk_in_place_down', 'delay_16*3', 'walk_left', 'walk_up*4', 'face_down', 'delay_16*3', 'walk_up*2', 'face_left', 'delay_16*4', 'walk_up*3', 'walk_left', 'delay_16*2', 'walk_left', 'walk_up*2', 'walk_left*3', 'face_up'),
    # Codon watches the sea and the boat before he comes
    Crater_CodonLooksAround=moves('walk_in_place_down', 'delay_16*4', 'walk_in_place_left', 'delay_16*4', 'walk_in_place_right', 'delay_16*3', 'walk_up*6', 'face_right', 'delay_16*3', 'walk_up*5', 'walk_left', 'walk_up', 'face_up'),
    # Octavian does not hurry and does not stop
    Crater_OctavianWalks=moves('walk_slow_left', 'walk_slow_up*13'),
    Crater_RecoilLeft=moves('face_up', 'lock_facing_direction', 'walk_fast_left', 'unlock_facing_direction'),
    Crater_RecoilRight=moves('face_up', 'lock_facing_direction', 'walk_fast_right', 'unlock_facing_direction'),
    Crater_OctavianCloser=moves('walk_slow_up'),
    Crater_OctavianTurns=moves('walk_in_place_faster_down'),
    Crater_GeneLeaves=moves('walk_left*2', 'walk_down*5'),
    Crater_LocusLeaves=moves('delay_16*3', 'walk_right*4', 'walk_down*5'),
    Crater_CodonLeaves=moves('delay_16', 'walk_right*2', 'walk_down*6'),
    Crater_OctavianLeaves=moves('walk_in_place_faster_up', 'delay_16*5', 'walk_down*7'),
)
PEOPLE = {'OCTAVIAN': (9, 20, 'UP'), 'CODON': (7, 20, 'UP'), 'GENE': (8, 19, 'UP'), 'LOCUS': (10, 19, 'DOWN')}
TEXT = dict(
    YearsAgo=['Years ago…', 'On a lonely island, far out in\nthe Azura Sea…'],
    Smoke=['Before the smoke had cleared,\nsomeone came for it.'],
    Locus1=['LOCUS: The readings are off the\ncharts, sir. This is the place.'],
    Gene1=['GENE: It\'s a crystal…\nAnd something inside is moving!'],
    Codon1=['CODON: It fell from space, and it\'s\nnot even cracked. Careful.'],
    Codon2=['CODON: Octavian! Get back!'],
    Gene2=['GENE: Did you feel that?\nIt\'s… alive.'],
    Octavian1=['OCTAVIAN: Then it belongs to us.'],
    Octavian2=['OCTAVIAN: Take it to the lab.\nQuietly.'],
    Later=['Some time later…'])
def say(*k): return ''.join('\tmsgbox HelixOpening_Text_%s, MSGBOX_DEFAULT\n' % q for q in k) + '\tclosemessage\n'
def text(*k):
    out = ''
    for q in k:
        ls = [l for b, box in enumerate(TEXT[q]) for l in [(r, b) for r in box.split('\n')]]; assert all(len(l) <= 35 for l, _ in ls), q
        rows = []
        for n, (l, b) in enumerate(ls): end = '$' if n == len(ls) - 1 else '\\p' if ls[n + 1][1] != b else '\\n'; rows.append('\t.string "%s%s"\n' % (l, end))
        out += '\nHelixOpening_Text_%s:\n' % q + ''.join(rows)
    return out
def movement(part): return ''.join('\nHelixOpening_Movement_%s:\n' % k + ''.join('\t%s\n' % m for m in v) + '\tstep_end\n' for k, v in MOVES.items() if k.startswith(part))
def setv(*v): return ''.join('\tsetvar VAR_0x%X, %s\n' % (0x8004 + i, q) for i, q in enumerate(v))
def rgb15(r, g, b): return '0x%04X @ RGB(%d, %d, %d)' % (r | g << 5 | b << 10, r, g, b)
def fx(name, *v): return setv(*v) + '\tcallnative %s, waitstate=1\n' % name
def shake(n, d=3, up=2): return setv('%d @ up and down' % up, '0 @ sideways', '%d @ how often' % n, '%d @ frames each' % d) + '\tspecial ShakeCamera\n\twaitstate\n'
def go(*pairs, wait=True): return ''.join('\tapplymovement %s, HelixOpening_Movement_%s\n' % (('LOCALID_CAMERA' if a == 'CAM' else 'LOCALID_OPENING_' + a), b) for a, b in pairs) + (done(*(a for a, _ in pairs)) if wait else '')
def done(*who): return ''.join('\twaitmovement %s\n' % ('LOCALID_CAMERA' if a == 'CAM' else 'LOCALID_OPENING_' + a) for a in who)


HEAD = """HelixOpening_%(n)s_MapScripts::
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_%(n)s_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_%(n)s_OnFrame
	.byte 0

HelixOpening_%(n)s_OnWarp:
	map_script_2 VAR_TEMP_0, 0, HelixOpening_%(n)s_EventScript_HidePlayer
	.2byte 0

HelixOpening_%(n)s_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_OPENING_%(u)s
%(x)s	end

HelixOpening_%(n)s_OnFrame:
	map_script_2 VAR_OPENING_STATE, 0, HelixOpening_%(n)s_EventScript_Scene
	.2byte 0

"""


def sea_script(p):
    hx, hy = ISLE[0] + 8 - 16, HZ - 9 - (SEA_END * 16 - 72)
    return ("""@ Made by dev_scripts/gen4/opening_crater.py: change it there.
@ Shining Helix opening cutscene, clip 1a: a stormy night at sea. The camera (it sits on the hidden player) rises out of the dark
@ over the waves until the lonely island stands on the horizon. A meteor strikes it. Then clip 1b, HelixOpening_Crater.
""" + HEAD % dict(n='Sea', u='SEA', x='') + """HelixOpening_Sea_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	special SpawnCameraObject
	callnative Script_CutsceneBarsIn, waitstate=1
	delay 40
""" + say('YearsAgo') + "\tdelay 20\n" + go(('CAM', 'Sea_CameraRise'), wait=False) + "\tplayse SE_M_GUST\n\tdelay 150\n\tplayse SE_THUNDER\n" + fx('Script_GlowPulse', 1, rgb15(18, 22, 31), 6) + "\tdelay 70\n\tplayse SE_M_GUST\n"
        + done('CAM') + "\tdelay 50\n\tplayse SE_M_GUST2\n" + "@ The point on the screen is the island's summit.\n" + fx('Script_MeteorFall', hx, hy)
        + "@ A second, longer flash: the blast. Behind the white the island catches fire.\n\tplayse SE_M_EXPLOSION\n\tfadescreenswapbuffers FADE_TO_WHITE\n\tcall HelixOpening_Sea_EventScript_IslandBurns\n\tdelay 10\n\tfadescreenswapbuffers FADE_FROM_WHITE, 1\n"
        + shake(16) + "\tdelay 50\n\tplayse SE_THUNDER2\n" + shake(8, 4, 1) + "\tdelay 80\n\tfadescreenspeed FADE_TO_BLACK, 3\n" + go(('CAM', 'Sea_CameraBack'), wait=False) + "\tdelay 40\n" + say('Smoke') + done('CAM')
        + "\tspecial RemoveCameraObject\n\twarpsilent MAP_HELIX_OPENING_CRATER, 8, %d\n\twaitstate\n\treleaseall\n\tend\n\n" % LAND + p.swap('HelixOpening_Sea_EventScript_IslandBurns', 1) + movement('Sea') + text('YearsAgo', 'Smoke'))


def crater_script():
    violet = rgb15(22, 9, 31)
    return ("""@ Made by dev_scripts/gen4/opening_crater.py: change it there.
@ Shining Helix opening cutscene, clip 1b: later that night Helix's four founders land on the island and find what fell: a crystal
@ with Deoxys's core. The player is hidden, a camera object does the filming. Nobody may leave the camera's reach
@ (7 blocks up, 9 down) before the end, or the game removes them: the script's drawing tool checks that.
""" + HEAD % dict(n='Crater', u='CRATER', x='\tcallnative Script_OpeningNightLight\n') + """HelixOpening_Crater_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	special SpawnCameraObject
	callnative Script_CutsceneBarsIn, waitstate=1
	call HelixOpening_Crater_EventScript_Landing
	call HelixOpening_Crater_EventScript_Discovery
	call HelixOpening_Crater_EventScript_Pulse
	call HelixOpening_Crater_EventScript_LastShot
	setvar VAR_OPENING_STATE, 1
	warpsilent MAP_HELIX_OPENING_LAB, 7, 6
	waitstate
	releaseall
	end

@ 1. The boat lies at the shore. Gene runs ahead, Locus follows the signal, Codon looks back, Octavian just walks.
HelixOpening_Crater_EventScript_Landing:
	playbgm MUS_RG_SEVII_CAVE, 0
	delay 50
""" + go(('GENE', 'Crater_GeneRunsAhead'), ('LOCUS', 'Crater_LocusFollowsSignal'), ('CODON', 'Crater_CodonLooksAround'), wait=False) + "\tdelay 30\n\tplayse SE_PIN\n\tdelay 50\n"
        + go(('OCTAVIAN', 'Crater_OctavianWalks'), ('CAM', 'Crater_CameraFollow'), wait=False) + "\tdelay 240\n@ The smoke objects are there once the camera is near enough.\n" + fx('Script_SmokePuffs', 'LOCALID_OPENING_SMOKE', 900, 0) + fx('Script_SmokePuffs', 'LOCALID_OPENING_SMOKE_2', 900, 0) + done('CAM', 'OCTAVIAN', 'GENE', 'LOCUS', 'CODON') + "\tdelay 30\n\treturn\n"
        + "\n@ 2. At the rim.\nHelixOpening_Crater_EventScript_Discovery:\n\tplayse SE_PIN\n" + say('Locus1', 'Gene1', 'Codon1') + "\tdelay 30\n\treturn\n"
        + "\n@ 3. The core beats once. Everyone jumps back, only Octavian goes closer, and it answers him.\nHelixOpening_Crater_EventScript_Pulse:\n\tplaybgm MUS_NONE, 0 @ silence (not fadeoutbgm: a warp can wait forever for paused music)\n\tplayse SE_RG_DEOXYS_MOVE\n\tplaymoncry SPECIES_DEOXYS, CRY_MODE_WEAK\n\tcallnative Script_OpeningCoreFlare\n"
        + go(('GENE', 'Crater_RecoilRight'), ('LOCUS', 'Crater_RecoilLeft'), ('CODON', 'Crater_RecoilLeft'), wait=False) + fx('Script_GlowPulse', 1, violet, 9) + shake(8, 3, 1) + done('GENE', 'LOCUS', 'CODON') + "\twaitmoncry\n\tdelay 20\n" + say('Codon2', 'Gene2')
        + "\tdelay 20\n" + go(('OCTAVIAN', 'Crater_OctavianCloser')) + "\tdelay 20\n\tcallnative Script_OpeningCoreFlare\n\tplayse SE_M_MOONLIGHT\n\tdelay 70\n" + say('Octavian1') + "\tdelay 20\n" + go(('OCTAVIAN', 'Crater_OctavianTurns')) + say('Octavian2') + "\tdelay 10\n\treturn\n"
        + "\n@ 4. They go to fetch the boat's crew. The last picture is the crystal alone. It beats once more.\nHelixOpening_Crater_EventScript_LastShot:\n" + go(('GENE', 'Crater_GeneLeaves'), ('LOCUS', 'Crater_LocusLeaves'), ('CODON', 'Crater_CodonLeaves'), ('OCTAVIAN', 'Crater_OctavianLeaves'), wait=False)
        + "\tdelay 100\n\tplayse SE_M_GUST\n" + go(('CAM', 'Crater_CameraToCrystal')) + done('OCTAVIAN', 'GENE', 'LOCUS', 'CODON') + "\tdelay 40\n\tplayse SE_RG_DEOXYS_MOVE\n\tcallnative Script_OpeningCoreFlare\n" + fx('Script_GlowPulse', 1, violet, 6)
        + "\tdelay 40\n\tfadescreenspeed FADE_TO_BLACK, 4\n" + go(('CAM', 'Crater_CameraBack'), wait=False) + "\tdelay 20\n" + say('Later') + done('CAM') + "\tspecial RemoveCameraObject\n\treturn\n" + movement('Crater') + text('Locus1', 'Gene1', 'Codon1', 'Codon2', 'Gene2', 'Octavian1', 'Octavian2', 'Later'))


# =================================================================================================== C code and shared files
def edit(path, fn):
    a = open(path, newline='').read(); b = fn(a)
    if a != b: open(path, 'w', newline='').write(b)
def once(path, anchor, line):
    edit(path, lambda a: a if line in a else a.replace(anchor, anchor + line, 1) if anchor in a else 1 / 0)


def c_code(sea_, land):
    mark = '// ---- Shining Helix opening cutscene (made by dev_scripts/gen4/opening_crater.py) ----\n'; end = '// ---- end of the opening cutscene ----\n'; o = mark + '#include "constants/rgb.h"\n\n// Moving water: every picture of a map is copied in 8 parts, one a frame.\n'
    for p in (sea_, land):
        n = p.name
        for t in range(N): o += 'static const u16 sTilesetAnims_%s_Frame%d[] = INCGFX_U16("%s/anim/%d.png", ".4bpp");\n' % (n, t, p.dir, t)
        o += '\nstatic const u16 *const sTilesetAnims_%s[] =\n{\n%s};\n\n' % (n, ''.join('    sTilesetAnims_%s_Frame%d,\n' % (n, t) for t in range(N)))
    o += '#define OPENING_SEA_TILES     %d\n#define OPENING_CRATER_TILES  %d\n#define OPENING_WAVE_FRAMES   12 // each of the 8 pictures\n' % (sea_.nm, land.nm) + """
static void QueueAnimTiles_Opening(const u16 *const *frames, u32 numTiles, u32 timer)
{
    u32 perPart = (numTiles + 7) / 8;
    u32 first = (timer % OPENING_WAVE_FRAMES) * perPart;

    if (first >= numTiles)
        return;
    AppendTilesetAnimToBuffer(frames[timer / OPENING_WAVE_FRAMES] + first * TILE_SIZE_4BPP / sizeof(u16), (u16 *)(BG_VRAM + TILE_OFFSET_4BPP(1 + first)), min(perPart, numTiles - first) * TILE_SIZE_4BPP);
}

static void TilesetAnim_OpeningSea(u16 timer)
{
    QueueAnimTiles_Opening(sTilesetAnims_OpeningSea, OPENING_SEA_TILES, timer);
}

void InitTilesetAnim_OpeningSea(void)
{
    sPrimaryTilesetAnimCounter = 0;
    sPrimaryTilesetAnimCounterMax = 8 * OPENING_WAVE_FRAMES;
    sPrimaryTilesetAnimCallback = TilesetAnim_OpeningSea;
}

// The light of Deoxys's core: steps 0-7 breathe (0 is the painted picture), 8-15 flare up.
#define GLOW_STEPS  16

static const struct
{
    u16 index; // in the palette buffer
    u16 colors[GLOW_STEPS];
} sOpeningGlow[] =
{
""" + ''.join('    {%3d, {%s}},\n' % (i, ', '.join('0x%04X' % v for v in r)) for i, r in land.glowrows()) + """};

#define FLARE_RISE  16 // frames
#define FLARE_FALL  64

static EWRAM_DATA u8 sOpeningFlareTimer = 0;
static EWRAM_DATA u8 sOpeningBreathTimer = 0;

static void SetOpeningGlow(u32 step)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sOpeningGlow); i++)
    {
        u32 index = sOpeningGlow[i].index;
        u16 color = sOpeningGlow[i].colors[step];

        // While the screen is faded or tinted the colors shown differ: then only the base is changed.
        if (gPlttBufferFaded[index] == gPlttBufferUnfaded[index])
            gPlttBufferFaded[index] = color;
        gPlttBufferUnfaded[index] = color;
    }
}

static void TilesetAnim_OpeningCrater(u16 timer)
{
    QueueAnimTiles_Opening(sTilesetAnims_OpeningCrater, OPENING_CRATER_TILES, timer);

    if (sOpeningFlareTimer != 0)
    {
        u32 t = FLARE_RISE + FLARE_FALL - sOpeningFlareTimer--;

        if (t < FLARE_RISE)
            SetOpeningGlow(8 + t * 8 / FLARE_RISE);
        else
            SetOpeningGlow(15 - (t - FLARE_RISE) * 8 / FLARE_FALL);
        sOpeningBreathTimer = 0; // breathe on from the painted picture
    }
    else
    {
        u32 step = sOpeningBreathTimer / 8;

        if (sOpeningBreathTimer % 8 == 0)
            SetOpeningGlow(step < 8 ? step : 15 - step);
        sOpeningBreathTimer = (sOpeningBreathTimer + 1) % 128;
    }
}

void InitTilesetAnim_OpeningCrater(void)
{
    sOpeningFlareTimer = 0;
    sOpeningBreathTimer = 0;
    sPrimaryTilesetAnimCounter = 0;
    sPrimaryTilesetAnimCounterMax = 8 * OPENING_WAVE_FRAMES;
    sPrimaryTilesetAnimCallback = TilesetAnim_OpeningCrater;
}

// Script native (no waitstate): the core lights up and calms down again, 80 frames in the background.
void Script_OpeningCoreFlare(void)
{
    sOpeningFlareTimer = FLARE_RISE + FLARE_FALL;
}

// Script native (no waitstate), for the warp-in script: the people on the map stand in the dark of the night.
void Script_OpeningNightLight(void)
{
    BlendPalettesFine(PALETTES_OBJECTS, gPlttBufferUnfaded, gPlttBufferUnfaded, 4, RGB(4, 3, 12));
}
""" + end
    def put_(a):
        if mark in a: i, j = a.index(mark), a.index(end) + len(end); return a[:i] + o + a[j:]
        return a.rstrip('\n') + '\n\n' + o
    edit('src/tileset_anims.c', put_)
    once('include/tileset_anims.h', 'void InitTilesetAnim_G4Main(void);\n', 'void InitTilesetAnim_OpeningSea(void);\nvoid InitTilesetAnim_OpeningCrater(void);\n')


def build():
    sea_, land = build_art()
    for p, f, lid in ((sea_, 'HelixOpening_Sea', 'LAYOUT_HELIX_OPENING_SEA'), (land, 'HelixOpening_Crater', 'LAYOUT_HELIX_OPENING_CRATER')):
        p.write(f); have = any(l.get('id') == lid for l in json.load(open('data/layouts/layouts.json'))['layouts'])
        if not have: shmap.add_layout(lid, f + '_Layout', W, H, f, 'gTileset_' + p.name, 'gTileset_%sTwo' % p.name)
        gymkit.add_layout(lid, W, H, f, 'gTileset_' + p.name, 'gTileset_%sTwo' % p.name)
    c_code(sea_, land)
    def head(mid, n, lid, w, objs):
        m = shmap.header(mid, n, lid, 'MUS_NONE', 'MAP_TYPE_INDOOR', weather=w, mapsec='MAPSEC_BIRTH_ISLAND_FRLG'); m['connections'] = None
        m.update(object_events=objs, warp_events=[], coord_events=[], bg_events=[]); return m
    shmap.save_map('HelixOpening_Sea', head('MAP_HELIX_OPENING_SEA', 'HelixOpening_Sea', 'LAYOUT_HELIX_OPENING_SEA', 'WEATHER_RAIN', []), sea_script(sea_))
    who = [shmap.obj('OBJ_EVENT_GFX_HELIX_' + k, x, y, '0', 'MOVEMENT_TYPE_FACE_' + d, 'LOCALID_OPENING_' + k) for k, (x, y, d) in PEOPLE.items()]
    who += [shmap.obj('OBJ_EVENT_GFX_HELIX_GENE', x, 6, '0', 'MOVEMENT_TYPE_INVISIBLE', 'LOCALID_OPENING_SMOKE' + n) for x, n in ((11, ''), (5, '_2'))]
    shmap.save_map('HelixOpening_Crater', head('MAP_HELIX_OPENING_CRATER', 'HelixOpening_Crater', 'LAYOUT_HELIX_OPENING_CRATER', 'WEATHER_NONE', who), crater_script())
    shmap.add_to_group('HelixOpening_Sea'); shmap.add_script_include('HelixOpening_Sea', 'HelixOpening_Crater')
    edit('src/new_game.c', lambda a: re.sub(r'SetWarpDestination\(MAP_GROUP\(MAP_HELIX_OPENING_\w+\), MAP_NUM\(MAP_HELIX_OPENING_\w+\), WARP_ID_NONE, \d+, \d+\)', 'SetWarpDestination(MAP_GROUP(MAP_HELIX_OPENING_SEA), MAP_NUM(MAP_HELIX_OPENING_SEA), WARP_ID_NONE, 8, %d)' % SEA_START, a))
    edit('data/maps/TestIsland/scripts.inc', lambda a: re.sub(r'warp MAP_HELIX_OPENING_(CRATER|SEA), \d+, \d+', 'warp MAP_HELIX_OPENING_SEA, 8, %d' % SEA_START, a))
    return sea_, land


# =================================================================================================== the film, played from the written scripts
TIME = dict(walk_slow=32, walk=16, walk_fast=8, walk_faster=4, walk_in_place=16, walk_in_place_fast=8, walk_in_place_faster=4)
DIRS = dict(up=(0, -1), down=(0, 1), left=(-1, 0), right=(1, 0))
FXDIR = next((d for d in ('graphics/cutscene_fx', '/home/claude/wt/opfx/graphics/cutscene_fx') if os.path.isdir(d)), None)


class Film:
    """plays scripts.inc frame by frame (pictures only, the real game was not run) and checks the staging"""
    def __init__(self, name, cam, letters=3, wait=50):
        self.name = name; self.err = []; src = re.sub(r'@.*', '', open('data/maps/%s/scripts.inc' % name).read()); self.lab = {}; cur = None
        for l in src.split('\n'):
            m = re.match(r'(\w+)::?$', l.strip())
            if m: cur = self.lab.setdefault(m.group(1), []); continue
            if cur is not None and l.strip(): cur.append(l.strip())
        m = json.load(open('data/maps/%s/map.json' % name)); self.home = {o['local_id']: (o['x'], o['y']) for o in m['object_events']}
        self.ob = {}; self.cam = [cam[0] * 16., cam[1] * 16.]; self.frames = []; self.st = dict(bar=0, text=None, fade=0, white=0, burn=0, tint=None, meteor=None, smoke=0, flare=0, shake=0, box=0); self.jobs = {}; self.clock = 0; self.letters, self.wait = letters, wait
        for o in m['object_events']: self.spawn(o)
        self.tmpl = m['object_events']; self.run('HelixOpening_%s_EventScript_Scene' % name.split('_')[1])

    def near(self, x, y): cx, cy = self.cam[0] / 16, self.cam[1] / 16; return cx - 9 <= x <= cx + 10 and cy - 7 <= y <= cy + 9
    def spawn(self, o):
        if o['local_id'] not in self.ob and self.near(o['x'], o['y']): self.ob[o['local_id']] = dict(x=o['x'] * 16., y=o['y'] * 16., d=o['movement_type'].split('_')[-1].lower(), walk=0, gfx=o['graphics_id'], step=0, lock=False)

    def tick(self, n=1):
        for _ in range(n):
            for k in list(self.jobs):
                if not next(self.jobs[k], False): del self.jobs[k]
            if self.name.endswith('Crater'):
                for o in self.tmpl: self.spawn(o)
                for k in list(self.ob):
                    o = self.ob[k]
                    if not self.near(o['x'] / 16, o['y'] / 16) and not self.near(*self.home[k]): del self.ob[k]
            cx, cy = self.cam[0] / 16, self.cam[1] / 16
            if not (7 <= cx <= W - 8 and 5 <= cy <= H - 5.5): self.err.append('camera leaves the map at frame %d' % self.clock)
            s = dict(self.st); s['flare'] = self.st['flare']; self.st['flare'] = max(0, self.st['flare'] - 1); self.st['smoke'] = max(0, self.st['smoke'] - 1)
            self.frames.append(dict(s, cam=tuple(self.cam), ob={k: dict(v) for k, v in self.ob.items()})); self.clock += 1

    def mover(self, who, lab):
        o = None if who == 'LOCALID_CAMERA' else self.ob[who]
        for q in self.lab[lab]:
            if q == 'step_end': return
            if q.startswith('delay_'):
                for _ in range(int(q[6:])): yield True
                continue
            if q.endswith('facing_direction'): o['lock'] = q.startswith('lock'); yield True; continue
            kind, d = q.rsplit('_', 1)
            if o and not o['lock']: o['d'] = d
            if kind == 'face': yield True; continue
            n = TIME[kind]; dx, dy = (0, 0) if 'in_place' in kind else DIRS[d]
            for i in range(n):
                if o: o['x'] += dx * 16 / n; o['y'] += dy * 16 / n; o['walk'] = 1 + int(i / n * 2) + 2 * (o['step'] % 2)
                else: self.cam[0] += dx * 16 / n; self.cam[1] += dy * 16 / n
                yield True
            if o: o['walk'] = 0; o['step'] += 1

    def ramp(self, key, a, b, n):
        for i in range(n): self.st[key] = a + (b - a) * (i + 1) / n; self.tick()

    def run(self, lab):
        var = {}; pending = None
        for l in self.lab[lab]:
            c, *a = l.replace(',', ' ').split()
            if c == 'call': self.run(a[0])
            elif c == 'return': return
            elif c == 'delay': self.tick(int(a[0]))
            elif c == 'setvar': var[a[0]] = a[1]
            elif c == 'applymovement':
                if a[0] != 'LOCALID_CAMERA' and a[0] not in self.ob: self.err.append('%s is not there at frame %d (%s)' % (a[0], self.clock, a[1])); continue
                if a[0] in self.jobs: self.err.append('%s is still moving (%s)' % (a[0], a[1]))
                self.jobs[a[0]] = self.mover(*a)
            elif c == 'waitmovement':
                while a[0] in self.jobs: self.tick()
            elif c == 'msgbox':
                t = ''.join(re.findall(r'"(.*)"', '\n'.join(self.lab[a[0]])))
                for b in t.rstrip('$').split('\\p'):
                    b = b.replace('\\n', '\n')
                    for i in range(len(b) + 1): self.st['text'] = b[:i]; self.tick(self.letters)
                    self.st['done'] = 1; self.tick(self.wait); self.st['done'] = 0
            elif c == 'closemessage': self.st['text'] = None
            elif c == 'setmetatile': self.st['burn'] = 1
            elif c == 'fadescreenspeed': self.ramp('fade', 0, 1, 9 * (int(a[1]) + 1))
            elif c == 'fadescreenswapbuffers':
                if a[0] == 'FADE_TO_WHITE': self.ramp('white', 0, 1, 17)
                else: self.jobs['white'] = self.anim('white', [1 - i / 17 for i in range(1, 18)])
            elif c == 'special' and a[0] == 'ShakeCamera': k, n, d = (int(var['VAR_0x800' + q]) for q in '467'); self.jobs['shake'] = self.anim('shake', [k * (-1) ** (i // d) for i in range(n * d)] + [0]); self.tick(n * d)
            elif c == 'callnative':
                v = [var.get('VAR_0x800%d' % q) for q in (4, 5, 6)]
                if 'BarsIn' in a[0]: self.ramp('bar', 0, 18, 17)
                elif 'Flare' in a[0]: self.st['flare'] = 80
                elif 'Smoke' in a[0]: self.st['smoke'] = int(v[1]); assert v[0] in self.ob, 'the smoke object is not there'
                elif 'Meteor' in a[0]:
                    for i in range(48): self.st['meteor'] = (i + 1, int(v[0]), int(v[1])); self.tick()
                    self.st['meteor'] = None
                    for i in range(42): self.st['white'] = min(1, (i + 1) / 4) if i < 10 else (42 - i) / 32; self.st['done'] = 2; self.tick()
                    self.st['white'] = 0; self.st['done'] = 0
                elif 'GlowPulse' in a[0]:
                    c_ = int(v[1], 16); col = tuple((c_ >> q & 31) * 8 for q in (0, 5, 10))
                    for i in range(40 * int(v[0])): self.st['tint'] = (col, int(v[2]) / 16 * (1 - math.cos(PI2 * i / 40)) / 2); self.tick()
                    self.st['tint'] = None
            elif c in ('warpsilent', 'end'): self.tick(); return

    def anim(self, key, vals):
        for v in vals: self.st[key] = v; yield True


class Screen:
    """draws one frame of a Film"""
    def __init__(self, pack): self.pack = pack; self.cache = {}; self.rain = [(random.Random(i).randrange(300), random.Random(i + 99).randrange(200)) for i in range(16)]; self.sheets = {}; self.font = np.array(Image.open('graphics/fonts/latin_normal.png').convert('RGB')).sum(2); w = open('src/fonts.c').read(); self.wid = [int(v) for v in re.findall(r'\d+', w[w.index('{', w.index('gFontNormalLatinGlyphWidths[]')):].split('}')[0])]
    def base(self, *k):
        if k not in self.cache: self.cache[k] = self.pack.picture(*k)
        return self.cache[k]
    def person(self, gfx, d, walk):
        if gfx not in self.sheets:
            im = Image.open('graphics/object_events/pics/people/helix_%s.png' % gfx.split('_')[-1].lower()); pal = open('graphics/object_events/palettes/helix_%s.pal' % gfx.split('_')[-1].lower()).read().split()[3:] if os.path.exists('graphics/object_events/palettes/helix_%s.pal' % gfx.split('_')[-1].lower()) else None
            a = np.array(im); a = a % 16 if a.max() < 16 else a // 17; p = np.array(pal[:48], int).reshape(16, 3) if pal else np.array(im.getpalette()[:48]).reshape(16, 3); self.sheets[gfx] = a, p * .75 + np.array((32, 24, 96)) * .25
        a, p = self.sheets[gfx]; f = {'down': (0, 3, 4), 'up': (1, 5, 6), 'left': (2, 7, 8), 'right': (2, 7, 8)}[d]; f = f[0] if walk in (0, 2, 4) else f[1] if walk == 1 else f[2]; q = a[:32, f * 32:f * 32 + 32]; q = q[:, ::-1] if d == 'right' else q
        return p[q], q > 0
    def draw(self, f, t):
        burn = f['burn']; fl = f['flare']; g = (min(15, 8 + (80 - fl) // 2) if fl > 64 else 15 - (64 - fl) // 8 if fl else (lambda s: s if s < 8 else 15 - s)(t // 8 % 16)) if self.pack.glow else 0
        im = self.base(int(burn), t // 12 % 8, g); x0, y0 = int(f['cam'][0]) - 112, int(f['cam'][1]) - 72 + int(f['shake'])
        im = im[max(0, y0):y0 + 160, x0:x0 + 240].copy(); im = np.vstack([im, np.zeros((160 - len(im), 240, 3))]) if len(im) < 160 else im; yy, xx = np.mgrid[0:160, 0:240]
        for k, o in sorted(f['ob'].items(), key=lambda q: q[1]['y']):
            if 'SMOKE' in k: continue
            px, py = int(o['x']) - x0 - 8, int(o['y']) - y0 - 16; m = np.hypot((xx - px - 15.5) / 8., (yy - py - 29) / 3.2) < 1; im[m] *= .62
            c, m = self.person(o['gfx'], o['d'], o['walk']); ya, xa = max(0, -py), max(0, -px); yb, xb = min(32, 160 - py), min(32, 240 - px)
            if yb > ya and xb > xa: im[py + ya:py + yb, px + xa:px + xb][m[ya:yb, xa:xb]] = c[ya:yb, xa:xb][m[ya:yb, xa:xb]]
        for so, o in f['ob'].items():
            if 'SMOKE' not in so or not f['smoke'] or not FXDIR: continue
            sh = np.array(Image.open(FXDIR + '/smoke.png').convert('RGBA')).astype(float)
            for i in range(6):
                age = int(t + i * 8 + o['x'] // 16 * 3) % 48; q = sh[:16, min(4, age // 10) * 16:min(4, age // 10) * 16 + 16]; px, py = int(o['x'] - x0 + (i * 5) % 11 - 5), int(o['y'] - y0 - 8 - age * .7)
                if 0 <= px < 224 and 0 <= py < 144: m = q[..., 3] > 0; back = np.array(Image.open(FXDIR + '/smoke.png').convert('RGB'))[0, 0]; m &= (q[..., :3] != back).any(2); im[py:py + 16, px:px + 16][m] = q[m][:, :3] * .8
        if self.pack.name == 'OpeningSea':
            im = np.where(im > 0, np.maximum(im * .88 - 6, 0), 0)                 # the rain weather darkens the map a little
            for i, (rx, ry) in enumerate(self.rain):
                q = (t + i * 7) % 22; px, py = (rx - q * 5) % 260 - 10, (ry + q * 13) % 200 - 20
                for j in range(16): (0 <= px + (15 - j) // 3 < 240 and 0 <= py + j < 160) and im.__setitem__((py + j, px + (15 - j) // 3), (112, 136, 168) if j < 12 else (168, 192, 208))
        if f['meteor'] and FXDIR:
            i, tx, ty = f['meteor']; dist = min(ty, 240 - tx) + 24; left = dist - dist * i * (i + 48) / (2 * 48 * 48); sh = Image.open(FXDIR + '/meteor.png').convert('RGBA'); a = np.array(sh); back = a[0, 0]; r, c = min(2, i * 3 // 48), i // 3 % 4; q = a[r * 64:r * 64 + 64, c * 64:c * 64 + 64].astype(float); px, py = int(tx + left - 18), int(ty - left - 46)
            m = (q != back).any(2) & (q[..., 3] > 0); ya, xb = max(0, -py), min(64, 240 - px)
            if ya < 64 and xb > 0: im[py + ya:py + 64, px:px + xb][m[ya:, :xb]] = q[ya:, :xb][m[ya:, :xb]][:, :3]
        if f['tint']: im = im * (1 - f['tint'][1]) + np.array(f['tint'][0]) * f['tint'][1]
        im = im * (1 - f['fade']); im = im * (1 - f['white']) + 255 * f['white']; b = int(f['bar'])
        if b: im[:b] = im[160 - b:] = 255 * f['white'] * (f.get('done') != 2)
        if f['text'] is not None: self.box(im, f['text'])
        return im
    def box(self, im, s_):
        im[114:158, 10:230] = (0, 192, 176); im[113:159, 12:228] = (0, 192, 176); im[116:156, 14:226] = (248, 248, 248); im[115:157, 16:224] = (248, 248, 248)
        for j, l in enumerate(s_.split('\n')):
            x = 18
            for ch in l:
                k = {' ': 0, '!': 0xAB, '?': 0xAC, '.': 0xAD, '…': 0xB0, "'": 0xB4, ',': 0xB8, ':': 0xF0}.get(ch) or (0xBB + ord(ch) - 65 if 'A' <= ch <= 'Z' else 0xD5 + ord(ch) - 97 if 'a' <= ch <= 'z' else 0)
                g = self.font[k // 16 * 16:k // 16 * 16 + 16, k % 16 * 16:k % 16 * 16 + self.wid[k]]; v = np.unique(self.font)
                if k:
                    a = im[119 + j * 16:135 + j * 16, x:x + g.shape[1]]; o = sorted(set(self.font[:256].ravel().tolist())); a[g == o[0]] = (96, 96, 96); len(o) > 2 and a.__setitem__(g == o[1], (208, 208, 200))
                x += self.wid[k]
            if x > 226: print('   text too wide: %s (%d)' % (l, x - 18))


def show(out):
    from PIL import ImageFont
    a, b = build(); films = [(Film('HelixOpening_Sea', (8, SEA_START)), Screen(a)), (Film('HelixOpening_Crater', (8, LAND)), Screen(b))]; secs = 0
    for f, sc in films:
        print('%s: %d frames (%.0f s)' % (f.name, len(f.frames), len(f.frames) / 60)); secs += len(f.frames) / 60; [print('   PROBLEM:', e) for e in dict.fromkeys(f.err)]
        if 'Crater' in f.name:                                               # nobody walks through a tree, a rock or the boat
            solid = THINGS & ~crack_mask(cracks()); hits = {}
            for i, fr in enumerate(f.frames):
                for k, o in fr['ob'].items():
                    x, y = int(o['x']) + 4, int(o['y']) + 11
                    if 'SMOKE' not in k and fr['fade'] < 1 and solid[y:y + 4, x:x + 8].sum() > 6: hits.setdefault((k[16:], x // 16, y // 16), i)
            print('   feet on things:', hits or 'none')
    print('together %.0f s' % secs)
    f, sc = films[0]; g, sd = films[1]; pick_ = []
    def first(film, fn, off=0): return next((i for i, q in enumerate(film.frames) if fn(q)), 0) + off
    def last(film, txt): return max(i for i, q in enumerate(film.frames) if q['text'] and q['text'].startswith(txt))
    S = lambda i, cap: pick_.append((f, sc, i, cap)); C = lambda i, cap: pick_.append((g, sd, i, cap))
    S(last(f, 'Years'), '1  Black. Rain and wind.'); S(last(f, 'On a'), '2  Still black'); S(first(f, lambda q: q['cam'][1] <= 14 * 16), '3  Camera rises out of the dark over the waves'); S(first(f, lambda q: q['cam'][1] <= SEA_END * 16, 30), '4  The island on the horizon')
    S(first(f, lambda q: q['meteor'], 34), '5  The meteor'); S(first(f, lambda q: q['white'] > .5), '6  White flash, then a second one'); S(first(f, lambda q: q['burn'], 90), '7  Rumble. The island burns'); S(last(f, 'Before'), '8  Cut to black')
    C(66, '9  Later: the boat has landed'); C(170, '10  Gene runs ahead, Locus reads his device'); C(330, '11  Octavian walks and does not stop'); C(first(g, lambda q: q['cam'][1] <= 11 * 16), '12  Through the burnt trees'); C(last(g, 'LOCUS'), '13  At the rim'); C(last(g, 'GENE: It\'s a'), '14  Gene sees it move'); C(last(g, 'CODON: It'), '15  Codon warns them')
    C(first(g, lambda q: q['tint'], 20), '16  The core beats. Everyone jumps back but Octavian'); C(last(g, 'CODON: Oct'), '17  Codon calls him back'); C(last(g, 'GENE: Did'), '18  Gene'); C(first(g, lambda q: q['text'] and q['text'].startswith('O')) - 30, '19  He steps closer, and it answers'); C(last(g, 'OCTAVIAN: Then'), '20  Octavian claims it'); C(last(g, 'OCTAVIAN: Take'), '21  The order'); C(last(g, 'OCTAVIAN: Take') + 105, '22  They leave, he last')
    k = max(i for i, q in enumerate(g.frames) if q['tint']); C(k - 60, '23  The crystal alone'); C(k - 20, '24  One more beat, fade out'); C(last(g, 'Some'), '25  Black, then the lab')
    z, cols = 3, 4; tw, th = 240 * z + 12, 160 * z + 34; sheet = Image.new('RGB', (tw * cols + 12, th * -(-len(pick_) // cols) + 12), (24, 24, 32)); d = ImageDraw.Draw(sheet); font = ImageFont.load_default(size=20); os.makedirs(out + '/shots', exist_ok=True)
    for n, (film, scr, i, cap) in enumerate(pick_):
        im = Image.fromarray(np.uint8(np.clip(scr.draw(film.frames[i], i), 0, 255))).resize((240 * z, 160 * z), 0); x, y = 12 + n % cols * tw, 12 + n // cols * th; sheet.paste(im, (x, y)); d.text((x + 2, y + 160 * z + 4), cap, fill=(230, 230, 240), font=font); im.save('%s/shots/%02d.png' % (out, n + 1))
    sheet.save(out + '/storyboard.png')
    m = np.hstack([a.picture(1, 2), b.picture(0, 2)]); save(m, out + '/final_map.png', 2)
    if '--gif' in sys.argv:
        fr = [Image.fromarray(np.uint8(np.clip(scr.draw(film.frames[i], i), 0, 255))).quantize(128) for film, scr in films for i in range(0, len(film.frames), 6)]; fr[0].save(out + '/preview.gif', save_all=True, append_images=fr[1:], duration=100, loop=0)


if __name__ == '__main__' and '--art' in sys.argv:
    out = sys.argv[sys.argv.index('--art') + 1]
    if 'pack' in sys.argv:
        a, b = build_art(); save(view(a.picture(0, 2), 8, 6), out + '/s1.png'); save(view(a.picture(1, 3), 8, 6), out + '/s2.png'); b0, b1 = b.picture(0, 2), b.picture(0, 2, 15)
        save(view(b.picture(0, 2, 7), 8, 7), out + '/b0.png', 4)
    else: b0 = b1 = island(0)
    save(b0, out + '/b.png', 2); save(view(b0, 8, 7), out + '/b1.png', 4); save(view(b0, 8, 20), out + '/b2.png', 4); save(view(b0, 8, 13), out + '/b3.png', 4); save(view(b1, 8, 5), out + '/b4.png', 4)
elif __name__ == '__main__' and '--show' in sys.argv: show(sys.argv[sys.argv.index('--show') + 1])
elif __name__ == '__main__': build()
