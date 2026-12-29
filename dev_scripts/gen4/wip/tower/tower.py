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
        if pal == self.fp and q < 4 and set(np.unique(px)) <= {self.dk, self.md, self.lt}:
            L = self.lit[q]
            sh = (px == self.dk) | ((px == self.md) & (L == self.lt))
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
    m.art('pad_o', 5, 20)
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


def hidden_lab():
    m = Floor(43, 36, LAB)
    m.room(2, 27, 10, 33)                                       # lift room
    m.room(11, 30, 13, 31)
    m.room(14, 17, 29, 33)                                      # tank hall
    m.room(2, 14, 10, 22); m.room(11, 19, 13, 20)               # cages
    m.room(33, 15, 40, 32); m.room(30, 24, 32, 25)              # servers
    m.room(20, 13, 23, 16)                                      # way north, laser gate in its middle
    m.room(9, 3, 34, 11); m.room(21, 12, 22, 14)
    m.wall(20, 13, 20, 14); m.wall(23, 13, 23, 14)
    m.wall(9, 3, 11, 4); m.wall(32, 3, 34, 4); m.wall(9, 10, 12, 11); m.wall(31, 10, 34, 11)
    m.wall(14, 17, 15, 18); m.wall(28, 17, 29, 18); m.wall(14, 32, 17, 33); m.wall(38, 15, 40, 16); m.wall(2, 22, 3, 22); m.wall(33, 31, 34, 32)
    m.D = {'L': Door(m, 21, 13, 'barrier', True)}
    # lift room
    elevator(m, 5, 25, lab=True); m.art('heal', 8, 27); m.tile(3, 25, 0x28b); m.tile(3, 26, 0x293)
    m.stamp('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, 10, 32 - 1); m.plant(2, 32) ; m.stamp('ROCKET_HIDEOUT_B4F', 21, 13, 22, 15, 2, 28)
    # tank hall
    for x in (16, 19, 23, 26): m.art({16: 'tank_g', 19: 'tank_v', 23: 'tank_v0', 26: 'tank_g2'}[x], x, 20)
    for x in (16, 19, 23, 26): m.art({16: 'tank_v', 19: 'tank_g2', 23: 'tank_g', 26: 'tank_v0'}[x], x, 26)
    for y in range(18, 32):
        for x in (21, 22): m.piece('grate', 0, 0, x, y)
    for x in range(16, 28):
        if x not in (21, 22): m.piece('hazard', 0, 0, x, 24)
    m.art('server', 17, 15 + 1) if False else None
    m.art('screen', 16, 15, wall=True); m.art('screen', 24, 15, wall=True)
    # cages
    m.art('cage', 3, 15); m.art('cage', 7, 15); m.art('cage', 7, 20 - 1) if False else m.art('cage', 4, 19)
    m.tile(6, 12, 0x28a); m.tile(6, 13, 0x292); m.stamp('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, 10, 21 - 1) if False else None
    # server room
    for x in (33, 34, 35, 36): m.art('server', x, 14) if False else None
    for y in (18, 22, 28):
        for x in (36, 37, 38): m.art('server', x, y)
    m.stamp('ROCKET_HIDEOUT_B4F', 5, 21, 7, 24, 37, 24 - 0) if False else None
    m.stamp('ROCKET_HIDEOUT_B4F', 5, 19, 7, 20, 34, 14)
    # core chamber
    m.art('core', 20, 3); m.art('shard', 15, 5); m.art('shard', 27, 5) if False else m.art('tank_v0', 27, 5)
    m.art('screen', 13, 1, wall=True); m.art('screen', 25, 1, wall=True)
    m.stamp('ROCKET_HIDEOUT_B4F', 1, 18, 3, 20, 29 + 1, 1 + 2 - 0) if False else None
    for x in (9, 10): m.art('server', x, 5)
    for x in (33, 34): m.art('server', x, 5)
    for x in range(19, 25): m.piece('hazard', 0, 0, x, 8)
    for y in (9, 10, 11, 12):
        for x in (21, 22): m.piece('grate', 0, 0, x, y)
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


FLOORS = [('HelixTower_1F', lobby, 'HelixTower'), ('HelixTower_2F', sales, 'HelixOffice'), ('HelixTower_3F', colour, 'HelixOffice'), ('HelixTower_4F', executive, 'HelixTower'), ('HelixTower_B4F', hidden_lab, 'HelixLab'), ('HelixTower_Elevator', lift, 'HelixTower')]
LID = lambda n: 'LAYOUT_' + re.sub(r'(?<=[a-z])(?=[A-Z])', '_', n).upper()


if __name__ == '__main__':
    make_art(); _swap()
    fl = {n: f() for n, f, _ in FLOORS}
    build_sets(fl.values())
    maptool.TILESET_DIRS.clear()
    for n, f, look_ in FLOORS:
        save_layout(n, LID(n), fl[n], look_)
        im = maptool.render(maptool.layouts()[LID(n)]); im.resize((im.width * 2, im.height * 2), Image.NEAREST).save('/tmp/tower/%s.png' % n)
