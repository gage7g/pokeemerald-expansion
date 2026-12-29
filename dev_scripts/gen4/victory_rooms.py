"""Shining Helix: the rooms of the MAREA League and the abandoned champion's room, each drawn as one picture (see Hall in victory_engine.py). No side effects on import."""
import math, random
import numpy as np
from PIL import Image, ImageDraw
import victory_art as art
from victory_art import INK, MARBLE, GOLD, brazier, rgba, new, outline, mix
from victory_engine import Hall, grab, grab_map

VOID = (16, 16, 24)


# ------------------------------------------------------------------ building blocks
def tiled(w, h, fn):
    """w x h cells; fn(x, y) -> colour, in pixels"""
    im = new(w * 16, h * 16); px = im.load()
    for y in range(h * 16):
        for x in range(w * 16): px[x, y] = rgba(fn(x, y))
    return im


def slabfloor(a, b, line, hi, size=16, speck=None, seed=1):
    """stone slabs in two tones (one 32 x 32 pattern, so it needs few tiles)"""
    r = random.Random(seed); sp = {(r.randrange(32), r.randrange(32)) for _ in range(22)}
    def f(x, y):
        u, v = x % 32, y % 32; i, j = u % size, v % size
        if i == size - 1 or j == size - 1: return line
        if i == 0 or j == 0: return hi
        if speck and (u, v) in sp: return speck
        return a if (u // size + v // size) % 2 else b
    return f


def planks_(a, b, c, k):
    def f(x, y):
        v = y % 8; row = y // 8 % 4; u = (x + row * 13) % 32
        if v == 7: return k
        if u == 0: return k
        if v == 0: return a
        return c if (u * 7 + row * 5 + v // 3 * 11) % 17 == 0 else b
    return f


def sand(a, b, c, seed=2):
    r = random.Random(seed); m = [[a] * 32 for _ in range(32)]
    for _ in range(26):
        x, y, n = r.randrange(32), r.randrange(32), r.randint(1, 3); col = r.choice((b, b, c))
        for i in range(n): m[y][(x + i) % 32] = col
    return lambda x, y: m[y % 32][x % 32]


def edge(h, x0, y0, x1, y1, rim, side, th=5):
    """wall tops round the floor cells x0..x1, y0..y1 (left, right, bottom), seen from above"""
    d = ImageDraw.Draw(h.base); X0, Y0, X1, Y1 = x0 * 16, y0 * 16, x1 * 16 + 15, y1 * 16 + 15
    for k in range(th):
        c = rgba(rim[0] if k == 0 else rim[1] if k < th - 1 else side)
        d.line((X0 - 1 - k, Y0, X0 - 1 - k, Y1 + 1 + k), fill=c); d.line((X1 + 1 + k, Y0, X1 + 1 + k, Y1 + 1 + k), fill=c); d.line((X0 - 1 - k, Y1 + 1 + k, X1 + 1 + k, Y1 + 1 + k), fill=c)
    for y in range(Y0, Y1 + 1):                                                     # shade along the left wall and under the back wall
        for x in range(X0, X0 + 5): q = h.base.getpixel((x, y)); h.base.putpixel((x, y), rgba(mix(q[:3], (0, 0, 0), .22)))
    for x in range(X0 + 5, X1 + 1):
        for y in range(Y0, Y0 + 5): q = h.base.getpixel((x, y)); h.base.putpixel((x, y), rgba(mix(q[:3], (0, 0, 0), .22)))


def doorframe(frame, leaf, light=(248, 96, 56)):
    """48 x 48 door in a back wall: (closed, open); the passage is the middle cell, rows 1 and 2"""
    out = []
    a, b, c, k = frame; p, q, s = leaf
    for op in (0, 1):
        im = new(48, 48); d = ImageDraw.Draw(im)
        d.rectangle((8, 8, 39, 47), fill=rgba(b)); d.rectangle((6, 6, 41, 13), fill=rgba(a)); d.line((6, 12, 41, 12), fill=rgba(b)); d.line((6, 13, 41, 13), fill=rgba(c)); d.line((8, 14, 8, 47), fill=rgba(a)); d.line((9, 14, 9, 47), fill=rgba(a)); d.rectangle((36, 14, 39, 47), fill=rgba(c))
        d.polygon([(12, 6), (18, 1), (29, 1), (35, 6)], fill=rgba(a)); d.rectangle((21, 3, 26, 9), fill=rgba(light)); d.rectangle((22, 4, 23, 5), fill=(255, 240, 216, 255))
        d.rectangle((6, 44, 13, 47), fill=rgba(a)); d.rectangle((34, 44, 41, 47), fill=rgba(b))
        if op:
            d.rectangle((14, 17, 33, 47), fill=rgba(VOID)); d.rectangle((14, 40, 33, 47), fill=rgba(mix(VOID, b, .35))); d.rectangle((14, 44, 33, 47), fill=rgba(mix(VOID, b, .6)))
        else:
            d.rectangle((14, 17, 33, 47), fill=rgba(p)); d.rectangle((14, 17, 33, 18), fill=rgba(s)); d.rectangle((16, 21, 21, 44), fill=rgba(q)); d.rectangle((26, 21, 31, 44), fill=rgba(q)); d.rectangle((23, 17, 24, 47), fill=rgba(k))
            d.ellipse((18, 26, 29, 37), fill=rgba(a), outline=rgba(k)); d.line((18, 31, 29, 31), fill=rgba(k)); d.line((18, 32, 29, 32), fill=rgba(k)); d.ellipse((21, 29, 26, 34), fill=rgba(light), outline=rgba(k))
        out.append(outline(im, k))
    return out


def shutter(w, a, b, c, k):
    """closed way in, w cells x 2 rows, seen from inside (the top of a steel shutter)"""
    im = new(w * 16, 32); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w * 16, 31), fill=rgba(VOID)); d.rectangle((0, 0, w * 16 - 1, 4), fill=rgba(a)); d.line((0, 0, w * 16, 0), fill=rgba(k)); d.line((0, 5, w * 16, 5), fill=rgba(k)); d.line((0, 4, w * 16, 4), fill=rgba(c))
    for x in range(4, w * 16, 12): d.rectangle((x, 1, x + 5, 3), fill=rgba(b))
    return im


def finish_room(h, mid, door, sh, steps, attr_open=0x60):
    """the two swaps every League room has: 'open' (the way on) and 'shut' (the way in, closed)"""
    a = h.alt('open', mid, 0, mid, 2); a.top.paste(door[1].crop((16, 0, 32, 48)), (0, 0)); a.solid[2, 0] = 0; a.attr[2, 0] = attr_open
    b = h.alt('shut', mid - 1, h.h - 2, mid + 1, h.h - 1); b.base.paste(sh, (0, 0)); b.top = new(48, 32); b.over = new(48, 32); b.solid[:] = 1; b.attr[:] = 0
    h.steps = steps


def entry(h, mid, fn, rim, side):
    """three cells wide way in through the lower wall"""
    y = h.h - 2; h.base.paste(tiled(3, 2, lambda i, j: fn(i + (mid - 1) * 16, j + y * 16)), ((mid - 1) * 16, y * 16)); h.open(mid - 1, y, mid + 1, y + 1)
    d = ImageDraw.Draw(h.base); X0, X1 = (mid - 1) * 16, (mid + 2) * 16 - 1
    for x, s in ((X0, 1), (X1, -1)):
        for k in range(4): d.line((x + s * k - s, y * 16 + 1, x + s * k - s, y * 16 + 31), fill=rgba((side, rim[1], rim[0], side)[k]))
    for i in (-1, 0, 1): h.solid[y + 1, mid + i] = 0; h.attr[y + 1, mid + i] = 0x65


# ------------------------------------------------------------------ props
def gear(r, c, teeth=8):
    a, b, k, s = c; n = r * 2 + 6; im = new(n, n); d = ImageDraw.Draw(im); m = n / 2 - .5
    for i in range(teeth):
        t = 2 * math.pi * i / teeth; u, v = math.cos(t), math.sin(t); w = r * .26
        d.polygon([(m + u * (r + 2) - v * w, m + v * (r + 2) + u * w), (m + u * (r + 2) + v * w, m + v * (r + 2) - u * w), (m + u * r * .6 + v * w * 1.3, m + v * r * .6 - u * w * 1.3), (m + u * r * .6 - v * w * 1.3, m + v * r * .6 + u * w * 1.3)], fill=rgba(b))
    d.ellipse((m - r * .82, m - r * .82, m + r * .82, m + r * .82), fill=rgba(b)); d.arc((m - r * .74, m - r * .74, m + r * .74, m + r * .74), 150, 320, fill=rgba(a), width=2); d.arc((m - r * .74, m - r * .74, m + r * .74, m + r * .74), 330, 140, fill=rgba(s), width=2)
    d.ellipse((m - r * .32, m - r * .32, m + r * .32, m + r * .32), fill=rgba(k)); d.ellipse((m - r * .16, m - r * .16, m + r * .16, m + r * .16), fill=rgba(a))
    return outline(im, k)


def girder(h, c):
    """steel post, 16 wide"""
    a, b, k, s = c; im = new(16, h); d = ImageDraw.Draw(im); d.rectangle((3, 1, 12, h - 2), fill=rgba(b)); d.rectangle((3, 1, 5, h - 2), fill=rgba(a)); d.rectangle((11, 1, 12, h - 2), fill=rgba(s))
    for y in range(6, h - 10, 12): d.line((6, y, 10, y + 8), fill=rgba(s)); d.line((10, y, 6, y + 8), fill=rgba(k))
    d.rectangle((1, 1, 14, 4), fill=rgba(a)); d.line((1, 4, 14, 4), fill=rgba(s)); d.rectangle((1, h - 7, 14, h - 2), fill=rgba(b)); d.line((1, h - 7, 14, h - 7), fill=rgba(a)); d.line((1, h - 2, 14, h - 2), fill=rgba(s))
    return outline(im, k)


