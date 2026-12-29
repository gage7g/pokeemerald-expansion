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

@ --- gen4 additions ---
TidemarkRoute1_EventScript_Ben::
	trainerbattle_single TRAINER_YOUNGSTER_BEN, TidemarkRoute1_Text_BenIntro, TidemarkRoute1_Text_BenDefeat
	msgbox TidemarkRoute1_Text_BenPost, MSGBOX_AUTOCLOSE
	end

TidemarkRoute1_Text_BenIntro:
	.string "My shorts are full of sand, but I am\n"
	.string "ready to battle!$"

TidemarkRoute1_Text_BenDefeat:
	.string "Aw, sand in my eyes...$"

TidemarkRoute1_Text_BenPost:
	.string "If you get hurt, hop down the\n"
	.string "ledges to get home fast.$"

TidemarkRoute1_EventScript_CrossSign::
	msgbox TidemarkRoute1_Text_CrossSign, MSGBOX_SIGN
	end

TidemarkRoute1_Text_CrossSign:
	.string "NORTH: THE COVE\n"
	.string "WEST: TIDEMARK WOODS\l"
	.string "SOUTH: TIDEMARK TOWN$"

TidemarkRoute1_EventScript_BridgeGirl::
	msgbox TidemarkRoute1_Text_BridgeGirl, MSGBOX_NPC
	end

TidemarkRoute1_Text_BridgeGirl:
	.string "The sea comes in under this bridge\n"
	.string "twice a day.\p"
	.string "At low tide I once saw something\n"
	.string "sparkle by the pond boulder!$"

TidemarkRoute1_EventScript_Hiker::
	msgbox TidemarkRoute1_Text_Hiker, MSGBOX_NPC
	end

TidemarkRoute1_Text_Hiker:
	.string "There is a grove past the pond, but\n"
	.string "a skinny tree grew over the gap.\p"
	.string "I should have taught my POKéMON CUT!$"

TidemarkRoute1_EventScript_ItemGrove::
	finditem ITEM_PP_UP
	end
