"""Surfaces and things for the gym rooms, drawn by code in one Gen 4/5 manner: light from the top left, soft steps, bluish
dark outlines, never black. Trees, boulders and crates come from the Ikarus pack (see CREDITS.txt), cut free of their lawn."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import refs

INK = (56, 48, 80)
PI2 = 2 * math.pi


def mix(a, b, t): return tuple(np.array(a) * (1 - t) + np.array(b) * t)
def ramp(c, n=5, lo=.42, hi=.5, cool=(40, 32, 88), warm=(255, 250, 225)):
    """n colours, dark (towards blue) to light (towards warm white); the middle one is c"""
    h = n // 2
    return [mix(c, cool, (1 - lo) * (h - i) / h * .9) for i in range(h)] + [tuple(c)] + [mix(c, warm, hi * (i + 1) / (n - 1 - h)) for i in range(n - 1 - h)]


# =================================================================================================== masks
def edt(m): return nd.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]
def inset(m, n): return edt(m) > n
def outset(m, n): return ~(edt(~m) > n) if n else m
def rounded(m, r):
    """round the corners, outside and inside"""
    a = outset(edt(m) > r, r) & m
    return a | ~outset(edt(~a) > r, r)
def down(m, n):
    o = np.zeros_like(m); o[n:] = m[:len(m) - n]; return o
def moved(m, dx, dy):
    return nd.shift(m.astype(np.uint8), (dy, dx), order=0, mode='constant') > 0
def soft(c, cells, wob=.05, grow=False, per=32, cut=.5):
    """soft natural outline worked out from the corners of the cells, so equal corners give equal tiles"""
    g = np.zeros((c.h + 2, c.w + 2), bool)
    for x, y in cells:
        if -1 <= x <= c.w and -1 <= y <= c.h: g[y + 1, x + 1] = True
    for a, b in (((0, slice(None)), (1, slice(None))), ((-1, slice(None)), (-2, slice(None))), ((slice(None), 0), (slice(None), 1)), ((slice(None), -1), (slice(None), -2))): g[a] = g[b]
    q = np.stack([g[:-1, :-1], g[1:, :-1], g[:-1, 1:], g[1:, 1:]]); k = (q.any(0) if grow else q.all(0)).astype(float)
    y, x = c.Y // 16, c.X // 16; v, u = (c.Y % 16 + .5) / 16, (c.X % 16 + .5) / 16
    f = (k[y, x] * (1 - u) + k[y, x + 1] * u) * (1 - v) + (k[y + 1, x] * (1 - u) + k[y + 1, x + 1] * u) * v
    w = PI2 / per; X, Y = c.X, c.Y
    return f + wob * (np.sin(w * (X + 2 * Y)) + .7 * np.sin(w * (2 * X - Y) + 1) + .5 * np.sin(w * 3 * X + 2) * np.cos(w * 2 * Y)) > cut


# =================================================================================================== surfaces: (h, w, 3) pictures
def pick(ix, cols): return np.array(cols, float)[np.clip(ix, 0, len(cols) - 1)]


def speck(c, base, spots, per=32, seed=1, n=10, sizes=((2, 1), (1, 1), (3, 1))):
    """plain ground with small flecks; the pattern repeats every `per` pixels"""
    r = random.Random(seed); t = np.zeros((per, per, 3)); t[:] = base
    for i in range(n):
        x, y = r.randrange(per), r.randrange(per); w, h = r.choice(sizes); col = spots[i % len(spots)]
        for b in range(h):
            for a in range(w): t[(y + b) % per, (x + a) % per] = col
    return t[c.Y % per, c.X % per]


def ripples(c, cols, per=32, gap=8, amp=2, seed=0):
    """raked or wind-blown sand: wavy lines, light on top, dark below"""
    ph = (c.Y + np.round(amp * np.sin(PI2 * c.X / per + seed)).astype(int)) % gap
    return pick(np.select([ph == 0, ph == 1], [2, 0], 1), cols)


def planks(c, r, w=8, L=48, vertical=True, nails=True, seed=0):
    """boards with staggered ends; r: ramp of 5. The pattern repeats every 4 boards and every L pixels (32 or 64 keep it small)"""
    L = 32 if L <= 32 else 64
    a, b = (c.X, c.Y) if vertical else (c.Y, c.X)
    n = (a // w + seed) % 4; off = np.array([0, L // 2, L // 4 + 4, L * 3 // 4])[n]; p = a % w; q = (b + off) % L; tone = n == 1
    ix = np.full(a.shape, 3); ix[tone] = 2
    g = np.sin((q + n * 7) * PI2 / 32) * 1.3 + p; vein = (np.abs(g - w * .6) < .5) & (q > 5 + n * 2) & (q < L * .62); ix[vein] = 2; ix[vein & tone] = 1
    ix[p == 0] = 4; ix[p == w - 1] = 1; ix[q == 0] = 4; ix[q == L - 1] = 0
    if nails: ix[((p == 2) | (p == w - 3)) & (q == 3)] = 0
    return pick(ix, r)


def slabs(c, r, w=16, h=16, stagger=True, joint=0, wear=.0, seed=3):
    """stone slabs with a lit and a dark edge. r: ramp of 5"""
    row = c.Y // h; x = c.X + (row % 2) * (w // 2 if stagger else 0); p, q = x % w, c.Y % h; n = (x // w * 3 + row * 5) % 4
    ix = np.where(n == 0, 2, 3); ix[(p == 1) | (q == 1)] = 4; ix[(p == w - 1) | (q == h - 1)] = 1; ix[(p == 0) | (q == 0)] = joint
    if wear:
        rr = random.Random(seed); pw, ph = w * 4, h * 4; t = np.zeros((ph, pw), bool)
        for _ in range(int(pw * ph * wear / 5)):
            a, b = rr.randrange(pw), rr.randrange(ph)
            for k in range(rr.randrange(2, 5)): t[(b + k // 2) % ph, (a + k) % pw] = True
        m = t[c.Y % ph, c.X % pw] & (p > 1) & (q > 1) & (p < w - 1) & (q < h - 1); ix[m] = 2; ix[m & (n == 0)] = 1
    return pick(ix, r)


def water(c, r, per=32, seed=0):
    """calm water: long thin wave marks that lie flat. r: dark, body, light, glint"""
    t = np.ones((per, per), int); rr = random.Random(seed)
    for i in range(8):
        y = i * per // 8 + rr.randrange(2); x = (i * 13 + rr.randrange(6)) % per; w = rr.choice((8, 10, 13)); v = (2, 2, 0, 2, 2, 0, 2, 2)[i]
        for k in range(w):
            e = 1 if k < 2 or k >= w - 3 else 0
            t[(y + e) % per, (x + k) % per] = v
            if v == 2 and 2 <= k < w - 3 and k % 2 == 0 and i in (1, 6): t[(y + 1) % per, (x + k) % per] = 2
        if i in (0, 4): t[y % per, (x + w // 2) % per] = t[y % per, (x + w // 2 + 1) % per] = 3
    return pick(t[c.Y % per, c.X % per], r)


def searock(big=True):
    """boulder in the sea with its foam ring"""
    a = pack(1, [[0x110, 0x111], [0x118, 0x119]] if big else [[0x1cd, 0x1ce], [0x1d5, 0x1d6]], lawn=())
    v = a[..., :3].astype(int); wet = (v[..., 2] - v[..., 0] > 90) & (v[..., 1] < 180); lab, _ = nd.label(wet)
    edge = set(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}; a[np.isin(lab, list(edge)), 3] = 0
    lab, n = nd.label(a[..., 3] > 0, np.ones((3, 3)))
    if n > 1: a[lab != np.bincount(lab.ravel())[1:].argmax() + 1, 3] = 0
    return Image.fromarray(a)


def leaves(c, r, sx=8, sy=6):
    """clipped hedge: rows of small leafy knobs. r: ramp of 5"""
    best = np.full(c.X.shape, -9.); ix = np.zeros(c.X.shape, int)
    for j in (-1, 0, 1, 2):
        row = c.Y // sy + j; cy = row * sy + sy / 2
        x = c.X + (row % 2) * (sx // 2); cx = x // sx * sx + sx / 2 - (row % 2) * (sx // 2)
        dx, dy = c.X + .5 - cx, c.Y + .5 - cy; d = np.hypot(dx, dy * 1.05); m = (d < 5) & (row > best)
        l = (-dx - dy * 1.4) / 5; v = np.select([d > 4.1, l > .75, l > .1, l > -.7], [0, 4, 3, 2], 1)
        ix[m] = v[m]; best = np.where(m, row, best)
    return pick(ix, r)


def weave(c, a, b, n=4):
    """fine two-tone fabric"""
    return pick(((c.X // 1 + c.Y // 2) % n == 0).astype(int), [a, b])


# =================================================================================================== small pictures
def new(w, h):
    im = Image.new('RGBA', (w, h)); return im, ImageDraw.Draw(im)
def ti(col): return tuple(int(v) for v in col)
def outline(im, col=INK, inside=False):
    a = np.array(im); m = a[..., 3] > 0
    e = (m & ~nd.binary_erosion(m, border_value=0)) if inside else (nd.binary_dilation(m) & ~m)
    a[e] = ti(col) + (255,); return Image.fromarray(a)
def pad(im, n=1):
    o = Image.new('RGBA', (im.width + 2 * n, im.height + 2 * n)); o.paste(im, (n, n)); return o
def recolour(im, fn):
    a = np.array(im)
    for col in {tuple(v) for v in a.reshape(-1, 4) if v[3]}: a[(a == col).all(-1)] = ti(fn(col[:3])) + (255,)
    return Image.fromarray(a)
def tint(im, dark, light, k=1.):
    """recolour by brightness from dark to light"""
    return recolour(im, lambda c: mix(c, mix(dark, light, min(1, (c[0] * .3 + c[1] * .55 + c[2] * .15) / 235)), k))
def flip(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
def stack(*ims):
    o = Image.new('RGBA', (max(i.width for i in ims), sum(i.height for i in ims))); y = 0
    for i in ims: o.paste(i, ((o.width - i.width) // 2, y)); y += i.height
    return o
def ell(w, h):
    """ellipse as a shadow mask picture"""
    im = Image.new('L', (w, h)); ImageDraw.Draw(im).ellipse((0, 0, w - 1, h - 1), fill=255); return im


def ball(d, r, squash=1.):
    """shaded ball, r: ramp of 5"""
    h = int(d * squash); im, _ = new(d, h); px = im.load()
    for y in range(h):
        for x in range(d):
            u, v = (x + .5) / d * 2 - 1, (y + .5) / h * 2 - 1; q = u * u + v * v
            if q > 1: continue
            l = -u * .55 - v * .75 + math.sqrt(1 - q) * .75
            px[x, y] = ti(r[4 if l > 1.02 else 3 if l > .72 else 2 if l > .3 else 1 if l > -.1 else 0]) + (255,)
    return im


def column(w, h, r, cap=5, foot=5):
    """round pillar with a head and a foot. r: ramp of 5"""
    im, d = new(w, h)
    for x in range(3, w - 3):
        t = (x - 3) / (w - 7); k = 2 if t < .12 else 4 if t < .34 else 3 if t < .58 else 2 if t < .82 else 1
        d.line((x, cap, x, h - foot), fill=ti(r[k]))
    for x in range(6, w - 4, 4): d.line((x, cap + 3, x, h - foot - 3), fill=ti(r[2 if x < w * .6 else 1]))
    for y0, y1, in ((0, cap), (h - foot - 1, h - 1)):
        d.rectangle((0, y0, w - 1, y1), fill=ti(r[3]), outline=ti(INK)); d.line((1, y0 + 1, w - 2, y0 + 1), fill=ti(r[4])); d.line((1, y1 - 1, w - 2, y1 - 1), fill=ti(r[1]))
    d.line((2, cap, 2, h - foot), fill=ti(INK)); d.line((w - 3, cap, w - 3, h - foot), fill=ti(INK))
    d.line((3, cap + 1, w - 4, cap + 1), fill=ti(r[1]))
    return im


def block3(w, top, front, r, seam=0):
    """box seen from above and in front. r: ramp of 5"""
    im, d = new(w, top + front)
    d.rectangle((0, 0, w - 1, top + front - 1), fill=ti(r[2]), outline=ti(INK))
    d.rectangle((1, 1, w - 2, top - 1), fill=ti(r[3])); d.line((1, 1, w - 2, 1), fill=ti(r[4])); d.line((1, 1, 1, top - 1), fill=ti(r[4]))
    d.line((1, top, w - 2, top), fill=ti(r[4])); d.line((1, top + front - 2, w - 2, top + front - 2), fill=ti(r[1])); d.line((w - 2, top + 1, w - 2, top + front - 2), fill=ti(r[1]))
    for x in range(seam, w - 2, seam) if seam else (): d.line((x, top + 1, x, top + front - 2), fill=ti(r[1]))
    return im


# =================================================================================================== from the tile pack
def pack(n, rows, lawn=(8,), biome=None, dark=100):
    """a thing from the artists' sheets without the lawn around it -> (picture, shadow mask)"""
    im = Image.new('RGB', (16 * max(map(len, rows)), 16 * len(rows))); hole = np.zeros((im.height, im.width), bool)
    for y, r in enumerate(rows):
        for x, m in enumerate(r):
            if m is None: hole[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = True
            else: im.paste(refs.tile_img(m, n, biome), (x * 16, y * 16))
    a = np.array(im).astype(int); gr = {tuple(map(int, c)) for f in lawn for c in np.array(refs.tile_img(f, n, biome)).reshape(-1, 3)}
    code = lambda v: v[..., 0] << 16 | v[..., 1] << 8 | v[..., 2]
    g = np.isin(code(a), [code(np.array(c)) for c in gr]); lab, _ = nd.label(g | hole)
    edge = set(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]).tolist()) - {0}
    if hole.any(): edge |= set(np.unique(lab[hole]).tolist()) - {0}
    out = np.isin(lab, list(edge))
    return np.dstack([a, np.where(out, 0, 255)]).astype(np.uint8)


