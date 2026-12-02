#!/usr/bin/env python3
"""Shining Helix: recolored copies of FRLG's outdoor tile set for the island biomes.

Each copy uses the same tiles and metatiles as gTileset_General_Frlg (so every map rule we
already have still works) but has its own palettes: snow for Friskhold, red rock for
Hollowed Canyon, sand for Dune Scar. Run from the repo root; safe to run again.
"""
import os, re, shutil

BASE = 'data/tilesets/primary/general_frlg'

# palette -> {colour index: new colour}
GRASS_SAND_EDGE = (5, 13), (5, 14), (5, 15), (3, 15), (1, 7), (1, 15)

BIOMES = {
    'Snow': {
        0: {1: (248, 248, 255), 2: (214, 226, 240), 3: (74, 130, 110), 4: (40, 70, 64), 8: (232, 240, 248),
            12: (246, 250, 255), 13: (222, 232, 246), 14: (196, 212, 236), 15: (156, 180, 220)},
        1: {7: (196, 212, 236), 15: (222, 232, 246)},
        3: {8: (214, 222, 232), 9: (168, 180, 200), 15: (222, 232, 246)},
        4: {13: (226, 234, 246), 14: (206, 218, 236), 15: (186, 200, 224)},
        5: {6: (214, 222, 232), 7: (190, 200, 216), 8: (168, 180, 200), 9: (140, 152, 176), 10: (226, 232, 240),
            11: (200, 208, 224), 12: (180, 190, 210), 13: (240, 244, 252), 14: (226, 234, 246), 15: (222, 232, 246)},
    },
    'Canyon': {
        0: {1: (206, 190, 120), 2: (160, 150, 80), 3: (110, 96, 50), 4: (70, 56, 30), 8: (222, 180, 132),
            12: (236, 198, 150), 13: (214, 168, 118), 14: (190, 138, 96), 15: (160, 108, 72)},
        1: {7: (190, 138, 96), 15: (214, 168, 118)},
        2: {1: (250, 226, 206), 2: (226, 190, 164), 3: (198, 158, 130), 4: (170, 128, 104), 5: (138, 98, 80),
            6: (104, 70, 60), 7: (72, 48, 44)},
        3: {8: (214, 150, 110), 9: (170, 100, 70), 15: (214, 168, 118)},
        4: {13: (226, 168, 124), 14: (214, 150, 110), 15: (196, 124, 88)},
        5: {6: (214, 150, 110), 7: (196, 124, 88), 8: (170, 100, 70), 9: (140, 76, 52), 10: (226, 168, 124),
            11: (204, 140, 100), 12: (186, 118, 84), 13: (236, 198, 150), 14: (222, 180, 132), 15: (214, 168, 118)},
    },
    'Desert': {
        0: {1: (200, 230, 120), 2: (150, 190, 80), 3: (86, 130, 50), 4: (60, 84, 30), 8: (238, 226, 170),
            12: (246, 238, 186), 13: (230, 214, 150), 14: (214, 194, 126), 15: (196, 172, 104)},
        1: {7: (214, 194, 126), 15: (230, 214, 150)},
        3: {8: (232, 200, 130), 9: (194, 152, 84), 15: (230, 214, 150)},
        5: {6: (232, 200, 130), 7: (214, 176, 104), 8: (194, 152, 84), 9: (164, 122, 60), 10: (240, 212, 140),
            11: (222, 186, 116), 12: (204, 164, 92), 13: (246, 238, 186), 14: (238, 226, 170), 15: (230, 214, 150)},
    },
}


def read_pal(path):
    w = open(path).read().split()
    return [tuple(map(int, w[3 + i * 3:6 + i * 3])) for i in range(16)]


def write_pal(path, cols):
    with open(path, 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n16\n')
        for c in cols:
            f.write('%d %d %d\n' % c)


def snap(c):  # GBA colours are 5 bits per channel
    return tuple(v // 8 * 8 for v in c)


def main():
    gfx = open('src/data/tilesets/graphics.h').read()
    hdr = open('src/data/tilesets/headers.h').read()
    inc = open('include/tilesets.h').read()
    for name, changes in BIOMES.items():
        d = 'data/tilesets/primary/general_%s' % name.lower()
        os.makedirs(d + '/palettes', exist_ok=True)
        for i in range(16):
            cols = read_pal('%s/palettes/%02d.pal' % (BASE, i))
            for k, c in changes.get(i, {}).items():
                cols[k] = snap(c)
            write_pal('%s/palettes/%02d.pal' % (d, i), cols)
        pal_sym = 'gTilesetPalettes_General%s' % name
        ts_sym = 'gTileset_General%s' % name
        if pal_sym not in gfx:
            lines = ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16))
            gfx += '\nconst u16 ALIGNED(4) %s[][16] =\n{\n%s};\n' % (pal_sym, lines)
        if ts_sym not in hdr:
            hdr += '''
const struct Tileset %s =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_General_Frlg,
    .palettes = %s,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};
''' % (ts_sym, pal_sym)
        if ts_sym not in inc:
            inc = inc.replace('extern const struct Tileset gTileset_General_Frlg;\n',
                              'extern const struct Tileset gTileset_General_Frlg;\nextern const struct Tileset %s;\n' % ts_sym)
    open('src/data/tilesets/graphics.h', 'w').write(gfx)
    open('src/data/tilesets/headers.h', 'w').write(hdr)
    open('include/tilesets.h', 'w').write(inc)


