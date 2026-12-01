#!/usr/bin/env python3
"""Shining Helix: writes the Tidemark Town maps (town + interiors) and hooks them into the game data.
Safe to run more than once. Run from the repo root after build_tidemark.py."""
import json, os

def obj(gfx, x, y, script, move='MOVEMENT_TYPE_FACE_DOWN', local_id=None, rx=0, ry=0, flag='0'):
    o = {'type': 'object', 'graphics_id': gfx, 'x': x, 'y': y, 'elevation': 3, 'movement_type': move,
         'movement_range_x': rx, 'movement_range_y': ry, 'trainer_type': 'TRAINER_TYPE_NONE',
         'trainer_sight_or_berry_tree_id': '0', 'script': script, 'flag': flag}
    if local_id:
        o = {'local_id': local_id, **o}
    return o

def warp(x, y, dest, wid, elev=0):
    return {'x': x, 'y': y, 'elevation': elev, 'dest_map': dest, 'dest_warp_id': str(wid)}

def sign(x, y, script):
    return {'type': 'sign', 'x': x, 'y': y, 'elevation': 0, 'player_facing_dir': 'BG_EVENT_PLAYER_FACING_ANY', 'script': script}

def header(mid, name, layout, music, mtype, show=False, scene='MAP_BATTLE_SCENE_NORMAL', weather='WEATHER_NONE'):
    return {'id': mid, 'name': name, 'layout': layout, 'music': music, 'region': 'REGION_KANTO',
            'region_map_section': 'MAPSEC_PALLET_TOWN', 'requires_flash': False, 'weather': weather, 'map_type': mtype,
            'allow_cycling': mtype != 'MAP_TYPE_INDOOR', 'allow_escaping': False, 'allow_running': mtype != 'MAP_TYPE_INDOOR',
            'show_map_name': show, 'floor_number': 0, 'battle_scene': scene}

MAPS = {}

# ---------------------------------------------------------------- the town
m = header('MAP_TIDEMARK_TOWN', 'TidemarkTown', 'LAYOUT_TIDEMARK_TOWN', 'MUS_RG_SEVII_123', 'MAP_TYPE_TOWN', True, weather='WEATHER_SUNNY')
m['connections'] = [{'map': 'MAP_TIDEMARK_ROUTE1', 'offset': 0, 'direction': 'up'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_OLD_MAN_1', 26, 25, 'TidemarkTown_EventScript_LighthouseKeeper', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 8, 27, 'TidemarkTown_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 11, 29, 'TidemarkTown_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_SPECIES(PYUKUMUKU)', 29, 34, 'TidemarkTown_EventScript_Pyukumuku', 'MOVEMENT_TYPE_LOOK_AROUND'),
    obj('OBJ_EVENT_GFX_LITTLE_GIRL_FRLG', 10, 21, 'TidemarkTown_EventScript_LittleGirl', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=1),
    obj('OBJ_EVENT_GFX_FISHER', 22, 26, 'TidemarkTown_EventScript_Fisher', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 9, 12, 'TidemarkTown_EventScript_Woman', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=1),
    obj('OBJ_EVENT_GFX_SAILOR_FRLG', 16, 28, 'TidemarkTown_EventScript_Sailor', 'MOVEMENT_TYPE_FACE_DOWN'),
]
m['warp_events'] = [
    warp(6, 9, 'MAP_PALLET_TOWN_PLAYERS_HOUSE_1F', 1),
    warp(19, 9, 'MAP_PALLET_TOWN_PROFESSOR_OAKS_LAB', 0),
    warp(25, 9, 'MAP_TIDEMARK_TOWN_HOUSE', 0),
    warp(7, 18, 'MAP_TIDEMARK_TOWN_POKEMON_CENTER_1F', 0),
    warp(18, 18, 'MAP_TIDEMARK_TOWN_MART', 0),
    warp(24, 18, 'MAP_TIDEMARK_TOWN_GYM', 0),
    warp(18, 31, 'MAP_TIDEMARK_TOWN_HARBOR', 0),
]
m['coord_events'] = [{'type': 'trigger', 'x': x, 'y': 3, 'elevation': 3, 'var': 'VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB',
                      'var_value': '1', 'script': 'TidemarkTown_EventScript_NeedStarter'} for x in (13, 14)]
m['bg_events'] = [sign(11, 10, 'TidemarkTown_EventScript_TownSign'), sign(21, 10, 'TidemarkTown_EventScript_LabSign'),
                  sign(19, 22, 'TidemarkTown_EventScript_BeachSign')]
