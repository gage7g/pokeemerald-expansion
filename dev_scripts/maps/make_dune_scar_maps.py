#!/usr/bin/env python3
"""Shining Helix: Dune Scar (island 4) map data: the town and its buildings, gym 4 (Apollo),
Dune Scar Desert and the Aegis Ruins (Vector's base). Safe to re-run; run after the builders."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from shmap import (obj, trainer, warp, sign, header, save_map, add_layout, add_to_group, add_script_include, add_flag,
                   mons, set_encounters, rename_mapsec, set_party, set_heal, town_interiors, house)

SEC_TOWN, SEC_ROUTE, SEC_RUINS = 'MAPSEC_CERULEAN_CITY', 'MAPSEC_ROUTE_6', 'MAPSEC_POKEMON_TOWER'
rename_mapsec(SEC_TOWN, 'DUNE SCAR')
rename_mapsec(SEC_ROUTE, 'DUNE SCAR DESERT')
rename_mapsec(SEC_RUINS, 'AEGIS RUINS')
HEAL = 'HEAL_LOCATION_CERULEAN_CITY'
set_heal(HEAL, 'MAP_DUNE_SCAR', 16, 16, 'MAP_DUNE_SCAR_POKEMON_CENTER_1F')

# ---------------------------------------------------------------- Dune Scar town
m = header('MAP_DUNE_SCAR', 'DuneScar', 'LAYOUT_DUNE_SCAR', 'MUS_RG_SEVII_67', 'MAP_TYPE_TOWN', True,
           weather='WEATHER_SUNNY', mapsec=SEC_TOWN)
m['connections'] = [{'map': 'MAP_DUNE_SCAR_DESERT', 'offset': 0, 'direction': 'right'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_OLD_WOMAN', 25, 10, 'DuneScar_EventScript_OldWoman', 'MOVEMENT_TYPE_FACE_UP'),
    obj('OBJ_EVENT_GFX_YOUNGSTER', 12, 17, 'DuneScar_EventScript_Kid', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=0),
    obj('OBJ_EVENT_GFX_SAILOR_FRLG', 23, 27, 'DuneScar_EventScript_Sailor', 'MOVEMENT_TYPE_FACE_LEFT'),
    obj('OBJ_EVENT_GFX_HIKER', 37, 15, 'DuneScar_EventScript_Hiker', 'MOVEMENT_TYPE_FACE_LEFT'),
]
m['warp_events'] = [warp(16, 15, 'MAP_DUNE_SCAR_POKEMON_CENTER_1F', 0), warp(28, 15, 'MAP_DUNE_SCAR_MART', 0),
                    warp(20, 29, 'MAP_DUNE_SCAR_HARBOR', 0), warp(9, 8, 'MAP_DUNE_SCAR_GYM', 0),
                    warp(7, 21, 'MAP_DUNE_SCAR_HOUSE1', 0), warp(31, 22, 'MAP_DUNE_SCAR_HOUSE2', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(11, 9, 'DuneScar_EventScript_GymSign'), sign(22, 15, 'DuneScar_EventScript_TownSign')]
save_map('DuneScar', m, '''DuneScar_MapScripts::
	.byte 0

DuneScar_EventScript_TownSign::
	msgbox DuneScar_Text_TownSign, MSGBOX_SIGN
	end

DuneScar_EventScript_GymSign::
	msgbox DuneScar_Text_GymSign, MSGBOX_SIGN
	end

DuneScar_EventScript_OldWoman::
	msgbox DuneScar_Text_OldWoman, MSGBOX_NPC
	end

DuneScar_EventScript_Kid::
	msgbox DuneScar_Text_Kid, MSGBOX_NPC
	end

DuneScar_EventScript_Sailor::
	msgbox DuneScar_Text_Sailor, MSGBOX_NPC
	end

DuneScar_EventScript_Hiker::
	msgbox DuneScar_Text_Hiker, MSGBOX_NPC
	end

DuneScar_Text_TownSign:
	.string "DUNE SCAR\\n"
	.string "The oasis at the edge of the sands.$"

DuneScar_Text_GymSign:
	.string "DUNE SCAR POKéMON GYM\\n"
	.string "LEADER: APOLLO\\l"
	.string "The scientist of scorching sand!$"

DuneScar_Text_OldWoman:
	.string "This oasis has never dried up,\\n"
	.string "not once in a thousand years.\\p"
	.string "They say the old AEGIS RUINS\\n"
	.string "guard the water somehow.$"

DuneScar_Text_Kid:
	.string "Our GYM is inside the big rock!\\n"
	.string "It's so cool in there. And hot!$"

DuneScar_Text_Sailor:
	.string "The ferry's in the harbor. It's\\n"
	.string "the only shade on the beach!$"

DuneScar_Text_Hiker:
	.string "The desert's that way. Stay on\\n"
	.string "the path or you'll walk in circles.$"
''')
add_layout('LAYOUT_DUNE_SCAR', 'DuneScar_Layout', 42, 36, 'DuneScar', primary='gTileset_GeneralDesert', secondary='gTileset_SeviiIslands67')
add_to_group('DuneScar')
add_script_include('DuneScar', 'FrostbiteCavern')

names, hb = town_interiors('DuneScar', 'MAP_DUNE_SCAR', 'MAP_DUNE_SCAR', SEC_TOWN, HEAL, (0, 1, 2), 'DuneScar')
save_map('DuneScar_Harbor', hb, '''DuneScar_Harbor_MapScripts::
	.byte 0

DuneScar_Harbor_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 4
	goto SH_EventScript_Ferry
''')
names.append(house('DuneScar', 'House1', 'MAP_DUNE_SCAR_HOUSE1', 'MAP_DUNE_SCAR', 4, SEC_TOWN, 'LAYOUT_HOUSE3_FRLG',
                   [obj('OBJ_EVENT_GFX_OLD_MAN_1', 4, 4, 'DuneScar_House1_EventScript_Man')],
                   '''DuneScar_House1_MapScripts::
	.byte 0

DuneScar_House1_EventScript_Man::
	msgbox DuneScar_House1_Text_Man, MSGBOX_NPC
	end

DuneScar_House1_Text_Man:
	.string "I dug in the ruins when I was\\n"
	.string "young. Found old shields carved\\l"
	.string "with a great bird. LUGIA, maybe?$"
'''))
names.append(house('DuneScar', 'House2', 'MAP_DUNE_SCAR_HOUSE2', 'MAP_DUNE_SCAR', 5, SEC_TOWN, 'LAYOUT_THREE_ISLAND_HOUSE1',
                   [obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 4, 4, 'DuneScar_House2_EventScript_Woman')],
                   '''DuneScar_House2_MapScripts::
	.byte 0

DuneScar_House2_EventScript_Woman::
	msgbox DuneScar_House2_Text_Woman, MSGBOX_NPC
	end

DuneScar_House2_Text_Woman:
	.string "APOLLO came here from the city\\n"
	.string "years ago. He never talks about\\l"
	.string "what he did before.$"
'''))

# gym 4: Apollo
add_layout('LAYOUT_DUNE_SCAR_GYM', 'DuneScar_Gym_Layout', 17, 22, 'DuneScar_Gym',
           primary='gTileset_BuildingFrlg', secondary='gTileset_CeladonGymDesert')
add_flag('FLAG_GOT_TM_FROM_APOLLO', 'FLAG_UNUSED_0x4BB')
g = header('MAP_DUNE_SCAR_GYM', 'DuneScar_Gym', 'LAYOUT_DUNE_SCAR_GYM', 'MUS_RG_GYM', 'MAP_TYPE_INDOOR',
           scene='MAP_BATTLE_SCENE_GYM', mapsec=SEC_TOWN)
g['object_events'] = [
    obj('OBJ_EVENT_GFX_HELIX_APOLLO', 8, 3, 'DuneScar_Gym_EventScript_Apollo'),
    obj('OBJ_EVENT_GFX_GYM_GUY', 6, 18, 'DuneScar_Gym_EventScript_GymGuy'),
    trainer('OBJ_EVENT_GFX_HIKER', 12, 13, 'DuneScar_Gym_EventScript_Wayne', 'MOVEMENT_TYPE_FACE_LEFT', 4),
    trainer('OBJ_EVENT_GFX_SCIENTIST', 3, 9, 'DuneScar_Gym_EventScript_Baily', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
    trainer('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 12, 5, 'DuneScar_Gym_EventScript_Quinn', 'MOVEMENT_TYPE_FACE_LEFT', 3),
]
g['warp_events'] = [warp(7, 20, 'MAP_DUNE_SCAR', 3), warp(8, 20, 'MAP_DUNE_SCAR', 3), warp(9, 20, 'MAP_DUNE_SCAR', 3)]
g['coord_events'] = []
g['bg_events'] = []
save_map('DuneScar_Gym', g, '''DuneScar_Gym_MapScripts::
	.byte 0

DuneScar_Gym_EventScript_Wayne::
	trainerbattle_single TRAINER_HIKER_WAYNE, DuneScar_Gym_Text_WayneIntro, DuneScar_Gym_Text_WayneDefeat
	msgbox DuneScar_Gym_Text_WaynePost, MSGBOX_AUTOCLOSE
	end

DuneScar_Gym_EventScript_Baily::
	trainerbattle_single TRAINER_ENGINEER_BAILY, DuneScar_Gym_Text_BailyIntro, DuneScar_Gym_Text_BailyDefeat
	msgbox DuneScar_Gym_Text_BailyPost, MSGBOX_AUTOCLOSE
	end

DuneScar_Gym_EventScript_Quinn::
	trainerbattle_single TRAINER_BURGLAR_QUINN, DuneScar_Gym_Text_QuinnIntro, DuneScar_Gym_Text_QuinnDefeat
	msgbox DuneScar_Gym_Text_QuinnPost, MSGBOX_AUTOCLOSE
	end

DuneScar_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE04_GET, DuneScar_Gym_EventScript_GymGuyWon
	msgbox DuneScar_Gym_Text_GymGuy, MSGBOX_NPC
	end

DuneScar_Gym_EventScript_GymGuyWon::
	msgbox DuneScar_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

DuneScar_Gym_EventScript_Apollo::
	trainerbattle_single TRAINER_LEADER_APOLLO, DuneScar_Gym_Text_ApolloIntro, DuneScar_Gym_Text_ApolloDefeat, DuneScar_Gym_EventScript_DefeatedApollo, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_APOLLO, DuneScar_Gym_EventScript_GiveTM
	msgbox DuneScar_Gym_Text_ApolloPost
	release
	end

DuneScar_Gym_EventScript_DefeatedApollo::
	setflag FLAG_BADGE04_GET
	message DuneScar_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_RG_OBTAIN_BADGE
	waitfanfare
	goto DuneScar_Gym_EventScript_GiveTM

DuneScar_Gym_EventScript_GiveTM::
	msgbox DuneScar_Gym_Text_TakeThis
	checkitemspace ITEM_TM_ROCK_TOMB
	goto_if_eq VAR_RESULT, FALSE, DuneScar_Gym_EventScript_NoRoom
	giveitem ITEM_TM_ROCK_TOMB
	setflag FLAG_GOT_TM_FROM_APOLLO
	msgbox DuneScar_Gym_Text_ExplainTM
	release
	end

DuneScar_Gym_EventScript_NoRoom::
	msgbox DuneScar_Gym_Text_NoRoom
	release
	end

DuneScar_Gym_Text_WayneIntro:
	.string "Sweat is just my body cheering!\\n"
	.string "Let's go!$"

DuneScar_Gym_Text_WayneDefeat:
	.string "I need water…$"

DuneScar_Gym_Text_WaynePost:
	.string "The rows of scrub go back and forth.\\n"
	.string "Take your time.$"

DuneScar_Gym_Text_BailyIntro:
	.string "I keep APOLLO's machines running.\\n"
	.string "And I keep intruders out!$"

DuneScar_Gym_Text_BailyDefeat:
	.string "System overheated!$"

DuneScar_Gym_Text_BailyPost:
	.string "APOLLO builds everything himself.\\n"
	.string "He's a genius.$"

DuneScar_Gym_Text_QuinnIntro:
	.string "Last stop before the LEADER.\\n"
	.string "I'll take your badge hopes!$"

DuneScar_Gym_Text_QuinnDefeat:
	.string "Caught red-handed…$"

DuneScar_Gym_Text_QuinnPost:
	.string "Fine, go on up.$"

DuneScar_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\\p"
	.string "APOLLO brings harsh sunlight.\\n"
	.string "FIRE moves hit even harder!\\p"
	.string "WATER and GROUND moves are\\n"
	.string "your best friends here.$"

DuneScar_Gym_Text_GymGuyWon:
	.string "You beat the heat!$"

DuneScar_Gym_Text_ApolloIntro:
	.string "APOLLO: A visitor? Few make it\\n"
	.string "through the heat.\\p"
	.string "I studied fire and earth for a\\n"
	.string "long time. Let me show you what\\l"
	.string "I learned!$"

DuneScar_Gym_Text_ApolloDefeat:
	.string "APOLLO: …Remarkable.\\p"
	.string "Take the SCORCH BADGE.$"

DuneScar_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the SCORCH BADGE\\n"
	.string "from APOLLO!$"

DuneScar_Gym_Text_TakeThis:
	.string "APOLLO: This TM is yours too.$"

DuneScar_Gym_Text_ExplainTM:
	.string "ROCK TOMB drops rocks on the foe\\n"
	.string "and lowers its SPEED.$"

DuneScar_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

DuneScar_Gym_Text_ApolloPost:
	.string "APOLLO: The ferry can take you to\\n"
	.string "the mainland now. LUMARA awaits.$"
''')
names.append('DuneScar_Gym')
set_party('TRAINER_HIKER_WAYNE', [('Rhyhorn', 34), ('Numel', 34)])
set_party('TRAINER_ENGINEER_BAILY', [('Magnemite', 34), ('Slugma', 35)])
set_party('TRAINER_BURGLAR_QUINN', [('Growlithe', 35), ('Sandslash', 35)])

prev = 'DuneScar'
for n in names:
    add_to_group(n, 'gMapGroup_IndoorTidemark')
    add_script_include(n, prev)
    prev = n

# ---------------------------------------------------------------- Dune Scar Desert
m = header('MAP_DUNE_SCAR_DESERT', 'DuneScarDesert', 'LAYOUT_DUNE_SCAR_DESERT', 'MUS_RG_ROUTE11', 'MAP_TYPE_ROUTE', True,
           weather='WEATHER_SANDSTORM', mapsec=SEC_ROUTE)
m['connections'] = [{'map': 'MAP_DUNE_SCAR', 'offset': 0, 'direction': 'left'}]
m['object_events'] = [
    trainer('OBJ_EVENT_GFX_HIKER', 14, 21, 'DuneScarDesert_EventScript_Alan', 'MOVEMENT_TYPE_FACE_DOWN', 4),
    trainer('OBJ_EVENT_GFX_BEAUTY_FRLG', 27, 26, 'DuneScarDesert_EventScript_Sheila', 'MOVEMENT_TYPE_FACE_LEFT', 4),
    trainer('OBJ_EVENT_GFX_COOLTRAINER_M', 34, 17, 'DuneScarDesert_EventScript_Tyron', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    obj('OBJ_EVENT_GFX_ROCKET_M', 42, 9, 'DuneScarDesert_EventScript_Guard', 'MOVEMENT_TYPE_FACE_DOWN', flag='FLAG_HIDE_AEGIS_GUARD'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 8, 12, 'DuneScarDesert_EventScript_ItemSoftSand', flag='FLAG_ITEM_DUNE_SCAR_DESERT_SOFT_SAND'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 44, 30, 'DuneScarDesert_EventScript_ItemFullHeal', flag='FLAG_ITEM_DUNE_SCAR_DESERT_FULL_HEAL'),
]
m['warp_events'] = [warp(41, 8, 'MAP_AEGIS_RUINS', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(4, 15, 'DuneScarDesert_EventScript_Sign')]
save_map('DuneScarDesert', m, '''DuneScarDesert_MapScripts::
	.byte 0

DuneScarDesert_EventScript_Sign::
	msgbox DuneScarDesert_Text_Sign, MSGBOX_SIGN
	end

DuneScarDesert_EventScript_Alan::
	trainerbattle_single TRAINER_HIKER_ALAN, DuneScarDesert_Text_AlanIntro, DuneScarDesert_Text_AlanDefeat
	msgbox DuneScarDesert_Text_AlanPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_EventScript_Sheila::
	trainerbattle_single TRAINER_BEAUTY_SHEILA, DuneScarDesert_Text_SheilaIntro, DuneScarDesert_Text_SheilaDefeat
	msgbox DuneScarDesert_Text_SheilaPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_EventScript_Tyron::
	trainerbattle_single TRAINER_PSYCHIC_TYRON, DuneScarDesert_Text_TyronIntro, DuneScarDesert_Text_TyronDefeat
	msgbox DuneScarDesert_Text_TyronPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_EventScript_Guard::
	lock
	faceplayer
	goto_if_set FLAG_BADGE04_GET, DuneScarDesert_EventScript_GuardMoves
	msgbox DuneScarDesert_Text_GuardNoBadge
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

DuneScarDesert_EventScript_GuardMoves::
	msgbox DuneScarDesert_Text_GuardMoves
	closemessage
	applymovement VAR_LAST_TALKED, DuneScarDesert_Movement_GuardAside
	waitmovement 0
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_AEGIS_GUARD
	release
	end

DuneScarDesert_Movement_GuardAside:
	walk_right
	walk_right
	step_end

DuneScarDesert_EventScript_ItemSoftSand::
	finditem ITEM_SOFT_SAND
	end

DuneScarDesert_EventScript_ItemFullHeal::
	finditem ITEM_FULL_HEAL
	end

DuneScarDesert_Text_Sign:
	.string "DUNE SCAR DESERT\\n"
	.string "AEGIS RUINS to the north-east.$"

DuneScarDesert_Text_AlanIntro:
	.string "The sand gets in everything!\\n"
	.string "Even my battles!$"

DuneScarDesert_Text_AlanDefeat:
	.string "Buried…$"

DuneScarDesert_Text_AlanPost:
	.string "A sandstorm blows here all day.\\n"
	.string "ROCK, GROUND and STEEL types\\l"
	.string "don't mind it one bit.$"

DuneScarDesert_Text_SheilaIntro:
	.string "I came for a tan, but a battle\\n"
	.string "is fine too!$"

DuneScarDesert_Text_SheilaDefeat:
	.string "Ouch, sunburn and a loss.$"

DuneScarDesert_Text_SheilaPost:
	.string "The rocks out here make good\\n"
	.string "shade. Rest when you need to.$"

DuneScarDesert_Text_TyronIntro:
	.string "I sense great power in the ruins.\\n"
	.string "And in you, maybe. Show me!$"

DuneScarDesert_Text_TyronDefeat:
	.string "My senses were right.$"

DuneScarDesert_Text_TyronPost:
	.string "Something in those ruins is\\n"
	.string "sleeping. HELIX wants to wake it.$"

DuneScarDesert_Text_GuardNoBadge:
	.string "These ruins are closed for HELIX\\n"
	.string "research. No kids allowed!$"

DuneScarDesert_Text_GuardMoves:
	.string "APOLLO's badge?! He was one of…\\p"
	.string "Never mind! Go in, VECTOR will\\n"
	.string "deal with you!$"
''')
add_layout('LAYOUT_DUNE_SCAR_DESERT', 'DuneScarDesert_Layout', 50, 36, 'DuneScarDesert', primary='gTileset_GeneralDesert')
add_to_group('DuneScarDesert')
add_script_include('DuneScarDesert', prev)
add_flag('FLAG_HIDE_AEGIS_GUARD', 'FLAG_UNUSED_0x4BC')
add_flag('FLAG_ITEM_DUNE_SCAR_DESERT_SOFT_SAND', 'FLAG_UNUSED_0x4BD')
add_flag('FLAG_ITEM_DUNE_SCAR_DESERT_FULL_HEAL', 'FLAG_UNUSED_0x4BE')
set_party('TRAINER_HIKER_ALAN', [('Hippopotas', 32), ('Larvitar', 32), ('Onix', 33)])
set_party('TRAINER_BEAUTY_SHEILA', [('Cacnea', 32), ('Maractus', 33)])
set_party('TRAINER_PSYCHIC_TYRON', [('Baltoy', 33), ('Sigilyph', 33)])
set_encounters('MAP_DUNE_SCAR_DESERT', 'sDuneScarDesert', land_mons={'encounter_rate': 21, 'mons': mons(
    [('SANDSHREW', 30, 32), ('TRAPINCH', 30, 32), ('CACNEA', 30, 32), ('HIPPOPOTAS', 30, 32), ('BALTOY', 31, 33), ('SANDILE', 31, 33),
     ('MARACTUS', 31, 33), ('SILICOBRA', 31, 33), ('SIGILYPH', 32, 34), ('VIBRAVA', 32, 34), ('GIBLE', 33, 35), ('LARVITAR', 33, 35)])},
    water_mons={'encounter_rate': 2, 'mons': mons([('BARBOACH', 25, 30), ('WOOPER', 25, 30), ('BARBOACH', 28, 33), ('WHISCASH', 30, 35), ('QUAGSIRE', 30, 35)])})

# ---------------------------------------------------------------- Aegis Ruins (Vector)
add_flag('FLAG_HIDE_AEGIS_VECTOR', 'FLAG_UNUSED_0x4BF')
add_flag('FLAG_ITEM_AEGIS_RUINS_RARE_CANDY', 'FLAG_UNUSED_0x4C0')
add_flag('FLAG_ITEM_AEGIS_RUINS_STAR_PIECE', 'FLAG_UNUSED_0x4C1')
m = header('MAP_AEGIS_RUINS', 'AegisRuins', 'LAYOUT_AEGIS_RUINS', 'MUS_RG_ROCKET_HIDEOUT', 'MAP_TYPE_UNDERGROUND', mapsec=SEC_RUINS)
m['object_events'] = [
    trainer('OBJ_EVENT_GFX_ROCKET_M', 5, 19, 'AegisRuins_EventScript_Grunt1', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
    trainer('OBJ_EVENT_GFX_ROCKET_F', 25, 19, 'AegisRuins_EventScript_Grunt2', 'MOVEMENT_TYPE_FACE_LEFT', 4),
    trainer('OBJ_EVENT_GFX_SCIENTIST', 15, 11, 'AegisRuins_EventScript_Grunt3', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    obj('OBJ_EVENT_GFX_SCIENTIST', 15, 3, 'AegisRuins_EventScript_Vector', flag='FLAG_HIDE_AEGIS_VECTOR'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 2, 19, 'AegisRuins_EventScript_ItemRareCandy', flag='FLAG_ITEM_AEGIS_RUINS_RARE_CANDY'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 28, 19, 'AegisRuins_EventScript_ItemStarPiece', flag='FLAG_ITEM_AEGIS_RUINS_STAR_PIECE'),
]
m['warp_events'] = [warp(15, 24, 'MAP_DUNE_SCAR_DESERT', 0)]
m['coord_events'] = []
m['bg_events'] = []
save_map('AegisRuins', m, '''AegisRuins_MapScripts::
	.byte 0

AegisRuins_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_7, AegisRuins_Text_Grunt1Intro, AegisRuins_Text_GruntDefeat
	msgbox AegisRuins_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_8, AegisRuins_Text_Grunt2Intro, AegisRuins_Text_GruntDefeat
	msgbox AegisRuins_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_9, AegisRuins_Text_Grunt3Intro, AegisRuins_Text_GruntDefeat
	msgbox AegisRuins_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_EventScript_Vector::
	lock
	faceplayer
	msgbox AegisRuins_Text_VectorIntro
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_1, AegisRuins_Text_VectorDefeat
	msgbox AegisRuins_Text_VectorAfter
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_AEGIS_VECTOR
	fadescreen FADE_FROM_BLACK
	release
	end

AegisRuins_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

AegisRuins_EventScript_ItemStarPiece::
	finditem ITEM_STAR_PIECE
	end

AegisRuins_Text_GruntDefeat:
	.string "The ruins are cursed, I swear!$"

AegisRuins_Text_Grunt1Intro:
	.string "You got past the guard?\\n"
	.string "You won't get past me!$"

AegisRuins_Text_Grunt1Post:
	.string "The walls have carvings of a big\\n"
	.string "bird guarding the islands.$"

AegisRuins_Text_Grunt2Intro:
	.string "These ruins are full of old\\n"
	.string "secrets. And they're ours now!$"

AegisRuins_Text_Grunt2Post:
	.string "VECTOR gives me the creeps.\\n"
	.string "That face is just a screen!$"

AegisRuins_Text_Grunt3Intro:
	.string "I'm scanning the shrine. Don't\\n"
	.string "mess up my readings!$"

AegisRuins_Text_Grunt3Post:
	.string "The readings say something in\\n"
	.string "here protected MAREA long ago.$"

AegisRuins_Text_VectorIntro:
	.string "VECTOR: …Unknown subject detected.\\p"
	.string "GENE and LOCUS logged your\\n"
	.string "interference. Probability you\\l"
	.string "leave here: low.\\p"
	.string "Starting removal.$"

AegisRuins_Text_VectorDefeat:
	.string "VECTOR: Error. Error. Recalculating…$"

AegisRuins_Text_VectorAfter:
	.string "VECTOR: The shrine data is already\\n"
	.string "uploaded to the tower in LUMARA.\\p"
	.string "CODON will finish what I started.$"
''')
add_layout('LAYOUT_AEGIS_RUINS', 'AegisRuins_Layout', 31, 26, 'AegisRuins', secondary='gTileset_RockTunnelDesert')
add_to_group('AegisRuins', 'gMapGroup_IndoorTidemark')
add_script_include('AegisRuins', 'DuneScarDesert')
set_party('TRAINER_TEAM_ROCKET_GRUNT_7', [('Sandile', 34), ('Koffing', 34)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_8', [('Golbat', 34), ('Krokorok', 35)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_9', [('Magneton', 35), ('Claydol', 35)], cls='Helix Grunt')
set_encounters('MAP_AEGIS_RUINS', 'sAegisRuins', land_mons={'encounter_rate': 7, 'mons': mons(
    [('BALTOY', 32, 34), ('SIGILYPH', 32, 34), ('YAMASK', 32, 34), ('BRONZOR', 32, 34), ('ZUBAT', 33, 35), ('GOLETT', 33, 35),
     ('BALTOY', 33, 35), ('NOSEPASS', 33, 35), ('CLAYDOL', 34, 36), ('BRONZONG', 34, 36), ('RUNERIGUS', 35, 37), ('GOLURK', 35, 37)])})