def shadowcut(a, cols, tol=30):
    """take shadow colours (list) that touch the outside off a pack picture -> (picture, shadow)"""
    a = a.copy(); s = np.zeros(a.shape[:2], bool)
    for c in cols: s |= (np.abs(a[..., :3].astype(int) - np.array(c)).sum(2) < tol) & (a[..., 3] > 0)
    lab, _ = nd.label(s | (a[..., 3] == 0)); keep = set(np.unique(lab[a[..., 3] == 0]).tolist()) | set(lab[0].tolist() + lab[:, 0].tolist() + lab[:, -1].tolist()); keep -= {0}
    s &= np.isin(lab, list(keep)); a[s, 3] = 0
    return Image.fromarray(a), Image.fromarray(np.uint8(s) * 255)


# =================================================================================================== the room shell
def shell(c, floor, face, cap, tall=40, thick=7, dim=(.76, .76, .86)):
    """walls around the floor cells. face(c, mask, v): picture of the back wall, v = pixels above the floor. cap: ramp of 5 for the top of the walls.
    Returns the wall mask."""
    F = c.mask(floor); wall = np.zeros_like(F); V = np.full(F.shape, -1)
    for x, y in floor:
        if (x, y - 1) not in floor:
            s = np.s_[max(0, y * 16 - tall):y * 16, x * 16:x * 16 + 16]; wall[s] = True; V[s] = y * 16 - 1 - c.Y[s]
    wall &= ~F; V[~wall] = -1
    c.paint(wall, face(c, wall, V))
    room = F | wall; r2 = outset(room, thick); rim = r2 & ~room; do = edt(~room); di = edt(r2)
    c.paint(rim, cap[3]); c.paint(rim & (do <= 1), cap[1]); c.paint(rim & (di <= 1.2), cap[0]); c.paint(rim & (di > 1.2) & (di <= 2.3), cap[4]); c.paint(rim & (do > 1) & (do <= 2), cap[2])
    c.walk(floor)
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)), dim)
    return wall


