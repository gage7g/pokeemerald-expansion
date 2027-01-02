#!/usr/bin/env python3
"""The hidden Helix laboratory of the opening (clip 2, map HelixOpening_Lab): picture, tiles, tile animation, map, script.
Run from the repo root, as often as you like:

    python3 dev_scripts/gen4/opening_lab.py                 build everything
    python3 dev_scripts/gen4/opening_lab.py preview FILE    only draw the room (state 0, 1, 2 next to each other)

The hall is one screen wide (15 blocks) and the machine stands exactly in its middle, so the camera only has to go up and down.
Everything is painted by code: draw(state, frame) -> two sheets, 'lo' (under people) and 'top' (over people).
state: 0 calm, 1 charged (coils, cables and glass lit), 2 alarm (red lamps and screens).  frame: 0-7, the tile animation.
Lab cuts the sheets into tiles: a tile that looks different in the 8 frames becomes an animated one; those sit in front (tile 1 on).
The painted chamber is built around the 64x64 sprite OBJ_EVENT_GFX_DEOXYS_CHAMBER that stands on block (7, 12)."""
import json, math, os, re, struct, sys
sys.path[:0] = ['dev_scripts/gen4', 'dev_scripts/maps']
import numpy as np
from PIL import Image, ImageDraw
import shmap
import gymkit as K

STATES = 3
NAME, TS, LAYOUT = 'HelixOpening_Lab', 'OpeningLab', 'LAYOUT_HELIX_OPENING_LAB'
SNAKE, MARK = 'opening_lab', ('hidden laboratory of the opening (dev_scripts/gen4/opening_lab.py)', 'end of the hidden laboratory')     # core_room.py sets its own
W, H, NF = 15, 22, 8
PW, PH = W * 16, H * 16
Y, X = np.mgrid[0:PH, 0:PW]
DX = np.abs(X - (PW - 1) / 2)                       # distance from the middle line

INK = (24, 16, 40)
WALL = [INK, (40, 40, 72), (56, 56, 96), (72, 88, 136), (96, 112, 160), (168, 176, 208)]
STEEL = [(40, 40, 72), (72, 88, 136), (120, 128, 168), (168, 176, 208), (216, 224, 240), (248, 248, 248)]
VIO = [(40, 24, 88), (80, 40, 152), (128, 72, 216), (184, 128, 248), (232, 200, 248)]
CY = [(16, 56, 104), (40, 120, 168), (88, 200, 232), (184, 240, 248)]
GOLD = [(112, 72, 40), (184, 128, 48), (240, 192, 80), (248, 240, 168)]
RED = [(88, 16, 48), (168, 32, 56), (240, 72, 72), (248, 192, 152)]
GRN = [(16, 72, 80), (40, 144, 128), (96, 216, 152), CY[3]]
FLOOR = [(40, 40, 72), (56, 56, 96), (72, 88, 136), (96, 112, 160), (120, 128, 168), (168, 176, 208)]
GLASS = [(24, 16, 64), VIO[0], (56, 32, 120), VIO[1], VIO[2], VIO[3]]
WHITE = (248, 248, 248)


