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
	.string "The storms took our old lighthouse\n"
	.string "down years ago.\p"
	.string "This ground is ready for a new one.\n"
	.string "Now we only need the stones!$"

TidemarkPoint_EventScript_BuildSign::
	msgbox TidemarkPoint_Text_BuildSign, MSGBOX_SIGN
	end

TidemarkPoint_Text_BuildSign:
	.string "TIDEMARK LIGHTHOUSE\n"
	.string "A new light will stand here soon.$"

TidemarkPoint_EventScript_PointSign::
	msgbox TidemarkPoint_Text_PointSign, MSGBOX_SIGN
	end

TidemarkPoint_Text_PointSign:
	.string "TIDEMARK POINT\n"
	.string "WEST: BEACH  SOUTH: LIGHTHOUSE$"

TidemarkPoint_EventScript_ItemIslet::
	finditem ITEM_MYSTIC_WATER
	end
