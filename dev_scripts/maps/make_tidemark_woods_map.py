#!/usr/bin/env python3
"""Shining Helix: Tidemark Woods map data, its connection to Route 1, trainers, items and wild Pokemon.
Safe to run more than once. Run from the repo root after build_tidemark_woods.py and make_tidemark_route1_map.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_tidemark_maps import obj, warp, sign, header  # noqa: E402

m = header('MAP_TIDEMARK_WOODS', 'TidemarkWoods', 'LAYOUT_TIDEMARK_WOODS', 'MUS_RG_VIRIDIAN_FOREST', 'MAP_TYPE_ROUTE', True)
m['region_map_section'] = 'MAPSEC_VIRIDIAN_FOREST'
m['connections'] = [{'map': 'MAP_TIDEMARK_ROUTE1', 'offset': 12, 'direction': 'right'}]
bug = dict(obj('OBJ_EVENT_GFX_BUG_CATCHER_FRLG', 0, 0, ''), trainer_type='TRAINER_TYPE_NORMAL')
m['object_events'] = [
    dict(bug, x=16, y=8, movement_type='MOVEMENT_TYPE_FACE_LEFT', trainer_sight_or_berry_tree_id='4', script='TidemarkWoods_EventScript_Rick'),
    dict(bug, x=7, y=21, movement_type='MOVEMENT_TYPE_FACE_DOWN', trainer_sight_or_berry_tree_id='3', script='TidemarkWoods_EventScript_Doug'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 9, 5, 'TidemarkWoods_EventScript_ItemAntidote', flag='FLAG_ITEM_TIDEMARK_WOODS_ANTIDOTE'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 3, 26, 'TidemarkWoods_EventScript_ItemPokeBall', flag='FLAG_ITEM_TIDEMARK_WOODS_POKE_BALL'),
    obj('OBJ_EVENT_GFX_LASS', 22, 27, 'TidemarkWoods_EventScript_Lass', 'MOVEMENT_TYPE_WANDER_AROUND', rx=1, ry=1),
]
m['warp_events'] = []
m['coord_events'] = []
m['bg_events'] = []
script = '''TidemarkWoods_MapScripts::
	.byte 0

TidemarkWoods_EventScript_Rick::
	trainerbattle_single TRAINER_BUG_CATCHER_RICK, TidemarkWoods_Text_RickIntro, TidemarkWoods_Text_RickDefeat
	msgbox TidemarkWoods_Text_RickPostBattle, MSGBOX_AUTOCLOSE
	end

TidemarkWoods_EventScript_Doug::
	trainerbattle_single TRAINER_BUG_CATCHER_DOUG, TidemarkWoods_Text_DougIntro, TidemarkWoods_Text_DougDefeat
	msgbox TidemarkWoods_Text_DougPostBattle, MSGBOX_AUTOCLOSE
	end

TidemarkWoods_EventScript_ItemAntidote::
	finditem ITEM_ANTIDOTE
	end

TidemarkWoods_EventScript_ItemPokeBall::
	finditem ITEM_POKE_BALL, 2
	end

TidemarkWoods_EventScript_Lass::
	msgbox TidemarkWoods_Text_Lass, MSGBOX_NPC
	end

TidemarkWoods_EventScript_Sign::
	msgbox TidemarkWoods_Text_Sign, MSGBOX_SIGN
	end

TidemarkWoods_Text_RickIntro:
	.string "Hey! You have POKéMON!\\n"
	.string "Come on! Let's battle 'em!$"

TidemarkWoods_Text_RickDefeat:
	.string "No! My bugs!$"

TidemarkWoods_Text_RickPostBattle:
	.string "The woods are full of bugs. I'm\\n"
	.string "going to catch every one of them!$"

TidemarkWoods_Text_DougIntro:
	.string "I've been training in these woods\\n"
	.string "all week! You're going down!$"

TidemarkWoods_Text_DougDefeat:
	.string "Huh? I lost?$"

TidemarkWoods_Text_DougPostBattle:
	.string "BROOKS's WATER POKéMON are tough.\\n"
	.string "Maybe I need some GRASS types...$"

TidemarkWoods_Text_Lass:
	.string "The flowers here only open on\\n"
	.string "sunny days. Aren't they pretty?$"

TidemarkWoods_Text_Sign:
	.string "TIDEMARK WOODS\\n"
	.string "Please don't scare the POKéMON.$"
'''
d = 'data/maps/TidemarkWoods'
os.makedirs(d, exist_ok=True)
json.dump(m, open(d + '/map.json', 'w'), indent=2)
open(d + '/map.json', 'a').write('\n')
open(d + '/scripts.inc', 'w').write(script)

# Route 1 connects west to the woods
p = 'data/maps/TidemarkRoute1/map.json'
r = json.load(open(p))
r['connections'] = [c for c in r['connections'] if c['map'] != 'MAP_TIDEMARK_WOODS'] + \
                   [{'map': 'MAP_TIDEMARK_WOODS', 'offset': -12, 'direction': 'left'}]
json.dump(r, open(p, 'w'), indent=2)
open(p, 'a').write('\n')

g = json.load(open('data/maps/map_groups.json'))
if 'TidemarkWoods' not in g['gMapGroup_TownsAndRoutes_Frlg']:
    g['gMapGroup_TownsAndRoutes_Frlg'].append('TidemarkWoods')
    json.dump(g, open('data/maps/map_groups.json', 'w'), indent=2)
    open('data/maps/map_groups.json', 'a').write('\n')

lj = json.load(open('data/layouts/layouts.json'))
if not any(l.get('id') == 'LAYOUT_TIDEMARK_WOODS' for l in lj['layouts']):
    lj['layouts'].append({'id': 'LAYOUT_TIDEMARK_WOODS', 'name': 'TidemarkWoods_Layout', 'width': 32, 'height': 32,
                          'border_width': 2, 'border_height': 2, 'primary_tileset': 'gTileset_General_Frlg',
                          'secondary_tileset': 'gTileset_SeviiIslands123',
                          'border_filepath': 'data/layouts/TidemarkWoods/border.bin',
                          'blockdata_filepath': 'data/layouts/TidemarkWoods/map.bin', 'layout_version': 'frlg'})
    json.dump(lj, open('data/layouts/layouts.json', 'w'), indent=2)
    open('data/layouts/layouts.json', 'a').write('\n')

es = open('data/event_scripts.s').read()
if 'TidemarkWoods/scripts.inc' not in es:
    es = es.replace('\t.include "data/maps/TidemarkRoute1/scripts.inc"\n',
                    '\t.include "data/maps/TidemarkRoute1/scripts.inc"\n\t.include "data/maps/TidemarkWoods/scripts.inc"\n')
    open('data/event_scripts.s', 'w').write(es)

fl = open('include/constants/flags.h').read()
if 'FLAG_ITEM_TIDEMARK_WOODS_ANTIDOTE' not in fl:
    fl = fl.replace('#define FLAG_UNUSED_0x4A0 ', '#define FLAG_ITEM_TIDEMARK_WOODS_ANTIDOTE FLAG_UNUSED_0x4A5 // Shining Helix\n#define FLAG_ITEM_TIDEMARK_WOODS_POKE_BALL FLAG_UNUSED_0x4A6 // Shining Helix\n#define FLAG_UNUSED_0x4A0 ', 1)
    open('include/constants/flags.h', 'w').write(fl)

rs = open('src/data/region_map/region_map_sections.json').read()
rs = rs.replace('"id": "MAPSEC_VIRIDIAN_FOREST",\n      "name": "VIRIDIAN FOREST",', '"id": "MAPSEC_VIRIDIAN_FOREST",\n      "name": "TIDEMARK WOODS",')
open('src/data/region_map/region_map_sections.json', 'w').write(rs)

def mons(rows):
    return [{'min_level': a, 'max_level': b, 'species': 'SPECIES_' + s} for s, a, b in rows]
LAND = mons([('GRUBBIN', 3, 5), ('CUTIEFLY', 3, 5), ('SEWADDLE', 3, 5), ('BLIPBUG', 3, 5), ('FOMANTIS', 4, 6), ('SKWOVET', 4, 6),
             ('SPINARAK', 4, 6), ('NICKIT', 4, 6), ('BOUNSWEET', 4, 6), ('MORELULL', 4, 6), ('HOOTHOOT', 5, 6), ('PIKIPEK', 5, 6)])
w = json.load(open('src/data/wild_encounters.json'))
enc = w['wild_encounter_groups'][0]['encounters']
enc[:] = [e for e in enc if not e['base_label'].startswith('sTidemarkWoods_')]
for ver in ('FireRed', 'LeafGreen'):
    enc.append({'map': 'MAP_TIDEMARK_WOODS', 'base_label': 'sTidemarkWoods_' + ver, 'land_mons': {'encounter_rate': 25, 'mons': LAND}})
json.dump(w, open('src/data/wild_encounters.json', 'w'), indent=2)
open('src/data/wild_encounters.json', 'a').write('\n')
print('ok')
