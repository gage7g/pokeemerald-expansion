#!/usr/bin/env python3
"""Shining Helix: puts the six extra outfits into the game's code. OFF by default.

    python3 dev_scripts/player_appearance/outfits/hook.py            # only checks that every edit would fit
    python3 dev_scripts/player_appearance/outfits/hook.py --hook     # writes the edits (after the owner approved the art)
    ... --root DIR                                                   # work on another copy of the project

Outfits 2/3/4 = Islander, Explorer, Night runner. The big front/back pictures are NOT touched: these outfits
use Red's and Leaf's, because src/trainer.c and src/pokemon.c only test for outfit 1.
player_appearance.c and make_tables.py belong to someone else and are not edited; what they need is printed.
"""
import argparse, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = [('islander', 'Islander'), ('explorer', 'Explorer'), ('runner', 'Runner')]
LOOKS = [(f'{n}_{g}', C + g.upper(), f'{n}_{g}'.upper(), g) for n, C in NAMES for g in 'mf']
FIRST_TAG = 0x1190
MARK = 'Shining Helix: extra outfits'
# picture file, C name, frames
PICS = [('walk', 'Walk', 9), ('run', 'Run', 9), ('surf', 'Surf', 3), ('item', 'Item', 9), ('fish', 'Fish', 12),
        ('bike', 'Bike', 9), ('vs_seeker_bike', 'VSSeekerBike', 6)]
# graphics id suffix, C name, anim table, pic table, tracks, reflection
INFOS = [('NORMAL', 'Normal', 'sAnimTable_BrendanMayNormal', 'Normal', 'TRACKS_FOOT', 'OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION'),
         ('BIKE', 'Bike', 'sAnimTable_Standard', 'Bike', 'TRACKS_BIKE_TIRE', 'OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION'),
         ('SURF', 'Surf', 'sAnimTable_Surfing', 'Surf', 'TRACKS_FOOT', 'OBJ_EVENT_PAL_TAG_NONE'),
         ('FIELD_MOVE', 'FieldMove', 'sAnimTable_FieldMove', 'Item', 'TRACKS_FOOT', 'OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION'),
         ('FISH', 'Fish', 'sAnimTable_Fishing', 'Fish', 'TRACKS_FOOT', 'OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION'),
         ('VS_SEEKER', 'VSSeeker', 'sAnimTable_RedGreenVSSeeker', 'Item', 'TRACKS_FOOT', 'OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION'),
         ('VS_SEEKER_BIKE', 'VSSeekerBike', 'sAnimTable_RedGreenVSSeekerBike', 'VSSeekerBike', 'TRACKS_FOOT', 'OBJ_EVENT_PAL_TAG_BRIDGE_REFLECTION')]
STATES = [('NORMAL', 'NORMAL'), ('MACH_BIKE', 'BIKE'), ('ACRO_BIKE', 'BIKE'), ('SURFING', 'SURF'), ('UNDERWATER', 'SURF'),
          ('FIELD_MOVE', 'FIELD_MOVE'), ('FISHING', 'FISH'), ('WATERING', 'FIELD_MOVE'), ('VSSEEKER', 'VS_SEEKER')]


class Project:
    def __init__(self, root):
        self.root, self.files = root, {}

    def get(self, path):
        if path not in self.files:
            self.files[path] = open(os.path.join(self.root, path), encoding='utf-8', newline='').read()
        return self.files[path]

    def sub(self, path, old, new):
        s = self.get(path)
        if s.count(old) != 1:
            sys.exit(f'{path}: expected this text once, found it {s.count(old)} times:\n{old}')
        self.files[path] = s.replace(old, new)

    def before_last(self, path, anchor, new):
        s = self.get(path)
        i = s.rfind(anchor)
        if i < 0:
            sys.exit(f'{path}: "{anchor}" not found')
        self.files[path] = s[:i] + new + s[i:]

    def write(self):
        for p, s in self.files.items():
            open(os.path.join(self.root, p), 'w', encoding='utf-8', newline='').write(s)


