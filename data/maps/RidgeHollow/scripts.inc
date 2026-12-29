RidgeHollow_MapScripts::
	.byte 0

RidgeHollow_EventScript_Koichi::
	trainerbattle_single TRAINER_BLACK_BELT_KOICHI, RidgeHollow_Text_KoichiIntro, RidgeHollow_Text_KoichiDefeat
	msgbox RidgeHollow_Text_KoichiPost, MSGBOX_AUTOCLOSE
	end

RidgeHollow_Text_KoichiIntro:
	.string "I train in the dark! It makes\n"
	.string "the fists brighter!$"

RidgeHollow_Text_KoichiDefeat:
	.string "I saw stars. Pretty…$"

RidgeHollow_Text_KoichiPost:
	.string "Follow the wind. It blows in\n"
	.string "from the east side.$"

RidgeHollow_EventScript_Hiker::
	msgbox RidgeHollow_Text_Hiker, MSGBOX_NPC
	end

RidgeHollow_Text_Hiker:
	.string "Hear that hum? The rock sings\n"
	.string "when the wind is right.\p"
	.string "Old folks say LUGIA's wings\n"
	.string "still echo in this mountain.\p"
	.string "There's a side room behind the\n"
	.string "cracked rock, by the way.$"

RidgeHollow_EventScript_ItemGem::
	finditem ITEM_DUSK_STONE
	end

RidgeHollow_EventScript_ItemIron::
	finditem ITEM_IRON
	end

