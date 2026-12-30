#!/usr/bin/env python3
"""The three starters in Professor Almond's lab. THIS TABLE IS THE ONLY PLACE TO CHANGE THEM.
Run from the repo root (safe to run again):  python3 dev_scripts/gen4/starters.py
It writes include/constants/starters.h (used by the lab, the mega stone gift, src/starter_choose.c and the credits),
the lab texts with their names, and their big pictures for the credits. Then build. Rival Tyler always has Froakie.
Order = VAR_STARTER_MON: 0 grass, 1 fire, 2 water."""
import re, sys
sys.path.insert(0, 'dev_scripts/maps')
from PIL import Image
import shmap

#  slot     species     last form     its Mega Stone     what Almond says about it (one box, 2 lines)
STARTERS = [
    ('GRASS', 'CHESPIN',  'CHESNAUGHT', 'CHESNAUGHTITE', "Tough shell, soft heart. It/stands in front of its friends."),
    ('FIRE',  'FENNEKIN', 'DELPHOX',    'DELPHOXITE',    "It eats twigs like snacks. Mind/the hot air from those ears!"),
    ('WATER', 'MUDKIP',   'SWAMPERT',   'SWAMPERTITE',   "That fin feels every wave. It/knew you were coming."),
]
RIVAL = ('FROAKIE', 'GRENINJA')
LAB = 'data/maps/PalletTown_ProfessorOaksLab_Frlg/scripts.inc'


def header():
    t = ('#ifndef GUARD_CONSTANTS_STARTERS_H\n#define GUARD_CONSTANTS_STARTERS_H\n\n'
         '// Made by dev_scripts/gen4/starters.py: change the table there and run it. Used by C and by scripts.\n'
         '// VAR_STARTER_MON: 0 = grass, 1 = fire, 2 = water.\n')
    for slot, sp, last, stone, _ in STARTERS:
        t += '\n#define STARTER_%s        SPECIES_%s\n#define STARTER_%s_FINAL  SPECIES_%s\n#define STARTER_%s_STONE  ITEM_%s\n' % (slot, sp, slot, last, slot, stone)
    t += '\n#define STARTER_RIVAL        SPECIES_%s\n#define STARTER_RIVAL_FINAL  SPECIES_%s\n\n#endif // GUARD_CONSTANTS_STARTERS_H\n' % RIVAL
    open('include/constants/starters.h', 'w').write(t)


def texts():
    g, f, w = (s[1] for s in STARTERS)
    new = {'OakThreeMonsChooseOne': "ALMOND: Settle down, {RIVAL}./You're both here now.|{PLAYER}, today you get your very/first POKéMON!|"
                                    "See the three POKé BALLS on the/table? There is a POKéMON in each.|%s, %s and/%s.|You can have one./Go on, choose!" % (g, f, w),
           'OakWhichOneWillYouChoose': "ALMOND: %s, %s or/%s.|Take your time, {PLAYER}. Which one/will be your partner?" % (g, f, w)}
    for slot, sp, _, _, line in STARTERS:
        new['OakChoosing' + slot.title()] = "ALMOND: Ah, %s!|%s|So, {PLAYER}, you want the %s/POKéMON, %s?" % (sp, line, slot, sp)
    t = open(LAB, encoding='utf-8').read()
    for k, v in new.items():
        t, n = re.subn(r'(PalletTown_ProfessorOaksLab_Text_%s::\n)(?:\t\.string "[^\n]*"\n)+' % k, lambda m: m[1] + shmap.s_(v) + '\n', t)
        assert n == 1, k
    open(LAB, 'w', encoding='utf-8').write(t)


def epx(im):                                            # doubles a picture without new colors
    w, h = im.size; s = im.load(); o = Image.new('P', (w * 2, h * 2)); d = o.load()
    g = lambda x, y: s[min(max(x, 0), w - 1), min(max(y, 0), h - 1)]
    for y in range(h):
        for x in range(w):
            p, a, b, c, e = s[x, y], g(x, y - 1), g(x + 1, y), g(x - 1, y), g(x, y + 1)
            d[2*x, 2*y] = a if c == a and c != e and a != b else p
            d[2*x+1, 2*y] = b if a == b and a != c and b != e else p
            d[2*x, 2*y+1] = c if e == c and e != b and c != a else p
            d[2*x+1, 2*y+1] = e if b == e and b != a and e != c else p
    return o


def credits_pictures():
    """80x80 and 96x96 steps of the zoom in src/credits_frlg.c, made from the normal front picture (same palette)."""
    for slot, sp in [(s[0], s[2]) for s in STARTERS] + [('RIVAL', RIVAL[1])]:
        src = Image.open('graphics/pokemon/%s/anim_front.png' % sp.lower()); pal = src.getpalette()
        big = epx(epx(src.crop((0, 0, 64, 64))))
        for i, n in ((1, 80), (2, 96)):
            o = Image.new('P', (n, n)); o.putpalette(pal[:48]); d, b = o.load(), big.load()
            for y in range(n):
                for x in range(n): d[x, y] = b[int((x + .5) * 256 / n), int((y + .5) * 256 / n)]
            o.save('graphics/credits_frlg/starter_%s_%d.png' % (slot.lower(), i), bits=4)


if __name__ == '__main__':
    header(); texts(); credits_pictures()
    print('starters:', ', '.join(s[1].title() for s in STARTERS))
