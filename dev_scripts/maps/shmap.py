"""Shining Helix map-data helpers (no side effects on import). Run scripts from the repo root."""
import json, os


def obj(gfx, x, y, script, move='MOVEMENT_TYPE_FACE_DOWN', local_id=None, rx=0, ry=0, flag='0', elevation=3):
    o = {'type': 'object', 'graphics_id': gfx, 'x': x, 'y': y, 'elevation': elevation, 'movement_type': move,
         'movement_range_x': rx, 'movement_range_y': ry, 'trainer_type': 'TRAINER_TYPE_NONE',
         'trainer_sight_or_berry_tree_id': '0', 'script': script, 'flag': flag}
    if local_id:
        o = {'local_id': local_id, **o}
    return o


def trainer(gfx, x, y, script, move, sight=3, **kw):
    return dict(obj(gfx, x, y, script, move, **kw), trainer_type='TRAINER_TYPE_NORMAL', trainer_sight_or_berry_tree_id=str(sight))


def warp(x, y, dest, wid, elev=3):
    return {'x': x, 'y': y, 'elevation': elev, 'dest_map': dest, 'dest_warp_id': str(wid)}


def sign(x, y, script):
    return {'type': 'sign', 'x': x, 'y': y, 'elevation': 0, 'player_facing_dir': 'BG_EVENT_PLAYER_FACING_ANY', 'script': script}


def header(mid, name, layout, music, mtype, show=False, scene='MAP_BATTLE_SCENE_NORMAL', weather='WEATHER_NONE', mapsec='MAPSEC_PALLET_TOWN'):
    return {'id': mid, 'name': name, 'layout': layout, 'music': music, 'region': 'REGION_KANTO',
            'region_map_section': mapsec, 'requires_flash': False, 'weather': weather, 'map_type': mtype,
            'allow_cycling': mtype != 'MAP_TYPE_INDOOR', 'allow_escaping': mtype == 'MAP_TYPE_UNDERGROUND',
            'allow_running': mtype != 'MAP_TYPE_INDOOR', 'show_map_name': show, 'floor_number': 0, 'battle_scene': scene}


def _dump(path, data):
    json.dump(data, open(path, 'w'), indent=2)
    open(path, 'a').write('\n')


def save_map(name, data, script):
    d = 'data/maps/' + name
    os.makedirs(d, exist_ok=True)
    _dump(d + '/map.json', data)
    open(d + '/scripts.inc', 'w').write(script)


def add_layout(lid, name, w, h, folder, primary='gTileset_General_Frlg', secondary='gTileset_SeviiIslands123'):
    lj = json.load(open('data/layouts/layouts.json'))
    lj['layouts'] = [l for l in lj['layouts'] if l.get('id') != lid]
    lj['layouts'].append({'id': lid, 'name': name, 'width': w, 'height': h, 'border_width': 2, 'border_height': 2,
                          'primary_tileset': primary, 'secondary_tileset': secondary,
                          'border_filepath': 'data/layouts/%s/border.bin' % folder,
                          'blockdata_filepath': 'data/layouts/%s/map.bin' % folder, 'layout_version': 'frlg'})
    _dump('data/layouts/layouts.json', lj)


def add_to_group(name, group='gMapGroup_TownsAndRoutes_Frlg'):
    g = json.load(open('data/maps/map_groups.json'))
    if name not in g[group]:
        g[group].append(name)
        _dump('data/maps/map_groups.json', g)


def add_script_include(name, after):
    es = open('data/event_scripts.s').read()
    line = '\t.include "data/maps/%s/scripts.inc"\n' % name
    if line not in es:
        a = '\t.include "data/maps/%s/scripts.inc"\n' % after
        assert a in es, after
        es = es.replace(a, a + line)
        open('data/event_scripts.s', 'w').write(es)


