MareaLeague_HallOfFame_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_HallOfFame_OnFrame
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, MareaLeague_HallOfFame_OnWarp
	.byte 0

MareaLeague_HallOfFame_OnWarp:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_HallOfFame_EventScript_TurnNorth
	.2byte 0

MareaLeague_HallOfFame_EventScript_TurnNorth::
	turnobject LOCALID_PLAYER, DIR_NORTH
	end

MareaLeague_HallOfFame_OnFrame:
	map_script_2 VAR_TEMP_1, 0, MareaLeague_HallOfFame_EventScript_EnterRoom
	.2byte 0

MareaLeague_HallOfFame_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, MareaLeague_HallOfFame_Movement_Enter
	waitmovement 0
	applymovement LOCALID_FAME_KAIRI, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	delay 18
	msgbox MareaLeague_HallOfFame_Text_Kairi
	closemessage
	applymovement LOCALID_FAME_KAIRI, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 20
	dofieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG
	waitfieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG
	delay 40
	setvar VAR_TEMP_1, 1
	call SHA_Fame_EventScript_Champion
	setflag FLAG_IS_CHAMPION
	call EventScript_SetDefeatedEliteFourFlagsVars
	setrespawn HEAL_LOCATION_PALLET_TOWN
	fadescreenspeed FADE_TO_BLACK, 24
	special EnterHallOfFame
	waitstate
	releaseall
	end

MareaLeague_HallOfFame_Movement_Enter:
	walk_up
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

MareaLeague_HallOfFame_Text_Kairi:
	.string "KAIRI: This is the HALL OF FAME.\p"
	.string "Every champion of MAREA stood right\n"
	.string "here with their POKéMON. OSCAR did.\l"
	.string "So did I.\p"
	.string "The machine will remember all of\n"
	.string "you. Even if the walls fall down\l"
	.string "one day, like the old ones did.\p"
	.string "Go on, {PLAYER}. Your friends have\n"
	.string "earned it, too!$"
