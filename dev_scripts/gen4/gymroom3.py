"""Glacia gym: a skating garden. Rings of frosted bushes around a snow court; boulders decide where a slide ends."""
from gymart import *
import biomes

W, H = 25, 27
SNOW = [(136, 152, 200), (184, 200, 232), (208, 224, 248), (232, 240, 255), (255, 255, 255)]
ICE = [(96, 176, 224), (136, 208, 240), (160, 224, 248), (192, 240, 255), (240, 255, 255)]
BUSH = [(56, 88, 128), (88, 136, 168), (128, 184, 200), (184, 224, 232), (248, 255, 255)]
BRICK = [(48, 64, 128), (80, 104, 168), (112, 144, 200), (152, 184, 224), (208, 232, 248)]
CRY = [(56, 96, 184), (88, 152, 224), (136, 208, 248), (200, 240, 255), (255, 255, 255)]
GOLD = (248, 208, 120)

PLAN = '''
.........................
.........................
.........................
.SSSSSSSSSSSSSSSSSSSSSSS.
.SSSS###############SSSS.
.SSS##iiiiiiiiiiiii##SSS.
.SS##iiiiiiiiiiiiiii##SS.
.SS#ioiiiiiiiiiiiiiii#SS.
.SS#ossiiiiiiiiiiiioi#SS.
.SS#iioii######iiiiii#SS.
.SS#iiii##ccccc##iiii#SS.
.SS#iiii#ccccccc#iiii#SS.
.SS#iiii#ccccccc#issi#SS.
.SS#iiii#ccccccc#iiii#SS.
.SS#iiiicccccccc#iiii#SS.
.SS#iiio#ccccccc#iiii#SS.
.SS#iiii##ccccc##iiii#SS.
.SS#oiiii#######iiiii#SS.
.SS#iiiiiiiiiiiiiiiii#SS.
.SS##iiiiiiiiiioiiii##SS.
.SSS##iiiiiiiiiiiii##SSS.
.SSSS#####iiiii#####SSSS.
.SSSSSSSSSSSSSSSSSSSSSSS.
.SSSSSSSSSSSSSSSSSSSSSSS.
.SSSSSSSSSSSSSSSSSSSSSSS.
.SSSSSSSSSSSSSSSSSSSSSSS.
.........................'''.strip('\n').split('\n')


