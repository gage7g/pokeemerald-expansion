MareaLeague_MiraRoom_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, MareaLeague_MiraRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, MareaLeague_MiraRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_MiraRoom_OnFrame
	.byte 0

MareaLeague_MiraRoom_OnWarp:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_MiraRoom_EventScript_TurnNorth
	.2byte 0

MareaLeague_MiraRoom_EventScript_TurnNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

MareaLeague_MiraRoom_EventScript_SetDoorOpen:
	setmetatile 8, 0, 0x9, 1
	setmetatile 8, 1, 0x96, 1
	setmetatile 8, 2, 0x97, 0
	return

MareaLeague_MiraRoom_EventScript_CloseEntry:
	setmetatile 7, 16, 0x98, 1
	setmetatile 8, 16, 0x99, 1
	setmetatile 9, 16, 0x9a, 1
	setmetatile 7, 17, 0x90, 1
	setmetatile 8, 17, 0x90, 1
	setmetatile 9, 17, 0x90, 1
	return

MareaLeague_MiraRoom_OnLoad:
	call_if_set FLAG_DEFEATED_AGATHA, MareaLeague_MiraRoom_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 3, MareaLeague_MiraRoom_EventScript_CloseEntry
	end

MareaLeague_MiraRoom_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 2, MareaLeague_MiraRoom_EventScript_EnterRoom
	.2byte 0

MareaLeague_MiraRoom_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, MareaLeague_MiraRoom_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call MareaLeague_MiraRoom_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 3
	releaseall
	end

MareaLeague_MiraRoom_Movement_Enter:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

MareaLeague_MiraRoom_EventScript_Mira::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_AGATHA, MareaLeague_MiraRoom_EventScript_After
	call_if_unset FLAG_IS_CHAMPION, MareaLeague_MiraRoom_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, MareaLeague_MiraRoom_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_ELITE_FOUR_MIRA, MareaLeague_MiraRoom_Text_Defeat
	setflag FLAG_DEFEATED_AGATHA
	delay 20
	playse SE_DOOR
	call MareaLeague_MiraRoom_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
MareaLeague_MiraRoom_EventScript_After::
	msgbox MareaLeague_MiraRoom_Text_After
	release
	end

MareaLeague_MiraRoom_EventScript_Intro::
	msgbox MareaLeague_MiraRoom_Text_Intro
	return

MareaLeague_MiraRoom_EventScript_IntroAgain::
	msgbox MareaLeague_MiraRoom_Text_IntroAgain
	return

MareaLeague_MiraRoom_Text_Intro:
	.string "MIRA: Please do not smell the pink\n"
	.string "ones. Or the purple ones.\p"
	.string "I am MIRA HEMLOCK. A little poison\n"
	.string "keeps a garden honest.\p"
	.string "Now hold still.{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_MiraRoom_Text_IntroAgain:
	.string "MIRA: You came back to my garden!\n"
	.string "The flowers grew. So did their\l"
	.string "thorns.{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_MiraRoom_Text_Defeat:
	.string "Oh. You pulled me up by the roots.$"

MareaLeague_MiraRoom_Text_After:
	.string "MIRA: Every poison has a cure. You\n"
	.string "seem to be mine. Go ahead.$"
