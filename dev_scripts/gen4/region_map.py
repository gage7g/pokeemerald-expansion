"""The region map of Marea (Town Map, FLY, Pokedex areas). Original pixel drawing, made from the table below.
Run from the repo root, safe to run again:  python3 dev_scripts/gen4/region_map.py [preview.png]
It writes the two map pictures (graphics/pokenav/region_map/map_kanto.*, graphics/pokedex/region_map_kanto.*), the grid that
names the squares (src/data/region_map/region_map_layout_kanto.h) and the place of each name in region_map_sections.json.
The screen is a grid of 28 x 15 squares of 8 x 8 pixels; square (0, 0) starts at pixel (8, 16)."""
import json, math, re, sys
import numpy as np
from PIL import Image, ImageDraw
GW, GH, W, H = 28, 15, 240, 160
#  map section          x   y  w  h   kind        (the arrangement is the one of region_picture.py)
PLACES = [
    ('PALLET_TOWN',       5, 12, 1, 1, 'town'),     # Tidemark
    ('ROUTE_1',           5, 10, 1, 2, 'road'),
    ('VIRIDIAN_FOREST',   3, 10, 2, 2, 'area'),     # Tidemark Woods
    ('ROUTE_2',           3, 12, 2, 1, 'road'),     # Tidemark Point
    ('VIRIDIAN_CITY',     2,  6, 1, 1, 'town'),     # Duskmurk
    ('ROUTE_3',           1,  3, 2, 3, 'area'),     # Duskmurk Marsh
    ('MT_MOON',           3,  3, 1, 1, 'cave'),     # Gloamreach Tunnel
    ('ROUTE_4',           4,  2, 2, 3, 'area'),     # Hollowed Canyon
    ('PEWTER_CITY',      24,  7, 1, 1, 'town'),     # Glacia
    ('ROUTE_5',          24,  4, 1, 3, 'road'),     # Frostbite Route
    ('ROCK_TUNNEL',      24,  3, 1, 1, 'cave'),     # Frostbite Cavern
    ('CERULEAN_CITY',    22, 11, 1, 1, 'town'),     # Dune Scar
    ('ROUTE_6',          23, 10, 3, 2, 'area'),     # Dune Scar Desert
    ('POKEMON_TOWER',    26, 10, 1, 1, 'cave'),     # Aegis Ruins
    ('CELADON_CITY',     12,  7, 1, 1, 'town'),     # Lumara
    ('INDIGO_PLATEAU',   11,  6, 1, 1, 'cave'),     # Old Victory Road
    ('ROUTE_7',          12,  4, 1, 3, 'road'),     # Lumara North Road
    ('SAFFRON_CITY',     12,  3, 1, 1, 'town'),     # Cloud Ridge
    ('ROUTE_8',          13,  7, 5, 1, 'road'),     # Lumara East Road
    ('FUCHSIA_CITY',     18,  7, 1, 1, 'town'),     # Drakeshire
    ('ROUTE_11',         18,  8, 1, 3, 'road'),     # Dusk Road
    ('DIGLETTS_CAVE',    16, 10, 2, 1, 'cave'),     # Harbor Tunnel
    ('VERMILION_CITY',   15, 10, 1, 1, 'town'),     # Noxlight
    ('CINNABAR_ISLAND',  18,  4, 1, 1, 'town'),     # Magmaw
    ('SEAFOAM_ISLANDS',  17,  4, 1, 1, 'cave'),     # Pyro Cave
    ('KANTO_VICTORY_ROAD', 18, 3, 1, 1, 'cave'),    # the new Victory Road
    ('POKEMON_LEAGUE',   19,  3, 1, 1, 'town'),     # Marea League
]
OFF = {'OUTCAST_ISLAND': (0, 14), 'BIRTH_ISLAND_FRLG': (0, 0)}            # Test Island and the opening: not on the map
C = lambda x, y: (x * 8 + 12, y * 8 + 20)                                 # middle of a square
PAL = {k: tuple(int(v[i:i + 2], 16) for i in (0, 2, 4)) for k, v in dict(
    key='ff00ff', sea='3a8cd8', sea2='4498e0', shal='6cbcec', foam='c4ecf8', edge='24507c', sand='f4e0a0', sand2='dcbc78',
    grass='7cc858', grass2='94d868', grassd='489040', wood='3c8c48', woodd='286840', bog='64886c', bog2='78a07c', bogd='405c58',
    red='d08058', red2='e49c6c', redd='985040', snow='e4f0fc', snow2='fcfcfc', snowd='a4bcdc', dune='ecc868', dune2='f8dc88', duned='c09048',
    rock='a8a498', rock2='c8c4b4', rockd='706c68', gold='e0a048', gold2='f0bc60', goldd='b06c30', nox='7470a0', nox2='8c88b8', noxd='484470',
    ash='685858', ash2='807070', ashd='403438', lava='f87030', lava2='fcd048', road='f8f0d0', roadd='907858', black='282830', white='fefefe',
    town='e84038', townd='982028', cave='383848').items()}