MAPS['TidemarkTown'] = (m, '''TidemarkTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_OnTransition
	.byte 0

TidemarkTown_OnTransition:
	setworldmapflag FLAG_WORLD_MAP_PALLET_TOWN
	call_if_eq VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 0, TidemarkTown_EventScript_ReadyStarterScene
	end

@ First time outside: the lab is ready to give you your first Pokemon (the old Pallet Town lead-in is skipped).
TidemarkTown_EventScript_ReadyStarterScene:
	setvar VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 1
	clearflag FLAG_HIDE_OAK_IN_HIS_LAB
	setvar VAR_MAP_SCENE_PALLET_TOWN_OAK, 1
	setflag FLAG_HIDE_OAK_IN_PALLET_TOWN
	return

@ No Pokemon yet: you can't leave town.
TidemarkTown_EventScript_NeedStarter::
	lockall
	msgbox TidemarkTown_Text_NeedStarter, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

TidemarkTown_EventScript_TownSign::
	msgbox TidemarkTown_Text_TownSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_LabSign::
	msgbox TidemarkTown_Text_LabSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_BeachSign::
	msgbox TidemarkTown_Text_BeachSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_LighthouseKeeper::
	msgbox TidemarkTown_Text_LighthouseKeeper, MSGBOX_NPC
	end

TidemarkTown_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkTown_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkTown_EventScript_LittleGirl::
	msgbox TidemarkTown_Text_LittleGirl, MSGBOX_NPC
	end

TidemarkTown_EventScript_Fisher::
	msgbox TidemarkTown_Text_Fisher, MSGBOX_NPC
	end

TidemarkTown_EventScript_Woman::
	msgbox TidemarkTown_Text_Woman, MSGBOX_NPC
	end

TidemarkTown_EventScript_Sailor::
	msgbox TidemarkTown_Text_Sailor, MSGBOX_NPC
	end

TidemarkTown_Text_NeedStarter:
	.string "Wild POKéMON live in the tall grass\\n"
	.string "up ahead. It's not safe without one!\\p"
	.string "PROFESSOR ALMOND's lab is the big\\n"
	.string "building in town. Go see him first!$"

TidemarkTown_Text_TownSign:
	.string "TIDEMARK TOWN\\n"
	.string "Where the tide writes its name.$"

TidemarkTown_Text_LabSign:
	.string "PROFESSOR ALMOND'S\\n"
	.string "POKéMON LAB$"

TidemarkTown_Text_BeachSign:
	.string "TIDEMARK BEACH\\n"
	.string "Please take your trash home!$"

TidemarkTown_Text_LighthouseKeeper:
	.string "Long ago, a guardian rose from the\\n"
	.string "sea and saved these islands.\\p"
	.string "We still pray to it when the\\n"
	.string "storms roll in.$"

TidemarkTown_Text_Pyukumuku:
	.string "A PYUKUMUKU washed up on the sand.\\n"
	.string "It looks like it wants to go home.$"

TidemarkTown_Text_LittleGirl:
	.string "BROOKS is the strongest! He saves\\n"
	.string "everybody at the beach!$"

TidemarkTown_Text_Fisher:
	.string "The tide brought in a bunch of\\n"
	.string "PYUKUMUKU again. Poor things.$"

TidemarkTown_Text_Woman:
	.string "PROFESSOR ALMOND's lab is the big\\n"
	.string "building up north. He studies\\l"
	.string "POKéMON from all over MAREA.$"

TidemarkTown_Text_Sailor:
	.string "Ferries to the other islands\\n"
	.string "leave from this harbor.$"
''')

# ---------------------------------------------------------------- Pokemon Center
m = header('MAP_TIDEMARK_TOWN_POKEMON_CENTER_1F', 'TidemarkTown_PokemonCenter_1F', 'LAYOUT_POKEMON_CENTER_1F_FRLG', 'MUS_RG_POKE_CENTER', 'MAP_TYPE_INDOOR')
m['object_events'] = [obj('OBJ_EVENT_GFX_NURSE_FRLG', 7, 2, 'TidemarkTown_PokemonCenter_1F_EventScript_Nurse', local_id='LOCALID_TIDEMARK_NURSE'),
                      obj('OBJ_EVENT_GFX_SAILOR_FRLG', 11, 5, 'TidemarkTown_PokemonCenter_1F_EventScript_Sailor', 'MOVEMENT_TYPE_FACE_LEFT')]
