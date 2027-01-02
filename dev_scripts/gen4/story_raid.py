"""Shining Helix: puts the raid (seventh badge to dawn on Magmaw) into the maps. Run from the repo root, as often as you like:

    python3 dev_scripts/gen4/story_raid.py

Run it after the map, gym and quest scripts and story_capture (they write map files again and drop these hooks), after raid_art.py and core_room.py;
story_after.py comes last. The scenes are in data/scripts/helix_raid.inc (written by hand). This script only connects them:
- people and things: every object it adds has a local id that begins with LOCALID_RAID_. Each run takes them out and puts them back.
- lines it adds to a map's scripts end in '@ raid'. Same: out and in again. A map may already have its own OnTransition / OnLoad / OnFrame:
  then our line is put at the start of it."""
import glob, json, os, re, sys
sys.path[:0] = ['dev_scripts/maps', 'dev_scripts/gen4']
import shmap

TAG, MARK = '\t@ raid', '@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file\n'
E = 'SHF_%s_EventScript_%s'


def P(lid, gfx, x, y, face, script, flag, **kw):
    o = shmap.obj('OBJ_EVENT_GFX_' + gfx, x, y, script, 'MOVEMENT_TYPE_' + (face if face == 'NONE' else 'FACE_' + face), 'LOCALID_RAID_' + lid, flag=flag if flag == '0' else 'FLAG_TEMP_' + flag)
    return dict(o, **kw)


