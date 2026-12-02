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

