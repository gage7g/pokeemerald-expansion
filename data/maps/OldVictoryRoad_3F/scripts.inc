OldVictoryRoad_3F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, OldVictoryRoad_3F_OnLoad
	.byte 0

OldVictoryRoad_3F_OnLoad:
	call_if_eq VAR_MAP_SCENE_VICTORY_ROAD_3F, 100, OldVictoryRoad_3F_EventScript_OpenGate1
	end

OldVictoryRoad_3F_EventScript_OpenGate1::
	setmetatile 46, 36, 0x281, 0
	setmetatile 46, 37, 0x281, 0
	setmetatile 47, 36, 0x281, 0
	setmetatile 47, 37, 0x281, 0
	setmetatile 48, 36, 0x281, 0
	setmetatile 48, 37, 0x281, 0
	return

OldVictoryRoad_3F_EventScript_Plate1::
	lockall
	goto_if_eq VAR_MAP_SCENE_VICTORY_ROAD_3F, 100, OldVictoryRoad_3F_EventScript_PlateDone
	call OldVictoryRoad_3F_EventScript_OpenGate1
	playse SE_ICE_BREAK
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_VICTORY_ROAD_3F, 100
	releaseall
	end

OldVictoryRoad_3F_EventScript_PlateDone::
	releaseall
	end

OldVictoryRoad_3F_EventScript_Hint::
	msgbox OldVictoryRoad_3F_Text_Hint, MSGBOX_SIGN
	end

OldVictoryRoad_3F_Text_Hint:
	.string "BRIDGE GATE. Weight on the plate\n"
	.string "lifts the bars.\p"
	.string "Under it, scratched in: “Gate is\n"
	.string "for keeping something IN.”$"

OldVictoryRoad_3F_EventScript_Row::
	msgbox OldVictoryRoad_3F_Text_Row, MSGBOX_SIGN
	end

OldVictoryRoad_3F_Text_Row:
	.string "A row of stone guards. They all\n"
	.string "look at the door, not at you.$"

OldVictoryRoad_3F_EventScript_Row2::
	msgbox OldVictoryRoad_3F_Text_Row2, MSGBOX_SIGN
	end

OldVictoryRoad_3F_Text_Row2:
	.string "The dust on this one is wiped off.$"

OldVictoryRoad_3F_EventScript_Machine::
	msgbox OldVictoryRoad_3F_Text_Machine, MSGBOX_SIGN
	end

OldVictoryRoad_3F_Text_Machine:
	.string "HELIX field set. The screen says:\n"
	.string "G-649 SIGNAL: STRONG. DISTANCE: 0.$"

OldVictoryRoad_3F_EventScript_Michelle::
	trainerbattle_single TRAINER_COOLTRAINER_MICHELLE, OldVictoryRoad_3F_Text_MichelleIntro, OldVictoryRoad_3F_Text_MichelleDefeat
	msgbox OldVictoryRoad_3F_Text_MichellePost, MSGBOX_AUTOCLOSE
	end

OldVictoryRoad_3F_Text_MichelleIntro:
	.string "I guard this court now. Beat me\n"
	.string "or go home. That door is no joke.$"

OldVictoryRoad_3F_Text_MichelleDefeat:
	.string "Then you go in. Not me.$"

OldVictoryRoad_3F_Text_MichellePost:
	.string "They carried it in there. Purple,\n"
	.string "like a beetle made of steel.\p"
	.string "It looked at me. It looked sad.$"

OldVictoryRoad_3F_EventScript_ItemMetalCoat::
	finditem ITEM_METAL_COAT
	end

OldVictoryRoad_3F_EventScript_ItemFullRestore::
	finditem ITEM_FULL_RESTORE
	end

OldVictoryRoad_3F_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

OldVictoryRoad_3F_EventScript_NookEmpty::
	releaseall
	end

OldVictoryRoad_3F_EventScript_NookFull::
	msgbox OldVictoryRoad_3F_Text_NookFull
	releaseall
	end

OldVictoryRoad_3F_Text_Nook:
	.string "Something glints in the dust!$"

OldVictoryRoad_3F_Text_NookFull:
	.string "Your BAG is full. You put it back.$"

OldVictoryRoad_3F_EventScript_Nook1::
	lockall
	goto_if_set FLAG_HIDE_ROUTE9_BURN_HEAL, OldVictoryRoad_3F_EventScript_NookEmpty
	msgbox OldVictoryRoad_3F_Text_Nook
	giveitem ITEM_RELIC_STATUE
	goto_if_eq VAR_RESULT, FALSE, OldVictoryRoad_3F_EventScript_NookFull
	setflag FLAG_HIDE_ROUTE9_BURN_HEAL
	releaseall
	end

OldVictoryRoad_3F_EventScript_ItemMegaMetagrossite::
	finditem ITEM_METAGROSSITE
	end
