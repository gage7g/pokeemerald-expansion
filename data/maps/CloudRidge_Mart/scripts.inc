CloudRidge_Mart_MapScripts::
	.byte 0

CloudRidge_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart CloudRidge_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
CloudRidge_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_TIMER_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_METAL_COAT
	.2byte ITEM_DRAGON_SCALE
	.2byte ITEM_KINGS_ROCK
	.2byte ITEM_UPGRADE
	.2byte ITEM_DUBIOUS_DISC
	.2byte ITEM_TM_PSYCHIC
	.2byte ITEM_TM_SLUDGE_BOMB
	.2byte ITEM_TM_SHADOW_BALL
	.2byte ITEM_TM_TAUNT
	.2byte ITEM_NONE
	release
	end
