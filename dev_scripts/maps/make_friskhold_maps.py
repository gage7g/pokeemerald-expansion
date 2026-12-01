#!/usr/bin/env python3
"""Shining Helix: Friskhold (island 3) map data: Glacia City and its buildings, gym 3 (Gideon),
Frostbite Route and Frostbite Cavern (Locus's base). Safe to re-run; run after the builders."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from shmap import (obj, trainer, warp, sign, header, save_map, add_layout, add_to_group, add_script_include, add_flag,
                   mons, set_encounters, rename_mapsec, set_party, set_heal, town_interiors, house)

SEC_CITY, SEC_ROUTE, SEC_CAVE = 'MAPSEC_PEWTER_CITY', 'MAPSEC_ROUTE_5', 'MAPSEC_ROCK_TUNNEL'
rename_mapsec(SEC_CITY, 'GLACIA CITY')
rename_mapsec(SEC_ROUTE, 'FROSTBITE ROUTE')
rename_mapsec(SEC_CAVE, 'FROSTBITE CAVERN')
HEAL = 'HEAL_LOCATION_PEWTER_CITY'
set_heal(HEAL, 'MAP_GLACIA_CITY', 10, 18, 'MAP_GLACIA_CITY_POKEMON_CENTER_1F')

# ---------------------------------------------------------------- Glacia City
m = header('MAP_GLACIA_CITY', 'GlaciaCity', 'LAYOUT_GLACIA_CITY', 'MUS_RG_SEVII_45', 'MAP_TYPE_CITY', True,
           weather='WEATHER_SNOW', mapsec=SEC_CITY)
m['connections'] = [{'map': 'MAP_FROSTBITE_ROUTE', 'offset': 0, 'direction': 'up'}]
m['object_events'] = [
    obj('OBJ_EVENT_GFX_OLD_MAN_1', 15, 19, 'GlaciaCity_EventScript_OldMan', 'MOVEMENT_TYPE_FACE_DOWN'),
    obj('OBJ_EVENT_GFX_LITTLE_GIRL', 24, 11, 'GlaciaCity_EventScript_Girl', 'MOVEMENT_TYPE_WANDER_AROUND', rx=2, ry=1),
    obj('OBJ_EVENT_GFX_SAILOR_FRLG', 22, 27, 'GlaciaCity_EventScript_Sailor', 'MOVEMENT_TYPE_FACE_LEFT'),
    obj('OBJ_EVENT_GFX_HIKER', 20, 3, 'GlaciaCity_EventScript_Hiker', 'MOVEMENT_TYPE_FACE_DOWN'),
]
m['warp_events'] = [warp(10, 17, 'MAP_GLACIA_CITY_POKEMON_CENTER_1F', 0), warp(29, 17, 'MAP_GLACIA_CITY_MART', 0),
                    warp(19, 31, 'MAP_GLACIA_CITY_HARBOR', 0), warp(17, 8, 'MAP_GLACIA_CITY_GYM', 0),
                    warp(6, 24, 'MAP_GLACIA_CITY_HOUSE1', 0), warp(31, 24, 'MAP_GLACIA_CITY_HOUSE2', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(21, 9, 'GlaciaCity_EventScript_GymSign'), sign(17, 12, 'GlaciaCity_EventScript_CitySign')]
save_map('GlaciaCity', m, '''GlaciaCity_MapScripts::
	.byte 0

GlaciaCity_EventScript_CitySign::
	msgbox GlaciaCity_Text_CitySign, MSGBOX_SIGN
	end

GlaciaCity_EventScript_GymSign::
	msgbox GlaciaCity_Text_GymSign, MSGBOX_SIGN
	end

GlaciaCity_EventScript_OldMan::
	msgbox GlaciaCity_Text_OldMan, MSGBOX_NPC
	end

GlaciaCity_EventScript_Girl::
	msgbox GlaciaCity_Text_Girl, MSGBOX_NPC
	end

GlaciaCity_EventScript_Sailor::
	msgbox GlaciaCity_Text_Sailor, MSGBOX_NPC
	end

GlaciaCity_EventScript_Hiker::
	msgbox GlaciaCity_Text_Hiker, MSGBOX_NPC
	end

GlaciaCity_Text_CitySign:
	.string "GLACIA CITY\\n"
	.string "Where the snow never melts.$"

GlaciaCity_Text_GymSign:
	.string "GLACIA CITY POKéMON GYM\\n"
	.string "LEADER: GIDEON\\l"
	.string "The frost that never breaks!$"

GlaciaCity_Text_OldMan:
	.string "The ponds here froze over a\\n"
	.string "hundred years ago and never thawed.\\p"
	.string "Folks say LUGIA's song keeps\\n"
	.string "the cold away from our homes.$"

GlaciaCity_Text_Girl:
	.string "GIDEON trains out on the frozen\\n"
	.string "ponds every single morning!$"

GlaciaCity_Text_Sailor:
	.string "Brr! The ferry's warm inside the\\n"
	.string "harbor building. Come on in!$"

GlaciaCity_Text_Hiker:
	.string "FROSTBITE ROUTE is up ahead.\\p"
	.string "I saw people in white coats\\n"
	.string "hauling crates into the cavern…$"
''')
add_layout('LAYOUT_GLACIA_CITY', 'GlaciaCity_Layout', 40, 38, 'GlaciaCity', primary='gTileset_GeneralSnow', secondary='gTileset_SeviiIslands45')
add_to_group('GlaciaCity')
add_script_include('GlaciaCity', 'HollowedCanyon_DigSite')

names, hb = town_interiors('GlaciaCity', 'MAP_GLACIA_CITY', 'MAP_GLACIA_CITY', SEC_CITY, HEAL, (0, 1, 2), 'GlaciaCity')
save_map('GlaciaCity_Harbor', hb, '''GlaciaCity_Harbor_MapScripts::
	.byte 0

GlaciaCity_Harbor_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 3
	goto SH_EventScript_Ferry
''')
names.append(house('GlaciaCity', 'House1', 'MAP_GLACIA_CITY_HOUSE1', 'MAP_GLACIA_CITY', 4, SEC_CITY, 'LAYOUT_HOUSE3_FRLG',
                   [obj('OBJ_EVENT_GFX_WOMAN_1_FRLG', 4, 4, 'GlaciaCity_House1_EventScript_Woman')],
                   '''GlaciaCity_House1_MapScripts::
	.byte 0

GlaciaCity_House1_EventScript_Woman::
	msgbox GlaciaCity_House1_Text_Woman, MSGBOX_NPC
	end

GlaciaCity_House1_Text_Woman:
	.string "We keep the fire going all day.\\n"
	.string "Even the POKéMON curl up by it!$"
'''))
names.append(house('GlaciaCity', 'House2', 'MAP_GLACIA_CITY_HOUSE2', 'MAP_GLACIA_CITY', 5, SEC_CITY, 'LAYOUT_THREE_ISLAND_HOUSE1',
                   [obj('OBJ_EVENT_GFX_FAT_MAN', 4, 4, 'GlaciaCity_House2_EventScript_Man')],
                   '''GlaciaCity_House2_MapScripts::
	.byte 0

GlaciaCity_House2_EventScript_Man::
	msgbox GlaciaCity_House2_Text_Man, MSGBOX_NPC
	end

GlaciaCity_House2_Text_Man:
	.string "HELIX CORPORATION offered to buy\\n"
	.string "my house. Paid in shiny POKéMON!\\p"
	.string "I said no. Something about them\\n"
	.string "feels… wrong.$"
'''))

# gym 3: Gideon
add_layout('LAYOUT_GLACIA_CITY_GYM', 'GlaciaCity_Gym_Layout', 17, 22, 'GlaciaCity_Gym',
           primary='gTileset_BuildingFrlg', secondary='gTileset_CeladonGymIce')
add_flag('FLAG_GOT_TM_FROM_GIDEON', 'FLAG_UNUSED_0x4B5')
g = header('MAP_GLACIA_CITY_GYM', 'GlaciaCity_Gym', 'LAYOUT_GLACIA_CITY_GYM', 'MUS_RG_GYM', 'MAP_TYPE_INDOOR',
           scene='MAP_BATTLE_SCENE_GYM', mapsec=SEC_CITY)
g['object_events'] = [
    obj('OBJ_EVENT_GFX_COOLTRAINER_M', 8, 5, 'GlaciaCity_Gym_EventScript_Gideon'),
    obj('OBJ_EVENT_GFX_GYM_GUY', 6, 18, 'GlaciaCity_Gym_EventScript_GymGuy'),
    trainer('OBJ_EVENT_GFX_BEAUTY_FRLG', 3, 6, 'GlaciaCity_Gym_EventScript_Tamia', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    trainer('OBJ_EVENT_GFX_HIKER', 13, 11, 'GlaciaCity_Gym_EventScript_Franklin', 'MOVEMENT_TYPE_FACE_LEFT', 3),
    trainer('OBJ_EVENT_GFX_BEAUTY_FRLG', 9, 9, 'GlaciaCity_Gym_EventScript_Lori', 'MOVEMENT_TYPE_FACE_DOWN', 2),
]
g['warp_events'] = [warp(7, 20, 'MAP_GLACIA_CITY', 3), warp(8, 20, 'MAP_GLACIA_CITY', 3), warp(9, 20, 'MAP_GLACIA_CITY', 3)]
g['coord_events'] = []
g['bg_events'] = []
save_map('GlaciaCity_Gym', g, '''GlaciaCity_Gym_MapScripts::
	.byte 0

GlaciaCity_Gym_EventScript_Tamia::
	trainerbattle_single TRAINER_BEAUTY_TAMIA, GlaciaCity_Gym_Text_TamiaIntro, GlaciaCity_Gym_Text_TamiaDefeat
	msgbox GlaciaCity_Gym_Text_TamiaPost, MSGBOX_AUTOCLOSE
	end

GlaciaCity_Gym_EventScript_Franklin::
	trainerbattle_single TRAINER_HIKER_FRANKLIN, GlaciaCity_Gym_Text_FranklinIntro, GlaciaCity_Gym_Text_FranklinDefeat
	msgbox GlaciaCity_Gym_Text_FranklinPost, MSGBOX_AUTOCLOSE
	end

GlaciaCity_Gym_EventScript_Lori::
	trainerbattle_single TRAINER_BEAUTY_LORI, GlaciaCity_Gym_Text_LoriIntro, GlaciaCity_Gym_Text_LoriDefeat
	msgbox GlaciaCity_Gym_Text_LoriPost, MSGBOX_AUTOCLOSE
	end

GlaciaCity_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE03_GET, GlaciaCity_Gym_EventScript_GymGuyWon
	msgbox GlaciaCity_Gym_Text_GymGuy, MSGBOX_NPC
	end

GlaciaCity_Gym_EventScript_GymGuyWon::
	msgbox GlaciaCity_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

GlaciaCity_Gym_EventScript_Gideon::
	trainerbattle_single TRAINER_LEADER_GIDEON, GlaciaCity_Gym_Text_GideonIntro, GlaciaCity_Gym_Text_GideonDefeat, GlaciaCity_Gym_EventScript_DefeatedGideon, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_GIDEON, GlaciaCity_Gym_EventScript_GiveTM
	msgbox GlaciaCity_Gym_Text_GideonPost
	release
	end

GlaciaCity_Gym_EventScript_DefeatedGideon::
	setflag FLAG_BADGE03_GET
	message GlaciaCity_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_RG_OBTAIN_BADGE
	waitfanfare
	goto GlaciaCity_Gym_EventScript_GiveTM

GlaciaCity_Gym_EventScript_GiveTM::
	msgbox GlaciaCity_Gym_Text_TakeThis
	checkitemspace ITEM_TM_HAIL
	goto_if_eq VAR_RESULT, FALSE, GlaciaCity_Gym_EventScript_NoRoom
	giveitem ITEM_TM_HAIL
	setflag FLAG_GOT_TM_FROM_GIDEON
	msgbox GlaciaCity_Gym_Text_ExplainTM
	release
	end

GlaciaCity_Gym_EventScript_NoRoom::
	msgbox GlaciaCity_Gym_Text_NoRoom
	release
	end

GlaciaCity_Gym_Text_TamiaIntro:
	.string "The cold makes my POKéMON sharp.\\n"
	.string "Can you keep up?$"

GlaciaCity_Gym_Text_TamiaDefeat:
	.string "I'm frozen stiff…$"

GlaciaCity_Gym_Text_TamiaPost:
	.string "The bushes go around and around.\\n"
	.string "Look for the gaps!$"

GlaciaCity_Gym_Text_FranklinIntro:
	.string "I climbed every peak on FRISKHOLD.\\n"
	.string "This garden is nothing!$"

GlaciaCity_Gym_Text_FranklinDefeat:
	.string "Slipped on the ice!$"

GlaciaCity_Gym_Text_FranklinPost:
	.string "FIRE and FIGHTING moves melt\\n"
	.string "right through GIDEON's ice.$"

GlaciaCity_Gym_Text_LoriIntro:
	.string "You made it to the inner ring?\\n"
	.string "Then you face me first!$"

GlaciaCity_Gym_Text_LoriDefeat:
	.string "Thawed out…$"

GlaciaCity_Gym_Text_LoriPost:
	.string "GIDEON is waiting on the snow.\\n"
	.string "Good luck. You'll need it.$"

GlaciaCity_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\\p"
	.string "GIDEON calls down HAIL, so your\\n"
	.string "POKéMON will be chipped every turn.\\p"
	.string "FIRE, FIGHTING, ROCK and STEEL\\n"
	.string "hit his team hard!$"

GlaciaCity_Gym_Text_GymGuyWon:
	.string "You broke through the frost!$"

GlaciaCity_Gym_Text_GideonIntro:
	.string "GIDEON: Cold is honest. It shows\\n"
	.string "every crack in a trainer.\\p"
	.string "Let's see what cracks you have!$"

GlaciaCity_Gym_Text_GideonDefeat:
	.string "…Your fire burns true.\\p"
	.string "Take the FROST BADGE.$"

GlaciaCity_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the FROST BADGE\\n"
	.string "from GIDEON!$"

GlaciaCity_Gym_Text_TakeThis:
	.string "GIDEON: Take this as well.$"

GlaciaCity_Gym_Text_ExplainTM:
	.string "That TM is HAIL. It brings a storm\\n"
	.string "of ice that hurts all but ICE types.$"

GlaciaCity_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

GlaciaCity_Gym_Text_GideonPost:
	.string "GIDEON: HELIX keeps something in\\n"
	.string "FROSTBITE CAVERN. Be careful.$"
''')
names.append('GlaciaCity_Gym')
set_party('TRAINER_BEAUTY_TAMIA', [('Snover', 29), ('Snorunt', 30)])
set_party('TRAINER_HIKER_FRANKLIN', [('Swinub', 30), ('Bergmite', 30)])
set_party('TRAINER_BEAUTY_LORI', [('Spheal', 30), ('Vanillite', 31)])

prev = 'GlaciaCity'
for n in names:
    add_to_group(n, 'gMapGroup_IndoorTidemark')
    add_script_include(n, prev)
    prev = n

# ---------------------------------------------------------------- Frostbite Route
m = header('MAP_FROSTBITE_ROUTE', 'FrostbiteRoute', 'LAYOUT_FROSTBITE_ROUTE', 'MUS_RG_ROUTE3', 'MAP_TYPE_ROUTE', True,
           weather='WEATHER_SNOW', mapsec=SEC_ROUTE)
m['connections'] = [{'map': 'MAP_GLACIA_CITY', 'offset': 0, 'direction': 'down'}]
m['object_events'] = [
    trainer('OBJ_EVENT_GFX_HIKER', 13, 36, 'FrostbiteRoute_EventScript_Nob', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
    trainer('OBJ_EVENT_GFX_BEAUTY_FRLG', 10, 30, 'FrostbiteRoute_EventScript_Lola', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    trainer('OBJ_EVENT_GFX_SCIENTIST', 27, 26, 'FrostbiteRoute_EventScript_Jovan', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 34, 13, 'FrostbiteRoute_EventScript_ItemIceHeal', flag='FLAG_ITEM_FROSTBITE_ROUTE_ICE_HEAL'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 5, 23, 'FrostbiteRoute_EventScript_ItemNeverMeltIce', flag='FLAG_ITEM_FROSTBITE_ROUTE_NEVER_MELT_ICE'),
]
m['warp_events'] = [warp(19, 7, 'MAP_FROSTBITE_CAVERN', 0)]
m['coord_events'] = []
m['bg_events'] = [sign(21, 42, 'FrostbiteRoute_EventScript_Sign')]
save_map('FrostbiteRoute', m, '''FrostbiteRoute_MapScripts::
	.byte 0

FrostbiteRoute_EventScript_Sign::
	msgbox FrostbiteRoute_Text_Sign, MSGBOX_SIGN
	end

FrostbiteRoute_EventScript_Nob::
	trainerbattle_single TRAINER_HIKER_NOB, FrostbiteRoute_Text_NobIntro, FrostbiteRoute_Text_NobDefeat
	msgbox FrostbiteRoute_Text_NobPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_EventScript_Lola::
	trainerbattle_single TRAINER_BEAUTY_LOLA, FrostbiteRoute_Text_LolaIntro, FrostbiteRoute_Text_LolaDefeat
	msgbox FrostbiteRoute_Text_LolaPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_EventScript_Jovan::
	trainerbattle_single TRAINER_SUPER_NERD_JOVAN, FrostbiteRoute_Text_JovanIntro, FrostbiteRoute_Text_JovanDefeat
	msgbox FrostbiteRoute_Text_JovanPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_EventScript_ItemIceHeal::
	finditem ITEM_ICE_HEAL
	end

FrostbiteRoute_EventScript_ItemNeverMeltIce::
	finditem ITEM_NEVER_MELT_ICE
	end

FrostbiteRoute_Text_Sign:
	.string "FROSTBITE ROUTE\\n"
	.string "GLACIA CITY - FROSTBITE CAVERN$"

FrostbiteRoute_Text_NobIntro:
	.string "My beard is full of icicles!\\n"
	.string "Let's warm up with a battle!$"

FrostbiteRoute_Text_NobDefeat:
	.string "Still cold. Still lost.$"

FrostbiteRoute_Text_NobPost:
	.string "The ledges only let you jump down.\\n"
	.string "Use the stairs to climb!$"

FrostbiteRoute_Text_LolaIntro:
	.string "Snow is so pretty! Almost as\\n"
	.string "pretty as my POKéMON!$"

FrostbiteRoute_Text_LolaDefeat:
	.string "Brrr… I lost.$"

FrostbiteRoute_Text_LolaPost:
	.string "Don't fall through the frozen\\n"
	.string "ponds. Just kidding!$"

FrostbiteRoute_Text_JovanIntro:
	.string "Ice crystals are perfect hexagons!\\n"
	.string "Like my battle plan!$"

FrostbiteRoute_Text_JovanDefeat:
	.string "My plan had a crack in it.$"

FrostbiteRoute_Text_JovanPost:
	.string "HELIX scientists are studying the\\n"
	.string "cavern ice. Ancient DNA, I bet.$"
''')
add_layout('LAYOUT_FROSTBITE_ROUTE', 'FrostbiteRoute_Layout', 40, 50, 'FrostbiteRoute', primary='gTileset_GeneralSnow')
add_to_group('FrostbiteRoute')
add_script_include('FrostbiteRoute', prev)
add_flag('FLAG_ITEM_FROSTBITE_ROUTE_ICE_HEAL', 'FLAG_UNUSED_0x4B6')
add_flag('FLAG_ITEM_FROSTBITE_ROUTE_NEVER_MELT_ICE', 'FLAG_UNUSED_0x4B7')
set_party('TRAINER_HIKER_NOB', [('Swinub', 28), ('Snorunt', 28), ('Cryogonal', 29)])
set_party('TRAINER_BEAUTY_LOLA', [('Snom', 28), ('Smoochum', 29)])
set_party('TRAINER_SUPER_NERD_JOVAN', [('Vanillite', 29), ('Bergmite', 29)])
set_encounters('MAP_FROSTBITE_ROUTE', 'sFrostbiteRoute', land_mons={'encounter_rate': 21, 'mons': mons(
    [('SNORUNT', 26, 28), ('SWINUB', 26, 28), ('SNOVER', 26, 28), ('CUBCHOO', 26, 28), ('SNEASEL', 27, 29), ('SNOM', 27, 29),
     ('SPHEAL', 27, 29), ('VANILLITE', 27, 29), ('DELIBIRD', 28, 30), ('BERGMITE', 28, 30), ('EISCUE', 29, 31), ('ABSOL', 29, 31)])},
    water_mons={'encounter_rate': 2, 'mons': mons([('SPHEAL', 25, 30), ('SEEL', 25, 30), ('SHELLDER', 25, 30), ('SPHEAL', 28, 33), ('DEWGONG', 30, 35)])})

# ---------------------------------------------------------------- Frostbite Cavern (Locus)
add_flag('FLAG_HIDE_FROSTBITE_LOCUS', 'FLAG_UNUSED_0x4B8')
add_flag('FLAG_ITEM_FROSTBITE_CAVERN_ULTRA_BALL', 'FLAG_UNUSED_0x4B9')
add_flag('FLAG_ITEM_FROSTBITE_CAVERN_MAX_REVIVE', 'FLAG_UNUSED_0x4BA')
m = header('MAP_FROSTBITE_CAVERN', 'FrostbiteCavern', 'LAYOUT_FROSTBITE_CAVERN', 'MUS_RG_ROCKET_HIDEOUT', 'MAP_TYPE_UNDERGROUND',
           mapsec=SEC_CAVE)
m['object_events'] = [
    trainer('OBJ_EVENT_GFX_ROCKET_M', 9, 16, 'FrostbiteCavern_EventScript_Grunt1', 'MOVEMENT_TYPE_FACE_RIGHT', 4),
    trainer('OBJ_EVENT_GFX_ROCKET_F', 11, 9, 'FrostbiteCavern_EventScript_Grunt2', 'MOVEMENT_TYPE_FACE_DOWN', 3),
    trainer('OBJ_EVENT_GFX_ROCKET_M', 24, 9, 'FrostbiteCavern_EventScript_Grunt3', 'MOVEMENT_TYPE_FACE_LEFT', 4),
    obj('OBJ_EVENT_GFX_HELIX_LOCUS', 23, 3, 'FrostbiteCavern_EventScript_Locus', flag='FLAG_HIDE_FROSTBITE_LOCUS'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 3, 18, 'FrostbiteCavern_EventScript_ItemUltraBall', flag='FLAG_ITEM_FROSTBITE_CAVERN_ULTRA_BALL'),
    obj('OBJ_EVENT_GFX_ITEM_BALL', 17, 20, 'FrostbiteCavern_EventScript_ItemMaxRevive', flag='FLAG_ITEM_FROSTBITE_CAVERN_MAX_REVIVE'),
]
m['warp_events'] = [warp(6, 22, 'MAP_FROSTBITE_ROUTE', 0)]
m['coord_events'] = []
m['bg_events'] = []
save_map('FrostbiteCavern', m, '''FrostbiteCavern_MapScripts::
	.byte 0

FrostbiteCavern_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_4, FrostbiteCavern_Text_Grunt1Intro, FrostbiteCavern_Text_GruntDefeat
	msgbox FrostbiteCavern_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_5, FrostbiteCavern_Text_Grunt2Intro, FrostbiteCavern_Text_GruntDefeat
	msgbox FrostbiteCavern_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_6, FrostbiteCavern_Text_Grunt3Intro, FrostbiteCavern_Text_GruntDefeat
	msgbox FrostbiteCavern_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_EventScript_Locus::
	lock
	faceplayer
	msgbox FrostbiteCavern_Text_LocusIntro
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_1, FrostbiteCavern_Text_LocusDefeat
	msgbox FrostbiteCavern_Text_LocusAfter
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_FROSTBITE_LOCUS
	fadescreen FADE_FROM_BLACK
	release
	end

FrostbiteCavern_EventScript_ItemUltraBall::
	finditem ITEM_ULTRA_BALL
	end

FrostbiteCavern_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

FrostbiteCavern_Text_GruntDefeat:
	.string "Too cold to fight properly…$"

FrostbiteCavern_Text_Grunt1Intro:
	.string "Hey! This cavern belongs to\\n"
	.string "HELIX now. Turn around!$"

FrostbiteCavern_Text_Grunt1Post:
	.string "The ice down here keeps old\\n"
	.string "POKéMON cells perfectly fresh.$"

FrostbiteCavern_Text_Grunt2Intro:
	.string "ADMIN LOCUS said nobody gets in.\\n"
	.string "Nobody means YOU!$"

FrostbiteCavern_Text_Grunt2Post:
	.string "LOCUS doesn't yell. That's what\\n"
	.string "makes LOCUS scary.$"

FrostbiteCavern_Text_Grunt3Intro:
	.string "I'm freezing out here guarding\\n"
	.string "this hall. At least battle me!$"

FrostbiteCavern_Text_Grunt3Post:
	.string "Go on. LOCUS is right up there.$"

FrostbiteCavern_Text_LocusIntro:
	.string "LOCUS: So GENE couldn't stop you.\\p"
	.string "Every gene has its place, child.\\n"
	.string "Yours is not here.\\p"
	.string "Let me show you where it is!$"

FrostbiteCavern_Text_LocusDefeat:
	.string "LOCUS: …An error in the sequence.$"

FrostbiteCavern_Text_LocusAfter:
	.string "LOCUS: The samples are already on\\n"
	.string "their way to DUNE SCAR.\\p"
	.string "VECTOR will not be as patient\\n"
	.string "as I was.$"
''')
add_layout('LAYOUT_FROSTBITE_CAVERN', 'FrostbiteCavern_Layout', 32, 24, 'FrostbiteCavern', secondary='gTileset_RockTunnelIce')
add_to_group('FrostbiteCavern', 'gMapGroup_IndoorTidemark')
add_script_include('FrostbiteCavern', 'FrostbiteRoute')
set_party('TRAINER_TEAM_ROCKET_GRUNT_4', [('Sneasel', 30), ('Koffing', 30)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_5', [('Golbat', 30), ('Snorunt', 31)], cls='Helix Grunt')
set_party('TRAINER_TEAM_ROCKET_GRUNT_6', [('Muk', 31), ('Glalie', 31)], cls='Helix Grunt')
set_encounters('MAP_FROSTBITE_CAVERN', 'sFrostbiteCavern', land_mons={'encounter_rate': 7, 'mons': mons(
    [('ZUBAT', 28, 30), ('SNORUNT', 28, 30), ('BERGMITE', 28, 30), ('SWINUB', 28, 30), ('GOLBAT', 29, 31), ('SNEASEL', 29, 31),
     ('CRYOGONAL', 29, 31), ('SPHEAL', 29, 31), ('JYNX', 30, 32), ('PILOSWINE', 30, 32), ('FROSLASS', 31, 33), ('GLALIE', 31, 33)])})
