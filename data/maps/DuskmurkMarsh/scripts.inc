DuskmurkMarsh_MapScripts::
	.byte 0

DuskmurkMarsh_EventScript_Sammy::
	trainerbattle_single TRAINER_BUG_CATCHER_SAMMY, DuskmurkMarsh_Text_SammyIntro, DuskmurkMarsh_Text_SammyDefeat
	msgbox DuskmurkMarsh_Text_SammyPostBattle, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_EventScript_Anthony::
	trainerbattle_single TRAINER_BUG_CATCHER_ANTHONY, DuskmurkMarsh_Text_AnthonyIntro, DuskmurkMarsh_Text_AnthonyDefeat
	msgbox DuskmurkMarsh_Text_AnthonyPostBattle, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_EventScript_ItemGreatBall::
	finditem ITEM_GREAT_BALL
	end

DuskmurkMarsh_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end

DuskmurkMarsh_Text_SammyIntro:
	.string "The marsh bugs are the toughest\n"
	.string "bugs around! Wanna see?$"

DuskmurkMarsh_Text_SammyDefeat:
	.string "Swamped!$"

DuskmurkMarsh_Text_SammyPostBattle:
	.string "My boots are full of mud...$"

DuskmurkMarsh_Text_AnthonyIntro:
	.string "You're not lost, are you? Battle me\n"
	.string "and I'll tell you the way!$"

DuskmurkMarsh_Text_AnthonyDefeat:
	.string "Oof. Okay, okay.$"

DuskmurkMarsh_Text_AnthonyPostBattle:
	.string "Head south to get back to DUSKMURK.$"
