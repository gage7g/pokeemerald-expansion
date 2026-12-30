LumaraNorthRoad_MapScripts::
	.byte 0

LumaraNorthRoad_EventScript_Sign::
	msgbox LumaraNorthRoad_Text_Sign, MSGBOX_SIGN
	end

LumaraNorthRoad_Text_Sign:
	.string "LUMARA NORTH ROAD\n"
	.string "LUMARA CITY - CLOUD RIDGE$"

LumaraNorthRoad_EventScript_ItemMaxEther::
	finditem ITEM_MAX_ETHER
	end

LumaraNorthRoad_EventScript_Clark::
	trainerbattle_single TRAINER_HIKER_CLARK, LumaraNorthRoad_Text_ClarkIntro, LumaraNorthRoad_Text_ClarkDefeat
	msgbox LumaraNorthRoad_Text_ClarkPost, MSGBOX_AUTOCLOSE
	end

LumaraNorthRoad_Text_ClarkIntro:
	.string "The air gets thin up here!\n"
	.string "Let's see your stamina!$"

LumaraNorthRoad_Text_ClarkDefeat:
	.string "Out of breath…$"

LumaraNorthRoad_Text_ClarkPost:
	.string "CLOUD RIDGE sits right\n"
	.string "above the clouds.$"

LumaraNorthRoad_EventScript_Jared::
	trainerbattle_single TRAINER_BIKER_JARED, LumaraNorthRoad_Text_JaredIntro, LumaraNorthRoad_Text_JaredDefeat
	msgbox LumaraNorthRoad_Text_JaredPost, MSGBOX_AUTOCLOSE
	end

LumaraNorthRoad_Text_JaredIntro:
	.string "This hill is my racetrack!$"

LumaraNorthRoad_Text_JaredDefeat:
	.string "Crashed and burned!$"

LumaraNorthRoad_Text_JaredPost:
	.string "The stairs are the only way\n"
	.string "up past the ledge.$"

LumaraNorthRoad_EventScript_Cameron::
	trainerbattle_single TRAINER_PSYCHIC_CAMERON, LumaraNorthRoad_Text_CameronIntro, LumaraNorthRoad_Text_CameronDefeat
	msgbox LumaraNorthRoad_Text_CameronPost, MSGBOX_AUTOCLOSE
	end

LumaraNorthRoad_Text_CameronIntro:
	.string "I foresaw you coming.\n"
	.string "And losing.$"

LumaraNorthRoad_Text_CameronDefeat:
	.string "My vision was wrong!$"

LumaraNorthRoad_Text_CameronPost:
	.string "TOBIAS trains mind and body\n"
	.string "at the old dojo.$"

@ --- gen4 additions ---
LumaraNorthRoad_EventScript_Fisher::
	msgbox LumaraNorthRoad_Text_Fisher, MSGBOX_NPC
	end

LumaraNorthRoad_Text_Fisher:
	.string "Three waterfalls feed this\n"
	.string "lake. Coldest water in MAREA!\p"
	.string "There's a little island out\n"
	.string "there. You'd have to SURF.$"

LumaraNorthRoad_EventScript_Picnicker::
	msgbox LumaraNorthRoad_Text_Picnicker, MSGBOX_NPC
	end

LumaraNorthRoad_Text_Picnicker:
	.string "I walked all the way up here\n"
	.string "just to eat lunch.\p"
	.string "Worth it! You can almost see\n"
	.string "the HELIX tower from here.\p"
	.string "…Okay, that part spoils it.$"

LumaraNorthRoad_EventScript_CaveHiker::
	msgbox LumaraNorthRoad_Text_CaveHiker, MSGBOX_NPC
	end

LumaraNorthRoad_Text_CaveHiker:
	.string "That cave is RIDGE HOLLOW.\p"
	.string "It goes under the river and\n"
	.string "comes out high on the east\l"
	.string "side. Bring a light heart!$"

LumaraNorthRoad_EventScript_NookCamper::
	msgbox LumaraNorthRoad_Text_NookCamper, MSGBOX_NPC
	end

LumaraNorthRoad_Text_NookCamper:
	.string "You came through the hollow?\n"
	.string "Nice! Nobody finds this spot.\p"
	.string "Hop down the ledge when you\n"
	.string "want to go back.$"

LumaraNorthRoad_EventScript_Machop::
	lock
	faceplayer
	playmoncry SPECIES_MACHOP, CRY_MODE_NORMAL
	msgbox LumaraNorthRoad_Text_Machop
	waitmoncry
	release
	end

LumaraNorthRoad_Text_Machop:
	.string "MACHOP: Chop! Chop!\p"
	.string "(It's practicing on a stump.)$"

LumaraNorthRoad_EventScript_TopSign::
	msgbox LumaraNorthRoad_Text_TopSign, MSGBOX_SIGN
	end

LumaraNorthRoad_Text_TopSign:
	.string "NORTH - CLOUD RIDGE\n"
	.string "Mind the fog on the stairs!$"

LumaraNorthRoad_EventScript_HollowSign::
	msgbox LumaraNorthRoad_Text_HollowSign, MSGBOX_SIGN
	end

LumaraNorthRoad_Text_HollowSign:
	.string "RIDGE HOLLOW\n"
	.string "An old tunnel under the river.$"

LumaraNorthRoad_EventScript_Aaron::
	trainerbattle_single TRAINER_BLACK_BELT_AARON, LumaraNorthRoad_Text_AaronIntro, LumaraNorthRoad_Text_AaronDefeat
	msgbox LumaraNorthRoad_Text_AaronPost, MSGBOX_AUTOCLOSE
	end

LumaraNorthRoad_Text_AaronIntro:
	.string "I run these stairs a hundred\n"
	.string "times a day! Now you!$"

LumaraNorthRoad_Text_AaronDefeat:
	.string "My legs gave out first!$"

LumaraNorthRoad_Text_AaronPost:
	.string "The dojo is right past the\n"
	.string "trees. Bow before you enter.$"

LumaraNorthRoad_EventScript_ItemPocket::
	finditem ITEM_DAWN_STONE
	end

LumaraNorthRoad_EventScript_ItemNook::
	finditem ITEM_RARE_CANDY
	end

LumaraNorthRoad_EventScript_ItemIslet::
	finditem ITEM_CALCIUM
	end

LumaraNorthRoad_EventScript_ItemMegaStaraptite::
	finditem ITEM_STARAPTITE
	end
