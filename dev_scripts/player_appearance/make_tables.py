#!/usr/bin/env python3
"""Shining Helix: builds src/data/player_appearance.h, the recolor tables for character customization.

Run from the repo root:  python3 dev_scripts/player_appearance/make_tables.py

Each player look (outfit x gender) names which palette slots are skin, main clothing color and
accent clothing color. Every color option keeps each slot's brightness and changes its hue, so the
shading of the sprite stays the same.
"""
import colorsys, os

# outfit/gender variants: (name, palette file, skin slots, main clothing slots, accent clothing slots, hair slots light to dark)
# A slot may be in both skin and hair (outline shared by the face and the hair): a chosen hair color wins there.
VARIANTS = [
    ('FRLG_MALE',   'player_frlg', [2, 3, 4],    [8, 11, 12], [5, 6],   [1, 4]),       # cap + jacket / pants
    ('FRLG_FEMALE', 'player_frlg', [2, 3, 4],    [8, 11, 12], [7, 5],   [1, 4]),       # hat band + skirt / top
    ('RSE_MALE',    'brendan',     [1, 2, 3, 4], [12, 13],    [10, 11], [14, 9, 5]),   # shirt / headband + bag
    ('RSE_FEMALE',  'may',         [1, 2, 3, 4], [12, 13],    [10, 11], [7, 4, 8]),    # shirt / bandana + bag
    # the extra outfits (dev_scripts/player_appearance/outfits) all use the same slots
    ('ISLANDER_M', 'player_islander_m', [1, 2, 3], [7, 8, 9], [10, 11], [4, 5, 6]),
    ('ISLANDER_F', 'player_islander_f', [1, 2, 3], [7, 8, 9], [10, 11], [4, 5, 6]),
    ('EXPLORER_M', 'player_explorer_m', [1, 2, 3], [7, 8, 9], [10, 11], [4, 5, 6]),
    ('EXPLORER_F', 'player_explorer_f', [1, 2, 3], [7, 8, 9], [10, 11], [4, 5, 6]),
    ('RUNNER_M', 'player_runner_m', [1, 2, 3], [7, 8, 9], [10, 11], [4, 5, 6]),
    ('RUNNER_F', 'player_runner_f', [1, 2, 3], [7, 8, 9], [10, 11], [4, 5, 6]),
]

# Skin tones: (name, 4 shades: highlight, base, shade, outline), light to deep. Tone 0 = the sprite's own.
SKIN_TONES = [
    ('Original', None),
    ('Porcelain', [(255, 230, 214), (250, 212, 192), (222, 168, 148), (134, 84, 82)]),
    ('Peach',     [(255, 218, 180), (248, 194, 148), (218, 146, 106), (126, 70, 58)]),
    ('Tan',       [(238, 190, 150), (222, 166, 120), (190, 124, 90), (110, 60, 50)]),
    ('Olive',     [(224, 184, 128), (204, 160, 100), (166, 122, 74), (92, 62, 42)]),
    ('Bronze',    [(214, 156, 110), (190, 132, 88), (156, 100, 66), (96, 52, 40)]),
    ('Brown',     [(172, 114, 78), (148, 94, 62), (116, 70, 46), (70, 38, 30)]),
    ('Deep',      [(128, 82, 60), (106, 66, 48), (80, 48, 36), (46, 26, 24)]),
]

# Clothing colors: (name, hue 0-1, saturation, lightness mode). Option 0 = the sprite's own colors. At most 16 (4 bits in the save).
COLORS = [
    ('Original', None, None, None),
    ('Red',    0.00, 0.72, 'keep'),
    ('Orange', 0.07, 0.85, 'keep'),
    ('Yellow', 0.14, 0.80, 'keep'),
    ('Lime',   0.23, 0.62, 'keep'),
    ('Green',  0.38, 0.55, 'keep'),
    ('Teal',   0.49, 0.60, 'keep'),
    ('Sky',    0.55, 0.75, 'light'),
    ('Blue',   0.61, 0.68, 'keep'),
    ('Navy',   0.63, 0.50, 'dark'),
    ('Purple', 0.76, 0.52, 'keep'),
    ('Pink',   0.92, 0.70, 'light'),
    ('Wine',   0.96, 0.55, 'dark'),
    ('White',  0.62, 0.18, 'white'),
    ('Gray',   0.62, 0.08, 'keep'),
    ('Black',  0.66, 0.10, 'black'),
]