def anvil(c):
    a, b, k, s = c; im = new(32, 24); d = ImageDraw.Draw(im); d.polygon([(2, 6), (8, 4), (28, 4), (28, 10), (20, 12), (11, 12)], fill=rgba(b)); d.line((8, 4, 28, 4), fill=rgba(a)); d.line((8, 5, 28, 5), fill=rgba(a)); d.rectangle((12, 12, 19, 16), fill=rgba(s)); d.rectangle((8, 17, 24, 21), fill=rgba(b)); d.line((8, 17, 24, 17), fill=rgba(a)); d.line((8, 21, 24, 21), fill=rgba(s))
    return outline(im, k)


def ore(p, gem, seed=1):
    """heap of rock with ore, 32 x 24"""
    r = random.Random(seed); im = new(32, 24)
    for x, y, q in ((9, 16, 7), (22, 16, 7), (16, 10, 7), (5, 19, 4), (27, 19, 4)):
        t = new(32, 24); d = ImageDraw.Draw(t); pts = [(x + math.cos(i * 1.05 + r.random() * .4) * q, y + math.sin(i * 1.05 + r.random() * .4) * q * .82) for i in range(6)]; d.polygon(pts, fill=rgba(p[2])); d.polygon([(x - q * .6, y - q * .5), (x + q * .1, y - q * .8), (x, y), (x - q * .5, y + q * .2)], fill=rgba(p[1])); d.line((x + q * .5, y - q * .2, x + q * .3, y + q * .6), fill=rgba(p[3]), width=2)
        im.alpha_composite(outline(t, p[0]))
    d = ImageDraw.Draw(im)
    for x, y in ((10, 14), (21, 17), (17, 8), (25, 13)): d.polygon([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)], fill=rgba(gem[1]), outline=rgba(gem[2])); d.point((x - 1, y - 1), fill=rgba(gem[0]))
    return im


def cloud(w, h, seed, c=((255, 255, 255), (224, 236, 248), (184, 208, 236))):
    r = random.Random(seed); im = new(w, h); a = np.zeros((h, w))
    n = max(3, w // 9)
    for i in range(n):
        cx = w * (.18 + .64 * i / (n - 1)); q = h * (.24 + .2 * math.sin(math.pi * (i + .5) / n) + .06 * r.random()); cy = h * .62 - q * .35
        y, x = np.mgrid[0:h, 0:w]; a = np.maximum(a, ((x - cx) / (q * 1.35)) ** 2 + ((y - cy) / q) ** 2 < 1)
    a[int(h * .74):] = 0; px = im.load()
    for y in range(h):
        for x in range(w):
            if a[y, x]: up = y > 1 and a[y - 2, x]; dn = y + 3 < h and a[y + 3, x]; px[x, y] = rgba(c[0] if not (y > h * .5) and dn else c[1] if dn or not up else c[2])
    return im


def flagpole(c, trim=GOLD, right=True):
    """tall pole with a long streamer, 32 x 48"""
    im = new(32, 48); d = ImageDraw.Draw(im); d.rectangle((6, 3, 8, 45), fill=(216, 212, 220, 255)); d.line((8, 3, 8, 45), fill=(144, 140, 156, 255)); d.ellipse((5, 0, 9, 4), fill=rgba(trim[1])); d.rectangle((4, 43, 10, 46), fill=(168, 164, 176, 255))
    for x in range(10, 30):
        t = (x - 10) / 20; y0 = 6 + 2.4 * math.sin(t * 6) + t * 3; y1 = 20 - t * 5 + 2.4 * math.sin(t * 6)
        d.line((x, y0, x, y1), fill=rgba(c[2])); k = math.cos(t * 6)
        if k > .3: d.line((x, y0 + 2, x, y1 - 2), fill=rgba(c[1]))
        if k < -.5: d.line((x, y0 + 2, x, y1 - 2), fill=rgba(c[3]))
        d.point((x, int(y0)), fill=rgba(trim[2])); d.point((x, int(y1)), fill=rgba(trim[2]))
    im = outline(im); return im if right else im.transpose(Image.FLIP_LEFT_RIGHT)


def planter(w, leaf, bloom, box, seed=1):
    """long flower box, w cells x 24"""
    W = w * 16; im = new(W, 28); d = ImageDraw.Draw(im); r = random.Random(seed)
    for x in range(3, W - 3, 5):
        y = r.randint(7, 11); d.ellipse((x - 4, y - 2, x + 4, y + 8), fill=rgba(leaf[1])); d.arc((x - 4, y - 2, x + 4, y + 8), 180, 280, fill=rgba(leaf[0])); d.arc((x - 4, y - 2, x + 4, y + 8), 0, 100, fill=rgba(leaf[2]))
    for x in range(5, W - 4, 9):
        y = r.randint(5, 10); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=rgba(bloom[1])); d.point((x - 1, y - 1), fill=rgba(bloom[0])); d.point((x, y), fill=rgba(bloom[2]))
    d.rectangle((1, 15, W - 2, 25), fill=rgba(box[2])); d.rectangle((1, 15, W - 2, 17), fill=rgba(box[1])); d.rectangle((1, 24, W - 2, 25), fill=rgba(box[3]))
    for x in range(15, W - 2, 16): d.line((x, 18, x, 25), fill=rgba(box[3]))
    return outline(im, box[0])