def add_flag(name, unused):
    if unused.startswith('FLAG_0x'):                     # a free FireRed flag, straight into flags_frlg.h
        fr = open('include/constants/flags_frlg.h').read()
        line = '#define %-44s %s // Shining Helix\n' % (name, unused)
        if line in fr: return
        assert '#define %s ' % unused in fr and '#define %s ' % name not in fr and ' %s // Shining Helix' % unused not in fr, (name, unused)
        i = fr.rindex('#endif')
        open('include/constants/flags_frlg.h', 'w').write(fr[:i] + line + fr[i:])
        return
    fl = open('include/constants/flags.h').read()
    if name not in fl:
        assert '#define %s ' % unused in fl
        fl = fl.replace('#define FLAG_UNUSED_0x4A0 ', '#define %s %s // Shining Helix\n#define FLAG_UNUSED_0x4A0 ' % (name, unused), 1)
        open('include/constants/flags.h', 'w').write(fl)
    sync_flags()


def sync_flags():
    """The FireRed build reads flags_frlg.h, not flags.h: give it our flags too, on the free block 0x300-0x35F."""
    import re
    fl = open('include/constants/flags.h').read()
    rows = sorted({(int(n, 16), a) for a, n in re.findall(r'^#define (FLAG_\w+)\s+FLAG_UNUSED_0x([0-9A-F]+) // Shining Helix', fl, re.M)})
    nums = [n for n, _ in rows]
    assert len(nums) == len(set(nums)), 'two flags share a number: %s' % [r for r in rows if nums.count(r[0]) > 1]
    out = '// Made by dev_scripts/maps/shmap.py sync_flags(). Do not edit.\n' + ''.join('#define %s FLAG_0x%03X\n' % (a, 0x300 + n - 0x4A0) for n, a in rows)
    if not os.path.exists('include/constants/flags_helix.h') or open('include/constants/flags_helix.h').read() != out:
        open('include/constants/flags_helix.h', 'w').write(out)
    fr = open('include/constants/flags_frlg.h').read()
    inc = '#include "constants/flags_helix.h"\n'
    if inc not in fr:
        i = fr.rindex('#endif')
        open('include/constants/flags_frlg.h', 'w').write(fr[:i] + '// Shining Helix\n' + inc + '\n' + fr[i:])


def mons(rows):
    return [{'min_level': a, 'max_level': b, 'species': 'SPECIES_' + s} for s, a, b in rows]


def set_encounters(mapid, label, **kinds):
    w = json.load(open('src/data/wild_encounters.json'))
    enc = w['wild_encounter_groups'][0]['encounters']
    enc[:] = [e for e in enc if not e['base_label'].startswith(label + '_')]
    for ver in ('FireRed', 'LeafGreen'):
        enc.append(dict({'map': mapid, 'base_label': label + '_' + ver}, **kinds))
    _dump('src/data/wild_encounters.json', w)


def rename_mapsec(sec, name):
    p = 'src/data/region_map/region_map_sections.json'
    j = json.load(open(p))
    for s in j['map_sections']:
        if s['id'] == sec:
            s['name'] = name
    _dump(p, j)


def set_party(tid, mons_, cls=None):
    p = 'src/data/trainers_frlg.party'
    t = open(p).read()
    a = t.index('=== %s ===' % tid)
    b = t.index('\n=== ', a + 5)
    head = t[a:b].split('\n\n')[0]
    if cls:
        head = '\n'.join(('Class: ' + cls) if l.startswith('Class:') else l for l in head.split('\n'))
    t = t[:a] + head + '\n\n' + '\n\n'.join('%s\nLevel: %d' % m for m in mons_) + '\n' + t[b:]
    open(p, 'w').write(t)


def set_heal(hid, mapid, x, y, respawn_map):
    p = 'src/data/heal_locations.json'
    j = json.load(open(p))
    for h in j['heal_locations']:
        if h['id'] == hid:
            h.update({'map': mapid, 'x': x, 'y': y, 'respawn_map': respawn_map, 'respawn_npc': '0'})
    _dump(p, j)


