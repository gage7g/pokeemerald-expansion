TidemarkTown_Harbor_MapScripts::
	.byte 0

@ Once you have Brooks's badge, the sailor takes you to Gloamreach (island 2).
TidemarkTown_Harbor_EventScript_Sailor::
	lock
	faceplayer
	goto_if_set FLAG_BADGE01_GET, TidemarkTown_Harbor_EventScript_Ferry
	msgbox TidemarkTown_Harbor_Text_Sailor
	release
	end

TidemarkTown_Harbor_EventScript_Ferry::
	msgbox TidemarkTown_Harbor_Text_SailToGloamreach, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TidemarkTown_Harbor_EventScript_Stay
	msgbox TidemarkTown_Harbor_Text_AllAboard
	closemessage
	warp MAP_DUSKMURK_TOWN_HARBOR, 8, 5
	waitstate
	release
	end

TidemarkTown_Harbor_EventScript_Stay::
	msgbox TidemarkTown_Harbor_Text_Stay
	release
	end

TidemarkTown_Harbor_Text_Sailor:
	.string "This ferry runs to the other\n"
	.string "islands of MAREA.\p"
	.string "The islands out there are rough,\n"
	.string "though. Come back once you've\l"
	.string "earned BROOKS's badge!$"

TidemarkTown_Harbor_Text_SailToGloamreach:
	.string "That's BROOKS's badge! Want to sail\n"
	.string "to GLOAMREACH?$"

TidemarkTown_Harbor_Text_AllAboard:
	.string "All aboard! Next stop, GLOAMREACH!$"

TidemarkTown_Harbor_Text_Stay:
	.string "Come back when you're ready.$"
