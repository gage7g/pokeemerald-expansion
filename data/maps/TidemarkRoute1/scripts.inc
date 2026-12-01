TidemarkRoute1_MapScripts::
	.byte 0

TidemarkRoute1_EventScript_ItemPotion::
	finditem ITEM_POTION
	end

TidemarkRoute1_EventScript_ItemPokeBall::
	finditem ITEM_POKE_BALL, 3
	end

TidemarkRoute1_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkRoute1_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkRoute1_EventScript_Boy::
	msgbox TidemarkRoute1_Text_Boy, MSGBOX_NPC
	end

TidemarkRoute1_EventScript_Swimmer::
	msgbox TidemarkRoute1_Text_Swimmer, MSGBOX_NPC
	end

TidemarkRoute1_EventScript_RouteSign::
	msgbox TidemarkRoute1_Text_RouteSign, MSGBOX_SIGN
	end

TidemarkRoute1_Text_Pyukumuku:
	.string "A PYUKUMUKU is stuck on the sand.\n"
	.string "BROOKS will come for it, right?$"

TidemarkRoute1_Text_Boy:
	.string "Wild POKéMON live in the tall grass.\n"
	.string "Don't go in there without your own!$"

TidemarkRoute1_Text_Swimmer:
	.string "I saw BROOKS running up the beach\n"
	.string "with a PYUKUMUKU under each arm!$"

TidemarkRoute1_Text_RouteSign:
	.string "ROUTE 1\n"
	.string "TIDEMARK TOWN - NORTH COVE$"