def edit(p):
    ev = 'include/constants/event_objects.h'
    if MARK in p.get(ev):
        sys.exit('the outfits are already hooked in')
    for tag in range(FIRST_TAG, FIRST_TAG + len(LOOKS)):
        if re.search(rf'\b0x{tag:04X}\b', p.get(ev)):
            sys.exit(f'palette tag 0x{tag:04X} is taken: change FIRST_TAG')
    recolor = 'gPlayerLookPal_IslanderM[' in p.get('src/player_appearance.c')

    # 1. graphics ids and palette tags
    ids = ''.join(f'    OBJ_EVENT_GFX_{U}_{s},\n' for _, _, U, _ in LOOKS for s, *_ in INFOS)
    p.sub(ev, '    NUM_OBJ_EVENT_GFX,\n', f'    // {MARK}\n{ids}    NUM_OBJ_EVENT_GFX,\n')
    tags = ''.join(f'#define OBJ_EVENT_PAL_TAG_{U:<24}0x{FIRST_TAG + i:04X}\n' for i, (_, _, U, _) in enumerate(LOOKS))
    p.sub(ev, '// Used as a placeholder follower graphic\n', f'// {MARK}\n{tags}// Used as a placeholder follower graphic\n')

    # 2. pictures and palettes
    d = 'src/data/object_events/'
    s = f'\n// {MARK}\n'
    for n, C, U, g in LOOKS:
        for f, F, _ in PICS:
            s += f'const u16 gObjectEventPic_{C}{F}[] = INCGFX_U16("graphics/object_events/pics/people/player_{n}/{f}.png", ".4bpp", "-mwidth 4 -mheight 4");\n'
        s += f'const u16 gObjectEventPal_{C}[] = INCGFX_U16("graphics/object_events/palettes/player_{n}.pal", ".gbapal");\n'
    p.before_last(d + 'object_event_graphics.h', '\n#endif // IS_FRLG', s)

    # 3. pic tables
    s = f'\n// {MARK}\n'
    for n, C, U, g in LOOKS:
        s += f'static const struct SpriteFrameImage sPicTable_{C}Normal[] = {{\n'
        s += ''.join(f'    overworld_frame(gObjectEventPic_{C}{F}, 4, 4, {i}),\n' for F in ('Walk', 'Run') for i in range(9)) + '};\n\n'
        s += f'static const struct SpriteFrameImage sPicTable_{C}Surf[] = {{\n'
        s += ''.join(f'    overworld_frame(gObjectEventPic_{C}Surf, 4, 4, {i}),\n' for i in (0, 1, 2, 0, 0, 1, 1, 2, 2, 0, 1, 2)) + '};\n\n'
        for F in ('Item', 'Fish', 'Bike', 'VSSeekerBike'):
            s += f'static const struct SpriteFrameImage sPicTable_{C}{F}[] = {{\n    overworld_ascending_frames(gObjectEventPic_{C}{F}, 4, 4),\n}};\n\n'
    p.before_last(d + 'object_event_pic_tables.h', '\n#endif // IS_FRLG', s.rstrip('\n') + '\n')

    # 4. graphics info: every state is 32x32
    s = f'\n// {MARK}\n'
    for n, C, U, g in LOOKS:
        for _, I, anim, pic, tracks, refl in INFOS:
            s += f'''const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_{C}{I} = {{
    .tileTag = TAG_NONE,
    .paletteTag = OBJ_EVENT_PAL_TAG_{U},
    .reflectionPaletteTag = {refl},
    .size = 512,
    .width = 32,
    .height = 32,
    .paletteSlot = PALSLOT_PLAYER,
    .shadowSize = SHADOW_SIZE_M,
    .inanimate = FALSE,
    .compressed = FALSE,
    .tracks = {tracks},
    .oam = &gObjectEventBaseOam_32x32,
    .subspriteTables = sOamTables_32x32,
    .anims = {anim},
    .images = sPicTable_{C}{pic},
    .affineAnims = gDummySpriteAffineAnimTable,
}};

'''
    p.before_last(d + 'object_event_graphics_info.h', '\n#endif // IS_FRLG', s.rstrip('\n') + '\n')
    ptr = d + 'object_event_graphics_info_pointers.h'
    first = 'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_RedNormal;\n'
    p.sub(ptr, first, ''.join(f'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_{C}{I};\n'
                              for _, C, _, _ in LOOKS for _, I, *_ in INFOS) + first)
    p.before_last(ptr, '#endif // IS_FRLG', f'    // {MARK}\n' + ''.join(
        f'    [OBJ_EVENT_GFX_{U}_{s}] = &gObjectEventGraphicsInfo_{C}{I},\n' for _, C, U, _ in LOOKS for s, I, *_ in INFOS))

    # 5. palettes: recoloured in RAM when player_appearance.c supports it, otherwise the plain ones
    pal = '    {gObjectEventPal_NpcBlue,               OBJ_EVENT_PAL_TAG_NPC_BLUE},\n'
    src = 'gPlayerLookPal_' if recolor else 'gObjectEventPal_'
    p.sub('src/event_object_movement.c', pal, ''.join(
        f'    {{{src}{C + ",":<24} OBJ_EVENT_PAL_TAG_{U}}}, // {MARK}\n' for _, C, U, _ in LOOKS) + pal)

    # 6. outfit numbers
    h = 'include/player_appearance.h'
    p.sub(h, '#define PLAYER_OUTFIT_HOENN 1\n', f'''#define PLAYER_OUTFIT_HOENN 1
// {MARK}
#define PLAYER_OUTFIT_ISLANDER 2
#define PLAYER_OUTFIT_EXPLORER 3
#define PLAYER_OUTFIT_NIGHT_RUNNER 4
#define PLAYER_OUTFIT_COUNT 5
''')
    if recolor:
        lacking = [C for _, C, _, _ in LOOKS if f'gPlayerLookPal_{C}[' not in p.get(h)]
        if lacking:
            p.before_last(h, '#endif', ''.join(f'extern u16 gPlayerLookPal_{C}[16];\n' for C in lacking) + '\n')

    # 7. save data: the outfit needs 3 bits
    g = 'include/global.h'
    m = re.search(r'u8 playerOutfit:(\d+);', p.get(g))
    if int(m[1]) < 3:
        more = 3 - int(m[1])
        u = re.search(r'u8 playerLookUnused:(\d+);', p.get(g))
        if not u or int(u[1]) < more:
            sys.exit(f'{g}: no {more} spare bits next to playerOutfit; make room there first')
        p.sub(g, m[0], 'u8 playerOutfit:3;')
        left = int(u[1]) - more
        p.sub(g, u[0], f'u8 playerLookUnused:{left};' if left else '// no spare bits left')

    # 8. avatar tables
    a = 'src/field_player_avatar.c'
    s = f'// {MARK}\nstatic const u16 sExtraOutfitGfxIds[PLAYER_OUTFIT_COUNT - PLAYER_OUTFIT_ISLANDER][PLAYER_AVATAR_STATE_VSSEEKER + 1][GENDER_COUNT] =\n{{\n'
    for n, C in NAMES:
        k = 'NIGHT_RUNNER' if n == 'runner' else n.upper()
        s += f'    [PLAYER_OUTFIT_{k} - PLAYER_OUTFIT_ISLANDER] =\n    {{\n'
        s += ''.join(f'        [PLAYER_AVATAR_STATE_{st}] = {{OBJ_EVENT_GFX_{n.upper()}_M_{x}, OBJ_EVENT_GFX_{n.upper()}_F_{x}}},\n' for st, x in STATES)
        s += '    },\n'
    s += '};\n\n'
    p.sub(a, 'static const u8 sFRLGAvatarGfxIds[GENDER_COUNT] =\n', s + 'static const u8 sFRLGAvatarGfxIds[GENDER_COUNT] =\n')
    p.sub(a, '} sPlayerAvatarGfxToStateFlag[2][GENDER_COUNT][5] =', '} sPlayerAvatarGfxToStateFlag[PLAYER_OUTFIT_COUNT][GENDER_COUNT][5] =')
    s = f'  // {MARK}\n'
    for n, C in NAMES:
        k = 'NIGHT_RUNNER' if n == 'runner' else n.upper()
        s += f'  [PLAYER_OUTFIT_{k}] =\n  {{\n'
        for gd, l in (('MALE', 'M'), ('FEMALE', 'F')):
            s += f'    [{gd}] =\n    {{\n' + ''.join(
                f'        {{OBJ_EVENT_GFX_{n.upper()}_{l}_{x}, PLAYER_AVATAR_FLAG_{fl}}},\n' for x, fl in
                (('NORMAL', 'ON_FOOT'), ('BIKE', 'MACH_BIKE'), ('BIKE', 'ACRO_BIKE'), ('SURF', 'SURFING'), ('SURF', 'UNDERWATER'))) + '    },\n'
        s += '  },\n'
    tail = '''        {OBJ_EVENT_GFX_MAY_UNDERWATER, PLAYER_AVATAR_FLAG_UNDERWATER},
    }
  }
};
'''
    p.sub(a, tail, tail[:-len('  }\n};\n')] + '  },\n' + s + '};\n')
    hoenn = '''    if (gSaveBlock2Ptr->playerOutfit == PLAYER_OUTFIT_HOENN) // Shining Helix: outfit 2
        return sHoennOutfitGfxIds[state][gender];
'''
    p.sub(a, hoenn, hoenn + f'''    if (GetPlayerOutfit() >= PLAYER_OUTFIT_ISLANDER) // {MARK}
        return sExtraOutfitGfxIds[GetPlayerOutfit() - PLAYER_OUTFIT_ISLANDER][state][gender];
''')
    fn = 'u16 GetRivalAvatarGraphicsIdByStateIdAndGender(u8 state, enum Gender gender)\n'
    p.sub(a, fn, f'''// {MARK}. A save with an outfit number that does not exist gets the first outfit.
static u32 GetPlayerOutfit(void)
{{
    u32 outfit = gSaveBlock2Ptr->playerOutfit;

    return outfit < PLAYER_OUTFIT_COUNT ? outfit : PLAYER_OUTFIT_KANTO;
}}

''' + fn)
    t = p.get(a)
    if t.count('    u32 outfit = gSaveBlock2Ptr->playerOutfit;\n\n    for') != 2:
        sys.exit(f'{a}: the two outfit lookups changed')
    p.files[a] = t.replace('    u32 outfit = gSaveBlock2Ptr->playerOutfit;\n\n    for', '    u32 outfit = GetPlayerOutfit();\n\n    for')
    case = '    case OBJ_EVENT_GFX_GREEN_VS_SEEKER_BIKE:\n        return FEMALE;\n'
    p.sub(a, case, '    case OBJ_EVENT_GFX_GREEN_VS_SEEKER_BIKE:\n' + ''.join(
        f'    case OBJ_EVENT_GFX_{U}_{s}:\n' for _, _, U, g in LOOKS if g == 'f' for s, *_ in INFOS) + '        return FEMALE;\n')

    # 9. fishing: these pictures sit 7 / 5 pixels off centre in the frames with a long rod
    f = 'src/fishing.c'
    old = '''    if (gPlayerAvatar.flags & PLAYER_AVATAR_FLAG_SURFING)
        SetSurfBlob_PlayerOffset(gObjectEvents[gPlayerAvatar.objectEventId].fieldEffectSpriteId, TRUE, playerSprite->y2);
}
'''
    p.sub(f, old, f'''    if (gSaveBlock2Ptr->playerOutfit >= PLAYER_OUTFIT_ISLANDER) // {MARK}
    {{
        playerSprite->x2 = (animType == 2 || animType == 3) ? 7 : 0;
        if (GetPlayerFacingDirection() == DIR_WEST)
            playerSprite->x2 = -playerSprite->x2;
        playerSprite->y2 = (animType == 10 || animType == 11) ? 5 : 0;
    }}
''' + old)
    if 'player_appearance.h' not in p.get(f):
        p.sub(f, '#include "random.h"\n', '#include "player_appearance.h"\n#include "random.h"\n')
    return recolor


