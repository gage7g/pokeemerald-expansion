TidemarkPoint_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, TidemarkPoint_EventScript_LightOnLoad
	.byte 0

TidemarkPoint_EventScript_Fisher::
	goto TideQuest_EventScript_RodFisher	@ tide quests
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

@ --- gen4 additions ---
TidemarkPoint_EventScript_Calvin::
	trainerbattle_single TRAINER_YOUNGSTER_CALVIN, TidemarkPoint_Text_CalvinIntro, TidemarkPoint_Text_CalvinDefeat
	msgbox TidemarkPoint_Text_CalvinPost, MSGBOX_AUTOCLOSE
	end

TidemarkPoint_Text_CalvinIntro:
	.string "The wind up here makes my POKéMON\n"
	.string "wild! Watch out!$"

TidemarkPoint_Text_CalvinDefeat:
	.string "Blown away...$"

TidemarkPoint_Text_CalvinPost:
	.string "You beat BROOKS yet? Come up here to\n"
	.string "train first. That is what I do.$"

TidemarkPoint_EventScript_RodMan::
	lock
	faceplayer
	goto_if_set FLAG_GOT_OLD_ROD, TidemarkPoint_EventScript_RodManDone
	msgbox TidemarkPoint_Text_RodMan, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TidemarkPoint_EventScript_RodManNo
	giveitem ITEM_OLD_ROD
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_GOT_OLD_ROD
	msgbox TidemarkPoint_Text_RodManGave
	release
	end

TidemarkPoint_EventScript_RodManNo::
	msgbox TidemarkPoint_Text_RodManNo
	release
	end

TidemarkPoint_EventScript_RodManDone::
	msgbox TidemarkPoint_Text_RodManDone
	release
	end

TidemarkPoint_Text_RodMan:
	.string "You walked the whole shore just to\n"
	.string "get here? I like that!\p"
	.string "I have a spare ROD. Do you want to\n"
	.string "fish, too?$"

TidemarkPoint_Text_RodManGave:
	.string "Stand by the water and cast it out.\n"
	.string "When it bites, reel it in!$"

TidemarkPoint_Text_RodManNo:
	.string "No? Then enjoy the view.$"

TidemarkPoint_Text_RodManDone:
	.string "On clear days you can see the other\n"
	.string "islands from here.\p"
	.string "They say the guardian of the sea\n"
	.string "still sleeps out there, somewhere.$"

TidemarkPoint_EventScript_Builder::
	msgbox TidemarkPoint_Text_Builder, MSGBOX_NPC
	end

TidemarkPoint_Text_Builder:
	.string "The big storm cracked our old\n"
	.string "lighthouse from top to bottom.\p"
	.string "We built it up again, stone by\n"
	.string "stone. Isn't she pretty?\p"
	.string "Go on in! The door is never\n"
	.string "locked. That is the rule here.$"

TidemarkPoint_EventScript_BuildSign::
	msgbox TidemarkPoint_Text_BuildSign, MSGBOX_SIGN
	end

TidemarkPoint_Text_BuildSign:
	.string "TIDEMARK LIGHTHOUSE\n"
	.string "“For the one below the waves.”$"

TidemarkPoint_EventScript_PointSign::
	msgbox TidemarkPoint_Text_PointSign, MSGBOX_SIGN
	end

TidemarkPoint_Text_PointSign:
	.string "TIDEMARK POINT\n"
	.string "WEST: BEACH  SOUTH: LIGHTHOUSE$"

TidemarkPoint_EventScript_ItemIslet::
	finditem ITEM_MYSTIC_WATER
	end

@ --- lighthouse (made by dev_scripts/gen4/lighthouse.py) ---
TidemarkPoint_EventScript_LightOnLoad::
	call_if_set FLAG_0x0AF, TidemarkPoint_EventScript_LightShine
	end

TidemarkPoint_EventScript_LightShine::
	setmetatile 27, 30, 0x2AC, 0
	setmetatile 27, 31, 0x2B0, 0
	setmetatile 28, 30, 0x2AD, 0
	setmetatile 28, 31, 0x2B1, 0
	setmetatile 29, 30, 0x2AF, 0
	setmetatile 29, 31, 0x2B2, 0
	return
