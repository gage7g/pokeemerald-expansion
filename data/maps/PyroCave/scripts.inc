PyroCave_MapScripts::
	.byte 0

PyroCave_EventScript_ItemCharcoal::
	finditem ITEM_CHARCOAL
	end

PyroCave_EventScript_ItemMagmarizer::
	finditem ITEM_MAGMARIZER
	end

PyroCave_EventScript_Trent::
	trainerbattle_single TRAINER_HIKER_TRENT, PyroCave_Text_TrentIntro, PyroCave_Text_TrentDefeat
	msgbox PyroCave_Text_TrentPost, MSGBOX_AUTOCLOSE
	end

PyroCave_Text_TrentIntro:
	.string "It's hot enough to cook an egg\n"
	.string "in here! Let's battle!$"

PyroCave_Text_TrentDefeat:
	.string "I'm melting…$"

PyroCave_Text_TrentPost:
	.string "The rock glows deeper in.\n"
	.string "Don't touch it!$"

@ --- cave b additions ---
PyroCave_EventScript_Leroy::
	trainerbattle_single TRAINER_COOLTRAINER_LEROY, PyroCave_Text_LeroyIntro, PyroCave_Text_LeroyDefeat
	msgbox PyroCave_Text_LeroyPost, MSGBOX_AUTOCLOSE
	end

PyroCave_Text_LeroyIntro:
	.string "I come here to sweat. My team\n"
	.string "comes here to win!$"

PyroCave_Text_LeroyDefeat:
	.string "We ran out of steam.$"

PyroCave_Text_LeroyPost:
	.string "Lava only looks slow.\p"
	.string "The mountain has been growling\n"
	.string "louder since HELIX moved in.$"

PyroCave_EventScript_Digger::
	msgbox PyroCave_Text_Digger, MSGBOX_NPC
	end

PyroCave_Text_Digger:
	.string "HELIX paid us to dig straight\n"
	.string "down. Then we heard a voice in\l"
	.string "the rock, and we quit.\p"
	.string "It said just one word: “More.”$"

PyroCave_EventScript_ItemFireStone::
	finditem ITEM_FIRE_STONE
	end

PyroCave_EventScript_ItemMaxPotion::
	finditem ITEM_MAX_POTION
	end

PyroCave_EventScript_Rig::
	msgbox PyroCave_Text_Rig, MSGBOX_SIGN
	end

PyroCave_Text_Rig:
	.string "A HELIX drilling rig. The meter\n"
	.string "is stuck on 1200 meters.$"