# =================================================================================================== painting helpers
class Sheet:
    def __init__(self, base=None):
        self.im = Image.new('RGBA', (PW, PH), base + (255,) if base else (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def m(self, mask, col):
        """fill a mask with one colour, or with a picture of colours"""
        a = np.array(self.im); col = np.asarray(col)
        a[mask, :3] = col[mask] if col.ndim == 3 else col; a[mask, 3] = 255
        self.im = Image.fromarray(a); self.d = ImageDraw.Draw(self.im)
    def r(self, x0, y0, x1, y1, col, edge=None): self.d.rectangle((x0, y0, x1, y1), fill=col, outline=edge)
    def l(self, x0, y0, x1, y1, col, w=1): self.d.line((x0, y0, x1, y1), fill=col, width=w)
    def p(self, x, y, col):
        if 0 <= x < PW and 0 <= y < PH: self.im.putpixel((int(x), int(y)), tuple(col) + (255,))
    def paste(self, im, x, y): self.im.alpha_composite(im, (x, y)); self.d = ImageDraw.Draw(self.im)
    def mirror(self):
        """the right half is the left half seen in a mirror"""
        l = self.im.crop((0, 0, PW // 2, PH)); self.im.paste(l.transpose(Image.FLIP_LEFT_RIGHT), (PW // 2, 0)); self.d = ImageDraw.Draw(self.im)


def pick(ix, cols): return np.array(cols)[np.clip(ix, 0, len(cols) - 1)]
def ell(cy, rx, ry): return (DX / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1
def front(cy, rx, ry, h):
    """the curved front of a round drum: h pixels under the front half of an ellipse"""
    yy = np.where(DX < rx, cy + ry * np.sqrt(np.clip(1 - (DX / rx) ** 2, 0, 1)), -99)
    return (DX < rx) & (Y > yy) & (Y <= yy + h)
def edge(mask):
    q = np.pad(mask, 1); return mask & ~(q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:])
def grow(mask, n=1):
    for _ in range(n):
        q = np.pad(mask, 1); mask = mask | q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]
    return mask
DITH = (X + Y) % 2


def drum(s, cy, rx, ry, h, ramp, rim=None, lights=None, band=None):
    """round machine part seen from above and in front: its top, its curved front, an ink outline. Light comes from the glass in the middle."""
    t, f = ell(cy, rx, ry), front(cy, rx, ry, h)
    s.m(grow(t | f), INK)
    s.m(t, ramp[3]); s.m(edge(t), ramp[4])
    u = DX / rx
    s.m(f, pick(np.select([u > .94, u > .8, u > .5, u > .2], [0, 1, 2, 3], 4), ramp))
    yy = cy + ry * np.sqrt(np.clip(1 - (DX / rx) ** 2, 0, 1)); k = Y - yy
    s.m(f & (k <= 1), pick(np.select([u > .94, u > .6], [2, 3], 5), ramp)); s.m(f & (k > h - 1), ramp[0])
    if band: s.m(f & (k > h * .4) & (k <= h * .4 + band[1]), band[0])
    if lights:
        for a in lights[1]:
            x = 119.5 - math.sin(math.radians(a)) * rx; yl = cy + ry * math.cos(math.radians(a)) + h * .55; x, yl = round(x), round(yl)
            s.r(x - 2, yl - 1, x + 2, yl + 1, INK); s.r(x - 1, yl, x + 1, yl, lights[0])
    return t | f


def strand(s, cx, y0, y1, amp, period, ph, cols, thick=3, rung=None, only=None):
    """double helix standing upright. cols = ((dark, mid, light) of strand A, the same of strand B)"""
    for part in ('back', 'rung', 'front') if only is None else only:
        for y in range(y0, y1 + 1):
            t = 2 * math.pi * (y / period) + ph; a, z = math.sin(t), math.cos(t); xa, xb = cx + amp * a, cx - amp * a
            if part == 'rung':
                if rung and y % 5 == 2 and abs(a) > .4: s.l(round(min(xa, xb)) + 1, y, round(max(xa, xb)) - 1, y, rung)
                continue
            for x, zz, c in ((xa, z, cols[0]), (xb, -z, cols[1])):
                if (zz > 0) != (part == 'front'): continue
                x = round(x) - thick // 2; col = (c[1], c[2]) if zz > 0 else (c[0], c[0])
                for k in range(thick): s.p(x + k, y, col[1] if k == 1 else col[0])


def emblem(rx, ry, floor=False):
    """our own Helix mark: a gold ring, inside it two strands that cross once and end in points like a flame"""
    w, h = rx * 2 + 1, ry * 2 + 1; im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); q = ry / rx
    d.ellipse((0, 0, w - 1, h - 1), fill=GOLD[1], outline=INK); d.ellipse((1, 1, w - 2, h - 2), outline=GOLD[2])
    d.ellipse((3, 3, w - 4, h - 4), fill=VIO[0], outline=INK)
    n = h - 11
    for j in range(n):
        t = j / (n - 1); y = 5 + j; a = math.sin(2 * math.pi * t); z = math.cos(math.pi * t * 2)
        amp = rx * .42; wd = 2.2 + rx * .07 * math.sin(math.pi * t)
        L, R = rx - amp * a, rx + amp * a
        if j % 4 == 2 and abs(a) > .55: d.line((min(L, R) + 2, y, max(L, R) - 2, y), fill=VIO[3])
        for x, c in ((L, (VIO[2], VIO[4])), (R, (GOLD[2], GOLD[3]))):
            d.line((round(x - wd), y, round(x + wd), y), fill=INK); d.line((round(x - wd) + 1, y, round(x + wd) - 1, y), fill=c[0]); d.point((round(x - wd) + 1, y), fill=c[1])
    return im


# =================================================================================================== the room
WALLY = 176                                         # the back wall ends here, the floor begins


def paint_wall(s, st):
    m = Y < WALLY; x = np.where(X < 120, X, 239 - X); u, v = (x + 8) % 32, (Y + 8) % 48
    ix = np.full(X.shape, 2); ix[u == 1] = 3; ix[v == 1] = 3; ix[(u == 31) | (v == 47)] = 1; ix[(u == 0) | (v == 0)] = 0
    ix[(u >= 5) & (u <= 27) & (v >= 6) & (v <= 42) & ((u == 5) | (v == 6))] = 1; ix[(u >= 5) & (u <= 27) & (v >= 6) & (v <= 42) & ((u == 27) | (v == 42))] = 3
    for a in (3, 29):
        for b in (3, 45): ix[(u == a) & (v == b)] = 4
    ix[(Y < 40) & (ix > 0) & ((Y < 24) | (DITH == 0))] -= 1
    s.m(m, pick(ix, WALL))
    # light of the big glass on the wall
    q = (DX / 92) ** 2 + ((Y - 128) / 74.) ** 2; g = m & ((q <= .8) | (q <= 1) & (DITH == 0)); s.m(g & (ix == 2), (64, 56, 120)); s.m(g & (ix == 1), WALL[2])
    s.r(0, 158, 239, 175, WALL[1]); s.l(0, 158, 239, 158, INK); s.l(0, 159, 239, 159, STEEL[3]); s.r(0, 160, 239, 161, STEEL[2]); s.l(0, 162, 239, 162, STEEL[0])
    for a in range(4, 120, 8): s.r(a, 165, a + 4, 170, WALL[0]); s.l(a, 170, a + 4, 170, WALL[3])
    s.l(0, 173, 239, 173, VIO[2] if st < 2 else RED[1]); s.l(0, 174, 239, 174, VIO[3] if st < 2 else RED[2]); s.l(0, 175, 239, 175, INK)


def paint_floor(s, st):
    m = Y >= WALLY; x = np.where(X < 120, X, 239 - X); u, v = (x + 8) % 32, (Y - 16) % 32
    d = np.sqrt((DX / 118) ** 2 + ((Y - 222) / 62.) ** 2); zone = np.select([d < .62, (d < .72) & (DITH == 0), d < 1.05, (d < 1.15) & (DITH == 0)], [2, 2, 1, 1], 0)
    ix = np.full(X.shape, 2); ix[(u == 1) | (v == 1)] = 3; ix[(u == 31) | (v == 31)] = 1; ix[(u == 0) | (v == 0)] = 0
    ix = np.where(ix == 0, 0, ix + zone - (zone > 0)); ix[(ix > 0) & (zone == 0) & (ix == 1)] = 1
    s.m(m, pick(ix, FLOOR))
    # small lights where four plates meet
    c = m & (Y > 250) & ((u <= 1) | (u >= 30)) & ((v <= 1) | (v >= 30)); s.m(c, VIO[1]); s.m(c & (u <= 1) & (v <= 1), VIO[3])
    s.m(m & (Y < 182), pick(np.where(ix == 0, 0, 1), FLOOR)); s.m(m & (Y == 182) & (DITH == 0), FLOOR[1])
    # the way in: a lighter lane with light strips
    lane = (Y >= 244) & (DX < 24); s.m(lane, pick(np.select([(Y - 4) % 16 == 0, (Y - 4) % 16 == 1], [2, 4], 3), FLOOR))
    e = (Y >= 244) & (DX >= 24) & (DX < 28); s.m(e, INK); s.m((Y >= 244) & (DX >= 25) & (DX < 27), VIO[2] if st < 2 else RED[1]); s.m((Y >= 244) & (DX >= 25) & (DX < 26) & (Y % 8 < 5), VIO[4] if st < 2 else RED[3])


def paint_inlay(s, st):
    """power lines sunk into the floor from the tanks to the lane, and two gratings"""
    c, h = ((VIO[1], VIO[2]), (VIO[2], VIO[4]), (RED[1], RED[2]))[st]
    for pts in ([(29, 249), (58, 249), (66, 257), (95, 257)], [(29, 311), (58, 311), (66, 303), (95, 303)]):
        s.d.line(pts, fill=INK, width=4); s.d.line(pts, fill=c, width=2); s.d.line([(x, y - 1) for x, y in pts], fill=h, width=1)
        x, y = pts[2]; s.d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=STEEL[2], outline=INK); s.d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=h, outline=INK)
    s.r(40, 269, 79, 291, INK); s.r(41, 270, 78, 290, STEEL[1]); s.l(41, 270, 78, 270, STEEL[3]); s.r(43, 272, 76, 288, WALL[0])
    for x in range(44, 76, 4): s.r(x, 273, x + 1, 288, STEEL[1]); s.l(x, 273, x, 288, STEEL[2])
    s.r(43, 279, 76, 281, STEEL[1]); s.l(43, 279, 76, 279, STEEL[3])
    for x in (42, 77):
        for y in (271, 289): s.p(x, y, INK)


