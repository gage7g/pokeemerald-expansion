TidemarkWoods_MapScripts::
	.byte 0

TidemarkWoods_EventScript_Rick::
	trainerbattle_single TRAINER_BUG_CATCHER_RICK, TidemarkWoods_Text_RickIntro, TidemarkWoods_Text_RickDefeat
	msgbox TidemarkWoods_Text_RickPostBattle, MSGBOX_AUTOCLOSE
	end

TidemarkWoods_EventScript_Doug::
	trainerbattle_single TRAINER_BUG_CATCHER_DOUG, TidemarkWoods_Text_DougIntro, TidemarkWoods_Text_DougDefeat
	msgbox TidemarkWoods_Text_DougPostBattle, MSGBOX_AUTOCLOSE
	end

TidemarkWoods_EventScript_ItemAntidote::
	finditem ITEM_ANTIDOTE
	end

TidemarkWoods_EventScript_ItemPokeBall::
	finditem ITEM_POKE_BALL, 2
	end

TidemarkWoods_EventScript_Lass::
	msgbox TidemarkWoods_Text_Lass, MSGBOX_NPC
	end

TidemarkWoods_EventScript_Sign::
	msgbox TidemarkWoods_Text_Sign, MSGBOX_SIGN
	end

TidemarkWoods_Text_RickIntro:
	.string "Hey! You have POKéMON!\n"
	.string "Come on! Let's battle 'em!$"

TidemarkWoods_Text_RickDefeat:
	.string "No! My bugs!$"

TidemarkWoods_Text_RickPostBattle:
	.string "The woods are full of bugs. I'm\n"
	.string "going to catch every one of them!$"

TidemarkWoods_Text_DougIntro:
	.string "I've been training in these woods\n"
	.string "all week! You're going down!$"

TidemarkWoods_Text_DougDefeat:
	.string "Huh? I lost?$"

TidemarkWoods_Text_DougPostBattle:
	.string "BROOKS's WATER POKéMON are tough.\n"
	.string "Maybe I need some GRASS types...$"

TidemarkWoods_Text_Lass:
	.string "The flowers here only open on\n"
	.string "sunny days. Aren't they pretty?$"

TidemarkWoods_Text_Sign:
	.string "TIDEMARK WOODS\n"
	.string "Please don't scare the POKéMON.$"

@ --- gen4 additions ---
TidemarkWoods_EventScript_Colton::
	trainerbattle_single TRAINER_BUG_CATCHER_JAMES, TidemarkWoods_Text_ColtonIntro, TidemarkWoods_Text_ColtonDefeat
	msgbox TidemarkWoods_Text_ColtonPost, MSGBOX_AUTOCLOSE
	end

TidemarkWoods_Text_ColtonIntro:
	.string "Shh! You scared off a big one!\p"
	.string "You owe me a battle for that!$"

TidemarkWoods_Text_ColtonDefeat:
	.string "My bugs flew away again...$"

TidemarkWoods_Text_ColtonPost:
	.string "Follow this trail south and you come\n"
	.string "out at TIDEMARK POINT.$"

TidemarkWoods_EventScript_Camper::
	lock
	faceplayer
	goto_if_set FLAG_TIDEMARK_WOODS_QUEST_DONE, TidemarkWoods_EventScript_CamperDone
	checkspecies SPECIES_CUTIEFLY
	goto_if_eq VAR_RESULT, FALSE, TidemarkWoods_EventScript_CamperAsk
	msgbox TidemarkWoods_Text_CamperHasIt, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TidemarkWoods_EventScript_CamperNo
	checkitemspace ITEM_NET_BALL, 5
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	msgbox TidemarkWoods_Text_CamperThanks
	giveitem ITEM_NET_BALL, 5
	setflag FLAG_TIDEMARK_WOODS_QUEST_DONE
	completequest QUEST_WOODS_PAINTING	@ quest book
	msgbox TidemarkWoods_Text_CamperDone
	release
	end

TidemarkWoods_EventScript_CamperAsk::
	startquest QUEST_WOODS_PAINTING	@ quest book
	msgbox TidemarkWoods_Text_CamperAsk
	release
	end

TidemarkWoods_EventScript_CamperNo::
	startquest QUEST_WOODS_PAINTING	@ quest book
	msgbox TidemarkWoods_Text_CamperNo
	release
	end

TidemarkWoods_EventScript_CamperDone::
	msgbox TidemarkWoods_Text_CamperDone
	release
	end

TidemarkWoods_Text_CamperAsk:
	.string "I am painting every POKéMON in these\n"
	.string "woods. Only one page is still empty.\p"
	.string "I need a CUTIEFLY! They hide in the\n"
	.string "tall grass around here.\p"
	.string "If you catch one, please bring it\n"
	.string "along so I can paint it!$"

TidemarkWoods_Text_CamperHasIt:
	.string "Is that a CUTIEFLY with you?\n"
	.string "May I paint it? It takes a minute!$"

TidemarkWoods_Text_CamperThanks:
	.string "Hold still... and... done! Look at\n"
	.string "those tiny wings!\p"
	.string "These BALLS are great for bugs. Take\n"
	.string "them, please!$"

TidemarkWoods_Text_CamperNo:
	.string "Oh. Maybe later, then?$"

TidemarkWoods_Text_CamperDone:
	.string "The best page in my whole book!\p"
	.string "Did you find the trail behind the\n"
	.string "round boulder up north? Only someone\l"
	.string "with great STRENGTH could move it.$"

TidemarkWoods_EventScript_FallsMan::
	msgbox TidemarkWoods_Text_FallsMan, MSGBOX_NPC
	end

TidemarkWoods_Text_FallsMan:
	.string "The water comes down from the upper\n"
	.string "pond, and nobody knows from where.\p"
	.string "Climb the stairs and walk around it.\n"
	.string "People drop things up there.$"

TidemarkWoods_EventScript_PointSign::
	msgbox TidemarkWoods_Text_PointSign, MSGBOX_SIGN
	end

TidemarkWoods_Text_PointSign:
	.string "SOUTH: TIDEMARK POINT\n"
	.string "NORTH: ROUTE 1$"

TidemarkWoods_EventScript_ItemHollow::
	finditem ITEM_MIRACLE_SEED
	end

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_SkwovetWoods::
	lock
	faceplayer
	playmoncry SPECIES_SKWOVET, CRY_MODE_NORMAL
	goto_if_set FLAG_TIDE_SKWOVET_WOODS, TideQuest_EventScript_SkwovetAfter
	msgbox TideQuest_Text_Skwovet
	giveitem ITEM_ORAN_BERRY, 2
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_SkwovetFull
	setflag FLAG_TIDE_SKWOVET_WOODS
	release
	end

TideQuest_EventScript_Murkrow::
	lock
	faceplayer
	playmoncry SPECIES_MURKROW, CRY_MODE_NORMAL
	msgbox TideQuest_Text_Murkrow
	waitmoncry
	closemessage
	playse SE_FALL
	removeobject VAR_LAST_TALKED
	goto TideQuest_EventScript_LensFound

TideQuest_Text_Murkrow:
	.string "MURKROW sits on something shiny.\p"
	.string "{PLAYER} asks for it, politely.\p"
	.string "MURKROW is so surprised that it\n"
	.string "drops it and flies away!$"

@ --- end of tide quests ---