m['warp_events'] = [warp(7, 8, 'MAP_TIDEMARK_TOWN', 3, 3)]
m['coord_events'] = []
m['bg_events'] = []
MAPS['TidemarkTown_PokemonCenter_1F'] = (m, '''TidemarkTown_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

TidemarkTown_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_PALLET_TOWN
	end

TidemarkTown_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

TidemarkTown_PokemonCenter_1F_EventScript_Sailor::
	msgbox TidemarkTown_PokemonCenter_1F_Text_Sailor, MSGBOX_NPC
	end

TidemarkTown_PokemonCenter_1F_Text_Sailor:
	.string "Each island out there is wildly\\n"
	.string "different. Snow, desert, swamp…\\p"
	.string "And they say the biggest land of\\n"
	.string "all is in the middle of the sea.$"
''')

# ---------------------------------------------------------------- Mart
m = header('MAP_TIDEMARK_TOWN_MART', 'TidemarkTown_Mart', 'LAYOUT_MART_FRLG', 'MUS_RG_POKE_CENTER', 'MAP_TYPE_INDOOR')
m['object_events'] = [obj('OBJ_EVENT_GFX_CLERK', 2, 3, 'TidemarkTown_Mart_EventScript_Clerk', 'MOVEMENT_TYPE_FACE_RIGHT')]
m['warp_events'] = [warp(4, 7, 'MAP_TIDEMARK_TOWN', 4, 3)]
m['coord_events'] = []
m['bg_events'] = []
MAPS['TidemarkTown_Mart'] = (m, '''TidemarkTown_Mart_MapScripts::
	.byte 0

TidemarkTown_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart TidemarkTown_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
TidemarkTown_Mart_Items::
	.2byte ITEM_POKE_BALL
	.2byte ITEM_POTION
	.2byte ITEM_ANTIDOTE
	.2byte ITEM_PARALYZE_HEAL
	.2byte ITEM_REPEL
	.2byte ITEM_NONE
	release
	end
''')

# ---------------------------------------------------------------- Gym (Brooks is out on the beach)
_lj = json.load(open('data/layouts/layouts.json'))
if not any(l.get('id') == 'LAYOUT_TIDEMARK_TOWN_GYM' for l in _lj['layouts']):
    _lj['layouts'].append({'id': 'LAYOUT_TIDEMARK_TOWN_GYM', 'name': 'TidemarkTown_Gym_Layout', 'width': 19, 'height': 23,
                           'border_width': 2, 'border_height': 2, 'primary_tileset': 'gTileset_BuildingFrlg',
                           'secondary_tileset': 'gTileset_CeruleanGym', 'border_filepath': 'data/layouts/TidemarkTown_Gym/border.bin',
                           'blockdata_filepath': 'data/layouts/TidemarkTown_Gym/map.bin', 'layout_version': 'frlg'})
    json.dump(_lj, open('data/layouts/layouts.json', 'w'), indent=2)
    open('data/layouts/layouts.json', 'a').write('\n')
def _gym_trainer(gfx, x, y, script, move, sight=3):
    return dict(obj(gfx, x, y, script, move), trainer_type='TRAINER_TYPE_NORMAL', trainer_sight_or_berry_tree_id=str(sight))
m = header('MAP_TIDEMARK_TOWN_GYM', 'TidemarkTown_Gym', 'LAYOUT_TIDEMARK_TOWN_GYM', 'MUS_RG_GYM', 'MAP_TYPE_INDOOR', scene='MAP_BATTLE_SCENE_GYM')
m['object_events'] = [obj('OBJ_EVENT_GFX_GYM_GUY', 8, 19, 'TidemarkTown_Gym_EventScript_GymGuy'),
                      obj('OBJ_EVENT_GFX_LEADER_BROOKS', 9, 6, 'TidemarkTown_Gym_EventScript_Brooks', flag='FLAG_HIDE_GYM_BROOKS'),
                      dict(_gym_trainer('OBJ_EVENT_GFX_SWIMMER_M_WATER', 7, 14, 'TidemarkTown_Gym_EventScript_Luis', 'MOVEMENT_TYPE_FACE_UP', 2), elevation=0),
                      _gym_trainer('OBJ_EVENT_GFX_PICNICKER_FRLG', 10, 10, 'TidemarkTown_Gym_EventScript_Diana', 'MOVEMENT_TYPE_FACE_RIGHT', 3)]
