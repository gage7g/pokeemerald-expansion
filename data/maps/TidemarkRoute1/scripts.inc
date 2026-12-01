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

TidemarkRoute1_EventScript_Brooks::
	lock
	faceplayer
	msgbox TidemarkRoute1_Text_Brooks, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	setflag FLAG_TALKED_BROOKS_COVE
	removeobject VAR_LAST_TALKED
	fadescreen FADE_FROM_BLACK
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

TidemarkRoute1_Text_Brooks:
	.string "BROOKS: Oh, hey! Is that you, kid?\p"
	.string "The tide dumped a whole bunch of\n"
	.string "PYUKUMUKU on the sand again.\l"
	.string "I've been tossing them back all day!\p"
	.string "You got your first POKéMON, huh?\n"
	.string "Then you're here for a battle!\p"
	.string "Meet me back at the GYM. I'll be\n"
	.string "waiting for you!$"

TidemarkRoute1_Text_Boy:
	.string "Wild POKéMON live in the tall grass.\n"
	.string "Don't go in there without your own!$"

TidemarkRoute1_Text_Swimmer:
	.string "I saw BROOKS running up the beach\n"
	.string "with a PYUKUMUKU under each arm!$"

TidemarkRoute1_Text_RouteSign:
	.string "ROUTE 1\n"
	.string "TIDEMARK TOWN - NORTH COVE$"
