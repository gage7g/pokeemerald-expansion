#!/usr/bin/env python3
"""Shining Helix: puts scenes 13 to 19 (data/scripts/helix_after.inc) into the maps: one year later at home, the way into the new Victory Road,
the ferry stop on Magmaw, Kairi and the Hall of Fame, the old Victory Road, G-649.
Run from anywhere. Safe to run again. Run it AFTER victory.py, link_victory.py, walkers.py, quests.py, tide_quests.py and after the raid's own script."""
import json, os, re, struct, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..', '..')); sys.path[:0] = [HERE, 'dev_scripts/maps']

rd = lambda p: open(p, encoding='utf-8').read()
def wr(p, s):
    if not os.path.exists(p) or rd(p) != s: open(p, 'w', encoding='utf-8').write(s); print('wrote', p)
MP = 'data/maps/%s/map.json'; SC = 'data/maps/%s/scripts.inc'
def save(m, j): wr(MP % m, json.dumps(j, indent=2, ensure_ascii=False) + '\n')
def sub(p, a, b, have=None):
    """replace a by b once; `have` (or b) proves that it was done before"""
    s = rd(p)
    if (have or b) in s: return
    assert s.count(a) == 1, (p, s.count(a), a); wr(p, s.replace(a, b))


# ================================================================== map scripts and people
def hook(m, setup=None, frame=()):
    """call `setup` first in the ON_TRANSITION script, put rows (var, value, script) into the ON_FRAME table; makes what is missing"""
    p = SC % m; s = rd(p); n = re.search(r'^(\w+)_MapScripts::', s, re.M)[1]; a, b = s.index(n + '_MapScripts::'), 0
    def table(kind):
        t = re.search(r'\tmap_script MAP_SCRIPT_%s, (\w+)\n' % kind, s); return t and t[1]
    def add(kind, label, body):
        nonlocal s
        i = s.index('\t.byte 0\n', s.index(n + '_MapScripts::')); s = s[:i] + '\tmap_script MAP_SCRIPT_%s, %s\n' % (kind, label) + s[i:]
        i = s.index('\t.byte 0\n', i) + len('\t.byte 0\n'); s = s[:i] + '\n%s:\n%s' % (label, body) + s[i:]
    if setup and '\tcall %s\n' % setup not in s:
        l = table('ON_TRANSITION')
        if not l: l = n + '_OnTransition'; add('ON_TRANSITION', l, '\tend\n')
        s = re.sub(r'^(%s::?[^\n]*\n)' % l, lambda k: k[1] + '\tcall %s\n' % setup, s, count=1, flags=re.M)
    for var, val, scr in frame:
        row = '\tmap_script_2 %s, %s, %s\n' % (var, val, scr)
        if row in s: continue
        l = table('ON_FRAME_TABLE')
        if not l: l = n + '_OnFrame'; add('ON_FRAME_TABLE', l, '\t.2byte 0\n')
        s = re.sub(r'^(%s::?[^\n]*\n)' % l, lambda k: k[1] + row, s, count=1, flags=re.M)
    wr(p, s)

def first(m, label, line):
    """put `line` at the very start of a script of the map"""
    p = SC % m; s = rd(p)
    if line in s: return
    s, k = re.subn(r'^(%s::[^\n]*\n)' % label, lambda q: q[1] + line, s, count=1, flags=re.M); assert k, (m, label); wr(p, s)

def person(m, lid, gfx, x, y, script, flag='0', move='FACE_DOWN', elevation=3):
    j = json.loads(rd(MP % m)); o = dict(local_id=lid, type='object', graphics_id='OBJ_EVENT_GFX_' + gfx, x=x, y=y, elevation=elevation, movement_type='MOVEMENT_TYPE_' + move, movement_range_x=0, movement_range_y=0,
                                         trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script=script, flag=flag)
    i = next((i for i, q in enumerate(j['object_events']) if q.get('local_id') == lid), None)
    if i is None: j['object_events'].append(o)
    else: j['object_events'][i] = o
    assert len(j['object_events']) <= 64, m; save(m, j)

