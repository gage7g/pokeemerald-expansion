MareaLeague_LucienRoom_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, MareaLeague_LucienRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, MareaLeague_LucienRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_LucienRoom_OnFrame
	.byte 0

MareaLeague_LucienRoom_OnWarp:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_LucienRoom_EventScript_TurnNorth
	.2byte 0

MareaLeague_LucienRoom_EventScript_TurnNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

MareaLeague_LucienRoom_EventScript_SetDoorOpen:
	setmetatile 8, 0, 0x5, 1
	setmetatile 8, 1, 0xbd, 1
	setmetatile 8, 2, 0xbe, 0
	return

MareaLeague_LucienRoom_EventScript_CloseEntry:
	setmetatile 7, 17, 0xbf, 1
	setmetatile 8, 17, 0xc0, 1
	setmetatile 9, 17, 0xc1, 1
	setmetatile 7, 18, 0xb7, 1
	setmetatile 8, 18, 0xb7, 1
	setmetatile 9, 18, 0xb7, 1
	return

MareaLeague_LucienRoom_OnLoad:
	call_if_set FLAG_DEFEATED_LANCE, MareaLeague_LucienRoom_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 4, MareaLeague_LucienRoom_EventScript_CloseEntry
	end

MareaLeague_LucienRoom_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 3, MareaLeague_LucienRoom_EventScript_EnterRoom
	.2byte 0

MareaLeague_LucienRoom_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, MareaLeague_LucienRoom_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call MareaLeague_LucienRoom_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 4
	releaseall
	end

MareaLeague_LucienRoom_Movement_Enter:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

MareaLeague_LucienRoom_EventScript_Lucien::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LANCE, MareaLeague_LucienRoom_EventScript_After
	call_if_unset FLAG_IS_CHAMPION, MareaLeague_LucienRoom_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, MareaLeague_LucienRoom_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_ELITE_FOUR_LUCIEN, MareaLeague_LucienRoom_Text_Defeat
	setflag FLAG_DEFEATED_LANCE
	delay 20
	playse SE_DOOR
	call MareaLeague_LucienRoom_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
MareaLeague_LucienRoom_EventScript_After::
	msgbox MareaLeague_LucienRoom_Text_After
	release
	end

MareaLeague_LucienRoom_EventScript_Intro::
	msgbox MareaLeague_LucienRoom_Text_Intro
	return

MareaLeague_LucienRoom_EventScript_IntroAgain::
	msgbox MareaLeague_LucienRoom_Text_IntroAgain
	return

MareaLeague_LucienRoom_Text_Intro:
	.string "LUCIEN: Hush. They are reading.\p"
	.string "I am LUCIEN HOLLOW. My ghosts know\n"
	.string "how every story ends.\p"
	.string "Shall we see the last page of\n"
	.string "yours?{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_LucienRoom_Text_IntroAgain:
	.string "LUCIEN: A second volume. How\n"
	.string "lovely.\p"
	.string "My ghosts have saved you a seat.{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_LucienRoom_Text_Defeat:
	.string "A twist ending… I like it.$"

MareaLeague_LucienRoom_Text_After:
	.string "LUCIEN: The last door leads to\n"
	.string "KAIRI. She has been watching you\l"
	.string "since your very first badge.$"
