#!/usr/bin/env python3
"""Shining Helix: registers a 32x32, 9-frame person sprite as an object event graphic.
Usage: add_person_gfx.py CONST_NAME CamelName file_stem 0xPALTAG   (run from the repo root; safe to re-run)"""
import sys

def edit(p, old, new):
    s = open(p).read()
    assert old in s, (p, old[:60])
    open(p, 'w').write(s.replace(old, new, 1))

const, camel, stem, tag = sys.argv[1:5]
if 'OBJ_EVENT_GFX_%s,' % const in open('include/constants/event_objects.h').read():
    sys.exit(0)
edit('include/constants/event_objects.h', '    NUM_OBJ_EVENT_GFX,', '    OBJ_EVENT_GFX_%s,\n    NUM_OBJ_EVENT_GFX,' % const)
edit('include/constants/event_objects.h', '#define OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER', '#define OBJ_EVENT_PAL_TAG_%s %s\n#define OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER' % (const, tag))
edit('src/data/object_events/object_event_graphics.h', 'const u16 gObjectEventPal_DeoxysChamber[]',
     'const u16 gObjectEventPal_%s[] = INCGFX_U16("graphics/object_events/palettes/%s.pal", ".gbapal");\n'
     'const u32 gObjectEventPic_%s[] = INCGFX_U32("graphics/object_events/pics/people/%s.png", ".4bpp", "-mwidth 4 -mheight 4");\n'
     'const u16 gObjectEventPal_DeoxysChamber[]' % (camel, stem, camel, stem))
edit('src/data/object_events/object_event_pic_tables.h', 'static const struct SpriteFrameImage sPicTable_DeoxysChamber[] = {',
     'static const struct SpriteFrameImage sPicTable_%s[] = {\n' % camel +
     ''.join('    overworld_frame(gObjectEventPic_%s, 4, 4, %d),\n' % (camel, i) for i in range(9)) +
     '};\n\nstatic const struct SpriteFrameImage sPicTable_DeoxysChamber[] = {')
edit('src/data/object_events/object_event_graphics_info.h', 'const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber = {', '''const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s = {
    .tileTag = TAG_NONE,
    .paletteTag = OBJ_EVENT_PAL_TAG_%s,
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,
    .size = 512,
    .width = 32,
    .height = 32,
    .paletteSlot = PALSLOT_NPC_SPECIAL,
    .shadowSize = SHADOW_SIZE_M,
    .inanimate = FALSE,
    .compressed = FALSE,
    .tracks = TRACKS_FOOT,
    .oam = &gObjectEventBaseOam_32x32,
    .subspriteTables = sOamTables_32x32,
    .anims = sAnimTable_Standard,
    .images = sPicTable_%s,
};

const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber = {''' % (camel, const, camel))
edit('src/data/object_events/object_event_graphics_info_pointers.h', 'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber;',
     'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber;\nextern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s;' % camel)
edit('src/data/object_events/object_event_graphics_info_pointers.h', '    [OBJ_EVENT_GFX_DEOXYS_CHAMBER] =           &gObjectEventGraphicsInfo_DeoxysChamber,',
     '    [OBJ_EVENT_GFX_DEOXYS_CHAMBER] =           &gObjectEventGraphicsInfo_DeoxysChamber,\n    [OBJ_EVENT_GFX_%s] = &gObjectEventGraphicsInfo_%s,' % (const, camel))
edit('src/event_object_movement.c', '    {gObjectEventPal_DeoxysChamber,         OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER},',
     '    {gObjectEventPal_DeoxysChamber,         OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER},\n    {gObjectEventPal_%s, OBJ_EVENT_PAL_TAG_%s},' % (camel, const))
print('added', const)
