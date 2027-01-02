"""Pictures for the raid on Magmaw. Run from the repo root (safe to run again), before story_raid.py:
- battle pictures from behind for the four gym leaders who fight beside you. They are made out of our own walking sprites
  (the frames that show the back), 3 times as large with smoothed edges: graphics/trainers/back_pics/<leader>.png
- three small things on the map: the steel gate of the hideout, the white stone, Almond's laptop
- the walking colours of Apex Deoxys (black and gold)."""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw

PEOPLE = 'graphics/object_events/pics/people/%s.png'; PALS = 'graphics/object_events/palettes/%s.pal'
LEADERS = [('Marley', 'MARLEY', 'leader_marley_ow'), ('Gideon', 'GIDEON', 'leader_gideon_ow'), ('Apollo', 'APOLLO', 'helix_apollo'), ('Tyler', 'TYLER', 'rival_tyler')]


def edit(path, *pairs):
    s = open(path, encoding='utf-8').read(); o = s
    for mark, old, new in pairs:
        if mark in s: continue
        assert old in s, (path, old[:60]); s = s.replace(old, new, 1)
    if s != o: open(path, 'w', encoding='utf-8').write(s)


def pal(path): return [tuple(map(int, l.split())) for l in open(path).read().split('\n')[3:19]]


def scale3(a):
    """scale3x: 3 times as large, slanted edges stay slanted"""
    h, w = a.shape; p = np.pad(a, 1, mode='edge'); o = np.zeros((h * 3, w * 3), a.dtype)
    for y in range(h):
        for x in range(w):
            A, B, C, D, E, F, G, H, I = p[y:y + 3, x:x + 3].ravel(); c = [E] * 9
            if B != H and D != F:
                c = [D if D == B else E, B if (D == B and E != C) or (B == F and E != A) else E, F if B == F else E,
                     D if (D == B and E != G) or (D == H and E != A) else E, E, F if (B == F and E != I) or (H == F and E != C) else E,
                     D if D == H else E, H if (D == H and E != I) or (H == F and E != G) else E, F if H == F else E]
            o[y * 3:y * 3 + 3, x * 3:x * 3 + 3] = np.array(c).reshape(3, 3)
    return o


def save(a, colours, path):
    im = Image.new('P', (a.shape[1], a.shape[0])); im.putpalette(sum((list(c) for c in colours), []) + [0] * (768 - 3 * len(colours)))
    im.frombytes(np.uint8(a).tobytes()); os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, bits=4)


def back_pics():
    for name, up, stem in LEADERS:
        src = np.array(Image.open(PEOPLE % stem)); out = np.zeros((256, 64), int)
        # frames: ready, arm back, throw, standing (sBackAnims_Hoenn)
        for i, (frame, dx, dy) in enumerate(((1, 0, 0), (5, -2, 0), (6, 3, 1), (1, 0, 0))):
            a = src[:, frame * 32:frame * 32 + 32]; top = np.nonzero(a.any(1))[0][0]; b = scale3(a[top:top + 21, 6:27])
            big = np.zeros((64, 64), int); big[1:, :63] = b; big = np.roll(big, (dy, dx), (0, 1))
            if dx > 0: big[:, :dx] = 0
            if dx < 0: big[:, dx:] = 0
            out[i * 64:i * 64 + 64] = big
        f = 'graphics/trainers/back_pics/leader_%s.png' % name.lower(); save(out, pal(PALS % stem), f)
        g = 'const u8 gTrainerBackPic_Leader%s[] = INCGFX_U8("%s", ".4bpp");\nconst u16 gTrainerBackPicPalette_Leader%s[] = INCGFX_U16("%s", ".gbapal");\n' % (name, f, name, f)
        k = 'const u16 gTrainerBackPicPalette_Red[]'; e = '        .frontPic = TRAINER_FRONT_PIC(gTrainerFrontPic_Leader%s, gTrainerPalette_Leader%s),\n' % (name, name)
        edit('src/data/graphics/trainers.h', ('gTrainerBackPic_Leader%s[]' % name, k, g + k),
             ('.backPic = TRAINER_BACK_PIC(4, gTrainerBackPic_Leader%s' % name, e, e + '        .backPic = TRAINER_BACK_PIC(4, gTrainerBackPic_Leader%s, gTrainerBackPicPalette_Leader%s, sBackAnims_Hoenn),\n' % (name, name)))


# ---- things on the map: one palette for all three
C = dict(t=(120, 192, 160), k=(24, 16, 40), a=(56, 56, 80), b=(88, 96, 128), c=(136, 144, 176), d=(184, 192, 216), w=(248, 248, 248), r=(168, 32, 56), o=(248, 112, 64),
         y=(248, 208, 96), g=(48, 112, 64), h=(96, 168, 88), p=(240, 136, 176), s=(208, 216, 224), q=(88, 200, 232), v=(24, 64, 112))
