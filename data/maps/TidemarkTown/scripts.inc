TidemarkTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_OnTransition
	.byte 0

TidemarkTown_OnTransition:
	setworldmapflag FLAG_WORLD_MAP_PALLET_TOWN
	call_if_eq VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 0, TidemarkTown_EventScript_ReadyStarterScene
	end

@ First time outside: the lab is ready to give you your first Pokemon (the old Pallet Town lead-in is skipped).
TidemarkTown_EventScript_ReadyStarterScene:
	setvar VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 1
	clearflag FLAG_HIDE_OAK_IN_HIS_LAB
	setvar VAR_MAP_SCENE_PALLET_TOWN_OAK, 1
	setflag FLAG_HIDE_OAK_IN_PALLET_TOWN
	return

@ No Pokemon yet: you can't leave town.
TidemarkTown_EventScript_NeedStarter::
	lockall
	msgbox TidemarkTown_Text_NeedStarter, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

TidemarkTown_EventScript_TownSign::
	msgbox TidemarkTown_Text_TownSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_LabSign::
	msgbox TidemarkTown_Text_LabSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_BeachSign::
	msgbox TidemarkTown_Text_BeachSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_LighthouseKeeper::
	msgbox TidemarkTown_Text_LighthouseKeeper, MSGBOX_NPC
	end

TidemarkTown_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkTown_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkTown_EventScript_LittleGirl::
	msgbox TidemarkTown_Text_LittleGirl, MSGBOX_NPC
	end

TidemarkTown_EventScript_Fisher::
	msgbox TidemarkTown_Text_Fisher, MSGBOX_NPC
	end

TidemarkTown_EventScript_Woman::
	msgbox TidemarkTown_Text_Woman, MSGBOX_NPC
	end

TidemarkTown_EventScript_Sailor::
	msgbox TidemarkTown_Text_Sailor, MSGBOX_NPC
	end

TidemarkTown_Text_NeedStarter:
	.string "Wild POKéMON live in the tall grass\n"
	.string "up ahead. It's not safe without one!\p"
	.string "PROFESSOR ALMOND's lab is the big\n"
	.string "building in town. Go see him first!$"

TidemarkTown_Text_TownSign:
	.string "TIDEMARK TOWN\n"
	.string "Where the tide writes its name.$"

TidemarkTown_Text_LabSign:
	.string "PROFESSOR ALMOND'S\n"
	.string "POKéMON LAB$"

TidemarkTown_Text_BeachSign:
	.string "TIDEMARK BEACH\n"
	.string "Please take your trash home!$"

TidemarkTown_Text_LighthouseKeeper:
	.string "Long ago, a guardian rose from the\n"
	.string "sea and saved these islands.\p"
	.string "We still pray to it when the\n"
	.string "storms roll in.$"

TidemarkTown_Text_Pyukumuku:
	.string "A PYUKUMUKU washed up on the sand.\n"
	.string "It looks like it wants to go home.$"

TidemarkTown_Text_LittleGirl:
	.string "BROOKS is the strongest! He saves\n"
	.string "everybody at the beach!$"

TidemarkTown_Text_Fisher:
	.string "The tide brought in a bunch of\n"
	.string "PYUKUMUKU again. Poor things.$"

TidemarkTown_Text_Woman:
	.string "PROFESSOR ALMOND's lab is the big\n"
	.string "building up north. He studies\l"
	.string "POKéMON from all over MAREA.$"

TidemarkTown_Text_Sailor:
	.string "Ferries to the other islands\n"
	.string "leave from this harbor.$"

@ --- gen4 additions ---
TidemarkTown_EventScript_BeachKid::
	msgbox TidemarkTown_Text_BeachKid, MSGBOX_NPC
	end

TidemarkTown_Text_BeachKid:
	.string "I jump off the ledge, run up the\n"
	.string "stairs and jump again!\p"
	.string "You can hop down a ledge, but you\n"
	.string "can never climb back up it.$"

TidemarkTown_EventScript_Gardener::
	msgbox TidemarkTown_Text_Gardener, MSGBOX_NPC
	end

TidemarkTown_Text_Gardener:
	.string "I planted every flower in this town.\p"
	.string "The skinny trees are not mine. They\n"
	.string "grow right across the old trails!\p"
	.string "A POKéMON that knows CUT could clear\n"
	.string "them. You need a BADGE for that.$"

TidemarkTown_EventScript_PondMan::
	msgbox TidemarkTown_Text_PondMan, MSGBOX_NPC
	end

TidemarkTown_Text_PondMan:
	.string "My granddaughter lives in the house\n"
	.string "on the east side, below the stairs.\p"
	.string "She collects shells. She would trade\n"
	.string "anything for a real PEARL.$"

TidemarkTown_EventScript_ShoreWoman::
	msgbox TidemarkTown_Text_ShoreWoman, MSGBOX_NPC
	end

TidemarkTown_Text_ShoreWoman:
	.string "See the narrow shore below the\n"
	.string "cliff? It runs north, all the way\l"
	.string "to the inlet on ROUTE 1.\p"
	.string "A big cracked rock blocks the end,\n"
	.string "though.$"

TidemarkTown_EventScript_GymSign::
	msgbox TidemarkTown_Text_GymSign, MSGBOX_SIGN
	end

TidemarkTown_Text_GymSign:
	.string "TIDEMARK TOWN POKéMON GYM\n"
	.string "LEADER: BROOKS\p"
	.string "The lifeguard who never sinks!$"

TidemarkTown_EventScript_ItemIslet::
	finditem ITEM_BIG_PEARL
	end
