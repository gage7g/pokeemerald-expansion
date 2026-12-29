MareaLeague_ChampionHall_MapScripts::
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, MareaLeague_ChampionHall_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_ChampionHall_OnFrame
	.byte 0

MareaLeague_ChampionHall_OnWarp:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_ChampionHall_EventScript_TurnNorth
	.2byte 0

MareaLeague_ChampionHall_EventScript_TurnNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

MareaLeague_ChampionHall_EventScript_SetDoorOpen:
	setmetatile 10, 0, 0x8, 1
	setmetatile 10, 1, 0xe6, 1
	setmetatile 10, 2, 0xe7, 0
	return

MareaLeague_ChampionHall_EventScript_CloseEntry:
	setmetatile 9, 23, 0xe8, 1
	setmetatile 10, 23, 0xe9, 1
	setmetatile 11, 23, 0xea, 1
	setmetatile 9, 24, 0xe0, 1
	setmetatile 10, 24, 0xe0, 1
	setmetatile 11, 24, 0xe0, 1
	return

MareaLeague_ChampionHall_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 4, MareaLeague_ChampionHall_EventScript_EnterRoom
	.2byte 0

MareaLeague_ChampionHall_EventScript_EnterRoom::
	lockall
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 5
	applymovement LOCALID_PLAYER, MareaLeague_ChampionHall_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call MareaLeague_ChampionHall_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	applymovement LOCALID_PLAYER, MareaLeague_ChampionHall_Movement_ToStage
	waitmovement 0
	delay 20
	call_if_unset FLAG_IS_CHAMPION, MareaLeague_ChampionHall_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, MareaLeague_ChampionHall_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_CHAMPION_KAIRI, MareaLeague_ChampionHall_Text_Defeat
	setflag FLAG_DEFEATED_CHAMP
	msgbox MareaLeague_ChampionHall_Text_After
	closemessage
	delay 20
	playse SE_DOOR
	call MareaLeague_ChampionHall_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
	msgbox MareaLeague_ChampionHall_Text_Come
	closemessage
	applymovement LOCALID_LEAGUE_KAIRI, MareaLeague_ChampionHall_Movement_KairiLeaves
	applymovement LOCALID_PLAYER, MareaLeague_ChampionHall_Movement_Follow
	waitmovement 0
	warp MAP_MAREA_LEAGUE_HALL_OF_FAME, 7, 14
	waitstate
	releaseall
	end

MareaLeague_ChampionHall_EventScript_Intro::
	msgbox MareaLeague_ChampionHall_Text_Intro
	return

MareaLeague_ChampionHall_EventScript_IntroAgain::
	msgbox MareaLeague_ChampionHall_Text_IntroAgain
	return

MareaLeague_ChampionHall_Movement_Enter:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

MareaLeague_ChampionHall_Movement_ToStage:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

MareaLeague_ChampionHall_Movement_KairiLeaves:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	set_invisible
	step_end

MareaLeague_ChampionHall_Movement_Follow:
	delay_16
	delay_16
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	set_invisible
	step_end

MareaLeague_ChampionHall_Text_Intro:
	.string "KAIRI: There you are, {PLAYER}!\p"
	.string "I kept this stage warm for you.\p"
	.string "You freed the people on MAGMAW. You\n"
	.string "brought back the sun.\p"
	.string "But up here, none of that counts.\n"
	.string "Up here, there is only us.\p"
	.string "I am KAIRI MARLOWE, champion of\n"
	.string "MAREA. Show me everything!$"

MareaLeague_ChampionHall_Text_IntroAgain:
	.string "KAIRI: {PLAYER}! I practiced every\n"
	.string "single day.\p"
	.string "This time I want my crown back!$"

MareaLeague_ChampionHall_Text_Defeat:
	.string "What a show… What a show!$"

MareaLeague_ChampionHall_Text_After:
	.string "KAIRI: I lost. And I am smiling.\n"
	.string "How strange is that?\p"
	.string "MAREA has a new champion. It is\n"
	.string "you, {PLAYER}!$"

MareaLeague_ChampionHall_Text_Come:
	.string "KAIRI: Come with me. There is a\n"
	.string "room only champions ever see.$"