NAMES = list(PAL); assert len(NAMES) <= 48, len(NAMES)
I = {k: i for i, k in enumerate(NAMES)}
# islands: (outline in pixels, biome centers (x, y, light color name))
LANDS = [
    ([(30, 94), (42, 91), (58, 95), (64, 108), (62, 122), (52, 129), (36, 129), (27, 121), (26, 106)], [(44, 108, 'grass')]),
    ([(14, 42), (24, 36), (36, 38), (44, 30), (58, 30), (65, 42), (62, 58), (50, 64), (40, 62), (38, 76), (26, 82), (15, 74), (11, 58)], [(22, 58, 'bog'), (53, 46, 'red')]),
    ([(198, 40), (212, 36), (222, 46), (224, 64), (220, 82), (206, 88), (192, 82), (188, 66), (190, 50)], [(206, 62, 'snow')]),
    ([(182, 104), (194, 94), (212, 91), (228, 97), (233, 110), (226, 121), (206, 125), (188, 122), (180, 114)], [(206, 108, 'dune')]),
    ([(96, 36), (112, 32), (124, 40), (126, 56), (134, 66), (150, 68), (166, 67), (175, 80), (174, 100), (164, 112), (146, 114), (126, 113), (118, 104), (116, 94), (98, 92), (86, 84), (84, 66), (90, 48)],
     [(108, 42, 'rock'), (106, 76, 'grass'), (134, 78, 'grass'), (160, 78, 'gold'), (136, 102, 'nox'), (160, 104, 'nox')]),
    ([(146, 32), (158, 26), (170, 32), (175, 44), (170, 57), (156, 61), (143, 55), (139, 42)], [(157, 44, 'ash')]),
]


def smooth(pts):                                                          # rounder outline (Chaikin)
    for _ in range(3): pts = [q for a, b in zip(pts, pts[1:] + pts[:1]) for q in (((3 * a[0] + b[0]) / 4, (3 * a[1] + b[1]) / 4), ((a[0] + 3 * b[0]) / 4, (a[1] + 3 * b[1]) / 4))]
    return pts


