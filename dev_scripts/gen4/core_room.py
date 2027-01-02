#!/usr/bin/env python3
"""The core behind the red door (map Magmaw_Hideout_Core): a round hall inside the volcano. Picture, tiles, animation, layout.
Run from the repo root, as often as you like (after opening_lab.py):
    python3 dev_scripts/gen4/core_room.py                 build everything
    python3 dev_scripts/gen4/core_room.py preview FILE    only draw the room (state 0, 1, 2 next to each other)

The machine is the one from the opening (its painting code is in opening_lab.py), two years later: it has grown roots.
state: 0 running (red, screens show what every shiny sees)   1 switched off   2 switched off and the glass is broken.
Place: entrance (10,18), Octavian (10,11), the chamber sprite stands on (10,9), console with the big switch (14,10)."""
import json, math, os, sys
sys.path[:0] = ['dev_scripts/gen4', 'dev_scripts/maps']
import numpy as np
from PIL import Image
import shmap
import gymkit as K
import opening_lab as L

NAME, TS, LAYOUT = 'Magmaw_Hideout_Core', 'HelixCore', 'LAYOUT_MAGMAW_HIDEOUT_CORE'
W, H = 21, 21
MX, MY = 48, -48                                    # where the 240 pixel wide lab picture lies in ours
CXP, CY, RX, RY = 167.5, 214, 150, 104              # the round floor
INK = L.INK
ROCK = [INK, (48, 24, 48), (72, 40, 64), (104, 64, 88), (136, 88, 112), (168, 120, 136)]
FL = [(32, 24, 48), (56, 48, 72), (72, 64, 88), (88, 80, 104), (112, 104, 128), (152, 144, 168)]
LAVA = [(136, 32, 32), (208, 64, 24), (240, 112, 24), (248, 176, 56), (248, 232, 136)]
ROOT = [(24, 16, 40), (64, 40, 80), (184, 128, 48), (248, 216, 112)]
WALLD = (48, 40, 80)


def D_(Y, a, b): return np.clip((Y - a) / float(b - a), 0, 1) * 2 - .5
def X_(X): return np.minimum(X, W * 16 - 1 - X)


def geom(w, h):
    """the painting helpers of opening_lab work on one picture size: set it"""
    L.W, L.H, L.PW, L.PH = w, h, w * 16, h * 16; L.Y, L.X = np.mgrid[0:L.PH, 0:L.PW]; L.DX = np.abs(L.X - (L.PW - 1) / 2); L.DITH = (L.X + L.Y) % 2