MAPS = {
    'LumaraCity': dict(setup='SHF_Lumara_Setup', people=[
        P('LUM_PIKE', 'CHIEF_PIKE', 18, 40, 'DOWN', E % ('Lumara', 'Pike'), '17'),
        P('LUM_ROOKIE', 'ROOKIE_OFFICER', 19, 40, 'DOWN', E % ('Lumara', 'Rookie'), '17'),
        P('LUM_EEVEE', 'SPECIES_SHINY(EEVEE)', 20, 40, 'DOWN', E % ('Lumara', 'Eevee'), '17'),
        P('LUM_KAIRI', 'CHAMPION_KAIRI', 23, 41, 'LEFT', '0', '18'),
        P('PIER_KAIRI', 'CHAMPION_KAIRI', 48, 59, 'UP', E % ('Lumara', 'PierKairi'), '19'),
        P('PIER_PIKE', 'CHIEF_PIKE', 47, 59, 'UP', E % ('Lumara', 'PierPike'), '19'),
        P('PIER_TYLER', 'RIVAL_TYLER', 50, 59, 'LEFT', E % ('Lumara', 'PierTyler'), '19')]),
    'NightfallCity': dict(setup='SHF_Noxlight_Setup', people=[P('DOORMAN', 'COOLTRAINER_M', 47, 15, 'DOWN', E % ('Noxlight', 'Doorman'), '16')]),
    'Magmaw': dict(setup='SHF_Magmaw_Setup', load='SHF_Magmaw_OnLoad', frame=[('SHF_ST_CAMP', E % ('Magmaw', 'Landing')), ('SHF_ST_DAWN', E % ('Magmaw', 'Dawn'))], flags={'Magmaw_EventScript_Guard': 'FLAG_TEMP_1B'}, people=[
        P('CAMP_KAIRI', 'CHAMPION_KAIRI', 32, 51, 'DOWN', '0', '19'),
        P('CAMP_VENESSA', 'LEADER_VENESSA', 33, 51, 'DOWN', '0', '19'),
        P('CAMP_APOLLO', 'HELIX_APOLLO', 31, 52, 'RIGHT', '0', '19'),
        P('CAMP_GIDEON', 'LEADER_GIDEON', 30, 53, 'RIGHT', '0', '19'),
        P('CAMP_TYLER', 'RIVAL_TYLER', 33, 53, 'DOWN', '0', '19'),
        P('CAMP_ALMOND', 'PROF_ALMOND', 35, 54, 'DOWN', E % ('Magmaw', 'Almond'), '1A'),
        P('CAMP_LAPTOP', 'ALMOND_LAPTOP', 36, 54, 'NONE', 'EventScript_PC', '1A'),
        P('GATE', 'STEEL_GATE', 43, 20, 'NONE', E % ('Magmaw', 'Gate'), '1E'),
        P('TOBIAS', 'LEADER_TOBIAS', 44, 22, 'LEFT', E % ('Magmaw', 'Tobias'), '1C'),
        P('STONE', 'WHITE_STONE', 41, 57, 'NONE', E % ('Magmaw', 'WhiteStone'), '18'),
        P('DAWN_PIKE', 'CHIEF_PIKE', 31, 54, 'RIGHT', '0', '1D'),
        P('DAWN_ROOKIE', 'ROOKIE_OFFICER', 30, 54, 'RIGHT', '0', '1D'),
        P('DAWN_KAIRI', 'CHAMPION_KAIRI', 33, 54, 'LEFT', '0', '1D'),
        P('DAWN_TYLER', 'RIVAL_TYLER', 32, 56, 'UP', '0', '1D')]),
    'PyroCave_B1F': dict(setup='SHF_PyroCave_Setup', people=[
        P('GENE', 'HELIX_GENE', 27, 20, 'UP', E % ('PyroCave', 'Gene'), '16'),
        P('MARLEY', 'LEADER_MARLEY', 28, 25, 'UP', E % ('PyroCave', 'Marley'), '17')]),
    'Magmaw_Hideout': dict(setup='SHF_Hideout1F_Setup', people=[
        P('LOCUS', 'HELIX_LOCUS', 30, 11, 'UP', E % ('Hideout1F', 'Locus'), '16'),
        P('GIDEON', 'LEADER_GIDEON', 31, 16, 'UP', E % ('Hideout1F', 'Gideon'), '17')]),
    'Magmaw_Hideout_B1F': dict(setup='SHF_HideoutB1F_Setup', people=[
        P('VECTOR', 'HELIX_VECTOR', 53, 38, 'DOWN', E % ('HideoutB1F', 'Vector'), '16'),
        P('APOLLO', 'HELIX_APOLLO', 54, 43, 'UP', E % ('HideoutB1F', 'Apollo'), '17'),
        P('ROYCE', 'LEADER_ROYCE', 36, 25, 'UP', E % ('HideoutB1F', 'Royce'), '18')]),
    'Magmaw_Hideout_B2F': dict(setup='SHF_HideoutB2F_Setup', load='SHF_HideoutB2F_OnLoad',
        flags=dict({'Magmaw_Hideout_B2F_EventScript_' + k: 'FLAG_TEMP_1E' for k in ('Captain', 'Keeper', 'Fighter', 'Scholar', 'Boy')}, Magmaw_Hideout_B2F_EventScript_DoorGuard='FLAG_TEMP_19'),
        # the man in cell four looked and talked like the history teacher of the prison part: now he kept HELIX's books
        gfx={'Magmaw_Hideout_B2F_EventScript_Scholar': 'OBJ_EVENT_GFX_BALDING_MAN'},
        texts={'Magmaw_Hideout_B2F_Text_Scholar': ['I kept the books in the HELIX\\n', 'tower. Every number, every night.\\p', 'Then I asked where one payment\\n', 'went. The next day I was here.\\p', 'All of it goes to one place.\\n', 'Behind the red door.$']},
        signs=[(50, 33), (51, 33), (52, 33)], sign=E % ('HideoutB2F', 'RedDoor'), people=[
        P('CODON', 'HELIX_CODON', 51, 34, 'DOWN', E % ('HideoutB2F', 'Codon'), '16'),
        P('TYLER', 'RIVAL_TYLER', 52, 39, 'UP', E % ('HideoutB2F', 'Tyler'), '17'),
        P('BROOKS', 'LEADER_BROOKS', 18, 20, 'DOWN', E % ('HideoutB2F', 'Brooks'), '18')]),
}
# (map, script label, look for this line, put this in front of it)
VEN, TYL = 'goto_if_lt VAR_SH_FINALE, SHF_ST_PIKE, SHF_EventScript_VenessaSends', 'goto_if_lt VAR_SH_FINALE, SHF_ST_PIER, SHF_EventScript_TylerCall'
LINES = [(m, '%s_EventScript_%s' % (m, l), '\trelease\n', t) for m, t in (('Drakeshire_Gym', VEN), ('NightfallCity_Gym', TYL)) for l in ('Leader', 'GiveTM', 'NoRoom')]
LINES += [('Magmaw', 'Magmaw_EventScript_Boatman', '\tmsgbox ', 'goto_if_ge VAR_SH_FINALE, SHF_ST_GENE, SHF_Magmaw_EventScript_Boatman'),
          ('PalletTown_ProfessorOaksLab_Frlg', 'PalletTown_ProfessorOaksLab_EventScript_ProfOak', '\tgoto_if_set SHOWED_OAK', 'call SHF_Lab_EventScript_WaitingDeoxys')]
