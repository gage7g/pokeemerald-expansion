TidemarkTown_ShellHouse_MapScripts::
	.byte 0

TidemarkTown_ShellHouse_EventScript_Collector::
	lock
	faceplayer
	goto_if_set FLAG_TIDEMARK_SHELL_QUEST_DONE, TidemarkTown_ShellHouse_EventScript_CollectorDone
	checkitem ITEM_PEARL
	goto_if_eq VAR_RESULT, FALSE, TidemarkTown_ShellHouse_EventScript_CollectorAsk
	msgbox TidemarkTown_ShellHouse_Text_CollectorHasIt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TidemarkTown_ShellHouse_EventScript_CollectorNo
	checkitemspace ITEM_SHELL_BELL, 1
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	removeitem ITEM_PEARL
	msgbox TidemarkTown_ShellHouse_Text_CollectorThanks
	giveitem ITEM_SHELL_BELL, 1
	setflag FLAG_TIDEMARK_SHELL_QUEST_DONE
	completequest QUEST_SHELL_HOUSE_PEARL	@ quest book
	msgbox TidemarkTown_ShellHouse_Text_CollectorDone
	release
	end

TidemarkTown_ShellHouse_EventScript_CollectorAsk::
	startquest QUEST_SHELL_HOUSE_PEARL	@ quest book
	msgbox TidemarkTown_ShellHouse_Text_CollectorAsk
	release
	end

TidemarkTown_ShellHouse_EventScript_CollectorNo::
	startquest QUEST_SHELL_HOUSE_PEARL	@ quest book
	msgbox TidemarkTown_ShellHouse_Text_CollectorNo
	release
	end

TidemarkTown_ShellHouse_EventScript_CollectorDone::
	msgbox TidemarkTown_ShellHouse_Text_CollectorDone
	release
	end

TidemarkTown_ShellHouse_Text_CollectorAsk:
	.string "I collect everything the tide brings\n"
	.string "in. Shells, scales, sea glass...\p"
	.string "The one thing I never found is a\n"
	.string "PEARL. Not a single one!\p"
	.string "They say one washed up in the NORTH\n"
	.string "COVE. Another is on the shore below\l"
	.string "the lighthouse ground.$"

TidemarkTown_ShellHouse_Text_CollectorHasIt:
	.string "Oh! Is that a PEARL in your BAG?\p"
	.string "Would you give it to me? I will\n"
	.string "trade you something I made!$"

TidemarkTown_ShellHouse_Text_CollectorThanks:
	.string "It shines like the moon on the sea!\p"
	.string "Here, take this. I made it from the\n"
	.string "best shells on the whole beach.$"

TidemarkTown_ShellHouse_Text_CollectorNo:
	.string "I understand. It is very pretty.$"

TidemarkTown_ShellHouse_Text_CollectorDone:
	.string "My collection is finally complete!\p"
	.string "That bell rings with every hit. The\n"
	.string "sound is good for your POKéMON.$"

TidemarkTown_ShellHouse_EventScript_Pyukumuku::
	msgbox TidemarkTown_ShellHouse_Text_Pyukumuku, MSGBOX_NPC
	end

TidemarkTown_ShellHouse_Text_Pyukumuku:
	.string "PYUKUMUKU: Pyuuu...\n"
	.string "(It is very happy in its tub.)$"

