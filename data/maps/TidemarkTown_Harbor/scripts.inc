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
	setvar VAR_0x8004, 1
	goto SH_EventScript_Ferry

TidemarkTown_Harbor_Text_Sailor:
	.string "This ferry runs to the other\n"
	.string "islands of MAREA.\p"
	.string "The islands out there are rough,\n"
	.string "though. Come back once you've\l"
	.string "earned BROOKS's badge!$"