IX = {k: i for i, k in enumerate(C)}


def gate():
    """two steel wings in the rock, glowing seams, a red light: 32x32, stands on the cave mouth"""
    im = Image.new('P', (32, 32)); d = ImageDraw.Draw(im); R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=IX[c])
    R(3, 4, 28, 31, 'k'); R(4, 5, 27, 30, 'a'); R(4, 5, 27, 5, 'd'); R(4, 6, 27, 8, 'b')                   # frame
    for x in range(5, 27, 6): R(x, 7, x, 7, 'd')
    for x0, x1 in ((6, 15), (16, 25)):                                                                      # wings
        R(x0, 10, x1, 30, 'k'); R(x0, 11, x1 - (x0 < 9), 30, 'b')
    R(6, 11, 14, 11, 'c'); R(17, 11, 25, 11, 'c'); R(6, 12, 6, 30, 'c'); R(17, 12, 17, 30, 'c')
    for y in (15, 21, 27): R(7, y, 14, y, 'a'); R(18, y, 25, y, 'a'); R(7, y + 1, 14, y + 1, 'c'); R(18, y + 1, 25, y + 1, 'c')
    R(15, 11, 16, 30, 'k'); R(15, 13, 16, 29, 'r'); R(15, 16, 15, 26, 'o'); R(16, 18, 16, 24, 'y')         # the heat behind it
    R(11, 18, 20, 24, 'k'); R(12, 19, 19, 23, 'c'); R(12, 19, 19, 19, 'd'); R(14, 20, 17, 22, 'k'); R(15, 21, 16, 21, 'o')   # lock
    R(14, 6, 17, 8, 'k'); R(15, 7, 16, 7, 'o')
    return im


def stone():
    """a rounded white stone, a few flowers in front of it: 16x32"""
    rows = ['.' * 16] * 13 + '''
.....kkkkkk.....
...kkswwwwskk...
..kswwwwwwwsdk..
..kwwwwwwwwsdk..
.kwwwwwwwwwwsdk.
.kwwwwwwwwwssdk.
.kwwwwwwwwwssdk.
.kwwswwwwwwwsdk.
.kwwwwwwwwwssdk.
.kwwwwwwwswssck.
.kswwwwwwwwsdck.
.kswwwwwwwssdck.
.kssswwwwsssdck.
.kdpssgssyssdck.
.hpyphgpgyyyhck.
.ghphghypyghpgk.
..hghghgphhpyph.
...kghkghkghpg..
.....kk..kk.k...'''.strip('\n').split('\n')
    im = Image.new('P', (16, 32)); [im.putpixel((x, y), IX[c]) for y, r in enumerate(rows) for x, c in enumerate(r) if c != '.']
    return im


def laptop():
    """Almond's laptop on a crate: 16x32"""
    im = Image.new('P', (16, 32)); d = ImageDraw.Draw(im); R = lambda x0, y0, x1, y1, c: d.rectangle((x0, y0, x1, y1), fill=IX[c])
    R(1, 20, 14, 31, 'k'); R(2, 21, 13, 22, 'c'); R(2, 23, 13, 30, 'b'); R(2, 26, 13, 26, 'a'); R(7, 23, 8, 30, 'a'); R(2, 21, 13, 21, 'd')
    R(2, 7, 13, 17, 'k'); R(3, 8, 12, 16, 'c'); R(4, 9, 11, 15, 'v'); R(5, 10, 8, 10, 'q'); R(5, 12, 10, 12, 'q'); R(5, 14, 7, 14, 'w'); R(10, 10, 10, 10, 'o')
    R(1, 17, 14, 21, 'k'); R(2, 18, 13, 20, 'd'); [R(x, 19, x, 19, 'a') for x in range(3, 13, 2)]
    return im


