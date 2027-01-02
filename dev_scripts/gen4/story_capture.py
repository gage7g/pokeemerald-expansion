#!/usr/bin/env python3
"""The central story part (tower lab, loss, cells of Magmaw, breakout, Shadow Lugia, home): puts it into the maps.
Run from the repo root after hook_scenes / quests / tide_quests (everything that writes these maps again). Safe to run again.
    python3 dev_scripts/gen4/story_capture.py            build and check
    python3 dev_scripts/gen4/story_capture.py --check    only check
What it writes
- new maps Magmaw_Cells (same layout as Magmaw_Hideout_B2F) and HelixLab_Flashback (same layout as HelixOpening_Lab)
- hooks (lines ending in '@ capture') and people in HelixTower_B4F, HelixTower_Elevator, CloudRidge, Magmaw, LumaraCity, the gyms 6 and 7
- healing places HEAL_LOCATION_MAGMAW (pier) and HEAL_LOCATION_MAGMAW_CELLS, the teams of the two breakout guards, the quest book step
- walking colors of the Helix shinies in the cells
The scenes themselves are written by hand in data/scripts/story_capture.inc, the C helpers in src/helix_story.c."""
import json, os, re, struct, sys
sys.path.insert(0, 'dev_scripts/maps')
import shmap
from shmap import obj, trainer, sign, header

TAG = '\t@ capture'
CELLS, FLASH = 'Magmaw_Cells', 'HelixLab_Flashback'
problems = []
G = 'OBJ_EVENT_GFX_'
UP, DOWN, LEFT, RIGHT = ('MOVEMENT_TYPE_FACE_' + d for d in ('UP', 'DOWN', 'LEFT', 'RIGHT'))


def rd(p): return open(p, encoding='utf-8').read()
def wr(p, t):
    if not os.path.exists(p) or rd(p) != t: open(p, 'w', encoding='utf-8').write(t); print('wrote', p)
def jrd(m): return json.load(open('data/maps/%s/map.json' % m))
def jwr(m, d):
    p = 'data/maps/%s/map.json' % m
    t = json.dumps(d, indent=2) + '\n'
    if rd(p) != json.dumps(json.loads(rd(p)), indent=2) + '\n': t = json.dumps(d, indent=2, ensure_ascii=False) + '\n'
    wr(p, t)


# ================================================================ new maps
def trig(x, y, value, script):
    return {'type': 'trigger', 'x': x, 'y': y, 'elevation': 3, 'var': 'VAR_SH_STORY', 'var_value': value, 'script': script}