CORE = 'Magmaw_Hideout_Core'


def put(path, text):
    if not os.path.exists(path) or open(path, encoding='utf-8').read() != text: open(path, 'w', encoding='utf-8').write(text); print('wrote', path)


def dump(path, j): put(path, json.dumps(j, indent=2, ensure_ascii=False) + '\n')


def clean(t):
    if MARK in t: t = t[:t.index(MARK)].rstrip('\n') + '\n'
    return ''.join(l for l in t.splitlines(True) if not l.rstrip('\n').endswith(TAG))


def hook(name, t, kind, lines, tail):
    """lines at the start of the map's own script of this kind, or a new one"""
    m = re.search(r'map_script MAP_SCRIPT_%s, (\w+)' % kind, t); add = ''.join('\t%s%s\n' % (l, TAG) for l in lines)
    if m:
        at = re.search(r'^%s::?.*\n' % m.group(1), t, re.M)
        if at: return t[:at.end()] + add + t[at.end():], tail
        for f in sorted(glob.glob('data/scripts/*.inc')):     # the table is in a shared script file (story_capture.inc)
            x = open(f, encoding='utf-8').read(); at = re.search(r'^%s::?.*\n' % m.group(1), x, re.M)
            if not at: continue
            x = x[:at.end()] + ''.join(l for l in x[at.end():].splitlines(True) if l not in add.splitlines(True))
            put(f, x[:at.end()] + add + x[at.end():]); return t, tail
        raise AssertionError((name, m.group(1)))
    head = re.search(r'^%s_MapScripts::.*\n' % name, t, re.M); assert head, name
    lab = 'SHF_%s_%s' % (name, {'ON_TRANSITION': 'OnTransition', 'ON_LOAD': 'OnLoadMap', 'ON_FRAME_TABLE': 'OnFrameTable'}[kind])
    t = t[:head.end()] + '\tmap_script MAP_SCRIPT_%s, %s%s\n' % (kind, lab, TAG) + t[head.end():]
    return t, tail + '%s:\n%s%s\n\n' % (lab, ''.join('\t%s\n' % l for l in lines), '\t.2byte 0' if 'TABLE' in kind else '\tend')


def lines_in(m, t):
    for _, lab, before, line in (l for l in LINES if l[0] == m):
        i = re.search(r'^%s::?.*\n' % lab, t, re.M).end(); k = t.index(before, i); nxt = re.search(r'^(?!\w+_LeaderReady)\w+::?', t[i:], re.M); assert not nxt or k < i + nxt.start(), (lab, before)
        t = t[:k] + '\t%s%s\n' % (line, TAG) + t[k:]
    return t