def paint_frame(s):
    """the edge of the hall"""
    s.r(0, 340, 90, 351, INK); s.r(0, 341, 89, 345, WALL[3]); s.l(0, 341, 89, 341, WALL[5]); s.r(0, 346, 89, 351, WALL[0])
    s.r(97, 326, 142, 339, INK); s.r(98, 327, 141, 338, VIO[1], GOLD[2]); s.d.polygon([(113, 330), (126, 330), (119.5, 336)], fill=GOLD[2])
    s.r(0, 176, 2, 351, WALL[0]); s.l(3, 176, 3, 340, WALL[3]); s.l(4, 176, 4, 340, INK)


def pipe(s, pts, w, ramp):
    """bent pipe or cable: ink outline, body, light line"""
    s.d.line(pts, fill=INK, width=w + 2, joint='curve'); s.d.line(pts, fill=ramp[1], width=w, joint='curve')
    if w > 2: s.d.line([(x - w // 4, y - w // 4) for x, y in pts], fill=ramp[2], width=max(1, w // 3), joint='curve')


def curve(a, b, sag, n=14):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) for t in (i / n for i in range(n + 1))]


def paint_high(s, top, st, f):
    """pipes, cables and the catwalk high on the wall"""
    for x in (6, 13): 
        s.r(x, 0, x + 5, 96, STEEL[1], INK); s.l(x + 1, 0, x + 1, 95, STEEL[3]); s.l(x + 4, 0, x + 4, 95, STEEL[0])
        for y in (30, 62): s.r(x - 1, y, x + 6, y + 4, STEEL[2], INK); s.l(x, y + 1, x + 5, y + 1, STEEL[4])
    # door on the catwalk
    s.r(24, 62, 43, 100, INK); s.r(25, 63, 42, 100, STEEL[2]); s.l(25, 63, 42, 63, STEEL[4]); s.r(27, 67, 40, 100, STEEL[1], INK); s.l(33, 68, 33, 100, INK); s.l(34, 68, 34, 100, STEEL[3])
    s.r(29, 72, 31, 80, CY[1]); s.r(36, 72, 38, 80, CY[1]); s.l(29, 72, 31, 72, CY[3]); s.l(36, 72, 38, 72, CY[3])
    lamp = VIO[3] if st < 2 else (RED[2] if f % 4 < 2 else RED[1]); s.r(30, 56, 37, 60, INK); s.r(31, 57, 36, 59, lamp); s.l(32, 57, 34, 57, WHITE if st < 2 or f % 4 < 2 else RED[2])
    # catwalk
    s.m((Y >= 100) & (Y < 112) & (X < 51), pick(np.select([(Y - 100) % 4 == 3, X % 3 == 0], [0, 1], 2), [WALL[1], STEEL[0], STEEL[1]])); s.l(0, 99, 50, 99, INK); s.l(0, 100, 50, 100, STEEL[2])
    s.r(0, 112, 51, 119, INK); s.l(0, 112, 50, 112, STEEL[4]); s.l(0, 113, 50, 113, STEEL[2])
    s.m((Y >= 114) & (Y < 118) & (X < 51), pick(((X + Y) % 10 < 5).astype(int), [INK, GOLD[2]])); s.r(50, 100, 51, 119, INK)
    s.m((Y >= 120) & (Y < 125) & (X < 54), WALL[1]); s.m((Y == 125) & (X < 54) & (DITH == 0), WALL[1])
    for x in (6, 34): s.d.polygon([(x, 120), (x + 12, 120), (x, 132)], fill=STEEL[1], outline=INK); s.l(x + 1, 121, x + 9, 121, STEEL[3])
    for x in range(1, 50, 12):
        top.r(x, 96, x + 2, 112, INK); top.l(x + 1, 97, x + 1, 111, STEEL[3])
    top.r(0, 94, 51, 97, INK); top.r(0, 95, 50, 96, STEEL[3]); top.l(0, 95, 50, 95, STEEL[5]); top.l(0, 104, 50, 104, INK); top.l(0, 103, 50, 103, STEEL[2])


def paint_rack(s, st, f):
    """wall screen and computers under the catwalk"""
    s.r(3, 127, 34, 150, INK); s.r(4, 128, 33, 149, STEEL[2]); s.l(4, 128, 33, 128, STEEL[4]); s.r(6, 130, 31, 147, GLASS[0], INK)
    # computer cabinets on the floor
    for x in (3, 17):
        s.r(x, 152, x + 13, 192, INK); s.r(x + 1, 153, x + 12, 157, STEEL[2]); s.l(x + 1, 153, x + 12, 153, STEEL[4]); s.r(x + 1, 158, x + 12, 191, STEEL[0]); s.l(x + 1, 158, x + 1, 191, STEEL[2])
        for i, y in enumerate(range(161, 188, 6)):
            s.r(x + 3, y, x + 11, y + 3, INK); on = (i * 5 + x + f // 2) % 4
            c = [CY[2], VIO[3], GRN[2], VIO[3]][(i + x) % 4] if st < 2 else RED[2]
            s.r(x + 4, y + 1, x + 4 + (on * 2), y + 2, c if on else WALL[2]); s.p(x + 10, y + 1, GOLD[2] if (f // 2 + i) % 3 else WALL[3])


def screens(s, st, f):
    """what the two wall screens and the desk screens show; the two sides differ"""
    base, hi, dim = ((CY[2], CY[3], CY[1]), (VIO[3], VIO[4], VIO[2]), (RED[2], RED[3], RED[1]))[2 if st == 2 else 0]
    for i in range(24):                              # left: a running wave
        y = 138.5 + (5 if st else 3) * math.sin((i + f * 3) * 2 * math.pi / 12) * (1 if (i // 6) % 2 else .5); s.p(7 + i, round(y), base); s.p(7 + i, round(y) + 1, dim)
    s.l(7, 145, 30, 145, dim)
    if st == 2:                                      # right: warning sign
        s.d.polygon([(220, 132), (229, 145), (211, 145)], fill=RED[2] if f % 4 < 2 else RED[1], outline=RED[3]); s.l(220, 136, 220, 141, WHITE); s.p(220, 143, WHITE)
    else:                                            # right: bars
        for i in range(7):
            h = [5, 9, 7, 12, 8, 10, 4][i] + [0, 1, 2, 1, 0, -1, -2, -1][(f + i * 3) % 8] + (2 if st else 0); s.r(210 + i * 3, 146 - min(h, 14), 211 + i * 3, 145, [CY[2], VIO[3]][i % 2])


def paint_glass(s, top, st, f):
    """the big machine in the middle, from the ceiling down to its round foot"""
    # hazard ring on the floor and the feet
    ring, inner = ell(235, 43, 17), ell(235, 35, 13)
    ang = np.degrees(np.arctan2((Y - 235) / 17., (119.5 - np.where(X < 120, X, 239 - X)) / 43.))
    s.m(ring & (Y > 206), pick((ang // 9 % 2).astype(int), [INK, GOLD[2]])); s.m((edge(ring) | (grow(inner) & ~inner)) & (Y > 206), INK)
    s.m(inner & (Y > 206), FLOOR[2])
    drum(s, 199, 77, 19, 6, STEEL[:5] + [WHITE])
    lit = {0: VIO[3], 1: CY[3], 2: RED[2] if f % 4 < 2 else RED[1]}[st]
    drum(s, 194, 66, 16, 8, [WALL[1], WALL[2], WALL[3], WALL[4], WALL[5], STEEL[4]], lights=(lit, (0, 18, 37, 57)))
    # glass: x 66..173
    G = (DX < 54) & (Y >= 62) & (Y <= 195 + 12 * np.sqrt(np.clip(1 - (DX / 54) ** 2, 0, 1)))
    s.m(grow(G), INK)
    lev = np.select([DX > 50, DX > 40, DX > 27, DX > 13], [0, 1, 2, 3], 4) * 1.
    k = lev + ((X + Y * 0) % 2) * 0
    base = GLASS[:5] if st == 0 else GLASS[1:] if st == 1 else [GLASS[0], (72, 24, 80), (112, 32, 96), (152, 40, 112), (200, 72, 128)]
    s.m(G, pick(k.astype(int), base))
    for b in (50, 40, 27, 13): s.m(G & (np.abs(DX - b) < 1) & (Y % 2 == 0), base[{50: 1, 40: 2, 27: 3, 13: 4}[b]])
    # round floor inside the glass, with a ring of light
    fl = ell(194, 53, 12); s.m(fl & G, VIO[1]); s.m(fl & ~ell(194, 48, 10) & G, VIO[2] if st < 2 else RED[1]); s.m(ell(194, 40, 8.5) & ~ell(194, 36, 7) & G, VIO[3] if st < 2 else RED[2])
    # rising sparks inside the glass (8 frames, 4 pixels a frame)
    for i, (x, y0) in enumerate(((72, 4), (80, 20), (91, 11), (96, 28), (76, 30), (86, 0))):
        for y in range(80 + y0 - f * 4, 190, 32):
            if y >= 82: s.p(x, y, base[4] if i % 2 else VIO[3]); s.p(x, y + 1, base[3])
    # glass shine
    s.m(G & (DX > 46) & (DX < 48), base[3]); s.m(G & (DX > 42) & (DX < 45) & (Y > 84) & (Y < 176), base[4]); s.m(G & (DX > 43) & (DX < 45) & (Y > 90) & (Y < 150), VIO[4])
    # metal hoops round the glass
    for y in (112, 160):
        h = front(y - 6, 56, 6, 4) & (DX > 26); s.m(grow(h), INK); s.m(h, pick(np.select([DX > 50, DX > 38], [1, 2], 3), STEEL)); 
        for q in (31, 45): s.r(119 - q - 1, y - 4 if q == 45 else y - 1, 119 - q, y - 3 if q == 45 else y, lit)


def paint_heart(s, st, f):
    """the collar that holds the chamber and the light helix that climbs from it into the crown"""
    # collar: y 126..144, the two pipes of the sprite (x 109..111, 128..130) go into it
    for x in (108, 127): s.r(x, 136, x + 4, 146, INK); s.r(x + 1, 136, x + 3, 146, STEEL[2]); s.l(x + 1, 136, x + 1, 146, STEEL[4])
    drum(s, 128, 27, 6, 7, STEEL[:5] + [WHITE], lights=(CY[2] if st < 2 else RED[2], (0, 40)))
    s.m(ell(128, 19, 4), INK); s.m(ell(128, 18, 3.4), VIO[2]); s.m(ell(128, 13, 2.4), VIO[4])


def beam(s, st, f):
    ph = f / NF * 2 * math.pi
    A = (VIO[1], VIO[3], VIO[4]) if st < 2 else (RED[0], RED[2], RED[3]); B = (GOLD[0], GOLD[2], GOLD[3])
    strand(s, 119.5, 85, 127, 14, 32, ph, (A, B), 3, rung=VIO[2] if st < 2 else RED[1])


def paint_crown(s, st, f):
    """the head of the machine under the ceiling"""
    for x, w in ((84, 9), (104, 11)):                 # fat pipes into the ceiling
        s.r(x, 0, x + w, 34, STEEL[1], INK); s.r(x + 2, 0, x + 3, 34, STEEL[3]); s.r(x + w - 2, 0, x + w - 1, 34, STEEL[0])
        for y in (6, 22): s.r(x - 1, y, x + w + 1, y + 4, STEEL[2], INK); s.l(x, y + 1, x + w, y + 1, STEEL[4])
    lit = {0: VIO[3], 1: CY[3], 2: RED[2] if f % 4 < 2 else RED[1]}[st]
    dark = [WALL[0], WALL[1], WALL[2], WALL[3], WALL[4], WALL[5]]
    drum(s, 64, 58, 7, 12, STEEL[:5] + [WHITE], lights=(lit, (14, 30, 46, 64)))
    drum(s, 52, 64, 8, 12, dark, band=(GOLD[2], 1.6))
    drum(s, 42, 48, 6, 11, STEEL[:5] + [WHITE]); drum(s, 32, 36, 5, 10, dark)
    # cables from the crown to the wall
    for a, b, g, w in (((57, 58), (20, 43), 5, 3), ((74, 40), (20, 32), 12, 3)): pipe(s, curve(a, b, g), w, [WALL[0], VIO[1] if st else WALL[3], VIO[3] if st else WALL[5]])
    for y in (28, 40): s.r(18, y, 22, y + 7, STEEL[2], INK); s.l(19, y + 1, 21, y + 1, STEEL[4])


def paint_coil(s, st, f):
    """copper coil with a light ball, beside the glass"""
    x = 48; s.m(grow(np.hypot(X - x, (Y - 198) * 2.2) < 14), INK) ; s.m(np.hypot(X - x, (Y - 198) * 2.2) < 14, STEEL[1])
    s.r(x - 11, 184, x + 11, 198, INK); s.r(x - 10, 185, x + 10, 197, STEEL[1]); s.l(x - 10, 185, x + 10, 185, STEEL[4]); s.r(x - 10, 186, x - 9, 197, STEEL[3])
    s.r(x - 5, 140, x + 5, 184, INK)
    for y in range(141, 184, 4):
        s.r(x - 7, y, x + 7, y + 2, INK); s.l(x - 6, y, x + 6, y, GOLD[2]); s.l(x - 6, y + 1, x + 6, y + 1, GOLD[1]); s.l(x - 5, y, x - 2, y, GOLD[3])
        s.l(x - 4, y + 3, x + 4, y + 3, GOLD[0])
    s.r(x - 4, 135, x + 4, 140, STEEL[2], INK)
    r = np.hypot(X - x + .0, Y - 128); on = st > 0
    if on: s.m((r < 13 + (f % 2)) & (r > 9) & (DITH == 0), VIO[2] if st == 1 else RED[1])
    B = [VIO[1], VIO[2], VIO[3], VIO[4], WHITE] if not on else [VIO[2], VIO[3], VIO[4], WHITE, WHITE] if st == 1 else [RED[0], RED[1], RED[2], RED[3], WHITE]
    s.m(r < 9.3, INK); l = np.hypot(X - x + 2.5, Y - 125); s.m(r < 8.3, pick(np.select([l < 2, l < 4.5, l < 7.5, l < 9.6], [4, 3, 2, 1], 0), B))


def paint_desk(s, st, f):
    """control desk: two screens, slanted keyboard, cupboard"""
    c = (CY[2], CY[3], CY[1]) if st < 2 else (RED[2], RED[3], RED[1])
    s.m((np.hypot((X - 46) / 26., (Y - 222) / 6.) < 1), FLOOR[1])
    s.r(24, 200, 67, 222, INK)
    for x in (27, 47):                                # screens
        s.r(x, 180, x + 17, 196, INK); s.r(x + 1, 181, x + 16, 195, STEEL[3]); s.l(x + 1, 181, x + 16, 181, WHITE); s.r(x + 3, 183, x + 14, 193, GLASS[0], INK); s.r(x + 7, 196, x + 10, 199, STEEL[1], INK)
    s.r(25, 199, 66, 208, STEEL[3]); s.l(25, 199, 66, 199, WHITE); s.l(25, 208, 66, 208, STEEL[1])          # keyboard plate
    for x in range(28, 46, 3): s.r(x, 202, x + 1, 203, STEEL[0]); s.r(x, 205, x + 1, 206, STEEL[0])
    for i, x in enumerate((49, 53, 57, 61)): s.r(x, 202, x + 2, 206, INK); s.r(x + 1, 203, x + 2, 205, [c[0], VIO[3], GOLD[2], c[1]][(i + f // 2) % 4] if st else [c[0], VIO[3], GOLD[2], c[1]][i])
    s.r(25, 209, 66, 221, STEEL[2]); s.l(25, 209, 66, 209, INK); s.r(25, 220, 66, 221, STEEL[1]); s.l(25, 210, 25, 219, STEEL[3])
    for x in (28, 48): s.r(x, 212, x + 15, 218, STEEL[1], INK); s.l(x + 1, 213, x + 14, 213, STEEL[3])


def desk_screens(s, st, f):
    c = (CY[2], CY[3], CY[1]) if st < 2 else (RED[2], RED[3], RED[1])
    for side, x0 in ((0, 31), (1, 51), (1, 179), (0, 199)):
        if side == 0:
            for j in range(9):                       # small turning helix
                a = math.sin(2 * math.pi * (j / 9 + f / NF)); s.p(round(x0 + 4.5 + 4 * a), 184 + j, c[1]); s.p(round(x0 + 4.5 - 4 * a), 184 + j, VIO[3] if st < 2 else RED[1])
        else:
            for j in range(4): s.l(x0, 185 + j * 2, x0 + [8, 5, 9, 4][(j + f // 2) % 4], 185 + j * 2, c[0] if j % 2 else c[2])


CURL = '''
....kkkkk.......
...kdddddkk.....
..kdlldddddk....
..kdlddddddk....
.kddddddkkddk...
.kdkkdddddddk...
.kddddddddddk...
..kdddddkddddk..
...kkkkkddlldk..
....kddkdlllddk.
...kdddkdlllddk.
...kkkkddlldddk.
...kddddddddddk.
...kkkddddddddk.
..k..kkddddddk..
..kk...kkdddk...
...kkkkkkddk....
.....kkkkkk.....'''.strip().split('\n')


def paint_tank(s, y, st, f, liq, body):
    """specimen tank by the side wall, x 6..29; the glass is 34 high"""
    D, M, L, HI = liq; x0, x1 = 6, 29
    s.m(np.hypot((X - 18) / 15., (Y - (y + 55)) / 5.) < 1, FLOOR[1])
    s.r(x0, y + 6, x1, y + 46, INK); s.r(x0 + 1, y + 6, x1 - 1, y + 45, M); s.r(x0 + 1, y + 6, x0 + 3, y + 45, D); s.r(x1 - 3, y + 6, x1 - 1, y + 45, D)
    s.m((X >= x0 + 4) & (X <= x1 - 4) & (Y >= y + 8) & (Y < y + 12) & (DITH == 0), L)
    if body == 'curl':                               # something small, asleep
        for j, r_ in enumerate(CURL):
            for i, ch in enumerate(r_):
                if ch != '.': s.p(10 + i, y + 17 + j, {'d': D, 'k': INK, 'l': L, 'h': HI}[ch])
    else:                                            # a grown cell cluster
        for a, b, r in ((18, 26, 5.6), (14, 20, 3.6), (22, 18, 3.8), (16, 33, 3.4), (22, 33, 2.8)):
            q = np.hypot(X - a, Y - y - b); s.m(q < r, D); s.m(np.hypot(X - a + 1, Y - y - b + 1) < r * .45, L)
    for i, (x, b) in enumerate(((11, 0), (25, 9), (23, 4), (12, 12))):
        yy = y + 42 - (b + f * 2) % 16 - (16 if i % 2 else 0); s.p(x, yy, HI)
    s.l(x0 + 4, y + 10, x0 + 4, y + 40, HI); s.l(x0 + 6, y + 13, x0 + 6, y + 24, L)
    for yy, h in ((y, 8), (y + 43, 11)):
        s.r(x0 - 2, yy, x1 + 2, yy + h, INK); s.r(x0 - 1, yy + 1, x1 + 1, yy + h - 1, STEEL[2]); s.r(x0 - 1, yy + 1, x1 + 1, yy + 2, STEEL[4]); s.r(x0 - 1, yy + h - 2, x1 + 1, yy + h - 1, STEEL[1])
    s.r(15, y + 48, 20, y + 50, INK); s.r(16, y + 49, 19, y + 49, L)


def paint_stage(s, st, f):
    """test platform under the Nidorino, the power line to it, a cable from each desk"""
    live = st > 0
    for a, b, g in (((68, 219), (97, 238), 7),): pipe(s, curve(a, b, g), 3, [WALL[0], VIO[1] if live else WALL[2], VIO[3] if live else WALL[4]])
    s.r(113, 214, 126, 230, INK); s.r(114, 214, 125, 230, STEEL[1]); s.r(116, 214, 123, 230, [VIO[1], CY[2], RED[1]][st]); s.r(118, 214, 121, 230, [VIO[2], WHITE, RED[2]][st])
    drum(s, 234, 27, 10, 5, STEEL[:5] + [WHITE])
    c = [(VIO[1], VIO[2], VIO[3]), (VIO[2], VIO[3], WHITE), (RED[0], RED[1], RED[2])][st]
    s.m(ell(234, 24, 8.4), INK); s.m(ell(234, 23, 7.8), c[0]); s.m(ell(234, 19, 6.2), c[1]); s.m(ell(234, 15.5, 5), c[0]); s.m(ell(234, 9, 2.8), c[2] if live else c[1])
    for a in range(0, 100, 30):                      # four clamps on the rim
        x, y = 119.5 - 24 * math.sin(math.radians(a)), 234 + 8.4 * math.cos(math.radians(a))
        if a in (30, 60): s.r(round(x) - 2, round(y) - 2, round(x) + 2, round(y) + 1, INK); s.r(round(x) - 1, round(y) - 1, round(x) + 1, round(y), GOLD[2])


def spark(s, a, b, seed, col, amp=6):
    r = np.random.RandomState(seed); n = 6
    pts = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n + (0 if i in (0, n) else r.randint(-amp, amp + 1))) for i in range(n + 1)]
    s.d.line(pts, fill=col[0], width=3); s.d.line(pts, fill=col[1], width=1)


def draw(st, f):
    s, t = Sheet(WALL[0]), Sheet()
    paint_wall(s, st); paint_floor(s, st); paint_inlay(s, st); paint_frame(s); paint_high(s, t, st, f); paint_rack(s, st, f)
    paint_glass(s, t, st, f); paint_heart(s, st, f); paint_crown(s, st, f); paint_coil(s, st, f); paint_desk(s, st, f)
    paint_tank(s, 196, st, f, GRN, 'curl')
    paint_tank(s, 258, st, f, VIO[1:], 'cells')
    paint_stage(s, st, f)
    # the front rim of the glass passes before the foot of the chamber
    rim = front(195, 56, 12, 5); t.m(grow(rim) & (DX < 57) & (Y > 199), INK); t.m(rim & (Y > 199), pick(np.select([DX > 52, DX > 42, DX > 22], [1, 2, 3], 4), STEEL))
    s.mirror(); t.mirror()
    # things that are not the same on both sides
    beam(s, st, f)
    screens(s, st, f); desk_screens(s, st, f)
    s.paste(emblem(16, 15), 103, 43); s.paste(emblem(30, 20), 89, 280)
    if st == 1:
        for sd, m_ in ((f // 2, 0), (f // 2 + 9, 1)):
            q = Sheet(); spark(q, (57, 128), (68, 118 + (sd % 4) * 3), sd, (VIO[2], WHITE)); im = q.im.transpose(Image.FLIP_LEFT_RIGHT) if m_ else q.im; s.paste(im, 0, 0)
    return s.im, t.im


# '#' blocked, '.' free
SOLID = '''
###############
###############
###############
###############
###############
###############
...#########...
###############
###############
###############
###############
###############
###############
###############
##....#.#....##
##...........##
##...........##
##...........##
##...........##
##...........##
#.............#
#######.#######'''.strip().split('\n')


def shot(st=0, f=0, sprite=True):
    a, b = draw(st, f); a = a.copy()
    if sprite: a.alpha_composite(K.person('OBJ_EVENT_GFX_DEOXYS_CHAMBER'), (88, 144))
    a.alpha_composite(b); return a.convert('RGB')


# =================================================================================================== pictures -> tiles
class Lab:
    """every tile is a little film of NF pictures; films that stand still are normal tiles, the others come first and are animated"""
    def __init__(self):
        self.solid = SOLID; keys = {}; self.at = np.zeros((STATES, H, W), int)
        code = lambda im: np.where(np.array(im)[..., 3] > 0, (lambda q: q[..., 0] << 16 | q[..., 1] << 8 | q[..., 2])(np.array(im)[..., :3].astype(int) // 8 * 8) + 1, 0)
        for st in range(STATES):
            fr = [[code(L) for L in draw(st, f)] for f in range(NF)]
            lo, top = (np.stack([q[i] for q in fr]) for i in (0, 1))
            for y in range(H):
                for x in range(W):
                    s = np.s_[:, y * 16:y * 16 + 16, x * 16:x * 16 + 16]; L = (lo[s], top[s])
                    q = [M[:, k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8] for M in L for k in range(4)]
                    self.at[st, y, x] = keys.setdefault(tuple(np.ascontiguousarray(v, np.int32).tobytes() for v in q) + (0x40000000 if top[s].any() else 0x20000000,), len(keys))
        self.keys = list(keys); self.pack()

    def pack(self):
        pix = {t: np.frombuffer(t, np.int32).reshape(NF, 8, 8) for k in self.keys for t in k[:8]}
        rgb = lambda c: np.array([(c - 1) >> 16, (c - 1) >> 8 & 255, (c - 1) & 255])
        use = {}
        for p in pix.values():
            for c, n in zip(*np.unique(p, return_counts=True)):
                if c: use[int(c)] = use.get(int(c), 0) + int(n)
        remap = {c: c for c in use}; joined = []
        sets0 = {frozenset(int(c) for c in np.unique(p) if c) for p in pix.values()} - {frozenset()}
        while True:                                     # join the closest colours until 13 palettes of 15 are enough
            sets = {frozenset(remap[c] for c in s) for s in sets0}; sets = [s for s in sets if not any(s < t for t in sets)]
            big = [s for s in sets if len(s) > 15]; pals = None if big else K.TileSet._bins(sets)
            if pals is not None: break
            live = sorted(set().union(*big) if big else set(remap.values())); P = np.array([rgb(c) for c in live], float); U = np.array([use[c] for c in live], float)
            D = ((P[:, None] - P[None]) ** 2 * np.array([2, 4, 3])).sum(2) * (1 + np.minimum(U[:, None], U[None]) ** .35); D[np.tril_indices(len(live))] = 1e18
            i, j = np.unravel_index(D.argmin(), D.shape); a, b = live[i], live[j]
            if use[a] > use[b]: a, b = b, a
            use[b] += use[a]; joined.append((tuple(rgb(a)), tuple(rgb(b)))); remap = {k: (b if v == a else v) for k, v in remap.items()}
        self.joined, self.pals = joined, [sorted(p) for p in pals] + [[] for _ in range(13 - len(pals))]
        moves = lambda p: bool((p != p[:1]).any())
        self.tiles = [np.zeros((NF, 8, 8), np.uint8)]; known = {self.tiles[0].tobytes(): (0, 0)}; ent = {}; self.anim = 0
        for t in sorted(pix, key=lambda t: (not moves(pix[t]), t)):
            p = pix[t]
            if not p.any(): ent[t] = 0; continue
            q = np.vectorize(lambda c: remap.get(int(c), 0))(p); s = set(np.unique(q).tolist()) - {0}; best = None
            for n, pal in enumerate(self.pals):
                if not s <= set(pal): continue
                ix = np.zeros(q.shape, np.uint8)
                for i, c in enumerate(pal): ix[q == c] = i + 1
                if ix.tobytes() in known: best = known[ix.tobytes()], n, None; break
                best = best or (None, n, ix)
            hit, n, ix = best
            if hit is None:
                i = len(self.tiles); self.tiles.append(ix); hit = (i, 0)
                if moves(p): self.anim = i
                for f in range(4):
                    g = ix[:, :, ::-1] if f & 1 else ix; g = g[:, ::-1] if f & 2 else g
                    known.setdefault(np.ascontiguousarray(g).tobytes(), (i, f))
            ent[t] = hit[0] | hit[1] << 10 | n << 12
        metas = {}; self.meta, self.attr, self.num = [(0,) * 8], [0], {}
        for i, k in enumerate(self.keys):
            m = tuple(ent[t] for t in k[:8]), k[8]
            if m not in metas: metas[m] = len(self.meta); self.meta.append(m[0]); self.attr.append(k[8])
            self.num[i] = metas[m]
        print('%s: %d tiles of 1024 (%d animated), %d metatiles of 1024, %d palettes of 13, %d colours joined' % (TS, len(self.tiles), self.anim, len(self.meta), len(pals), len(joined)))
        assert len(self.tiles) <= 1024 and len(self.meta) <= 1024 and self.anim < 640

    def block(self, st, x, y): return self.num[self.at[st, y, x]] | int(self.solid[y][x] == '#') << 10 | 3 << 12


# =================================================================================================== game files
def write_tiles(l):
    snake = SNAKE; dirs = ('data/tilesets/primary/' + snake, 'data/tilesets/secondary/' + snake + '_two')
    def sheet(path, tiles):
        rows = max(1, (len(tiles) + 15) // 16); g = np.zeros((rows * 8, 128), np.uint8)
        for i, q in enumerate(tiles): g[i // 16 * 8:i // 16 * 8 + 8, i % 16 * 8:i % 16 * 8 + 8] = q
        im = Image.new('P', (128, rows * 8)); im.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); im.frombytes(g.tobytes()); im.save(path, bits=4)
    for d, a, b in ((dirs[0], 0, 640), (dirs[1], 640, 1024)):
        os.makedirs(d + '/palettes', exist_ok=True)
        sheet(d + '/tiles.png', [q[0] for q in l.tiles[a:b]])
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in l.meta[a:b] or [(0,) * 8]))
        open(d + '/metatile_attributes.bin', 'wb').write(b''.join(struct.pack('<I', v) for v in l.attr[a:b] or [0]))
        for i in range(16):
            c = [(0, 0, 0)] + [((v - 1) >> 16, (v - 1) >> 8 & 255, (v - 1) & 255) for v in (l.pals[i] if i < 13 else [])]; c += [(0, 0, 0)] * (16 - len(c))
            open('%s/palettes/%02d.pal' % (d, i), 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % v for v in c))
    os.makedirs(dirs[0] + '/anim', exist_ok=True)
    for f in range(NF): sheet(dirs[0] + '/anim/%d.png' % f, [q[f] for q in l.tiles[1:l.anim + 1]])
    K.register(TS, dirs)
    patch('src/data/tilesets/headers.h', lambda t: re.sub(r'(const struct Tileset gTileset_%s =\n\{.*?\.callback = )\w+' % TS, r'\1InitTilesetAnim_' + TS, t, count=1, flags=re.S))


def patch(path, fn):
    t = open(path, newline='').read(); n = fn(t)
    if n != t: open(path, 'w', newline='').write(n)


def write_anim(n):
    """our block in src/tileset_anims.c (between two marks) and one line in its header"""
    A, Z = '// Shining Helix: ' + MARK[0], '// ' + MARK[1]
    c = A + '\n'
    for f in range(NF): c += 'static const u16 sTilesetAnims_%s_Frame%d[] = INCGFX_U16("data/tilesets/primary/%s/anim/%d.png", ".4bpp");\n' % (TS, f, SNAKE, f)
    h = n // 2
    c += """
static const u16 *const sTilesetAnims_%(t)s[] = {
%(fr)s
};

// Light helix, sparks in the glass, tanks, lamps, screens: tiles 1-%(n)d, in two halves
static void TilesetAnim_%(t)s(u16 timer)
{
    const u16 *frame = sTilesetAnims_%(t)s[timer / 8 %% 8];

    if (timer %% 8 == 0)
        AppendTilesetAnimToBuffer(frame, (u16 *)(BG_VRAM + TILE_OFFSET_4BPP(1)), %(h)d * TILE_SIZE_4BPP);
    if (timer %% 8 == 1)
        AppendTilesetAnimToBuffer(frame + %(h)d * TILE_SIZE_4BPP / sizeof(u16), (u16 *)(BG_VRAM + TILE_OFFSET_4BPP(%(s)d)), %(r)d * TILE_SIZE_4BPP);
}

void InitTilesetAnim_%(t)s(void)
{
    sPrimaryTilesetAnimCounter = 0;
    sPrimaryTilesetAnimCounterMax = 64;
    sPrimaryTilesetAnimCallback = TilesetAnim_%(t)s;
}
""" % dict(t=TS, n=n, h=h, s=1 + h, r=n - h, fr=',\n'.join('    sTilesetAnims_%s_Frame%d' % (TS, f) for f in range(NF)))
    c += Z + '\n'
    def put(t):
        if A in t: return t[:t.index(A)] + c + t[t.index(Z) + len(Z) + 1:]
        a = t.index('void InitTilesetAnim_G4Main(void)'); b = t.index('\n}\n', a) + 3
        return t[:b] + '\n' + c + t[b:]
    patch('src/tileset_anims.c', put)
    k = 'void InitTilesetAnim_G4Main(void);\n'; line = 'void InitTilesetAnim_%s(void);\n' % TS
    patch('include/tileset_anims.h', lambda t: t if line in t else t.replace(k, k + line))


def write_map(l):
    d = 'data/layouts/' + NAME; os.makedirs(d, exist_ok=True)
    np.array([[l.block(0, x, y) for x in range(W)] for y in range(H)], '<u2').tofile(d + '/map.bin')
    np.array([0x400] * 4, '<u2').tofile(d + '/border.bin')
    j = json.load(open('data/layouts/layouts.json'))
    if not any(q.get('id') == LAYOUT for q in j['layouts']): shmap.add_layout(LAYOUT, NAME + '_Layout', W, H, NAME)
    K.add_layout(LAYOUT, W, H, NAME, 'gTileset_' + TS, 'gTileset_%sTwo' % TS)
    p = 'data/maps/%s/map.json' % NAME; m = json.load(open(p)); m['layout'] = LAYOUT
    m['object_events'] = [dict(local_id=i, type='object', graphics_id=g, x=x, y=y, elevation=3, movement_type='MOVEMENT_TYPE_' + v, movement_range_x=0, movement_range_y=0,
                          trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script='0', flag=fl) for i, g, x, y, v, fl in PEOPLE]
    shmap._dump(p, m)


def state_scripts(l):
    """call HelixOpening_Lab_EventScript_LightsN: change every block that is not the same in all three states"""
    ch = [(x, y) for y in range(H) for x in range(W) if len({l.block(s, x, y) for s in range(STATES)}) > 1]
    return ''.join('HelixOpening_Lab_EventScript_Lights%d:\n' % s + ''.join('\tsetmetatile %d, %d, 0x%03X, %d\n' % (x, y, l.block(s, x, y) & 0x3ff, l.block(s, x, y) >> 10 & 1) for x, y in ch)
                   + '\tspecial DrawWholeMapView\n\treturn\n\n' for s in range(STATES))


# who stands where (block), which way, hidden by which flag
PEOPLE = [
    ('LOCALID_OPENING_DEOXYS_CHAMBER', 'OBJ_EVENT_GFX_DEOXYS_CHAMBER', 7, 12, 'NONE', '0'),
    ('LOCALID_OPENING_SCIENTIST_1', 'OBJ_EVENT_GFX_SCIENTIST_1', 3, 14, 'FACE_UP', '0'),
    ('LOCALID_OPENING_SCIENTIST_2', 'OBJ_EVENT_GFX_SCIENTIST', 11, 14, 'FACE_UP', '0'),
    ('LOCALID_OPENING_NIDORINO', 'OBJ_EVENT_GFX_SPECIES(NIDORINO)', 7, 14, 'FACE_DOWN', '0'),
    ('LOCALID_OPENING_NIDORINO_SHINY', 'OBJ_EVENT_GFX_SPECIES_SHINY(NIDORINO)', 7, 14, 'FACE_DOWN', 'FLAG_TEMP_1'),
    ('LOCALID_OPENING_LAB_GENE', 'OBJ_EVENT_GFX_HELIX_GENE', 7, 17, 'FACE_UP', '0'),
    ('LOCALID_OPENING_LAB_CODON', 'OBJ_EVENT_GFX_HELIX_CODON', 7, 21, 'FACE_UP', 'FLAG_TEMP_2'),
    ('LOCALID_OPENING_LAB_RESEARCHER_1', 'OBJ_EVENT_GFX_SCIENTIST_2', 0, 6, 'FACE_RIGHT', '0'),
    ('LOCALID_OPENING_LAB_RESEARCHER_2', 'OBJ_EVENT_GFX_HELIX_GRUNT_M', 13, 6, 'FACE_LEFT', '0'),
]
SCRIPT = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'opening_lab_scene.inc')).read()


def build():
    l = Lab(); write_tiles(l); write_anim(l.anim); write_map(l)
    open('data/maps/%s/scripts.inc' % NAME, 'w').write(SCRIPT.replace('@LIGHTS@\n', state_scripts(l)))
    return l


if __name__ == '__main__' and sys.argv[1:2] == ['preview']:
    o = Image.new('RGB', (PW * 3 + 16, PH))
    for i in range(3): o.paste(shot(i, i * 2), (i * (PW + 8), 0))
    o.resize((o.width * 2, o.height * 2), 0).save(sys.argv[2]); sys.exit()

if __name__ == '__main__': build()