# Hair colors: (name, light, middle, dark). Option 0 = the sprite's own hair. At most 16.
HAIR = [
    ('Original', None),
    ('Black',    [(74, 74, 98), (49, 49, 68), (24, 24, 38)]),
    ('Espresso', [(106, 74, 58), (76, 50, 42), (42, 26, 26)]),
    ('Brown',    [(156, 104, 66), (112, 70, 46), (62, 36, 30)]),
    ('Auburn',   [(178, 82, 50), (128, 50, 38), (72, 26, 28)]),
    ('Ginger',   [(238, 138, 58), (190, 90, 36), (108, 46, 28)]),
    ('Honey',    [(222, 170, 90), (170, 118, 58), (100, 64, 40)]),
    ('Blonde',   [(255, 226, 122), (218, 170, 70), (132, 90, 44)]),
    ('Silver',   [(222, 226, 238), (164, 170, 192), (86, 90, 116)]),
    ('White',    [(255, 255, 255), (206, 212, 226), (112, 116, 142)]),
    ('Red',      [(238, 74, 66), (178, 40, 48), (98, 20, 34)]),
    ('Pink',     [(255, 156, 196), (222, 98, 150), (130, 48, 90)]),
    ('Purple',   [(174, 118, 230), (122, 72, 178), (66, 36, 106)]),
    ('Blue',     [(98, 146, 246), (58, 94, 196), (30, 46, 112)]),
    ('Teal',     [(90, 214, 206), (42, 152, 156), (22, 80, 94)]),
    ('Green',    [(134, 214, 98), (72, 154, 70), (32, 82, 50)]),
]


def read_pal(name):
    v = open(f'graphics/object_events/palettes/{name}.pal').read().split()
    n = int(v[2])
    a = list(map(int, v[3:3 + n * 3]))
    return [tuple(a[i:i + 3]) for i in range(0, n * 3, 3)]


def to555(c):
    r, g, b = (min(31, (x + 4) // 8) for x in c)
    return r | (g << 5) | (b << 10)


def recolor(c, hue, sat, mode):
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in c))
    if mode == 'black':
        l = 0.06 + l * 0.38
    elif mode == 'dark':
        l = 0.09 + l * 0.52
    elif mode == 'light':
        l = min(0.9, 0.16 + l * 0.94)
    elif mode == 'white':
        l = min(0.97, 0.46 + l * 0.72)
    else:
        l = min(0.9, max(0.12, l))
    return tuple(round(x * 255) for x in colorsys.hls_to_rgb(hue, l, sat))


