LumaraCity_Mart_MapScripts::
	.byte 0

LumaraCity_Mart_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart LumaraCity_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
LumaraCity_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_QUICK_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_SUPER_REPEL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_LINKING_CORD
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_LEAF_STONE
	.2byte ITEM_MOON_STONE
	.2byte ITEM_SUN_STONE
	.2byte ITEM_TM_ICE_BEAM
	.2byte ITEM_TM_THUNDERBOLT
	.2byte ITEM_TM_FLAMETHROWER
	.2byte ITEM_TM_SHADOW_BALL
	.2byte ITEM_NONE
	release
	end
