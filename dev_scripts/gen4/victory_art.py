"""Shining Helix: own pixel art for victory.py (ruined halls, bridges, league rooms). No side effects on import."""
import math, random
import numpy as np
from PIL import Image, ImageDraw

INK = (48, 44, 58)
MARBLE = [INK, (244, 240, 224), (214, 206, 190), (174, 166, 158), (124, 116, 122)]
GOLD = [(72, 48, 40), (248, 224, 128), (216, 160, 64), (144, 96, 48)]
RED = [(64, 24, 36), (200, 72, 64), (160, 44, 52), (112, 32, 46)]


def new(w, h): return Image.new('RGBA', (w, h))
def cut(im, c=(0, 0, 0, 0)): return im
def mix(a, b, t): return tuple(int(p + (q - p) * t) for p, q in zip(a, b))
def rgba(c): return (*c, 255)


def outline(im, ink=INK):
    """dark line round everything opaque"""
    w, h = im.size; o = im.copy(); s = im.load(); d = o.load()
    for y in range(h):
        for x in range(w):
            if s[x, y][3]: continue
            if any(0 <= x + i < w and 0 <= y + j < h and s[x + i, y + j][3] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): d[x, y] = rgba(ink)
    return o


def column(p=MARBLE, h=48, broken=False, band=None, seed=1):
    """round column with base and capital, 16 wide"""
    im = new(16, h); d = ImageDraw.Draw(im); r = random.Random(seed)
    shade = [p[3], p[2], p[1], p[1], p[2], p[2], p[3], p[3], p[4], p[4]]
    top = 7 if not broken else 0
    prof = [r.choice((0, 1, 2, 3)) for _ in range(5)]
    for x in range(10):
        y0 = top if not broken else 2 + int(3 + 2.4 * math.sin(x * 1.1 + seed) + prof[x // 2])
        d.line((3 + x, y0, 3 + x, h - 7), fill=rgba(shade[x]))
        if broken: d.point((3 + x, y0), fill=rgba(p[1])); d.point((3 + x, y0 + 1), fill=rgba(p[2]))
    for y in range(top + 9 if not broken else 14, h - 8, 11):
        for x in range(10):
            if im.getpixel((3 + x, y))[3]: d.point((3 + x, y), fill=rgba(p[4] if x > 1 else p[3]))
            if im.getpixel((3 + x, y + 1))[3] and x < 5: d.point((3 + x, y + 1), fill=rgba(p[1]))
    if band and not broken:
        for y in (top + 3, top + 4):
            for x in range(10): d.point((3 + x, y), fill=rgba(band[1] if x in (2, 3, 4) else band[2] if x < 7 else band[3]))
    if not broken:
        d.rectangle((1, 1, 14, 3), fill=rgba(p[1])); d.rectangle((9, 1, 14, 3), fill=rgba(p[2])); d.line((1, 4, 14, 4), fill=rgba(p[4])); d.rectangle((2, 5, 13, 6), fill=rgba(p[3])); d.line((3, 5, 7, 5), fill=rgba(p[2]))
    d.rectangle((2, h - 7, 13, h - 6), fill=rgba(p[2])); d.line((3, h - 7, 7, h - 7), fill=rgba(p[1])); d.line((2, h - 5, 13, h - 5), fill=rgba(p[4]))
    d.rectangle((1, h - 4, 14, h - 2), fill=rgba(p[2])); d.line((1, h - 4, 8, h - 4), fill=rgba(p[1])); d.rectangle((10, h - 3, 14, h - 2), fill=rgba(p[3]))
    return outline(im, p[0])


def stump(p=MARBLE, seed=3): return column(p, 32, True, seed=seed).crop((0, 12, 16, 32)).crop((0, 4, 16, 20))


def fallen(p=MARBLE):
    """a column lying on its side, 48 x 16"""
    im = new(48, 16); d = ImageDraw.Draw(im)
    shade = [p[2], p[1], p[1], p[2], p[2], p[3], p[3], p[4], p[4]]
    for a, b, off in ((2, 17, 0), (20, 33, 1), (36, 44, -1)):
        for y in range(9):
            j = [0, 1, 0, 2, 1, 0, 1, 0, 1][(y + a) % 9]
            d.line((a + j, 4 + y + off, b - [1, 0, 2, 0, 1, 1, 0, 2, 0][(y + b) % 9], 4 + y + off), fill=rgba(shade[y]))
    d.rectangle((1, 3, 3, 13), fill=rgba(p[2])); d.line((1, 3, 1, 9), fill=rgba(p[1])); d.line((3, 5, 3, 13), fill=rgba(p[4]))
    return outline(im, p[0])


def debris(p=MARBLE, seed=1, n=6, w=16, h=16):
    """broken blocks on the floor"""
    im = new(w, h); r = random.Random(seed)
    for _ in range(n):
        a, b = r.randint(3, 5), r.randint(3, 4); x, y = r.randint(1, w - a - 2), r.randint(2, h - b - 2)
        t = new(w, h); d = ImageDraw.Draw(t); d.rectangle((x, y, x + a, y + b), fill=rgba(p[2])); d.line((x, y, x + a - 1, y), fill=rgba(p[1])); d.line((x, y, x, y + b - 1), fill=rgba(p[1])); d.line((x + 1, y + b, x + a, y + b), fill=rgba(p[4])); d.line((x + a, y + 1, x + a, y + b), fill=rgba(p[3]))
        im.alpha_composite(outline(t, p[0]))
    return im


def slabs(p=MARBLE, n=4, seed=2, cracks=True):
    """n marble floor tiles in a row; 0 plain, 1 diamond, others cracked"""
    im = new(16 * n, 16); d = ImageDraw.Draw(im); r = random.Random(seed); hi, a, b, c = p[1], mix(p[1], p[2], .55), p[2], p[3]
    for i in range(n):
        x = i * 16; d.rectangle((x, 0, x + 15, 15), fill=rgba(a)); d.line((x, 0, x + 15, 0), fill=rgba(hi)); d.line((x, 0, x, 15), fill=rgba(hi)); d.line((x, 15, x + 15, 15), fill=rgba(c)); d.line((x + 15, 0, x + 15, 15), fill=rgba(c))
        for _ in range(5): u, v = r.randint(2, 11), r.randint(2, 13); d.line((x + u, v, x + u + r.randint(0, 2), v), fill=rgba(b))
        if i == 1:
            for k in range(4): d.line((x + 7 - k, 4 + k, x + 8 + k, 4 + k), fill=rgba(b)); d.line((x + 7 - k, 11 - k, x + 8 + k, 11 - k), fill=rgba(b))
            d.point((x + 7, 4), fill=rgba(c)); d.point((x + 8, 11), fill=rgba(c))
        if i > 1 and cracks:
            u, v = x + r.randint(3, 6), 1
            while v < 15:
                d.point((u, v), fill=rgba(p[4])); d.point((min(x + 14, u + 1), v), fill=rgba(hi)); u = max(x + 1, min(x + 14, u + r.choice((-1, 0, 1, 1)))); v += 1
                if v == 7: 
                    for k in range(4): d.point((min(x + 14, u + 1 + k), v + k // 2), fill=rgba(p[4]))
    return im


def carpet(w, h, c=RED, trim=GOLD, torn=False, seed=5):
    """floor runner, w x h cells"""
    W, H = w * 16, h * 16; im = new(W, H); px = im.load(); r = random.Random(seed)
    for y in range(H):
        for x in range(W):
            e = min(x - 3, W - 4 - x)
            if e < 0: continue
            col = c[2] if (x // 2 + y // 2) % 4 else c[1]
            if e == 0: col = c[3]
            elif e in (1, 2): col = trim[2] if (y // 3) % 2 else trim[1]
            elif e == 3: col = c[3]
            px[x, y] = rgba(col)
    if torn:
        for y in range(H):
            if y % 2 == 0: a, b = r.randint(0, 5), r.randint(0, 5)
            if r.random() < .25: a += 3
            for x in range(3, 3 + a): px[x, y] = (0, 0, 0, 0)
            for x in range(W - 3 - b, W): px[x, y] = (0, 0, 0, 0)
        for _ in range(w * h // 2 + 1):
            cx, cy, q = r.randint(6, W - 7), r.randint(3, H - 4), r.uniform(2.2, 5)
            for y in range(max(0, int(cy - q)), min(H, int(cy + q) + 1)):
                for x in range(max(0, int(cx - q)), min(W, int(cx + q) + 1)):
                    if math.hypot(x - cx, (y - cy) * 1.3) < q * (.75 + .35 * r.random()): px[x, y] = (0, 0, 0, 0)
        for x in range(3, W - 3):
            for k in range(r.randint(0, 5)): px[x, k] = (0, 0, 0, 0)
            for k in range(r.randint(0, 5)): px[x, H - 1 - k] = (0, 0, 0, 0)
    return im


def bridge_v(h, p=MARBLE, planks=((184, 152, 112), (144, 108, 80), (96, 68, 60)), stop=None, w=3):
    """bridge that runs up and down, w x h cells, stone rims with wooden deck; stop = (first, last) pixel row kept -> broken end"""
    W, H = w * 16, h * 16; im = new(W, H); px = im.load(); a, b, c = planks
    for y in range(H):
        for x in range(4, W - 4):
            k = y % 6; col = c if k == 5 else a if k == 0 else b
            if (x * 7 + y // 6 * 13) % 23 == 0 and k not in (0, 5): col = c
            px[x, y] = rgba(col)
        for x in range(5):
            s = [p[0], p[1], p[2], p[3], p[0]]
            j = y % 16
            px[x, y] = rgba(p[4] if j == 15 and 0 < x < 4 else s[x]); px[W - 5 + x, y] = rgba(p[4] if j == 15 and 0 < x < 4 else s[x])
    if stop:
        r = random.Random(h); lo, hi = stop; q = [r.randint(0, 9) for _ in range(W // 3 + 1)]
        for x in range(W):
            for y in range(H):
                if y > hi - q[x // 3] or y < lo + q[x // 3] * (lo > 0): px[x, y] = (0, 0, 0, 0)
            if hi < H:
                y = hi - q[x // 3]
                if 0 <= y < H: px[x, y] = rgba(p[0])
            if lo > 0: px[x, lo + q[x // 3]] = rgba(p[0])
    return im


def bridge_h(w, p=MARBLE, planks=((184, 152, 112), (144, 108, 80), (96, 68, 60)), stop=None, h=2):
    """bridge that runs left and right, w x h cells, with a dark underside"""
    W, H = w * 16, h * 16; im = new(W, H); px = im.load(); a, b, c = planks
    for x in range(W):
        for y in range(4, H - 6):
            k = x % 6; col = c if k == 5 else a if k == 0 else b
            if (y * 7 + x // 6 * 13) % 23 == 0 and k not in (0, 5): col = c
            px[x, y] = rgba(col)
        j = x % 16
        for y in range(5): px[x, y] = rgba(p[4] if j == 15 and 0 < y < 4 else [p[0], p[1], p[2], p[3], p[0]][y])
        for y in range(5): px[x, H - 8 + y] = rgba(p[4] if j == 15 and 0 < y < 4 else [p[0], p[1], p[2], p[3], p[0]][y])
        for y in range(3): px[x, H - 3 + y] = rgba([p[4], p[4], p[0]][y])
    if stop:
        r = random.Random(w); lo, hi = stop; q = [r.randint(0, 8) for _ in range(H // 3 + 1)]
        for y in range(H):
            for x in range(W):
                if x > hi - q[y // 3] or lo > 0 and x < lo + q[y // 3]: px[x, y] = (0, 0, 0, 0)
            if hi < W: px[max(0, hi - q[y // 3]), y] = rgba(p[0])
            if lo > 0: px[min(W - 1, lo + q[y // 3]), y] = rgba(p[0])
    return im


def hallwall(w, base, trim, lamp=None, panel=16, h=48, holes=(), seed=1, arch=()):
    """back wall of a hall, w cells wide: cornice, panels, skirting. base = (light, middle, dark, ink), trim = the same for the edges."""
    W = w * 16; im = new(W, h); d = ImageDraw.Draw(im); a, b, c, k = base; ta, tb, tc, tk = trim; r = random.Random(seed)
    d.rectangle((0, 0, W, h), fill=rgba(b))
    d.rectangle((0, 0, W, 6), fill=rgba(ta)); d.line((0, 0, W, 0), fill=rgba(tk)); d.rectangle((0, 5, W, 7), fill=rgba(tb)); d.line((0, 8, W, 8), fill=rgba(tc)); d.line((0, 9, W, 9), fill=rgba(k)); d.rectangle((0, 10, W, 12), fill=rgba(c))
    for x in range(0, W, panel):
        d.rectangle((x + 2, 14, x + panel - 4, h - 15), fill=rgba(a)); d.rectangle((x + 4, 16, x + panel - 4, h - 15), fill=rgba(b)); d.line((x + panel - 2, 10, x + panel - 2, h - 10), fill=rgba(c)); d.line((x + panel - 1, 10, x + panel - 1, h - 10), fill=rgba(k)); d.line((x + 2, h - 14, x + panel - 4, h - 14), fill=rgba(c))
    d.line((0, h - 11, W, h - 11), fill=rgba(k)); d.rectangle((0, h - 10, W, h - 5), fill=rgba(tb)); d.line((0, h - 10, W, h - 10), fill=rgba(ta)); d.rectangle((0, h - 4, W, h - 2), fill=rgba(tc)); d.line((0, h - 1, W, h - 1), fill=rgba(tk))
    if lamp:
        for x in range(8, W, 32):
            d.ellipse((x - 4, h - 13, x + 3, h - 6), fill=rgba(lamp[0]), outline=rgba(tk)); d.point((x - 2, h - 11), fill=(255, 255, 255, 255)); d.point((x + 1, h - 8), fill=rgba(lamp[1]))
    return im


def crumble(im, seed=1, top=10, sides=True):
    """breaks the upper edge (and the ends) off a wall picture"""
    o = im.copy(); px = o.load(); w, h = im.size; r = random.Random(seed); lv = r.uniform(0, top)
    for x in range(w):
        if x % 3 == 0: lv = min(top * 1.6, max(0, lv + r.uniform(-4.6, 4.6)))
        cut_ = int(lv)
        if sides: cut_ = max(cut_, int((8 - x) * 4 + 3 * r.random()) if x < 8 else 0, int((x - w + 9) * 4 + 3 * r.random()) if x > w - 9 else 0)
        for y in range(min(h, cut_)): px[x, y] = (0, 0, 0, 0)
        if 0 < cut_ < h - 1: px[x, cut_] = rgba(INK); px[x, cut_ + 1] = rgba(MARBLE[1])
    return o


def crack(w=16, h=16, seed=1, dark=(70, 62, 74), light=None):
    im = new(w, h); px = im.load(); r = random.Random(seed); x, y = w * .3 + r.random() * w * .4, 1.; a = 1.2
    while 0 <= x < w and y < h - 1:
        px[int(x), int(y)] = rgba(dark)
        if light and x + 1 < w: px[int(x) + 1, int(y)] = rgba(light)
        if r.random() < .16:
            u, v = x, y; s = r.choice((-1, 1))
            for _ in range(r.randint(3, 6)):
                u += s; v += r.random()
                if 0 <= u < w and v < h: px[int(u), int(v)] = rgba(dark)
        a += r.uniform(-.7, .7); a = min(2.4, max(.7, a)); x += math.cos(a) * .9; y += abs(math.sin(a)) * .9
    return im


def banner(c=RED, trim=GOLD, h=32, torn=False, emblem=True):
    im = new(16, h); d = ImageDraw.Draw(im)
    d.rectangle((1, 1, 14, 3), fill=rgba(trim[2])); d.line((1, 1, 14, 1), fill=rgba(trim[1]))
    for y in range(4, h - 1):
        x0, x1 = 3, 12
        if y > h - 6: k = y - (h - 6); x0, x1 = 3, 12; 
        d.line((x0, y, x1, y), fill=rgba(c[2])); d.line((x0, y, x0 + 1, y), fill=rgba(c[1])); d.line((x1 - 1, y, x1, y), fill=rgba(c[3]))
    for k in range(5): d.line((7 - k // 2, h - 2 - (4 - k), 8 + k // 2, h - 2 - (4 - k)), fill=(0, 0, 0, 0))
    if emblem:
        d.ellipse((5, 9, 10, 14), fill=rgba(trim[1])); d.rectangle((5, 11, 10, 12), fill=rgba(c[3])); d.point((7, 11), fill=rgba(trim[1])); d.point((8, 12), fill=rgba(trim[1]))
    if torn:
        for x, y in ((3, h - 12), (4, h - 11), (12, 14), (11, 15), (9, h - 9), (8, h - 8), (9, h - 8)): d.point((x, y), fill=(0, 0, 0, 0))
        d.polygon([(8, h), (13, h - 12), (15, h)], fill=(0, 0, 0, 0))
    return outline(im)


def lines(w, h, col, shape='box', faded=0, seed=3, thick=2):
    """battle field markings, w x h cells"""
    W, H = w * 16, h * 16; im = new(W, H); d = ImageDraw.Draw(im); q = rgba(col); m = 4; cx, cy = W / 2, H / 2
    if shape == 'box': d.rectangle((m, m, W - m - 1, H - m - 1), outline=q, width=thick)
    if shape == 'oct':
        k = 22; pts = [(m + k, m), (W - m - k, m), (W - m, m + k), (W - m, H - m - k), (W - m - k, H - m), (m + k, H - m), (m, H - m - k), (m, m + k)]; d.line(pts + pts[:2], fill=q, width=thick)
    if shape == 'dia': d.line([(cx, m), (W - m, cy), (cx, H - m), (m, cy), (cx, m), (W - m, cy)], fill=q, width=thick)
    if shape == 'round': d.ellipse((m, m, W - m, H - m), outline=q, width=thick)
    d.line((m, cy, W - m, cy), fill=q, width=thick); d.ellipse((cx - 20, cy - 20, cx + 20, cy + 20), fill=(0, 0, 0, 0), outline=q, width=thick); d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), outline=q, width=thick)
    if faded:
        r = random.Random(seed); px = im.load(); n = r.sample(range(4096), 4096)
        for y in range(H):
            for x in range(W):
                if px[x, y][3] and n[(min(x, W - 1 - x) // 3 * 7 + y // 3 * 131) % 4096] < 4096 * faded: px[x, y] = (0, 0, 0, 0)
    return im


def crate(c=((200, 160, 104), (160, 116, 72), (104, 72, 56)), ink=INK):
    im = new(16, 16); d = ImageDraw.Draw(im); a, b, k = c
    d.rectangle((1, 1, 14, 14), fill=rgba(b)); d.rectangle((1, 1, 14, 5), fill=rgba(a)); d.line((1, 6, 14, 6), fill=rgba(k)); d.line((4, 8, 11, 13), fill=rgba(a)); d.line((11, 8, 4, 13), fill=rgba(a)); d.rectangle((1, 7, 2, 14), fill=rgba(a)); d.rectangle((13, 7, 14, 14), fill=rgba(k)); d.line((1, 14, 14, 14), fill=rgba(k))
    return outline(im, ink)


def barrier():
    """road works fence, 32 x 16"""
    im = new(32, 16); d = ImageDraw.Draw(im)
    for x in (3, 25): d.rectangle((x, 3, x + 3, 14), fill=(136, 144, 160, 255)); d.line((x, 3, x, 14), fill=(208, 216, 224, 255))
    d.rectangle((1, 4, 30, 9), fill=(248, 208, 64, 255)); d.line((1, 4, 30, 4), fill=(255, 240, 160, 255))
    for x in range(3, 31, 8): d.polygon([(x, 9), (x + 3, 4), (x + 6, 4), (x + 3, 9)], fill=(56, 52, 64, 255))
    return outline(im)


def lantern(on=True):
    im = new(16, 16); d = ImageDraw.Draw(im)
    d.arc((5, 1, 10, 7), 180, 360, fill=(120, 116, 128, 255)); d.rectangle((4, 5, 11, 6), fill=(168, 164, 176, 255)); d.rectangle((5, 7, 10, 12), fill=(248, 216, 104, 255) if on else (96, 100, 120, 255)); d.rectangle((7, 8, 8, 11), fill=(255, 250, 220, 255) if on else (128, 132, 150, 255)); d.rectangle((4, 13, 11, 14), fill=(120, 116, 128, 255))
    return outline(im)


FIRE = ['................', '.......r........', '......rr........', '......rar..r....', '.....raar.rr....', '....raayarar....', '....rayyyaar....', '...raayyyyar....', '...rayywwyaar...', '...rayywwyyar...', '....rayywyar....', '.....raayar.....']
FIREC = dict(r=(216, 56, 32), a=(248, 136, 40), y=(248, 208, 72), w=(255, 248, 200))
def brazier(p, fire=FIREC):
    """fire bowl on a stone foot, 16 x 32"""
    im = Image.new('RGBA', (16, 32)); d = ImageDraw.Draw(im)
    d.rectangle((2, 15, 13, 17), fill=(*p[1], 255)); d.rectangle((9, 15, 13, 17), fill=(*p[2], 255)); d.rectangle((3, 18, 12, 20), fill=(*p[2], 255)); d.rectangle((9, 18, 12, 20), fill=(*p[3], 255)); d.rectangle((6, 21, 9, 26), fill=(*p[2], 255)); d.line((9, 21, 9, 26), fill=(*p[4], 255)); d.rectangle((3, 27, 12, 29), fill=(*p[2], 255)); d.line((3, 27, 9, 27), fill=(*p[1], 255)); d.line((3, 30, 12, 30), fill=(*p[4], 255))
    im = outline(im, p[0]); px = im.load()
    for y, r in enumerate(FIRE):
        for x, ch in enumerate(r):
            if ch != '.': px[x, y + 3] = (*fire[ch], 255)
    return im