def cells():
    e = 'SH_Cells_EventScript_'
    o = [obj(G + 'VAR_1', 57, 22, e + 'Worker1', DOWN, 'LOCALID_CELL_WORKER_1'),
         obj(G + 'VAR_2', 41, 20, e + 'Worker2', UP, 'LOCALID_CELL_WORKER_2'),
         obj(G + 'VAR_3', 25, 29, e + 'Worker3', DOWN, 'LOCALID_CELL_WORKER_3'),
         obj(G + 'VAR_4', 29, 31, e + 'Worker4', DOWN, 'LOCALID_CELL_WORKER_4'),
         obj(G + 'OLD_MAN_2', 45, 18, e + 'OldMan', DOWN, 'LOCALID_CELL_OLD_MAN'),
         obj(G + 'HELIX_GRUNT_M', 52, 21, '0x0', UP, 'LOCALID_CELL_GUARD', flag='FLAG_TEMP_2'),
         obj(G + 'HELIX_LOCUS', 52, 20, '0x0', UP, 'LOCALID_CELL_LOCUS', flag='FLAG_TEMP_3'),
         obj(G + 'RIVAL_TYLER', 38, 21, '0x0', RIGHT, 'LOCALID_CELL_TYLER', flag='FLAG_TEMP_4'),
         obj(G + 'HELIX_OCTAVIAN', 51, 34, '0x0', UP, 'LOCALID_CELL_OCTAVIAN', flag='FLAG_TEMP_5'),
         obj(G + 'HELIX_VECTOR', 51, 40, '0x0', UP, 'LOCALID_CELL_VECTOR', flag='FLAG_TEMP_6'),
         obj(G + 'BREAKABLE_ROCK_FRLG', 55, 13, e + 'Rock', 'MOVEMENT_TYPE_LOOK_AROUND', 'LOCALID_CELL_ROCK', flag='FLAG_TEMP_7'),
         # the two breakout guards stand where you must pass them: the way out of the guard room, the mouth of cell six
         trainer(G + 'HELIX_GRUNT_F', 13, 23, e + 'Grunt1', LEFT, 6, local_id='LOCALID_CELL_GRUNT_1', flag='FLAG_TEMP_8'),
         trainer(G + 'HELIX_GRUNT_M', 54, 20, e + 'Grunt2', LEFT, 6, local_id='LOCALID_CELL_GRUNT_2', flag='FLAG_TEMP_8'),
         obj(G + 'HELIX_GRUNT_M', 7, 10, e + 'StairsGuard', DOWN, flag='FLAG_TEMP_9'),
         obj(G + 'HELIX_GRUNT_F', 36, 32, e + 'LadderGuard', DOWN, flag='FLAG_TEMP_9')]
    m = header('MAP_MAGMAW_CELLS', CELLS, 'LAYOUT_MAGMAW_HIDEOUT_B2F', 'MUS_RG_ROCKET_HIDEOUT', 'MAP_TYPE_UNDERGROUND', mapsec='MAPSEC_CINNABAR_ISLAND')
    m.update(allow_escaping=False, allow_cycling=False, connections=None, object_events=o, warp_events=[],
             coord_events=[trig(x, 10, v, e + s) for v, s in (('SH_ST_GET_BELT', 'HoleNoBelt'), ('SH_ST_RUN', 'Hole')) for x in (55, 56)],
             bg_events=[sign(x, y, e + 'Bed') for y in (13, 14) for x in (50, 51)] + [sign(45, 19, e + 'OldMan'), sign(14, 29, e + 'Belt'), sign(7, 9, e + 'Stairs'), sign(36, 32, e + 'Stairs')])
    s = '@ Made by dev_scripts/gen4/story_capture.py. The scenes are in data/scripts/story_capture.inc.\n%s_MapScripts::\n' % CELLS
    for k, v in (('LOAD', 'Load'), ('TRANSITION', 'Transition'), ('WARP_INTO_MAP_TABLE', 'Warp'), ('FRAME_TABLE', 'Frame')):
        s += '\tmap_script MAP_SCRIPT_ON_%s, SH_Cells_On%s\n' % (k, v)
    new_map(CELLS, m, s + '\t.byte 0\n', 'Magmaw_Hideout_B2F')


def flashback():
    o = [obj(G + 'DEOXYS_CHAMBER', 7, 12, '0x0', 'MOVEMENT_TYPE_NONE'),
         obj(G + 'HELIX_OCTAVIAN', 4, 15, '0x0', RIGHT, 'LOCALID_FLASHBACK_OCTAVIAN'),
         obj(G + 'HELIX_CODON', 11, 16, '0x0', LEFT, 'LOCALID_FLASHBACK_CODON'),
         obj(G + 'HELIX_VECTOR', 10, 15, '0x0', LEFT, 'LOCALID_FLASHBACK_VECTOR'),
         obj(G + 'SPECIES(LUGIA)', 7, 14, '0x0', DOWN, 'LOCALID_FLASHBACK_LUGIA'),
         obj(G + 'SPECIES(LUGIA_SHADOW)', 7, 14, '0x0', DOWN, 'LOCALID_FLASHBACK_SHADOW', flag='FLAG_TEMP_2')]
    m = header('MAP_HELIX_LAB_FLASHBACK', FLASH, 'LAYOUT_HELIX_OPENING_LAB', 'MUS_RG_SILPH', 'MAP_TYPE_INDOOR', mapsec='MAPSEC_CINNABAR_ISLAND')
    m.update(connections=None, object_events=o, warp_events=[], coord_events=[], bg_events=[])
    s = '@ Made by dev_scripts/gen4/story_capture.py. The scene is in data/scripts/story_capture.inc.\n%s_MapScripts::\n' % FLASH
    for k, v in (('TRANSITION', 'Transition'), ('WARP_INTO_MAP_TABLE', 'Warp'), ('FRAME_TABLE', 'Frame')):
        s += '\tmap_script MAP_SCRIPT_ON_%s, SH_Flashback_On%s\n' % (k, v)
    new_map(FLASH, m, s + '\t.byte 0\n', CELLS)


