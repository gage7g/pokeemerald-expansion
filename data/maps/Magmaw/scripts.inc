Magmaw_MapScripts::
	.byte 0

Magmaw_EventScript_Guard::
	msgbox Magmaw_Text_Guard, MSGBOX_NPC
	end

Magmaw_Text_Guard:
	.string "This island belongs to HELIX.\n"
	.string "Turn back while you still can.$"

Magmaw_EventScript_ItemFireStone::
	finditem ITEM_FIRE_STONE
	end

