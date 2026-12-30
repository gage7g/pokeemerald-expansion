"""Reference maps drawn by the tile artists (FRLG maps redrawn with the Gen 4 tiles) + renderer."""
import json, os, collections
import numpy as np
from PIL import Image, ImageDraw
import ikpack
D = ikpack.ROOT
MAPS = json.load(open(D + '/maps.json'))
# secondary tile set numbers in the pack
SECS = {1: 'PalletTown', 2: 'ViridianCity', 3: 'PewterCity', 4: 'CeruleanCity', 5: 'LavenderTown', 6: 'VermilionCity', 7: 'CeladonCity',
        8: 'FuchsiaCity', 9: 'CinnabarIsland', 10: 'IndigoPlateau', 11: 'SaffronCity', 38: 'SeafoamIslands', 58: 'BerryForest', 61: 'SeviiIslands123'}
SECS.update({97: 'TidemarkPoint', 98: 'Nightfall', 99: 'NightRooms'})       # our own sets, made by night_tiles.py (gym 8)
NUM = {'gTileset_' + v: k for k, v in SECS.items()}
P = ikpack.TS(0)
_s, _img = {}, {}


def sec(n):
    if n not in _s:
        if n in (97, 98, 99):                          # 97: set 61 with the lighthouse, made by lighthouse.py
            import night_tiles
            _s[n] = night_tiles.GameSet('g4_' + SECS[n].lower(), plain=n == 97)
            return _s[n]
        _s[n] = ikpack.TS(n)
    return _s[n]


def names():
    return {k[7:]: NUM.get(v['sec']) for k, v in MAPS.items()}


def blocks(k):
    v = MAPS['LAYOUT_' + k]
    return np.fromfile('%s/maps/LAYOUT_%s.bin' % (D, k), dtype='<u2').reshape(v['h'], v['w']).astype(int)


def tile_img(t, n, recolor=None):
    key = (t, n if t >= 640 or True else 0, recolor.__name__ if recolor else None)
    if key not in _img:
        s = sec(n)
        pals = P.pals[:7] + s.pals[7:13]
        if recolor:
            pals = [[recolor(i, j, c) for j, c in enumerate(p)] for i, p in enumerate(pals)]
        _img[key] = ikpack.metatile_img(P, s, t, pals) if t < 640 or t - 640 < s.count else Image.new('RGB', (16, 16), (255, 0, 255))
    return _img[key]


def render(b, n, recolor=None, coords=False, ids=False, scale=1):
    b = np.asarray(b)
    h, w = b.shape
    out = Image.new('RGB', (w * 16, h * 16))
    for y in range(h):
        for x in range(w):
            out.paste(tile_img(int(b[y, x]) & 0x3ff, n, recolor), (x * 16, y * 16))
    if scale != 1 or ids:
        scale = max(scale, 2) if ids else scale
        out = out.resize((w * 16 * scale, h * 16 * scale), Image.NEAREST)
    d = ImageDraw.Draw(out)
    c = 16 * scale
    if ids:
        for y in range(h):
            for x in range(w):
                d.text((x * c + 1, y * c), '%x' % (int(b[y, x]) & 0x3ff), fill=(255, 0, 0))
    if coords:
        for x in range(0, w, 5):
            d.line([(x * c, 0), (x * c, h * c)], fill=(255, 0, 255)); d.text((x * c + 1, 1), str(x), fill=(255, 255, 0))
        for y in range(0, h, 5):
            d.line([(0, y * c), (w * c, y * c)], fill=(255, 0, 255)); d.text((1, y * c + 1), str(y), fill=(255, 255, 0))
    return out


# usual collision/elevation of each metatile, per secondary set (0 = primary tiles)
VAL = {}
def _vals():
    cnt = collections.defaultdict(collections.Counter)
    for k, v in MAPS.items():
        n = NUM.get(v['sec'])
        for val, c in zip(*np.unique(blocks(k[7:]), return_counts=True)):
            t = int(val) & 0x3ff
            if t < 640:
                cnt[(0, t)][int(val)] += int(c)
            elif n:
                cnt[(n, t)][int(val)] += int(c)
    for key, c in cnt.items():
        VAL[key] = c.most_common(1)[0][0]
_vals()


def full(t, n):
    return VAL.get((0 if t < 640 else n, t), t | 0x400)