def crystal(k=0, w=22, h=30, r=CRY):
    """cluster of ice spikes"""
    im, d = new(w, h)
    for x, y, a, t in (((15, 27, 4, 14), (5, 27, 4, 16), (10, 29, 5, 1)) if k == 0 else ((6, 28, 5, 6), (16, 28, 4, 13), (11, 29, 4, 17)) if k == 1 else ((11, 28, 6, 10), (4, 28, 3, 18), (18, 28, 3, 19))):
        d.polygon([(x - a, y - 2), (x - a, t + a), (x, t), (x + a, t + a), (x + a, y - 2), (x, y)], fill=ti(r[2]), outline=INK)
        d.polygon([(x - a + 1, y - 3), (x - a + 1, t + a), (x - 1, t + 2), (x - 1, y - 1)], fill=ti(r[3])); d.polygon([(x + a // 2 + 1, y - 2), (x + a // 2 + 1, t + a - 1), (x + a - 1, t + a + 1), (x + a - 1, y - 3)], fill=ti(r[1]))
        d.line((x - a + 2, t + a + 1, x - a + 2, y - 8), fill=ti(r[4])); d.line((x, t + 1, x, y - 1), fill=ti(r[1])) ; d.point((x - 1, t + 3), fill=ti(r[4]))
    return im


def lamp():
    """iron lamp with snow on its cap, 16 x 40"""
    im, d = new(16, 40); d.rectangle((6, 14, 9, 38), fill=ti(BRICK[1]), outline=INK); d.line((7, 15, 7, 37), fill=ti(BRICK[3])); d.rectangle((3, 35, 12, 39), fill=ti(BRICK[1]), outline=INK); d.line((4, 36, 11, 36), fill=ti(BRICK[3]))
    d.rectangle((3, 5, 12, 14), fill=(255, 232, 152), outline=INK); d.rectangle((5, 7, 9, 12), fill=(255, 255, 232)); d.line((12, 6, 12, 13), fill=INK); d.rectangle((2, 13, 13, 15), fill=ti(BRICK[1]), outline=INK)
    d.polygon([(1, 5), (4, 1), (11, 1), (14, 5)], fill=ti(SNOW[4]), outline=INK); d.line((3, 4, 12, 4), fill=ti(SNOW[1]))
    return im


def bench():
    im, d = new(32, 18); w = [(96, 72, 96), (152, 112, 112), (200, 152, 128), (232, 200, 168)]
    d.rectangle((1, 1, 30, 7), fill=ti(w[2]), outline=INK); d.line((2, 4, 29, 4), fill=ti(w[1])); d.line((2, 2, 29, 2), fill=ti(SNOW[4])); d.rectangle((0, 8, 31, 13), fill=ti(w[3]), outline=INK); d.line((1, 11, 30, 11), fill=ti(w[1]))
    for x in (2, 26): d.rectangle((x, 13, x + 3, 17), fill=ti(BRICK[1]), outline=INK)
    d.line((1, 9, 14, 9), fill=ti(SNOW[4])); d.line((4, 10, 10, 10), fill=ti(SNOW[4]))
    return im


def snowman():
    im, d = new(18, 28); b = [(136, 152, 200), (176, 196, 232), (208, 224, 248), (240, 246, 255), (255, 255, 255)]
    im.alpha_composite(outline(pad(ball(16, b)), INK), (0, 10)); im.alpha_composite(outline(pad(ball(11, b)), INK), (2, 1)); d = ImageDraw.Draw(im)
    for x, y in ((6, 6), (10, 6), (9, 17), (9, 21)): d.rectangle((x, y, x + 1, y + 1), fill=INK)
    d.line((8, 9, 11, 9), fill=(240, 144, 64)); d.line((8, 10, 9, 10), fill=(240, 144, 64)); d.rectangle((3, 12, 14, 14), fill=(224, 80, 96), outline=INK); d.rectangle((11, 14, 13, 19), fill=(224, 80, 96), outline=INK)
    return im


def window(w=24, h=34):
    im, d = new(w, h); d.rounded_rectangle((0, 0, w - 1, h + 9), 11, fill=ti(BRICK[3]), outline=INK); d.rounded_rectangle((3, 3, w - 4, h - 4), 8, fill=(72, 104, 184), outline=INK)
    a = np.array(im); q = (a[..., :3] == (72, 104, 184)).all(-1); y, x = np.mgrid[0:h, 0:w]; a[q & (y > 14)] = (104, 152, 216, 255); a[q & (y > 22)] = (160, 208, 240, 255); f = q & (((x + y) % 9 == 0) & (y % 4 == 1)); a[f] = (255, 255, 255, 255)
    fr = q & (np.minimum(np.minimum(x - 3, w - 4 - x), h - 4 - y) < 3) & ((x * 3 + y * 5) % 7 < 4); a[fr] = (216, 240, 255, 255); im = Image.fromarray(a); d = ImageDraw.Draw(im)
    d.line((w // 2, 3, w // 2, h - 4), fill=ti(BRICK[4])); d.line((4, 16, w - 5, 16), fill=ti(BRICK[4])); d.rectangle((0, h - 4, w - 1, h - 1), fill=ti(SNOW[3]), outline=INK); d.line((1, h - 3, w - 2, h - 3), fill=(255, 255, 255))
    return im


def banner(a=(56, 104, 192)):
    """blue hanging with a six-armed snow crystal"""
    im, d = new(18, 32); r = ramp(a); d.polygon([(1, 2), (16, 2), (16, 24), (9, 30), (8, 30), (1, 24)], fill=ti(r[2]), outline=INK); d.line((2, 3, 2, 23), fill=ti(r[3])); d.line((15, 3, 15, 23), fill=ti(r[1])); d.rectangle((0, 0, 17, 2), fill=ti(GOLD), outline=INK)
    for k in range(6):
        t = k * math.pi / 3 + math.pi / 6; x, y = 8.5 + 6 * math.cos(t), 14 + 6 * math.sin(t); d.line((8.5, 14, x, y), fill=(240, 252, 255))
    d.ellipse((6, 12, 11, 16), outline=(240, 252, 255)); d.line((4, 26, 13, 26), fill=ti(GOLD)) if False else None
    return im


def face(c, wall, V):
    a = slabs(c, BRICK, 16, 8, joint=0); r = lambda lo, hi, col: a.__setitem__((V >= lo) & (V <= hi), col)
    r(0, 5, BRICK[1]); r(5, 5, BRICK[3]); r(6, 6, BRICK[0]); r(0, 0, BRICK[0]); r(36, 39, SNOW[4]); r(35, 35, SNOW[1]); r(34, 34, BRICK[0])
    L = np.array([3, 5, 9, 6, 2, 1, 4, 7, 12, 8, 4, 1, 2, 6, 3, 1])[c.X % 32 // 2]; ic = (V < 35) & (V >= 35 - L); a[ic] = CRY[3]; a[ic & (c.X % 2 == 1)] = CRY[2]; a[(V == 34 - L)] = BRICK[0]
    return a


def draw(c, st):
    P = lambda ch: c.cells(PLAN, ch)
    room = {(x, y) for x in range(1, W - 1) for y in range(3, H - 1)}; hedge, ice, court = P('#'), P('io'), P('c')
    shell(c, room, face, SNOW); c.solid[:] = 1; F = c.mask(room); c.walk(room - hedge - P('o'))
    snow = speck(c, SNOW[3], [SNOW[2], SNOW[4], SNOW[2]], seed=3, n=12, sizes=((3, 1), (2, 1), (4, 1))); c.paint(F, snow)
    # ice: a cut edge in the snow, long slanting glints, a few cracks
    I = rounded(c.mask(ice | hedge) & ~c.mask(court | P('S') | P('s')), 3) & F; I &= ~soft(c, P('s'), .04, grow=True, cut=.45)
    g = (c.X + c.Y) % 64; per = np.isin(g, (2, 3, 4, 5, 9, 10)) & (np.abs((c.X - c.Y) % 64 - 30) < 17) | np.isin(g, (34, 35, 36, 41)) & (np.abs((c.X - c.Y) % 64 - 32) > 14)
    c.paint(I, ICE[2]); c.paint(I & per, ICE[3]); c.paint(I & np.isin(g, (3,)) & per, ICE[4])
    c.paint(I & ~down(I, 3), SNOW[0]); c.paint(I & ~down(I, 3) & down(I, 2), ICE[0]); c.paint(I & ~moved(I, 2, 0), ICE[1]); c.paint(outset(I, 1) & ~I & F, SNOW[4])
    for x, y in P('i'): c.beh[y, x] = 0x20
    # skating figures cut into the ice
    def arcs(cx, cy, r, a0, a1, w=1.1):
        t = np.degrees(np.arctan2(c.Y - cy, c.X - cx)) % 360; m = (np.abs(np.hypot(c.X - cx, c.Y - cy) - r) < w) & (((t - a0) % 360) < ((a1 - a0) % 360 or 360)); c.paint(m & I, ICE[4]); c.paint(moved(m, 1, 1) & ~m & I, ICE[1])
    for cx, cy, r in ((200, 304, 11), (216, 304, 11)): arcs(cx, cy, r, 0, 360, .7)
    for cx, cy, r, a, b in ((108, 262, 26, 180, 300), (300, 262, 26, 230, 20), (306, 120, 22, 200, 330), (100, 108, 18, 330, 100)): arcs(cx, cy, r, a, b, .7)
    # the court in the middle: a round of pale stone with a snow crystal, under a little snow
    cx, cy = 200, 216; R = np.hypot(c.X - cx + .5, c.Y - cy + .5); c.paint((R < 41) & F, BRICK[2]); c.paint(R < 40, BRICK[4]); c.paint(R < 38, slabs(c, [BRICK[3], (184, 208, 232), (200, 224, 240), (208, 232, 248), (232, 248, 255)], 16, 16)); c.paint((R < 34) & (R >= 32.6), BRICK[2])
    T = np.arctan2(c.Y - cy + .5, c.X - cx + .5)
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; u = (c.X - cx + .5) * math.cos(a) + (c.Y - cy + .5) * math.sin(a); v = np.abs(-(c.X - cx + .5) * math.sin(a) + (c.Y - cy + .5) * math.cos(a))
        m = (u > 4) & (u < 29) & (v < 1.6) | (np.abs(v - (u - 14) * .9) < 1.4) & (u > 14) & (u < 22) | (np.abs(v - (u - 21) * .9) < 1.3) & (u > 21) & (u < 27); c.paint(m, CRY[1])
    c.paint((R < 6.5) & (R > 4), CRY[1]); c.paint(R <= 4, (255, 255, 255))
    c.shade(F & (down(~F, 6) | moved(~F, 3, 0)), (.78, .82, .94))
    # frosted bushes
    h = rounded(c.mask(hedge), 4); c.shade(moved(h, 2, 4) & ~h & F, (.74, .8, .94)); c.paint(h, leaves(c, BUSH, 8, 8)); low = h & ~moved(h, 0, -6)
    c.paint(low, leaves(c, [BUSH[0], BUSH[0], BUSH[1], BUSH[1], BUSH[2]], 8, 8)); capm = h & ~down(h, 5) & inset(h, 1); c.paint(capm, SNOW[4]); c.paint(h & down(capm, 1) & ~capm, SNOW[1]); c.paint(h & ~inset(h, 1), BUSH[0])
    stand = lambda *a, **k: K_stand(c, F, *a, **k)
    for x, y in P('o'): stand(boulder(), x, y, [(x, y)], sw=18)
    # trees and winter things along the walls
    tr = tree()
    for x, y in ((1, 6), (1, 9), (1, 12), (1, 15), (1, 18), (22, 6), (22, 9), (22, 12), (22, 15), (22, 18), (1, 21), (22, 21)): stand(tr, x, y, [(x, y), (x + 1, y)], sw=30, sh=4)
    for x, y in P('S'):
        if y < 21: c.block([(x, y)])
    for x, y, k in ((1, 3, 0), (4, 3, 1), (7, 3, 2), (17, 3, 0), (20, 3, 1), (23, 3, 2), (10, 3, 1), (14, 3, 0)): stand(crystal(k), x, y, [(x, y)], sw=20, dx=5 if x == 1 else -5 if x == 23 else 0)
    for x, y, k in ((9, 11, 0), (15, 11, 1), (9, 16, 2), (15, 16, 2)): 
        stand(crystal(k), x, y, [(x, y)], sw=20, dx=3 if x == 9 else -3)
    for x, y in ((8, 23), (16, 23), (10, 11), (14, 11)): c.glow(x * 16 + 8, y * 16 - 8, 24, (255, 232, 168), (.2, .4))
    for x, y in ((8, 23), (16, 23), (10, 11), (14, 11)): stand(lamp(), x, y, [(x, y)], sw=16)
    stand(bench(), 4, 23, [(4, 23), (5, 23)]); stand(bench(), 19, 23, [(19, 23), (20, 23)]); stand(snowman(), 21, 25, [(21, 25)], sw=20)
    stand(crystal(1), 2, 25, [(2, 25)]); stand(crystal(0), 23, 24, [(23, 24)], dx=-4); stand(crystal(2), 1, 23, [(1, 23)], dx=5)
    s = statue(BRICK, CRY)
    for x in (9, 15): stand(s, x, 25, [(x, 25)], sw=20)
    doorway(c, 11, 13, 25, [ti(v) for v in CRY], (255, 244, 208))
    for x in (2, 6, 17, 21): c.put(window(), x * 16 + 4, 12)
    for x in (4, 19): c.put(banner(), x * 16 + 7, 14)
    c.put(banner(), 9 * 16 + 7, 14); c.put(banner(), 14 * 16 + 7, 14); c.put(window(32, 36), 11 * 16 + 16 - 8, 10)


def boulder():
    im = Image.fromarray(pack(38, [[0x372]], lawn=())); a = np.array(im); y, x = np.mgrid[0:16, 0:16]
    dark = a[..., :3].astype(int).sum(2) < 480; blue = a[..., 2].astype(int) - a[..., 0] > 40; m = nd.binary_fill_holes(nd.binary_closing(blue, np.ones((3, 3)), border_value=0)); lab, n = nd.label(m)
    m = lab == np.bincount(lab.ravel())[1:].argmax() + 1; a[~m, 3] = 0; a[m, 3] = 255
    return outline(pad(Image.fromarray(a)), (56, 72, 136))


def tree(): return packtree(lambda c: biomes.Snow(0, 0, c))
