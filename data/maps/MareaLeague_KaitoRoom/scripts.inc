MareaLeague_KaitoRoom_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, MareaLeague_KaitoRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, MareaLeague_KaitoRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_KaitoRoom_OnFrame
	.byte 0

MareaLeague_KaitoRoom_OnWarp:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_KaitoRoom_EventScript_TurnNorth
	.2byte 0

MareaLeague_KaitoRoom_EventScript_TurnNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

MareaLeague_KaitoRoom_EventScript_SetDoorOpen:
	setmetatile 9, 0, 0x8, 1
	setmetatile 9, 1, 0xc6, 1
	setmetatile 9, 2, 0xc7, 0
	return

MareaLeague_KaitoRoom_EventScript_CloseEntry:
	setmetatile 8, 17, 0xa2, 1
	setmetatile 9, 17, 0xa2, 1
	setmetatile 10, 17, 0xa2, 1
	setmetatile 8, 18, 0xaa, 1
	setmetatile 9, 18, 0xaa, 1
	setmetatile 10, 18, 0xaa, 1
	setmetatile 8, 19, 0xaa, 1
	setmetatile 9, 19, 0xaa, 1
	setmetatile 10, 19, 0xaa, 1
	setmetatile 8, 20, 0xaa, 1
	setmetatile 9, 20, 0xaa, 1
	setmetatile 10, 20, 0xaa, 1
	return

MareaLeague_KaitoRoom_OnLoad:
	call_if_set FLAG_DEFEATED_BRUNO, MareaLeague_KaitoRoom_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 2, MareaLeague_KaitoRoom_EventScript_CloseEntry
	end

MareaLeague_KaitoRoom_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 1, MareaLeague_KaitoRoom_EventScript_EnterRoom
	.2byte 0

MareaLeague_KaitoRoom_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, MareaLeague_KaitoRoom_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call MareaLeague_KaitoRoom_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 2
	releaseall
	end

MareaLeague_KaitoRoom_Movement_Enter:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

MareaLeague_KaitoRoom_EventScript_Kaito::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_BRUNO, MareaLeague_KaitoRoom_EventScript_After
	call_if_unset FLAG_IS_CHAMPION, MareaLeague_KaitoRoom_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, MareaLeague_KaitoRoom_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_ELITE_FOUR_KAITO, MareaLeague_KaitoRoom_Text_Defeat
	setflag FLAG_DEFEATED_BRUNO
	delay 20
	playse SE_DOOR
	call MareaLeague_KaitoRoom_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
MareaLeague_KaitoRoom_EventScript_After::
	msgbox MareaLeague_KaitoRoom_Text_After
	release
	end

MareaLeague_KaitoRoom_EventScript_Intro::
	msgbox MareaLeague_KaitoRoom_Text_Intro
	return

MareaLeague_KaitoRoom_EventScript_IntroAgain::
	msgbox MareaLeague_KaitoRoom_Text_IntroAgain
	return

MareaLeague_KaitoRoom_Text_Intro:
	.string "KAITO: Feel that wind? It has blown\n"
	.string "around the whole AZURA SEA.\p"
	.string "I am KAITO TATSUMAKI. My birds\n"
	.string "never land before the match ends.\p"
	.string "Up you go!{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_KaitoRoom_Text_IntroAgain:
	.string "KAITO: The wind told me you were\n"
	.string "on your way back.\p"
	.string "Let us fly higher this time!{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_KaitoRoom_Text_Defeat:
	.string "The wind has turned…$"

MareaLeague_KaitoRoom_Text_After:
	.string "KAITO: You kept your feet on the\n"
	.string "ground. Smart. Go on, follow the\l"
	.string "wind.$"