def hair_ramp(shades, n):
    """n shades, light to dark; with two slots the second one is also the outline of the face, so it takes the dark one"""
    return shades[:3] if n == 3 else [shades[0], tuple((a + b * 2) // 3 for a, b in zip(shades[1], shades[2]))]


def look_colors(pal, variant, tone, main_, accent, hair):
    """the 16 colors of a variant with these choices (same rules as BuildPalette in src/player_appearance.c)"""
    _, _, skin, ms, acs, hs = variant
    out = list(pal)
    for slots, cols in ((skin, skin_cols(pal, skin, tone)), (ms, cloth_cols(pal, ms, main_)), (acs, cloth_cols(pal, acs, accent)), (hs if hair else [], hair_cols(pal, hs, hair))):
        for k, c in zip(slots, cols):
            out[k] = c
    return out


def skin_cols(pal, skin, t):
    tone = SKIN_TONES[t][1]
    if tone is None:
        return [pal[i] for i in skin]
    order = sorted(range(len(skin)), key=lambda k: -sum(pal[skin[k]]))      # match the slots (light to dark) to the shades
    ramp = tone[-len(skin):]
    cols = [None] * len(skin)
    for rank, k in enumerate(order):
        cols[k] = ramp[rank]
    return cols


def cloth_cols(pal, slots, c):
    _, hue, sat, mode = COLORS[c]
    return [pal[i] if hue is None else recolor(pal[i], hue, sat, mode) for i in slots]


def hair_cols(pal, slots, h):
    return [pal[i] for i in slots] if HAIR[h][1] is None else hair_ramp(HAIR[h][1], len(slots))


def main():
    assert len(COLORS) <= 16 and len(HAIR) <= 16 and len(SKIN_TONES) <= 8
    os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
    out = ['// Shining Helix: character customization recolor tables.',
           '// Generated by dev_scripts/player_appearance/make_tables.py - edit the script, not this file.', '']
    out.append(f'#define PLAYER_SKIN_TONE_COUNT {len(SKIN_TONES)}')
    out.append(f'#define PLAYER_HAIR_COLOR_COUNT {len(HAIR)}')
    out.append(f'#define PLAYER_CLOTHES_COLOR_COUNT {len(COLORS)}')
    out.append('#define PLAYER_LOOK_MAX_SLOTS 4')
    out.append('')
    out.append('struct PlayerLookSlots')
    out.append('{')
    out.append('    u8 skin[PLAYER_LOOK_MAX_SLOTS];      // palette slots, 0 = unused')
    out.append('    u8 main[PLAYER_LOOK_MAX_SLOTS];')
    out.append('    u8 accent[PLAYER_LOOK_MAX_SLOTS];')
    out.append('    u8 hair[PLAYER_LOOK_MAX_SLOTS];')
    out.append('    u16 skinColors[PLAYER_SKIN_TONE_COUNT][PLAYER_LOOK_MAX_SLOTS];')
    out.append('    u16 mainColors[PLAYER_CLOTHES_COLOR_COUNT][PLAYER_LOOK_MAX_SLOTS];')
    out.append('    u16 accentColors[PLAYER_CLOTHES_COLOR_COUNT][PLAYER_LOOK_MAX_SLOTS];')
    out.append('    u16 hairColors[PLAYER_HAIR_COLOR_COUNT][PLAYER_LOOK_MAX_SLOTS]; // 0 = keep the palette as it is')
    out.append('};')
    out.append('')
    out.append('static const struct PlayerLookSlots sPlayerLookSlots[PLAYER_LOOK_VARIANT_COUNT] =')
    out.append('{')
    for name, pal_name, skin, main_, accent, hair in VARIANTS:
        pal = read_pal(pal_name)
        pad = lambda l: (l + [0] * 4)[:4]
        row = lambda cols: '{' + ', '.join(f'0x{c:04X}' for c in pad([to555(c) for c in cols])) + '}'
        out.append(f'    [PLAYER_LOOK_{name}] =')
        out.append('    {')
        for field, slots in (('skin', skin), ('main', main_), ('accent', accent), ('hair', hair)):
            out.append(f'        .{field} = {{{", ".join(map(str, pad(slots)))}}},')
        out.append('        .skinColors = {' + ', '.join(row(skin_cols(pal, skin, t)) for t in range(len(SKIN_TONES))) + '},')
        for field, slots in (('mainColors', main_), ('accentColors', accent)):
            out.append(f'        .{field} = {{' + ', '.join(row(cloth_cols(pal, slots, c)) for c in range(len(COLORS))) + '},')
        out.append('        .hairColors = {' + ', '.join(row(hair_cols(pal, hair, h)) for h in range(len(HAIR))) + '},')
        out.append('    },')
    out.append('};')
    out.append('')
    for var, count, names in (('sPlayerClothesColorNames', 'PLAYER_CLOTHES_COLOR_COUNT', COLORS), ('sPlayerHairColorNames', 'PLAYER_HAIR_COLOR_COUNT', HAIR), ('sPlayerSkinToneNames', 'PLAYER_SKIN_TONE_COUNT', SKIN_TONES)):
        out.append(f'static const u8 *const {var}[{count}] =')
        out.append('{')
        for n in names:
            out.append(f'    COMPOUND_STRING("{n[0]}"),')
        out.append('};')
        out.append('')
    open('src/data/player_appearance.h', 'w').write('\n'.join(out).rstrip('\n') + '\n')
    print('wrote src/data/player_appearance.h')


if __name__ == '__main__':
    main()