NEEDS = '''
Still needed from the owner of player_appearance.c / make_tables.py:
 1. make_tables.py VARIANTS, six rows, all with the same slots:
%s
 2. enum PlayerLookVariant: PLAYER_LOOK_%s (before the COUNT)
 3. EWRAM u16 gPlayerLookPal_<Name>[16] for %s,
    their OBJ_EVENT_PAL_TAG_* in sPlayerLookTags, sBuffers in ApplyNow and a BuildPalette line each
    (base = gObjectEventPal_<Name>).
 4. PlayerAppearance_Cycle: playerOutfit = (playerOutfit + 1) %% PLAYER_OUTFIT_COUNT instead of ^= 1,
    and five outfit names in PlayerAppearance_BufferSummary.
 5. hair colours go to slots 4, 5, 6 (light, mid, dark) of these six palettes.
When gPlayerLookPal_IslanderM is there, run this script and it links the recoloured palettes by itself.
''' % ('\n'.join(f"      ('{U}', 'player_{n}', [1, 2, 3], [7, 8, 9], [10, 11])," for n, _, U, _ in LOOKS),
       ', PLAYER_LOOK_'.join(U for _, _, U, _ in LOOKS), ', '.join(C for _, C, _, _ in LOOKS))

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--hook', action='store_true')
    ap.add_argument('--root', default=os.path.abspath(os.path.join(HERE, '..', '..', '..')))
    a = ap.parse_args()
    p = Project(a.root)
    recolor = edit(p)
    if a.hook:
        p.write()
    print(('changed: ' if a.hook else 'check only, nothing written; would change: ') + ', '.join(
        k for k in p.files if k != 'src/player_appearance.c'))
    print('colours:', 'recoloured from the save' if recolor else 'fixed palettes (player_appearance.c does not know these outfits yet)')
    if not recolor:
        print(NEEDS)
