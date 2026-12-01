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
