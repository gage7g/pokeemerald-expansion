#!/usr/bin/env python3
"""The inside of the Helix Corporation tower in Lumara City: lobby/showroom, sales floor, colour lab, executive floor,
elevator and the hidden lower level where admin Codon waits.  Run from the repo root, AFTER maps_lumara.py; safe to run again.
   python3 dev_scripts/gen4/tower.py            build everything
   python3 dev_scripts/gen4/tower.py pictures DIR   also save previews
Parts: 1 own pixel art, 2 tile set builder (FireRed's Silph Co set, repainted, plus the art), 3 floor painter, 4 maps and scripts, 5 hooks."""
import json, os, re, struct, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
from PIL import Image, ImageDraw
import maptool, shmap
from shmap import s_, obj, trainer, sign, warp, npc_block, trainer_block


# ================================================================ 1. own pixel art (index pictures; 0 = see-through)
PV = [(255, 0, 255), (57, 41, 82), (82, 57, 131), (115, 82, 172), (156, 123, 205), (205, 180, 238), (156, 106, 41), (222, 172, 65),
      (255, 222, 123), (255, 246, 213), (255, 255, 255), (98, 98, 123), (148, 148, 172), (205, 205, 222), (180, 222, 246), (123, 180, 222)]
PW = [(255, 0, 255), (57, 41, 82), (65, 74, 139), (98, 106, 180), (172, 139, 205), (246, 172, 172), (255, 213, 164), (49, 41, 82),
      (82, 82, 131), (255, 238, 139), (255, 255, 255), (74, 131, 180), (238, 148, 57), (172, 82, 41), (90, 205, 189), (41, 123, 131)]
PT = [(255, 0, 255), (33, 33, 57), (16, 82, 82), (32, 139, 123), (74, 205, 164), (180, 255, 213), (65, 41, 115), (115, 74, 180),
      (172, 123, 238), (230, 205, 255), (74, 82, 106), (115, 123, 148), (172, 180, 197), (230, 238, 246), (222, 74, 74), (246, 189, 65)]
PC = [(255, 0, 255), (33, 33, 57), (106, 238, 131), (49, 49, 74), (82, 82, 115), (131, 139, 164), (197, 205, 222), (255, 255, 255),
      (246, 205, 49), (172, 123, 32), (246, 123, 49), (156, 41, 49), (106, 222, 246), (41, 115, 180), (24, 57, 106), (0, 0, 0)]


class Art:
    """w, h in tiles (16 px). back = drawn under people, front = drawn over people."""
    ALL = {}
    def __init__(self, name, w, h, pal, solid=None, front=False, over=()):
        self.name, self.w, self.h, self.pal = name, w, h, pal
        self.back = Image.new('L', (w * 16, h * 16)); self.d = ImageDraw.Draw(self.back)
        self.front = Image.new('L', (w * 16, h * 16)); self.f = ImageDraw.Draw(self.front)
        self.solid = solid or ['#' * w] * h            # '#' blocked, '.' walkable
        self.over = over                               # tile rows drawn over people
        self.behave = {}
        Art.ALL[name] = self

    def r(self, x0, y0, x1, y1, c, f=False): (self.f if f else self.d).rectangle((x0, y0, x1, y1), fill=c)
    def l(self, x0, y0, x1, y1, c, f=False): (self.f if f else self.d).line((x0, y0, x1, y1), fill=c)
    def p(self, x, y, c, f=False): (self.front if f else self.back).putpixel((x, y), c)
    def e(self, x0, y0, x1, y1, c, o=None, f=False): (self.f if f else self.d).ellipse((x0, y0, x1, y1), fill=c, outline=o)
    def text(self, x, y, rows, col):
        for j, r_ in enumerate(rows):
            for i, ch in enumerate(r_):
                if ch in col: self.p(x + i, y + j, col[ch])
    def flip(self): self.back = self.back.transpose(Image.FLIP_LEFT_RIGHT); return self


def helix(a, cx, y0, y1, amp, cols, turn=16, thick=2, phase=0.0, rung=None, f=False):
    """an upright double helix; cols = (front strand, front light, back strand)"""
    import math
    for y in range(y0, y1 + 1):
        t = 2 * math.pi * (y - y0) / turn + phase
        s = math.sin(t); c = math.cos(t)
        xa, xb = cx + amp * s, cx - amp * s
        if rung is not None and (y - y0) % 4 == 1 and abs(s) > .45:
            a.l(round(min(xa, xb)) + 1, y, round(max(xa, xb)) - 1 + thick - 1, y, rung, f)
        for x, z in sorted(((xa, c), (xb, -c)), key=lambda q: q[1]):
            col = cols[0] if z > 0 else cols[2]
            for k in range(thick):
                a.p(min(max(round(x) + k, 0), a.back.width - 1), y, col, f)
            if z > 0 and thick > 1: a.p(min(max(round(x), 0), a.back.width - 1), y, cols[1], f)


