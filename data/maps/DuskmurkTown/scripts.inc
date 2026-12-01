DuskmurkTown_MapScripts::
	.byte 0

DuskmurkTown_EventScript_TownSign::
	msgbox DuskmurkTown_Text_TownSign, MSGBOX_SIGN
	end

DuskmurkTown_EventScript_OldWoman::
	msgbox DuskmurkTown_Text_OldWoman, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Boy::
	msgbox DuskmurkTown_Text_Boy, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Sailor::
	msgbox DuskmurkTown_Text_Sailor, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Fisher::
	msgbox DuskmurkTown_Text_Fisher, MSGBOX_NPC
	end

DuskmurkTown_Text_TownSign:
	.string "DUSKMURK TOWN\n"
	.string "The light is low, but the hearts are warm.$"

DuskmurkTown_Text_OldWoman:
	.string "The marsh up north swallows the\n"
	.string "sun. Stay on the path, dearie.$"

DuskmurkTown_Text_Boy:
	.string "Our GYM LEADER, MARLEY, grows the\n"
	.string "creepiest plants on the island!$"

DuskmurkTown_Text_Sailor:
	.string "The ferry back to TIDEMARK is in\n"
	.string "the harbor building.$"

DuskmurkTown_Text_Fisher:
	.string "Strange folks in fancy coats keep\n"
	.string "heading toward the canyon lately...$"