def town_interiors(prefix, mid_prefix, town_map, mapsec, heal, warps, after, group='gMapGroup_IndoorTidemark'):
    """Pokemon Center, Mart and the ferry harbor for a town. warps: town warp indexes for pc, mart, harbor.
    Returns the names written (their scripts need including)."""
    names = []
    pc = header(mid_prefix + '_POKEMON_CENTER_1F', prefix + '_PokemonCenter_1F', 'LAYOUT_POKEMON_CENTER_1F_FRLG',
                'MUS_RG_POKE_CENTER', 'MAP_TYPE_INDOOR', mapsec=mapsec)
    pc.update(object_events=[obj('OBJ_EVENT_GFX_NURSE_FRLG', 7, 2, prefix + '_PokemonCenter_1F_EventScript_Nurse')],
              warp_events=[warp(7, 8, town_map, warps[0])], coord_events=[], bg_events=[])
    save_map(prefix + '_PokemonCenter_1F', pc, '''%(p)s_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, %(p)s_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

%(p)s_PokemonCenter_1F_OnTransition:
	setrespawn %(h)s
	end

%(p)s_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end
''' % {'p': prefix, 'h': heal})
    mart = header(mid_prefix + '_MART', prefix + '_Mart', 'LAYOUT_MART_FRLG', 'MUS_RG_POKE_CENTER', 'MAP_TYPE_INDOOR', mapsec=mapsec)
    mart.update(object_events=[obj('OBJ_EVENT_GFX_CLERK', 2, 3, prefix + '_Mart_EventScript_Clerk', 'MOVEMENT_TYPE_FACE_RIGHT')],
                warp_events=[warp(4, 7, town_map, warps[1])], coord_events=[], bg_events=[])
    save_map(prefix + '_Mart', mart, '''%(p)s_Mart_MapScripts::
	.byte 0

%(p)s_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart %(p)s_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
%(p)s_Mart_Items::
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_POKE_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_BURN_HEAL
	.2byte ITEM_ICE_HEAL
	.2byte ITEM_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_NONE
	release
	end
''' % {'p': prefix})
    hb = header(mid_prefix + '_HARBOR', prefix + '_Harbor', 'LAYOUT_ISLAND_HARBOR_FRLG', 'MUS_RG_SEVII_123', 'MAP_TYPE_INDOOR', mapsec=mapsec)
    hb.update(object_events=[obj('OBJ_EVENT_GFX_SEAGALLOP', 8, 9, '0x0'),
                             obj('OBJ_EVENT_GFX_SAILOR_FRLG', 8, 6, prefix + '_Harbor_EventScript_Sailor')],
              warp_events=[warp(8, 2, town_map, warps[2])], coord_events=[], bg_events=[])
    names += [prefix + '_PokemonCenter_1F', prefix + '_Mart', prefix + '_Harbor']
    return names, hb


def house(prefix, name, mid, town_map, wid, mapsec, layout, people, script):
    h = header(mid, prefix + '_' + name, layout, 'MUS_RG_SEVII_123', 'MAP_TYPE_INDOOR', mapsec=mapsec)
    h.update(object_events=people, warp_events=[warp(4, 7, town_map, wid)], coord_events=[], bg_events=[])
    save_map(prefix + '_' + name, h, script)
    return prefix + '_' + name


def s_(text):
    """Text lines -> .string lines. Use '|' for a new box (\\p) and '/' for a new line (\\n / \\l)."""
    out, boxes = [], text.split('|')
    for bi, box in enumerate(boxes):
        lines = box.split('/')
        for li, line in enumerate(lines):
            last = li == len(lines) - 1
            if last:
                end = '\\\\p' if bi < len(boxes) - 1 else '$'
            else:
                end = '\\\\n' if li == 0 else '\\\\l'
            out.append('\t.string "%s%s"' % (line, end))
    return '\n'.join(out).replace('\\\\', '\\')


def trainer_block(prefix, label, tid, intro, defeat, post):
    return '''%(p)s_EventScript_%(l)s::
	trainerbattle_single %(t)s, %(p)s_Text_%(l)sIntro, %(p)s_Text_%(l)sDefeat
	msgbox %(p)s_Text_%(l)sPost, MSGBOX_AUTOCLOSE
	end

%(p)s_Text_%(l)sIntro:
%(i)s

%(p)s_Text_%(l)sDefeat:
%(d)s

%(p)s_Text_%(l)sPost:
%(o)s

''' % {'p': prefix, 'l': label, 't': tid, 'i': s_(intro), 'd': s_(defeat), 'o': s_(post)}