def new_map(name, m, script, after):
    p = 'data/maps/' + name
    os.makedirs(p, exist_ok=True)
    wr(p + '/map.json', json.dumps(m, indent=2) + '\n'); wr(p + '/scripts.inc', script)
    shmap.add_to_group(name, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(name, after)


# ================================================================ hooks
def people(m, rows, ids=()):
    """rows = new people (found again by local_id); ids = (script, local id) for people that already stand there"""
    d = jrd(m)
    own = {r['local_id']: r for r in rows}
    d['object_events'] = [own.pop(o['local_id']) if o.get('local_id') in own else o for o in d['object_events']]   # keep their places in the list
    for script, lid in ids:
        hit = [i for i, o in enumerate(d['object_events']) if o['script'] == script]
        assert len(hit) == 1, (m, script, hit)
        d['object_events'][hit[0]] = {'local_id': lid, **{k: v for k, v in d['object_events'][hit[0]].items() if k != 'local_id'}}
    d['object_events'] += [r for r in rows if r['local_id'] in own]
    jwr(m, d)


def script(m, header_scripts=(), after=(), swap=()):
    """header_scripts = (kind, label) for the _MapScripts list; after = (line, new lines) put behind a line; swap = (old, new) texts"""
    p = 'data/maps/%s/scripts.inc' % m
    t = ''.join(l for l in rd(p).splitlines(True) if not l.rstrip('\n').endswith(TAG))
    for old, new in swap:
        if new in t: continue
        assert t.count(old) == 1, (m, old, t.count(old)); t = t.replace(old, new)
    for kind, label in header_scripts:
        r = re.search(r'^\tmap_script MAP_SCRIPT_ON_%s, (\w+)' % kind, t, re.M)
        if r:                                                       # the map has one: call ours from it
            assert kind == 'TRANSITION', (m, kind, 'already used by', r[1])
            t, n = re.subn(r'(^%s::?[^\n]*\n)' % r[1], lambda z: z[1] + '\tcall %s%s\n' % (label, TAG), t, count=1, flags=re.M)
            assert n == 1, (m, r[1])
        elif kind == 'TRANSITION':
            t = t.replace('%s_MapScripts::\n' % m, '%s_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, %s_OnTransitionCapture%s\n' % (m, m, TAG), 1)
            t = t.rstrip('\n') + '\n\n%s_OnTransitionCapture:%s\n\tcall %s%s\n\tend%s\n' % (m, TAG, label, TAG, TAG)
        else:
            t = t.replace('%s_MapScripts::\n' % m, '%s_MapScripts::\n\tmap_script MAP_SCRIPT_ON_%s, %s%s\n' % (m, kind, label, TAG), 1)
    for line, new in after:
        assert t.count(line + '\n') == 1, (m, line, t.count(line + '\n'))
        t = t.replace(line + '\n', line + '\n' + ''.join((l if l.endswith('::') else '\t' + l) + TAG + '\n' for l in new))
    wr(p, t)


def hooks():
    T = 'HelixTower_B4F'
    people(T, [obj(G + 'HELIX_LOCUS', 21, 17, '0x0', UP, 'LOCALID_HELIX_TOWER_LOCUS', flag='FLAG_TEMP_2'),
               obj(G + 'HELIX_GENE', 22, 17, '0x0', UP, 'LOCALID_HELIX_TOWER_GENE', flag='FLAG_TEMP_3'),
               obj(G + 'HELIX_VECTOR', 21, 17, '0x0', UP, 'LOCALID_HELIX_TOWER_VECTOR', flag='FLAG_TEMP_4'),
               obj(G + 'VAR_0', 21, 12, '0x0', DOWN, 'LOCALID_HELIX_TOWER_CHOSEN', flag='FLAG_TEMP_5')])
    script(T, [('TRANSITION', 'SH_TowerLab_OnTransition')], swap=[
        # the scene must also start on a save where Codon was beaten before this part existed
        ('\tcall_if_set FLAG_HELIX_TOWER_CODON_BEATEN, HelixTower_B4F_EventScript_NoCodonScene\n', '\tcall_if_ge VAR_SH_STORY, SH_ST_CODON_BEATEN, HelixTower_B4F_EventScript_NoCodonScene\n'),
        ('\tmsgbox HelixTower_B4F_Text_Codon1\n', '\tmsgbox SH_TowerLab_Text_Codon1\n'),
        ('\tmsgbox HelixTower_B4F_Text_Codon2\n', '\tmsgbox SH_TowerLab_Text_Codon2\n\tmsgbox SH_TowerLab_Text_Codon3\n'),
        ('TRAINER_HELIX_ADMIN_CODON_1, HelixTower_B4F_Text_CodonDefeat\n', 'TRAINER_HELIX_ADMIN_CODON_1, SH_TowerLab_Text_CodonDefeat\n'),
        ('\tsetflag FLAG_HELIX_TOWER_CODON_BEATEN\n\tgoto HelixTower_EventScript_AfterCodon\n', '\tsetflag FLAG_HELIX_TOWER_CODON_BEATEN\n\tgoto SH_TowerLab_EventScript_AfterCodon\n')])
    script('HelixTower_Elevator', after=[('HelixTower_Elevator_EventScript_ToB4F::', ['goto_if_ge VAR_SH_STORY, SH_ST_CODON_BEATEN, SH_Tower_EventScript_PanelDead'])])
    people('CloudRidge', [], [('CloudRidge_EventScript_Keeper', 'LOCALID_CLOUD_RIDGE_KEEPER')])
    script('CloudRidge', [('WARP_INTO_MAP_TABLE', 'SH_CloudRidge_OnWarp'), ('FRAME_TABLE', 'SH_CloudRidge_OnFrame')],
           [('CloudRidge_EventScript_Keeper::\n\tlock\n\tfaceplayer', ['goto_if_set FLAG_SH_LUGIA_WAITS, SH_CloudRidge_EventScript_LugiaWaits'])])
    people('Magmaw', [obj(G + 'RIVAL_TYLER', 31, 54, '0x0', DOWN, 'LOCALID_MAGMAW_TYLER', flag='FLAG_TEMP_2'),
                      obj(G + 'HELIX_CODON', 36, 54, '0x0', LEFT, 'LOCALID_MAGMAW_CODON', flag='FLAG_TEMP_3'),
                      obj(G + 'SPECIES(LUGIA_SHADOW)', 32, 58, '0x0', UP, 'LOCALID_MAGMAW_LUGIA', flag='FLAG_TEMP_4')],
           [('Magmaw_EventScript_Deserter', 'LOCALID_MAGMAW_DESERTER'), ('Magmaw_EventScript_Boatman', 'LOCALID_MAGMAW_BOATMAN')])
    script('Magmaw', [('TRANSITION', 'SH_Magmaw_OnTransition'), ('WARP_INTO_MAP_TABLE', 'SH_Magmaw_OnWarp'), ('FRAME_TABLE', 'SH_Magmaw_OnFrame')])
    people('LumaraCity', [obj(G + 'RIVAL_TYLER', 48, 59, '0x0', RIGHT, 'LOCALID_LUMARA_TYLER', flag='FLAG_TEMP_2')])
    script('LumaraCity', [('TRANSITION', 'SH_Lumara_OnTransition'), ('FRAME_TABLE', 'SH_Lumara_OnFrame')])
    # gyms 6 and 7 only fight you after this part (or if you have their badge already)
    for gym, badge, who in (('CloudRidge_Gym', 6, 'Tobias'), ('Drakeshire_Gym', 7, 'Venessa')):
        script(gym, after=[(gym + '_EventScript_Leader::', ['goto_if_set FLAG_BADGE0%d_GET, %s_EventScript_LeaderReady' % (badge, gym),
                                                            'goto_if_unset FLAG_SH_HELIX_RULE, SH_EventScript_%sWaits' % who, gym + '_EventScript_LeaderReady::'])])
    p = 'data/event_scripts.s'; t = rd(p)
    line = '\t.include "data/scripts/story_capture.inc"\n'; a = '\t.include "data/scripts/helix_admin_scenes.inc"\n'
    if line not in t: assert a in t; wr(p, t.replace(a, a + line))


# ================================================================ data
def heal():
    p = 'src/data/heal_locations.json'
    j = json.load(open(p)); h = j['heal_locations']
    for hid, mid, x, y in (('HEAL_LOCATION_MAGMAW', 'MAP_MAGMAW', 32, 50), ('HEAL_LOCATION_MAGMAW_CELLS', 'MAP_MAGMAW_CELLS', 52, 21)):
        row = {'id': hid, 'map': mid, 'x': x, 'y': y, 'respawn_map': mid, 'respawn_npc': '0'}
        k = [i for i, r in enumerate(h) if r['id'] == hid]
        if k: h[k[0]] = row
        else: h.append(row)
    wr(p, json.dumps(j, indent=2) + '\n')


AI = 'Check Bad Move / Try To Faint / Check Viability / Smart Switching'
IV = '25 HP / 25 Atk / 25 Def / 25 SpA / 25 SpD / 25 Spe'
P, S = '252 HP / 252 Atk / 4 SpD', '252 HP / 252 SpA / 4 SpD'
F, C = '4 HP / 252 Atk / 252 Spe', '4 HP / 252 SpA / 252 Spe'
TEAMS = {
    'TRAINER_TEAM_ROCKET_GRUNT_34': ('Rocket Grunt F Frlg', 'Female', [
        ('Weezing @ Black Sludge', 49, 'Levitate', '252 HP / 252 Def / 4 SpD', 'Bold', 0, ('Will-O-Wisp', 'Sludge Bomb', 'Flamethrower', 'Toxic Spikes')),
        ('Drapion', 49, 'Battle Armor', P, 'Careful', 1, ('Knock Off', 'Poison Jab', 'Earthquake', 'Swords Dance')),
        ('Honchkrow', 50, 'Insomnia', F, 'Jolly', 0, ('Brave Bird', 'Sucker Punch', 'Night Slash', 'Heat Wave')),
        ('Houndoom @ Charcoal', 50, 'Flash Fire', C, 'Timid', 1, ('Flamethrower', 'Dark Pulse', 'Sludge Bomb', 'Nasty Plot'))]),
    'TRAINER_TEAM_ROCKET_GRUNT_35': ('Rocket Grunt M Frlg', 'Male', [
        ('Krookodile', 50, 'Intimidate', F, 'Jolly', 0, ('Stealth Rock', 'Earthquake', 'Crunch', 'Stone Edge')),
        ('Toxicroak', 50, 'Dry Skin', F, 'Adamant', 1, ('Drain Punch', 'Poison Jab', 'Sucker Punch', 'Swords Dance')),
        ('Magnezone', 50, 'Sturdy', S, 'Modest', 0, ('Thunderbolt', 'Flash Cannon', 'Volt Switch', 'Thunder Wave')),
        ('Crobat', 51, 'Inner Focus', F, 'Jolly', 1, ('Brave Bird', 'Cross Poison', 'U-turn', 'Roost')),
        ('Bisharp @ Sitrus Berry', 51, 'Defiant', P, 'Adamant', 0, ('Iron Head', 'Knock Off', 'Sucker Punch', 'Swords Dance'))])}


def teams():
    p = 'src/data/trainers_frlg.party'; t = rd(p)
    for tid, (pic, sex, mons) in TEAMS.items():
        a = t.index('=== %s ===' % tid); b = t.index('\n=== ', a + 5)
        name = re.search(r'=== TRAINER_TEAM_ROCKET_GRUNT_47 ===\nName:([^\n]*)', t)[1]          # the same name line as the other guards
        body = ['=== %s ===\nName:%s\nClass: Helix Grunt\nPic: %s\nGender: %s\nMusic: Dangerous\nDouble Battle: No\nAI: %s' % (tid, name, pic, sex, AI)]
        for sp, lv, ab, ev, nat, syn, mv in mons:
            body.append('%s\nLevel: %d\nAbility: %s\nIVs: %s\nEVs: %s\nNature: %s\n%s%s' % (sp, lv, ab, IV, ev, nat, 'Shiny: Synthetic\n' if syn else '', '\n'.join('- ' + x for x in mv)))
        t = t[:a] + '\n\n'.join(body) + '\n' + t[b:]
    wr(p, t)


def quest():
    p = 'src/data/quests.h'; t = rd(p)
    new = '''    [MAIN_QUEST_ESCAPE] =
    {
        .title = COMPOUND_STRING("Break Out"),
        .where = COMPOUND_STRING("Get off Magmaw!\\nThe hole behind your cell\\pleads down to the shore.\\nTyler waits at the pier."),
        .done = FLAG_SH_HELIX_RULE,
    },
'''
    t, n = re.subn(r'    \[MAIN_QUEST_ESCAPE\] =\n    \{.*?\n    \},\n', lambda _: new, t, flags=re.S); assert n == 1
    wr(p, t)


def colors():
    """walking colors of the wrong-colored workers: every color of the walking shiny takes the synthetic color of its nearest battle shiny color"""
    def pal(p): return [tuple(map(int, l.split())) for l in open(p).read().split('\n')[3:19]]
    g = 'src/data/graphics/pokemon.h'; t = rd(g)
    for sp in 'Aron Lairon Riolu Lucario Larvitar Pupitar Meditite Medicham'.split():
        d = 'graphics/pokemon/%s/' % sp.lower()
        sh, sy, ow = pal(d + 'shiny.pal'), pal(d + 'synthetic.pal'), pal(d + 'overworld_shiny.pal')
        out = [ow[0]]
        for c in ow[1:]:
            i = min(range(1, 16), key=lambda k: sum((a - b) ** 2 for a, b in zip(sh[k], c)) + (99999 if sh[k] == (0, 0, 0) and c != (0, 0, 0) else 0))
            out.append(c if max(c) < 24 else tuple(max(0, min(255, s + (a - b) // 2)) for s, a, b in zip(sy[i], c, sh[i])))
        q = d + 'overworld_synthetic.pal'; s = 'JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in out)
        if '\r' in open(d + 'overworld_shiny.pal', newline='').read(): s = s.replace('\n', '\r\n')
        if not os.path.exists(q) or open(q, newline='').read() != s: open(q, 'w', newline='').write(s); print('wrote', q)
        line = '    const u16 gShinyOverworldPalette_%s[] = INCGFX_U16("%soverworld_shiny.pal", ".gbapal");\n' % (sp, d)
        mine = '    const u16 gSyntheticOverworldPalette_%s[] = INCGFX_U16("%soverworld_synthetic.pal", ".gbapal");\n' % (sp, d)
        if mine not in t: assert t.count(line) == 1, sp; t = t.replace(line, line + mine)
    wr(g, t)


# ================================================================ checks
def check():
    L = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
    inc = rd('data/scripts/story_capture.inc')
    every = inc
    for m in (CELLS, FLASH, 'HelixTower_B4F', 'Magmaw', 'CloudRidge', 'LumaraCity'):
        d = jrd(m); l = L[d['layout']]; w, h = l['width'], l['height']
        b = struct.unpack('<%dH' % (w * h), open(l['blockdata_filepath'], 'rb').read())
        solid = lambda x, y: not (0 <= x < w and 0 <= y < h) or b[y * w + x] >> 10 & 3
        every += rd('data/maps/%s/scripts.inc' % m)
        ids = {o.get('local_id'): (o['x'], o['y']) for o in d['object_events'] if o.get('local_id')}
        for lid, (x, y) in ids.items():
            # the lab's cages and its laser gate (open when the scene runs) are blocked in the plain layout
            if solid(x, y) and m != FLASH and not (m == 'HelixTower_B4F' and (x < 9 or y == 17)): problems.append('%s: %s stands on a blocked tile %s' % (m, lid, (x, y)))
        for c in d.get('coord_events') or []:
            if solid(c['x'], c['y']): problems.append('%s: trigger on a blocked tile %s' % (m, (c['x'], c['y'])))
    labels = set(re.findall(r'^(\w+)::?', every, re.M))
    for r in set(re.findall(r'\b(SH_(?!ST_|EVENING)\w+)', inc)) - labels: problems.append('no label ' + r)
    for lab, body in re.findall(r'^(SH_\w+_Text_\w+|SH_Text_\w+):{1,2}\n((?:\t\.string .*\n)+)', inc, re.M):
        for s in re.findall(r'"([^"]*)"', body):
            n = len(re.sub(r'\{STR_VAR_\d\}|\{PLAYER\}', 'X' * 10, re.sub(r'\\[nlp]|\$', '', s)))
            if n > 36: problems.append('%s: long line (%d) %s' % (lab, n, s))
    print('ALL OK' if not problems else '\n'.join(problems))


if __name__ == '__main__':
    if '--check' not in sys.argv:
        cells(); flashback(); hooks(); heal(); teams(); quest(); colors()
    check()
