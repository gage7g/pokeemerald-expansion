#!/usr/bin/env python3
"""Shining Helix: Route 1 (Tidemark Isle) map data, connection to Tidemark Town and wild Pokemon.
Safe to run more than once. Run from the repo root after build_tidemark_route1.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_tidemark_maps import obj, warp, sign, header  # noqa: E402  (re-running it is harmless)

m = header('MAP_TIDEMARK_ROUTE1', 'TidemarkRoute1', 'LAYOUT_TIDEMARK_ROUTE1', 'MUS_RG_ROUTE1', 'MAP_TYPE_ROUTE', True, weather='WEATHER_SUNNY')
m['region_map_section'] = 'MAPSEC_ROUTE_1'
m['connections'] = [{'map': 'MAP_TIDEMARK_TOWN', 'offset': 0, 'direction': 'down'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_ITEM_BALL', 8, 31, 'TidemarkRoute1_EventScript_ItemPotion', flag='FLAG_ITEM_TIDEMARK_ROUTE1_POTION'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 12, 4, 'TidemarkRoute1_EventScript_ItemPokeBall', flag='FLAG_ITEM_TIDEMARK_ROUTE1_POKE_BALL'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 26, 15, 'TidemarkRoute1_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 18, 4, 'TidemarkRoute1_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 27, 30, 'TidemarkRoute1_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_BOY', 16, 36, 'TidemarkRoute1_EventScript_Boy', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=0),
    obj('OBJ_EVENT_GFX_LEADER_BROOKS', 20, 4, 'TidemarkRoute1_EventScript_Brooks', 'MOVEMENT_TYPE_FACE_UP', flag='FLAG_TALKED_BROOKS_COVE'),
    obj('OBJ_EVENT_GFX_SWIMMER_F_LAND', 24, 22, 'TidemarkRoute1_EventScript_Swimmer', 'MOVEMENT_TYPE_FACE_RIGHT'),
]
m['warp_events'] = []
m['coord_events'] = []
m['bg_events'] = [sign(15, 38, 'TidemarkRoute1_EventScript_RouteSign')]
script = '''TidemarkRoute1_MapScripts::
	.byte 0

TidemarkRoute1_EventScript_ItemPotion::
	finditem ITEM_POTION
	end

TidemarkRoute1_EventScript_ItemPokeBall::
	finditem ITEM_POKE_BALL, 3
	end

TidemarkRoute1_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkRoute1_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkRoute1_EventScript_Brooks::
	lock
	faceplayer
	msgbox TidemarkRoute1_Text_Brooks, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	setflag FLAG_TALKED_BROOKS_COVE
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
	release
	end

TidemarkRoute1_EventScript_Boy::
	msgbox TidemarkRoute1_Text_Boy, MSGBOX_NPC
	end

TidemarkRoute1_EventScript_Swimmer::
	msgbox TidemarkRoute1_Text_Swimmer, MSGBOX_NPC
	end

TidemarkRoute1_EventScript_RouteSign::
	msgbox TidemarkRoute1_Text_RouteSign, MSGBOX_SIGN
	end

TidemarkRoute1_Text_Pyukumuku:
	.string "A PYUKUMUKU is stuck on the sand.\\n"
	.string "BROOKS will come for it, right?$"

TidemarkRoute1_Text_Brooks:
	.string "BROOKS: Oh, hey! Is that you, kid?\\p"
	.string "The tide dumped a whole bunch of\\n"
	.string "PYUKUMUKU on the sand again.\\l"
	.string "I've been tossing them back all day!\\p"
	.string "You got your first POKéMON, huh?\\n"
	.string "Then you're here for a battle!\\p"
	.string "Meet me back at the GYM. I'll be\\n"
	.string "waiting for you!$"

TidemarkRoute1_Text_Boy:
	.string "Wild POKéMON live in the tall grass.\\n"
	.string "Don't go in there without your own!$"

TidemarkRoute1_Text_Swimmer:
	.string "I saw BROOKS running up the beach\\n"
	.string "with a PYUKUMUKU under each arm!$"

TidemarkRoute1_Text_RouteSign:
	.string "ROUTE 1\\n"
	.string "TIDEMARK TOWN - NORTH COVE$"
'''
d = 'data/maps/TidemarkRoute1'
os.makedirs(d, exist_ok=True)
json.dump(m, open(d + '/map.json', 'w'), indent=2)
open(d + '/map.json', 'a').write('\n')
open(d + '/scripts.inc', 'w').write(script)

# Tidemark Town connects up to the route
p = 'data/maps/TidemarkTown/map.json'
town = json.load(open(p))
town['connections'] = [{'map': 'MAP_TIDEMARK_ROUTE1', 'offset': 0, 'direction': 'up'}]
json.dump(town, open(p, 'w'), indent=2)
open(p, 'a').write('\n')

g = json.load(open('data/maps/map_groups.json'))
if 'TidemarkRoute1' not in g['gMapGroup_TownsAndRoutes_Frlg']:
    g['gMapGroup_TownsAndRoutes_Frlg'].append('TidemarkRoute1')
    json.dump(g, open('data/maps/map_groups.json', 'w'), indent=2)
    open('data/maps/map_groups.json', 'a').write('\n')

lj = json.load(open('data/layouts/layouts.json'))
if not any(l.get('id') == 'LAYOUT_TIDEMARK_ROUTE1' for l in lj['layouts']):
    lj['layouts'].append({'id': 'LAYOUT_TIDEMARK_ROUTE1', 'name': 'TidemarkRoute1_Layout', 'width': 34, 'height': 44,
                          'border_width': 2, 'border_height': 2, 'primary_tileset': 'gTileset_General_Frlg',
                          'secondary_tileset': 'gTileset_SeviiIslands123',
                          'border_filepath': 'data/layouts/TidemarkRoute1/border.bin',
                          'blockdata_filepath': 'data/layouts/TidemarkRoute1/map.bin', 'layout_version': 'frlg'})
    json.dump(lj, open('data/layouts/layouts.json', 'w'), indent=2)
    open('data/layouts/layouts.json', 'a').write('\n')

es = open('data/event_scripts.s').read()
if 'TidemarkRoute1/scripts.inc' not in es:
    es = es.replace('\t.include "data/maps/TidemarkTown/scripts.inc"\n',
                    '\t.include "data/maps/TidemarkTown/scripts.inc"\n\t.include "data/maps/TidemarkRoute1/scripts.inc"\n')
    open('data/event_scripts.s', 'w').write(es)

# flags for the item balls
fl = open('include/constants/flags.h').read()
if 'FLAG_ITEM_TIDEMARK_ROUTE1_POTION' not in fl:
    fl = fl.replace('#define FLAG_UNUSED_0x4A0 ', '#define FLAG_ITEM_TIDEMARK_ROUTE1_POTION FLAG_UNUSED_0x4A0 // Shining Helix\n#define FLAG_ITEM_TIDEMARK_ROUTE1_POKE_BALL FLAG_UNUSED_0x4A1 // Shining Helix\n#define FLAG_UNUSED_0x4A0 ', 1)
    open('include/constants/flags.h', 'w').write(fl)

# wild Pokemon (FireRed and LeafGreen get the same)
def mons(rows):
    return [{'min_level': a, 'max_level': b, 'species': 'SPECIES_' + s} for s, a, b in rows]
LAND = mons([('WINGULL', 2, 3), ('PIKIPEK', 2, 3), ('SKWOVET', 2, 4), ('BUNNELBY', 2, 4), ('WOOPER', 3, 4), ('PIKIPEK', 3, 4),
             ('WINGULL', 3, 4), ('SKWOVET', 3, 4), ('CRABRAWLER', 3, 5), ('PICHU', 3, 4), ('CORPHISH', 4, 5), ('PYUKUMUKU', 4, 5)])
WATER = mons([('TENTACOOL', 5, 15), ('WINGULL', 5, 15), ('FINNEON', 10, 20), ('PYUKUMUKU', 10, 20), ('MANTYKE', 15, 25)])
FISH = mons([('MAGIKARP', 5, 10), ('FINNEON', 5, 10), ('REMORAID', 10, 20), ('LUVDISC', 10, 20), ('FINNEON', 10, 20),
             ('WISHIWASHI_SOLO', 20, 30), ('REMORAID', 20, 30), ('LUVDISC', 20, 30), ('CLAUNCHER', 25, 35), ('BRUXISH', 25, 35)])
w = json.load(open('src/data/wild_encounters.json'))
enc = w['wild_encounter_groups'][0]['encounters']
enc[:] = [e for e in enc if not e['base_label'].startswith(('sTidemarkRoute1_', 'sTidemarkTown_'))]
for ver in ('FireRed', 'LeafGreen'):
    enc.append({'map': 'MAP_TIDEMARK_ROUTE1', 'base_label': 'sTidemarkRoute1_' + ver,
                'land_mons': {'encounter_rate': 21, 'mons': LAND},
                'water_mons': {'encounter_rate': 2, 'mons': WATER},
                'fishing_mons': {'encounter_rate': 20, 'mons': FISH}})
    enc.append({'map': 'MAP_TIDEMARK_TOWN', 'base_label': 'sTidemarkTown_' + ver,
                'water_mons': {'encounter_rate': 2, 'mons': WATER},
                'fishing_mons': {'encounter_rate': 20, 'mons': FISH}})
json.dump(w, open('src/data/wild_encounters.json', 'w'), indent=2)
open('src/data/wild_encounters.json', 'a').write('\n')
print('ok')