LET = {'H': ('#...#', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'), 'E': ('#####', '#....', '#....', '####.', '#....', '#....', '#####'),
       'L': ('#....', '#....', '#....', '#....', '#....', '#....', '#####'), 'I': ('#####', '..#..', '..#..', '..#..', '..#..', '..#..', '#####'),
       'X': ('#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#')}


def make_art():
    # ---------------------------------------------------------------- showroom
    a = Art('case', 3, 3, PV)                                   # glass case with a Pokemon inside
    a.r(0, 0, 47, 47, 2)
    a.r(1, 1, 46, 5, 13); a.l(1, 1, 46, 1, 10); a.l(1, 5, 46, 5, 12)                       # glass roof
    a.r(1, 6, 46, 27, 14)                                                                 # back glass
    a.r(3, 6, 44, 8, 15); a.l(3, 9, 44, 9, 15)
    for x in (8, 9, 10, 30, 31, 32, 33): a.l(x, 10, max(x - 7, 2), 24, 13 if x % 3 else 10)
    a.r(1, 24, 46, 31, 3); a.e(6, 22, 41, 32, 4); a.e(9, 23, 38, 30, 5)                        # velvet
    a.l(1, 24, 5, 24, 4); a.l(42, 24, 46, 24, 4)
    a.r(0, 32, 47, 47, 1)
    a.r(1, 33, 46, 34, 7); a.l(1, 33, 46, 33, 8)                                              # gold rim
    a.r(1, 35, 46, 43, 3); a.r(1, 35, 46, 36, 2); a.r(1, 42, 46, 43, 2)
    a.l(1, 35, 1, 43, 4); a.r(1, 44, 46, 45, 6); a.l(1, 44, 46, 44, 7)
    a.r(16, 36, 31, 42, 6); a.r(17, 37, 30, 41, 9); a.l(19, 38, 28, 38, 11); a.l(20, 40, 27, 40, 12)     # name plate
    for x in (0, 47): a.l(x, 0, x, 47, 1)
    a.l(0, 0, 47, 0, 1); a.p(0, 0, 0); a.p(47, 0, 0); a.p(0, 47, 0); a.p(47, 47, 0)
    for x in (1, 46): a.l(x, 6, x, 31, 13)
    for x, y, n in ((6, 10, 9), (9, 8, 5), (39, 12, 12), (41, 14, 8)):                         # shine over the Pokemon
        for k in range(n):
            if x - k // 2 > 1: a.p(x - k // 2, y + k, 10, True)
    a.l(2, 31, 45, 31, 13, True); a.l(2, 6, 45, 6, 10, True)

    a = Art('ballstand', 1, 2, PV, solid=['.', '#'], over=(0,))   # pedestal with one shiny ball
    a.r(2, 18, 13, 30, 1); a.r(3, 19, 12, 29, 3); a.r(2, 16, 13, 19, 1); a.r(3, 17, 12, 18, 7); a.l(3, 17, 12, 17, 8)
    a.l(3, 20, 3, 29, 4); a.r(3, 28, 12, 29, 6); a.l(6, 22, 9, 22, 7); a.l(6, 24, 9, 24, 7)
    a.e(3, 13, 12, 17, 5); a.l(3, 15, 12, 15, 4); a.l(3, 17, 12, 17, 7)
    a.e(3, 3, 12, 14, 1); a.e(4, 4, 11, 13, 7); a.d.pieslice((4, 4, 11, 13), 0, 180, fill=10); a.l(3, 8, 12, 8, 1); a.l(3, 9, 12, 9, 1); a.r(6, 7, 9, 10, 1); a.r(7, 8, 8, 9, 10)
    a.p(6, 5, 8); a.p(5, 6, 8); a.p(6, 6, 9); a.p(9, 12, 13); a.p(10, 11, 13)
    a.p(1, 3, 9); a.p(13, 2, 9); a.p(14, 11, 9)

    a = Art('emblem', 5, 4, PV, solid=['.....'] * 4)            # helix seal in the floor
    a.e(1, 0, 78, 63, 1); a.e(2, 1, 77, 62, 7); a.e(4, 3, 75, 60, 6); a.e(5, 4, 74, 59, 2); a.e(8, 7, 71, 56, 3); a.e(10, 9, 69, 54, 2)
    for k in range(24):
        import math
        t = 2 * math.pi * k / 24; x, y = 39.5 + 33 * math.cos(t), 31.5 + 26 * math.sin(t); a.p(round(x), round(y), 8)
    helix(a, 38, 12, 51, 11, (7, 8, 4), turn=26, thick=4, rung=5)
    a.l(22, 31, 22, 31, 8)

    a = Art('statue', 3, 4, PV, solid=['...', '###', '###', '###'], over=(0,))         # golden double helix on a plinth
    a.e(4, 50, 43, 62, 1); a.e(5, 50, 42, 60, 12); a.e(8, 49, 39, 57, 13)
    a.r(12, 40, 35, 54, 1); a.r(13, 41, 34, 53, 12); a.r(13, 41, 16, 53, 13); a.r(31, 41, 34, 53, 11); a.r(10, 38, 37, 41, 1); a.r(11, 39, 36, 40, 13)
    a.r(19, 44, 28, 50, 6); a.r(20, 45, 27, 49, 8); a.l(22, 47, 25, 47, 6)
    for dx, c in ((-1, 1), (1, 1)):
        helix(a, 22 + dx, 3, 37, 10, (1, 1, 1), turn=23, thick=5)
    helix(a, 22, 3, 37, 10, (7, 8, 6), turn=23, thick=4, rung=8)
    a.e(18, 0, 28, 5, 0)

    a = Art('sign', 5, 2, PV)                                   # HELIX in gold letters behind the reception
    a.r(0, 3, 79, 26, 1); a.r(1, 4, 78, 25, 2); a.r(2, 5, 77, 24, 3); a.r(3, 6, 76, 23, 2)
    a.l(1, 4, 78, 4, 4); a.l(1, 25, 78, 25, 1)
    for i, ch in enumerate('HELIX'):
        for y, row in enumerate(LET[ch]):
            for x, c in enumerate(row):
                if c == '#':
                    X, Y = 11 + i * 12, 8 + y * 2
                    a.r(X + x * 2, Y, X + x * 2 + 1, Y + 1, 8 if y < 2 else 7 if y < 5 else 6)
    for x in (5, 73): helix(a, x, 8, 21, 2, (7, 8, 5), turn=14, thick=1)

    a = Art('banner', 1, 2, PV)
    a.r(2, 3, 13, 25, 1); a.r(3, 4, 12, 24, 3); a.l(3, 4, 3, 24, 4); a.r(1, 2, 14, 3, 6); a.l(1, 2, 14, 2, 8)
    for x in range(2, 14):
        n = abs(x - 7.5); a.l(x, 26, x, 26 + int(3 - n / 2), 1 if x in (2, 13) else 2)
    a.r(3, 23, 12, 24, 7); helix(a, 7, 7, 20, 3, (7, 8, 5), turn=14, thick=2)

    def shutter(name, lamp):                                    # security shutter filling a 2 wide doorway
        a = Art(name, 2, 2, PV)
        a.r(0, 0, 31, 31, 1); a.r(0, 0, 31, 4, 11); a.l(0, 1, 31, 1, 13)
        for y in range(5, 30, 4): a.r(2, y, 29, y + 3, 12); a.l(2, y, 29, y, 13); a.l(2, y + 3, 29, y + 3, 11)
        for x in (0, 31): a.l(x, 0, x, 31, 1)
        for x in (1, 30): a.l(x, 5, x, 31, 11)
        a.r(11, 12, 20, 21, 1); a.r(12, 13, 19, 20, lamp[0]); a.r(13, 14, 18, 19, lamp[1]); a.p(14, 15, 10); a.p(15, 15, 10); a.p(14, 16, 10)
        a.r(0, 30, 31, 31, 1)
    shutter('shut_v', (3, 4)); shutter('shut_g', (6, 7))

    def switch(name, dark, main, light, on):                    # wall switch, lamp lit or not
        a = Art(name, 1, 2, PV)
        a.r(3, 9, 12, 25, 1); a.r(4, 10, 11, 24, 12); a.l(4, 10, 11, 10, 13); a.l(4, 10, 4, 24, 13)
        a.r(5, 11, 10, 15, 1); a.r(6, 12, 9, 14, light if on else dark)
        if on: a.p(6, 12, 10); a.p(7, 12, 10)
        a.r(5, 17, 10, 23, dark); a.r(6, 18 + (0 if on else 2), 9, 20 + (0 if on else 2), main); a.l(6, 18 + (0 if on else 2), 9, 18 + (0 if on else 2), light)
    for c, t in (('v', (2, 3, 5)), ('g', (6, 7, 8))):
        switch('sw_%s_off' % c, *t, False); switch('sw_%s_on' % c, *t, True)

    def pad(name, pal, o, dark, main, light):                   # warp pad
        a = Art(name, 1, 1, pal, solid=['.'])
        a.e(0, 1, 15, 15, o); a.e(1, 1, 14, 13, dark); a.e(2, 2, 13, 12, main); a.e(4, 4, 11, 10, dark); a.e(5, 5, 10, 9, light); a.r(7, 6, 8, 8, 10)
        a.p(3, 4, light); a.p(4, 3, light); a.p(12, 10, light); a.p(11, 11, light)
        a.behave[(0, 0)] = 0x67
    pad('pad_v', PV, 1, 2, 4, 5); pad('pad_g', PV, 1, 6, 7, 8); pad('pad_t', PW, 1, 15, 14, 10); pad('pad_o', PW, 1, 13, 12, 9); pad('pad_r', PC, 1, 11, 10, 6)

    a = Art('mat', 3, 1, PV, solid=['...'])                     # way out
    a.r(8, 1, 39, 15, 1); a.r(9, 2, 38, 14, 7); a.r(11, 4, 36, 12, 1); a.r(12, 5, 35, 11, 3)
    for x in (18, 23, 28): a.text(x - 2, 6, ('#####', '.###.', '..#..'), {'#': 8})
    a.behave[(1, 0)] = 0x65
    a = Art('mat2', 2, 1, PV, solid=['..'])
    a.r(1, 1, 30, 15, 1); a.r(2, 2, 29, 14, 7); a.r(4, 4, 27, 12, 1); a.r(5, 5, 26, 11, 3)
    for x in (10, 21): a.text(x - 2, 6, ('#####', '.###.', '..#..'), {'#': 8})
    a.behave[(0, 0)] = a.behave[(1, 0)] = 0x65

    a = Art('carpet', 3, 3, PV, solid=['...'] * 3)              # nine pieces, middle ones repeat
    a.r(0, 0, 47, 47, 3)
    for y in range(48):
        for x in range(48):
            m = min(x, y, 47 - x, 47 - y)
            if m < 5: a.p(x, y, (1, 7, 8, 6, 2)[m])
            elif (x + y) % 8 == 0 and (x - y) % 8 == 0: a.p(x, y, 4)
            elif (x + y) % 8 == 1 and (x - y) % 8 in (7, 1): a.p(x, y, 4)

    a = Art('desk', 7, 2, PV, solid=['#.....#', '#######'])      # reception desk; staff stand inside the U
    for x in (0, 97): a.r(x, 2, x + 14, 31, 1); a.r(x + 1, 3, x + 13, 22, 9); a.l(x + 1, 3, x + 13, 3, 10); a.l(x + 13, 4, x + 13, 22, 13)
    a.r(0, 16, 111, 31, 1); a.r(1, 16, 110, 21, 9); a.r(15, 16, 96, 16, 1); a.r(15, 17, 96, 17, 10); a.l(1, 21, 110, 21, 13)
    a.r(1, 22, 110, 23, 7); a.l(1, 22, 110, 22, 8); a.r(1, 24, 110, 29, 3); a.r(1, 28, 110, 29, 2); a.l(1, 30, 110, 30, 6)
    for x in range(8, 110, 16): a.r(x - 1, 25, x, 27, 7); a.l(x + 7, 24, x + 7, 29, 2)
    for x in (24, 74): a.r(x, 11, x + 13, 20, 1); a.r(x + 1, 12, x + 12, 18, 11); a.r(x + 2, 13, x + 11, 17, 15); a.l(x + 2, 13, x + 6, 13, 14); a.r(x + 4, 19, x + 9, 19, 12)
    a.r(52, 17, 59, 20, 13); a.l(53, 18, 58, 18, 12)
    a.front.paste(a.back.crop((16, 8, 96, 16)), (16, 8)); a.back.paste(0, (15, 0, 97, 16))
    for i in range(1, 6): a.behave[(i, 1)] = 0x80

    a = Art('bigdesk', 5, 3, PW)                                # the vice president's desk
    for o in (0, 1): a.r(1 + o, 10 + o, 78 - o, 42 - o, (1, 13)[o])
    a.r(2, 11, 77, 27, 12); a.l(2, 11, 77, 11, 9); a.r(4, 13, 75, 25, 13); a.r(5, 14, 74, 24, 12); a.l(1, 28, 78, 28, 1)
    a.r(2, 29, 77, 41, 13); a.l(2, 29, 77, 29, 12)
    for x in (4, 58): a.r(x, 31, x + 17, 39, 1); a.r(x + 1, 32, x + 16, 38, 12); a.r(x + 7, 34, x + 10, 35, 9)
    a.r(26, 31, 53, 41, 1); a.r(27, 32, 52, 41, 7)
    a.r(30, 5, 49, 19, 1); a.r(31, 6, 48, 17, 8); a.r(32, 7, 47, 16, 7); a.r(36, 20, 43, 21, 1); a.r(33, 21, 46, 24, 10); a.l(34, 23, 45, 23, 4)      # computer seen from the front: its back
    a.r(38, 10, 41, 13, 9)
    a.r(8, 15, 20, 23, 10); a.l(10, 17, 17, 17, 8); a.l(10, 19, 18, 19, 8); a.l(10, 21, 15, 21, 8); a.r(15, 13, 25, 20, 10); a.l(16, 13, 25, 13, 4); a.l(17, 16, 23, 16, 14); a.l(17, 18, 22, 18, 14)
    a.e(58, 14, 68, 22, 1); a.e(59, 14, 67, 20, 14); a.e(60, 15, 63, 17, 10); a.r(71, 9, 73, 22, 1); a.l(72, 10, 72, 21, 9)

    a = Art('counter', 3, 1, PV)                                # shop counter
    a.r(0, 1, 47, 15, 1); a.r(1, 2, 46, 6, 9); a.l(1, 2, 46, 2, 10); a.r(1, 7, 46, 8, 7); a.l(1, 7, 46, 7, 8); a.r(1, 9, 46, 14, 3); a.r(1, 13, 46, 14, 2)
    for x in range(8, 47, 10): a.r(x - 1, 10, x, 12, 7)
    a.r(30, 1, 41, 5, 1); a.r(31, 2, 40, 4, 12); a.l(32, 3, 36, 3, 14)
    for i in range(3): a.behave[(i, 0)] = 0x80

    a = Art('shelf', 2, 2, PV)                                  # shop shelf with sample balls
    a.r(0, 0, 31, 29, 1); a.r(1, 1, 30, 28, 13); a.r(1, 1, 30, 2, 10); a.r(2, 3, 29, 26, 2)
    for y in (10, 18, 26): a.r(1, y, 30, y + 1, 13); a.l(1, y + 2, 30, y + 2, 11)
    for j, y in enumerate((4, 12, 20)):
        for i in range(4):
            x = 4 + i * 7; c = ((7, 8), (4, 5), (15, 14))[(i + j) % 3]
            a.e(x, y, x + 5, y + 5, 1); a.r(x + 1, y + 1, x + 4, y + 2, c[0]); a.p(x + 1, y + 1, c[1]); a.p(x + 2, y + 1, c[1]); a.r(x + 1, y + 3, x + 4, y + 4, 10)
    a.r(0, 28, 31, 29, 1)

    # ---------------------------------------------------------------- windows and screens
    a = Art('window', 4, 2, PW)                                 # evening view over Lumara and the sea
    a.r(0, 1, 63, 28, 1); a.r(1, 2, 62, 27, 10)
    for x0 in (2, 33):
        for y, c in zip(range(3, 26), [2] * 4 + [3] * 4 + [4] * 4 + [5] * 3 + [6] * 2 + [11] * 6): a.l(x0, y, x0 + 28, y, c)
    a.e(43, 13, 53, 23, 9); a.e(45, 15, 51, 21, 10)
    for x0 in (2, 33): a.r(x0, 20, x0 + 28, 25, 11)
    for x in (42, 45, 49, 52, 47): a.l(x, 21 + x % 3, x + 2, 21 + x % 3, 9)
    for x, h, w in ((2, 9, 4), (6, 13, 5), (11, 7, 4), (15, 16, 5), (20, 10, 4), (24, 6, 7), (33, 8, 4), (37, 5, 5), (56, 7, 5), (52, 4, 4)):
        a.r(x, 26 - h, x + w - 1, 25, 7); a.l(x, 26 - h, x + w - 2, 26 - h, 8)
        for yy in range(28 - h, 25, 2):
            for xx in range(x + 1, x + w - 1, 2):
                if (xx * 7 + yy * 5) % 3: a.p(xx, yy, 9)
    for x, y in ((8, 5), (17, 4), (27, 6), (38, 4), (49, 5), (58, 7)): a.p(x, y, 10)
    a.r(31, 2, 32, 27, 10); a.l(30, 2, 30, 27, 1); a.l(33, 2, 33, 27, 1); a.r(1, 26, 62, 27, 10); a.l(0, 28, 63, 28, 1)

    a = Art('chart', 2, 2, PW)                                  # wall screen: sales going up
    a.r(0, 3, 31, 26, 1); a.r(1, 4, 30, 25, 8); a.r(2, 5, 29, 24, 7)
    for i, h in enumerate((3, 5, 4, 8, 11, 15)): a.r(4 + i * 4, 23 - h, 6 + i * 4, 23, 15); a.l(4 + i * 4, 23 - h, 6 + i * 4, 23 - h, 14)
    for (x0, y0, x1, y1) in ((4, 18, 10, 16), (10, 16, 15, 17), (15, 17, 21, 10), (21, 10, 27, 7)): a.l(x0, y0 - 2, x1, y1 - 2, 12)
    a.p(28, 5, 9); a.p(27, 6, 9)

    # ---------------------------------------------------------------- hidden lab
    def tank(name, dark, mid, main, light, shape):              # glass tube, 2 x 3; the top hides who walks behind it
        a = Art(name, 2, 3, PT, solid=['..', '##', '##'], over=(0,))
        a.r(4, 6, 27, 41, 1); a.r(5, 9, 26, 38, main)
        a.r(5, 9, 7, 38, mid); a.r(23, 9, 26, 38, mid); a.l(5, 9, 5, 38, dark); a.r(25, 9, 26, 38, dark); a.r(5, 9, 26, 11, mid)
        if shape == 'beast': a.text(9, 20, ('..#....#......', '..##..##......', '..######......', '.########.....', '.##.##.#######', '.#############', '..############',
                                            '...##########.', '...##.##.##.#.', '...##.##.##.##', '...#...#..#..#'), {'#': dark})
        if shape == 'bird': a.text(9, 17, ('.....##......', '....####.....', '..######.....', '....####.....', '.#..#####..#.', '.##.#####.##.', '.###########.', '..#########..',
                                           '...#######...', '....#####....', '.....###.....', '.....#.#.....', '....##.##....'), {'#': dark})
        if shape == 'blob': a.e(10, 22, 20, 33, dark); a.e(12, 17, 18, 24, dark); a.p(14, 20, light); a.p(17, 20, light)
        for x, y in ((9, 14), (20, 16), (12, 35), (21, 29), (8, 27), (18, 12), (22, 22)): a.p(x, y, light)
        for x, y in ((11, 13), (21, 33)): a.e(x - 1, y - 1, x + 1, y + 1, None, light)
        a.l(8, 12, 8, 33, light); a.l(9, 13, 9, 19, light)
        a.r(3, 2, 28, 9, 1); a.r(4, 3, 27, 8, 11); a.r(4, 3, 27, 4, 12); a.l(5, 3, 26, 3, 13); a.r(12, 0, 19, 3, 1); a.r(13, 1, 18, 3, 10); a.r(5, 6, 8, 7, 14); a.r(22, 6, 25, 7, 15)
        a.r(2, 38, 29, 46, 1); a.r(3, 39, 28, 45, 11); a.r(3, 39, 28, 40, 12); a.l(4, 39, 27, 39, 13); a.r(6, 42, 13, 44, 1); a.l(7, 43, 12, 43, light); a.p(17, 43, 14); a.p(20, 43, 15); a.p(23, 43, light)
        a.l(3, 45, 28, 45, 10)
    G, V = (2, 3, 4, 5), (6, 7, 8, 9)
    tank('tank_g', *G, 'beast'); tank('tank_g2', *G, 'blob'); tank('tank_v', *V, 'bird'); tank('tank_v0', *V, None)

    a = Art('core', 4, 5, PT, solid=['....', '####', '####', '####', '####'], over=(0,))      # big tube with a glowing helix
    a.r(8, 10, 55, 66, 1); a.r(10, 12, 53, 64, 6); a.r(12, 12, 51, 64, 7); a.r(17, 12, 46, 64, 8); a.r(23, 12, 40, 64, 7)
    helix(a, 30, 15, 62, 11, (9, 13, 6), turn=32, thick=4, rung=9)
    for x, y in ((14, 20), (48, 30), (16, 44), (45, 52), (19, 56), (44, 18), (13, 34), (50, 44)): a.p(x, y, 9)
    a.l(13, 14, 13, 50, 9); a.l(14, 16, 14, 30, 9); a.l(50, 20, 50, 58, 8)
    a.r(6, 3, 57, 13, 1); a.r(7, 4, 56, 12, 11); a.r(7, 4, 56, 6, 12); a.l(8, 4, 55, 4, 13); a.r(20, 0, 43, 4, 1); a.r(21, 1, 42, 3, 10); a.l(21, 1, 42, 1, 11)
    for x in range(11, 54, 6): a.r(x, 9, x + 2, 10, 9)
    a.r(3, 63, 60, 78, 1); a.r(4, 64, 59, 77, 11); a.r(4, 64, 59, 66, 12); a.l(5, 64, 58, 64, 13); a.r(4, 75, 59, 77, 10)
    a.r(20, 68, 43, 74, 1); a.r(21, 69, 42, 73, 2)
    for x in range(22, 42): a.p(x, 71 + (1 if x % 7 < 2 else -1 if x % 7 in (3, 4) else 0), 5)
    for x, c in ((8, 14), (12, 15), (47, 5), (51, 14), (55, 15)): a.r(x, 70, x + 1, 71, c)

    a = Art('cage', 3, 3, PC)                                   # barred cage with a Pokemon inside
    a.r(0, 0, 47, 47, 1); a.r(1, 1, 46, 7, 4); a.r(1, 1, 46, 2, 5); a.l(1, 1, 46, 1, 6)
    a.r(1, 8, 46, 24, 2); a.r(1, 8, 46, 11, 3) ; a.r(1, 25, 46, 37, 3); a.r(1, 25, 46, 26, 4)
    for x in range(5, 46, 6): a.l(x, 8, x, 24, 3)
    for x in range(4, 45, 8): a.l(x, 30 + x % 3, x + 3, 30 + x % 3, 4)
    a.r(0, 38, 47, 47, 1); a.r(1, 39, 46, 45, 4); a.l(1, 39, 46, 39, 6); a.l(1, 45, 46, 45, 3)
    for x in range(2, 46, 8):
        for k in range(4): a.l(x + k + 1, 41, x + k - 1 if x + k > 1 else 1, 44, 8)
    for x in (0, 47): a.p(x, 0, 0); a.p(x, 47, 0)
    for x in range(3, 46, 6): a.l(x, 8, x, 37, 6, True); a.l(x + 1, 8, x + 1, 37, 4, True)
    a.r(1, 8, 46, 9, 5, True); a.l(1, 10, 46, 10, 1, True); a.r(1, 36, 46, 37, 5, True); a.r(21, 20, 28, 27, 1, True); a.r(22, 21, 27, 26, 9, True); a.r(22, 21, 27, 22, 8, True); a.r(24, 23, 25, 25, 1, True)

    b = Art('cage_o', 3, 3, PC); b.d.rectangle((0, 0, 47, 47), fill=0); b.back.paste(a.back); b.over = ()       # the same with its door slid open
    for x in (3, 9, 12, 33, 36, 39, 45): b.l(x, 8, x, 37, 6, True); b.l(x + 1, 8, x + 1, 37, 4, True)
    b.r(1, 8, 46, 9, 5, True); b.l(1, 10, 46, 10, 1, True); b.r(1, 36, 14, 37, 5, True); b.r(33, 36, 46, 37, 5, True)

    a = Art('server', 1, 2, PC)
    a.r(0, 0, 15, 31, 1); a.r(1, 1, 14, 29, 3); a.r(1, 1, 14, 3, 5); a.l(1, 1, 14, 1, 6)
    for k, y in enumerate(range(5, 28, 4)):
        a.r(2, y, 13, y + 2, 2); a.l(2, y + 3, 13, y + 3, 4)
        for i in range(3): a.p(3 + i * 2, y + 1, (15, 12, 10, 15, 8, 12, 15)[(k * 2 + i * 3) % 7])
        a.l(9, y + 1, 12, y + 1, 4)

    a = Art('screen', 4, 2, PC)                                 # wall of data: a strand, a pulse, a warning
    a.r(0, 1, 63, 29, 1); a.r(1, 2, 62, 28, 4); a.l(1, 2, 62, 2, 5); a.r(3, 4, 19, 26, 14); a.r(21, 4, 43, 26, 2); a.r(45, 4, 60, 14, 14); a.r(45, 16, 60, 26, 11)
    helix(a, 10, 5, 25, 5, (12, 7, 13), turn=15, thick=2, rung=13)
    for x in range(22, 43):
        y = 20 - (int((x - 22) ** 1.55 / 9)); a.p(x, y, 10); a.p(x, y + 1, 11)
        if x % 4 == 0: a.l(x, 25, x, 25, 5)
    a.l(22, 25, 42, 25, 4)
    for y in range(6, 13, 2): a.l(47, y, 50 + (y * 5) % 9, y, 12)
    a.text(50, 17, ('..##..', '..##..', '.####.', '.####.', '######', '######', '######'), {'#': 8}); a.l(52, 19, 52, 21, 1); a.l(53, 19, 53, 21, 1)

    a = Art('shard', 2, 3, PC, solid=['..', '##', '##'], over=(0,))   # piece of the meteorite, floating in a frame
    a.r(3, 36, 28, 46, 1); a.r(4, 37, 27, 45, 4); a.r(4, 37, 27, 38, 6); a.r(8, 41, 23, 43, 1); a.l(9, 42, 22, 42, 12)
    for x in (4, 26): a.r(x - 1, 6, x + 2, 38, 1); a.r(x, 7, x + 1, 38, 5); a.l(x, 7, x, 38, 6)
    a.r(3, 3, 28, 8, 1); a.r(4, 4, 27, 7, 4); a.l(4, 4, 27, 4, 6)
    a.r(7, 9, 24, 35, 14); a.e(8, 11, 23, 34, 13)
    a.d.polygon([(15, 12), (21, 18), (19, 27), (14, 32), (10, 25), (11, 17)], fill=2, outline=1)
    a.d.polygon([(15, 13), (17, 19), (14, 22), (12, 18)], fill=3); a.l(16, 14, 19, 19, 4)
    a.l(13, 24, 18, 20, 10); a.l(14, 28, 17, 23, 10); a.l(13, 24, 14, 28, 11); a.p(18, 21, 8); a.p(15, 25, 8)
    for x, y in ((9, 14), (22, 30), (21, 13), (9, 30)): a.p(x, y, 12)

    a = Art('hazard', 1, 1, PC, solid=['.'])                    # striped floor edge
    a.r(0, 0, 15, 15, 5); a.r(0, 0, 15, 1, 6); a.r(0, 5, 15, 12, 1)
    for x in range(-8, 16, 8):
        for y in range(6, 12):
            for k in range(4):
                if 0 <= x + k + (12 - y) < 16: a.p(x + k + (12 - y), y, 8)
    a.r(0, 14, 15, 15, 4)
    a = Art('grate', 1, 1, PC, solid=['.'])
    a.r(0, 0, 15, 15, 4); a.r(1, 1, 14, 14, 2)
    for y in range(2, 15, 3): a.l(1, y, 14, y, 5); a.l(1, y + 1, 14, y + 1, 3)
    a.l(7, 1, 7, 14, 4); a.l(8, 1, 8, 14, 3)
    for x in (0, 15):
        for y in (0, 15): a.p(x, y, 6)

    a = Art('heal', 2, 2, PT)                                   # recovery machine
    a.r(1, 2, 30, 30, 1); a.r(2, 3, 29, 29, 12); a.l(2, 3, 29, 3, 13); a.r(2, 14, 29, 29, 11); a.r(3, 4, 28, 12, 2)
    for i in range(3):
        for j in range(2): a.e(6 + i * 7, 5 + j * 4, 9 + i * 7, 7 + j * 4, 4); a.p(7 + i * 7, 5 + j * 4, 5)
    a.e(10, 16, 21, 27, 1); a.e(11, 17, 20, 26, 13); a.d.pieslice((11, 17, 20, 26), 180, 360, fill=14); a.r(11, 21, 20, 22, 1); a.r(14, 20, 17, 23, 1); a.r(15, 21, 16, 22, 13); a.r(4, 18, 8, 20, 1); a.l(5, 19, 7, 19, 5); a.p(23, 19, 15); a.p(26, 19, 14); a.l(2, 29, 29, 29, 10)
    a = Art('barrier', 2, 2, PC)                                # laser gate in the lab
    for x in (0, 28): a.r(x, 2, x + 3, 31, 1); a.r(x + 1, 3, x + 2, 30, 5); a.l(x + 1, 3, x + 1, 30, 6)
    a.r(0, 0, 31, 3, 1); a.r(1, 1, 30, 2, 5)
    a.r(4, 4, 27, 31, 11)
    for y in range(6, 31, 5): a.r(4, y, 27, y + 2, 10); a.l(4, y + 1, 27, y + 1, 7)



# ================================================================ 2. tile set builder
SRC = {'gTileset_BuildingFrlg': 'data/tilesets/primary/building_frlg', 'gTileset_SilphCo': None}
TOP_NORMAL, TOP_COVERED = 0, 0x20000000


def source(name):
    """tiles as arrays, metatiles, attributes, palettes (maptool cannot find the tiles Silph Co shares with the Condominiums)"""
    maptool.TILESET_DIRS or maptool._scan_tilesets()
    t, mt, pd = maptool.TILESET_DIRS[name]
    d = os.path.dirname(mt)
    im = np.array(Image.open(t if t.endswith('.png') else d + '/tiles.png'))
    T = [im[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8] for k in range(im.size // 64)]
    raw = open(d + '/metatiles.bin', 'rb').read(); at = open(d + '/metatile_attributes.bin', 'rb').read()
    return (T, [struct.unpack_from('<8H', raw, i * 16) for i in range(len(raw) // 16)], struct.unpack('<%dI' % (len(at) // 4), at),
            [maptool.read_pal('%s/palettes/%02d.pal' % (pd or d, i)) for i in range(16)])


P_T, P_M, P_A, P_PAL = source('gTileset_BuildingFrlg')
S_T, S_M, S_A, S_PAL = source('gTileset_SilphCo')
SLOT = {id(PV): 4, id(PC): 5, id(PW): 6}                        # these three sit in the primary set's free palettes; PT is 7 upstairs, 8 in the lab


def unflip(t, e): return t[::-1 if e & 0x800 else 1, ::-1 if e & 0x400 else 1]


class Sheet:
    """one secondary tile set. style S = the light Silph half, H = the hideout half. Metatiles keep their FireRed numbers; own art gets the free ones."""
    def __init__(self, folder, sym, style, pt, fixed=()):
        self.folder, self.sym, self.style, self.pt = folder, sym, style, pt
        self.fp, (self.dk, self.md, self.lt), self.xt = (8, (7, 8, 9), 13) if style == 'S' else (12, (5, 6, 7), 13)
        self.tiles, self.look = [np.zeros((8, 8), int)], {}
        self.look[self.tiles[0].tobytes()] = 0
        self.need = {}                                          # descriptor -> metatile number
        self.meta, self.attr = {}, {}
        self.fixed = {k: S_T[k].astype(int) for k in fixed}     # tiles the fountain animation overwrites
        lit = S_M[(0x334 if style == 'S' else 0x281) - 640]
        self.lit = [unflip(S_T[(e & 0x3ff) - 640], e) for e in lit[:4]]

    def floor_px(self, x, y, shade):                            # our own floor: polished slabs / riveted steel
        dk, md, lt, xt = self.dk, self.md, self.lt, self.xt
        if self.style == 'S':
            if x == 15 or y == 15: return dk if shade else md
            if (x == 0 or y == 0) and not shade: return xt
            if (x + y) in (9, 10) and 2 < x < 8 or (x + y == 21 and 9 < x < 13): return (md if shade else xt)
            return md if shade else lt
        if x == 15 or y == 15: return xt if shade else dk
        if x == 0 or y == 0: return md if shade else lt
        if (x, y) in ((2, 2), (12, 2), (2, 12), (12, 12)): return md if shade else lt
        if (x, y) in ((3, 3), (13, 3), (3, 13), (13, 13)): return xt if shade else dk
        return dk if shade else md

    def tile(self, px, slot=None):
        px = np.asarray(px).astype(int)
        for fx, fy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            k = px[::-1 if fy else 1, ::-1 if fx else 1].tobytes()
            if k in self.look: return 640 + self.look[k] | fx << 10 | fy << 11
        n = len(self.tiles)
        while n in self.fixed:
            self.tiles.append(self.fixed[n]); self.look.setdefault(self.fixed[n].tobytes(), n); n += 1
        self.tiles.append(px); self.look[px.tobytes()] = n
        return 640 + n

    def entry(self, e, q):
        """copy one source tile entry; floor tiles get repainted"""
        t, pal, fl = e & 0x3ff, e >> 12, e & 0xc00
        if pal == self.pt and t:                                # a few tiles of the lift door: nearest colours of our violet palette
            px = unflip((P_T if t < 640 else S_T)[t % 640 if t >= 640 else t], e).astype(int)
            near = [0] + [min(range(1, 16), key=lambda k: sum((a - b) ** 2 for a, b in zip(PV[k], c))) for c in S_PAL[pal][1:]]
            return 4 << 12 | self.tile(np.array(near)[px])
        assert pal not in (4, 5, 6) or t in (0, 0x10), 'palette %d is ours' % pal
        if t < 640: return pal << 12 | fl | t if t else 0
        px = unflip(S_T[t - 640], e).astype(int)
        rank = {2: 0, self.dk: 1, self.md: 2, self.lt: 3} if self.style == 'H' else {self.dk: 1, self.md: 2, self.lt: 3}
        if pal == self.fp and q < 4 and set(np.unique(px)) <= set(rank):
            v = np.vectorize(rank.get); sh = v(px) < v(self.lit[q])
            px = np.array([[self.floor_px(q % 2 * 8 + x, q // 2 * 8 + y, sh[y][x]) for x in range(8)] for y in range(8)])
        return pal << 12 | self.tile(px)

    def solidtop(self, es):                                     # the upper layer hides the lower one completely
        return all((e & 0x3ff) and (np.asarray((P_T if (e & 0x3ff) < 640 else S_T)[(e & 0x3ff) % 640 if (e & 0x3ff) >= 640 else e & 0x3ff]) > 0).all() for e in es)

    def id(self, d):
        if d not in self.need: self.need[d] = None
        return d

    def finish(self):
        """give every descriptor a number, then make its metatile"""
        for d in self.need:
            if d[0] == 's':
                m = P_M[d[1]] if d[1] < 640 else S_M[d[1] - 640]
                if d[1] >= 640 or not any((e & 0x3ff) >= 640 for e in m): self.need[d] = d[1]
        used = set(self.need.values())
        free = (n for n in range(0x281, 0x400) if n not in used)
        for d in self.need:
            if self.need[d] is None: self.need[d] = next(free)
        for d, n in self.need.items():
            if n < 640: continue
            if d[0] == 's':
                m, a = (P_M[d[1]], P_A[d[1]]) if d[1] < 640 else (S_M[d[1] - 640], S_A[d[1] - 640])
                m = tuple(m)
                if self.solidtop(m[4:]): m = (0,) * 4 + m[4:]
                self.meta[n] = [self.entry(e, q) for q, e in enumerate(m)]; self.attr[n] = a
            elif d[0] == 'f':
                self.meta[n] = self.floor(d[1]) + [0] * 4; self.attr[n] = 0
            else:
                self.meta[n], self.attr[n] = self.art(*d[1:])
        assert len(self.tiles) <= 384, '%s: %d tiles' % (self.sym, len(self.tiles))
        print('%s: %d tiles, %d metatiles' % (self.sym, len(self.tiles), len(self.meta)))

    def floor(self, mask):
        return [self.fp << 12 | self.tile([[self.floor_px(q % 2 * 8 + x, q // 2 * 8 + y, bool(mask >> q & 1)) for x in range(8)] for y in range(8)]) for q in range(4)]

    def carpet(self, ij):
        im = np.array(Art.ALL['carpet'].back).astype(int); x, y = ij[0] * 16, ij[1] * 16
        return [4 << 12 | self.tile(im[y + q // 2 * 8:y + q // 2 * 8 + 8, x + q % 2 * 8:x + q % 2 * 8 + 8]) for q in range(4)]

    def art(self, name, i, j, mask, wall):
        a = Art.ALL[name]
        slot = SLOT.get(id(a.pal), self.pt)
        cut = lambda im, q: np.array(im.crop((i * 16 + q % 2 * 8, j * 16 + q // 2 * 8, i * 16 + q % 2 * 8 + 8, j * 16 + q // 2 * 8 + 8))).astype(int)
        if name == 'carpet': mask = 0
        base = self.carpet(mask) if isinstance(mask, tuple) else self.floor(mask) if wall is None else [self.entry(e, q) for q, e in enumerate((S_M[wall - 640])[:4])]
        lo, up, front = [], [], j in a.over
        for q in range(4):
            b, f = cut(a.back, q), cut(a.front, q)
            if f.any(): front = True
            if (b > 0).all() and j not in a.over:
                lo.append(slot << 12 | self.tile(b)); up.append(slot << 12 | self.tile(f) if f.any() else 0)
            else:
                b = np.where(f > 0, f, b)
                lo.append(base[q]); up.append(slot << 12 | self.tile(b) if b.any() else 0)
        return lo + up, a.behave.get((i, j), 0) | (TOP_NORMAL if front else TOP_COVERED)

    def write(self, looks, primary_pals):
        """looks: {tile set name: function(palette number, colour number, colour) -> colour}"""
        d = 'data/tilesets/secondary/' + self.folder
        os.makedirs(d, exist_ok=True)
        for k in sorted(self.fixed):
            while len(self.tiles) < k: self.tiles.append(np.zeros((8, 8), int))
            if len(self.tiles) == k: self.tiles.append(self.fixed[k])
            assert (self.tiles[k] == self.fixed[k]).all()
        rows = (len(self.tiles) + 15) // 16
        im = np.zeros((rows * 8, 128), np.uint8)
        for k, t in enumerate(self.tiles): im[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8] = t
        p = Image.fromarray(im, 'P'); p.putpalette(sum(([i * 17] * 3 for i in range(16)), [])); p.save(d + '/tiles.png', bits=4)
        top = max(self.meta) + 1
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *self.meta.get(n, [0] * 8)) for n in range(640, top)))
        open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % (top - 640), *[self.attr.get(n, 0) for n in range(640, top)]))
        register(d, self.sym, True, looks, lambda fn: [[(0, 0, 0)] * 16 if n > 12 else list(PT) if n == self.pt else [tuple(fn(n, i, c)) for i, c in enumerate(S_PAL[n])] for n in range(16)],
                 'InitTilesetAnim_SilphCo' if self.fixed else 'NULL')


def register(d, shared, second, looks, pals, callback, tiles=None):
    """add tiles, metatiles, palettes and the tile set structs to the game's lists (once)"""
    F = {f: open('src/data/tilesets/%s.h' % f).read() for f in ('graphics', 'metatiles', 'headers')}
    inc = open('include/tilesets.h').read()
    if tiles is None and 'gTilesetTiles_%s[]' % shared not in F['graphics']:
        F['graphics'] += '\nconst u32 gTilesetTiles_%s[] = INCGFX_U32("%s/tiles.png", ".4bpp.fastSmol");\n' % (shared, d)
        F['metatiles'] += '\nconst u16 gMetatiles_%s[] = INCBIN_U16("%s/metatiles.bin");\nconst u16 gMetatileAttributes_%s[] = INCBIN_U16("%s/metatile_attributes.bin");\n' % (shared, d, shared, d)
    for name, fn in looks.items():
        pd = '%s/palettes' % d if len(looks) == 1 else '%s_%s/palettes' % (d, re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower())
        os.makedirs(pd, exist_ok=True)
        for i, cols in enumerate(pals(fn)):
            open('%s/%02d.pal' % (pd, i), 'w', newline='\r\n').write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % tuple(v // 8 * 8 if v < 255 else 255 for v in c) for c in cols))
        if 'gTilesetPalettes_%s[]' % name not in F['graphics']:
            F['graphics'] += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (name, ''.join('    INCGFX_U16("%s/%02d.pal", ".gbapal"),\n' % (pd, i) for i in range(16)))
        if 'gTileset_%s =' % name not in F['headers']:
            t = tiles or ('gTilesetTiles_' + shared, 'gMetatiles_' + shared, 'gMetatileAttributes_' + shared)
            F['headers'] += """
const struct Tileset gTileset_%s =
{
    .isCompressed = TRUE,
    .isSecondary = %s,
    .tiles = %s,
    .palettes = gTilesetPalettes_%s,
    .metatiles = %s,
    .metatileAttributes = %s,
    .callback = %s,
};
""" % (name, 'TRUE' if second else 'FALSE', t[0], name, t[1], t[2], callback)
        if 'gTileset_%s;' % name not in inc:
            inc = inc.replace('extern const struct Tileset gTileset_SilphCo;\n', 'extern const struct Tileset gTileset_SilphCo;\nextern const struct Tileset gTileset_%s;\n' % name)
    for f, s in F.items(): open('src/data/tilesets/%s.h' % f, 'w').write(s)
    open('include/tilesets.h', 'w').write(inc)


def look(changes):
    return lambda p, i, c: changes.get(p, {}).get(i, c)


GOLD_WINE = {9: (230, 172, 189), 10: (197, 106, 139), 11: (164, 74, 115), 12: (106, 41, 82)}
LOOKS_UP = {
    'HelixTower': look({8: {7: (172, 164, 180), 8: (205, 197, 205), 9: (238, 230, 222), 13: (255, 250, 238), 10: (238, 197, 90), 11: (90, 65, 139), 12: (189, 180, 213)}, 10: GOLD_WINE}),
    'HelixOffice': look({8: {7: (131, 156, 180), 8: (164, 189, 205), 9: (197, 213, 222), 13: (222, 238, 246), 10: (156, 189, 230), 11: (74, 90, 156), 12: (238, 238, 230)},
                         10: {9: (156, 222, 205), 10: (106, 189, 172), 11: (74, 156, 148), 12: (41, 106, 106)}}),
}
LOOKS_LAB = {'HelixLab': look({12: {5: (74, 82, 106), 6: (106, 115, 139), 7: (139, 148, 172), 13: (49, 57, 82), 3: (131, 131, 156), 8: (98, 65, 156), 9: (156, 164, 189)}})}


# ================================================================ 3. floor painter
FLOORISH = {'S': {0x334, 0x335, 0x336, 0x357, 0x33b, 0x33c, 0x33d, 0x331, 0x332, 0x339, 0x33a, 0x008},
            'H': {0x281, 0x282, 0x283, 0x284, 0x285, 0x286, 0x287, 0x299, 0x29a, 0x2b3, 0x2b4, 0x008}}
_ref = {}


def ref(name):
    if name not in _ref:
        _ref[name] = maptool.read_blocks(maptool.layouts()['LAYOUT_' + name])
    return _ref[name]


class Floor:
    def __init__(self, w, h, sheet):
        self.w, self.h, self.s, self.st = w, h, sheet, sheet.style
        self.f = np.zeros((h, w), bool)
        self.cell = {}                                          # (x, y) -> (descriptor maker, blocked)
        self.shade = np.zeros((h, w), bool)                     # things that throw a shadow
        self.swaps = []
        self.rug = {}                                           # carpet under furniture
        self.full = set()                                       # floor cells without the dark lower edge (doorways)

    def room(self, x0, y0, x1, y1): self.f[y0:y1 + 1, x0:x1 + 1] = True
    def wall(self, x0, y0, x1, y1): self.f[y0:y1 + 1, x0:x1 + 1] = False
    def F(self, x, y): return 0 <= x < self.w and 0 <= y < self.h and bool(self.f[y][x])
    def low(self, x, y): return not self.F(x, y) and self.F(x, y + 1)
    def upp(self, x, y): return not self.F(x, y) and not self.F(x, y + 1) and self.F(x, y + 2)

    def mask(self, x, y):
        if self.low(x, y - 1) or not self.F(x - 1, y): return 15
        g = lambda i, j: self.F(x + i, y + j) and bool(self.shade[y + j][x + i])
        return int(g(-1, -1)) | int(g(0, -1)) << 1 | int(g(-1, 0)) << 2

    def base(self, x, y):
        S = self.st == 'S'
        F = self.F
        if F(x, y):
            m = self.mask(x, y)
            if F(x, y + 1) or (x, y) in self.full: return ('f', m), False
            if F(x - 1, y + 1): t = 0x339 if S else 0x2b3
            elif F(x + 1, y + 1): t = 0x33a if S else 0x2b4
            else: t = (0x331 if S else 0x299) if m == 15 or m & 3 == 3 else (0x332 if S else 0x29a)
            return ('s', t), False
        if self.low(x, y) or self.upp(x, y):
            up = not self.low(x, y)
            top = y - 1 if up else y - 2                        # the cell above the wall face
            t = 0
            if not F(x, top) and top >= 0:
                if F(x + 1, y): t = (0x33e, 0x346) if S else (0x2de, 0x2e6)
                elif F(x - 1, y): t = (0x33f, 0x347) if S else (0x2df, 0x2e7)
            if not t: t = (0x330, 0x338) if S else (0x289, 0x291)
            return ('s', t[0 if up else 1]), True
        room = lambda X: F(X, y) or self.low(X, y) or self.upp(X, y)
        for X, t in ((x + 1, (0x288, 0x298, 0x290)), (x - 1, (0x28c, 0x29c, 0x294))):
            if room(X):
                if self.upp(X, y) and not F(X, y - 1) and not (self.upp(X, y - 1) or self.low(X, y - 1)): return ('s', t[0]), True
                if F(X, y) and not F(X, y + 1): return ('s', t[1]), True
                return ('s', t[2]), True
        return ('s', 8), True

    # ---- things
    def art(self, name, x, y, wall=False, shadow=True):
        a = Art.ALL[name]
        for j in range(a.h):
            for i in range(a.w):
                b = a.solid[j][i] == '#'
                self.cell[(x + i, y + j)] = (('c', name, i, j), True if wall else b, wall)
                if b and shadow and not wall and self.F(x + i, y + j) and not (name in ('statue', 'core') and j < a.h - 2): self.shade[y + j][x + i] = True

    def piece(self, name, i, j, x, y, blocked=False):           # one tile of an art
        self.cell[(x, y)] = (('c', name, i, j), blocked, False)

    def carpet(self, x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                i, j = 0 if x == x0 else 2 if x == x1 else 1, 0 if y == y0 else 2 if y == y1 else 1
                self.piece('carpet', i, j, x, y); self.rug[(x, y)] = (i, j)

    def stamp(self, name, x0, y0, x1, y1, x, y, shadow=True, skip=()):
        """furniture copied from a FireRed room (only the pieces, never the floor)"""
        b = ref(name)
        for j in range(y0, y1 + 1):
            for i in range(x0, x1 + 1):
                t = b[j][i] & 0x3ff
                if t in FLOORISH[self.st] or t in skip: continue
                X, Y = x + i - x0, y + j - y0
                self.cell[(X, Y)] = (('s', t), bool(b[j][i] & 0xc00), False)
                if shadow and b[j][i] & 0xc00 and self.F(X, Y): self.shade[Y][X] = True

    def tile(self, x, y, t, blocked=True, shadow=False):
        self.cell[(x, y)] = (('s', t), blocked, False)
        if shadow: self.shade[y][x] = True

    def plant(self, x, y):
        """pot on (x, y), leaves on the tile above"""
        face = self.low(x, y - 1)
        S = self.st == 'S'
        self.tile(x, y, 0x356 if self.mask(x, y) == 15 else 0x355) if S else self.tile(x, y, 0x309 if self.mask(x, y) == 15 else 0x308)
        self.tile(x, y - 1, (0x34f if face else 0x34d) if S else (0x302 if face else 0x301 if self.mask(x, y - 1) == 15 else 0x300), blocked=face)

    def desc(self, x, y):
        if (x, y) in self.cell:
            d, blocked, wall = self.cell[(x, y)]
            if d[0] == 'c':
                w = self.base(x, y)[0][1] if wall else None
                d = d + (0 if wall else self.rug.get((x, y)) or (self.mask(x, y) if self.F(x, y) else 0), w)
            return d, blocked
        return self.base(x, y)

    def collect(self):
        self.grid = [[self.desc(x, y) for x in range(self.w)] for y in range(self.h)]
        for r_ in self.grid:
            for d, _ in r_: self.s.id(d)
        for s in self.swaps: s.collect()

    def blocks(self):
        return np.array([[self.s.need[d] | (0x400 if b else 0x3000) for d, b in r_] for r_ in self.grid])

    def num(self, d): return self.s.need[d]


# ================================================================ 4. the maps
UP = Sheet('helix_tower', 'HelixTower', 'S', 7, fixed=range(336, 344))          # lobby, executive floor, lift
OFF = Sheet('helix_office', 'HelixOffice', 'S', 7)                               # sales floor, colour lab
LAB = Sheet('helix_lab', 'HelixLab', 'H', 8)
MONS = lambda s: 'OBJ_EVENT_GFX_SPECIES_SHINY(%s)' % s


def pool(m, x, y):
    """small fountain, 5 x 4"""
    for j, row in enumerate(((0, 0x3ce, 0x3cc, 0x3cf, 0), (0x3ce, 0x3d2, 0x3de, 0x3d3, 0x3cf), (0x3c7, 0x3d1, 0x3df, 0x3d0, 0x3c6), (0, 0x3c7, 0x3ca, 0x3c6, 0))):
        for i, t in enumerate(row):
            if t: m.tile(x + i, y + j, t, shadow=False)


def elevator(m, x, y, lab=False):
    """lift door, three wide on a wall face whose upper row is y; the door is (x + 1, y + 1)"""
    if lab: rows = ((0x2a2, 0x2a3, 0x2a4), (0x2aa, 0x2ab, 0x2ac))
    else: rows = ((0x340, 0x342, 0x341), (0x348, 0x2e2, 0x349))
    for j, r_ in enumerate(rows):
        for i, t in enumerate(r_): m.tile(x + i, y + j, t)


def paint(m, x, y, kind):                                       # things hanging on a wall; y = upper row
    for i, (a, b) in enumerate({'map': [(0x35d, 0x365)], 'picture': [(0x35e, 0x366), (0x35f, 0x367)], 'phone': [(0x37f, 0x387)]}[kind]):
        m.tile(x + i, y, a); m.tile(x + i, y + 1, b)


def machine(m, x, y, kinds):
    """wall machines, 3 tiles tall from the lower wall row on: c computer, k console, d dials, w window"""
    for i, k in enumerate(kinds):
        for j, t in enumerate({'c': (0x37d, 0x385, 0x37e), 'k': (0x37b, 0x383), 'd': (0x37c, 0x384)}[k]):
            m.tile(x + i, y + j + (k != 'c'), t, blocked=j < 2 if k == 'c' else j < 1)


def lobby():
    m = Floor(37, 27, UP)
    m.room(1, 3, 35, 25)
    m.wall(1, 3, 4, 4); m.wall(32, 3, 35, 4)                    # the back wall steps forward in the corners
    for x0, x1 in ((11, 12), (24, 25)): m.wall(x0, 12, x1, 14)  # pillars between hall and wings
    # hall
    m.art('sign', 16, 1, wall=True)
    m.art('banner', 14, 1, wall=True); m.art('banner', 22, 1, wall=True)
    m.art('desk', 15, 5)
    m.carpet(17, 8, 19, 9); m.art('statue', 17, 10); m.carpet(17, 14, 19, 15); m.art('emblem', 16, 16); m.carpet(17, 20, 19, 24)
    m.art('mat', 17, 25, shadow=False); m.full |= {(17, 25), (18, 25), (19, 25)}
    pool(m, 11, 17); pool(m, 21, 17)
    m.plant(13, 3); m.plant(23, 3)
    for x in (15, 21): m.plant(x, 24)
    # showroom, west
    for x, y in ((2, 7), (7, 5), (2, 13), (7, 11), (2, 19)): m.art('case', x, y)
    for x, y in ((6, 10), (11, 7), (1, 11), (7, 17), (7, 22), (9, 20)): m.art('ballstand', x, y - 1)
    paint(m, 6, 1, 'picture'); paint(m, 10, 1, 'map')
    m.plant(1, 5); m.plant(1, 24); m.plant(10, 24)
    # shop and lounge, east
    elevator(m, 25, 1); paint(m, 24, 1, 'phone'); m.art('chart', 29, 1, wall=True)
    m.art('counter', 28, 8); m.art('shelf', 32, 5); m.art('shelf', 34, 5)
    m.stamp('SILPH_CO_1F', 30, 7, 33, 9, 31, 14); m.stamp('SILPH_CO_1F', 30, 7, 33, 9, 31, 20)
    m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 28, 14); m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 28, 20)
    for x, y in ((35, 24), (35, 13), (27, 24), (35, 19)): m.plant(x, y)
    return m


class Door:                                                     # shutter or laser gate in a 2 wide gap of a wall (2 x 2 tiles)
    def __init__(self, m, x, y, art, closed):
        self.m, self.x, self.y, self.a, self.closed = m, x, y, art, closed
        self.open_d = [[('f', m.mask(x + i, y + j)) for i in (0, 1)] for j in (0, 1)]
        self.shut_d = [[('c', art, i, j, 0, None) for i in (0, 1)] for j in (0, 1)]
        for r_ in self.open_d + self.shut_d:
            for d in r_: m.s.id(d)
        if closed:
            for j in (0, 1):
                for i in (0, 1): m.piece(art, i, j, x + i, y + j, True)

    def asm(self, shut):
        s = ''
        for j in (0, 1):
            for i in (0, 1):
                s += '\tsetmetatile %d, %d, 0x%X, %d\n' % (self.x + i, self.y + j, self.m.num((self.shut_d if shut else self.open_d)[j][i]), int(shut))
        return s


def switch(m, x, y, art):                                       # both looks of a wall switch are needed later
    m.art(art, x, y, wall=True)
    w = [m.base(x, y + j)[0][1] for j in (0, 1)]
    out = {}
    for k in ('sw_v_on', 'sw_g_on', 'sw_v_off', 'sw_g_off'):
        out[k] = [m.s.id(('c', k, 0, j, 0, w[j])) for j in (0, 1)]
    return lambda k: ''.join('\tsetmetatile %d, %d, 0x%X, 1\n' % (x, y + j, m.num(out[k][j])) for j in (0, 1))


def desk_row(m, x, y, n=1):                                     # office desk with copier and laptop, a chair on each side
    m.stamp('SILPH_CO_4F', 28, 12, 32, 15, x, y)


def sales():
    m = Floor(36, 25, OFF)
    m.room(1, 3, 23, 8)                                         # C trading floor
    m.room(1, 11, 8, 16); m.room(11, 11, 17, 16)                # B archive, D manager
    m.room(20, 11, 25, 16); m.room(26, 3, 34, 23); m.room(1, 19, 34, 23)     # A elevator hall, copy corner, long corridor
    m.wall(33, 3, 34, 4); m.wall(1, 23, 5, 23); m.wall(1, 8, 2, 8)
    m.room(4, 17, 5, 18); m.room(4, 9, 5, 10); m.room(14, 9, 15, 10); m.room(21, 9, 22, 10)
    m.D = {'V1': Door(m, 4, 17, 'shut_v', False), 'V2': Door(m, 14, 9, 'shut_v', False), 'G1': Door(m, 21, 9, 'shut_g', True), 'G2': Door(m, 4, 9, 'shut_g', True)}
    m.S = {'B': switch(m, 7, 9, 'sw_v_on'), 'C': switch(m, 12, 1, 'sw_v_on')}
    # C
    for x, y in ((2, 4), (8, 4), (17, 4)): desk_row(m, x, y)
    m.art('window', 1, 1, wall=True); m.art('chart', 6, 1, wall=True); m.art('chart', 9, 1, wall=True); m.art('window', 16, 1, wall=True); m.art('banner', 14, 1, wall=True)
    paint(m, 21, 1, 'phone'); m.plant(23, 3); m.plant(13, 3)
    # B
    m.stamp('SILPH_CO_10F', 2, 14, 5, 17, 5, 12); m.stamp('SILPH_CO_4F', 7, 5, 7, 7, 1, 12)
    m.tile(2, 11, 0x392, True, True)
    # D
    m.stamp('SILPH_CO_3F', 4, 11, 7, 14, 11, 12); machine(m, 11, 9, 'cc'); m.plant(17, 11)
    # A
    machine(m, 23, 9, 'c'); machine(m, 24, 9, 'kd'); m.stamp('SILPH_CO_7F', 3, 5, 5, 7, 23, 13)
    m.plant(20, 11)
    elevator(m, 29, 1); paint(m, 27, 1, 'map'); 
    paint(m, 9, 17, 'picture'); paint(m, 13, 17, 'phone'); m.art('banner', 7, 17, wall=True); m.art('banner', 2, 17, wall=True); paint(m, 21, 17, 'picture'); m.art('banner', 19, 17, wall=True)
    for x, y in ((12, 19), (24, 19), (34, 6), (34, 11), (34, 16), (34, 22), (10, 22), (14, 22), (22, 22), (26, 22)): m.plant(x, y)
    m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 11, 21); m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 23, 21)
    m.stamp('SILPH_CO_9F', 23, 9, 26, 10, 30, 9); m.stamp('SILPH_CO_9F', 23, 9, 26, 10, 30, 14)
    return m


def colour():
    m = Floor(36, 25, OFF)
    m.room(25, 3, 34, 10); m.room(13, 3, 22, 10); m.room(1, 3, 10, 10)
    m.room(1, 14, 10, 22); m.room(13, 14, 22, 22); m.room(25, 14, 34, 22)
    m.wall(1, 14, 3, 15); m.wall(20, 3, 22, 4); m.wall(8, 10, 10, 10); m.wall(32, 14, 34, 15); m.wall(25, 10, 26, 10); m.wall(13, 21, 14, 22); m.wall(33, 22, 34, 22)
    # R1 lift hall (east): violet, gold, teal pads
    elevator(m, 28, 1); m.art('banner', 26, 1, wall=True); m.art('banner', 32, 1, wall=True); m.plant(25, 3); m.plant(34, 3)
    for n, x, y in (('v', 26, 7), ('g', 30, 9), ('t', 33, 7)): m.art('pad_' + n, x, y)
    m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 29, 5)
    # R2 photo studio
    m.art('case', 16, 4); paint(m, 14, 1, 'picture'); m.art('chart', 17, 1, wall=True)
    m.art('ballstand', 14, 4); m.art('ballstand', 20, 5); m.plant(13, 3); m.stamp('SILPH_CO_7F', 3, 5, 5, 7, 18, 7)
    m.art('pad_v', 14, 9); m.art('pad_o', 21, 6)
    # R3 dye kitchen
    machine(m, 1, 1, 'kdkd'); m.art('chart', 7, 1, wall=True)
    m.art('tank_g', 1, 5)
    m.stamp('SILPH_CO_7F', 9, 11, 10, 13, 5, 5); m.stamp('SILPH_CO_7F', 9, 11, 10, 13, 7, 5) ; m.art('tank_v0', 9, 3)
    m.art('pad_g', 2, 9)
    # R4 storeroom of rejects
    m.art('cage', 5, 14); m.art('cage', 1, 18); m.art('cage', 7, 19)
    m.stamp('SILPH_CO_4F', 7, 5, 7, 7, 10, 15); paint(m, 9, 12, 'phone')
    m.art('pad_o', 5, 20); m.art('pad_r', 9, 17)
    # R5 research desks
    machine(m, 13, 12, 'cdc'); m.art('chart', 19, 12, wall=True)
    desk_row(m, 14, 16); m.art('tank_v0', 20, 15); m.art('tank_v', 18, 19); m.plant(22, 21); m.plant(22, 14)
    m.art('pad_t', 16, 21); m.art('pad_r', 21, 19)
    # R6 head office of the floor
    machine(m, 25, 12, 'cck'); m.art('window', 28, 12, wall=True) ; m.stamp('SILPH_CO_4F', 28, 12, 32, 15, 27, 16)
    m.plant(25, 21); m.plant(34, 16); m.art('shelf', 32, 18)
    m.art('pad_r', 30, 20)
    return m


def executive():
    m = Floor(34, 24, UP)
    m.room(22, 3, 32, 22)                                       # landing
    m.room(1, 3, 19, 12); m.room(1, 15, 19, 22)                 # Codon's office, trophy hall
    m.room(20, 8, 21, 10); m.room(20, 17, 21, 19)
    m.wall(1, 3, 2, 4); m.wall(18, 3, 19, 4); m.wall(31, 3, 32, 4); m.wall(1, 22, 3, 22)
    # landing
    elevator(m, 26, 1); m.art('banner', 24, 1, wall=True); m.art('banner', 30, 1, wall=True); m.plant(23, 3); m.plant(29, 3)
    m.carpet(23, 8, 31, 10); m.art('emblem', 25, 13); m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 23, 20); m.stamp('SILPH_CO_1F', 1, 12, 2, 13, 30, 20)
    for x, y in ((32, 7), (32, 13), (32, 18), (27, 21), (22, 12)): m.plant(x, y)
    # office
    m.art('window', 4, 1, wall=True); m.art('window', 9, 1, wall=True)
    m.art('banner', 3, 1, wall=True); m.art('banner', 8, 1, wall=True); m.art('banner', 13, 1, wall=True); paint(m, 15, 1, 'picture')
    m.carpet(4, 5, 14, 11)
    m.art('bigdesk', 7, 6, shadow=False)
    m.stamp('SILPH_CO_11F', 8, 8, 10, 9, 8, 3)
    machine(m, 1, 3, 'cc'); m.plant(17, 3); m.stamp('SILPH_CO_11F', 5, 6, 5, 8, 19, 3)
    m.art('statue', 16, 6); m.plant(1, 11)
    # trophy hall
    m.art('case', 5, 15); m.art('case', 10, 15); m.art('case', 15, 15)
    paint(m, 2, 13, 'map'); paint(m, 8, 13, 'picture'); paint(m, 13, 13, 'picture')
    m.art('ballstand', 3, 16); m.art('ballstand', 8, 20); m.art('ballstand', 13, 20)
    m.plant(1, 15); m.plant(18, 21); m.plant(19, 15); m.plant(4, 21)
    return m


class Swap:                                                     # one art that turns into another of the same size
    def __init__(self, m, x, y, a, b):
        self.m, self.x, self.y = m, x, y
        A = Art.ALL[b]
        self.d = {(i, j): ('c', b, i, j, 'floor', None) for j in range(A.h) for i in range(A.w)}
        self.solid = A.solid; m.art(a, x, y); m.swaps.append(self)

    def collect(self):
        for (i, j), d in self.d.items():
            self.d[(i, j)] = self.m.s.id(d[:4] + (self.m.mask(self.x + i, self.y + j), None))

    def asm(self):
        return ''.join('\tsetmetatile %d, %d, 0x%X, %d\n' % (self.x + i, self.y + j, self.m.num(d), self.solid[j][i] == '#') for (i, j), d in sorted(self.d.items(), key=lambda q: q[0][::-1]))


def hidden_lab():
    m = Floor(43, 40, LAB)
    m.room(2, 31, 10, 37); m.room(11, 34, 13, 35)               # lift room
    m.room(14, 21, 29, 37)                                      # tank hall
    m.room(2, 18, 10, 26); m.room(11, 23, 13, 24)               # cages
    m.room(33, 19, 40, 36); m.room(30, 28, 32, 29)              # servers
    m.room(20, 19, 23, 20); m.room(21, 16, 22, 18)              # way north with the laser gate
    m.room(9, 3, 34, 10); m.room(12, 11, 31, 12); m.room(16, 13, 27, 15)      # core chamber
    m.wall(9, 3, 11, 4); m.wall(32, 3, 34, 4)
    m.wall(14, 21, 15, 22); m.wall(28, 21, 29, 22); m.wall(14, 36, 17, 37); m.wall(38, 19, 40, 20); m.wall(2, 26, 3, 26); m.wall(33, 35, 34, 36)
    m.D = {'L': Door(m, 21, 17, 'barrier', True)}
    # lift room
    elevator(m, 5, 29, lab=True); m.art('heal', 8, 31); m.tile(3, 29, 0x28b); m.tile(3, 30, 0x293)
    m.stamp('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, 2, 35); m.plant(10, 36); m.stamp('ROCKET_HIDEOUT_B4F', 21, 13, 22, 15, 2, 32)
    # tank hall
    for x, a, b in ((16, 'tank_g', 'tank_v'), (19, 'tank_v', 'tank_g2'), (23, 'tank_v0', 'tank_g'), (26, 'tank_g2', 'tank_v0')):
        m.art(a, x, 24); m.art(b, x, 30)
    for y in range(22, 36):
        for x in (21, 22): m.piece('grate', 0, 0, x, y)
    for x in range(16, 28):
        if x not in (21, 22): m.piece('hazard', 0, 0, x, 28)
    m.art('screen', 16, 19, wall=True); m.art('screen', 24, 19, wall=True)
    m.stamp('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, 29, 35); m.art('server', 14, 27); m.art('server', 29, 23)
    # cages
    m.C = [Swap(m, x, y, 'cage', 'cage_o') for x, y in ((3, 19), (7, 19), (5, 23))]
    m.tile(6, 16, 0x28a); m.tile(6, 17, 0x292); m.lever = switch(m, 10, 16, 'sw_g_off')
    m.stamp('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, 2, 23)
    # server room
    for y in (22, 26, 32):
        for x in (36, 37, 38): m.art('server', x, y)
    m.stamp('ROCKET_HIDEOUT_B4F', 5, 19, 7, 20, 34, 18); m.gate = switch(m, 39, 19, 'sw_v_off')
    # core chamber
    m.art('core', 20, 3); m.art('shard', 15, 4); m.art('tank_v0', 27, 4)
    m.art('screen', 13, 1, wall=True); m.art('screen', 25, 1, wall=True)
    for x in (9, 10, 33, 34): m.art('server', x, 5)
    for x in range(19, 25): m.piece('hazard', 0, 0, x, 8)
    for y in range(9, 19):
        for x in (21, 22):
            if y not in (17, 18): m.piece('grate', 0, 0, x, y)
    m.stamp('ROCKET_HIDEOUT_B4F', 2, 12, 6, 15, 12, 8); m.stamp('ROCKET_HIDEOUT_B4F', 2, 12, 6, 15, 27, 8)
    m.art('tank_g', 17, 11); m.art('tank_v', 25, 11)
    return m


def lift():
    m = Floor(5, 7, UP)
    b = ref('SILPH_CO_ELEVATOR')
    for y in range(7):
        for x in range(5): m.cell[(x, y)] = (('s', b[y][x] & 0x3ff), bool(b[y][x] & 0xc00), False)
    return m


def _swap():                                                    # PC colours 2 and 15 traded places so that the game's black void keeps its number
    for a in Art.ALL.values():
        if a.pal is PC:
            for k in ('back', 'front'):
                v = np.array(getattr(a, k)); setattr(a, k, Image.fromarray(np.where(v == 2, 15, np.where(v == 15, 2, v)).astype(np.uint8)))


if __name__ == '__main__' and 'art' in sys.argv:
    make_art(); _swap()
    im = Image.new('RGB', (150 * 8, 100 * 8), (150, 170, 190)); x = y = hh = 4
    for a in Art.ALL.values():
        w, h = a.back.size
        if x + w > 298: x = 4; y += hh + 4; hh = 0
        hh = max(hh, h)
        for src in (a.back, a.front):
            for j in range(h):
                for i in range(w):
                    c = src.getpixel((i, j))
                    if c: im.putpixel((x + i, y + j), a.pal[c])
        x += w + 4
    im.crop((0, 0, 300, y + hh + 4)).resize((1200, (y + hh + 4) * 4), Image.NEAREST).save('/tmp/tower/art.png'); sys.exit()


def build_sets(floors):
    for m in floors: m.collect()
    for x in (0x2e8, 0x2e9, 0x2ea, 0x2f0, 0x2f1, 0x2f2, 0x2f8, 0x2f9, 0x2fa): UP.id(('s', x))        # the lift window changes tiles by number
    pri = [list(c) for c in P_PAL]
    pri[4], pri[5], pri[6] = PV, PC, PW
    register('data/tilesets/primary/helix_building', 'HelixBuilding', False, {'HelixBuilding': None}, lambda fn: [p if n < 7 else [(0, 0, 0)] * 16 for n, p in enumerate(pri)], 'NULL',
             tiles=('gTilesetTiles_Building_Frlg', 'gMetatiles_Building_Frlg', 'gMetatileAttributes_Building_Frlg'))
    for s in (UP, OFF): s.finish(); s.write({s.sym: LOOKS_UP[s.sym]}, None)
    if LAB.need: LAB.finish(); LAB.write(LOOKS_LAB, None)


def save_layout(name, lid, m, look_):
    d = 'data/layouts/' + name
    os.makedirs(d, exist_ok=True)
    b = m.blocks(); b.astype('<u2').tofile(d + '/map.bin'); np.array([[0x408, 0x408], [0x408, 0x408]]).astype('<u2').tofile(d + '/border.bin')
    shmap.add_layout(lid, name + '_Layout', m.w, m.h, name, primary='gTileset_HelixBuilding', secondary='gTileset_' + look_)


def _init(self, name):                                          # maptool, but with shared tile files found
    self.T, self.metatiles, self.attrs, self.pals = source(name)
    n = len(self.T); im = np.zeros(((n + 15) // 16 * 8, 128), np.uint8)
    for k, t in enumerate(self.T): im[k // 16 * 8:k // 16 * 8 + 8, k % 16 * 8:k % 16 * 8 + 8] = t
    self.tiles = Image.fromarray(im); self.ntiles = n
maptool.Tileset.__init__ = _init


LID = lambda n: 'LAYOUT_' + re.sub(r'(?<=[a-z])(?=[A-Z])', '_', n).upper()
MID = lambda n: 'MAP_' + LID(n)[7:]
ELEV = 'MAP_HELIX_TOWER_ELEVATOR'

FLAGS = {  # own range 0x364-0x36F
    'FLAG_HELIX_TOWER_SHUTTERS': 0x364,        # 2F: set = gold shutters open, violet ones shut
    'FLAG_HELIX_TOWER_LIFT_UNLOCKED': 0x366,   # Codon's desk computer released the lower level
    'FLAG_HELIX_TOWER_GATE_OPEN': 0x367,       # hidden lab: laser gate off
    'FLAG_HELIX_TOWER_CODON_BEATEN': 0x368,    # quest step MAIN_QUEST_HELIX_TOWER is done
    'FLAG_ITEM_HELIX_TOWER_2F_ARCHIVE': 0x369, 'FLAG_ITEM_HELIX_TOWER_2F_MANAGER': 0x36A, 'FLAG_ITEM_HELIX_TOWER_3F': 0x36B,
    'FLAG_ITEM_HELIX_TOWER_4F_TROPHY': 0x36C, 'FLAG_ITEM_HELIX_TOWER_4F_OFFICE': 0x36D, 'FLAG_ITEM_HELIX_TOWER_LAB': 0x36E,
    'FLAG_HELIX_TOWER_FREED_CAGES': 0x36F}
G = lambda n: 'TRAINER_TEAM_ROCKET_GRUNT_%d' % n
N = lambda n: 'TRAINER_SUPER_NERD_' + n
UPW, DN, LF, RT = ('MOVEMENT_TYPE_FACE_' + k for k in ('UP', 'DOWN', 'LEFT', 'RIGHT'))
HF = 'FLAG_HIDDEN_ITEM_UNDERGROUND_PATH_'


def hid(x, y, item, flag): return {'type': 'hidden_item', 'x': x, 'y': y, 'elevation': 3, 'item': item, 'flag': HF + flag, 'quantity': 1, 'underfoot': False}


class Map:
    """collects people, signs, warps and script of one floor"""
    def __init__(self, name, floor_no, music='MUS_RG_SILPH'):
        self.name, self.no, self.music = name, floor_no, music
        self.objs, self.warps, self.signs, self.coords, self.s = [], [], [], [], ''
        self.transition, self.load, self.trainers = '', '', []

    def e(self, l): return '%s_EventScript_%s' % (self.name, l)
    def npc(self, l, gfx, x, y, move, text): self.objs.append(obj('OBJ_EVENT_GFX_' + gfx, x, y, self.e(l), move)); self.s += npc_block(self.name, l, text)

    def foe(self, l, gfx, x, y, move, sight, tid, team, intro, lose, post, kind='grunt', name=None):
        self.objs.append(trainer('OBJ_EVENT_GFX_' + gfx, x, y, self.e(l), move, sight)); self.trainers.append(tid)
        self.s += trainer_block(self.name, l, tid, intro, lose, post); party(tid, team, kind, name)

    def mon(self, x, y, sp, text, flag='0', lid=None):          # a shiny in the case or cage whose top left tile is (x, y)
        self.objs.append(obj(MONS(sp), x + 1, y + 1, self.e('Mon' + sp.title()), 'MOVEMENT_TYPE_WALK_SLOWLY_IN_PLACE_DOWN', local_id=lid, flag=flag))
        self.note(x + 1, y + 2, 'Mon' + sp.title(), text)

    def note(self, x, y, l, text):
        self.signs.append(sign(x, y, self.e(l))); self.s += npc_block(self.name, l, text, 'MSGBOX_SIGN')

    def ball(self, x, y, l, item, flag):
        self.objs.append(obj('OBJ_EVENT_GFX_ITEM_BALL', x, y, self.e(l), flag=flag)); self.s += '%s::\n\tfinditem %s\n\tend\n\n' % (self.e(l), item)

    def lift(self, x, y): self.warps.append(warp(x, y, ELEV, 0))

    def save(self, after):
        h = shmap.header(MID(self.name), self.name, LID(self.name), self.music, 'MAP_TYPE_INDOOR', mapsec='MAPSEC_CELADON_CITY')
        h['allow_running'] = True; h['connections'] = None
        h.update(object_events=self.objs, warp_events=self.warps, coord_events=self.coords, bg_events=self.signs)
        n = self.name
        head = n + '_MapScripts::\n' + ('\tmap_script MAP_SCRIPT_ON_LOAD, %s_OnLoad\n' % n if self.load else '')
        tr = ('\tsetvar VAR_ELEVATOR_FLOOR, %d\n' % self.no if self.no is not None else '') + self.transition
        head += ('\tmap_script MAP_SCRIPT_ON_TRANSITION, %s_OnTransition\n' % n if tr else '') + '\t.byte 0\n\n'
        if self.load: head += '%s_OnLoad:\n%s\tend\n\n' % (n, self.load)
        if tr: head += '%s_OnTransition:\n%s\tend\n\n' % (n, tr)
        shmap.save_map(n, h, head + self.s.rstrip('\n') + '\n')
        shmap.add_to_group(n, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(n, after)
        return h


HEADS = {'grunt': {'Class': 'Helix Grunt'}, 'lab': {'Class': 'Scientist Frlg', 'Pic': 'Scientist Frlg'}, 'other': {}}


def party(tid, team, kind, name=None):
    """team rows: (species, level) or (species, level, 'S') for a synthetic shiny"""
    p = 'src/data/trainers_frlg.party'
    t = open(p).read()
    a = t.index('=== %s ===' % tid); b = t.index('\n=== ', a + 5)
    new = dict(HEADS[kind], AI='Check Bad Move / Try To Faint / Check Viability')
    if name: new['Name'] = name
    head = '\n'.join('%s: %s' % (l.split(':')[0], new[l.split(':')[0]]) if l.split(':')[0] in new else l for l in t[a:b].split('\n\n')[0].split('\n'))
    ev = '20 HP / 20 Atk / 20 Def / 20 SpA / 20 SpD / 20 Spe'
    t = t[:a] + head + '\n\n' + '\n\n'.join('%s\nLevel: %d\nIVs: %s%s' % (m[0], m[1], ev, '\nShiny: Synthetic' if len(m) > 2 else '') for m in team) + '\n' + t[b:]
    open(p, 'w').write(t)


def map_1f(m):
    M = Map('HelixTower_1F', 4)
    M.warps = [warp(18, 25, 'MAP_LUMARA_CITY', 0)]; M.lift(26, 2)          # the city door number is filled in by hook_city()
    M.npc('Reception1', 'LINK_RECEPTIONIST', 17, 5, DN, 'Welcome to HELIX CORPORATION!/A brighter future, by design.|The showroom is on your left,/the shop is on your right.|The elevator? Staff only, dear.')
    M.npc('Reception2', 'LINK_RECEPTIONIST', 19, 5, DN, 'Our Vice President CODON has/the corner office on 4F.|I have never seen CODON take the/elevator up in the morning.|Always down. But there is no/floor below this one…')
    M.objs.append(obj('OBJ_EVENT_GFX_CLERK', 29, 7, M.e('Clerk')))
    M.s += '''HelixTower_1F_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HelixTower_1F_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
HelixTower_1F_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_LUXURY_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_NONE
	release
	end

'''
    M.npc('Buyer', 'GENTLEMAN_FRLG', 6, 12, LF, 'Two million for a STARYU?/I will take three.|My last one lost its color after/a month. They said that is/normal.')
    M.npc('Beauty', 'BEAUTY_FRLG', 6, 18, LF, 'They all glow so beautifully!|…But not one of them has blinked/since I came in.')
    M.npc('Boy', 'LITTLE_BOY_FRLG', 10, 9, UPW, 'Mom says a real shiny is just/luck.|HELIX says luck is for people/without money.')
    M.npc('Waiting', 'BALDING_MAN', 30, 17, LF, 'I sold them my MAREEP so that/they could “improve” it.|I want to see it again. I have/been waiting for nine days.')
    M.npc('Worker', 'WORKER_M', 22, 23, LF, 'I polish the golden helix twice/a day.|Funny. It is warm. And at night/it hums.')
    M.foe('Guard', 'ROCKET_M', 28, 3, LF, 3, G(36), [('Golbat', 46), ('Drapion', 47)], 'Hold it! The lift is for staff./You are that kid from the/islands!', 'You are not on the guest list…', 'Fine, ride up. The real security/is waiting on 2F.')
    M.foe('Randall', 'ROCKER', 12, 23, RT, 3, 'TRAINER_ROCKER_RANDALL', [('Electrode', 46), ('Toxtricity', 47)], 'They pay me to play happy tunes/here. Want a loud one?', 'Unplugged!', 'Between songs I hear thumping./From under the floor, man.', 'other')
    M.mon(2, 7, 'MAREEP', 'SHINY MAREEP|“Wool that never needs washing.”/Price: 900,000')
    M.mon(7, 5, 'STARYU', 'SHINY STARYU|“The jewel of any living room.”/Price: 2,000,000')
    M.mon(2, 13, 'RIOLU', 'SHINY RIOLU|“Loyal from day one. Guaranteed.”/Price: 3,500,000')
    M.mon(7, 11, 'ARON', 'SHINY ARON|“Factory fresh.”/…Someone crossed out FACTORY.')
    M.mon(2, 19, 'MAWILE', 'SHINY MAWILE|“Do not tap the glass.”|Somebody tapped the glass./There is a bite mark in it.')
    M.note(18, 13, 'Statue', 'THE GOLDEN HELIX|“We found the future in the sky/and brought it down to MAREA.”/OCTAVIAN, founder')
    M.note(30, 2, 'Chart', 'SALES THIS YEAR|The line goes straight up./A tiny note says: “WHO CARES?/SEND IT ALL TO PROJECT APEX.”')
    M.note(10, 2, 'Map', 'A map of MAREA. HELIX offices/are marked with golden pins.|There is a pin on every island/and a tiny black one in the/volcano MAGMAW.')
    M.signs += [hid(24, 23, 'ITEM_PP_UP', 'EAST_WEST_TUNNEL_AWAKENING'), hid(1, 17, 'ITEM_NUGGET', 'EAST_WEST_TUNNEL_PARALYZE_HEAL')]
    return M


def map_2f(m):
    M = Map('HelixTower_2F', 5); n = M.name
    M.lift(30, 2)
    M.load = '\tcall_if_set FLAG_HELIX_TOWER_SHUTTERS, %s_EventScript_GoldOpen\n' % n
    vio, gold = ('V1', 'V2'), ('G1', 'G2')
    look = lambda open_, shut, k: ''.join(m.D[d].asm(False) for d in open_) + ''.join(m.D[d].asm(True) for d in shut) + m.S['B'](k) + m.S['C'](k)
    M.s += '''%(n)s_EventScript_GoldOpen::
%(g)s	return

%(n)s_EventScript_VioletOpen::
%(v)s	return

%(n)s_EventScript_Switch::
	lockall
	msgbox %(n)s_Text_Switch, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_SwitchLeave
	closemessage
	playse SE_SWITCH
	goto_if_set FLAG_HELIX_TOWER_SHUTTERS, %(n)s_EventScript_SwitchToViolet
	setflag FLAG_HELIX_TOWER_SHUTTERS
	call %(n)s_EventScript_GoldOpen
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	msgbox %(n)s_Text_GoldOpen
	releaseall
	end

%(n)s_EventScript_SwitchToViolet::
	clearflag FLAG_HELIX_TOWER_SHUTTERS
	call %(n)s_EventScript_VioletOpen
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	msgbox %(n)s_Text_VioletOpen
	releaseall
	end

%(n)s_EventScript_SwitchLeave::
	closemessage
	releaseall
	end

%(n)s_Text_Switch:
	.string "A shutter switch, violet on one\\n"
	.string "side and gold on the other.\\p"
	.string "Flip it?$"

%(n)s_Text_GoldOpen:
	.string "The GOLD shutters roll up.\\n"
	.string "The VIOLET ones slam shut!$"

%(n)s_Text_VioletOpen:
	.string "The VIOLET shutters roll up.\\n"
	.string "The GOLD ones slam shut!$"

''' % dict(n=n, g=look(gold, vio, 'sw_g_on'), v=look(vio, gold, 'sw_v_on'))
    M.signs += [sign(7, 10, M.e('Switch')), sign(12, 2, M.e('Switch'))]
    M.foe('Grunt1', 'ROCKET_M', 17, 20, RT, 4, G(37), [('Houndoom', 46), ('Swalot', 46), ('Golbat', 47)], 'Sales floor! No walk-ins, no/refunds and no heroes!', 'I want a refund!', 'Violet or gold. One pair opens,/the other pair shuts. Security!')
    M.foe('Grunt2', 'ROCKET_F', 3, 13, DN, 3, G(42), [('Skuntank', 47, 'S'), ('Cacturne', 47)], 'The archive is off limits!/These files do not exist!', 'File this under accidents…', 'I read one of the files. Now I/sleep with the light on.')
    M.foe('Glenn', 'SCIENTIST', 15, 5, DN, 3, N('GLENN'), [('Magneton', 46, 'S'), ('Porygon2', 47), ('Electrode', 46)], 'Numbers are up 300 percent!/Do not make them go down!', 'My quarterly report!', 'The manager signs every guest/pass. The door is right behind/the violet shutter.', 'lab')
    M.foe('Zac', 'SCIENTIST', 16, 14, UPW, 3, N('ZAC'), [('Klang', 47), ('Bronzong', 48), ('Magnezone', 48, 'S')], 'I manage this floor! Nobody gets/an upstairs pass unless I sign/it!', 'Fine! I will sign, I will sign!', 'There. The elevator will take you/to 3F now.|The COLOR LAB. Do not touch the/pads in the wrong order.', 'lab')
    M.npc('Clerk', 'WOMAN_2_FRLG', 7, 3, DN, 'We call buyers all day long.|“Yes, it is healthy. No, it does/not need to sleep.”|I stopped asking who writes/these lines.')
    M.npc('Trainee', 'MAN_3', 29, 7, RT, 'My first day! I got a desk, a/laptop and a paper to sign.|It said I may never talk about/the space rock.|Oh no.')
    M.note(27, 2, 'Floors', 'HELIX TOWER|1F SHOWROOM   2F SALES/3F COLOR LAB  4F EXECUTIVES|Someone scratched a small arrow/below 1F. It points down.')
    M.note(6, 2, 'Chart', 'A sales chart. “Synthetic shinies/fade after 30 days.”|“Tell buyers it is the light in/their house.”')
    M.note(1, 13, 'Files', 'Boxes full of letters.|“Dear HELIX, my shiny KOFFING/does not know me anymore.”|All of them are stamped/NO ANSWER.')
    M.note(11, 10, 'Ledger', 'THE MANAGER\'S LEDGER|Shiny income: 90 million a month./Paid to PROJECT APEX: all of it.|“The shops are only the wallet./Never forget what we feed.”')
    M.ball(1, 15, 'ItemArchive', 'ITEM_MAX_ELIXIR', 'FLAG_ITEM_HELIX_TOWER_2F_ARCHIVE')
    M.ball(17, 15, 'ItemManager', 'ITEM_WISE_GLASSES', 'FLAG_ITEM_HELIX_TOWER_2F_MANAGER')
    M.signs += [hid(34, 21, 'ITEM_FULL_HEAL', 'EAST_WEST_TUNNEL_ICE_HEAL')]
    return M


def map_3f(m):
    M = Map('HelixTower_3F', 6)
    M.lift(29, 2)
    for x, y, d in ((26, 7, 2), (14, 9, 1), (30, 9, 4), (2, 9, 3), (33, 7, 6), (16, 21, 5), (21, 6, 8), (5, 20, 7), (9, 17, 10), (30, 20, 9), (21, 19, 5)):
        M.warps.append(warp(x, y, 'MAP_HELIX_TOWER_3F', d))     # 11: the red pad of the desks leads back to the lift hall
    M.foe('Erik', 'SCIENTIST', 17, 9, LF, 3, N('ERIK'), [('Starmie', 47, 'S'), ('Raichu', 47)], 'Smile! This is the photo studio./You are ruining the shot!', 'Delete that picture!', 'We photograph them on day one./On day thirty nobody wants to/look at them.', 'lab')
    M.foe('Avery', 'SCIENTIST', 6, 8, LF, 3, N('AVERY'), [('Muk', 47), ('Weezing', 48, 'S')], 'Careful! One wrong drop and your/hair turns lime green!', 'I spilled the blue one…', 'The color is only paint. What it/does inside is not my job.', 'lab')
    M.foe('Grunt', 'ROCKET_M', 9, 15, DN, 3, G(39), [('Scrafty', 48), ('Bisharp', 49)], 'These are the rejects. Wrong/colors. Nobody will miss them.|Nobody will miss you either!', 'Even the rejects laugh at me…', 'They go down to the lab at night./I only push the cart.')
    M.foe('Derek', 'SCIENTIST', 15, 20, RT, 2, N('DEREK'), [('Alakazam', 48), ('Claydol', 48, 'S')], 'Did you take teal? Ha! Everybody/takes teal first!', 'Back to the hall with me.', 'The red pad here only brings you/back to the lift. Read the dye/order in the kitchen!', 'lab')
    M.foe('Leslie', 'SCIENTIST', 28, 20, RT, 2, N('LESLIE'), [('Porygon-Z', 49, 'S'), ('Reuniclus', 49), ('Metang', 49, 'S')], 'You solved the dye order? Then/you are clever enough to be/dangerous!', 'My perfect formula, spoiled!', 'I cleared you for 4F. Go and ask/CODON yourself.|Ask what the colors are FOR.', 'lab')
    M.mon(16, 4, 'SCYTHER', 'It holds a pose for the camera./Its eyes follow you.')
    M.mon(5, 14, 'KOFFING', 'REJECT 77: “Smells wrong.”/It bumps softly against the bars.')
    M.mon(1, 18, 'BALTOY', 'REJECT 81: “Will not stop/spinning.”|It is spinning very slowly now.')
    M.mon(7, 19, 'ZUBAT', 'REJECT 90: “Too real.”|This one was born shiny. HELIX/threw it away.')
    M.note(26, 2, 'Pads', 'COLOR LAB PADS|Follow the dye order from the/lift to the CHIEF\'s office.|New staff: the order hangs in/the dye kitchen. GOLD pad.')
    M.note(7, 2, 'Order', 'DYE ORDER FOR A PERFECT SHINY|First VIOLET. Then ORANGE./Then RED.|TEAL is never used. TEAL is a/waste of time.')
    M.note(1, 7, 'Tank', 'SAMPLE G: “Before color.”|A shadow floats inside. It opens/one eye.')
    M.note(13, 13, 'Computer', 'RESEARCH MAIL|“The sample from the star does/not only change the color.”|“Each shiny sends something back./Like an echo. Like an ear.”')
    M.note(25, 13, 'Chief', 'THE CHIEF\'S SCREEN|“Request 114: more POKéMON, more/kinds, faster.”|Sent by: PROJECT APEX.|There is no person\'s name on it.')
    M.ball(10, 8, 'Item', 'ITEM_ASSAULT_VEST', 'FLAG_ITEM_HELIX_TOWER_3F')
    M.signs += [hid(21, 22, 'ITEM_RARE_CANDY', 'NORTH_SOUTH_TUNNEL_ANTIDOTE'), hid(3, 16, 'ITEM_FULL_RESTORE', 'NORTH_SOUTH_TUNNEL_AWAKENING')]
    return M


def map_4f(m):
    M = Map('HelixTower_4F', 7); n = M.name
    M.lift(27, 2)
    M.foe('Grunt1', 'ROCKET_M', 27, 7, UPW, 3, G(40), [('Honchkrow', 49), ('Houndoom', 49), ('Drapion', 49)], 'You came up HERE? This carpet/costs more than your house!', 'Not on the carpet…', 'The VICE PRESIDENT is out. Down,/I mean. I mean OUT!')
    M.foe('Grunt2', 'ROCKET_M', 18, 10, RT, 2, G(41), [('Crobat', 50, 'S'), ('Krookodile', 50)], 'This is CODON\'s private office!', 'Please do not tell CODON.', 'Do not sit in the chair. Do not/touch the computer. Do not!')
    M.foe('Miguel', 'SCIENTIST', 5, 10, RT, 3, N('MIGUEL'), [('Aegislash', 50, 'S'), ('Metang', 49), ('Bronzong', 50)], 'I am the secretary. CODON has no/free time until next spring.', 'I will… move the meeting.', 'The computer on the desk frees/the lower level.|You also need the black keycard./You do not have one. Do you?', 'lab')
    M.foe('Grunt3', 'ROCKET_M', 11, 21, RT, 3, G(43), [('Machamp', 50), ('Skuntank', 49, 'S')], 'These three won prizes! Hands/off the VICE PRESIDENT\'s pets!', 'You win a prize…', 'CODON never visits them. They/wait at the glass anyway.')
    M.mon(5, 15, 'BELDUM', 'FIRST PRIZE, HEAVIEST SHINY|It is pulled toward the floor, as/if something below was calling.')
    M.mon(10, 15, 'HONEDGE', 'FIRST PRIZE, SHARPEST SHINY|The cloth keeps reaching for the/lock.')
    M.mon(15, 15, 'LARVITAR', 'FIRST PRIZE, RAREST SHINY|It is crying without a sound.')
    M.signs.append(sign(9, 6, M.e('Desk')))
    M.s += '''%(n)s_EventScript_Desk::
	lockall
	goto_if_set FLAG_HELIX_TOWER_LIFT_UNLOCKED, %(n)s_EventScript_DeskDone
	msgbox %(n)s_Text_Desk
	msgbox %(n)s_Text_DeskAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_DeskLeave
	setflag FLAG_HELIX_TOWER_LIFT_UNLOCKED
	playse SE_PC_ON
	waitse
	msgbox %(n)s_Text_DeskFree
	releaseall
	end

%(n)s_EventScript_DeskDone::
	msgbox %(n)s_Text_DeskFree
	releaseall
	end

%(n)s_EventScript_DeskLeave::
	closemessage
	releaseall
	end

%(n)s_Text_Desk:
%(a)s

%(n)s_Text_DeskAsk:
	.string "LOWER LEVEL: LOCKED\\n"
	.string "Release the elevator?$"

%(n)s_Text_DeskFree:
%(b)s

''' % dict(n=n, a=s_('CODON\'s mail is still open.|“OCTAVIAN, the buyers suspect/nothing. They pay for paint.”|“But the thing in MAGMAW wants/more every week. I wonder which/of us is the owner now.”'),
           b=s_('LOWER LEVEL: RELEASED|“Put the keycard in the slot in/the elevator.”'))
    M.note(1, 4, 'Computer', 'STAFF LIST|GENE, the canyon. LOCUS, the ice./VECTOR, the ruins.|Next to VECTOR someone typed:/“status: person?”')
    M.note(8, 14, 'Painting', 'A painting of an empty night/sky.|One star is painted much too big./It looks like an eye.')
    M.note(17, 9, 'Statue', 'A golden helix. The plate says:/“One of us will be perfect.”')
    M.ball(2, 20, 'ItemTrophy', 'ITEM_BIG_NUGGET', 'FLAG_ITEM_HELIX_TOWER_4F_TROPHY')
    M.ball(2, 11, 'ItemOffice', 'ITEM_RARE_CANDY', 'FLAG_ITEM_HELIX_TOWER_4F_OFFICE')
    M.signs += [hid(31, 22, 'ITEM_STAR_PIECE', 'NORTH_SOUTH_TUNNEL_BURN_HEAL')]
    return M


def map_lab(m):
    M = Map('HelixTower_B4F', 0, 'MUS_RG_ROCKET_HIDEOUT'); n = M.name
    M.lift(6, 30)
    M.load = '\tcall_if_set FLAG_HELIX_TOWER_GATE_OPEN, {0}_EventScript_GateOff\n\tcall_if_set FLAG_HELIX_TOWER_FREED_CAGES, {0}_EventScript_CagesOpen\n'.format(n)
    M.transition = '\tcall_if_set FLAG_HELIX_TOWER_CODON_BEATEN, %s_EventScript_NoCodonScene\n' % n
    M.objs.append(obj('OBJ_EVENT_GFX_HELIX_CODON', 21, 9, M.e('Codon'), UPW, local_id='LOCALID_HELIX_TOWER_CODON'))
    M.coords = [{'type': 'trigger', 'x': x, 'y': 15, 'elevation': 3, 'var': 'VAR_TEMP_1', 'var_value': '0', 'script': M.e('Meet' + k)} for x, k in ((20, 'FarLeft'), (21, 'Left'), (22, 'Right'), (23, 'FarRight'))]
    for sp, x, y in (('POOCHYENA', 3, 19), ('MEDITITE', 7, 19), ('TRAPINCH', 5, 23)):
        M.mon(x, y, sp, {'POOCHYENA': 'CAGE 1: “Volunteer.”/The tag was written in red ink.', 'MEDITITE': 'CAGE 2: “Volunteer.”|It sits very still and hums the/same note, over and over.',
                         'TRAPINCH': 'CAGE 3: “Volunteer. Bites.”/Good for you, little one.'}[sp], 'FLAG_HELIX_TOWER_FREED_CAGES', 'LOCALID_HELIX_TOWER_' + sp)
    T = dict(n=n, gate=m.D['L'].asm(False) + m.gate('sw_v_on'), cages=''.join(c.asm() for c in m.C) + m.lever('sw_g_on'))
    M.s += '''%(n)s_EventScript_NoCodonScene::
	setvar VAR_TEMP_1, 1
	return

@ ---------------------------------------------------------------- the laser gate
%(n)s_EventScript_GateOff::
%(gate)s	return

%(n)s_EventScript_GateSwitch::
	lockall
	goto_if_set FLAG_HELIX_TOWER_GATE_OPEN, %(n)s_EventScript_GateIsOff
	msgbox %(n)s_Text_GateSwitch, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_Leave
	closemessage
	setflag FLAG_HELIX_TOWER_GATE_OPEN
	playse SE_SWITCH
	call %(n)s_EventScript_GateOff
	special DrawWholeMapView
	delay 30
	playse SE_UNLOCK
	waitse
%(n)s_EventScript_GateIsOff::
	msgbox %(n)s_Text_GateOff
	releaseall
	end

%(n)s_EventScript_GateSign::
	lockall
	goto_if_set FLAG_HELIX_TOWER_GATE_OPEN, %(n)s_EventScript_Leave
	msgbox %(n)s_Text_Gate
	releaseall
	end

%(n)s_EventScript_Leave::
	closemessage
	releaseall
	end

%(n)s_Text_GateSwitch:
	.string "LASER GATE, NORTH CORRIDOR\\n"
	.string "Turn it off?$"

%(n)s_Text_GateOff:
	.string "The laser gate is off.$"

%(n)s_Text_Gate:
	.string "A wall of hot red light!\\n"
	.string "The cable runs to the east.$"

@ ---------------------------------------------------------------- the cages
%(n)s_EventScript_CagesOpen::
%(cages)s	return

%(n)s_EventScript_Lever::
	lockall
	goto_if_set FLAG_HELIX_TOWER_FREED_CAGES, %(n)s_EventScript_CagesEmpty
	msgbox %(n)s_Text_Lever, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_Leave
	checkitemspace ITEM_EVIOLITE
	goto_if_eq VAR_RESULT, FALSE, %(n)s_EventScript_BagFull
	closemessage
	playse SE_SWITCH
	waitse
	fadescreen FADE_TO_BLACK
	setflag FLAG_HELIX_TOWER_FREED_CAGES
	call %(n)s_EventScript_CagesOpen
	removeobject LOCALID_HELIX_TOWER_POOCHYENA
	removeobject LOCALID_HELIX_TOWER_MEDITITE
	removeobject LOCALID_HELIX_TOWER_TRAPINCH
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	fadescreen FADE_FROM_BLACK
	msgbox %(n)s_Text_Freed
	giveitem ITEM_EVIOLITE
	releaseall
	end

%(n)s_EventScript_BagFull::
	msgbox %(n)s_Text_BagFull
	releaseall
	end

%(n)s_EventScript_CagesEmpty::
	msgbox %(n)s_Text_CagesEmpty
	releaseall
	end

%(n)s_Text_Lever:
	.string "A lever: OPEN ALL CAGES.\\n"
	.string "Pull it?$"

%(n)s_Text_Freed:
	.string "The cages slide open! Three\\n"
	.string "POKéMON run for the air vent.\\p"
	.string "One of them turns around and\\n"
	.string "leaves something for you.$"

%(n)s_Text_BagFull:
	.string "Your BAG is full. Make some room\\n"
	.string "first, they may leave a gift.$"

%(n)s_Text_CagesEmpty:
	.string "The cages are empty. Good.$"

@ ---------------------------------------------------------------- the recovery machine
%(n)s_EventScript_Heal::
	lockall
	msgbox %(n)s_Text_Heal, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_Leave
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox %(n)s_Text_Healed
	releaseall
	end

%(n)s_Text_Heal:
	.string "A staff recovery machine.\\n"
	.string "Rest your POKéMON?$"

%(n)s_Text_Healed:
	.string "Your POKéMON are full of energy!$"

@ ---------------------------------------------------------------- CODON
%(n)s_EventScript_MeetFarLeft::
	lockall
	applymovement LOCALID_PLAYER, %(n)s_Movement_StepRight
	waitmovement 0
	goto %(n)s_EventScript_CodonScene

%(n)s_EventScript_MeetFarRight::
	lockall
	applymovement LOCALID_PLAYER, %(n)s_Movement_StepLeft
	waitmovement 0
%(n)s_EventScript_MeetRight::
	lockall
	applymovement LOCALID_PLAYER, %(n)s_Movement_StepLeft
	waitmovement 0
%(n)s_EventScript_MeetLeft::
	lockall
%(n)s_EventScript_CodonScene::
	setvar VAR_TEMP_1, 1
	fadeoutbgm 4
	applymovement LOCALID_PLAYER, %(n)s_Movement_WalkIn
	waitmovement 0
	delay 30
	msgbox %(n)s_Text_Codon1
	closemessage
	applymovement LOCALID_HELIX_TOWER_CODON, %(n)s_Movement_Turn
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox %(n)s_Text_Codon2
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_1, %(n)s_Text_CodonDefeat
	setflag FLAG_HELIX_TOWER_CODON_BEATEN
	goto HelixTower_EventScript_AfterCodon

@ ################################################################
@ ###  HOOK: the capture scene starts here.                    ###
@ ###  When it runs: Codon was just beaten, everything is      ###
@ ###  locked, the player stands on (21, 11) facing up, Codon  ###
@ ###  (LOCALID_HELIX_TOWER_CODON) on (21, 9) facing down.     ###
@ ###  Tiles (20,9) to (23,15) are free floor for the others.  ###
@ ###  Replace the lines below with:  goto <your scene>        ###
@ ################################################################
HelixTower_EventScript_AfterCodon::
	msgbox %(n)s_Text_CodonAfter
	closemessage
	fadedefaultbgm
	releaseall
	end

%(n)s_EventScript_Codon::
	lock
	faceplayer
	msgbox %(n)s_Text_CodonAfter
	release
	end

%(n)s_Movement_StepLeft:
	walk_left
	step_end

%(n)s_Movement_StepRight:
	walk_right
	step_end

%(n)s_Movement_WalkIn:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

%(n)s_Movement_Turn:
	face_down
	delay_16
	step_end

''' % T
    for l, x in (('Codon1', 'CODON: No sign. No stairs. Not/on any plan of this tower.|And still you found the button.'),
                 ('Codon2', 'CODON: You beat GENE. You beat/LOCUS. You made VECTOR restart.|Upstairs we sell a pretty color./It keeps the lights on.|Down here we grow what the money/is really for.|You have cost me three bases./I will not let you cost me this.'),
                 ('CodonDefeat', 'CODON: …Interesting. So it was/right about you.'),
                 ('CodonAfter', 'CODON: Do you know what my mind/keeps asking me?|If the shinies are only the bait,/what are we fishing for?')):
        M.s += '%s_Text_%s:\n%s\n\n' % (n, l, s_(x))
    M.signs += [sign(8, 32, M.e('Heal')), sign(9, 32, M.e('Heal')), sign(39, 20, M.e('GateSwitch')), sign(10, 17, M.e('Lever')), sign(21, 18, M.e('GateSign')), sign(22, 18, M.e('GateSign'))]
    M.foe('Grunt1', 'ROCKET_M', 17, 34, LF, 3, G(44), [('Weezing', 50), ('Honchkrow', 50), ('Krookodile', 51)], 'How did you get a black keycard?/Those are for the admins!', 'Sound the alarm! Oh. No signal.', 'There is no signal down here. It/wants it quiet.')
    M.foe('Otis', 'SCIENTIST', 18, 28, RT, 3, N('GLENN_2'), [('Alakazam', 51), ('Vikavolt', 50, 'S'), ('Magnezone', 51, 'S')], 'Do not wake the tanks! They dream/together, you know!', 'They felt that. All of them.', 'All the tanks dream the same/dream. A black triangle in space.', 'lab', 'OTIS')
    M.foe('Grunt2', 'ROCKET_M', 9, 24, LF, 3, G(45), [('Drapion', 50), ('Machamp', 51)], 'Feeding time is over! Get away/from the cages!', 'I only hold the keys!', 'I count them every night. Every/night there is one less.')
    M.foe('Grunt3', 'ROCKET_M', 35, 29, LF, 2, G(46), [('Bisharp', 51), ('Houndoom', 51), ('Swalot', 50)], 'These servers know every POKéMON/in MAREA. Yours too!', 'Database error!', 'Every shiny we sell reports back/here. What it eats. What it/fears.')
    M.foe('Grunt4', 'ROCKET_M', 20, 20, RT, 3, G(47), [('Crobat', 51, 'S'), ('Scrafty', 51), ('Bisharp', 52)], 'CODON said nobody gets past/me. So nobody does!', 'CODON is going to be calm about/this. That is the worst part.', 'Go on, then. I have never seen/anyone come back out.')
    M.note(17, 20, 'Screen1', 'TANK HALL|G tanks: normal POKéMON, waiting./V tanks: one drop of the star,/one flash of light.|“Success” means: new color./“Side effect” means: it listens.')
    M.note(25, 20, 'Screen2', 'SPECIMEN D: DEOXYS|A virus from space that fell to/MAREA inside a meteorite.|“It can copy any POKéMON it has/tasted. It has tasted 412.”')
    M.note(34, 20, 'Console', 'TRANSPORT LOG|SPECIMEN D was moved to MAGMAW./It is too strong for this lab.|“The tower stays open as a/decoy. Let the hero come here.”')
    M.note(37, 27, 'Server', 'LIVE FEED: 9,731 SHINIES|Heartbeats, hunger, fear. Every/number runs to one address:/APEX.')
    M.note(15, 6, 'Shard', 'A black shard of the meteorite./It turns slowly toward you.')
    M.note(21, 7, 'Core', 'THE FIRST STRAND|Made from the DNA of DEOXYS.|“Shiny color is the side effect./Not the goal.”')
    M.note(27, 6, 'EmptyTank', 'An empty tank with a fresh label:|“RESERVED FOR THE CHILD\'S/STRONGEST PARTNER.”')
    M.ball(40, 35, 'Item', 'ITEM_MAX_REVIVE', 'FLAG_ITEM_HELIX_TOWER_LAB')
    M.signs += [hid(3, 25, 'ITEM_ELIXIR', 'NORTH_SOUTH_TUNNEL_ICE_HEAL'), hid(31, 11, 'ITEM_FULL_RESTORE', 'NORTH_SOUTH_TUNNEL_PARALYZE_HEAL')]
    return M


DOORS = {'1F': (4, 26, 2, None), '2F': (5, 30, 2, None), '3F': (6, 29, 2, N('ZAC')), '4F': (7, 27, 2, N('LESLIE')), 'B4F': (0, 6, 30, None)}


def map_lift(m):
    M = Map('HelixTower_Elevator', None); n = M.name
    M.warps = [warp(2, 5, 'MAP_DYNAMIC', 'WARP_ID_DYNAMIC')]
    M.signs = [sign(0, 2, M.e('Panel'))]
    ride = ''
    for k, (no, x, y, need) in DOORS.items():
        ride += '%s_EventScript_To%s::\n' % (n, k)
        if need: ride += '\tgoto_if_not_defeated %s, %s_EventScript_NoPass%s\n' % (need, n, k)
        if k == 'B4F':
            ride += '''	goto_if_eq VAR_ELEVATOR_FLOOR, 0, %(n)s_EventScript_Exit
	goto_if_unset FLAG_HELIX_TOWER_LIFT_UNLOCKED, %(n)s_EventScript_Locked
	specialvar VAR_RESULT, CountPartyNonEggMons
	goto_if_lt VAR_RESULT, 2, %(n)s_EventScript_TooFew
	playse SE_CARD
	waitse
	msgbox %(n)s_Text_Card, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(n)s_EventScript_Exit
''' % dict(n=n)
        ride += '''	goto_if_eq VAR_ELEVATOR_FLOOR, %(no)d, %(n)s_EventScript_Exit
	setdynamicwarp MAP_HELIX_TOWER_%(k)s, 255, %(x)d, %(y)d
	setvar VAR_0x8006, %(no)d
	call %(n)s_EventScript_Move
	setvar VAR_ELEVATOR_FLOOR, %(no)d
	goto %(n)s_EventScript_Exit

''' % dict(n=n, k=k, no=no, x=x, y=y)
    M.s = '''%(n)s_EventScript_Panel::
	lockall
	copyvar VAR_0x8005, VAR_ELEVATOR_FLOOR
	special DrawElevatorCurrentFloorWindow
	message gText_WantWhichFloor
	waitmessage
	dynmultipush %(n)s_Text_4F, 3
	dynmultipush %(n)s_Text_3F, 2
	dynmultipush %(n)s_Text_2F, 1
	dynmultipush %(n)s_Text_1F, 0
	checkitem ITEM_CARD_KEY
	goto_if_eq VAR_RESULT, FALSE, %(n)s_EventScript_Menu
	dynmultipush %(n)s_Text_B4F, 4
%(n)s_EventScript_Menu::
	dynmultipush %(n)s_Text_Exit, 5
	dynmultistack 0, 0, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	copyvar VAR_TEMP_1, VAR_RESULT
	special CloseElevatorCurrentFloorWindow
	closemessage
	switch VAR_TEMP_1
	case 0, %(n)s_EventScript_To1F
	case 1, %(n)s_EventScript_To2F
	case 2, %(n)s_EventScript_To3F
	case 3, %(n)s_EventScript_To4F
	case 4, %(n)s_EventScript_ToB4F
	goto %(n)s_EventScript_Exit

%(ride)s%(n)s_EventScript_Move::
	closemessage
	copyvar VAR_0x8005, VAR_ELEVATOR_FLOOR
	waitse
	special AnimateElevator
	waitstate
	return

%(n)s_EventScript_NoPass3F::
	msgbox %(n)s_Text_NoPass3F
	goto %(n)s_EventScript_Exit

%(n)s_EventScript_NoPass4F::
	msgbox %(n)s_Text_NoPass4F
	goto %(n)s_EventScript_Exit

%(n)s_EventScript_Locked::
	playse SE_FAILURE
	waitse
	msgbox %(n)s_Text_Locked
	goto %(n)s_EventScript_Exit

%(n)s_EventScript_TooFew::
	msgbox %(n)s_Text_TooFew
	goto %(n)s_EventScript_Exit

%(n)s_EventScript_Exit::
	closemessage
	releaseall
	end

%(n)s_Text_4F:
	.string "4F EXECUTIVES$"

%(n)s_Text_3F:
	.string "3F COLOR LAB$"

%(n)s_Text_2F:
	.string "2F SALES$"

%(n)s_Text_1F:
	.string "1F SHOWROOM$"

%(n)s_Text_B4F:
	.string "KEYCARD SLOT$"

%(n)s_Text_Exit:
	.string "EXIT$"

%(n)s_Text_NoPass3F:
	.string "3F needs a pass from the manager\\n"
	.string "of the sales floor.$"

%(n)s_Text_NoPass4F:
	.string "4F needs a pass from the chief\\n"
	.string "of the color lab.$"

%(n)s_Text_Locked:
	.string "The keycard fits, but the panel\\n"
	.string "flashes red:\\p"
	.string "“LOWER LEVEL LOCKED FROM THE\\n"
	.string "VICE PRESIDENT'S DESK.”$"

%(n)s_Text_TooFew:
	.string "Something down there makes your\\n"
	.string "neck prickle.\\p"
	.string "Better not go with fewer than\\n"
	.string "two POKéMON.$"

%(n)s_Text_Card:
	.string "A button without a number lights\\n"
	.string "up at the very bottom.\\p"
	.string "Go down?$"
''' % dict(n=n, ride=ride)
    return M


# ================================================================ 5. hooks in other files
def put(path, old, new, done):
    """one small edit, only if it is not there yet"""
    t = open(path).read()
    if done in t: return
    assert t.count(old) == 1, (path, old, t.count(old))
    open(path, 'w').write(t.replace(old, new))


def hook_flags():
    p = 'include/constants/flags_frlg.h'
    t = open(p).read()
    t = re.sub(r'// Shining Helix tower\n.*?// end of the tower\n\n', '', t, flags=re.S)
    i = t.rindex('// Shining Helix\n')
    t = t[:i] + '// Shining Helix tower\n' + ''.join('#define %-34s FLAG_0x%X\n' % kv for kv in FLAGS.items()) + '// end of the tower\n\n' + t[i:]
    open(p, 'w').write(t)


def hook_city():
    """the guard steps aside after badge 5 and the door works. Returns the number of the city door."""
    p = 'data/maps/LumaraCity/map.json'
    m = json.load(open(p))
    ids = [i for i, w in enumerate(m['warp_events']) if w['dest_map'] == 'MAP_HELIX_TOWER_1F']
    if not ids: m['warp_events'].append(warp(36, 26, 'MAP_HELIX_TOWER_1F', 0)); ids = [len(m['warp_events']) - 1]
    m['object_events'] = [{'local_id': 'LOCALID_LUMARA_TOWER_GUARD', **{k: v for k, v in o.items() if k != 'local_id'}} if o['script'] == 'LumaraCity_EventScript_TowerGuard' else o for o in m['object_events']]
    shmap._dump(p, m)
    p = 'data/maps/LumaraCity/scripts.inc'
    t = open(p).read()
    if 'LumaraCity_EventScript_TowerOpen' not in t:
        t = t.replace('LumaraCity_EventScript_TowerGuard::\n', 'LumaraCity_EventScript_TowerGuard::\n\tgoto_if_set FLAG_BADGE05_GET, LumaraCity_EventScript_TowerOpen\n', 1)
        own = '''@ --- helix tower ---
LumaraCity_EventScript_TowerOpen::
	msgbox LumaraCity_Text_TowerOpen, MSGBOX_NPC
	end

LumaraCity_Text_TowerOpen:
%s

LumaraCity_EventScript_TowerGuardAside::
	setobjectxyperm LOCALID_LUMARA_TOWER_GUARD, 35, 27
	return

''' % s_('Oh! The SPARK BADGE!|Champions of the GYM are welcome/in the showroom. Orders from the/VICE PRESIDENT.|“Let the kid in,” CODON said./Lucky you!')
        k = t.find('@ --- gen4 additions ---')
        t = t[:k] + own + t[k:] if k >= 0 else t.rstrip('\n') + '\n\n' + own
        call = '\tcall_if_set FLAG_BADGE05_GET, LumaraCity_EventScript_TowerGuardAside\n'
        q = re.search(r'map_script MAP_SCRIPT_ON_TRANSITION, (\w+)', t)
        if q: t = re.sub(r'(^%s::?[^\n]*\n)' % q.group(1), lambda z: z.group(1) + call, t, count=1, flags=re.M)
        else:
            t = t.replace('LumaraCity_MapScripts::\n', 'LumaraCity_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, LumaraCity_OnTransition\n', 1)
            t = t.replace('@ --- helix tower ---\n', '@ --- helix tower ---\nLumaraCity_OnTransition:\n' + call + '\tend\n\n', 1)
        open(p, 'w').write(t)
    return ids[0]


def hook_rest():
    entry = ''.join('''    {
        .metatileNum = METATILE_SilphCo_%s,
        .tileset = &gTileset_%s,
        .sound = DOOR_SOUND_SLIDING,
        .size = DOOR_SIZE_1x2,
        .tiles = sDoorAnimTiles_%s,
        .palettes = sDoorAnimPalettes_%s
    },
''' % q for q in (('ElevatorDoor', 'HelixTower', 'SilphCoElevator', 'SilphCoElevator'), ('ElevatorDoor', 'HelixOffice', 'SilphCoElevator', 'SilphCoElevator'), ('HideoutElevatorDoor', 'HelixLab', 'HideoutElevator', 'HideoutElevator')))
    old = '    {\n        .metatileNum = METATILE_SilphCo_ElevatorDoor,\n        .tileset = &gTileset_SilphCo,\n'
    put('src/field_door.c', old, entry + old, '&gTileset_HelixTower,')
    put('src/data/items.h', '            "A card-type door\\n"\n            "key used in Silph\\n"\n            "Co\'s office."),', '            "A black HELIX\\n"\n            "card. It fits a\\n"\n            "slot in a lift."),', '"A black HELIX\\n"')


# ================================================================ 6. checks and pictures
def check(name, m, h, closed=(), opened=(), start=None):
    """who can be reached; closed / opened = Door objects in the state to test"""
    col = np.array([[b for _, b in r_] for r_ in m.grid]); col = col.copy(); err = []
    for d, v in [(d, True) for d in closed] + [(d, False) for d in opened]: col[d.y:d.y + 2, d.x:d.x + 2] = v
    ppl = {(o['x'], o['y']): o for o in h['object_events'] if 'SPECIES' not in o['graphics_id']}
    W = [(w['x'], w['y']) for w in h['warp_events']]
    for (x, y), o in ppl.items():
        if y + 1 < m.h and m.base(x, y)[0][0] == 's' and h['id'][-4:] != 'ATOR': err.append('%s is half hidden by the lower wall edge %s' % (o['script'], (x, y)))
        if col[y, x]: err.append('%s stands on something %s' % (o['script'], (x, y)))
    seen, todo = set(), [start or W[0]]
    while todo:
        p = todo.pop()
        if p in seen: continue
        seen.add(p)
        if p in W and h['warp_events'][W.index(p)]['dest_map'] == h['id'] and p != (start or W[0]): todo.append(W[int(h['warp_events'][W.index(p)]['dest_warp_id'])]) 
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + i, p[1] + j)
            if 0 <= q[0] < m.w and 0 <= q[1] < m.h and not col[q[1], q[0]] and q not in ppl: todo.append(q)
    near = lambda x, y: any((x + i, y + j) in seen for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    counter = lambda x, y: (x, y + 2) in seen                   # talk over a counter
    for (x, y), o in ppl.items():
        if not near(x, y) and not counter(x, y): err.append('cannot reach %s %s' % (o['script'].split('_')[-1], (x, y)))
    for w in W:
        if w not in seen and not near(*w): err.append('cannot reach warp %s' % (w,))
    for s in h['bg_events']:
        if (s['x'], s['y']) not in seen and not near(s['x'], s['y']): err.append('cannot reach sign %s %s' % (s.get('script', s.get('item')), (s['x'], s['y'])))
        if s['type'] == 'hidden_item' and ((s['x'], s['y']) in ppl or col[s['y'], s['x']] and False): err.append('hidden item under someone')
    for c in h['coord_events']:
        if (c['x'], c['y']) not in seen: err.append('cannot reach trigger %s' % ((c['x'], c['y']),))
    return err


def puzzle(m, D, switches, start, goal):
    """2F: walk through every (place, shutter state); the goal must be reachable and the lift again from everywhere"""
    col = np.array([[b for _, b in r_] for r_ in m.grid])
    def free(q, gold):
        for k, d in D.items():
            if d.x <= q[0] < d.x + 2 and d.y <= q[1] < d.y + 2: return (k[0] == 'G') == gold
        return not col[q[1], q[0]]
    def reach(s):
        seen, todo = {}, [(s, 0)]
        while todo:
            c, n = todo.pop(0)
            if c in seen: continue
            seen[c] = n; p, g = c
            if p in switches: todo.append(((p, not g), n + 1))
            todo += [((q, g), n + 1) for q in ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1)) if free(q, g)]
        return seen
    a = reach((start, False)); out = []
    if not any(p == goal for p, _ in a): out.append('2F: the manager cannot be reached')
    out += ['2F: stuck at %s' % (c,) for c in a if c[0] in switches + [goal] and not any(p == start for p, _ in reach(c))]
    print('2F puzzle: %d steps to the manager' % min([n for (p, _), n in a.items() if p == goal] or [0]))
    return out


def script_check(names):
    """every label, constant and line length in our scripts"""
    err = []
    inc = ' '.join(open(p).read() for p in ('include/constants/flags.h', 'include/constants/flags_frlg.h', 'include/constants/flags_helix.h', 'include/constants/items.h', 'include/constants/songs.h', 'include/constants/opponents_frlg.h',
                   'include/constants/vars_frlg.h', 'include/constants/vars.h', 'include/constants/event_objects.h', 'include/constants/event_object_movement.h', 'include/constants/species.h', 'data/specials.inc'))
    words = set(re.findall(r'\w+', inc))
    data = open('data/event_scripts.s').read() + ''.join(open(os.path.join(r_, f)).read() for r_, _, fs in os.walk('data') for f in fs if f.endswith('.inc') and 'map_' not in f)
    labels = re.findall(r'^(\w+)::?', data, re.M); have = set(labels)
    for n in names:
        s = open('data/maps/%s/scripts.inc' % n).read(); j = open('data/maps/%s/map.json' % n).read()
        for l in re.findall(r'\.string "(.*?)"', s):
            v = re.sub(r'\\.|\$', '', l)
            if len(v) > 34: err.append('%s: %d letters: %s' % (n, len(v), v))
        for w in set(re.findall(r'\b(?:FLAG|ITEM|MUS|SE|TRAINER|VAR|MOVEMENT|OBJ)_\w+', s + j)) | {'SPECIES_' + x for x in re.findall(r'SPECIES_SHINY\((\w+)\)', j)}:
            if w not in words and w not in ('TRAINER_TYPE_NONE', 'TRAINER_TYPE_NORMAL', 'VAR_RESULT'): err.append('%s: unknown %s' % (n, w))
        for w in set(re.findall(r'\b(?:HelixTower|LumaraCity)_\w+_(?:EventScript|Text|Movement)_\w+|\bHelixTower_EventScript_\w+|\bLumaraCity_(?:EventScript|Text)_\w+', s + j)):
            if w not in have: err.append('%s: no label %s' % (n, w))
            elif labels.count(w) > 1: err.append('%s: label twice %s' % (n, w))
        for w in re.findall(r'special (\w+)|specialvar \w+, (\w+)', s):
            if (w[0] or w[1]) not in words: err.append('%s: no special %s' % (n, w))
    return err


PICS = {'LINK_RECEPTIONIST': 'link_receptionist', 'CLERK': 'clerk', 'GENTLEMAN_FRLG': 'gentleman_frlg', 'BEAUTY_FRLG': 'beauty_frlg', 'LITTLE_BOY_FRLG': 'little_boy_frlg', 'BALDING_MAN': 'balding_man', 'WORKER_M': 'worker_m',
        'ROCKET_M': 'rocket_m', 'ROCKET_F': 'rocket_f', 'ROCKER': 'rocker', 'SCIENTIST': 'scientist', 'WOMAN_2_FRLG': 'woman_2_frlg', 'MAN_3': 'man_3', 'HELIX_CODON': 'helix_codon', 'ITEM_BALL': '../misc/ball_poke'}


def sprite(o):
    g = o['graphics_id']; k = re.search(r'\((\w+)\)', g)
    if k:
        d = 'graphics/pokemon/%s/' % k.group(1).lower(); im = Image.open(d + 'overworld.png'); w = im.height
        pal = maptool.read_pal(d + 'overworld_shiny.pal')
    else:
        im = Image.open('graphics/object_events/pics/people/%s.png' % PICS[g[14:]]); w = 32 if 'CODON' in g else 16
        q = im.getpalette(); pal = [tuple(q[i * 3:i * 3 + 3]) for i in range(min(16, len(q) // 3))]
    f = {'UP': 1, 'LEFT': 2, 'RIGHT': 2}.get(o['movement_type'].split('_')[-1], 0) if not k and 'BALL' not in g else 0
    a = np.array(im.crop((f * w, 0, f * w + w, im.height))); out = np.zeros(a.shape + (4,), np.uint8)
    for i, c in enumerate(pal[:16]): out[a == i] = tuple(c) + (255 * (i > 0),)
    r_ = Image.fromarray(out)
    return r_.transpose(Image.FLIP_LEFT_RIGHT) if o['movement_type'].endswith('RIGHT') else r_


def picture(name, path, scale=2, marks=False, run=None, hide=()):
    """preview as in the game: ground, people, then everything that is drawn over people"""
    h = json.load(open('data/maps/%s/map.json' % name)); l = maptool.layouts()[h['layout']]
    r_ = maptool.Renderer(l); b = maptool.read_blocks(l)
    if run:                                                     # show the map after one of its scripts
        s = open('data/maps/%s/scripts.inc' % name).read(); s = s[s.index(run + '::'):]
        for x, y, v, c in re.findall(r'setmetatile (\d+), (\d+), 0x(\w+), (\d)', s[:s.index('\treturn')]): b[int(y)][int(x)] = int(v, 16) | int(c) << 10
    im = maptool.render(l, b); h['object_events'] = [o for o in h['object_events'] if o['flag'] not in hide]
    for o in sorted(h['object_events'], key=lambda o: o['y']):
        s = sprite(o); im.alpha_composite(s, (o['x'] * 16 + 8 - s.width // 2, o['y'] * 16 + 16 - s.height))
    for y, row in enumerate(b):
        for x, v in enumerate(row):
            t = v & 0x3ff; ts, i = (r_.p, t) if t < 640 else (r_.s, t - 640)
            if i < len(ts.attrs) and not ts.attrs[i] >> 29 & 3:
                for q in range(4):
                    e = ts.metatiles[i][4 + q]; im.alpha_composite(r_.tile_img(e & 0x3ff, e >> 12, e & 0x400, e & 0x800), (x * 16 + q % 2 * 8, y * 16 + q // 2 * 8))
    if marks:
        d = ImageDraw.Draw(im)
        for s in h['bg_events']: d.rectangle((s['x'] * 16 + 5, s['y'] * 16 + 5, s['x'] * 16 + 10, s['y'] * 16 + 10), outline='magenta' if s['type'] == 'hidden_item' else 'cyan', width=2)
        for s in h['warp_events'] + h['coord_events']: d.rectangle((s['x'] * 16 + 1, s['y'] * 16 + 1, s['x'] * 16 + 14, s['y'] * 16 + 14), outline='lime')
    im.convert('RGB').resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)


FLOORS = [('HelixTower_1F', lobby, 'HelixTower', map_1f), ('HelixTower_2F', sales, 'HelixOffice', map_2f), ('HelixTower_3F', colour, 'HelixOffice', map_3f),
          ('HelixTower_4F', executive, 'HelixTower', map_4f), ('HelixTower_B4F', hidden_lab, 'HelixLab', map_lab), ('HelixTower_Elevator', lift, 'HelixTower', map_lift)]


def main():
    make_art(); _swap()
    fl = {n: f() for n, f, *_ in FLOORS}
    build_sets(fl.values()); maptool.TILESET_DIRS.clear()
    hook_flags(); door = hook_city(); hook_rest()
    maps, after = {}, 'LumaraCity_House2'
    for n, _, look_, people in FLOORS:
        save_layout(n, LID(n), fl[n], look_)
        M = people(fl[n])
        if n == 'HelixTower_1F': M.warps[0]['dest_warp_id'] = str(door)
        maps[n] = M.save(after); after = n
    err = []
    for n, m in fl.items():
        cases = [()]
        D = getattr(m, 'D', {})
        if n == 'HelixTower_2F':
            err += [n + ': ' + e for e in check(n, m, maps[n], [], D.values())] + puzzle(m, D, [(7, 11), (12, 3)], (30, 3), (15, 13))
        elif n == 'HelixTower_B4F':
            shut = check(n, m, maps[n], [D['L']])
            assert any('Codon' in e for e in shut), 'gate does nothing'
            if any('Switch' in e or 'Lever' in e for e in shut): err.append('lab: switch behind its own gate')
            err += [n + ': ' + e for e in check(n, m, maps[n], [], [D['L']])]
        else: err += [n + ': ' + e for e in check(n, m, maps[n])]
    err += script_check(list(maps) + ['LumaraCity'])
    print('ALL OK' if not err else '\n'.join(err))
    if 'pictures' in sys.argv:
        D_ = sys.argv[-1]
        picture('HelixTower_2F', D_ + '/state_2F_gold.png', run='HelixTower_2F_EventScript_GoldOpen')
        picture('HelixTower_B4F', D_ + '/state_B4F_open.png', run='HelixTower_B4F_EventScript_CagesOpen', hide=('FLAG_HELIX_TOWER_FREED_CAGES',))
        for n in maps: picture(n, '%s/final_%s.png' % (sys.argv[-1], n)); picture(n, '%s/marks_%s.png' % (sys.argv[-1], n), marks=True)


if __name__ == '__main__': main()