def machine(st, f):
    """glass, crown, coils and desks of the opening lab, red while it runs, dead afterwards"""
    geom(15, 22); s, t = L.Sheet(), L.Sheet(); live = st == 0; q = 2 if live else 0; g = f if live else 0
    L.paint_glass(s, t, q, g); L.paint_heart(s, q, g); L.paint_crown(s, q, g); L.paint_coil(s, q, g); L.paint_desk(s, q, g)
    rim = L.front(195, 56, 12, 5); t.m(L.grow(rim) & (L.DX < 57) & (L.Y > 199), INK); t.m(rim & (L.Y > 199), L.pick(np.select([L.DX > 52, L.DX > 42, L.DX > 22], [1, 2, 3], 4), L.STEEL))
    s.mirror(); t.mirror()
    if live: L.beam(s, q, g)
    s.paste(L.emblem(16, 15), 103, 43)
    if live: L.desk_screens(s, q, g)
    a = np.array(s.im); Y, X, DX = L.Y, L.X, L.DX
    if not live:                                    # no light in the glass, the lamps are out
        G = (DX < 54) & (Y >= 62) & (Y <= 195 + 12 * np.sqrt(np.clip(1 - (DX / 54) ** 2, 0, 1))) & (a[..., 3] > 0)
        dark = [(24, 16, 64), (32, 24, 72), (40, 32, 88), (56, 48, 112), (72, 64, 128)]
        for i, c in enumerate(L.GLASS + [L.VIO[4]]):
            m = G & (a[..., :3] == np.array(c)).all(2); a[m, :3] = dark[min(i, 4)]
        for c, d in ((L.VIO[4], (72, 64, 128)), (L.CY[2], (40, 40, 72)), (L.CY[3], (56, 56, 96)), (L.VIO[3], (56, 48, 112)), (L.GRN[2], (40, 40, 72))):
            a[(a[..., :3] == np.array(c)).all(2) & (Y > 60) & ~((np.abs(DX) < 17) & (Y < 80)), :3] = d
    if st == 2:                                     # a big hole with sharp edges, pieces on the foot of the machine
        r = np.random.RandomState(5); jag = lambda n, k, lo, hi: np.interp(np.arange(n), np.arange(0, n + k, k), r.uniform(lo, hi, len(np.arange(0, n + k, k))))
        lft, rgt, up = jag(352, 9, 26, 46), jag(352, 7, 28, 48), jag(240, 8, 84, 104)
        inG = (DX < 51) & (Y < 189 + 9 * np.sqrt(np.clip(1 - (DX / 51) ** 2, 0, 1)))
        hole = inG & (X > 119.5 - lft[Y]) & (X < 119.5 + rgt[Y]) & (Y > up[X])
        ring = hole & (Y > 178); keep = a.copy(); a[hole, :3] = (16, 8, 32); a[hole & (Y > 150) & (D_(Y, 150, 178) > L.DITH), :3] = (32, 24, 72); a[ring, :3] = keep[ring, :3]
        e = L.grow(hole) & ~hole & (Y < 186); a[e, :3] = (200, 200, 240); e2 = L.grow(hole, 2) & ~L.grow(hole) & (Y < 186) & (L.DITH == 0); a[e2, :3] = (112, 104, 176)
        c = L.Sheet(); L.paint_heart(c, 0, 0); c.mirror(); c = np.array(c.im); m = c[..., 3] > 0; q = c[m][:, :3]
        for c1, c2 in ((L.VIO[4], (72, 64, 128)), (L.VIO[2], (56, 48, 112)), (L.CY[2], (40, 40, 72))): q[(q == np.array(c1)).all(1)] = c2
        a[m, :3] = q                                # the collar still hangs there, its two pipes end in the air
    top = np.array(t.im)
    return Image.fromarray(a), Image.fromarray(top)


def roots(s, live, f):
    """what grows out of the machine: black as volcano glass with veins of gold, over the whole floor (left half, mirrored)"""
    r = np.random.RandomState(11)
    def go(x, y, a, n, w):
        pts = [(x, y)]
        for i in range(n):
            a += r.uniform(-.55, .55); x += math.cos(a) * 9; y += math.sin(a) * 6.5
            if x > 160 or ((x - CXP) / RX) ** 2 + ((y - CY) / RY) ** 2 > .60: break
            pts.append((x, y))
            if w > 1 and i in (2, 5, 8): out.append(go(x, y, a + r.choice([-1, 1]) * r.uniform(.6, 1.1), 4, 1))
        lines.append((pts, w)); return pts
    lines, out = [], []
    for x, y, a in ((126, 176, 2.5), (118, 168, 2.95), (140, 182, 2.0), (150, 184, 1.8)): go(x, y, a, 13, 3)
    for pts, w in lines:
        if len(pts) > 1: s.d.line(pts, fill=ROOT[0], width=w + 3, joint='curve')
    for pts, w in lines:
        if len(pts) > 1: s.d.line(pts, fill=ROOT[1], width=w, joint='curve')
    for pts, w in lines:
        if len(pts) > 1 and w > 1: s.d.line(pts, fill=ROOT[3] if live else ROOT[2], width=1)


EYE = ['....vvvvvv....', '..vvwwwwwwvv..', '.vwwwppppwwwv.', 'vwwwpkkkkpwwwv', 'vwwwpkkkkpwwwv', '.vwwwppppwwwv.', '..vvwwwwwwvv..', '....vvvvvv....']


