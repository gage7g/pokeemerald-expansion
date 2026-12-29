SnowmeltGrotto_MapScripts::
	.byte 0

SnowmeltGrotto_EventScript_Pia::
	msgbox SnowmeltGrotto_Text_Pia, MSGBOX_NPC
	end

SnowmeltGrotto_Text_Pia:
	.string "Grandpa says each crystal is a\n"
	.string "drop of LUGIA's first song.\p"
	.string "I counted ninety. Then I lost\n"
	.string "count and started over.$"

SnowmeltGrotto_EventScript_Alexa::
	trainerbattle_single TRAINER_COOLTRAINER_ALEXA, SnowmeltGrotto_Text_AlexaIntro, SnowmeltGrotto_Text_AlexaDefeat
	msgbox SnowmeltGrotto_Text_AlexaPost, MSGBOX_AUTOCLOSE
	end

SnowmeltGrotto_Text_AlexaIntro:
	.string "Not many people find the way\n"
	.string "behind the ice fall. Impress me!$"

SnowmeltGrotto_Text_AlexaDefeat:
	.string "You climbed well. You battle\n"
	.string "even better.$"

SnowmeltGrotto_Text_AlexaPost:
	.string "The old man over there has lived\n"
	.string "in this grotto for forty winters.\p"
	.string "His fire is the warmest place\n"
	.string "on all of FRISKHOLD.$"

SnowmeltGrotto_EventScript_ItemLeftovers::
	finditem ITEM_LEFTOVERS
	end

SnowmeltGrotto_EventScript_ItemMysticWater::
	finditem ITEM_MYSTIC_WATER
	end

SnowmeltGrotto_EventScript_Hermit::
	lock
	faceplayer
	msgbox SnowmeltGrotto_Text_Hermit
	closemessage
	fadescreen FADE_TO_BLACK
	playfanfare MUS_RG_HEAL
	waitfanfare
	special HealPlayerParty
	fadescreen FADE_FROM_BLACK
	msgbox SnowmeltGrotto_Text_HermitAfter
	release
	end

SnowmeltGrotto_Text_Hermit:
	.string "Oh! A visitor. Sit by my fire.\n"
	.string "You and your POKéMON look frozen.$"

SnowmeltGrotto_Text_HermitAfter:
	.string "There. Warm to the bones.\p"
	.string "When the ice fall roars at night,\n"
	.string "it sounds just like singing.\p"
	.string "Folks say it is LUGIA. I say it\n"
	.string "is LUGIA, too.$"
