NightfallCity_Mart_MapScripts::
	.byte 0

NightfallCity_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart NightfallCity_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
NightfallCity_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_DUSK_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_ESCAPE_ROPE
	.2byte ITEM_NONE
	release
	end

@ --- noxlight rooms ---
NightfallCity_Mart_EventScript_NoxShopper::
	msgbox NightfallCity_Mart_Text_NoxShopper, MSGBOX_NPC
	end

NightfallCity_Mart_Text_NoxShopper:
	.string "The neon hums all night. You\n"
	.string "stop hearing it after a week.\p"
	.string "DUSK BALLS sell best here. In\n"
	.string "this town it's always dusk!$"