m['warp_events'] = [warp(8, 21, 'MAP_TIDEMARK_TOWN', 5, 3), warp(9, 21, 'MAP_TIDEMARK_TOWN', 5, 3), warp(10, 21, 'MAP_TIDEMARK_TOWN', 5, 3)]
m['coord_events'] = []
m['bg_events'] = [sign(7, 20, 'TidemarkTown_Gym_EventScript_Statue'), sign(11, 20, 'TidemarkTown_Gym_EventScript_Statue')]
MAPS['TidemarkTown_Gym'] = (m, '''TidemarkTown_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_Gym_OnTransition
	.byte 0

@ Brooks is out on the beach until you find him at the north cove on Route 1.
TidemarkTown_Gym_OnTransition:
	setflag FLAG_HIDE_GYM_BROOKS
	goto_if_unset FLAG_TALKED_BROOKS_COVE, TidemarkTown_Gym_EventScript_End
	clearflag FLAG_HIDE_GYM_BROOKS
TidemarkTown_Gym_EventScript_End:
	end

TidemarkTown_Gym_EventScript_Luis::
	trainerbattle_single TRAINER_SWIMMER_MALE_LUIS, TidemarkTown_Gym_Text_LuisIntro, TidemarkTown_Gym_Text_LuisDefeat
	msgbox TidemarkTown_Gym_Text_LuisPost, MSGBOX_AUTOCLOSE
	end

TidemarkTown_Gym_EventScript_Diana::
	trainerbattle_single TRAINER_PICNICKER_DIANA, TidemarkTown_Gym_Text_DianaIntro, TidemarkTown_Gym_Text_DianaDefeat
	msgbox TidemarkTown_Gym_Text_DianaPost, MSGBOX_AUTOCLOSE
	end

TidemarkTown_Gym_Text_LuisIntro:
	.string "Splash! The tide brought you\\n"
	.string "right to me!$"

TidemarkTown_Gym_Text_LuisDefeat:
	.string "Washed out…$"

TidemarkTown_Gym_Text_LuisPost:
	.string "BROOKS trains out in the waves\\n"
	.string "every morning. He's tough!$"

TidemarkTown_Gym_Text_DianaIntro:
	.string "This dock is my lookout spot.\\n"
	.string "Nobody gets by without a battle!$"

TidemarkTown_Gym_Text_DianaDefeat:
	.string "You made a big splash!$"

TidemarkTown_Gym_Text_DianaPost:
	.string "ELECTRIC and GRASS moves are\\n"
	.string "great against BROOKS's team.$"

TidemarkTown_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE01_GET, TidemarkTown_Gym_EventScript_GymGuyWon
	goto_if_set FLAG_TALKED_BROOKS_COVE, TidemarkTown_Gym_EventScript_GymGuyBack
	msgbox TidemarkTown_Gym_Text_GymGuy, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_GymGuyBack::
	msgbox TidemarkTown_Gym_Text_GymGuyBack, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_GymGuyWon::
	msgbox TidemarkTown_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_Brooks::
	trainerbattle_single TRAINER_LEADER_BROOKS, TidemarkTown_Gym_Text_BrooksIntro, TidemarkTown_Gym_Text_BrooksDefeat, TidemarkTown_Gym_EventScript_DefeatedBrooks, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_BROOKS, TidemarkTown_Gym_EventScript_GiveTM
	msgbox TidemarkTown_Gym_Text_BrooksPostBattle
	release
	end

TidemarkTown_Gym_EventScript_DefeatedBrooks::
	setflag FLAG_BADGE01_GET
	message TidemarkTown_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto TidemarkTown_Gym_EventScript_GiveTM
	end

TidemarkTown_Gym_EventScript_GiveTM::
	msgbox TidemarkTown_Gym_Text_TakeThis
	checkitemspace ITEM_TM_WATER_PULSE
	goto_if_eq VAR_RESULT, FALSE, TidemarkTown_Gym_EventScript_NoRoom
	giveitem ITEM_TM_WATER_PULSE
	setflag FLAG_GOT_TM_FROM_BROOKS
	msgbox TidemarkTown_Gym_Text_ExplainTM
	release
	end

TidemarkTown_Gym_EventScript_NoRoom::
	msgbox TidemarkTown_Gym_Text_NoRoom
	release
	end

TidemarkTown_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE01_GET, TidemarkTown_Gym_EventScript_StatueWon
	msgbox TidemarkTown_Gym_Text_Statue, MSGBOX_SIGN
	end

TidemarkTown_Gym_EventScript_StatueWon::
	msgbox TidemarkTown_Gym_Text_StatueWon, MSGBOX_SIGN
	end

TidemarkTown_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\\p"
	.string "Sorry, BROOKS isn't here right now.\\n"
	.string "He ran out to help PYUKUMUKU that\\l"
	.string "washed up on the beaches.\\p"
	.string "Try the cove at the north end of\\n"
	.string "ROUTE 1. He'll battle you after!$"

TidemarkTown_Gym_Text_GymGuyBack:
	.string "BROOKS is back! His WATER POKéMON\\n"
	.string "love the rain he brings with him.\\p"
	.string "ELECTRIC and GRASS moves will help.\\n"
	.string "Watch out, his LANTURN can't be\\l"
	.string "hurt by ELECTRIC moves!$"

TidemarkTown_Gym_Text_GymGuyWon:
	.string "You beat BROOKS! That was awesome!$"

TidemarkTown_Gym_Text_BrooksIntro:
	.string "BROOKS: Hey, little buddy! Thanks for\\n"
	.string "helping me with those PYUKUMUKU.\\p"
	.string "But don't think I'll go easy on you.\\n"
	.string "The tide's coming in, and it's\\l"
	.string "bringing the rain with it!$"

TidemarkTown_Gym_Text_BrooksDefeat:
	.string "Whoa! You really grew up, huh?\\p"
	.string "Here. You earned the TIDE BADGE.$"

TidemarkTown_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the TIDE BADGE\\n"
	.string "from BROOKS!$"

TidemarkTown_Gym_Text_TakeThis:
	.string "BROOKS: And take this too.\\n"
	.string "A gift from your big bro!$"

TidemarkTown_Gym_Text_ExplainTM:
	.string "That's WATER PULSE. It hits hard,\\n"
	.string "and it can confuse the target.\\p"
	.string "Go see the world out there, kid.\\n"
	.string "The ferry's waiting for you!$"

TidemarkTown_Gym_Text_NoRoom:
	.string "Your bag's full! Come back later.$"

TidemarkTown_Gym_Text_BrooksPostBattle:
	.string "BROOKS: The other islands are tough.\\n"
	.string "Make me proud out there!$"

TidemarkTown_Gym_Text_Statue:
	.string "TIDEMARK POKéMON GYM\\n"
	.string "LEADER: BROOKS$"

TidemarkTown_Gym_Text_StatueWon:
	.string "TIDEMARK POKéMON GYM\\n"
	.string "LEADER: BROOKS\\p"
	.string "WINNING TRAINERS: {PLAYER}$"
''')

