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

DrakesPass_EventScript_Naomi::
	trainerbattle_single TRAINER_COOLTRAINER_NAOMI, DrakesPass_Text_NaomiIntro, DrakesPass_Text_NaomiDefeat
	msgbox DrakesPass_Text_NaomiPost, MSGBOX_AUTOCLOSE
	end

DrakesPass_Text_NaomiIntro:
	.string "Hush. You stand before the old\n"
	.string "ones. Show respect, in battle!$"

DrakesPass_Text_NaomiDefeat:
	.string "The old ones approve of you.$"

DrakesPass_Text_NaomiPost:
	.string "VENESSA's family carved every\n"
	.string "statue in this pass by hand.\p"
	.string "It took them a hundred years.$"

DrakesPass_EventScript_George::
	trainerbattle_single TRAINER_COOLTRAINER_GEORGE, DrakesPass_Text_GeorgeIntro, DrakesPass_Text_GeorgeDefeat
	msgbox DrakesPass_Text_GeorgePost, MSGBOX_AUTOCLOSE
	end

DrakesPass_Text_GeorgeIntro:
	.string "Echo… echo… echo!\n"
	.string "Oh! A real person!$"

DrakesPass_Text_GeorgeDefeat:
	.string "Lost… lost… lost…$"

DrakesPass_Text_GeorgePost:
	.string "Shout near the water and the\n"
	.string "whole pass shouts back.$"

DrakesPass_EventScript_ItemDragonFang::
	finditem ITEM_DRAGON_FANG
	end

DrakesPass_EventScript_ItemDracoPlate::
	finditem ITEM_DRACO_PLATE
	end

DrakesPass_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

DrakesPass_EventScript_Tablet::
	msgbox DrakesPass_Text_Tablet, MSGBOX_SIGN
	end

DrakesPass_Text_Tablet:
	.string "“The sea rose against MAREA.\p"
	.string "The silver wings came down, and\n"
	.string "the dragons knelt beside them.\p"
	.string "So we keep the pass. So we keep\n"
	.string "the promise.”$"

DrakesPass_EventScript_ItemMegaDragoninite::
	finditem ITEM_DRAGONINITE
	end