def bookcase(w, seed=1, c=((152, 104, 88), (112, 72, 72), (72, 44, 56), (40, 28, 44))):
    """w cells x 48"""
    W = w * 16; im = new(W, 48); d = ImageDraw.Draw(im); a, b, s, k = c; r = random.Random(seed)
    d.rectangle((0, 0, W - 1, 47), fill=rgba(b)); d.rectangle((0, 0, W - 1, 4), fill=rgba(a)); d.line((0, 5, W, 5), fill=rgba(k))
    cols = [(168, 72, 88), (96, 88, 160), (88, 136, 120), (184, 152, 88), (136, 80, 136)]
    M = 24 if w % 2 else 32
    for x0 in range(0, W, M):
        for y0 in (7, 20, 33):
            d.rectangle((x0 + 2, y0, x0 + M - 3, y0 + 11), fill=rgba(k)); x = x0 + 3; rr = random.Random((y0 * 7 + x0 // M % 2 + seed))
            while x < x0 + M - 5:
                n = rr.choice((2, 3, 3)); t = rr.choice((0, 1, 2)); col = rr.choice(cols)
                if rr.random() < .12: x += 3; continue
                n = min(n, x0 + M - 4 - x); d.rectangle((x, y0 + 1 + t, x + n - 1, y0 + 10), fill=rgba(col)); d.line((x, y0 + 1 + t, x, y0 + 10), fill=rgba(mix(col, (255, 255, 255), .3))); x += n
            d.line((x0 + 2, y0 + 12, x0 + M - 3, y0 + 12), fill=rgba(a))
        d.line((x0, 6, x0, 47), fill=rgba(a)); d.line((x0 + M - 1, 6, x0 + M - 1, 47), fill=rgba(s))
    d.line((0, 47, W, 47), fill=rgba(k))
    return im


def candles(flame=((248, 248, 255), (168, 136, 248), (112, 80, 208)), metal=((200, 176, 120), (144, 112, 88), INK)):
    """three-armed candle stand, 16 x 32"""
    im = new(16, 32); d = ImageDraw.Draw(im); a, b, k = metal
    d.rectangle((7, 10, 8, 27), fill=rgba(a)); d.line((8, 10, 8, 27), fill=rgba(b)); d.arc((2, 6, 13, 18), 0, 180, fill=rgba(a), width=2); d.rectangle((4, 28, 11, 29), fill=rgba(a)); d.line((4, 30, 11, 30), fill=rgba(b))
    for x in (2, 7, 12): y = 9 if x != 7 else 6; d.rectangle((x, y, x + 1, y + 3), fill=(240, 236, 224, 255))
    im = outline(im, k); d = ImageDraw.Draw(im)
    for x in (2, 7, 12): y = 9 if x != 7 else 6; d.rectangle((x, y - 4, x + 1, y - 1), fill=rgba(flame[1])); d.rectangle((x, y - 2, x + 1, y - 1), fill=rgba(flame[0])); d.point((x, y - 5), fill=rgba(flame[2]))
    return im


def window(c=((168, 160, 224), (96, 88, 168), (56, 48, 112)), moon=True, frame=((152, 104, 88), (72, 44, 56), (40, 28, 44))):
    """tall pointed window, 32 x 40"""
    im = new(32, 40); d = ImageDraw.Draw(im); d.polygon([(4, 39), (4, 14), (16, 2), (27, 14), (27, 39)], fill=rgba(frame[0])); d.polygon([(7, 36), (7, 15), (16, 6), (24, 15), (24, 36)], fill=rgba(c[2]))
    d.polygon([(7, 36), (7, 26), (24, 15), (24, 36)], fill=rgba(c[1]))
    if moon: d.ellipse((12, 11, 20, 19), fill=(248, 244, 216, 255)); d.ellipse((15, 10, 22, 17), fill=rgba(c[2]))
    for x, y in ((9, 22), (22, 24), (10, 30)): d.point((x, y), fill=rgba(c[0]))
    d.rectangle((15, 6, 16, 36), fill=rgba(frame[1])); d.rectangle((7, 24, 24, 25), fill=rgba(frame[1])); d.line((4, 38, 27, 38), fill=rgba(frame[1]))
    return outline(im, frame[2])


def armchair(c=((136, 88, 160), (96, 56, 128), (64, 36, 96)), k=INK):
    im = new(32, 28); d = ImageDraw.Draw(im); d.rounded_rectangle((5, 1, 26, 20), 5, fill=rgba(c[1])); d.arc((6, 2, 25, 18), 180, 300, fill=rgba(c[0]), width=2); d.rectangle((8, 13, 23, 20), fill=rgba(c[0])); d.rounded_rectangle((2, 10, 8, 24), 3, fill=rgba(c[1])); d.rounded_rectangle((23, 10, 29, 24), 3, fill=rgba(c[2])); d.rectangle((8, 20, 23, 25), fill=rgba(c[2])); d.line((3, 11, 6, 10), fill=rgba(c[0]))
    return outline(im, k)


def crystal(c, h=48, w=16):
    """clear crystal column"""
    im = new(w, h); d = ImageDraw.Draw(im); hi, a, b, s, k = c; m = w // 2
    d.polygon([(m - 1, 1), (2, 9), (2, h - 8), (m - 1, h - 3)], fill=rgba(a)); d.polygon([(m, 1), (w - 3, 9), (w - 3, h - 8), (m, h - 3)], fill=rgba(b)); d.polygon([(w - 6, 6), (w - 3, 9), (w - 3, h - 8), (w - 6, h - 5)], fill=rgba(s)); d.line((4, 11, 4, h - 14), fill=rgba(hi)); d.line((5, 11, 5, h - 24), fill=rgba(hi)); d.line((m - 1, 3, m - 1, h - 4), fill=rgba(hi))
    d.rectangle((1, h - 7, w - 2, h - 2), fill=rgba(MARBLE[2])); d.line((1, h - 7, w - 2, h - 7), fill=rgba(MARBLE[1])); d.line((1, h - 2, w - 2, h - 2), fill=rgba(MARBLE[4]))
    return outline(im, k)


def pool(h, x0, y0, x1, y1, c, rim, seed=1, spots=True):
    """sunken basin over whole cells: c = (deep, water, light, glint)"""
    r = random.Random(seed); W, H = (x1 - x0 + 1) * 16, (y1 - y0 + 1) * 16; im = new(W, H); d = ImageDraw.Draw(im)
    pat = [[c[1]] * 32 for _ in range(16)]
    for _ in range(9):
        x, y, n = r.randrange(32), r.randrange(1, 15), r.randint(3, 6)
        for i in range(n): pat[y][(x + i) % 32] = c[2] if i not in (1, 2) else c[3]
    px = im.load()
    for y in range(H):
        for x in range(W): px[x, y] = rgba(pat[y % 16][(x + (y // 16) * 13 * 0) % 32])
    d.rectangle((0, 0, W - 1, H - 1), outline=rgba(rim[2])); d.rectangle((1, 1, W - 2, H - 2), outline=rgba(rim[0])); d.rectangle((2, 2, W - 3, H - 3), outline=rgba(rim[1])); d.line((3, 3, W - 4, 3), fill=rgba(rim[2])); d.rectangle((3, 4, W - 4, 8), fill=rgba(c[0])); d.rectangle((3, 4, 4, H - 4), fill=rgba(c[0]))
    if spots:
        for _ in range(max(1, W * H // 1600)): x, y, q = r.randint(8, W - 10), r.randint(12, H - 8), r.randint(1, 3); d.ellipse((x - q, y - q, x + q, y + q), outline=rgba(c[3])); 
    h.base.alpha_composite(im, (x0 * 16, y0 * 16)); h.solid[y0:y1 + 1, x0:x1 + 1] = 1


def light(im, cx, cy, rx, ry, col, k=.35, dither=True):
    """brightens an ellipse (pixels)"""
    q = im.load(); W, H = im.size
    for y in range(max(0, int(cy - ry)), min(H, int(cy + ry) + 1)):
        for x in range(max(0, int(cx - rx)), min(W, int(cx + rx) + 1)):
            e = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if e < .62 or e < 1 and (x + y) % 2 == 0: q[x, y] = rgba(mix(q[x, y][:3], col, k))


def wallpaint(h, im): h.base.alpha_composite(im, (0, 0)); h.solid[0:3] = 1


# ------------------------------------------------------------------ the rooms
STEEL = ((216, 220, 228), (152, 160, 176), (48, 48, 64), (96, 104, 124))


def forge():
    """HANK: ground and steel, a forge dug into the mountain"""
    h = Hall('LeagueForge', 17, 19, VOID); F = sand((200, 168, 120), (216, 188, 140), (176, 140, 100)); m = 8
    h.base.paste(tiled(15, 14, F), (16, 48)); h.open(1, 3, 15, 16)
    wall = art.hallwall(17, ((168, 140, 116), (136, 108, 96), (96, 76, 80), (56, 44, 56)), ((216, 220, 228), (152, 160, 176), (96, 104, 124), (48, 48, 64)), None, 32); wallpaint(h, wall)
    for x, y, r in ((20, 10, 11), (44, 22, 8), (222, 10, 11), (206, 24, 7)): g = gear(r, STEEL); h.base.alpha_composite(g, (x, y))
    # trodden earth ring with steel plates at its corners
    d = ImageDraw.Draw(h.base); X0, Y0, X1, Y1 = 4 * 16, 6 * 16, 13 * 16 - 1, 14 * 16 - 1
    P = slabfloor((168, 172, 184), (156, 160, 172), (112, 116, 132), (200, 204, 212), 16)
    for x0, y0 in ((4, 6), (11, 6), (4, 12), (11, 12)): h.base.paste(tiled(2, 2, P), (x0 * 16, y0 * 16))
    L = art.lines(9, 8, (120, 76, 56), 'box'); h.base.alpha_composite(L, (64, 96))
    edge(h, 1, 3, 15, 16, ((216, 220, 228), (152, 160, 176)), (48, 48, 64)); entry(h, m, F, ((216, 220, 228), (152, 160, 176)), (48, 48, 64))
    rock = [(56, 44, 48), (184, 148, 120), (144, 108, 92), (104, 76, 76), (80, 60, 64)]; gm = ((255, 244, 200), (240, 184, 72), (160, 96, 48)); bl = ((240, 252, 255), (136, 200, 224), (64, 112, 152))
    sh = .74
    for x in (2, 14):
        for y in (4, 9): h.put(girder(48, STEEL), x, y, 1, 2, sh)
    h.put(ore(rock, gm, 1), 1, 14, 1, 0, sh, 0, 6); h.put(ore(rock, bl, 2), 14, 14, 1, 0, sh, 0, 6); h.put(ore(rock, bl, 3), 1, 7, 1, 0, sh, 0, 4); h.put(ore(rock, gm, 4), 14, 7, 1, 0, sh, 0, 4)
    h.put(anvil(STEEL), 4, 4, 1, 0, sh, 0, 4); h.put(anvil(STEEL), 11, 4, 1, 0, sh, 0, 4)
    door = doorframe(((216, 220, 228), (152, 160, 176), (96, 104, 124), (48, 48, 64)), ((176, 144, 104), (200, 168, 120), (128, 96, 80)), (240, 152, 56)); h.put(door[0], m - 1, 0, 0)
    finish_room(h, m, door, shutter(3, *STEEL[:2], STEEL[3], STEEL[2]), 5); h.boss = (m, 6); return h


def sky():
    """KAITO: flying, an open platform above the clouds"""
    h = Hall('LeagueSky', 19, 21, (120, 176, 232)); m = 9
    d = ImageDraw.Draw(h.base); W, H = 19 * 16, 21 * 16
    for i, c in enumerate(((104, 160, 224), (120, 176, 232), (144, 196, 240), (168, 212, 244))): d.rectangle((0, i * 88, W, H), fill=rgba(c))
    for i, (x, y, w, q) in enumerate(((-10, 10, 72, 32), (236, 4, 80, 34), (-22, 92, 60, 28), (268, 120, 58, 28), (-12, 180, 66, 30), (250, 206, 70, 30), (6, 268, 84, 36), (212, 280, 88, 36), (60, 306, 60, 28), (186, 246, 48, 22))): h.base.alpha_composite(cloud(w, q, i), (max(0, x), y), (max(0, -x), 0))
    # stone deck: an octagon, its thickness below
    k = 40; X0, Y0, X1, Y1 = 32, 40, W - 33, 16 * 16 + 7; oct_ = lambda e, dy=0: [(X0 + k, Y0 + e + dy), (X1 - k, Y0 + e + dy), (X1 - e, Y0 + k + dy), (X1 - e, Y1 - k + dy), (X1 - k, Y1 - e + dy), (X0 + k, Y1 - e + dy), (X0 + e, Y1 - k + dy), (X0 + e, Y0 + k + dy)]
    d.polygon(oct_(0, 14), fill=rgba((72, 84, 128))); d.polygon(oct_(0, 11), fill=rgba((112, 124, 164))); d.polygon(oct_(0, 5), fill=rgba((152, 164, 196)))
    F = slabfloor((232, 236, 240), (220, 226, 234), (188, 196, 212), (248, 250, 252)); mask = Image.new('L', (W, H)); ImageDraw.Draw(mask).polygon(oct_(0), fill=255); h.base.paste(tiled(19, 21, F), (0, 0), mask)
    d.line(oct_(1) + oct_(1)[:1], fill=rgba((72, 84, 128))); d.line(oct_(3) + oct_(3)[:1], fill=rgba((104, 160, 200)), width=2)
    h.base.alpha_composite(art.lines(9, 8, (72, 136, 184), 'round').resize((144, 128), 0), (80, 96))
    for y in range(3, 17):                                                          # where one can stand
        for x in range(19):
            if all(mask.getpixel((x * 16 + i, min(y * 16 + j, H - 1))) for i in (1, 14) for j in (1, 14)): h.solid[y, x] = 0
    # the walk up to the deck
    bare = h.base.copy(); br = art.bridge_v(5, MARBLE, ((236, 224, 200), (212, 196, 172), (168, 152, 144))); h.base.alpha_composite(br, ((m - 1) * 16, 16 * 16 + 8 - 8)); h.open(m - 1, 16, m + 1, 20)
    for i in (-1, 0, 1): h.attr[20, m + i] = 0x65
    # wind gate at the back: two pillars and a curved beam round the door
    door = doorframe(((248, 240, 216), (216, 200, 176), (160, 144, 144), INK), ((112, 168, 208), (152, 200, 228), (72, 120, 168)), (248, 208, 88))
    back = art.hallwall(9, ((176, 204, 224), (144, 176, 208), (104, 132, 172), (72, 84, 128)), ((248, 250, 252), (216, 224, 236), (152, 164, 196), (72, 84, 128)), None, 16); h.base.alpha_composite(back, (5 * 16, 0)); h.solid[0:3] = 1
    h.put(door[0], m - 1, 0, 0)
    blue = ((40, 56, 104), (120, 184, 232), (72, 128, 200), (48, 84, 152)); sh = .82
    for x in (5, 13): h.put(art.column(MARBLE, 48, band=GOLD), x, 1, 1, 2, sh)
    for x, r in ((3, False), (14, True)): h.put(flagpole(blue, right=r), x, 4, 1, 2, sh); h.put(flagpole(blue, right=r), x, 11, 1, 2, sh)
    for x, r in ((3, 1), (14, 1)):
        for y in (6, 13): pass
    s = shutter(3, (248, 250, 252), (152, 164, 196), (152, 164, 196), (72, 84, 128)); q = s.load()
    finish_room(h, m, door, s, 6); a = h.alt('shut', m - 1, 17, m + 1, 20); a.base = bare.crop(((m - 1) * 16, 17 * 16, (m + 2) * 16, 21 * 16)); a.solid[:] = 1; a.attr[:] = 0      # the walk pulls back: only sky
    h.boss = (m, 6); return h


def garden():
    """MIRA: poison, a glasshouse full of flowers better left alone"""
    h = Hall('LeagueGarden', 17, 18, VOID); m = 8; F = slabfloor((112, 136, 120), (104, 128, 112), (72, 92, 88), (136, 160, 140), 16, (92, 116, 104))
    h.base.paste(tiled(15, 13, F), (16, 48)); h.open(1, 3, 15, 15)
    # glass wall with leaves behind it
    w = new(17 * 16, 48); d = ImageDraw.Draw(w); d.rectangle((0, 0, 272, 47), fill=rgba((56, 84, 84))); r = random.Random(5)
    for i in range(17):
        for _ in range(3): x, y = i * 16 + r.randint(0, 12), r.randint(12, 32); d.ellipse((x - 5, y - 4, x + 5, y + 6), fill=rgba(r.choice(((64, 112, 88), (80, 136, 96), (48, 88, 80)))))
    d.rectangle((0, 0, 272, 6), fill=rgba((216, 224, 216))); d.line((0, 7, 272, 7), fill=rgba((136, 152, 152))); d.line((0, 8, 272, 8), fill=rgba((40, 48, 60)))
    for x in range(0, 272, 16): d.rectangle((x, 8, x + 1, 38), fill=rgba((216, 224, 216))); d.line((x + 2, 9, x + 2, 38), fill=rgba((40, 48, 60))); d.line((x + 6, 26, x + 13, 13), fill=rgba((136, 176, 168)))
    d.rectangle((0, 37, 272, 47), fill=rgba((168, 176, 168))); d.line((0, 37, 272, 37), fill=rgba((216, 224, 216))); d.rectangle((0, 44, 272, 46), fill=rgba((104, 116, 120))); d.line((0, 47, 272, 47), fill=rgba((40, 48, 60)))
    wallpaint(h, w)
    PO = ((88, 40, 112), (136, 72, 160), (176, 112, 200), (232, 184, 240)); R = ((200, 208, 200), (136, 152, 152), (56, 64, 76))
    pool(h, 2, 5, 3, 13, PO, R, 1); pool(h, 13, 5, 14, 13, PO, R, 2)
    h.base.alpha_composite(art.lines(7, 7, (184, 136, 208), 'oct', 0), (5 * 16, 6 * 16))
    edge(h, 1, 3, 15, 15, ((216, 224, 216), (136, 152, 152)), (40, 48, 60)); entry(h, m, F, ((216, 224, 216), (136, 152, 152)), (40, 48, 60))
    leaf = ((136, 200, 112), (80, 144, 96), (48, 96, 80)); box = [(40, 48, 60), (200, 208, 200), (152, 164, 160), (104, 116, 120)]; v = ((255, 224, 255), (216, 120, 200), (248, 224, 96)); b = ((240, 232, 255), (144, 104, 216), (248, 224, 96)); sh = .74
    h.put(planter(3, leaf, v, box, 1), 2, 3, 1, 0, sh, 0, 2); h.put(planter(3, leaf, b, box, 2), 12, 3, 1, 0, sh, 0, 2)
    h.put(planter(3, leaf, b, box, 3), 2, 14, 1, 0, sh, 0, 2); h.put(planter(3, leaf, v, box, 4), 12, 14, 1, 0, sh, 0, 2)
    for x, y, k in ((2, 7, 0), (13, 7, 1), (3, 11, 1), (14, 11, 0)): h.put(lily(k), x, y, 0, 0)
    for x in (5, 11): h.put(bulb(), x, 3, 1, 1, sh)
    door = doorframe(((216, 224, 216), (168, 176, 168), (104, 116, 120), (40, 48, 60)), ((136, 88, 160), (168, 120, 192), (88, 48, 112)), (152, 232, 120)); h.put(door[0], m - 1, 0, 0)
    finish_room(h, m, door, shutter(3, (216, 224, 216), (136, 152, 152), (104, 116, 120), (40, 48, 60)), 5); h.boss = (m, 6); return h


def lily(k):
    im = new(16, 16); d = ImageDraw.Draw(im); d.ellipse((2, 5, 13, 13), fill=rgba((80, 144, 96)), outline=rgba((48, 96, 80))); d.polygon([(8, 9), (15, 6), (15, 10)], fill=(0, 0, 0, 0))
    if k: d.ellipse((4, 4, 9, 9), fill=rgba((248, 192, 232))); d.ellipse((5, 5, 8, 8), fill=rgba((255, 240, 255)))
    return im


def bulb():
    """glass flask on a stand, 16 x 32"""
    im = new(16, 32); d = ImageDraw.Draw(im); d.rectangle((6, 2, 9, 9), fill=rgba((200, 224, 224))); d.ellipse((2, 7, 13, 19), fill=rgba((168, 112, 200))); d.chord((2, 7, 13, 19), 180, 360, fill=rgba((200, 224, 224))); d.arc((3, 8, 12, 18), 150, 230, fill=(255, 255, 255, 255)); d.rectangle((5, 1, 10, 2), fill=rgba((160, 112, 80))); d.rectangle((3, 20, 12, 22), fill=rgba((200, 208, 200))); d.rectangle((6, 23, 9, 27), fill=rgba((152, 164, 160))); d.rectangle((3, 28, 12, 30), fill=rgba((152, 164, 160))); d.line((3, 28, 12, 28), fill=rgba((200, 208, 200)))
    d.point((6, 15), fill=rgba((248, 216, 255))); d.point((9, 13), fill=rgba((248, 216, 255)))
    return outline(im, (40, 48, 60))


def library():
    """LUCIEN: ghost, a reading room at midnight"""
    h = Hall('LeagueLibrary', 17, 19, VOID); m = 8; F = planks_((128, 100, 128), (104, 80, 112), (92, 68, 100), (68, 48, 80))
    h.base.paste(tiled(15, 14, F), (16, 48)); h.open(1, 3, 15, 16)
    wall = new(272, 48); d = ImageDraw.Draw(wall); d.rectangle((0, 0, 272, 47), fill=rgba((80, 64, 112)))
    for x in range(0, 272, 8): d.line((x, 6, x, 40), fill=rgba((92, 76, 128)))
    d.rectangle((0, 0, 272, 4), fill=rgba((152, 104, 88))); d.line((0, 5, 272, 5), fill=rgba((40, 28, 44))); d.rectangle((0, 40, 272, 46), fill=rgba((112, 72, 72))); d.line((0, 40, 272, 40), fill=rgba((152, 104, 88))); d.line((0, 47, 272, 47), fill=rgba((40, 28, 44)))
    wallpaint(h, wall)
    for x in (4, 11): h.base.alpha_composite(window(), (x * 16, 2))
    # round rug
    d = ImageDraw.Draw(h.base); cx, cy = m * 16 + 8, 10 * 16
    for q, c in ((78, (56, 40, 72)), (76, (200, 176, 120)), (73, (88, 48, 112)), (64, (104, 60, 128)), (54, (200, 176, 120)), (52, (88, 48, 112))): d.ellipse((cx - q, cy - q * .82, cx + q, cy + q * .82), fill=rgba(c))
    for i in range(16): t = i * math.pi / 8; x, y = cx + math.cos(t) * 59, cy + math.sin(t) * 59 * .82; d.polygon([(x, y - 3), (x + 3, y), (x, y + 3), (x - 3, y)], fill=rgba((200, 176, 120)))
    d.line((cx - 50, cy, cx + 50, cy), fill=rgba((200, 176, 232)), width=2); d.ellipse((cx - 20, cy - 17, cx + 20, cy + 17), fill=rgba((88, 48, 112)), outline=rgba((200, 176, 232)), width=2); d.ellipse((cx - 7, cy - 6, cx + 7, cy + 6), outline=rgba((200, 176, 232)), width=2)
    edge(h, 1, 3, 15, 16, ((152, 104, 88), (112, 72, 72)), (40, 28, 44)); entry(h, m, F, ((152, 104, 88), (112, 72, 72)), (40, 28, 44))
    for x, y in ((2, 11), (14, 11), (5, 4), (11, 4)): light(h.base, x * 16 + 8, y * 16 + 26, 26, 17, (176, 144, 248), .34)
    sh = .70
    h.put(bookcase(3, 1), 1, 1, 1, 0, sh); h.put(bookcase(3, 2), 13, 1, 1, 0, sh); h.put(bookcase(2, 3), 1, 6, 1, 1, sh); h.put(bookcase(2, 4), 14, 6, 1, 1, sh); h.put(bookcase(2, 5), 1, 13, 1, 1, sh); h.put(bookcase(2, 6), 14, 13, 1, 1, sh)
    for x, y in ((2, 11), (14, 11), (5, 4), (11, 4)): h.put(candles(), x, y, 1, 1, sh)
    door = doorframe(((200, 176, 120), (152, 104, 88), (112, 72, 72), (40, 28, 44)), ((88, 48, 112), (120, 76, 144), (56, 36, 80)), (168, 136, 248)); h.put(door[0], m - 1, 0, 0)
    finish_room(h, m, door, shutter(3, (152, 104, 88), (112, 72, 72), (72, 44, 56), (40, 28, 44)), 5); h.boss = (m, 7); return h


SEA = ((40, 104, 152), (64, 152, 192), (112, 200, 216), (216, 248, 248)); CRY = ((255, 255, 255), (176, 232, 240), (120, 192, 224), (80, 136, 192), (48, 64, 112))
NAVY = ((96, 112, 176), (72, 84, 148), (52, 60, 116), (32, 32, 68))


def champion():
    """KAIRI: the champion's hall, a stage between two streams of clear water"""
    h = Hall('LeagueChampion', 21, 25, VOID); m = 10
    F = slabfloor((232, 228, 240), (216, 212, 232), (176, 168, 204), (248, 246, 252), 16, (204, 200, 224)); h.base.paste(tiled(19, 20, F), (16, 48)); h.open(1, 3, 19, 22)
    wall = art.hallwall(21, NAVY, ((248, 236, 200), (216, 184, 112), (152, 112, 80), (32, 32, 68)), None, 16)
    r = random.Random(8); px = wall.load()
    for _ in range(90):
        x, y = r.randrange(336), r.randrange(13, 34)
        if px[x, y][2] > 100: px[x, y] = rgba(r.choice(((255, 255, 255), (184, 200, 248), (248, 232, 168))))
    wallpaint(h, wall); teal = ((32, 40, 72), (136, 224, 216), (64, 176, 184), (40, 120, 144))
    for x in (2, 5, 15, 18): h.base.alpha_composite(art.banner(teal, h=36), (x * 16, 6))
    R = ((255, 255, 255), (200, 196, 224), (88, 84, 132)); pool(h, 2, 5, 3, 20, SEA, R, 3); pool(h, 17, 5, 18, 20, SEA, R, 4)
    carpet = art.carpet(3, 20, teal, GOLD); h.base.alpha_composite(carpet, ((m - 1) * 16, 48))
    # the stage
    d = ImageDraw.Draw(h.base); cx, cy = m * 16 + 8, 12 * 16
    for q, c in ((92, (88, 84, 132)), (90, (248, 236, 200)), (86, (216, 184, 112)), (83, (88, 84, 132)), (81, (200, 224, 236)), (66, (248, 252, 255)), (64, (184, 212, 232))): d.ellipse((cx - q, cy - q * .84, cx + q, cy + q * .84), fill=rgba(c))
    for i in range(8):
        t = i * math.pi / 4 + math.pi / 8; a = [(cx + math.cos(t + e) * q, cy + math.sin(t + e) * q * .84) for e, q in ((0, 60), (.18, 34), (0, 24), (-.18, 34))]; d.polygon(a, fill=rgba((224, 240, 248)), outline=rgba((120, 164, 204)))
    d.line((cx - 62, cy, cx + 62, cy), fill=rgba((248, 252, 255)), width=2); d.ellipse((cx - 21, cy - 18, cx + 21, cy + 18), fill=rgba((200, 224, 236)), outline=rgba((248, 252, 255)), width=2); d.ellipse((cx - 9, cy - 8, cx + 9, cy + 8), fill=rgba((248, 208, 104)), outline=rgba((152, 112, 80)), width=1); d.ellipse((cx - 5, cy - 5, cx + 1, cy - 1), fill=rgba((255, 248, 208)))
    edge(h, 1, 3, 19, 22, ((248, 236, 200), (216, 184, 112)), (72, 52, 64)); entry(h, m, F, ((248, 236, 200), (216, 184, 112)), (72, 52, 64)); h.base.alpha_composite(art.carpet(3, 2, teal, GOLD), ((m - 1) * 16, 23 * 16))
    for x in (6, 14): light(h.base, x * 16 + 8, 12 * 16, 20, 46, (255, 255, 255), .30)
    sh = .80
    for y in (3, 7, 15, 19):
        for x in (4, 16): h.put(crystal(CRY), x, y, 1, 2, sh)
    for x in (6, 13): h.put(planter(2, ((136, 200, 144), (80, 152, 128), (48, 104, 112)), ((255, 255, 255), (248, 160, 192), (248, 224, 96)), [(48, 44, 72), (248, 236, 200), (216, 184, 112), (152, 112, 80)], x), x, 3, 1, 0, sh, 0, 2)
    door = doorframe(((248, 236, 200), (216, 184, 112), (152, 112, 80), (32, 32, 68)), ((64, 152, 176), (112, 200, 208), (40, 96, 136)), (248, 104, 144)); h.put(door[0], m - 1, 0, 0)
    finish_room(h, m, door, shutter(3, (248, 236, 200), (216, 184, 112), (152, 112, 80), (32, 32, 68)), 9); h.boss = (m, 10); return h


def fame():
    """the hall of fame; the machine stands where the game draws its lights when the player is at (m, 4)"""
    h = Hall('LeagueFame', 15, 15, VOID); m = 7; F = slabfloor((96, 104, 168), (88, 96, 160), (64, 68, 124), (124, 132, 192), 16, (152, 160, 216)); h.base.paste(tiled(13, 10, F), (16, 48)); h.open(1, 3, 13, 12)
    wall = art.hallwall(15, NAVY, ((248, 236, 200), (216, 184, 112), (152, 112, 80), (32, 32, 68)), None, 16); wallpaint(h, wall)
    d = ImageDraw.Draw(h.base); cx, cy = m * 16 + 8, 8 * 16 + 4
    for q, c in ((60, (248, 236, 200)), (58, (64, 68, 124)), (52, (216, 184, 112)), (50, (72, 84, 148))): d.ellipse((cx - q, cy - q * .8, cx + q, cy + q * .8), fill=rgba(c))
    star = [(cx + math.sin(i * math.pi / 5) * (44 if i % 2 == 0 else 18), cy - math.cos(i * math.pi / 5) * (44 if i % 2 == 0 else 18) * .82) for i in range(10)]; d.polygon(star, fill=rgba((216, 184, 112)), outline=rgba((248, 236, 200)))
    d.ellipse((cx - 9, cy - 7, cx + 9, cy + 7), fill=rgba((248, 252, 255)), outline=rgba((152, 112, 80)))
    edge(h, 1, 3, 13, 12, ((248, 236, 200), (216, 184, 112)), (72, 52, 64)); entry(h, m, F, ((248, 236, 200), (216, 184, 112)), (72, 52, 64))
    mach = grab_map('POKEMON_LEAGUE_HALL_OF_FAME', 3, 0, 7, 4)                         # wall screen, desk and pad exactly as the light effect expects
    gold = lambda c: mix(c, (248, 236, 200), .0)
    q = mach.load(); W, H = mach.size
    for y in range(H):
        for x in range(W):
            r, g, b, a = q[x, y]
            if g > r + 24 and g >= b and y >= 36: q[x, y] = (0, 0, 0, 0)               # green floor
            elif g > r and abs(r - g) < 60 and y >= 38 and b < g and r < 130: q[x, y] = (0, 0, 0, 0)
    h.base.alpha_composite(mach, ((m - 2) * 16, 0)); h.mach = mach
    for x in range(m - 2, m + 3): h.solid[0:3, x] = 1
    h.solid[3, m] = 1; c = wall.crop((0, 0, 80, 10)); h.base.paste(c, ((m - 2) * 16, 0))
    sh = .74
    for y in (4, 8):
        for x in (2, 12): h.put(crystal(CRY), x, y, 1, 2, sh)
    ped = [(40, 36, 64), (248, 236, 200), (216, 184, 112), (152, 112, 80)]
    h.alts = {}; h.steps = 10; h.boss = (m + 1, 4); return h


def lobby():
    """Center and shop of the League, and the door to the first room. The nurse's counter keeps the stock geometry: the healing lights are drawn at fixed places."""
    P = 'INDIGO_PLATEAU_POKEMON_CENTER_1F'; h = Hall('LeagueLobby', 25, 18, VOID); m = 12
    def tint(im, floor=True):
        q = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = q[x, y]
                if not a: continue
                if r > 170 and g > 160 and r - b > 24 and abs(r - g) < 44:              # cream walls and floor -> cool marble
                    v = (r + g) / 2; q[x, y] = rgba((min(248, int(v * .88 + 4)), min(248, int(v * .90 + 6)), min(248, int(v * .98 + 8))))
                elif r > 200 and 110 < g < 200 and b < 150 and g - b < 70 and r - g > 34: q[x, y] = rgba(mix((r, g, b), (216, 184, 112), .8))      # orange trim -> gold
        return im
    st = lambda x0, y0, x1, y1: tint(grab_map(P, x0, y0, x1, y1).convert('RGBA'))
    F = st(6, 6, 6, 6)
    for y in range(3, 16):
        for x in range(1, 24): h.floor(F, x, y)
    h.open(1, 3, 23, 15)
    wall = art.hallwall(25, NAVY, ((248, 236, 200), (216, 184, 112), (152, 112, 80), (32, 32, 68)), None, 16); wallpaint(h, wall)
    edge(h, 1, 3, 23, 15, ((248, 236, 200), (216, 184, 112)), (72, 52, 64))
    d = ImageDraw.Draw(h.base)
    # round inlay in front of the door and a runner to it
    teal = ((32, 40, 72), (136, 224, 216), (64, 176, 184), (40, 120, 144)); h.base.alpha_composite(art.carpet(3, 13, teal, GOLD), ((m - 1) * 16, 48))
    cx, cy = m * 16 + 8, 9 * 16 + 8
    for q, c in ((46, (72, 84, 148)), (44, (248, 236, 200)), (41, (72, 84, 148)), (36, (216, 184, 112)), (34, (232, 236, 244))): d.ellipse((cx - q, cy - q * .84, cx + q, cy + q * .84), fill=rgba(c))
    d.line((cx - 33, cy, cx + 33, cy), fill=rgba((72, 84, 148)), width=3); d.ellipse((cx - 11, cy - 9, cx + 11, cy + 9), fill=rgba((248, 252, 255)), outline=rgba((72, 84, 148)), width=2)
    sh = .80
    # nurse: stock cells 10..16 x 8..11 at 2..8 x 0..3
    n = st(10, 8, 16, 11); h.base.alpha_composite(n, (2 * 16, 0)); h.solid[0:4, 2:9] = 1; h.solid[2, 5] = 0
    h.base.paste(wall.crop((0, 0, 7 * 16, 6)), (32, 0)); h.attr[3, 5] = 0x80; h.attr[3, 4] = 0x80
    # computer
    pc = grab_map(P, 17, 8, 17, 9).convert('RGBA'); pc = pc.crop((0, 0, 16, 32)); box = tint(pc); on = tint(tilecell('b:PokemonCenterFrlg', 0x63))
    h.base.alpha_composite(wall.crop((0, 0, 16, 48)), (16 * 9 + 0, 0)) if 0 else None
    h.base.alpha_composite(box, (9 * 16, 8)) if 0 else None
    sx = 9; h.base.paste(box.crop((0, 0, 16, 16)), (sx * 16, 16)); h.base.paste(box.crop((0, 16, 16, 32)), (sx * 16, 32)); h.solid[1:3, sx] = 1; h.attr[2, sx] = 0x83; h.fixed[0x62] = (sx, 2)
    a = h.alt('pc_on', sx, 2, sx, 2); a.base.paste(on, (0, 0)); a.top = new(16, 16); h.fixed[0x63] = a
    # shop: glass counter, shelves behind it
    shop = [(72, 52, 64), (248, 236, 200), (216, 184, 112), (152, 112, 80)]
    h.put(shelf(5, 1), 17, 1, 1, 0, sh); h.solid[1:4, 17:22] = 1
    h.put(counter(6), 16, 5, 1, 0, sh); h.attr[5, 16:22] = 0x80; h.put(counterside(3), 22, 3, 3, 0, sh); h.solid[4, 16] = 0; h.shop = (19, 4)
    h.solid[4, 16:22] = 0
    h.put(counterside(3), 15, 3, 3, 0, sh)
    h.solid[3:6, 15] = h.solid[3:6, 22] = 1; h.solid[5, 16:22] = 1; h.solid[6, 15:23] = 0
    # waiting corner, plants, statues
    t = grab_map(P, 18, 13, 19, 15, (0x281, 0x2f5, 0x2fd, 0x2b7)); t2 = tint(t)
    for x in (3, 7): h.put(grab_map(P, 18, 13, 19, 15, ()).convert('RGBA') if 0 else table(), x, 10, 1, 0, sh)
    for x, y, c in ((2, 11, 0), (5, 11, 1), (6, 11, 1), (9, 11, 0), (17, 11, 0), (20, 11, 1)): h.put(stool(c), x, y, 0, 0, sh)
    h.put(table(), 18, 10, 1, 0, sh)
    for x, y in ((1, 3), (1, 13), (23, 7), (23, 13), (10, 13), (14, 13)): h.put(plant(), x, y, 1, 1, sh)
    for x in (10, 14): h.put(statue(), x, 2, 1, 1, sh)
    y = 16; h.base.paste(tiled(3, 1, lambda i, j: (72, 84, 148) if 3 < i < 44 and 2 < j < 13 else (248, 236, 200) if 1 < i < 46 and j < 15 else (72, 52, 64)), ((m - 1) * 16, 16 * 16)); h.open(m - 1, 16, m + 1, 16)
    for i in (-1, 0, 1): h.attr[16, m + i] = 0x65
    door = doorframe(((248, 236, 200), (216, 184, 112), (152, 112, 80), (32, 32, 68)), ((64, 152, 176), (112, 200, 208), (40, 96, 136)), (248, 104, 144)); h.put(door[1], m - 1, 0, 0); h.solid[2, m] = 0; h.attr[2, m] = 0x60
    h.steps = 0; return h


def tilecell(src, mid):
    from victory_engine import source
    return source(src).image(mid)


def counter(w):
    W = w * 16; im = new(W, 24); d = ImageDraw.Draw(im); d.rectangle((0, 2, W - 1, 11), fill=rgba((216, 176, 112))); d.rectangle((0, 2, W - 1, 3), fill=rgba((248, 228, 176))); d.rectangle((0, 12, W - 1, 13), fill=rgba((200, 80, 64))); d.rectangle((0, 14, W - 1, 21), fill=rgba((216, 216, 224))); d.rectangle((0, 20, W - 1, 21), fill=rgba((152, 152, 168))); d.line((0, 1, W, 1), fill=rgba(INK)); d.line((0, 22, W, 22), fill=rgba(INK))
    for x in range(15, W, 16): d.line((x, 14, x, 21), fill=rgba((152, 152, 168)))
    d.rectangle((W // 2 - 6, 4, W // 2 + 5, 10), fill=rgba((248, 252, 255)), outline=rgba((152, 152, 168))); d.line((W // 2 - 3, 7, W // 2 + 2, 7), fill=rgba((152, 152, 168)))
    return im


def counterside(hh, left=False):
    """end piece of the counter, runs back to the wall, 16 x hh cells + 8"""
    H = hh * 16 + 8 - 8; im = new(16, H + 8); d = ImageDraw.Draw(im); d.rectangle((1, 0, 14, H - 5), fill=rgba((216, 176, 112))); d.rectangle((1, 0, 2, H - 5), fill=rgba((248, 228, 176))); d.rectangle((1, H - 4, 14, H - 3), fill=rgba((200, 80, 64))); d.rectangle((1, H - 2, 14, H + 5), fill=rgba((216, 216, 224))); d.rectangle((1, H + 4, 14, H + 5), fill=rgba((152, 152, 168))); d.line((0, 0, 0, H + 6), fill=rgba(INK)); d.line((15, 0, 15, H + 6), fill=rgba(INK)); d.line((0, H + 6, 15, H + 6), fill=rgba(INK))
    return im


def shelf(w, seed=1):
    """shop shelves with goods, w cells x 40"""
    W = w * 16; im = new(W, 40); d = ImageDraw.Draw(im); d.rectangle((0, 0, W - 1, 38), fill=rgba((216, 184, 112))); d.rectangle((0, 0, W - 1, 3), fill=rgba((248, 236, 200))); goods = [(232, 88, 88), (88, 144, 216), (248, 208, 88), (128, 200, 136), (176, 120, 208)]
    for x0 in range(0, W, 16):
        for k, y0 in enumerate((6, 21)):
            d.rectangle((x0 + 2, y0, x0 + 13, y0 + 12), fill=rgba((72, 52, 64)))
            for i in range(3):
                c = goods[(x0 // 16 * 2 + k * 3 + (0 if i < 2 else 1)) % 5]; x = x0 + 3 + i * 4
                if (x0 // 16 + k) % 2: d.ellipse((x - 1, y0 + 6, x + 3, y0 + 10), fill=rgba(c)); d.point((x, y0 + 7), fill=(255, 255, 255, 255)); d.line((x - 1, y0 + 10, x + 3, y0 + 10), fill=rgba((232, 232, 240)))
                else: d.rectangle((x, y0 + 4, x + 2, y0 + 10), fill=rgba(c)); d.rectangle((x, y0 + 2, x + 1, y0 + 4), fill=rgba((232, 232, 240)))
            d.line((x0 + 2, y0 + 12, x0 + 13, y0 + 12), fill=rgba((248, 236, 200)))
    d.rectangle((0, 36, W - 1, 38), fill=rgba((152, 112, 80)))
    return outline(im, (72, 52, 64)) if 0 else border(im, (72, 52, 64))


def border(im, k):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, im.width - 1, im.height - 1), outline=rgba(k)); return im


def table():
    """glass table, 32 x 28"""
    im = new(32, 28); d = ImageDraw.Draw(im); d.rounded_rectangle((1, 1, 30, 21), 5, fill=rgba((184, 208, 232))); d.rounded_rectangle((3, 3, 28, 19), 4, fill=rgba((208, 228, 244))); d.line((8, 15, 17, 6), fill=(255, 255, 255, 255), width=2); d.line((14, 16, 21, 9), fill=(255, 255, 255, 255)); d.rectangle((3, 21, 5, 25), fill=rgba((120, 120, 144))); d.rectangle((26, 21, 28, 25), fill=rgba((120, 120, 144))); d.line((5, 22, 26, 22), fill=rgba((104, 128, 168)))
    return outline(im)


def stool(k):
    im = new(16, 16); d = ImageDraw.Draw(im); a, b, c = (((160, 208, 248), (96, 160, 224), (64, 104, 168)), ((255, 232, 136), (240, 192, 72), (176, 128, 56)))[k]
    d.rounded_rectangle((2, 2, 13, 11), 3, fill=rgba(b)); d.rounded_rectangle((3, 3, 12, 8), 2, fill=rgba(a)); d.rectangle((3, 12, 12, 13), fill=rgba(c)); return outline(im)


def plant():
    im = new(16, 32); d = ImageDraw.Draw(im); g = ((152, 224, 128), (88, 168, 96), (48, 112, 88))
    for x, y in ((4, 7), (11, 7), (8, 3), (3, 13), (12, 13), (8, 11), (5, 18), (10, 18)): d.ellipse((x - 3, y - 2, x + 3, y + 3), fill=rgba(g[1]), outline=rgba(g[2])); d.point((x - 1, y - 1), fill=rgba(g[0])); d.point((x, y - 1), fill=rgba(g[0]))
    d.polygon([(3, 22), (12, 22), (11, 30), (4, 30)], fill=rgba((232, 224, 216))); d.rectangle((2, 21, 13, 23), fill=rgba((248, 252, 255))); d.line((10, 24, 10, 29), fill=rgba((168, 160, 168)))
    return outline(im)


def statue(p=MARBLE):
    """a sea bird with folded wings on a plinth, 16 x 32 (our own League emblem)"""
    im = new(16, 32); d = ImageDraw.Draw(im); a, b, c, e = p[1:]
    d.polygon([(8, 1), (11, 4), (11, 8), (13, 12), (12, 18), (8, 20), (4, 18), (3, 12), (5, 8), (5, 4)], fill=rgba(b)); d.polygon([(8, 1), (5, 4), (5, 8), (3, 12), (4, 17), (6, 12), (7, 6)], fill=rgba(a)); d.polygon([(10, 9), (13, 12), (12, 18), (9, 19)], fill=rgba(c)); d.line((8, 9, 8, 18), fill=rgba(e)); d.point((7, 4), fill=rgba(p[0])); d.point((9, 4), fill=rgba(p[0])); d.rectangle((7, 6, 8, 7), fill=rgba(GOLD[2]))
    d.rectangle((2, 20, 13, 29), fill=rgba(b)); d.rectangle((1, 20, 14, 21), fill=rgba(a)); d.rectangle((1, 28, 14, 30), fill=rgba(c)); d.rectangle((5, 23, 10, 26), fill=rgba(GOLD[2])); d.line((5, 23, 10, 23), fill=rgba(GOLD[1]))
    return outline(im)


def abandoned():
    """the first champion's room, long forgotten; HELIX has moved in"""
    h = Hall('OldChampion', 23, 25, (24, 22, 32)); m = 11; F0 = art.slabs(MARBLE, 4).load(); r = random.Random(6)
    kind = {(x, y): (r.choice((2, 3)) if r.random() < .22 else (x + y) % 2) for x in range(23) for y in range(25)}
    dim = lambda c: (int(c[0] * .80), int(c[1] * .79), int(c[2] * .84))
    F = lambda x, y: dim(F0[kind[x // 16, y // 16] * 16 + x % 16, y % 16][:3]); base = tiled(21, 20, F); h.base.paste(base, (16, 48)); h.open(1, 3, 21, 22)
    W4 = ((156, 116, 108), (128, 92, 92), (92, 64, 72), (48, 36, 50)); T4 = ((208, 200, 184), (176, 168, 154), (124, 116, 116), INK)
    wall = art.hallwall(23, W4, T4, ((128, 126, 128), (92, 90, 98)))
    for i in range(9): wall.alpha_composite(art.crack(20, 30, 70 + i, (48, 36, 50), (176, 136, 124)), (r.randint(0, 340), 10))
    wallpaint(h, wall); d = ImageDraw.Draw(h.base)
    for x in (3, 6, 16, 19): h.base.alpha_composite(art.banner(torn=True, h=34), (x * 16, 8))
    # a hole in the back wall with rock behind it
    for cx, cy, q in ((166, 20, 0),): pass
    earth = sand((104, 92, 92), (120, 108, 104), (84, 74, 80), 9)
    def hole(cx, cy, rx, ry, seed):
        """broken floor: bare earth with a jagged rim"""
        q = random.Random(seed); n = 26; rad = [1 + q.uniform(-.16, .16) for _ in range(n)]; pts = lambda e: [(cx + math.cos(i * 2 * math.pi / n) * rx * rad[i] * e, cy + math.sin(i * 2 * math.pi / n) * ry * rad[i] * e) for i in range(n)]
        keep = h.base.copy(); mk = Image.new('L', h.base.size); ImageDraw.Draw(mk).polygon(pts(1), fill=255); d.polygon(pts(1), fill=rgba(INK)); d.line(pts(1) + pts(1)[:1], fill=rgba((212, 206, 196)))
        mk2 = Image.new('L', h.base.size); ImageDraw.Draw(mk2).polygon([(x + 1, y + 3) for x, y in pts(.97)], fill=255); mk2 = Image.fromarray(np.minimum(np.array(mk), np.array(mk2))); h.base.paste(tiled(23, 25, earth), (0, 0), mk2)
        for b in ((0, 0, 16, 400), (22 * 16, 0, 23 * 16, 400), (0, 23 * 16, 23 * 16, 400)): h.base.paste(keep.crop(b), b[:2])
    hole(3 * 16, 20 * 16, 38, 34, 1); hole(20 * 16 + 14, 8 * 16, 27, 40, 2); hole(18 * 16, 21 * 16 + 6, 30, 22, 3)
    # torn carpet, faded field
    h.base.alpha_composite(art.lines(9, 8, (148, 132, 128), 'oct', .30, 5), ((m - 4) * 16, 10 * 16))
    h.base.alpha_composite(art.carpet(3, 19, tuple(mix(c, (72, 64, 72), .30) for c in art.RED), tuple(mix(c, (96, 88, 88), .3) for c in GOLD), torn=True, seed=4), ((m - 1) * 16, 4 * 16 - 8))
    # moonlight through the broken roof
    light(h.base, m * 16 + 8, 13 * 16 + 8, 58, 44, (216, 228, 255), .34)
    for cx, cy, rx, ry in ((4 * 16, 7 * 16, 24, 16), (17 * 16, 15 * 16, 22, 15)): light(h.base, cx, cy, rx, ry, (216, 228, 255), .22)
    edge(h, 1, 3, 21, 22, (T4[0], T4[1]), T4[2]); entry(h, m, F, (T4[0], T4[1]), T4[2]); h.base.alpha_composite(art.carpet(3, 2, tuple(mix(c, (72, 64, 72), .30) for c in art.RED), tuple(mix(c, (96, 88, 88), .3) for c in GOLD), torn=True, seed=9), ((m - 1) * 16, 23 * 16 - 6))
    M = [INK] + [tuple(int(v * .88) for v in c) for c in MARBLE[1:]]; sh = .66; G = 'AQUA_HIDEOUT_B2F'; FL = (0x228, 0x229, 0x22a, 0x202, 0x203)
    # dais with the empty throne
    h.put(dais(M), m - 2, 3, 0, 0, sh); h.put(throne(), m - 1, 3, 1, 1, .8, 8, -2); h.solid[3:5, m - 1:m + 2] = 1
    for x, y, k in ((3, 5, 0), (7, 4, 1), (15, 4, 0), (3, 11, 2), (20, 13, 0), (3, 15, 1), (19, 17, 2)): h.put((art.column(M, 48, band=GOLD), art.column(M, 48), art.column(M, 32, True, seed=2))[k], x, y + (1 if k == 2 else 0), 1, 2 if k < 2 else 1, sh)
    h.put(art.fallen(M), 5, 9, 1, 0, sh); h.put(art.fallen(M), 14, 20, 1, 0, sh)
    for x, y, k in ((2, 7, 1), (7, 19, 3), (20, 20, 4), (8, 7, 5), (14, 9, 6), (1, 21, 7)): h.put(art.debris(M, k), x, y, 1, 0, sh)
    h.put(art.debris(M, 4, 9, 32), 15, 21, 1, 0, sh); h.put(art.stump(M), 5, 21, 1, 0, sh)
    # HELIX: a field lab along the right wall, an open pod
    h.put(grab_map(G, 7, 11, 9, 12, FL).crop((0, 0, 48, 32)), 17, 4, 2, 0, sh) if 0 else None
    h.put(grab_map(G, 7, 11, 9, 12, FL).crop((0, 0, 48, 32)), 18, 3, 1, 0, sh); h.put(pod(), 17, 10, 1, 2, sh); h.put(cable(), 18, 5, 0, 0); h.put(art.crate(), 21, 5, 1, 0, sh); h.put(art.crate(), 21, 6, 1, 0, sh); h.put(art.lantern(), 16, 6, 1, 0, sh); h.put(art.lantern(), 7, 13, 1, 0, sh) if 0 else None
    h.put(art.crate(), 2, 13, 1, 0, sh); h.put(art.lantern(), 5, 14, 1, 0, sh)
    h.alts = {}; h.steps = 0; h.boss = (m, 9); return h


def dais(p):
    """two broad steps, 80 x 40"""
    im = new(80, 44); d = ImageDraw.Draw(im); a, b, c, e = p[1:]
    d.rectangle((4, 0, 75, 28), fill=rgba(b)); d.rectangle((4, 0, 75, 1), fill=rgba(a)); d.rectangle((4, 26, 75, 28), fill=rgba(a)); d.rectangle((4, 29, 75, 33), fill=rgba(c)); d.rectangle((0, 33, 79, 37), fill=rgba(a)); d.rectangle((0, 38, 79, 42), fill=rgba(c)); d.line((0, 42, 79, 42), fill=rgba(e))
    for x in range(20, 76, 18): d.line((x, 0, x, 28), fill=rgba(c))
    im.alpha_composite(art.crack(20, 28, 4, e), (46, 0)); return outline(im, p[0])


def throne():
    """high-backed seat, 32 x 40"""
    im = new(32, 40); d = ImageDraw.Draw(im); g = GOLD; c = art.RED
    d.rounded_rectangle((6, 1, 25, 30), 6, fill=rgba(g[2])); d.arc((6, 1, 25, 14), 180, 300, fill=rgba(g[1]), width=2); d.rounded_rectangle((9, 5, 22, 28), 4, fill=rgba(c[2])); d.line((10, 8, 10, 26), fill=rgba(c[1])); d.line((21, 8, 21, 26), fill=rgba(c[3])); d.rectangle((9, 22, 22, 29), fill=rgba(c[1])); d.rectangle((9, 28, 22, 30), fill=rgba(c[3]))
    d.rectangle((3, 18, 7, 33), fill=rgba(g[2])); d.rectangle((24, 18, 28, 33), fill=rgba(g[3])); d.rectangle((3, 18, 7, 19), fill=rgba(g[1])); d.rectangle((24, 18, 28, 19), fill=rgba(g[1])); d.rectangle((8, 31, 23, 35), fill=rgba(g[3])); d.line((13, 12, 16, 17), fill=rgba(c[3])); d.line((16, 17, 14, 21), fill=rgba(c[3]))
    return outline(im)


def pod():
    """HELIX containment pod, open and empty, 48 x 56"""
    im = new(48, 56); d = ImageDraw.Draw(im); a, b, k, s = STEEL
    d.ellipse((3, 38, 44, 54), fill=rgba(s)); d.ellipse((3, 35, 44, 51), fill=rgba(b)); d.arc((3, 35, 44, 51), 150, 270, fill=rgba(a), width=2); d.ellipse((9, 38, 38, 48), fill=rgba((56, 40, 80))); d.ellipse((13, 40, 34, 46), fill=rgba((136, 72, 176))); d.ellipse((18, 41, 29, 45), fill=rgba((208, 152, 240)))
    for x in (5, 38): d.rectangle((x, 10, x + 4, 43), fill=rgba(b)); d.line((x, 10, x, 43), fill=rgba(a)); d.line((x + 4, 10, x + 4, 43), fill=rgba(s)); 
    for y in (16, 24, 32): d.rectangle((6, y, 8, y + 2), fill=rgba((248, 96, 96))); d.rectangle((39, y, 41, y + 2), fill=rgba((248, 96, 96)))
    d.rounded_rectangle((3, 2, 44, 12), 5, fill=rgba(b)); d.rounded_rectangle((5, 3, 42, 7), 3, fill=rgba(a)); d.rectangle((18, 5, 29, 9), fill=rgba((56, 40, 80))); d.rectangle((20, 6, 23, 8), fill=rgba((208, 152, 240)))
    for pts in (((10, 13), (17, 13), (12, 24)), ((30, 13), (37, 13), (37, 28)), ((10, 38), (14, 30), (16, 40)), ((33, 40), (37, 33), (37, 40))): d.polygon(pts, fill=rgba((176, 216, 232)), outline=rgba((112, 152, 184)))
    return outline(im, k)


def cable():
    im = new(48, 88); d = ImageDraw.Draw(im)
    for off, c in ((0, (40, 36, 52)), (1, (96, 88, 112))): d.line([(8 + off, 0), (9 + off, 14), (4 + off, 26), (10 + off, 40), (5 + off, 56), (8 + off, 70), (8 + off, 87)], fill=rgba(c), width=2 if not off else 1)
    return im


def plaza():
    """in front of the League, high on the rim of the volcano, in the Gen 4 look of Magmaw"""
    import refs, biomes
    from gen4map import GMap
    W, H = 37, 40; g = GMap(W, H, 10, seed=4); m = 18; r = random.Random(3)
    for y in range(H):                                                              # rock that steps up on both sides
        k = min(7, y // 5); a = (9, 7, 5, 6, 8, 6, 5, 7)[k]; b = (8, 6, 5, 7, 6, 8, 6, 5)[k]
        g.lv[y, :a] = 1; g.lv[y, W - b:] = 1; g.lv[y, :a - 3] = 2; g.lv[y, W - b + 3:] = 2
    g.lv[0:3, :] = np.maximum(g.lv[0:3, :], 1); g.lv[34:, :15] = 1; g.lv[34:, 22:] = 1; g.lv[37:, :12] = 2; g.lv[37:, 25:] = 2
    g.rect(16, 11, 20, 39, 'p'); g.rect(9, 21, 27, 23, 'p')
    for x, y in ((9, 12), (26, 12), (7, 25), (9, 27), (26, 28), (7, 29), (28, 31)): g.tree(x, y)
    L = mt_blocks('LAYOUT_INDIGO_PLATEAU_EXTERIOR')
    def stamp(x0, y0, x1, y1, X, Y, skip=(1, 8, 0xd, 0x10, 0x11, 0x15b)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                t = L[y][x] & 0x3ff
                if t not in skip and t >= 640: g.fix[X + x - x0, Y + y - y0] = t | (L[y][x] & 0xc00)
    stamp(6, 0, 16, 7, m - 5, 3)                                                    # the League building
    for y in range(11, 39):                                                         # stone way
        for x, t in zip((17, 18, 19), (0x289, 0x28a, 0x28b) if y < 38 else (0x291, 0x292, 0x293)): g.fix[x, y] = t
    out, bad = g.build(); b = np.asarray(out); pic = refs.render(b & 0x3ff, 10, biomes.Ash).convert('RGBA')
    h = Hall('LeaguePlaza', W, H, (0, 0, 0)); h.base = pic; h.solid = ((b >> 10) & 3 > 0).astype(int); h.clip = (W * 16, H * 16); h.bad = bad
    d = ImageDraw.Draw(h.base); sh = .78; ST = [(72, 56, 56), (240, 228, 208), (208, 192, 176), (164, 148, 144), (120, 104, 108)]
    x, y = m * 16, 9 * 16; d.rectangle((x, y, x + 15, y + 15), fill=rgba((40, 28, 40))); d.rectangle((x + 1, y + 1, x + 7, y + 15), fill=rgba((112, 176, 208))); d.rectangle((x + 8, y + 1, x + 14, y + 15), fill=rgba((96, 156, 196))); d.line((x + 7, y + 1, x + 7, y + 15), fill=rgba((40, 28, 40))); d.line((x + 2, y + 9, x + 5, y + 2), fill=rgba((208, 236, 248))); d.line((x + 9, y + 9, x + 12, y + 2), fill=rgba((184, 220, 240))); h.solid[9, m] = 0; h.attr[9, m] = 0x60; h.solid[10, m - 1:m + 2] = 0
    # round place where the ways cross
    cx, cy = m * 16 + 8, 22 * 16 + 8; F = slabfloor((184, 168, 164), (172, 156, 154), (136, 120, 122), (204, 190, 182)); mk = Image.new('L', h.base.size); ImageDraw.Draw(mk).ellipse((cx - 62, cy - 52, cx + 62, cy + 52), fill=255); h.base.paste(tiled(W, H, F), (0, 0), mk)
    for q, c, w in ((62, (96, 80, 84), 1), (61, (240, 228, 208), 3), (44, (176, 96, 80), 3)): d.ellipse((cx - q, cy - q * .84, cx + q, cy + q * .84), outline=rgba(c), width=w)
    d.line((cx - 42, cy, cx + 42, cy), fill=rgba((176, 96, 80)), width=3); d.ellipse((cx - 15, cy - 13, cx + 15, cy + 13), fill=rgba((240, 228, 208)), outline=rgba((176, 96, 80)), width=3)
    teal = ((40, 120, 136), (64, 160, 168), (112, 208, 200), (208, 248, 240)); pool(h, 11, 16, 14, 18, teal, (ST[1], ST[3], ST[0]), 5); pool(h, 22, 16, 25, 18, teal, (ST[1], ST[3], ST[0]), 6)
    for y in (12, 26, 31):
        for x in (15, 21): h.put(brazier(ST), x, y, 1, 1, sh)
    for x in (12, 24): h.put(statue(ST), x, 14, 1, 1, sh); h.put(statue(ST), x, 25, 1, 1, sh)
    for x, k in ((10, False), (25, True)): h.put(flagpole(((56, 32, 48), (232, 112, 88), (192, 64, 64), (136, 40, 56)), right=k), x, 8, 1, 2, sh)
    for x, y in ((10, 20), (26, 20), (10, 30), (25, 32)): h.put(bench(), x, y, 1, 0, sh)
    h.put(board(), 15, 29, 1, 1, sh); 
    for x, y in ((13, 11), (23, 11), (16, 33), (20, 33), (11, 24), (25, 24), (9, 23), (27, 23)): h.put(urn(ST), x, y, 1, 0, sh)
    for i in (-1, 0, 1): h.solid[H - 1, m + i] = 0; h.attr[H - 1, m + i] = 0x65
    for y in range(34, H): h.solid[y, 15] = h.solid[y, 21] = h.solid[y, 15]
    h.solid[H - 1, :m - 1] = 1; h.solid[H - 1, m + 2:] = 1; h.steps = 0; return h


def mt_blocks(lid):
    import maptool
    return maptool.read_blocks(maptool.layouts()[lid])


def bench():
    im = new(32, 20); d = ImageDraw.Draw(im); a, b, c = (200, 152, 112), (160, 112, 88), (104, 72, 68)
    for y in (2, 7, 11): d.rectangle((1, y, 30, y + 2), fill=rgba(a if y != 7 else b)); d.line((1, y + 2, 30, y + 2), fill=rgba(b if y != 7 else c))
    for x in (3, 26): d.rectangle((x, 1, x + 2, 17), fill=rgba(c))
    return outline(im)


def board():
    """notice board, 16 x 28"""
    im = new(16, 28); d = ImageDraw.Draw(im); d.rectangle((1, 2, 14, 15), fill=rgba((160, 112, 88))); d.rectangle((3, 4, 12, 13), fill=rgba((240, 228, 208)))
    for y, b in ((6, 11), (8, 9), (10, 10)): d.line((4, y, b, y), fill=rgba((96, 80, 84)))
    d.rectangle((3, 16, 4, 26), fill=rgba((104, 72, 68))); d.rectangle((11, 16, 12, 26), fill=rgba((104, 72, 68))); return outline(im)


def urn(p):
    """stone bowl with red flowers, 16 x 20"""
    im = new(16, 20); d = ImageDraw.Draw(im)
    for x, y in ((4, 5), (8, 3), (11, 6), (7, 7)): d.ellipse((x - 3, y - 2, x + 3, y + 4), fill=rgba((96, 128, 104)))
    for x, y in ((4, 4), (9, 3), (11, 7), (6, 7)): d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=rgba((224, 88, 80))); d.point((x, y), fill=rgba((255, 224, 144)))
    d.polygon([(1, 9), (14, 9), (11, 15), (4, 15)], fill=rgba(p[2])); d.rectangle((1, 9, 14, 10), fill=rgba(p[1])); d.polygon([(10, 11), (13, 11), (11, 15), (9, 15)], fill=rgba(p[3])); d.rectangle((4, 16, 11, 18), fill=rgba(p[3])); return outline(im, p[0])