# ---------------------------------------------------------------- red house
m = header('MAP_TIDEMARK_TOWN_HOUSE', 'TidemarkTown_House', 'LAYOUT_THREE_ISLAND_HOUSE1', 'MUS_RG_SEVII_123', 'MAP_TYPE_INDOOR')
m['object_events'] = [obj('OBJ_EVENT_GFX_WOMAN_2_FRLG', 4, 4, 'TidemarkTown_House_EventScript_Woman')]
m['warp_events'] = [warp(4, 7, 'MAP_TIDEMARK_TOWN', 2, 3)]
m['coord_events'] = []
m['bg_events'] = []
MAPS['TidemarkTown_House'] = (m, '''TidemarkTown_House_MapScripts::
	.byte 0

TidemarkTown_House_EventScript_Woman::
	msgbox TidemarkTown_House_Text_Woman, MSGBOX_NPC
	end

TidemarkTown_House_Text_Woman:
	.string "BROOKS grew up just down the road.\\n"
	.string "He was always pulling kids out of\\l"
	.string "the water, even when he was little.\\p"
	.string "Now he's our GYM LEADER!$"
''')

# ---------------------------------------------------------------- harbor
m = header('MAP_TIDEMARK_TOWN_HARBOR', 'TidemarkTown_Harbor', 'LAYOUT_ISLAND_HARBOR_FRLG', 'MUS_RG_SEVII_123', 'MAP_TYPE_INDOOR')
m['object_events'] = [obj('OBJ_EVENT_GFX_SEAGALLOP', 8, 9, '0x0'),
                      obj('OBJ_EVENT_GFX_SAILOR_FRLG', 8, 6, 'TidemarkTown_Harbor_EventScript_Sailor')]
