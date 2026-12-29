TidemarkRoute1_MapScripts::
	.byte 0

TidemarkRoute1_EventScript_ItemPotion::
	finditem ITEM_POTION
	end

TidemarkRoute1_EventScript_ItemPokeBall::
	finditem ITEM_POKE_BALL, 3
	end

TidemarkRoute1_EventScript_Pyukumuku::
	goto TideQuest_EventScript_Pyukumuku	@ tide quests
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
	call TideQuest_EventScript_BrooksAsks	@ tide quests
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

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_BrooksAsks::
	getqueststate QUEST_PYUKUMUKU_RESCUE
	call_if_lt VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_BrooksAsksPyuku
	msgbox TideQuest_Text_BrooksDrill
	startquest QUEST_LIFEGUARD_DRILL
	call TideQuest_EventScript_DrillCheck
	msgbox TideQuest_Text_BrooksBye
	return

TideQuest_EventScript_BrooksAsksPyuku::
	msgbox TideQuest_Text_BrooksPyuku
	startquest QUEST_PYUKUMUKU_RESCUE
	return

TideQuest_Text_BrooksPyuku:
	.string "Oh, and toss back any PYUKUMUKU\n"
	.string "you see, okay?\p"
	.string "The FISHERMAN on the town beach\n"
	.string "keeps count of them.$"

TideQuest_Text_BrooksDrill:
	.string "Want to warm up first? My three\n"
	.string "lifeguards need a drill!\p"
	.string "Two are on the town beach, and one\n"
	.string "is right here in the cove.\p"
	.string "Beat them all, and I will have a\n"
	.string "prize for you at the GYM.$"

TideQuest_Text_BrooksBye:
	.string "See you there, {PLAYER}!$"

TideQuest_EventScript_DrillCheck::
	getqueststate QUEST_LIFEGUARD_DRILL
	goto_if_ne VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_Back
	goto_if_not_defeated TRAINER_SWIMMER_MALE_RICHARD, TideQuest_EventScript_Back
	goto_if_not_defeated TRAINER_SWIMMER_FEMALE_NORA, TideQuest_EventScript_Back
	goto_if_not_defeated TRAINER_SWIMMER_MALE_REECE, TideQuest_EventScript_Back
	questready QUEST_LIFEGUARD_DRILL
	msgbox TideQuest_Text_DrillAll
	return

TideQuest_EventScript_Back::
	return

TideQuest_Text_DrillAll:
	.string "You beat all 3 lifeguards!\n"
	.string "BROOKS has a prize at the GYM.$"

TideQuest_EventScript_Reece::
	goto_if_unset FLAG_SYS_POKEMON_GET, TideQuest_EventScript_NoBattleYet
	trainerbattle_single TRAINER_SWIMMER_MALE_REECE, TideQuest_Text_ReeceIntro, TideQuest_Text_ReeceDefeat, TideQuest_EventScript_ReeceBeaten
	msgbox TideQuest_Text_ReecePost, MSGBOX_AUTOCLOSE
	end

TideQuest_EventScript_ReeceBeaten::
	msgbox TideQuest_Text_ReecePost
	call TideQuest_EventScript_DrillCheck
	release
	end

TideQuest_Text_ReeceIntro:
	.string "Shh. I am watching the waves.\n"
	.string "...\p"
	.string "Fine. The waves can wait!$"

TideQuest_Text_ReeceDefeat:
	.string "I blinked!$"

TideQuest_Text_ReecePost:
	.string "BROOKS trained all of us. We still\n"
	.string "cannot beat him in a race.$"

TideQuest_EventScript_ShellCove::
	lock
	playfanfare MUS_OBTAIN_ITEM
	message TideQuest_Text_ShellCove
	waitmessage
	waitfanfare
	removeobject VAR_LAST_TALKED
	call TideQuest_EventScript_ShellFound
	release
	end

TideQuest_Text_ShellCove:
	.string "{PLAYER} found a smooth shell that\n"
	.string "shines like the evening sky!$"

TideQuest_EventScript_SkwovetRoute::
	lock
	faceplayer
	playmoncry SPECIES_SKWOVET, CRY_MODE_NORMAL
	goto_if_set FLAG_TIDE_SKWOVET_ROUTE1, TideQuest_EventScript_SkwovetAfter
	msgbox TideQuest_Text_Skwovet
	giveitem ITEM_ORAN_BERRY, 2
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_SkwovetFull
	setflag FLAG_TIDE_SKWOVET_ROUTE1
	release
	end

TideQuest_EventScript_SkwovetFull::
	msgbox TideQuest_Text_SkwovetFull
	release
	end

TideQuest_EventScript_SkwovetAfter::
	msgbox TideQuest_Text_SkwovetAfter
	waitmoncry
	release
	end

TideQuest_Text_Skwovet:
	.string "SKWOVET has its cheeks full. It\n"
	.string "looks at {PLAYER}... and coughs.\p"
	.string "Out come two berries. They are\n"
	.string "only a little wet.$"

TideQuest_Text_SkwovetFull:
	.string "There is no room in the BAG.\p"
	.string "SKWOVET puts the berries back into\n"
	.string "its cheeks. Yuck.$"

TideQuest_Text_SkwovetAfter:
	.string "SKWOVET pats its round belly.$"

TideQuest_EventScript_LensCove::
	lock
	goto TideQuest_EventScript_LensFound

@ --- end of tide quests ---
