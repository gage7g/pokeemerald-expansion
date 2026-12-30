NewVictoryRoad_2F_MapScripts::
	.byte 0

NewVictoryRoad_2F_EventScript_Islet::
	msgbox NewVictoryRoad_2F_Text_Islet, MSGBOX_SIGN
	end

NewVictoryRoad_2F_Text_Islet:
	.string "Words are cut into the stone:\p"
	.string "“Fire below and fire above. Here\n"
	.string "the sea keeps one promise cool.”$"

NewVictoryRoad_2F_EventScript_Hint::
	msgbox NewVictoryRoad_2F_Text_Hint, MSGBOX_SIGN
	end

NewVictoryRoad_2F_Text_Hint:
	.string "WARM SPRING. Safe to swim.\n"
	.string "The LEAGUE is on the far shore.$"

NewVictoryRoad_2F_EventScript_Perry::
	trainerbattle_single TRAINER_BIRD_KEEPER_PERRY, NewVictoryRoad_2F_Text_PerryIntro, NewVictoryRoad_2F_Text_PerryDefeat
	msgbox NewVictoryRoad_2F_Text_PerryPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_2F_Text_PerryIntro:
	.string "My birds love the hot air here!\n"
	.string "Up, up, up they go!$"

NewVictoryRoad_2F_Text_PerryDefeat:
	.string "And down they come.$"

NewVictoryRoad_2F_Text_PerryPost:
	.string "Cross the spring to the north.\n"
	.string "You need a POKéMON that can SURF.$"

NewVictoryRoad_2F_EventScript_Caroline::
	trainerbattle_single TRAINER_COOLTRAINER_CAROLINE, NewVictoryRoad_2F_Text_CarolineIntro, NewVictoryRoad_2F_Text_CarolineDefeat
	msgbox NewVictoryRoad_2F_Text_CarolinePost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_2F_Text_CarolineIntro:
	.string "A warm spring inside a volcano!\n"
	.string "Swim with me, or fight me!$"

NewVictoryRoad_2F_Text_CarolineDefeat:
	.string "All washed up…$"

NewVictoryRoad_2F_Text_CarolinePost:
	.string "The water here never boils. The\n"
	.string "old people thank LUGIA for that.$"

NewVictoryRoad_2F_EventScript_Rolando::
	trainerbattle_single TRAINER_COOLTRAINER_ROLANDO, NewVictoryRoad_2F_Text_RolandoIntro, NewVictoryRoad_2F_Text_RolandoDefeat
	msgbox NewVictoryRoad_2F_Text_RolandoPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_2F_Text_RolandoIntro:
	.string "From up here I saw every step\n"
	.string "you took. I am ready for you!$"

NewVictoryRoad_2F_Text_RolandoDefeat:
	.string "You saw right through me.$"

NewVictoryRoad_2F_Text_RolandoPost:
	.string "The ladder behind me goes down to\n"
	.string "a shelf with something good on it.$"

NewVictoryRoad_2F_EventScript_ItemSplashPlate::
	finditem ITEM_SPLASH_PLATE
	end

NewVictoryRoad_2F_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

NewVictoryRoad_2F_EventScript_ItemPpMax::
	finditem ITEM_PP_MAX
	end

NewVictoryRoad_2F_EventScript_NookEmpty::
	releaseall
	end

NewVictoryRoad_2F_EventScript_NookFull::
	msgbox NewVictoryRoad_2F_Text_NookFull
	releaseall
	end

NewVictoryRoad_2F_Text_Nook:
	.string "Something glints in the dust!$"

NewVictoryRoad_2F_Text_NookFull:
	.string "Your BAG is full. You put it back.$"

NewVictoryRoad_2F_EventScript_Nook1::
	lockall
	goto_if_set FLAG_HIDE_POKEMON_TOWER_5F_CLEANSE_TAG, NewVictoryRoad_2F_EventScript_NookEmpty
	msgbox NewVictoryRoad_2F_Text_Nook
	giveitem ITEM_FULL_HEAL
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_2F_EventScript_NookFull
	setflag FLAG_HIDE_POKEMON_TOWER_5F_CLEANSE_TAG
	releaseall
	end

NewVictoryRoad_2F_EventScript_Nook2::
	lockall
	goto_if_set FLAG_HIDE_ROUTE11_AWAKENING, NewVictoryRoad_2F_EventScript_NookEmpty
	msgbox NewVictoryRoad_2F_Text_Nook
	giveitem ITEM_BIG_PEARL
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_2F_EventScript_NookFull
	setflag FLAG_HIDE_ROUTE11_AWAKENING
	releaseall
	end

NewVictoryRoad_2F_EventScript_Nook3::
	lockall
	goto_if_set FLAG_HIDE_ROUTE11_GREAT_BALL, NewVictoryRoad_2F_EventScript_NookEmpty
	msgbox NewVictoryRoad_2F_Text_Nook
	giveitem ITEM_FIRE_STONE
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_2F_EventScript_NookFull
	setflag FLAG_HIDE_ROUTE11_GREAT_BALL
	releaseall
	end

NewVictoryRoad_2F_EventScript_ItemMegaChandelurite::
	finditem ITEM_CHANDELURITE
	end
