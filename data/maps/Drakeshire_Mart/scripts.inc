Drakeshire_Mart_MapScripts::
	.byte 0

Drakeshire_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart Drakeshire_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
Drakeshire_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_DUSK_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_MAX_POTION
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_TM_EARTHQUAKE
	.2byte ITEM_TM_DRAGON_CLAW
	.2byte ITEM_TM_ICE_BEAM
	.2byte ITEM_TM_FIRE_BLAST
	.2byte ITEM_TM_BLIZZARD
	.2byte ITEM_TM_THUNDER
	.2byte ITEM_NONE
	release
	end