def edit(m, script, **kw):
    """change an existing person (found by script)"""
    j = json.loads(rd(MP % m)); o = next(o for o in j['object_events'] if o['script'] == script)
    n = dict(local_id=kw.pop('local_id'), **o) if 'local_id' in kw and 'local_id' not in o else dict(o); n.update(kw); j['object_events'][j['object_events'].index(o)] = n; save(m, j)

def layout(m): lid = json.loads(rd(MP % m))['layout']; return next(l for l in json.loads(rd('data/layouts/layouts.json'))['layouts'] if l.get('id') == lid)
def solid(m, cells):
    l = layout(m); p = l['blockdata_filepath']; d = bytearray(open(p, 'rb').read()); o = bytes(d)
    for x, y in cells: i = 2 * (y * l['width'] + x); struct.pack_into('<H', d, i, struct.unpack_from('<H', d, i)[0] | 0x400)
    if d != o: open(p, 'wb').write(d); print('wrote', p)
def free(m, x, y): l = layout(m); return not struct.unpack_from('<H', open(l['blockdata_filepath'], 'rb').read(), 2 * (y * l['width'] + x))[0] & 0xc00


# ================================================================== pictures: G-649 in its pod, and its walking colors
GEN = 'graphics/pokemon/genesect/'
def pal(p): return [tuple(int(v) for v in l.split()) for l in rd(p).replace('\r', '').split('\n')[3:19]]
def wpal(p, c): wr(p, 'JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % tuple(v) for v in c))
def art():
    normal, syn, ow = pal(GEN + 'normal.pal'), pal(GEN + 'synthetic.pal'), pal(GEN + 'overworld_normal.pal')
    dist = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
    c = [ow[0]] + [syn[min(range(1, 15), key=lambda i: dist(normal[i], v))] for v in ow[1:]]; wpal(GEN + 'overworld_synthetic.pal', c)
    import victory_rooms as vr
    im = vr.pod().convert('RGBA'); big = Image.new('RGBA', (64, 64)); big.alpha_composite(im, (0, 0)); px = big.load()
    liquid = ((36, 32, 72), (56, 48, 112), (88, 80, 160))                                   # dark violet water behind the glass, lighter below
    for y in range(13, 45):
        for x in range(10, 38):
            if y > 38 and ((x - 23.5) / 14) ** 2 + ((y - 38.5) / 5.5) ** 2 > 1: continue
            px[x, y] = (*liquid[min(2, (y - 13 + (x + y) % 2 * 4) // 12)], 255)
    g = Image.open(GEN + 'overworld.png').crop((0, 0, 32, 32)); q = g.load()
    for y in range(32):
        for x in range(32):
            if q[x, y]: 
                if 13 <= 11 + y < 45 and 10 <= 8 + x < 38: px[8 + x, 11 + y] = (*c[q[x, y]], 255)
    for x, y in ((12, 40), (13, 33), (35, 36), (34, 28), (12, 25), (31, 41)): px[x, y] = (176, 216, 232, 255)     # bubbles
    for y in range(14, 40): px[10, y] = px[37, y] = (112, 152, 184, 255)                     # the edge of the glass
    for i in range(10):                                                                      # shine
        for k in (0, 1): px[13 + i // 3 + k, 24 - i] = (176, 216, 232, 255)
    rgb = Image.new('RGB', big.size, (255, 0, 255)); rgb.paste(big, mask=big.split()[3])
    keep = big.split()[3].load(); body = Image.new('RGB', (64, 64), (0, 0, 0)); body.paste(big, mask=big.split()[3])
    qz = body.quantize(15, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); cols = qz.getpalette()[:45]; z = qz.load()
    out = Image.new('P', (64, 64), 0); w = out.load()
    for y in range(64):
        for x in range(64): w[x, y] = z[x, y] + 1 if keep[x, y] > 127 else 0
    cols = [(152, 208, 160)] + [tuple(v & 0xf8 for v in cols[i:i + 3]) for i in range(0, 45, 3)]; cols += [(0, 0, 0)] * (16 - len(cols)); out.putpalette(sum(map(list, cols), []))
    p = 'graphics/object_events/pics/misc/genesect_pod.png'
    if not os.path.exists(p) or list(Image.open(p).getdata()) != list(out.getdata()): out.save(p, bits=4); print('wrote', p)
    wpal('graphics/object_events/palettes/genesect_pod.pal', cols)
    OBJ = 'src/data/object_events/object_event_'; C = 'include/constants/event_objects.h'; s = rd(C)
    def before(path, anchor, text, have):
        t = rd(path)
        if have in t: return
        k = re.search(anchor, t, re.M); assert k, (path, anchor); wr(path, t[:k.start()] + text + t[k.start():])
    if 'OBJ_EVENT_PAL_TAG_GENESECT_POD' not in s:
        used = {int(v, 16) for v in re.findall(r'^#define OBJ_EVENT_PAL_TAG_\w+\s+(0x[0-9A-Fa-f]+)', s, re.M)}; tag = next(v for v in range(0x11C0, 0x11FF) if v not in used)
        before(C, r'^#define OBJ_EVENT_PAL_TAG_DEOXYS_CHAMBER', '#define OBJ_EVENT_PAL_TAG_GENESECT_POD            0x%04X\n' % tag, 'OBJ_EVENT_PAL_TAG_GENESECT_POD')
    before(C, r'^\s*NUM_OBJ_EVENT_GFX,', '    OBJ_EVENT_GFX_GENESECT_POD, // Shining Helix: G-649, old champion\'s room\n', 'OBJ_EVENT_GFX_GENESECT_POD')
    before(OBJ + 'graphics.h', r'^const u16 gObjectEventPal_DeoxysChamber\[\]', 'const u16 gObjectEventPal_GenesectPod[] = INCGFX_U16("graphics/object_events/palettes/genesect_pod.pal", ".gbapal");\n'
           'const u32 gObjectEventPic_GenesectPod[] = INCGFX_U32("graphics/object_events/pics/misc/genesect_pod.png", ".4bpp");\n', 'gObjectEventPal_GenesectPod')
    before(OBJ + 'pic_tables.h', r'^static const struct SpriteFrameImage sPicTable_DeoxysChamber\[\]', 'static const struct SpriteFrameImage sPicTable_GenesectPod[] = {\n    obj_frame_tiles(gObjectEventPic_GenesectPod),\n};\n\n', 'sPicTable_GenesectPod')
    t = rd(OBJ + 'graphics_info.h'); k = re.search(r'const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber = \{.*?\n\};\n\n', t, re.S)[0]
    before(OBJ + 'graphics_info.h', r'^const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber', k.replace('DeoxysChamber', 'GenesectPod').replace('DEOXYS_CHAMBER', 'GENESECT_POD').replace('SHADOW_SIZE_M', 'SHADOW_SIZE_NONE' if 'SHADOW_SIZE_NONE' in t else 'SHADOW_SIZE_M'), 'gObjectEventGraphicsInfo_GenesectPod')
    before(OBJ + 'graphics_info_pointers.h', r'^extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_DeoxysChamber;', 'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_GenesectPod;\n', 'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_GenesectPod;')
    before(OBJ + 'graphics_info_pointers.h', r'^\s*\[OBJ_EVENT_GFX_DEOXYS_CHAMBER\]', '    [OBJ_EVENT_GFX_GENESECT_POD] =              &gObjectEventGraphicsInfo_GenesectPod,\n', '[OBJ_EVENT_GFX_GENESECT_POD]')
    before('src/event_object_movement.c', r'^\s*\{gObjectEventPal_DeoxysChamber\b', '    {gObjectEventPal_GenesectPod,           OBJ_EVENT_PAL_TAG_GENESECT_POD},\n', 'gObjectEventPal_GenesectPod')
    before('src/data/graphics/pokemon.h', r'^\s*const u16 gSyntheticOverworldPalette_Nidorino\[\]', '    const u16 gSyntheticOverworldPalette_Genesect[] = INCGFX_U16("graphics/pokemon/genesect/overworld_synthetic.pal", ".gbapal");\n', 'gSyntheticOverworldPalette_Genesect')


# ================================================================== the teams of the old Victory Road
def teams():
    d, p = rd('dev_scripts/gen4/wip/finale/trainers_draft.party'), 'src/data/trainers_frlg.party'; s = rd(p)
    def block(t, k): a = t.index('=== TRAINER_%s ===' % k); b = re.search(r'\n(?=/\*|=== )', t[a:] + '\n=== '); return a, a + b.start()
    for k in ('HELIX_ADMIN_GENE_3', 'HELIX_ADMIN_LOCUS_3', 'HELIX_ADMIN_VECTOR_3', 'HELIX_ADMIN_CODON_3', 'HELIX_BOSS_OCTAVIAN_POSTGAME'):
        (a, b), (x, y) = block(s, k), block(d, k); new = d[x:y].rstrip('\n') + '\n'
        pic = re.search(r'^Pic: .*$', s[a:b], re.M)[0]; new = re.sub(r'^Pic: .*$', pic, new, flags=re.M)      # keep the pictures the game has by now
        s = s[:a] + new + s[b:]
    wr(p, s)


# ================================================================== all maps
def maps():
    # 13 home
    H = 'PalletTown_PlayersHouse_1F_Frlg'
    person(H, 'LOCALID_AFTER_HOME_TYLER', 'RIVAL_TYLER', 4, 9, '0x0', 'FLAG_TEMP_1F', 'FACE_UP'); hook(H, 'SHA_Home_Setup', [('VAR_SH_FINALE', 'SHF_ST_HOME', 'SHA_Home_EventScript_Morning')])
    # 14 Magmaw and the ferry
    p = 'data/scripts/sh_ferry.inc'; s = rd(p)
    if 'FerryAsk6' not in s:
        i = s.index('SH_EventScript_FerryAsk5::'); j = s.index('SH_EventScript_FerryNone::'); wr(p, s[:i] + s[i:j].replace('SH_EventScript_FerryNone', 'SH_EventScript_FerryAsk6') + s[j:])
    person('Magmaw', 'LOCALID_AFTER_OFFICER', 'ROOKIE_OFFICER', 22, 12, 'SHA_League_EventScript_Officer', 'FLAG_TEMP_1F'); hook('Magmaw', 'SHA_Magmaw_Setup')
    for k in ('Boatman', 'Sign'): first('Magmaw', 'Magmaw_EventScript_' + k, '\tgoto_if_ge VAR_SH_FINALE, SHF_ST_LEAGUE, SHA_Magmaw_EventScript_%s\n' % k)
    assert free('Magmaw', 21, 13) and free('Magmaw', 32, 57)
    # HELIX people who had no flag of their own are gone a year later
    ours = ('Tidemark', 'Duskmurk', 'Gloamreach', 'Hollowed', 'Glacia', 'Frostbite', 'DuneScar', 'Aegis', 'Lumara', 'CloudRidge', 'Drake', 'Magmaw', 'Pyro', 'HelixTower', 'Nightfall')
    for m in sorted(os.listdir('data/maps')):
        if not m.startswith(ours) or not os.path.exists(MP % m): continue
        j = json.loads(rd(MP % m)); k = 0
        for o in j['object_events'] if 'object_events' in j else []:
            if o.get('flag') == '0' and (o['graphics_id'].startswith('OBJ_EVENT_GFX_HELIX_GRUNT') or m == 'Magmaw' and re.search(r'_(Arnie|Simon|Lewis)$', o['script'])): o['flag'] = 'FLAG_SHA_YEAR_LATER'; k += 1
        if k: save(m, j)
    # 15 Kairi and the Hall of Fame
    p = SC % 'MareaLeague_ChampionHall'
    sub(p, 'call_if_unset FLAG_IS_CHAMPION, MareaLeague_ChampionHall_EventScript_Intro\n', 'call_if_unset FLAG_IS_CHAMPION, SHA_Champion_EventScript_Intro\n')
    sub(p, '\tmsgbox MareaLeague_ChampionHall_Text_After\n', '\tcall SHA_Champion_EventScript_After\n')
    sub(SC % 'MareaLeague_HallOfFame', '\tsetflag FLAG_IS_CHAMPION\n', '\tcall SHA_Fame_EventScript_Champion\n\tsetflag FLAG_IS_CHAMPION\n')
    P = 'MareaLeague_Plaza'                                                             # the short scene before the credits
    person(P, 'LOCALID_AFTER_PLAZA_TYLER', 'RIVAL_TYLER', 18, 9, '0x0', 'FLAG_TEMP_1E'); person(P, 'LOCALID_AFTER_PLAZA_KAIRI', 'CHAMPION_KAIRI', 18, 9, '0x0', 'FLAG_TEMP_1F')
    hook(P, 'SHA_Plaza_Setup', [('VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR', '1', 'SHA_Plaza_EventScript_Credits')])
    hook('TidemarkTown', None, [('VAR_SHA_CALL', '1', 'SHA_Tidemark_EventScript_PikeCalls')])
    # 16 the closed road in Lumara
    edit('LumaraCity', 'LumaraCity_EventScript_RoadGuard', local_id='LOCALID_LUMARA_ROAD_GUARD', flag='0'); first('LumaraCity', 'LumaraCity_EventScript_RoadGuard', '\tgoto SHA_Lumara_EventScript_RoadGuard\n')
    person('LumaraCity', 'LOCALID_AFTER_ROAD_PIKE', 'CHIEF_PIKE', 13, 16, '0x0', 'FLAG_TEMP_1F', 'FACE_UP'); hook('LumaraCity', 'SHA_Lumara_Setup'); assert all(free('LumaraCity', x, y) for x, y in ((11, 13), (12, 13), (13, 13), (13, 14)))
    # 17 the four rooms, the door with the lamps
    O = 'OldVictoryRoad_2F'
    for n, x, y in (('GENE', 13, 28), ('LOCUS', 17, 10), ('VECTOR', 46, 10), ('CODON', 50, 28)):
        assert free(O, x, y); person(O, 'LOCALID_AFTER_' + n, 'HELIX_' + n, x, y, 'SHA_Old_EventScript_' + n.capitalize(), 'FLAG_SHA_ARRESTED')
    O = 'OldVictoryRoad_3F'; j = json.loads(rd(MP % O)); j['coord_events'] = [c for c in j['coord_events'] if c['script'] != 'SHA_Old_EventScript_FourLamps'] + [dict(type='trigger', x=29, y=9, elevation=3, var='VAR_TEMP_1', var_value='0', script='SHA_Old_EventScript_FourLamps')]; save(O, j); assert free(O, 29, 9)
    # 18, 19 the old champion's room
    O = 'OldVictoryRoad_Champion'; j = json.loads(rd(MP % O)); j['coord_events'] = []
    for b in j['bg_events']:
        if b.get('script', '').endswith('_Pod'): b['y'] = 13                          # they were behind the pod
    save(O, j); solid(O, [(x, y) for x in (17, 18, 19) for y in (11, 12)])
    s = rd(SC % O); a = s.find('@ ===== HOOKS'); b = s.find('OldVictoryRoad_Champion_EventScript_Throne::')
    if a >= 0: s = s[:a] + s[b:]
    s = s.replace('.string "The pod is open. The glass broke\\n"\n\t.string "from the inside.$"', '.string "The pod of G-649. The glass broke\\n"\n\t.string "from the inside.$"'); wr(SC % O, s)
    person(O, 'LOCALID_AFTER_OCTAVIAN', 'HELIX_OCTAVIAN', 18, 15, '0x0', 'FLAG_SHA_ARRESTED', 'FACE_UP')
    person(O, 'LOCALID_AFTER_POD', 'GENESECT_POD', 18, 13, '0x0', 'FLAG_SHA_POD_OPEN', 'NONE')
    person(O, 'LOCALID_AFTER_GENESECT', 'SPECIES(GENESECT)', 18, 14, '0x0', 'FLAG_TEMP_1E')
    person(O, 'LOCALID_AFTER_PIKE', 'CHIEF_PIKE', 11, 22, '0x0', 'FLAG_TEMP_1F', 'FACE_UP')
    for x, y in ((11, 15), (16, 15), (18, 14), (18, 16), (16, 14), (17, 14), (16, 16), (11, 16)): assert free(O, x, y), (x, y)
    hook(O, 'SHA_OldChampion_Setup', [('VAR_SH_FINALE', 'SHF_ST_OLD_ROAD', 'SHA_OldChampion_EventScript_Octavian'), ('VAR_SH_FINALE', 'SHF_ST_GENESECT', 'SHA_OldChampion_EventScript_GenesectAgain')])
    # Almond hands over G-649 if it had no room
    p = SC % 'PalletTown_ProfessorOaksLab_Frlg'; sub(p, '\tcall SH_EventScript_AlmondQuests\t@ quest book\n', '\tcall_if_set FLAG_SHF_GENESECT_WAITS, SHA_Lab_EventScript_Waiting\n\tcall SH_EventScript_AlmondQuests\t@ quest book\n')


# ================================================================== constants and code
def code():
    p = 'include/constants/helix_story.h'; s = rd(p)
    if 'FLAG_SHA_ARRESTED' not in s:
        i = s.index('#endif // GUARD_CONSTANTS_HELIX_STORY_H')
        wr(p, s[:i] + '''// ---- one year later and after (data/scripts/helix_after.inc)
#define FLAG_SHA_ARRESTED        FLAG_0x3B0   // Octavian and the four admins are in jail: hides them in the old Victory Road
#define FLAG_SHA_POD_OPEN        FLAG_0x3B1   // G-649 broke its pod
#define FLAG_SHA_YEAR_LATER      FLAG_0x3B2   // the year has passed: hides the HELIX people who have no flag of their own
#define VAR_SHA_CALL             VAR_0x40A6   // 1: Pike will call the new champion, 2: he did

''' + s[i:])
    sub('data/map_events.s', '#include "constants/vars.h"\n', '#include "constants/vars.h"\n#include "constants/helix_story.h"\n', 'helix_story.h')
    sub('data/event_scripts.s', '\t.include "data/scripts/helix_admin_scenes.inc"\n', '\t.include "data/scripts/helix_admin_scenes.inc"\n\t.include "data/scripts/helix_after.inc"\n', 'helix_after.inc')
    # quest book
    p = 'include/constants/quests.h'; s = rd(p)
    if 'MAIN_QUEST_OLD_ROAD' not in s:
        n = int(re.search(r'#define MAIN_QUEST_COUNT\s+(\d+)', s)[1]); wr(p, re.sub(r'#define MAIN_QUEST_COUNT\s+\d+', '#define MAIN_QUEST_OLD_ROAD         %d // after the League; when it is done the step goes back to MAIN_QUEST_DONE\n#define MAIN_QUEST_COUNT            %d' % (n, n + 1), s))
    sub('src/data/quests.h', '    [MAIN_QUEST_DONE] =\n', '''    [MAIN_QUEST_OLD_ROAD] =
    {
        .title = COMPOUND_STRING("The Old Victory Road"),
        .where = COMPOUND_STRING("Lights in the closed Victory\\nRoad! Talk to the worker in\\pthe north-west of Lumara\\nCity.\\pSearch the four old rooms,\\nthen the champion's room."),
        .done = 0,
    },
    [MAIN_QUEST_DONE] =
''', '[MAIN_QUEST_OLD_ROAD]')


if __name__ == '__main__':
    code(); art(); teams(); maps(); print('story_after: done')