def monitor(s, x, y, w, kind, live, f):
    """a screen on the wall: what one of the shinies sees right now"""
    h = 20; s.r(x - 1, y - 1, x + w, y + h, INK); s.r(x, y, x + w - 1, y + h - 1, L.STEEL[2]); s.l(x, y, x + w - 1, y, L.STEEL[4]); s.r(x + 2, y + 2, x + w - 3, y + h - 3, INK)
    a, b, c, d = x + 2, y + 2, x + w - 3, y + h - 3
    if not live: s.r(a + 1, b + 1, c - 1, d - 1, (32, 32, 56)); s.l(a + 1, b + 1, a + 3, b + 1, (72, 72, 104)); return
    bg, m, hi = {'eye': (L.RED[0], L.RED[2], L.RED[3]), 'town': (L.CY[0], L.CY[2], L.CY[3]), 'sea': (L.CY[0], L.CY[1], L.CY[2]), 'wave': (L.VIO[0], L.VIO[2], L.VIO[4])}[kind]
    s.r(a + 1, b + 1, c - 1, d - 1, bg); mw = c - a - 1
    if kind == 'eye':
        q = (mw - 14) // 2; blink = f == 6
        for j, row in enumerate(EYE):
            for i, ch in enumerate(row):
                xx = a + 1 + q + i
                if ch != '.' and a < xx < c:
                    s.p(xx, b + 4 + j, m if ch == 'v' or blink else L.WHITE if ch == 'w' else L.RED[1] if ch == 'p' else INK)
        if blink: s.l(a + 2 + max(q, 0), b + 8, c - 2 - max(q, 0), b + 8, INK)
    elif kind == 'town':
        for i, (hh, ww) in enumerate(((5, 4), (8, 5), (4, 4), (7, 4))):
            x0 = a + 1 + sum(v + 1 for _, v in ((5, 4), (8, 5), (4, 4), (7, 4))[:i])
            if x0 + ww < c: s.r(x0, d - hh, x0 + ww - 1, d - 1, m); s.p(x0 + 1, d - hh + 2, hi if (f // 2 + i) % 3 else bg); s.p(x0 + 3, d - hh + 2, hi)
    else:
        for i in range(mw):
            yy = b + 8 + 3 * math.sin((i + f * 1.5) * 2 * math.pi / 12); s.p(a + 1 + i, round(yy), hi); s.p(a + 1 + i, round(yy) + 1, m)
            if kind == 'sea': s.l(a + 1 + i, round(yy) + 2, a + 1 + i, d - 1, m)


def hall(st, f):
    geom(W, H); s, t = L.Sheet(INK), L.Sheet(); X, Y, DX, D = L.X, L.Y, L.DX, L.DITH; live = st == 0
    e = np.sqrt((DX / RX) ** 2 + ((Y - CY) / float(RY)) ** 2); u = np.clip(DX / RX, 0, 1); root = np.sqrt(1 - u * u)
    yt, yb = CY - RY * root, CY + RY * root; ang = np.degrees(np.arcsin(u)); inside = DX < RX
    # ---- rock of the mountain around and above the wall
    xs = X_(X); lump = np.hypot((xs + (Y // 16 % 2) * 12) % 24 - 11.5, (Y % 16 - 8) * 1.45); q = np.random.RandomState(4).rand(64, 64)
    n = q[(Y // 2) % 32, (xs // 2) % 32]; ix = np.full(X.shape, 1); ix[(n > .97) & (xs % 32 < 16)] = 2
    crag = ((xs + 3 * (Y // 7)) % 32 < 7) & (Y % 32 < 3) | ((xs + 11) % 32 < 5) & ((Y + 15) % 32 < 2); ix[crag] = 0; ix[np.roll(crag, 1, 0) & ~crag] = 2
    s.m(np.ones(X.shape, bool), L.pick(ix, ROCK))
    dist = np.where(Y < CY, np.hypot(DX, np.minimum(0, Y - CY) * RX / (RY + 66.)) - RX, np.hypot(DX, (Y - CY) * RX / float(RY)) - RX)
    s.m(dist > 24, INK); near = dist < 5; s.m(near, L.pick(np.where(ix == 1, 2, ix + (ix == 2)), ROCK)); s.m((dist >= 5) & (dist < 7), INK)
    # ---- the round wall: steel between pillars, 66 high
    k = yt - Y; wall = inside & (k > 0) & (k <= 66); s.m(L.grow(wall), INK); sec = ang % 18
    ix = np.select([sec < 1.1, sec < 3.2, sec < 4.3, k > 62, k > 60, k < 4, k < 6, (k > 26) & (k < 28)], [0, 4, 0, 5, 2, 0, 4, 1], 2)
    ix = ix - (ang > 58) * (ix > 1) - (ang > 74) * (ix > 1); s.m(wall, L.pick(ix, L.WALL))
    lamp = wall & (k > 30) & (k < 40) & (sec > 1.4) & (sec < 2.9); s.m(lamp, L.RED[2] if live else (48, 40, 72)); s.m(wall & (k > 8) & (k < 11) & (sec > 4.3), L.VIO[1] if live else WALLD)
    # ---- floor: rock lip, lava, steel rim, plates
    fl = e <= 1; s.m(L.grow(fl, 2) & ~wall, INK); s.m(fl, L.pick(np.select([lump > 8.6, lump > 6, Y % 12 < 4], [1, 2, 4], 3), ROCK))
    lava = (e < .955) & (e > .80); s.m(L.grow(lava), INK); w = np.sin(X_(X) / 9. + Y / 5. + f * math.pi / 4) + np.sin(X_(X) / 5. - Y / 8. - f * math.pi / 4) * .7
    s.m(lava, L.pick(np.select([w > 1.25, w > .5, w > -.7], [4, 3, 2], 1), LAVA)); s.m(lava & (e > .935), LAVA[0]); s.m(lava & ((e - .80) * RY < 2.4), LAVA[0])
    # front of the platform over the lava
    s.m(fl & (e <= .80), FL[0]); dp = np.clip((Y - CY + 20) / 80., 0, 1); drop = (e > .80) & (e <= .80 + .05 * dp); s.m(drop, INK); s.m(drop & (e < .80 + .036 * dp), L.STEEL[0])
    p = e <= .79; uu, vv = (np.minimum(X, W * 16 - 1 - X) - 8) % 32, (Y - 8) % 32
    ix = np.full(X.shape, 2); ix[(uu == 1) | (vv == 1)] = 3; ix[(uu == 31) | (vv == 31)] = 1; ix[(uu == 0) | (vv == 0)] = 0
    glow = np.hypot(DX / 74., (Y - 200) / 40.); ix = ix + ((ix > 0) & ((glow < .8) | (glow < 1) & (D == 0))); s.m(p, L.pick(ix, FL))
    s.m((e <= .79) & (e > .765), L.STEEL[3]); s.m((e <= .765) & (e > .755), INK); s.m((e <= .79) & (e > .785), L.STEEL[4])
    for a, b, c in ((.60, .622, L.GOLD[1]), (.608, .616, L.GOLD[2])): s.m(p & (e > a) & (e < b), c)
    s.m(p & ((e > .59) & (e <= .60) | (e >= .622) & (e < .632)), FL[0])
    # ---- the bridge to the door
    lane = (DX < 26) & (Y > 286); s.m(lane & (DX < 26), INK); s.m(lane & (DX < 24), L.pick(np.select([Y % 16 == 0, Y % 16 == 1], [0, 4], 3), FL))
    s.m(lane & (DX > 20) & (DX < 23), L.RED[2] if live else L.STEEL[1]); s.m(lane & (DX > 20) & (DX < 22) & (Y % 8 < 5), L.RED[3] if live else L.STEEL[2]); s.m(lane & (Y > 322), L.pick(np.where(Y % 4 < 2, 0, 1), [INK, FL[1]]))
    s.m(lane & (Y > 330), INK)
    # ---- screens on the wall between the pillars: all of MAREA
    for i, (a0, kind) in enumerate(((31, 'town'), (49, 'eye'), (67, 'sea'))):
        a1, a2 = math.radians(a0 - 3.4), math.radians(a0 + 6.4); x1, x2 = CXP - RX * math.sin(a2), CXP - RX * math.sin(a1); wd = max(9, int(x2 - x1)); ym = CY - RY * math.cos(math.radians(a0 + 1.5))
        monitor(s, int(x1), int(ym - 54), wd, kind, live, f)
    roots(s, live, f)
    s.mirror()
    return s, t


def switch(s, live):
    """the big switch on the right desk"""
    x, y = 224, 134
    s.r(x, y, x + 15, y + 15, INK); s.r(x + 1, y + 1, x + 14, y + 14, L.GOLD[2])
    for i in range(-14, 16, 6):
        for j in range(14):
            if 0 < i + j < 14: s.p(x + 1 + i + j, y + 14 - j, INK); s.p(x + min(14, 2 + i + j), y + 14 - j, INK)
    s.r(x + 3, y + 3, x + 12, y + 12, INK); s.r(x + 4, y + 4, x + 11, y + 11, L.STEEL[2]); s.l(x + 4, y + 4, x + 11, y + 4, L.STEEL[4])
    q = 0 if live else 2; s.d.ellipse((x + 4, y + 3 + q, x + 11, y + 10), fill=L.RED[2] if live else L.RED[0], outline=INK)
    if live: s.l(x + 6, y + 4, x + 8, y + 4, L.RED[3])


def draw(st, f):
    lo, top = machine(st, f); s, t = hall(st, f)
    s.paste(L.emblem(32, 21), 136, 214)
    a = Image.new('RGBA', (W * 16, H * 16)); b = a.copy(); a.paste(lo, (MX, MY)); b.paste(top, (MX, MY)); s.paste(a, 0, 0); t.paste(b, 0, 0)
    switch(s, st == 0)
    if st == 2:                                     # splinters on the floor
        r = np.random.RandomState(2)
        for _ in range(26):
            x, y = int(r.uniform(104, 232)), int(r.uniform(178, 206)); s.p(x, y, (216, 216, 248)); s.p(x + 1, y, (144, 136, 208)); s.p(x + r.randint(0, 2), y + 1, INK)
    return s.im, t.im


# '#' blocked, '.' free
SOLID = ['#' * 21] * 11 + ['####.............####'] * 5 + ['#####...........#####', '#######.......#######', '#########...#########', '#########...#########', '#' * 21]


def shot(st=0, f=0, sprite=True):
    a, b = draw(st, f); a = a.copy()
    if sprite and st < 2: a.alpha_composite(K.person('OBJ_EVENT_GFX_DEOXYS_CHAMBER'), (88 + MX, 144 + MY))
    a.alpha_composite(b); return a.convert('RGB')


def tiles():
    def one(st, f):
        r = draw(st, f); geom(W, H); return r
    geom(W, H); L.STATES = 3; L.SOLID = SOLID; L.draw = one; L.NAME, L.TS, L.LAYOUT, L.SNAKE = NAME, TS, LAYOUT, 'helix_core'
    L.MARK = ('the core of Magmaw (dev_scripts/gen4/core_room.py)', 'end of the core')
    return L.Lab()


def state_scripts(l):
    """SHF_Core_EventScript_PowerOff / _GlassBroken: change the blocks that look different"""
    o = ''
    for lab, a, b in (('PowerOff', 0, 1), ('GlassBroken', 1, 2)):
        ch = [(x, y) for y in range(H) for x in range(W) if l.block(a, x, y) != l.block(b, x, y)]
        o += 'SHF_Core_EventScript_%s::\n' % lab + ''.join('\tsetmetatile %d, %d, 0x%03X, %d\n' % (x, y, l.block(b, x, y) & 0x3ff, l.block(b, x, y) >> 10 & 1) for x, y in ch) + '\treturn\n\n'
    return o


def build():
    l = tiles(); L.write_tiles(l); L.write_anim(l.anim)
    d = 'data/layouts/' + NAME; os.makedirs(d, exist_ok=True)
    np.array([[l.block(0, x, y) for x in range(W)] for y in range(H)], '<u2').tofile(d + '/map.bin')
    np.array([l.block(0, 0, H - 1)] * 4, '<u2').tofile(d + '/border.bin')   # rock, for the console scene at the side
    if not any(q.get('id') == LAYOUT for q in json.load(open('data/layouts/layouts.json'))['layouts']): shmap.add_layout(LAYOUT, NAME + '_Layout', W, H, NAME)
    K.add_layout(LAYOUT, W, H, NAME, 'gTileset_' + TS, 'gTileset_%sTwo' % TS)
    open('data/scripts/helix_core_lights.inc', 'w').write('@ Made by dev_scripts/gen4/core_room.py: the lights of the core go out, the glass breaks.\n' + state_scripts(l))
    return l


if __name__ == '__main__' and sys.argv[1:2] == ['preview']:
    o = Image.new('RGB', (W * 48 + 16, H * 16))
    for i in range(3): o.paste(shot(i, i * 2), (i * (W * 16 + 8), 0))
    o.resize((o.width * 2, o.height * 2), 0).save(sys.argv[2]); sys.exit()
if __name__ == '__main__': build()
