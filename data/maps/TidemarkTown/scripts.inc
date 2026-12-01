TidemarkTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_OnTransition
	.byte 0

TidemarkTown_OnTransition:
	setworldmapflag FLAG_WORLD_MAP_PALLET_TOWN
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
