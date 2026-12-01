TidemarkWoods_Cave_MapScripts::
	.byte 0

TidemarkWoods_Cave_EventScript_ItemHardStone::
	finditem ITEM_HARD_STONE
	end

TidemarkWoods_Cave_EventScript_Hiker::
	msgbox TidemarkWoods_Cave_Text_Hiker, MSGBOX_NPC
	end

TidemarkWoods_Cave_Text_Hiker:
	.string "I found this little cave by\n"
	.string "accident! Rock POKéMON love it here.$"