def npc_block(prefix, label, text, kind='MSGBOX_NPC'):
    return '''%(p)s_EventScript_%(l)s::
	msgbox %(p)s_Text_%(l)s, %(k)s
	end

%(p)s_Text_%(l)s:
%(t)s

''' % {'p': prefix, 'l': label, 'k': kind, 't': s_(text)}


def gym_map(prefix, mid, layout, w, h, town_map, town_warp, mapsec, leader, trainers, guy, door_x=None):
    """leader: dict(gfx, x, y, tid, badge_flag, badge, name, tm, tm_flag, intro, defeat, post, tm_text)
    trainers: [(label, gfx, x, y, move, sight, tid, intro, defeat, post, party)]; guy: (x, y, text, won_text)"""
    door_x = door_x if door_x is not None else w // 2
    p = prefix
    objs = [obj(leader['gfx'], leader['x'], leader['y'], p + '_EventScript_Leader'),
            obj('OBJ_EVENT_GFX_GYM_GUY', guy[0], guy[1], p + '_EventScript_GymGuy')]
    body = p + '_MapScripts::\n\t.byte 0\n\n'
    for (label, gfx, x, y, move, sight, tid, intro, defeat, post, party) in trainers:
        objs.append(trainer(gfx, x, y, p + '_EventScript_' + label, move, sight))
        body += trainer_block(p, label, tid, intro, defeat, post)
        set_party(tid, party)
    L = dict(leader, p=p)
    L['intro_s'], L['defeat_s'], L['post_s'], L['tm_s'] = s_(leader['intro']), s_(leader['defeat']), s_(leader['post']), s_(leader['tm_text'])
    L['guy_s'], L['won_s'] = s_(guy[2]), s_(guy[3])
    body += '''%(p)s_EventScript_GymGuy::
	goto_if_set %(badge_flag)s, %(p)s_EventScript_GymGuyWon
	msgbox %(p)s_Text_GymGuy, MSGBOX_NPC
	end

%(p)s_EventScript_GymGuyWon::
	msgbox %(p)s_Text_GymGuyWon, MSGBOX_NPC
	end

%(p)s_EventScript_Leader::
	trainerbattle_single %(tid)s, %(p)s_Text_LeaderIntro, %(p)s_Text_LeaderDefeat, %(p)s_EventScript_Defeated, NO_MUSIC
	goto_if_unset %(tm_flag)s, %(p)s_EventScript_GiveTM
	msgbox %(p)s_Text_LeaderPost
	release
	end

%(p)s_EventScript_Defeated::
	setflag %(badge_flag)s
	message %(p)s_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto %(p)s_EventScript_GiveTM

%(p)s_EventScript_GiveTM::
	msgbox %(p)s_Text_TakeThis
	checkitemspace %(tm)s
	goto_if_eq VAR_RESULT, FALSE, %(p)s_EventScript_NoRoom
	giveitem %(tm)s
	setflag %(tm_flag)s
	msgbox %(p)s_Text_ExplainTM
	release
	end

%(p)s_EventScript_NoRoom::
	msgbox %(p)s_Text_NoRoom
	release
	end

%(p)s_Text_GymGuy:
%(guy_s)s

%(p)s_Text_GymGuyWon:
%(won_s)s

%(p)s_Text_LeaderIntro:
%(intro_s)s

%(p)s_Text_LeaderDefeat:
%(defeat_s)s

%(p)s_Text_ReceivedBadge:
	.string "{PLAYER} received the %(badge)s\\n"
	.string "from %(name)s!$"

%(p)s_Text_TakeThis:
	.string "%(name)s: Take this, too.$"

%(p)s_Text_ExplainTM:
%(tm_s)s

%(p)s_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

%(p)s_Text_LeaderPost:
%(post_s)s
''' % L
    g = header(mid, prefix, layout, 'MUS_RG_GYM', 'MAP_TYPE_INDOOR', scene='MAP_BATTLE_SCENE_GYM', mapsec=mapsec)
    g['object_events'] = objs
    g['warp_events'] = [warp(door_x + d, h - 2, town_map, town_warp) for d in (-1, 0, 1)]
    g['coord_events'] = []
    g['bg_events'] = []
    save_map(prefix, g, body)
    return prefix