if __name__ == '__main__':
    main()


# ---------------------------------------------------------------- recolored room tile sets (whole-palette colour shifts)
import colorsys


def _shift(fn):
    def go(c):
        h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
        h, s, v = fn(h * 360, s, v)
        return snap(tuple(min(255, max(0, int(x * 255))) for x in colorsys.hsv_to_rgb((h % 360) / 360, min(1, s), min(1, v))))
    return go


def ice(h, s, v):
    if 60 <= h <= 185:            # greens and teals -> frost
        return 205, s * 0.35, min(1, v * 1.08 + 0.08)
    if 25 <= h < 60:              # sand -> packed snow
        return 210, s * 0.2, min(1, v * 1.05)
    return h, s, v


def desert(h, s, v):
    if 60 <= h <= 185:            # greens and teals -> dry sand and scrub
        return 38, s * 0.55, v * (0.95 if v > 0.6 else 0.85)
    return h, s, v


def sandstone(h, s, v):
    if 30 <= h <= 200:            # cave floor and stone -> warm sandstone
        return 34, min(1, s * 1.3 + 0.1), min(1, v * 1.05)
    return h, s, v


def lava(h, s, v):
    if 30 <= h <= 200:            # cave floor and stone -> scorched red rock
        return 8 + (h - 30) * 0.08, min(1, s * 1.4 + 0.15), v * 0.9
    return h, s, v


def steel(h, s, v):
    if 60 <= h < 130:             # bush greens -> yellow coils
        return 52, s * 0.9, v
    if 130 <= h <= 185:           # teal floor -> steel grey
        return 215, s * 0.18, v
    if 25 <= h < 60:              # sand -> warning yellow
        return 50, min(1, s * 1.2), v
    return h, s, v


def psychic(h, s, v):
    if 170 <= h <= 250:           # pool blues -> violet
        return h + 70, s, v
    return h, s, v


def ember(h, s, v):
    if 60 <= h <= 185:            # greens -> dark red-brown scales
        return 8, min(1, s * 1.1), v * 0.85
    if 25 <= h < 60:              # sand -> ash grey
        return 30, s * 0.25, v * 0.9
    return h, s, v


ROOM_VARIANTS = [  # (source tile set, new name, colour shift)
    ('gTileset_CeladonGym', 'CeladonGymSteel', steel),
    ('gTileset_CeruleanGym', 'CeruleanGymPsychic', psychic),
    ('gTileset_CeladonGym', 'CeladonGymEmber', ember),
    ('gTileset_CeladonGym', 'CeladonGymIce', ice),
    ('gTileset_CeladonGym', 'CeladonGymDesert', desert),
    ('gTileset_RockTunnel', 'RockTunnelIce', ice),
    ('gTileset_RockTunnel', 'RockTunnelDesert', sandstone),
    ('gTileset_RockTunnel', 'RockTunnelLava', lava),
]


def room_variants():
    gfx = open('src/data/tilesets/graphics.h').read()
    hdr = open('src/data/tilesets/headers.h').read()
    inc = open('include/tilesets.h').read()
    for src, name, fn in ROOM_VARIANTS:
        body = re.search(r'const struct Tileset %s =\s*\{(.*?)\};' % src, hdr, re.S).group(1)
        pal_src = re.search(r'\.palettes\s*=\s*(\w+)', body).group(1)
        pal_dir = re.search(pal_src + r'\[\]\[16\]\s*=\s*\{\s*INCGFX_U16\("([^"]+)/palettes/00\.pal"', gfx).group(1)
        d = 'data/tilesets/secondary/%s' % re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()
        os.makedirs(d + '/palettes', exist_ok=True)
        go = _shift(fn)
        for i in range(16):
            cols = read_pal('%s/palettes/%02d.pal' % (pal_dir, i))
            write_pal('%s/palettes/%02d.pal' % (d, i), [cols[0]] + [go(c) for c in cols[1:]])
        pal_sym, ts_sym = 'gTilesetPalettes_%s' % name, 'gTileset_%s' % name
        if pal_sym not in gfx:
            lines = ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16))
            gfx += '\nconst u16 ALIGNED(4) %s[][16] =\n{\n%s};\n' % (pal_sym, lines)
        if ts_sym not in hdr:
            hdr += '\nconst struct Tileset %s =\n{%s};\n' % (ts_sym, re.sub(r'\.palettes\s*=\s*\w+', '.palettes = ' + pal_sym, body))
        if ts_sym not in inc:
            inc = inc.replace('extern const struct Tileset %s;\n' % src, 'extern const struct Tileset %s;\nextern const struct Tileset %s;\n' % (src, ts_sym))
    open('src/data/tilesets/graphics.h', 'w').write(gfx)
    open('src/data/tilesets/headers.h', 'w').write(hdr)
    open('include/tilesets.h', 'w').write(inc)


if __name__ == '__main__':
    room_variants()
