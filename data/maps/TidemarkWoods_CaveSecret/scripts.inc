TidemarkWoods_CaveSecret_MapScripts::
	.byte 0

@ --- caves_a additions ---
TidemarkWoods_CaveSecret_EventScript_Slab::
	msgbox TidemarkWoods_CaveSecret_Text_Slab, MSGBOX_SIGN
	end

TidemarkWoods_CaveSecret_Text_Slab:
	.string "Old words, cut into the stone…\p"
	.string "“The sea stood up, black and tall.\n"
	.string "We had no wall and no shield.”\p"
	.string "“Then white wings came down\n"
	.string "between the waves and us.”$"

TidemarkWoods_CaveSecret_EventScript_Fisher::
	msgbox TidemarkWoods_CaveSecret_Text_Fisher, MSGBOX_NPC
	end

TidemarkWoods_CaveSecret_Text_Fisher:
	.string "Oh! You found my secret spot.\n"
	.string "Listen to that water…\p"
	.string "This boat carried my grandma to\n"
	.string "the isle. Now it only sleeps.\p"
	.string "She said LUGIA sings under the\n"
	.string "AZURA SEA when a storm is near.$"

TidemarkWoods_CaveSecret_EventScript_ItemSeaIncense::
	finditem ITEM_SEA_INCENSE
	end