def main():
    for name, c in MAPS.items():
        p = 'data/maps/%s/map.json' % name; j = json.load(open(p))
        j['object_events'] = [o for o in j['object_events'] if not o.get('local_id', '').startswith('LOCALID_RAID_')]
        taken = {(o['x'], o['y']) for o in j['object_events'] if o['flag'] == '0' and o['script'] not in c.get('flags', {})}
        for o in j['object_events']:
            if o['script'] in c.get('flags', {}): o['flag'] = c['flags'][o['script']]
            if o['script'] in c.get('gfx', {}): o['graphics_id'] = c['gfx'][o['script']]
        for o in c['people']: assert (o['x'], o['y']) not in taken, (name, o['local_id'], 'somebody stands there')
        j['object_events'] += c['people']; assert len(j['object_events']) <= 63
        if 'signs' in c:
            j['bg_events'] = [b for b in j['bg_events'] if (b['x'], b['y']) not in c['signs']] + [shmap.sign(x, y, c['sign']) for x, y in c['signs']]
        dump(p, j)
        p = 'data/maps/%s/scripts.inc' % name; t, tail = clean(open(p, encoding='utf-8').read()), ''
        for lab, rows in c.get('texts', {}).items(): t = re.sub(r'(^%s:\n)(\t\.string .*\n)+' % lab, lambda m: m[1] + ''.join('\t.string "%s"\n' % q for q in rows), t, flags=re.M)
        t, tail = hook(name, t, 'ON_TRANSITION', ['call ' + c['setup']], tail)
        if 'load' in c: t, tail = hook(name, t, 'ON_LOAD', ['call ' + c['load']], tail)
        if 'frame' in c: t, tail = hook(name, t, 'ON_FRAME_TABLE', ['map_script_2 VAR_SH_FINALE, %s, %s' % f for f in c['frame']], tail)
        put(p, lines_in(name, t).rstrip('\n') + '\n' + ('\n' + MARK + tail.rstrip('\n') + '\n' if tail else ''))
    for m in sorted({l[0] for l in LINES} - set(MAPS)):
        p = 'data/maps/%s/scripts.inc' % m; put(p, lines_in(m, clean(open(p, encoding='utf-8').read())))
    # the core
    j = shmap.header('MAP_MAGMAW_HIDEOUT_CORE', CORE, 'LAYOUT_MAGMAW_HIDEOUT_CORE', 'MUS_SEALED_CHAMBER', 'MAP_TYPE_INDOOR', mapsec='MAPSEC_CINNABAR_ISLAND')
    j.update(connections=None, warp_events=[], bg_events=[], object_events=[
        P('CORE_OCTAVIAN', 'HELIX_OCTAVIAN', 10, 11, 'UP', '0', '19'), P('CORE_CHAMBER', 'DEOXYS_CHAMBER', 10, 9, 'NONE', '0', '19'),
        P('CORE_SHAPE', 'VAR_0', 13, 11, 'RIGHT', '0', '16'), P('CORE_DEOXYS', 'VAR_1', 10, 11, 'DOWN', '0', '17'),
        P('CORE_KAIRI', 'CHAMPION_KAIRI', 11, 18, 'UP', '0', '18')],
        coord_events=[{'type': 'trigger', 'x': x, 'y': 19, 'elevation': 3, 'var': 'VAR_TEMP_C', 'var_value': '0', 'script': CORE + '_EventScript_Exit'} for x in (9, 10, 11)])
    os.makedirs('data/maps/' + CORE, exist_ok=True); dump('data/maps/%s/map.json' % CORE, j)
    put('data/maps/%s/scripts.inc' % CORE, '@ The scenes in the core are in data/scripts/helix_raid.inc. Made by dev_scripts/gen4/story_raid.py.\n%s_MapScripts::\n' % CORE + ''.join(
        '\tmap_script MAP_SCRIPT_%s, SHF_Core_%s\n' % v for v in (('ON_TRANSITION', 'OnTransition'), ('ON_LOAD', 'OnLoad'), ('ON_FRAME_TABLE', 'OnFrame'))) + '\t.byte 0\n')
    shmap.add_to_group(CORE, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(CORE, 'Magmaw_Hideout_B2F')
    p = 'data/event_scripts.s'; t = open(p).read(); a = '\t.include "data/scripts/helix_admin_scenes.inc"\n'
    for f in ('helix_core_lights', 'helix_raid'):
        l = '\t.include "data/scripts/%s.inc"\n' % f
        if l not in t: t = t.replace(a, a + l)
    put(p, t)
    # the ferry goes on to Magmaw, the camp on the pier is a place to wake up
    p = 'data/scripts/sh_ferry.inc'; t = open(p).read(); i = t.index('SH_EventScript_FerryAsk5::'); k = t.index('SH_EventScript_FerryNone::')
    put(p, t[:i] + re.sub(r'\bSH_EventScript_Ferry(None|Ask6)\b', 'SHF_EventScript_FerryAsk6', t[i:k]) + t[k:])
    p = 'src/data/heal_locations.json'; j = json.load(open(p)); h = next(h for h in j['heal_locations'] if h['id'] == 'HEAL_LOCATION_CINNABAR_ISLAND')
    h.update(map='MAP_MAGMAW', x=32, y=54, respawn_map='MAP_MAGMAW', respawn_npc='0'); dump(p, j)
    print('raid: connected')


if __name__ == '__main__': main()