m['warp_events'] = [warp(8, 2, 'MAP_TIDEMARK_TOWN', 6, 3)]
m['coord_events'] = []
m['bg_events'] = []
MAPS['TidemarkTown_Harbor'] = (m, '''TidemarkTown_Harbor_MapScripts::
	.byte 0

@ Once you have Brooks's badge, the sailor takes you to Gloamreach (island 2).
TidemarkTown_Harbor_EventScript_Sailor::
	lock
	faceplayer
	goto_if_set FLAG_BADGE01_GET, TidemarkTown_Harbor_EventScript_Ferry
	msgbox TidemarkTown_Harbor_Text_Sailor
	release
	end

TidemarkTown_Harbor_EventScript_Ferry::
	msgbox TidemarkTown_Harbor_Text_SailToGloamreach, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TidemarkTown_Harbor_EventScript_Stay
	msgbox TidemarkTown_Harbor_Text_AllAboard
	closemessage
	warp MAP_DUSKMURK_TOWN_HARBOR, 8, 5
	waitstate
	release
	end

TidemarkTown_Harbor_EventScript_Stay::
	msgbox TidemarkTown_Harbor_Text_Stay
	release
	end

TidemarkTown_Harbor_Text_Sailor:
	.string "This ferry runs to the other\\n"
	.string "islands of MAREA.\\p"
	.string "The islands out there are rough,\\n"
	.string "though. Come back once you've\\l"
	.string "earned BROOKS's badge!$"

TidemarkTown_Harbor_Text_SailToGloamreach:
	.string "That's BROOKS's badge! Want to sail\\n"
	.string "to GLOAMREACH?$"

TidemarkTown_Harbor_Text_AllAboard:
	.string "All aboard! Next stop, GLOAMREACH!$"

TidemarkTown_Harbor_Text_Stay:
	.string "Come back when you're ready.$"
''')

# ---------------------------------------------------------------- write maps
for name, (data, script) in MAPS.items():
    d = 'data/maps/' + name
    os.makedirs(d, exist_ok=True)
    data = {k: data[k] for k in ['id', 'name', 'layout', 'music', 'region', 'region_map_section', 'requires_flash', 'weather',
                                  'map_type', 'allow_cycling', 'allow_escaping', 'allow_running', 'show_map_name',
                                  'floor_number', 'battle_scene'] + [k for k in ('connections',) if k in data]
            } | {k: data[k] for k in ('object_events', 'warp_events', 'coord_events', 'bg_events')}
    json.dump(data, open(d + '/map.json', 'w'), indent=2)
    open(d + '/map.json', 'a').write('\n')
    open(d + '/scripts.inc', 'w').write(script)

# ---------------------------------------------------------------- hook into the game data
g = json.load(open('data/maps/map_groups.json'))
if 'TidemarkTown' not in g['gMapGroup_TownsAndRoutes_Frlg']:
    g['gMapGroup_TownsAndRoutes_Frlg'].append('TidemarkTown')
if 'gMapGroup_IndoorTidemark' not in g:
    g['group_order'].append('gMapGroup_IndoorTidemark')
g.setdefault('gMapGroup_IndoorTidemark', [])
for n in MAPS:
    if n != 'TidemarkTown' and n not in g['gMapGroup_IndoorTidemark']:
        g['gMapGroup_IndoorTidemark'].append(n)
json.dump(g, open('data/maps/map_groups.json', 'w'), indent=2)
open('data/maps/map_groups.json', 'a').write('\n')

lj = json.load(open('data/layouts/layouts.json'))
if not any(l.get('id') == 'LAYOUT_TIDEMARK_TOWN' for l in lj['layouts']):
    lj['layouts'].append({'id': 'LAYOUT_TIDEMARK_TOWN', 'name': 'TidemarkTown_Layout', 'width': 34, 'height': 38,
                          'border_width': 2, 'border_height': 2, 'primary_tileset': 'gTileset_General_Frlg',
                          'secondary_tileset': 'gTileset_SeviiIslands123',
                          'border_filepath': 'data/layouts/TidemarkTown/border.bin',
                          'blockdata_filepath': 'data/layouts/TidemarkTown/map.bin', 'layout_version': 'frlg'})
    json.dump(lj, open('data/layouts/layouts.json', 'w'), indent=2)
    open('data/layouts/layouts.json', 'a').write('\n')

es = open('data/event_scripts.s').read()
inc = ''.join('\t.include "data/maps/%s/scripts.inc"\n' % n for n in MAPS)
if 'TidemarkTown/scripts.inc' not in es:
    es = es.replace('\t.include "data/maps/HelixOpening_Lab/scripts.inc"\n', '\t.include "data/maps/HelixOpening_Lab/scripts.inc"\n' + inc)
    open('data/event_scripts.s', 'w').write(es)
print('ok')