def doorway(c, x0, x1, y, r, glow=(255, 250, 220), dim=None):
    """exit mat on row y (cells x0..x1) and the lit opening below it"""
    m = c.mask({(x, y) for x in range(x0, x1 + 1)}); px, py = x0 * 16, y * 16; w = (x1 - x0 + 1) * 16
    lx, ly = c.X - px, c.Y - py
    o = (lx >= 0) & (lx < w) & (ly >= 16) & (ly < 24); k = pick(np.clip((ly - 16) // 3, 0, 2), [mix(glow, r[3], .15), mix(glow, r[2], .45), mix(glow, r[1], .8)]); c.paint(o, k)
    c.paint((ly >= 16) & (ly < 24) & ((lx == -1) | (lx == w)), INK)
    mat = (lx >= 2) & (lx < w - 2) & (ly >= 3) & (ly < 15); c.shade(mat & (ly == 14) | moved(mat, 1, 1) & ~mat & m)
    c.paint(mat, r[2]); e = np.minimum(np.minimum(lx - 2, w - 3 - lx), np.minimum(ly - 3, 14 - ly))
    c.paint(mat & (e == 0), r[0]); c.paint(mat & (e == 1), r[4]); c.paint(mat & (e == 2), r[1])
    for cx in range(24, w, 32) if w > 40 else (w // 2,): pass
    cx = w // 2; a = mat & (np.abs(lx - cx + .5) < (13 - ly)) & (ly > 6) & (ly < 12); c.paint(a, r[4])
    for x in range(x0, x1 + 1): c.beh[y, x] = 0x65


# =================================================================================================== standing things: functions that return a picture
def statue(r, orb, base=None):
    """badge statue: an orb held in a carved stone cup on a pedestal with a plate; 16 x 32"""
    im, d = new(16, 32); b = base or r
    d.rectangle((1, 17, 14, 31), fill=ti(b[2]), outline=INK); d.rectangle((0, 15, 15, 18), fill=ti(b[3]), outline=INK); d.line((1, 16, 14, 16), fill=ti(b[4]))
    d.line((2, 19, 2, 29), fill=ti(b[3])); d.line((13, 19, 13, 29), fill=ti(b[1])); d.line((2, 30, 13, 30), fill=ti(b[1]))
    d.rectangle((4, 21, 11, 26), fill=(232, 208, 120), outline=INK); d.line((5, 23, 10, 23), fill=(168, 128, 72)); d.line((5, 25, 9, 25), fill=(168, 128, 72))
    d.polygon([(4, 14), (3, 9), (5, 10), (10, 10), (12, 9), (11, 14)], fill=ti(r[2]), outline=INK); d.line((5, 12, 9, 12), fill=ti(r[3]))
    o = outline(pad(ball(9, orb)), INK); im.alpha_composite(o, (2, 0))
    d.line((3, 9, 4, 12), fill=ti(r[4])); d.line((12, 9, 11, 12), fill=ti(r[1]))
    return im


def packtree(fn=None):
    """the pack's fir, without lawn and lawn shadow"""
    a, _ = shadowcut(pack(1, [[0x16, 0x17], [0x1e, 0x1f], [0x26, 0x27]], lawn=(8,)), [(88, 176, 144), (64, 160, 96), (64, 88, 88)], 8)
    return recolour(a, fn) if fn else a


def bonsai(fn=None):
    """the pack's broad old tree (48 x 53), without lawn"""
    a = pack(8, [[0x2f5, 0x2f6, 0x2f7], [0x2fd, 0x2fe, 0x2ff], [0x305, 0x306, 0x307], [0x30d, 0x30e, 0x30f]], lawn=(8,))
    im, _ = shadowcut(a, [(56, 168, 152), (56, 136, 96), (104, 208, 160)], 8); a = np.array(im); a[:12, :, 3] = 0
    lab, n = nd.label(a[..., 3] > 0); size = np.bincount(lab.ravel())
    for k in range(1, n + 1):
        if (np.nonzero(lab == k)[0].min() < 20 and k != size[1:].argmax() + 1): a[lab == k, 3] = 0
    im = Image.fromarray(a[11:])
    return recolour(im, fn) if fn else im


def crate(w=16, top=8, front=12, r=None, label=None):
    """wooden box, optional mark on its front"""
    r = r or [(88, 56, 64), (144, 96, 80), (184, 128, 96), (216, 160, 112), (240, 192, 144)]
    im = block3(w, top, front, r); d = ImageDraw.Draw(im)
    for x in range(5, w - 2, 5): d.line((x, 2, x, top - 1), fill=ti(r[2]))
    d.rectangle((2, top + 2, w - 3, top + front - 3), outline=ti(r[1])); d.line((3, top + 3, w - 4, top + front - 4), fill=ti(r[1])); d.line((3, top + 4, w - 5, top + front - 4), fill=ti(r[3]))
    if label: d.rectangle((w // 2 - 3, top + 4, w // 2 + 2, top + front - 5), fill=ti(label), outline=INK)
    return im


def K_stand(c, F, im, x, y, foot, dx=0, dy=0, sw=None, sh=5, layer=None):
    """a thing whose bottom stands on the bottom of cell row y, centred over the cells of foot from column x on, with a round shadow"""
    n = len({a for a, _ in foot}) if foot else 1; px = x * 16 + n * 8 - im.width // 2 + dx; py = y * 16 + 16 - im.height + dy; r = (sw or n * 16 + 4) / 2
    if sw != 0: c.shade((np.hypot((c.X - x * 16 - n * 8 + .5 - dx) / r, (c.Y - y * 16 - 13 - dy) / sh) < 1) & F)
    c.put(im, px, py, foot, layer)
