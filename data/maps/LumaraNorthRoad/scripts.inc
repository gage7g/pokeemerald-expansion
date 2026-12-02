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

