GloamreachTunnel_B1F_MapScripts::
	.byte 0

@ --- caves_a additions ---
GloamreachTunnel_B1F_EventScript_Jeremy::
	trainerbattle_single TRAINER_HIKER_JEREMY, GloamreachTunnel_B1F_Text_JeremyIntro, GloamreachTunnel_B1F_Text_JeremyDefeat
	msgbox GloamreachTunnel_B1F_Text_JeremyPost, MSGBOX_AUTOCLOSE
	end

GloamreachTunnel_B1F_Text_JeremyIntro:
	.string "Shh… the mushrooms are sleeping.\n"
	.string "Battle me quietly!$"

GloamreachTunnel_B1F_Text_JeremyDefeat:
	.string "I lost quietly.$"

GloamreachTunnel_B1F_Text_JeremyPost:
	.string "They glow brighter when someone\n"
	.string "walks past. Try it!$"

GloamreachTunnel_B1F_EventScript_Gardener::
	msgbox GloamreachTunnel_B1F_Text_Gardener, MSGBOX_NPC
	end

GloamreachTunnel_B1F_Text_Gardener:
	.string "Every spring I come down here to\n"
	.string "count the glowing caps.\p"
	.string "This year there are fewer. HELIX\n"
	.string "drills shake the whole hill.\p"
	.string "If the hill falls, the garden goes\n"
	.string "dark. Somebody has to stop them.$"

GloamreachTunnel_B1F_EventScript_Slab::
	msgbox GloamreachTunnel_B1F_Text_Slab, MSGBOX_SIGN
	end

GloamreachTunnel_B1F_Text_Slab:
	.string "Someone scratched a note into the\n"
	.string "stone:\p"
	.string "“Lost? Follow the light. The caps\n"
	.string "grow thick by the ladders.”$"

GloamreachTunnel_B1F_EventScript_ItemBigMushroom::
	finditem ITEM_BIG_MUSHROOM
	end

GloamreachTunnel_B1F_EventScript_ItemSuperRepel::
	finditem ITEM_SUPER_REPEL
	end

GloamreachTunnel_B1F_EventScript_ItemBigRoot::
	finditem ITEM_BIG_ROOT
	end
