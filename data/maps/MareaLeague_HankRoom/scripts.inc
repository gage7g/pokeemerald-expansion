MareaLeague_HankRoom_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, MareaLeague_HankRoom_OnLoad
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, MareaLeague_HankRoom_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_HankRoom_OnFrame
	.byte 0

MareaLeague_HankRoom_OnWarp:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_HankRoom_EventScript_TurnNorth
	.2byte 0

MareaLeague_HankRoom_EventScript_TurnNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

MareaLeague_HankRoom_EventScript_SetDoorOpen:
	setmetatile 8, 0, 0x6, 1
	setmetatile 8, 1, 0x8b, 1
	setmetatile 8, 2, 0x8c, 0
	return

MareaLeague_HankRoom_EventScript_CloseEntry:
	setmetatile 7, 17, 0x8d, 1
	setmetatile 8, 17, 0x8e, 1
	setmetatile 9, 17, 0x8f, 1
	setmetatile 7, 18, 0x85, 1
	setmetatile 8, 18, 0x85, 1
	setmetatile 9, 18, 0x85, 1
	return

MareaLeague_HankRoom_OnLoad:
	call_if_set FLAG_DEFEATED_LORELEI, MareaLeague_HankRoom_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, 1, MareaLeague_HankRoom_EventScript_CloseEntry
	end

MareaLeague_HankRoom_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 0, MareaLeague_HankRoom_EventScript_EnterRoom
	.2byte 0

MareaLeague_HankRoom_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, MareaLeague_HankRoom_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call MareaLeague_HankRoom_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 1
	releaseall
	end

MareaLeague_HankRoom_Movement_Enter:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

MareaLeague_HankRoom_EventScript_Hank::
	lock
	faceplayer
	goto_if_set FLAG_DEFEATED_LORELEI, MareaLeague_HankRoom_EventScript_After
	call_if_unset FLAG_IS_CHAMPION, MareaLeague_HankRoom_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, MareaLeague_HankRoom_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_ELITE_FOUR_HANK, MareaLeague_HankRoom_Text_Defeat
	setflag FLAG_DEFEATED_LORELEI
	delay 20
	playse SE_DOOR
	call MareaLeague_HankRoom_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
MareaLeague_HankRoom_EventScript_After::
	msgbox MareaLeague_HankRoom_Text_After
	release
	end

MareaLeague_HankRoom_EventScript_Intro::
	msgbox MareaLeague_HankRoom_Text_Intro
	return

MareaLeague_HankRoom_EventScript_IntroAgain::
	msgbox MareaLeague_HankRoom_Text_IntroAgain
	return

MareaLeague_HankRoom_Text_Intro:
	.string "HANK: Mind the anvils, kid.\p"
	.string "I am HANK GRANGER. I dug half the\n"
	.string "tunnels under MAREA by hand.\p"
	.string "Sand gets in your eyes. Steel gets\n"
	.string "in your way. Ready to dig?{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_HankRoom_Text_IntroAgain:
	.string "HANK: Back again? Good. My sand\n"
	.string "missed you.\p"
	.string "Grab a shovel. We go deeper!{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"

MareaLeague_HankRoom_Text_Defeat:
	.string "Hah! You cracked the bedrock!$"

MareaLeague_HankRoom_Text_After:
	.string "HANK: Solid work. The door is open.\n"
	.string "Do not look down in the next room.$"
