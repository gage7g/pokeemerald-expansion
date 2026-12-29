DrakesPass_MapScripts::
	.byte 0

DrakesPass_EventScript_Scout::
	msgbox DrakesPass_Text_Scout, MSGBOX_NPC
	end

DrakesPass_Text_Scout:
	.string "I watch this pass for the clan.\p"
	.string "HELIX trucks can't fit through\n"
	.string "here. That's why we like it.\p"
	.string "The gold leaves start right at\n"
	.string "the east exit.$"

DrakesPass_EventScript_ItemDragonScale::
	finditem ITEM_DRAGON_SCALE
	end

