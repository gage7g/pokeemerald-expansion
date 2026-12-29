TidemarkTown_House_MapScripts::
	.byte 0

TidemarkTown_House_EventScript_Woman::
	goto TideQuest_EventScript_LetterWoman	@ tide quests
	msgbox TidemarkTown_House_Text_Woman, MSGBOX_NPC
	end

TidemarkTown_House_Text_Woman:
	.string "BROOKS grew up just down the road.\n"
	.string "He was always pulling kids out of\l"
	.string "the water, even when he was little.\p"
	.string "Now he's our GYM LEADER!$"

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_LetterWoman::
	lock
	faceplayer
	getqueststate QUEST_LOST_LETTER
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_LetterWomanDone
	goto_if_ne VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_LetterWomanWait
	msgbox TideQuest_Text_LetterAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TideQuest_EventScript_LetterWomanNo
	startquest QUEST_LOST_LETTER
	playfanfare MUS_OBTAIN_ITEM
	message TideQuest_Text_LetterTook
	waitmessage
	waitfanfare
	msgbox TideQuest_Text_LetterWhere
	release
	end

TideQuest_EventScript_LetterWomanWait::
	msgbox TideQuest_Text_LetterWhere
	release
	end

TideQuest_EventScript_LetterWomanNo::
	msgbox TideQuest_Text_LetterNo
	release
	end

TideQuest_EventScript_LetterWomanDone::
	msgbox TideQuest_Text_LetterThanks
	msgbox TidemarkTown_House_Text_Woman
	release
	end

TideQuest_Text_LetterAsk:
	.string "The mail came to the wrong house\n"
	.string "again. This letter is not for me!\p"
	.string "It only says “the purple house on\n"
	.string "the east side”. We both are!\p"
	.string "Would you take it to the right\n"
	.string "house for me?$"

TideQuest_Text_LetterTook:
	.string "{PLAYER} took the letter.\n"
	.string "It smells a little like pond.$"

TideQuest_Text_LetterWhere:
	.string "It is for the girl in the SHELL\n"
	.string "HOUSE.\p"
	.string "Go down the stairs on this side of\n"
	.string "town. You cannot miss it.$"

TideQuest_Text_LetterNo:
	.string "No? Then I will read it myself...\n"
	.string "I am joking! Mostly.$"

TideQuest_Text_LetterThanks:
	.string "She got her letter? Thank you!\n"
	.string "Now I just want my own mail back.$"

@ --- end of tide quests ---
