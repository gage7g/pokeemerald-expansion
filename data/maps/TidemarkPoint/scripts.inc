TidemarkPoint_MapScripts::
	.byte 0

TidemarkPoint_EventScript_Fisher::
	msgbox TidemarkPoint_Text_Fisher, MSGBOX_NPC
	end

TidemarkPoint_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkPoint_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkPoint_EventScript_ItemPotion::
	finditem ITEM_POTION
	end

TidemarkPoint_Text_Fisher:
	.string "This point is the best fishing spot\n"
	.string "on the whole island. Shh!$"

TidemarkPoint_Text_Pyukumuku:
	.string "A PYUKUMUKU is sunbathing.\n"
	.string "It doesn't seem to mind you.$"
