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

@ --- caves_a additions ---
TidemarkWoods_Cave_EventScript_Kid::
	msgbox TidemarkWoods_Cave_Text_Kid, MSGBOX_NPC
	end

TidemarkWoods_Cave_Text_Kid:
	.string "A WOOBAT flew into the dark hole\n"
	.string "next to the waterfall!\p"
	.string "It did not come back out. I think\n"
	.string "there is another room back there.$"

TidemarkWoods_Cave_EventScript_Sign::
	msgbox TidemarkWoods_Cave_Text_Sign, MSGBOX_SIGN
	end

TidemarkWoods_Cave_Text_Sign:
	.string "TIDEMARK GROTTO\p"
	.string "“Low tide: play here.\n"
	.string "High tide: run!”$"

TidemarkWoods_Cave_EventScript_ItemPotion::
	finditem ITEM_POTION
	end

TidemarkWoods_Cave_EventScript_ItemMysticWater::
	finditem ITEM_MYSTIC_WATER
	end

TidemarkWoods_Cave_EventScript_ItemEther::
	finditem ITEM_ETHER
	end
