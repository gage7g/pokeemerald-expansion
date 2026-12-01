#!/usr/bin/env python3
"""Shining Helix: checks a layout against the real FRLG maps. Every pair of neighboring
metatiles (above/below and left/right) that involves a tree, ledge or shore tile must
also appear somewhere in the game's own maps; anything else is reported as a mistake.
Usage: validate.py LAYOUT_ID [--png out.png]   (run from the repo root)"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import maptool as m

GRASS = {0x08, 0x09, 0x10, 0x11, 0x01, 0x04}   # grass looks (tufts, flowers) are interchangeable
def norm(t):
    return 0x08 if t in GRASS else t

WATCH = set(range(0x0a, 0x30)) | {0x87, 0x97, 0xb0, 0xb1, 0xc0, 0xc1, 0x89} | set(range(0x10c, 0x130)) | set(range(0x1d5, 0x1ec))

def pairs():
    V, H = set(), set()
    for lay in m.layouts().values():
        if lay.get('primary_tileset') != 'gTileset_General_Frlg' or lay.get('layout_version') != 'frlg':
            continue
        if 'TIDEMARK' in lay['id']:      # our own maps are what we are checking
            continue
        try:
            b = m.read_blocks(lay)
        except Exception:
            continue
        for y in range(len(b)):
            for x in range(len(b[0])):
                t = norm(b[y][x] & 0x3FF)
                if y + 1 < len(b):
                    V.add((t, norm(b[y + 1][x] & 0x3FF)))
                if x + 1 < len(b[0]):
                    H.add((t, norm(b[y][x + 1] & 0x3FF)))
    return V, H

def check(lay, V, H):
    b = m.read_blocks(lay)
    bad = []
    for y in range(len(b)):
        for x in range(len(b[0])):
            t = norm(b[y][x] & 0x3FF)
            if y + 1 < len(b):
                u = norm(b[y + 1][x] & 0x3FF)
                if (t in WATCH or u in WATCH) and (t, u) not in V:
                    bad.append((x, y, 'below', t, u))
            if x + 1 < len(b[0]):
                u = norm(b[y][x + 1] & 0x3FF)
                if (t in WATCH or u in WATCH) and (t, u) not in H:
                    bad.append((x, y, 'right', t, u))
    return bad

if __name__ == '__main__':
    V, H = pairs()
    lay = m.layouts()[sys.argv[1]]
    bad = check(lay, V, H)
    for x, y, d, t, u in bad:
        print('(%d,%d) %s: %x then %x never happens in FRLG' % (x, y, d, t, u))
    print(len(bad), 'problems')
    if '--png' in sys.argv:
        from PIL import ImageDraw
        img = m.render(lay)
        dr = ImageDraw.Draw(img)
        for x, y, d, t, u in bad:
            dr.rectangle((x * 16, y * 16, x * 16 + 15, y * 16 + 15), outline=(255, 0, 0, 255), width=2)
        img.save(sys.argv[-1])