def noise(seed, n):
    a = Image.fromarray((np.random.default_rng(seed).random((H // n + 2, W // n + 2)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)
    return np.asarray(a, float) / 255 - .5


def near(m, d):
    """everything closer than d pixels to the mask"""
    o = np.zeros_like(m); r = int(d)
    for y in range(-r, r + 1):
        for x in range(-r, r + 1):
            if x * x + y * y <= d * d + .5: o |= np.roll(np.roll(m, y, 0), x, 1)
    return o


def draw():
    o = np.full((H, W), I['sea'], 'uint8'); yy, xx = np.mgrid[:H, :W]
    o[((yy % 16 == 3) & (xx % 16 >= 2) & (xx % 16 < 6)) | ((yy % 16 == 11) & (xx % 16 >= 10) & (xx % 16 < 14))] = I['sea2']
    wx, wy = noise(21, 6), noise(34, 6); land = np.zeros((H, W), bool); wob, tone = noise(3, 9), noise(8, 7); biome = np.zeros((H, W), 'uint8'); kinds = ['grass']
    for pts, cen in LANDS:
        im = Image.new('L', (W * 4, H * 4)); ImageDraw.Draw(im).polygon([(x * 4, y * 4) for x, y in smooth(pts)], fill=255)
        m = np.asarray(im.resize((W, H), Image.BOX)) > 127
        m = m[(yy + wy * 6.5).round().astype(int).clip(0, H - 1), (xx + wx * 6.5).round().astype(int).clip(0, W - 1)]; land |= m      # a ragged coast
        d = np.stack([np.hypot(xx - x, yy - y) + wob * 14 for x, y, _ in cen]).argmin(0)
        for i, (_, _, k) in enumerate(cen):
            if k not in kinds: kinds.append(k)
            biome[m & (d == i)] = kinds.index(k)
    o[near(land, 9) & (o == I['sea2'])] = I['sea']; o[near(land, 4)] = I['shal']; o[near(land, 1.5)] = I['foam']
    o[land] = I['grass']
    for i, k in enumerate(kinds):
        m = land & (biome == i); o[m] = I[k]; o[m & (tone > .12)] = I[k + '2']
    below = lambda n: np.roll(~land, -n, 0)                               # a little cliff along the south coast, light in the north
    sandy = np.isin(biome, [kinds.index(k) for k in ('grass', 'dune')])
    o[land & (near(~land, 1))] = [I['sand']]
    for i, k in enumerate(kinds):
        m = land & (biome == i) & ~sandy
        o[m & near(~land, 1)] = I[k + '2']; o[m & (below(1) | below(2))] = I[k + 'd']
    o[land & sandy & below(1)] = I['sand2']
    o[~land & np.roll(land, 1, 0)] = I['edge']
    im = Image.fromarray(o); im.putpalette(sum(map(list, PAL.values()), []) + [0] * (768 - 3 * len(PAL))); d = ImageDraw.Draw(im)
    def px(x, y, rows, **c):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != '.': im.putpixel((x + i, y + j), I[c[ch]])
    tree = lambda x, y, a='wood', b='woodd': px(x, y, ('.aa.', 'aaab', 'aabb', '.bb.'), a=a, b=b)
    pine = lambda x, y: px(x, y, ('..a..', '.aab.', '.aab.', 'aaabb', '..b..'), a='snowd', b='edge')
    hill = lambda x, y, a, b, t=None: px(x, y, ('...t....', '..ttb...', '.aaabb..', 'aaaabbb.', 'aaaaabbb'), a=a, b=b, t=t or a)
    for x, y in ((33, 97), (38, 95), (43, 97), (35, 102), (40, 101), (45, 103), (32, 107), (38, 108), (43, 110)): tree(x, y)
    for x, y in ((17, 44), (24, 42), (29, 47), (16, 52), (24, 53), (18, 61), (30, 57)): tree(x, y, 'bogd', 'woodd')
    for x, y in ((21, 48), (26, 61), (17, 57)): px(x, y, ('.aaaa.', 'abbbba', '.aaaa.'), a='edge', b='sea2')      # pools
    for x, y in ((43, 34), (53, 38), (45, 48)): hill(x, y, 'red2', 'redd')
    for x, y in ((193, 47), (211, 44), (212, 55)): hill(x, y, 'snowd', 'edge', 'white')
    for x, y in ((193, 60), (196, 69), (212, 67), (215, 74)): pine(x, y)
    for x, y in ((196, 101), (206, 103), (216, 110), (207, 114), (197, 112)): px(x, y, ('..aaa..', 'aab.baa', '.......'), a='duned', b='dune2')
    for x, y in ((92, 46), (112, 36), (113, 48), (93, 57)): hill(x, y, 'rock2', 'rockd')
    for x, y in ((90, 76), (96, 84), (114, 62), (119, 70), (126, 72), (131, 84), (121, 86), (142, 84)): tree(x, y)
    for x, y in ((163, 69), (169, 78), (164, 88), (154, 86), (147, 71)): tree(x, y, 'goldd', 'redd')
    px(136, 76, ('.aaaaaa.', 'abbbbbba', '.aabbba.', '...aaa..'), a='shal', b='sea2')                                # the lake of the East Road
    px(146, 35, ('.......llll.......', '......albbla......', '.....aallllba.....', '....aaaalabbbb....', '...aaaaallabbbb...', '..aaaaaaalabbbbb..'), a='ash2', b='ashd', l='lava')
    for x, y in ((168, 50), (150, 55)): px(x, y, ('lk', 'kl'), l='lava', k='lava2')
    # roads and markers
    at = {n: (x, y, w, h, k) for n, x, y, w, h, k in PLACES}
    def line(*cells):
        p = [C(*c) for c in cells]
        for col, wd in (('roadd', 4), ('road', 2)):
            for a, b in zip(p, p[1:]): d.rectangle((min(a[0], b[0]) - wd // 2, min(a[1], b[1]) - wd // 2, max(a[0], b[0]) + wd // 2 - 1, max(a[1], b[1]) + wd // 2 - 1), fill=I[col])
    line((5, 12), (5, 10)); line((3, 12), (5, 12)); line((3, 10), (5, 10)); line((3, 10), (3, 12)); line((2, 6), (2, 3), (3, 3), (4, 3), (5, 3)); line((5, 3), (5, 2))
    line((24, 7), (24, 3)); line((22, 11), (25, 11), (25, 10), (26, 10)); line((12, 3), (12, 7), (18, 7), (18, 10), (15, 10)); line((11, 6), (11, 7), (12, 7)); line((17, 4), (18, 4), (18, 3), (19, 3))
    for n, x, y, w, h, k in PLACES:
        cx, cy = C(x + (w - 1) / 2, y + (h - 1) / 2); cx, cy = int(cx), int(cy)
        if k == 'town': px(cx - 4, cy - 4, ('.kkkkkk.', 'kwwwwwwk', 'kwrrrrwk', 'kwrrrrwk', 'kwrrrrwk', 'kwrrrrwk', 'kwwwwwwk', '.kkkkkk.'), k='black', w='white', r='town')
        if k == 'cave':
            for i in range(w): px(cx - 4 * w + 8 * i + 1, cy - 3, ('.kkkk.', 'kssssk', 'ksccsk', 'kcccck', 'kkkkkk'), k='black', s='rock2', c='cave')
    px(38, 120, ('.r.', 'kwk', '.w.', '.r.', '.w.', 'www'), r='town', w='white', k='lava2')                           # the lighthouse on Tidemark Point
    return im


def fewer(tiles, grid, n):
    """join the tiles that differ least"""
    T = np.array([np.frombuffer(t, 'uint8') for t in tiles]); rgb = np.array(list(PAL.values()), float)[T]; use = np.bincount(grid, minlength=len(T)); live = list(range(len(T)))
    D = np.array([((rgb - t) ** 2).sum((1, 2)) for t in rgb]); np.fill_diagonal(D, 1e18); to = list(range(len(T)))
    while len(live) > n:
        a, b = np.unravel_index(D.argmin(), D.shape); a, b = (a, b) if (use[a], b) >= (use[b], a) else (b, a)
        if b == 0: a, b = b, a
        use[a] += use[b]; D[b] = 1e18; D[:, b] = 1e18; live.remove(b); to = [a if t == b else t for t in to]
    new = {o: i for i, o in enumerate(live)}; return [tiles[i] for i in live], [new[to[g]] for g in grid]


def write(im, shift, png, tmap, pal, wide):
    """cut into 8x8 tiles; wide: 64 x 64 bytes (affine), else 32 x 32 two-byte entries"""
    a = np.asarray(im); a = np.roll(a, shift, 0) if shift else a
    if shift: a = a.copy(); a[:shift] = a[shift:2 * shift][::-1]
    tiles, grid = [], []; fill = a[152:160, 232:240].tobytes()
    tiles.append(fill)
    for y in range(20):
        for x in range(30):
            t = a[y * 8:y * 8 + 8, x * 8:x * 8 + 8].tobytes()
            if t not in tiles: tiles.append(t)
            grid.append(tiles.index(t))
    if len(tiles) > 232: tiles, grid = fewer(tiles, grid, 232)
    assert len(tiles) <= 232, 'too many different tiles: %d' % len(tiles)
    n = 64 if wide else 32; m = np.zeros((n, n), 'u1' if wide else '<u2')
    for i, t in enumerate(grid): m[i // 30, i % 30] = t
    open(tmap, 'wb').write(m.tobytes())
    h = (len(tiles) + 15) // 16 * 8; s = np.zeros((h, 128), 'uint8')
    for i, t in enumerate(tiles): s[i // 16 * 8:i // 16 * 8 + 8, i % 16 * 8:i % 16 * 8 + 8] = np.frombuffer(t, 'uint8').reshape(8, 8)
    cols = list(PAL.values()) + [(0, 0, 0)] * (48 - len(PAL))
    full = [(0, 0, 0)] * 112 + cols + [(0, 0, 0)] * 96                    # the map uses background palettes 7, 8, 9
    p = Image.fromarray((s + 112).astype('uint8')); p.putpalette(sum(map(list, full), [])); p.save(png)
    open(pal, 'w', newline='').write('JASC-PAL\r\n0100\r\n48\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))
    if not shift:
        v = np.zeros((H, W), 'uint8')
        for i, t in enumerate(grid): v[i // 30 * 8:i // 30 * 8 + 8, i % 30 * 8:i % 30 * 8 + 8] = np.frombuffer(tiles[t], 'uint8').reshape(8, 8)
        im.putdata(v.flatten().tolist())
    return len(tiles)


def sections():
    g = [['MAPSEC_NONE'] * GW for _ in range(GH)]
    for n, x, y, w, h, k in PLACES:
        for j in range(y, y + h):
            for i in range(x, x + w): assert g[j][i] == 'MAPSEC_NONE', (n, g[j][i], i, j); g[j][i] = 'MAPSEC_' + n
    open('src/data/region_map/region_map_layout_kanto.h', 'w').write('// Shining Helix: made by dev_scripts/gen4/region_map.py\nstatic const u8 sRegionMapSections_Kanto[MAP_HEIGHT][MAP_WIDTH] = {\n'
        + ''.join('    {%s},\n' % ', '.join(r) for r in g) + '};\n')
    p = 'src/data/region_map/region_map_sections.json'; s = open(p, encoding='utf-8').read(); j = json.loads(s); pos = {n: (x, y, w, h) for n, x, y, w, h, _ in PLACES}; pos.update({n: (*v, 1, 1) for n, v in OFF.items()})
    for n, v in pos.items():
        e = next(e for e in j['map_sections'] if e['id'] == 'MAPSEC_' + n); e.update(zip(('x', 'y', 'width', 'height'), v))
    open(p, 'w', encoding='utf-8').write(json.dumps(j, indent=2, ensure_ascii='\\u' in s) + '\n')


if __name__ == '__main__':
    im = draw(); P = 'graphics/pokenav/region_map/map_kanto'; Q = 'graphics/pokedex/region_map_kanto'
    print('tiles:', write(im, 0, P + '.png', P + '.bin', P + '.pal', True), write(im, 8, Q + '.png', Q + '.bin', Q + '.pal', False)); sections()
    if len(sys.argv) > 1: im.convert('RGB').resize((960, 640), 0).save(sys.argv[1])
