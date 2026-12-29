NewVictoryRoad_1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, NewVictoryRoad_1F_OnLoad
	.byte 0

NewVictoryRoad_1F_OnLoad:
	call_if_eq VAR_MAP_SCENE_VICTORY_ROAD_1F, 100, NewVictoryRoad_1F_EventScript_OpenGate1
	end

NewVictoryRoad_1F_EventScript_OpenGate1::
	setmetatile 27, 11, 0x281, 0
	setmetatile 27, 12, 0x281, 0
	setmetatile 28, 11, 0x281, 0
	setmetatile 28, 12, 0x281, 0
	setmetatile 29, 11, 0x281, 0
	setmetatile 29, 12, 0x281, 0
	return

NewVictoryRoad_1F_EventScript_Plate1::
	lockall
	goto_if_eq VAR_MAP_SCENE_VICTORY_ROAD_1F, 100, NewVictoryRoad_1F_EventScript_PlateDone
	call NewVictoryRoad_1F_EventScript_OpenGate1
	playse SE_ICE_BREAK
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_VICTORY_ROAD_1F, 100
	releaseall
	end

NewVictoryRoad_1F_EventScript_PlateDone::
	releaseall
	end

NewVictoryRoad_1F_EventScript_Stone::
	msgbox NewVictoryRoad_1F_Text_Stone, MSGBOX_SIGN
	end

NewVictoryRoad_1F_Text_Stone:
	.string "VICTORY ROAD, opened by the MAREA\n"
	.string "LEAGUE after HELIX fell.\p"
	.string "The fire of MAGMAW tests all who\n"
	.string "climb to the LEAGUE.$"

NewVictoryRoad_1F_EventScript_Samuel::
	trainerbattle_single TRAINER_COOLTRAINER_SAMUEL, NewVictoryRoad_1F_Text_SamuelIntro, NewVictoryRoad_1F_Text_SamuelDefeat
	msgbox NewVictoryRoad_1F_Text_SamuelPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_1F_Text_SamuelIntro:
	.string "You made it past the crater?\n"
	.string "Then you want what I want!$"

NewVictoryRoad_1F_Text_SamuelDefeat:
	.string "My climb ends at the bottom.$"

NewVictoryRoad_1F_Text_SamuelPost:
	.string "See that boulder yard? A boulder\n"
	.string "on the plate opens the north gate.$"

NewVictoryRoad_1F_EventScript_Shannon::
	trainerbattle_single TRAINER_COOLTRAINER_SHANNON, NewVictoryRoad_1F_Text_ShannonIntro, NewVictoryRoad_1F_Text_ShannonDefeat
	msgbox NewVictoryRoad_1F_Text_ShannonPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_1F_Text_ShannonIntro:
	.string "It's a hundred degrees in here.\n"
	.string "I haven't even warmed up!$"

NewVictoryRoad_1F_Text_ShannonDefeat:
	.string "Okay. Now I am warmed up.$"

NewVictoryRoad_1F_Text_ShannonPost:
	.string "HELIX dug half of these tunnels.\n"
	.string "Now only TRAINERS use them.$"

NewVictoryRoad_1F_EventScript_Johan::
	trainerbattle_single TRAINER_PSYCHIC_JOHAN, NewVictoryRoad_1F_Text_JohanIntro, NewVictoryRoad_1F_Text_JohanDefeat
	msgbox NewVictoryRoad_1F_Text_JohanPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_1F_Text_JohanIntro:
	.string "I felt you coming. The mountain\n"
	.string "hums when a strong one enters.$"

NewVictoryRoad_1F_Text_JohanDefeat:
	.string "I did not feel that coming.$"

NewVictoryRoad_1F_Text_JohanPost:
	.string "There used to be another voice in\n"
	.string "this rock. It is quiet now.$"

NewVictoryRoad_1F_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

NewVictoryRoad_1F_EventScript_ItemFullRestore::
	finditem ITEM_FULL_RESTORE
	end

NewVictoryRoad_1F_EventScript_NookEmpty::
	releaseall
	end

NewVictoryRoad_1F_EventScript_NookFull::
	msgbox NewVictoryRoad_1F_Text_NookFull
	releaseall
	end

NewVictoryRoad_1F_Text_Nook:
	.string "Something glints in the dust!$"

NewVictoryRoad_1F_Text_NookFull:
	.string "Your BAG is full. You put it back.$"

NewVictoryRoad_1F_EventScript_Nook1::
	lockall
	goto_if_set FLAG_HIDE_SILPH_CO_8F_IRON, NewVictoryRoad_1F_EventScript_NookEmpty
	msgbox NewVictoryRoad_1F_Text_Nook
	giveitem ITEM_MAX_ELIXIR
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_1F_EventScript_NookFull
	setflag FLAG_HIDE_SILPH_CO_8F_IRON
	releaseall
	end