def things():
    cols = list(C.values())
    pf = 'graphics/object_events/palettes/raid_things.pal'; open(pf, 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))
    D = 'src/data/object_events/object_event_'
    edit('include/constants/event_objects.h', ('OBJ_EVENT_PAL_TAG_RAID_THINGS', '#define OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER', '#define OBJ_EVENT_PAL_TAG_RAID_THINGS            0x1186\n#define OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER'))
    edit(D + 'graphics.h', ('gObjectEventPal_RaidThings[]', 'const u16 gObjectEventPal_DeoxysChamber[]', 'const u16 gObjectEventPal_RaidThings[] = INCGFX_U16("%s", ".gbapal");\nconst u16 gObjectEventPal_DeoxysChamber[]' % pf))
    k = '    {gObjectEventPal_DeoxysChamber,         OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER},'
    edit('src/event_object_movement.c', ('gObjectEventPal_RaidThings', k, k + '\n    {gObjectEventPal_RaidThings, OBJ_EVENT_PAL_TAG_RAID_THINGS},'))
    for const, camel, im in (('STEEL_GATE', 'SteelGate', gate()), ('WHITE_STONE', 'WhiteStone', stone()), ('ALMOND_LAPTOP', 'AlmondLaptop', laptop())):
        w, h = im.size; f = 'graphics/object_events/pics/misc/%s.png' % const.lower(); save(np.array(im), cols, f)
        edit('include/constants/event_objects.h', ('OBJ_EVENT_GFX_%s,' % const, '    OBJ_EVENT_GFX_REN_OKADA,\n', '    OBJ_EVENT_GFX_REN_OKADA,\n    OBJ_EVENT_GFX_%s,\n' % const))
        k = 'const u16 gObjectEventPal_DeoxysChamber[]'
        edit(D + 'graphics.h', ('gObjectEventPic_%s[]' % camel, k, 'const u32 gObjectEventPic_%s[] = INCGFX_U32("%s", ".4bpp");\n%s' % (camel, f, k)))
        k = 'static const struct SpriteFrameImage sPicTable_DeoxysChamber[] = {'
        edit(D + 'pic_tables.h', ('sPicTable_%s[]' % camel, k, 'static const struct SpriteFrameImage sPicTable_%s[] = {\n    obj_frame_tiles(gObjectEventPic_%s),\n};\n\n%s' % (camel, camel, k)))
        k = 'const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber = {'
        edit(D + 'graphics_info.h', ('gObjectEventGraphicsInfo_%s = {' % camel, k, '''const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s = {
    .tileTag = TAG_NONE,
    .paletteTag = OBJ_EVENT_PAL_TAG_RAID_THINGS,
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,
    .size = %d,
    .width = %d,
    .height = %d,
    .paletteSlot = PALSLOT_NPC_SPECIAL,
    .shadowSize = SHADOW_SIZE_M,
    .inanimate = TRUE,
    .compressed = FALSE,
    .tracks = TRACKS_NONE,
    .oam = &gObjectEventBaseOam_%dx%d,
    .subspriteTables = sOamTables_%dx%d,
    .anims = sAnimTable_Inanimate,
    .images = sPicTable_%s,
};

%s''' % (camel, w * h // 2, w, h, w, h, w, h, camel, k)))
        k = 'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber;'
        edit(D + 'graphics_info_pointers.h', ('Info gObjectEventGraphicsInfo_%s;' % camel, k, k + '\nextern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s;' % camel),
             ('&gObjectEventGraphicsInfo_%s,' % camel, '    [OBJ_EVENT_GFX_DEOXYS_CHAMBER] = ', '    [OBJ_EVENT_GFX_%s] = &gObjectEventGraphicsInfo_%s,\n    [OBJ_EVENT_GFX_DEOXYS_CHAMBER] = ' % (const, camel)))


def apex_overworld():
    """the walking sprite of Apex Deoxys in its battle colours: orange body -> volcano glass, blue parts -> gold"""
    import colorsys
    d = 'graphics/pokemon/deoxys/'; out = []
    for i, c in enumerate(pal(d + 'overworld_normal.pal')):
        h, sat, v = colorsys.rgb_to_hsv(*(x / 255 for x in c)); h *= 360
        if i and sat > .2 and (h < 60 or h > 330): k = v ** 1.5; c = tuple(int(16 + (b - 16) * k) for b in (104, 88, 128))
        elif i and sat > .2 and 130 < h < 235: k = min(1, v * 1.45); c = tuple(int(b * k) for b in (248, 208, 88))
        out.append(c)
    open(d + 'overworld_apex.pal', 'w', newline='').write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in out))
    p = 'src/data/pokemon/species_info/gen_3_families.h'; s = open(p, encoding='utf-8').read(); a = s.index('[SPECIES_DEOXYS_APEX] ='); b = s.index('[SPECIES_DEOXYS_APEX_ATTACK] =')
    t = s[:a] + s[a:b].replace('gOverworldPalette_DeoxysNormal,', 'gOverworldPalette_DeoxysApex,') + s[b:]
    if t != s: open(p, 'w', encoding='utf-8').write(t)
    q = 'src/data/graphics/pokemon.h'; k = re.search(r'^ *const u16 gOverworldPalette_DeoxysNormal\[\].*\n', open(q, encoding='utf-8').read(), re.M).group(0)
    edit(q, ('gOverworldPalette_DeoxysApex[]', k, k + k.replace('DeoxysNormal', 'DeoxysApex').replace('overworld_normal', 'overworld_apex')))


if __name__ == '__main__':
    back_pics(); things(); apex_overworld(); print('raid pictures: done')
