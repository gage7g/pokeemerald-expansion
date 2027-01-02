DuneScar_Mart_MapScripts::
	.byte 0

DuneScar_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart DuneScar_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
DuneScar_Mart_Items::
	.2byte ITEM_GREAT_BALL
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_SUPER_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_TM_DIG
	.2byte ITEM_TM_FACADE
	.2byte ITEM_TM_BULK_UP
	.2byte ITEM_TM_CALM_MIND
	.2byte ITEM_NONE
	release
	end
