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

@ --- caves_a additions ---
RidgeHollow_EventScript_Daryl::
	trainerbattle_single TRAINER_HIKER_DARYL, RidgeHollow_Text_DarylIntro, RidgeHollow_Text_DarylDefeat
	msgbox RidgeHollow_Text_DarylPost, MSGBOX_AUTOCLOSE
	end

RidgeHollow_Text_DarylIntro:
	.string "I came for the rocks and stayed\n"
	.string "for the song!$"

RidgeHollow_Text_DarylDefeat:
	.string "That was off key…$"

RidgeHollow_Text_DarylPost:
	.string "The big crystal in the lake\n"
	.string "starts it. All the small ones\l"
	.string "sing along.$"

RidgeHollow_EventScript_Tanya::
	trainerbattle_single TRAINER_CRUSH_GIRL_TANYA, RidgeHollow_Text_TanyaIntro, RidgeHollow_Text_TanyaDefeat
	msgbox RidgeHollow_Text_TanyaPost, MSGBOX_AUTOCLOSE
	end

RidgeHollow_Text_TanyaIntro:
	.string "KOICHI trains in the dark. I\n"
	.string "train on wet stone!$"

RidgeHollow_Text_TanyaDefeat:
	.string "I slipped! That's my excuse!$"

RidgeHollow_Text_TanyaPost:
	.string "KOICHI is up on the high road.\n"
	.string "There's a ladder right behind\l"
	.string "him, if you can get past.$"

RidgeHollow_EventScript_ItemSpoon::
	finditem ITEM_TWISTED_SPOON
	end

RidgeHollow_EventScript_Sign::
	msgbox RidgeHollow_Text_Sign, MSGBOX_SIGN
	end

RidgeHollow_Text_Sign:
	.string "RIDGE HOLLOW\p"
	.string "High road: ladder to the CRYSTAL\n"
	.string "ROOM. Low road: way through.$"

RidgeHollow_EventScript_Sign2::
	msgbox RidgeHollow_Text_Sign2, MSGBOX_SIGN
	end

RidgeHollow_Text_Sign2:
	.string "RIDGE HOLLOW\p"
	.string "Please don't shout.\p"
	.string "Something might answer.$"

RidgeHollow_EventScript_Crystal::
	lockall
	playse SE_GLASS_FLUTE
	waitse
	msgbox RidgeHollow_Text_Crystal
	releaseall
	end

RidgeHollow_Text_Crystal:
	.string "You tap the great crystal.\p"
	.string "A long, clear note rolls over the\n"
	.string "lake. The small crystals hum back.\p"
	.string "For a moment it sounds like wings.$"
