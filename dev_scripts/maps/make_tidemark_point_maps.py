#!/usr/bin/env python3
"""Shining Helix: Tidemark Point (south of the woods) and the cave in Tidemark Woods: map data,
connections, warps, items and wild Pokemon. Safe to re-run. Run from the repo root after the
build_*.py scripts and make_tidemark_woods_map.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_tidemark_maps import obj, warp, sign, header  # noqa: E402

def save_map(name, data, script):
    d = 'data/maps/' + name
    os.makedirs(d, exist_ok=True)
    json.dump(data, open(d + '/map.json', 'w'), indent=2)
    open(d + '/map.json', 'a').write('\n')
    open(d + '/scripts.inc', 'w').write(script)

def add_layout(lid, name, w, h, folder, primary='gTileset_General_Frlg', secondary='gTileset_SeviiIslands123'):
    lj = json.load(open('data/layouts/layouts.json'))
    if not any(l.get('id') == lid for l in lj['layouts']):
        lj['layouts'].append({'id': lid, 'name': name, 'width': w, 'height': h, 'border_width': 2, 'border_height': 2,
                              'primary_tileset': primary, 'secondary_tileset': secondary,
                              'border_filepath': 'data/layouts/%s/border.bin' % folder,
                              'blockdata_filepath': 'data/layouts/%s/map.bin' % folder, 'layout_version': 'frlg'})
        json.dump(lj, open('data/layouts/layouts.json', 'w'), indent=2)
        open('data/layouts/layouts.json', 'a').write('\n')

def add_to_group(name, group='gMapGroup_TownsAndRoutes_Frlg'):
    g = json.load(open('data/maps/map_groups.json'))
    if name not in g[group]:
        g[group].append(name)
        json.dump(g, open('data/maps/map_groups.json', 'w'), indent=2)
        open('data/maps/map_groups.json', 'a').write('\n')

def add_script_include(name, after):
    es = open('data/event_scripts.s').read()
    line = '\t.include "data/maps/%s/scripts.inc"\n' % name
    if line not in es:
        a = '\t.include "data/maps/%s/scripts.inc"\n' % after
        es = es.replace(a, a + line)
        open('data/event_scripts.s', 'w').write(es)

def add_flag(name, unused):
    fl = open('include/constants/flags.h').read()
    if name not in fl:
        fl = fl.replace('#define FLAG_UNUSED_0x4A0 ', '#define %s %s // Shining Helix\n#define FLAG_UNUSED_0x4A0 ' % (name, unused), 1)
        open('include/constants/flags.h', 'w').write(fl)

def mons(rows):
    return [{'min_level': a, 'max_level': b, 'species': 'SPECIES_' + s} for s, a, b in rows]

def set_encounters(mapid, label, **kinds):
    w = json.load(open('src/data/wild_encounters.json'))
    enc = w['wild_encounter_groups'][0]['encounters']
    enc[:] = [e for e in enc if not e['base_label'].startswith(label + '_')]
    for ver in ('FireRed', 'LeafGreen'):
        enc.append(dict({'map': mapid, 'base_label': label + '_' + ver}, **kinds))
    json.dump(w, open('src/data/wild_encounters.json', 'w'), indent=2)
    open('src/data/wild_encounters.json', 'a').write('\n')

# ---------------------------------------------------------------- Tidemark Point
m = header('MAP_TIDEMARK_POINT', 'TidemarkPoint', 'LAYOUT_TIDEMARK_POINT', 'MUS_RG_SEVII_123', 'MAP_TYPE_ROUTE', True, weather='WEATHER_SUNNY')
m['region_map_section'] = 'MAPSEC_ROUTE_2'
m['connections'] = [{'map': 'MAP_TIDEMARK_WOODS', 'offset': 0, 'direction': 'up'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_FISHER', 6, 12, 'TidemarkPoint_EventScript_Fisher', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 25, 25, 'TidemarkPoint_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 23, 22, 'TidemarkPoint_EventScript_ItemPotion', flag='FLAG_ITEM_TIDEMARK_POINT_POTION'),
]
m['warp_events'] = []
m['coord_events'] = []
m['bg_events'] = []
save_map('TidemarkPoint', m, '''TidemarkPoint_MapScripts::
	.byte 0

TidemarkPoint_EventScript_Fisher::
	msgbox TidemarkPoint_Text_Fisher, MSGBOX_NPC
	end

TidemarkPoint_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkPoint_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkPoint_EventScript_ItemPotion::
	finditem ITEM_POTION
	end

TidemarkPoint_Text_Fisher:
	.string "This point is the best fishing spot\\n"
	.string "on the whole island. Shh!$"

TidemarkPoint_Text_Pyukumuku:
	.string "A PYUKUMUKU is sunbathing.\\n"
	.string "It doesn't seem to mind you.$"
''')
add_layout('LAYOUT_TIDEMARK_POINT', 'TidemarkPoint_Layout', 32, 30, 'TidemarkPoint')
add_to_group('TidemarkPoint')
add_script_include('TidemarkPoint', 'TidemarkWoods')
add_flag('FLAG_ITEM_TIDEMARK_POINT_POTION', 'FLAG_UNUSED_0x4A9')
rs = open('src/data/region_map/region_map_sections.json').read()
rs = rs.replace('"id": "MAPSEC_ROUTE_2",\n      "name": "ROUTE 2",', '"id": "MAPSEC_ROUTE_2",\n      "name": "TIDEMARK POINT",')
open('src/data/region_map/region_map_sections.json', 'w').write(rs)
WATER = mons([('TENTACOOL', 5, 15), ('WINGULL', 5, 15), ('FINNEON', 10, 20), ('PYUKUMUKU', 10, 20), ('MANTYKE', 15, 25)])
FISH = mons([('MAGIKARP', 5, 10), ('FINNEON', 5, 10), ('REMORAID', 10, 20), ('LUVDISC', 10, 20), ('FINNEON', 10, 20),
             ('WISHIWASHI_SOLO', 20, 30), ('REMORAID', 20, 30), ('LUVDISC', 20, 30), ('CLAUNCHER', 25, 35), ('BRUXISH', 25, 35)])
LAND = mons([('WINGULL', 4, 6), ('PIKIPEK', 4, 6), ('SKWOVET', 4, 6), ('BUNNELBY', 4, 6), ('CRABRAWLER', 5, 7), ('WOOPER', 5, 7),
             ('WINGULL', 5, 7), ('PICHU', 5, 7), ('CORPHISH', 5, 7), ('PYUKUMUKU', 5, 7), ('SHELLOS', 6, 8), ('SHELLOS', 6, 8)])
set_encounters('MAP_TIDEMARK_POINT', 'sTidemarkPoint', land_mons={'encounter_rate': 21, 'mons': LAND},
               water_mons={'encounter_rate': 2, 'mons': WATER}, fishing_mons={'encounter_rate': 20, 'mons': FISH})

# ---------------------------------------------------------------- the cave in the woods
add_layout('LAYOUT_TIDEMARK_WOODS_CAVE', 'TidemarkWoods_Cave_Layout', 26, 19, 'TidemarkWoods_Cave', secondary='gTileset_RockTunnel')
m = header('MAP_TIDEMARK_WOODS_CAVE', 'TidemarkWoods_Cave', 'LAYOUT_TIDEMARK_WOODS_CAVE', 'MUS_RG_SEVII_CAVE', 'MAP_TYPE_UNDERGROUND')
m['region_map_section'] = 'MAPSEC_VIRIDIAN_FOREST'
m['battle_scene'] = 'MAP_BATTLE_SCENE_NORMAL'
m['object_events'] = [obj('OBJ_EVENT_GFX_ITEM_BALL', 4, 3, 'TidemarkWoods_Cave_EventScript_ItemHardStone', flag='FLAG_ITEM_TIDEMARK_WOODS_CAVE_HARD_STONE'),
                      obj('OBJ_EVENT_GFX_HIKER', 21, 5, 'TidemarkWoods_Cave_EventScript_Hiker', 'MOVEMENT_TYPE_WANDER_AROUND', rx=1, ry=1)]
m['warp_events'] = [warp(12, 17, 'MAP_TIDEMARK_WOODS', 0, 3)]
m['coord_events'] = []
m['bg_events'] = []
save_map('TidemarkWoods_Cave', m, '''TidemarkWoods_Cave_MapScripts::
	.byte 0

TidemarkWoods_Cave_EventScript_ItemHardStone::
	finditem ITEM_HARD_STONE
	end

TidemarkWoods_Cave_EventScript_Hiker::
	msgbox TidemarkWoods_Cave_Text_Hiker, MSGBOX_NPC
	end

TidemarkWoods_Cave_Text_Hiker:
	.string "I found this little cave by\\n"
	.string "accident! Rock POKéMON love it here.$"
''')
add_to_group('TidemarkWoods_Cave', 'gMapGroup_IndoorTidemark')
add_script_include('TidemarkWoods_Cave', 'TidemarkPoint')
add_flag('FLAG_ITEM_TIDEMARK_WOODS_CAVE_HARD_STONE', 'FLAG_UNUSED_0x4AA')
CAVE = mons([('ROGGENROLA', 5, 7), ('WOOBAT', 5, 7), ('DIGLETT', 5, 7), ('GEODUDE', 5, 7), ('NOIBAT', 6, 8), ('ROLYCOLY', 6, 8),
             ('ROGGENROLA', 6, 8), ('WOOBAT', 6, 8), ('NOSEPASS', 6, 8), ('DWEBBLE', 6, 8), ('CARBINK', 8, 8), ('CARBINK', 8, 8)])
set_encounters('MAP_TIDEMARK_WOODS_CAVE', 'sTidemarkWoodsCave', land_mons={'encounter_rate': 10, 'mons': CAVE})
print('ok')
