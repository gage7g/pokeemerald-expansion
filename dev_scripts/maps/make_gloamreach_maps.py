#!/usr/bin/env python3
"""Shining Helix: Gloamreach (island 2) map data: Duskmurk Town and its buildings, Duskmurk Marsh,
gym 2 (Marley), and the ferry between Tidemark and Duskmurk harbors. Safe to re-run.
Run from the repo root after build_duskmurk.py and build_duskmurk_marsh.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_tidemark_maps import obj, warp, sign, header  # noqa: E402
from make_tidemark_point_maps import save_map, add_layout, add_to_group, add_script_include, add_flag, mons, set_encounters  # noqa: E402

def town_header(mid, name, layout, music, mtype, **kw):
    h = header(mid, name, layout, music, mtype, **kw)
    h['region_map_section'] = 'MAPSEC_VIRIDIAN_CITY'
    return h

# ---------------------------------------------------------------- Duskmurk Town
m = town_header('MAP_DUSKMURK_TOWN', 'DuskmurkTown', 'LAYOUT_DUSKMURK_TOWN', 'MUS_RG_VIRIDIAN', 'MAP_TYPE_TOWN', show=True, weather='WEATHER_FOG_HORIZONTAL')
m['connections'] = [{'map': 'MAP_DUSKMURK_MARSH', 'offset': 2, 'direction': 'up'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_OLD_WOMAN', 20, 27, 'DuskmurkTown_EventScript_OldWoman', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_BOY', 17, 23, 'DuskmurkTown_EventScript_Boy', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=0),
    obj('OBJ_EVENT_GFX_SAILOR_FRLG', 9, 38, 'DuskmurkTown_EventScript_Sailor', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_FISHER', 34, 28, 'DuskmurkTown_EventScript_Fisher', 'MOVEMENT_TYPE_FACE_RIGHT'),
]
m['warp_events'] = [
    warp(13, 22, 'MAP_DUSKMURK_TOWN_POKEMON_CENTER_1F', 0),
    warp(26, 22, 'MAP_DUSKMURK_TOWN_MART', 0),
    warp(15, 28, 'MAP_DUSKMURK_TOWN_HOUSE1', 0),
    warp(26, 38, 'MAP_DUSKMURK_TOWN_HOUSE2', 0),
    warp(20, 8, 'MAP_DUSKMURK_TOWN_GYM', 0),
    warp(7, 43, 'MAP_DUSKMURK_TOWN_HARBOR', 0),
]
m['coord_events'] = []
m['bg_events'] = [sign(22, 10, 'DuskmurkTown_EventScript_TownSign')]
save_map('DuskmurkTown', m, '''DuskmurkTown_MapScripts::
	.byte 0

DuskmurkTown_EventScript_TownSign::
	msgbox DuskmurkTown_Text_TownSign, MSGBOX_SIGN
	end

DuskmurkTown_EventScript_OldWoman::
	msgbox DuskmurkTown_Text_OldWoman, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Boy::
	msgbox DuskmurkTown_Text_Boy, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Sailor::
	msgbox DuskmurkTown_Text_Sailor, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Fisher::
	msgbox DuskmurkTown_Text_Fisher, MSGBOX_NPC
	end

DuskmurkTown_Text_TownSign:
	.string "DUSKMURK TOWN\\n"
	.string "The light is low, but the hearts are warm.$"

DuskmurkTown_Text_OldWoman:
	.string "The marsh up north swallows the\\n"
	.string "sun. Stay on the path, dearie.$"

DuskmurkTown_Text_Boy:
	.string "Our GYM LEADER, MARLEY, grows the\\n"
	.string "creepiest plants on the island!$"

DuskmurkTown_Text_Sailor:
	.string "The ferry back to TIDEMARK is in\\n"
	.string "the harbor building.$"

DuskmurkTown_Text_Fisher:
	.string "Strange folks in fancy coats keep\\n"
	.string "heading toward the canyon lately...$"
''')
add_layout('LAYOUT_DUSKMURK_TOWN', 'DuskmurkTown_Layout', 40, 49, 'DuskmurkTown')
add_to_group('DuskmurkTown')
add_script_include('DuskmurkTown', 'TidemarkWoods_Cave')

# ---------------------------------------------------------------- interiors
def interior(name, mid, layout, objs, warps, script, music='MUS_RG_SEVII_123', **kw):
    m = town_header(mid, name, layout, music, 'MAP_TYPE_INDOOR', **kw)
    m['object_events'] = objs
    m['warp_events'] = warps
    m['coord_events'] = []
    m['bg_events'] = []
    save_map(name, m, script)
    add_to_group(name, 'gMapGroup_IndoorTidemark')

interior('DuskmurkTown_PokemonCenter_1F', 'MAP_DUSKMURK_TOWN_POKEMON_CENTER_1F', 'LAYOUT_POKEMON_CENTER_1F_FRLG',
         [obj('OBJ_EVENT_GFX_NURSE_FRLG', 7, 2, 'DuskmurkTown_PokemonCenter_1F_EventScript_Nurse', local_id='LOCALID_DUSKMURK_NURSE')],
         [warp(7, 8, 'MAP_DUSKMURK_TOWN', 0, 3)], '''DuskmurkTown_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, DuskmurkTown_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

DuskmurkTown_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_VIRIDIAN_CITY
	end

DuskmurkTown_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end
''', music='MUS_RG_POKE_CENTER')
interior('DuskmurkTown_Mart', 'MAP_DUSKMURK_TOWN_MART', 'LAYOUT_MART_FRLG',
         [obj('OBJ_EVENT_GFX_CLERK', 2, 3, 'DuskmurkTown_Mart_EventScript_Clerk', 'MOVEMENT_TYPE_FACE_RIGHT')],
         [warp(4, 7, 'MAP_DUSKMURK_TOWN', 1, 3)], '''DuskmurkTown_Mart_MapScripts::
	.byte 0

DuskmurkTown_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart DuskmurkTown_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
DuskmurkTown_Mart_Items::
	.2byte ITEM_POKE_BALL
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_POTION
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_AWAKENING
	.2byte ITEM_REPEL
	.2byte ITEM_NONE
	release
	end
''', music='MUS_RG_POKE_CENTER')
interior('DuskmurkTown_House1', 'MAP_DUSKMURK_TOWN_HOUSE1', 'LAYOUT_HOUSE3_FRLG',
         [obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 4, 4, 'DuskmurkTown_House1_EventScript_Woman')],
         [warp(4, 7, 'MAP_DUSKMURK_TOWN', 2, 3)], '''DuskmurkTown_House1_MapScripts::
	.byte 0

DuskmurkTown_House1_EventScript_Woman::
	msgbox DuskmurkTown_House1_Text_Woman, MSGBOX_NPC
	end

DuskmurkTown_House1_Text_Woman:
	.string "Past the marsh there's a dry red\\n"
	.string "canyon. Nobody goes out there...\\p"
	.string "...so why do I see lights out\\n"
	.string "there at night?$"
''')
interior('DuskmurkTown_House2', 'MAP_DUSKMURK_TOWN_HOUSE2', 'LAYOUT_THREE_ISLAND_HOUSE1',
         [obj('OBJ_EVENT_GFX_OLD_MAN_1', 4, 4, 'DuskmurkTown_House2_EventScript_OldMan')],
         [warp(4, 7, 'MAP_DUSKMURK_TOWN', 3, 3)], '''DuskmurkTown_House2_MapScripts::
	.byte 0

DuskmurkTown_House2_EventScript_OldMan::
	msgbox DuskmurkTown_House2_Text_OldMan, MSGBOX_NPC
	end

DuskmurkTown_House2_Text_OldMan:
	.string "MARLEY's POKéMON feed on the gloom\\n"
	.string "of the marsh. GRASS, POISON, GHOST...\\p"
	.string "FIRE and FLYING moves will serve\\n"
	.string "you well in that GYM.$"
''')

# gym 2: Marley
add_layout('LAYOUT_DUSKMURK_TOWN_GYM', 'DuskmurkTown_Gym_Layout', 15, 22, 'DuskmurkTown_Gym',
           primary='gTileset_BuildingFrlg', secondary='gTileset_CeladonGym')
def gym_trainer(gfx, x, y, script, move, sight=3):
    return dict(obj(gfx, x, y, script, move), trainer_type='TRAINER_TYPE_NORMAL', trainer_sight_or_berry_tree_id=str(sight))
interior('DuskmurkTown_Gym', 'MAP_DUSKMURK_TOWN_GYM', 'LAYOUT_DUSKMURK_TOWN_GYM',
         [obj('OBJ_EVENT_GFX_LEADER_MARLEY', 7, 4, 'DuskmurkTown_Gym_EventScript_Marley'),
          obj('OBJ_EVENT_GFX_GYM_GUY', 5, 19, 'DuskmurkTown_Gym_EventScript_GymGuy'),
          gym_trainer('OBJ_EVENT_GFX_PICNICKER_FRLG', 4, 11, 'DuskmurkTown_Gym_EventScript_Tina', 'MOVEMENT_TYPE_FACE_DOWN'),
          gym_trainer('OBJ_EVENT_GFX_LASS_FRLG', 11, 13, 'DuskmurkTown_Gym_EventScript_Kay', 'MOVEMENT_TYPE_FACE_LEFT'),
          gym_trainer('OBJ_EVENT_GFX_BEAUTY_FRLG', 7, 8, 'DuskmurkTown_Gym_EventScript_Bridget', 'MOVEMENT_TYPE_FACE_DOWN')],
         [warp(6, 20, 'MAP_DUSKMURK_TOWN', 4, 3), warp(7, 20, 'MAP_DUSKMURK_TOWN', 4, 3), warp(8, 20, 'MAP_DUSKMURK_TOWN', 4, 3)],
         '''DuskmurkTown_Gym_MapScripts::
	.byte 0

DuskmurkTown_Gym_EventScript_Tina::
	trainerbattle_single TRAINER_PICNICKER_TINA, DuskmurkTown_Gym_Text_TinaIntro, DuskmurkTown_Gym_Text_TinaDefeat
	msgbox DuskmurkTown_Gym_Text_TinaPost, MSGBOX_AUTOCLOSE
	end

DuskmurkTown_Gym_EventScript_Kay::
	trainerbattle_single TRAINER_LASS_KAY, DuskmurkTown_Gym_Text_KayIntro, DuskmurkTown_Gym_Text_KayDefeat
	msgbox DuskmurkTown_Gym_Text_KayPost, MSGBOX_AUTOCLOSE
	end

DuskmurkTown_Gym_EventScript_Bridget::
	trainerbattle_single TRAINER_BEAUTY_BRIDGET, DuskmurkTown_Gym_Text_BridgetIntro, DuskmurkTown_Gym_Text_BridgetDefeat
	msgbox DuskmurkTown_Gym_Text_BridgetPost, MSGBOX_AUTOCLOSE
	end

DuskmurkTown_Gym_Text_TinaIntro:
	.string "Lost in the hedges already?\\n"
	.string "The marsh swallows the careless!$"

DuskmurkTown_Gym_Text_TinaDefeat:
	.string "Okay, okay, you found your way!$"

DuskmurkTown_Gym_Text_TinaPost:
	.string "The path bends left before it\\n"
	.string "lets you go up. Remember that.$"

DuskmurkTown_Gym_Text_KayIntro:
	.string "Shh… Do you hear the hedges\\n"
	.string "whisper? That's my POKéMON!$"

DuskmurkTown_Gym_Text_KayDefeat:
	.string "The whispers stopped…$"

DuskmurkTown_Gym_Text_KayPost:
	.string "MARLEY's POKéMON love to poison\\n"
	.string "and to haunt. Bring ANTIDOTES.$"

DuskmurkTown_Gym_Text_BridgetIntro:
	.string "Nobody walks the sand path to\\n"
	.string "MARLEY without getting past me!$"

DuskmurkTown_Gym_Text_BridgetDefeat:
	.string "My garden wilted…$"

DuskmurkTown_Gym_Text_BridgetPost:
	.string "Go on. MARLEY is waiting at\\n"
	.string "the end of the sand.$"

DuskmurkTown_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE02_GET, DuskmurkTown_Gym_EventScript_GymGuyWon
	msgbox DuskmurkTown_Gym_Text_GymGuy, MSGBOX_NPC
	end

DuskmurkTown_Gym_EventScript_GymGuyWon::
	msgbox DuskmurkTown_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

DuskmurkTown_Gym_EventScript_Marley::
	trainerbattle_single TRAINER_LEADER_MARLEY, DuskmurkTown_Gym_Text_MarleyIntro, DuskmurkTown_Gym_Text_MarleyDefeat, DuskmurkTown_Gym_EventScript_DefeatedMarley, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_MARLEY, DuskmurkTown_Gym_EventScript_GiveTM
	msgbox DuskmurkTown_Gym_Text_MarleyPostBattle
	release
	end

DuskmurkTown_Gym_EventScript_DefeatedMarley::
	setflag FLAG_BADGE02_GET
	message DuskmurkTown_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto DuskmurkTown_Gym_EventScript_GiveTM
	end

DuskmurkTown_Gym_EventScript_GiveTM::
	msgbox DuskmurkTown_Gym_Text_TakeThis
	checkitemspace ITEM_TM_GIGA_DRAIN
	goto_if_eq VAR_RESULT, FALSE, DuskmurkTown_Gym_EventScript_NoRoom
	giveitem ITEM_TM_GIGA_DRAIN
	setflag FLAG_GOT_TM_FROM_MARLEY
	msgbox DuskmurkTown_Gym_Text_ExplainTM
	release
	end

DuskmurkTown_Gym_EventScript_NoRoom::
	msgbox DuskmurkTown_Gym_Text_NoRoom
	release
	end

DuskmurkTown_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\\p"
	.string "MARLEY's team loves the damp and the\\n"
	.string "dark. The whole field turns to swamp,\\l"
	.string "so your POKéMON will slow down!\\p"
	.string "Hit hard and hit fast!$"

DuskmurkTown_Gym_Text_GymGuyWon:
	.string "You cleared the swamp! Nice!$"

DuskmurkTown_Gym_Text_MarleyIntro:
	.string "MARLEY: Shh... you'll wake them.\\p"
	.string "My POKéMON grow in places the sun\\n"
	.string "forgot. Let's see if you wilt.$"

DuskmurkTown_Gym_Text_MarleyDefeat:
	.string "...You didn't wilt at all.\\p"
	.string "Take the GLOOM BADGE. You earned it.$"

DuskmurkTown_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the GLOOM BADGE\\n"
	.string "from MARLEY!$"

DuskmurkTown_Gym_Text_TakeThis:
	.string "MARLEY: And this. A little\\n"
	.string "something from my garden.$"

DuskmurkTown_Gym_Text_ExplainTM:
	.string "GIGA DRAIN. It drinks your foe's\\n"
	.string "strength to heal your own.\\p"
	.string "...Be careful in the canyon east of\\n"
	.string "the marsh. Something's wrong there.$"

DuskmurkTown_Gym_Text_NoRoom:
	.string "Your bag is full.$"

DuskmurkTown_Gym_Text_MarleyPostBattle:
	.string "MARLEY: The marsh will remember you.$"
''', music='MUS_RG_GYM', scene='MAP_BATTLE_SCENE_GYM')
add_flag('FLAG_GOT_TM_FROM_MARLEY', 'FLAG_UNUSED_0x4AB')

# harbor and the ferry
interior('DuskmurkTown_Harbor', 'MAP_DUSKMURK_TOWN_HARBOR', 'LAYOUT_ISLAND_HARBOR_FRLG',
         [obj('OBJ_EVENT_GFX_SEAGALLOP', 8, 9, '0x0'),
          obj('OBJ_EVENT_GFX_SAILOR_FRLG', 8, 6, 'DuskmurkTown_Harbor_EventScript_Sailor')],
         [warp(8, 2, 'MAP_DUSKMURK_TOWN', 5, 3)], '''DuskmurkTown_Harbor_MapScripts::
	.byte 0

DuskmurkTown_Harbor_EventScript_Sailor::
	lock
	faceplayer
	msgbox DuskmurkTown_Harbor_Text_Sail, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DuskmurkTown_Harbor_EventScript_Stay
	msgbox DuskmurkTown_Harbor_Text_AllAboard
	closemessage
	warp MAP_TIDEMARK_TOWN_HARBOR, 8, 5
	waitstate
	release
	end

DuskmurkTown_Harbor_EventScript_Stay::
	msgbox DuskmurkTown_Harbor_Text_Stay
	release
	end

DuskmurkTown_Harbor_Text_Sail:
	.string "Want to sail back to TIDEMARK?$"

DuskmurkTown_Harbor_Text_AllAboard:
	.string "All aboard! Next stop, TIDEMARK!$"

DuskmurkTown_Harbor_Text_Stay:
	.string "Come back anytime.$"
''')

# (Tidemark's sailor, who sails here once you have Brooks's badge, is in make_tidemark_maps.py)
for n in ('DuskmurkTown_PokemonCenter_1F', 'DuskmurkTown_Mart', 'DuskmurkTown_House1', 'DuskmurkTown_House2',
          'DuskmurkTown_Gym', 'DuskmurkTown_Harbor'):
    add_script_include(n, 'DuskmurkTown')

# ---------------------------------------------------------------- Duskmurk Marsh
m = header('MAP_DUSKMURK_MARSH', 'DuskmurkMarsh', 'LAYOUT_DUSKMURK_MARSH', 'MUS_RG_VIRIDIAN_FOREST', 'MAP_TYPE_ROUTE', True, weather='WEATHER_SHADE')
m['region_map_section'] = 'MAPSEC_ROUTE_3'
m['connections'] = [{'map': 'MAP_DUSKMURK_TOWN', 'offset': -2, 'direction': 'down'}]
bug = dict(obj('OBJ_EVENT_GFX_BUG_CATCHER_FRLG', 0, 0, ''), trainer_type='TRAINER_TYPE_NORMAL')
m['object_events'] = [
    dict(bug, x=21, y=26, movement_type='MOVEMENT_TYPE_FACE_RIGHT', trainer_sight_or_berry_tree_id='3', script='DuskmurkMarsh_EventScript_Sammy'),
    dict(bug, x=10, y=18, movement_type='MOVEMENT_TYPE_FACE_DOWN', trainer_sight_or_berry_tree_id='3', script='DuskmurkMarsh_EventScript_Anthony'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 28, 6, 'DuskmurkMarsh_EventScript_ItemGreatBall', flag='FLAG_ITEM_DUSKMURK_MARSH_GREAT_BALL'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 5, 15, 'DuskmurkMarsh_EventScript_ItemSuperPotion', flag='FLAG_ITEM_DUSKMURK_MARSH_SUPER_POTION'),
]
m['warp_events'] = []
m['coord_events'] = []
m['bg_events'] = []
save_map('DuskmurkMarsh', m, '''DuskmurkMarsh_MapScripts::
	.byte 0

DuskmurkMarsh_EventScript_Sammy::
	trainerbattle_single TRAINER_BUG_CATCHER_SAMMY, DuskmurkMarsh_Text_SammyIntro, DuskmurkMarsh_Text_SammyDefeat
	msgbox DuskmurkMarsh_Text_SammyPostBattle, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_EventScript_Anthony::
	trainerbattle_single TRAINER_BUG_CATCHER_ANTHONY, DuskmurkMarsh_Text_AnthonyIntro, DuskmurkMarsh_Text_AnthonyDefeat
	msgbox DuskmurkMarsh_Text_AnthonyPostBattle, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_EventScript_ItemGreatBall::
	finditem ITEM_GREAT_BALL
	end

DuskmurkMarsh_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end

DuskmurkMarsh_Text_SammyIntro:
	.string "The marsh bugs are the toughest\\n"
	.string "bugs around! Wanna see?$"

DuskmurkMarsh_Text_SammyDefeat:
	.string "Swamped!$"

DuskmurkMarsh_Text_SammyPostBattle:
	.string "My boots are full of mud...$"

DuskmurkMarsh_Text_AnthonyIntro:
	.string "You're not lost, are you? Battle me\\n"
	.string "and I'll tell you the way!$"

DuskmurkMarsh_Text_AnthonyDefeat:
	.string "Oof. Okay, okay.$"

DuskmurkMarsh_Text_AnthonyPostBattle:
	.string "Head south to get back to DUSKMURK.$"
''')
add_layout('LAYOUT_DUSKMURK_MARSH', 'DuskmurkMarsh_Layout', 36, 44, 'DuskmurkMarsh')
add_to_group('DuskmurkMarsh')
add_script_include('DuskmurkMarsh', 'DuskmurkTown_Harbor')
add_flag('FLAG_ITEM_DUSKMURK_MARSH_GREAT_BALL', 'FLAG_UNUSED_0x4AC')
add_flag('FLAG_ITEM_DUSKMURK_MARSH_SUPER_POTION', 'FLAG_UNUSED_0x4AD')
LAND = mons([('ODDISH', 14, 16), ('CROAGUNK', 14, 16), ('WOOPER', 14, 16), ('BUDEW', 14, 16), ('LOTAD', 15, 17), ('SHROOMISH', 15, 17),
             ('TYMPOLE', 15, 17), ('PARAS', 15, 17), ('GASTLY', 16, 18), ('SKORUPI', 16, 18), ('GOOMY', 16, 18), ('GOOMY', 16, 18)])
set_encounters('MAP_DUSKMURK_MARSH', 'sDuskmurkMarsh', land_mons={'encounter_rate': 25, 'mons': LAND})
WATER = mons([('TENTACOOL', 15, 25), ('WINGULL', 15, 25), ('FINNEON', 15, 25), ('PELIPPER', 20, 30), ('MANTYKE', 20, 30)])
FISH = mons([('MAGIKARP', 5, 10), ('FINNEON', 5, 10), ('REMORAID', 10, 20), ('LUVDISC', 10, 20), ('FINNEON', 10, 20),
             ('WISHIWASHI_SOLO', 20, 30), ('REMORAID', 20, 30), ('LUVDISC', 20, 30), ('CLAUNCHER', 25, 35), ('BRUXISH', 25, 35)])
set_encounters('MAP_DUSKMURK_TOWN', 'sDuskmurkTown', water_mons={'encounter_rate': 2, 'mons': WATER},
               fishing_mons={'encounter_rate': 20, 'mons': FISH})

# names and the heal spot
rs = open('src/data/region_map/region_map_sections.json').read()
rs = rs.replace('"id": "MAPSEC_VIRIDIAN_CITY",\n      "name": "VIRIDIAN CITY",', '"id": "MAPSEC_VIRIDIAN_CITY",\n      "name": "DUSKMURK",')
rs = rs.replace('"id": "MAPSEC_ROUTE_3",\n      "name": "ROUTE 3",', '"id": "MAPSEC_ROUTE_3",\n      "name": "DUSKMURK MARSH",')
open('src/data/region_map/region_map_sections.json', 'w').write(rs)
hl = open('src/data/heal_locations.json').read()
hl = hl.replace('''      "id": "HEAL_LOCATION_VIRIDIAN_CITY",
      "map": "MAP_VIRIDIAN_CITY",
      "x": 26,
      "y": 27,
      "respawn_map": "MAP_VIRIDIAN_CITY_POKEMON_CENTER_1F",
      "respawn_npc": "LOCALID_VIRIDIAN_NURSE"''', '''      "id": "HEAL_LOCATION_VIRIDIAN_CITY",
      "map": "MAP_DUSKMURK_TOWN",
      "x": 13,
      "y": 23,
      "respawn_map": "MAP_DUSKMURK_TOWN_POKEMON_CENTER_1F",
      "respawn_npc": "LOCALID_DUSKMURK_NURSE"''')
open('src/data/heal_locations.json', 'w').write(hl)
print('ok')