@ --- end of lighthouse ---

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_Clamperl::
	lock
	faceplayer
	playmoncry SPECIES_CLAMPERL, CRY_MODE_NORMAL
	goto_if_set FLAG_TIDE_SHELL_POINT, TideQuest_EventScript_ClamperlAfter
	msgbox TideQuest_Text_Clamperl
	playfanfare MUS_OBTAIN_ITEM
	message TideQuest_Text_ClamperlShell
	waitmessage
	waitfanfare
	setflag FLAG_TIDE_SHELL_POINT
	call TideQuest_EventScript_ShellFound
	release
	end

TideQuest_EventScript_ClamperlAfter::
	msgbox TideQuest_Text_ClamperlAfter
	waitmoncry
	release
	end

TideQuest_Text_Clamperl:
	.string "What a big shell! {PLAYER} picked\n"
	.string "it up...\p"
	.string "...It is a CLAMPERL! It looks very\n"
	.string "grumpy. {PLAYER} put it back.\p"
	.string "CLAMPERL thinks for a while, and\n"
	.string "pushes an old shell over.$"

TideQuest_Text_ClamperlShell:
	.string "{PLAYER} got a big striped shell\n"
	.string "from CLAMPERL!$"

TideQuest_Text_ClamperlAfter:
	.string "CLAMPERL is blowing bubbles.\p"
	.string "Please do not pick it up again.$"

TideQuest_EventScript_RodFisher::
	lock
	faceplayer
	getqueststate QUEST_TIDE_POOL_FISHING
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_RodFisherDone
	goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_RodReward
	goto_if_eq VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_RodFisherWait
	msgbox TideQuest_Text_RodFisherAsk
	startquest QUEST_TIDE_POOL_FISHING
	call_if_unset FLAG_GOT_OLD_ROD, TideQuest_EventScript_RodFisherNoRod
	release
	end

TideQuest_EventScript_RodFisherWait::
	goto_if_unset FLAG_GOT_OLD_ROD, TideQuest_EventScript_RodFisherWaitNoRod
	callnative Quest_GetRodCatches
	buffernumberstring STR_VAR_1, VAR_RESULT
	msgbox TideQuest_Text_RodFisherWait
	release
	end

TideQuest_EventScript_RodFisherWaitNoRod::
	call TideQuest_EventScript_RodFisherNoRod
	release
	end

TideQuest_EventScript_RodFisherNoRod::
	msgbox TideQuest_Text_RodFisherNoRod
	return

TideQuest_EventScript_RodFisherDone::
	msgbox TideQuest_Text_RodRewardDone
	release
	end

TideQuest_Text_RodFisherAsk:
	.string "Shh! This is the best fishing spot\n"
	.string "on the whole island.\p"
	.string "Can you keep a secret? And can you\n"
	.string "fish? Then show me!\p"
	.string "Catch 5 POKéMON with a ROD from\n"
	.string "now on, and my GOOD ROD is yours.$"

TideQuest_Text_RodFisherNoRod:
	.string "What, no ROD? The old man on the\n"
	.string "south shore has a spare one.\p"
	.string "He is on the shore below the\n"
	.string "LIGHTHOUSE, around the POINT.$"

TideQuest_Text_RodFisherWait:
	.string "Caught with a ROD so far:\n"
	.string "{STR_VAR_1} out of 5.\p"
	.string "Any spot by the sea will do.\n"
	.string "When it bites, be quick!$"

TideQuest_EventScript_RodReward::
	msgbox TideQuest_Text_RodRewardThanks
	giveitem ITEM_GOOD_ROD, 1
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_RodRewardFull
	completequest QUEST_TIDE_POOL_FISHING
	closemessage
	msgbox TideQuest_Text_RodRewardDone
	release
	end

TideQuest_EventScript_RodRewardFull::
	questready QUEST_TIDE_POOL_FISHING
	msgbox TideQuest_Text_RodRewardFull
	release
	end

TideQuest_Text_RodRewardThanks:
	.string "Five! And I only heard you fall in\n"
	.string "once. You are a natural!\p"
	.string "I am too old for the big ones.\n"
	.string "Take my GOOD ROD. Treat it well.$"

TideQuest_Text_RodRewardDone:
	.string "Bigger POKéMON bite on that ROD,\n"
	.string "so be careful with it.\p"
	.string "And not a word about this spot!$"

TideQuest_Text_RodRewardFull:
	.string "Oh, your BAG is full.\p"
	.string "Make some room and come back. I\n"
	.string "will keep it safe for you.$"

TideQuest_EventScript_LensShore::
	lock
	goto TideQuest_EventScript_LensFound

@ --- end of tide quests ---

TidemarkPoint_EventScript_ItemMegaGyaradosite::
	finditem ITEM_GYARADOSITE
	end
