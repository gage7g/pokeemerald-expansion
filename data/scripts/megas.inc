@ Made by dev_scripts/gen4/megas.py. Do not edit: change the script and run it.
@ Mega Bracelet, Mega Stones as gifts, and the stone carver's shop.
.if IS_FRLG
SH_EventScript_MegaReturn::
	return

@ After gym 4. Each part is only given once; talk to Apollo again if the BAG was full.
SH_EventScript_MegaApollo::
	checkitem ITEM_MEGA_RING
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_MegaApolloStone
	msgbox SH_Text_MegaRing
	giveitem ITEM_MEGA_RING
	msgbox SH_Text_MegaHow
SH_EventScript_MegaApolloStone::
	goto_if_set FLAG_GOT_CAMERUPTITE, SH_EventScript_MegaReturn
	msgbox SH_Text_MegaApolloStone
	giveitem ITEM_CAMERUPTITE
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_MegaReturn
	setflag FLAG_GOT_CAMERUPTITE
	return

SH_Text_MegaRing:
	.string "APOLLO: You saw my CAMERUPT change\n"
	.string "in the middle of the battle.\p"
	.string "That is MEGA EVOLUTION. I studied\n"
	.string "it for years.\p"
	.string "My bracelet and its stone answer\n"
	.string "each other.\p"
	.string "I made two bracelets. The second\n"
	.string "one never had an owner. Until now.$"

SH_Text_MegaHow:
	.string "APOLLO: Let a POKéMON hold the\n"
	.string "MEGA STONE made for its kind.\p"
	.string "In battle, press START before you\n"
	.string "pick a move. Once per battle.\p"
	.string "It lasts until the battle ends.$"

SH_Text_MegaApolloStone:
	.string "APOLLO: And a stone to begin with.\n"
	.string "A NUMEL from HOLLOWED CANYON grows\l"
	.string "into a fine CAMERUPT.$"

SH_EventScript_MegaRoyce::
	goto_if_set FLAG_GOT_RAICHUNITE_Y, SH_EventScript_MegaReturn
	msgbox SH_Text_MegaRoyce
	giveitem ITEM_RAICHUNITE_Y
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_MegaReturn
	setflag FLAG_GOT_RAICHUNITE_Y
	return

SH_Text_MegaRoyce:
	.string "ROYCE: Hey, nice bracelet! Then\n"
	.string "this is for you.\p"
	.string "It zaps me every time I touch it.\n"
	.string "A RAICHU will love it!$"

SH_EventScript_MegaTobias::
	goto_if_set FLAG_GOT_HAWLUCHANITE, SH_EventScript_MegaReturn
	msgbox SH_Text_MegaTobias
	giveitem ITEM_HAWLUCHANITE
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_MegaReturn
	setflag FLAG_GOT_HAWLUCHANITE
	return

SH_Text_MegaTobias:
	.string "TOBIAS: A HAWLUCHA left this stone\n"
	.string "at my door. It lives on the road\l"
	.string "below.\p"
	.string "Mind, body, and wings. Take it.$"

SH_EventScript_MegaVenessa::
	goto_if_set FLAG_GOT_GARCHOMPITE_Z, SH_EventScript_MegaReturn
	msgbox SH_Text_MegaVenessa
	giveitem ITEM_GARCHOMPITE_Z
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_MegaReturn
	setflag FLAG_GOT_GARCHOMPITE_Z
	return

SH_Text_MegaVenessa:
	.string "VENESSA: My family has two of these\n"
	.string "stones. One is on my GARCHOMP.\p"
	.string "The other is for a TRAINER the\n"
	.string "dragons respect.\p"
	.string "Raise a GIBLE with care.$"

@ Lumara pier, the first time you walk up from the ferry.
SH_EventScript_PierAlmondTrigger::
	setvar VAR_TEMP_E, 1
	goto_if_set FLAG_GOT_STARTER_STONE, SH_EventScript_PierEnd
	goto_if_unset FLAG_BADGE04_GET, SH_EventScript_PierEnd
	lockall
	playse SE_PIN
	applymovement LOCALID_LUMARA_PIER_ALMOND, Common_Movement_ExclamationMark
	waitmovement 0
	getplayerxy VAR_TEMP_D, VAR_TEMP_F
	call_if_eq VAR_TEMP_D, 47, SH_EventScript_PierWalk47
	call_if_eq VAR_TEMP_D, 49, SH_EventScript_PierWalk49
	call_if_eq VAR_TEMP_D, 50, SH_EventScript_PierWalk50
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	goto SH_EventScript_PierGive

SH_EventScript_PierEnd::
	end

SH_EventScript_PierWalk47::
	applymovement LOCALID_LUMARA_PIER_ALMOND, SH_Movement_PierWalk47
	waitmovement 0
	return

SH_EventScript_PierWalk49::
	applymovement LOCALID_LUMARA_PIER_ALMOND, SH_Movement_PierWalk49
	waitmovement 0
	return

SH_EventScript_PierWalk50::
	applymovement LOCALID_LUMARA_PIER_ALMOND, SH_Movement_PierWalk50
	waitmovement 0
	return

SH_Movement_PierWalk47:
	walk_left
	walk_in_place_faster_down
	step_end

SH_Movement_PierWalk49:
	walk_right
	walk_in_place_faster_down
	step_end

SH_Movement_PierWalk50:
	walk_right
	walk_right
	walk_in_place_faster_down
	step_end

SH_EventScript_PierAlmond::
	lockall
	faceplayer
	goto SH_EventScript_PierGive

SH_EventScript_PierGive::
	call SH_EventScript_StarterStone
	bufferspeciesname STR_VAR_1, VAR_TEMP_F
	msgbox SH_Text_PierAlmond
	giveitem VAR_TEMP_D
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_PierFull
	setflag FLAG_GOT_STARTER_STONE
	call_if_unset FLAG_GOT_CAMERUPTITE, SH_EventScript_PierNoRing
	call SH_EventScript_StarterStone
	bufferspeciesname STR_VAR_1, VAR_TEMP_F
	msgbox SH_Text_PierAlmondBye
	closemessage
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject LOCALID_LUMARA_PIER_ALMOND
	fadescreenswapbuffers FADE_FROM_BLACK
	releaseall
	end

SH_EventScript_PierFull::
	msgbox SH_Text_PierFull
	closemessage
	releaseall
	end

@ Only if you left Apollo without his gift (full BAG).
SH_EventScript_PierNoRing::
	msgbox SH_Text_PierNoRing
	return

@ -> VAR_TEMP_D = the stone, VAR_TEMP_F = the last form of your starter (include/constants/starters.h)
SH_EventScript_StarterStone::
	goto_if_eq VAR_STARTER_MON, 1, SH_EventScript_StarterStoneFire
	goto_if_eq VAR_STARTER_MON, 2, SH_EventScript_StarterStoneWater
	setvar VAR_TEMP_D, STARTER_GRASS_STONE
	setvar VAR_TEMP_F, STARTER_GRASS_FINAL
	return

SH_EventScript_StarterStoneFire::
	setvar VAR_TEMP_D, STARTER_FIRE_STONE
	setvar VAR_TEMP_F, STARTER_FIRE_FINAL
	return

SH_EventScript_StarterStoneWater::
	setvar VAR_TEMP_D, STARTER_WATER_STONE
	setvar VAR_TEMP_F, STARTER_WATER_FINAL
	return

SH_Text_PierAlmond:
	.string "ALMOND: {PLAYER}! Over here!\p"
	.string "I took the early ferry. APOLLO told\n"
	.string "me about your new bracelet.\p"
	.string "So I opened my oldest drawer. This\n"
	.string "stone was in it, warm as toast.\p"
	.string "It belongs to {STR_VAR_1}.$"

SH_Text_PierAlmondBye:
	.string "ALMOND: The partner you chose in my\n"
	.string "lab, and its own stone. Ha!\p"
	.string "Let {STR_VAR_1} hold it, and\n"
	.string "press START in battle.\p"
	.string "Now, my ferry leaves. Eat something\n"
	.string "green today!$"

SH_Text_PierNoRing:
	.string "ALMOND: No bracelet yet? Go back to\n"
	.string "APOLLO. He has something for you.$"

SH_Text_PierFull:
	.string "ALMOND: Your BAG is full! Make some\n"
	.string "room. I'll wait right here.$"

@ The stone carver in Cloud Ridge: a small shop. After the prison he also has the stones of the four partners.
SH_EventScript_Carver::
	lock
	faceplayer
	goto_if_ge VAR_SH_STORY, SH_ST_DONE, SH_EventScript_CarverAfter
	message SH_Text_Carver
	waitmessage
	pokemart SH_Carver_Items
	msgbox SH_Text_CarverBye
	release
	end

SH_EventScript_CarverAfter::
	goto_if_set FLAG_GOT_PARTNER_STONE, SH_EventScript_CarverShop
	goto_if_eq VAR_SH_PARTNER, 0, SH_EventScript_CarverShop
	call SH_EventScript_PartnerStone
	bufferspeciesname STR_VAR_1, VAR_TEMP_F
	msgbox SH_Text_CarverPartner
	giveitem VAR_TEMP_D
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_CarverFull
	setflag FLAG_GOT_PARTNER_STONE
SH_EventScript_CarverShop::
	message SH_Text_CarverShop
	waitmessage
	pokemart SH_Carver_ItemsAfter
	msgbox SH_Text_CarverBye
	release
	end

SH_EventScript_CarverFull::
	msgbox SH_Text_CarverFull
	release
	end

SH_EventScript_PartnerStone::
	goto_if_eq VAR_SH_PARTNER, 2, SH_EventScript_PartnerStone2
	goto_if_eq VAR_SH_PARTNER, 3, SH_EventScript_PartnerStone3
	goto_if_eq VAR_SH_PARTNER, 4, SH_EventScript_PartnerStone4
	setvar VAR_TEMP_D, ITEM_AGGRONITE
	setvar VAR_TEMP_F, SPECIES_AGGRON
	return

SH_EventScript_PartnerStone2::
	setvar VAR_TEMP_D, ITEM_LUCARIONITE
	setvar VAR_TEMP_F, SPECIES_LUCARIO
	return

SH_EventScript_PartnerStone3::
	setvar VAR_TEMP_D, ITEM_TYRANITARITE
	setvar VAR_TEMP_F, SPECIES_TYRANITAR
	return

SH_EventScript_PartnerStone4::
	setvar VAR_TEMP_D, ITEM_MEDICHAMITE
	setvar VAR_TEMP_F, SPECIES_MEDICHAM
	return

	.align 2
SH_Carver_Items::
	.2byte ITEM_RAICHUNITE_X
	.2byte ITEM_CRABOMINITE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_ICE_STONE
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_LEAF_STONE
	.2byte ITEM_NONE
	release
	end

	.align 2
SH_Carver_ItemsAfter::
	.2byte ITEM_RAICHUNITE_X
	.2byte ITEM_CRABOMINITE
	.2byte ITEM_AGGRONITE
	.2byte ITEM_LUCARIONITE
	.2byte ITEM_TYRANITARITE
	.2byte ITEM_MEDICHAMITE
	.2byte ITEM_THUNDER_STONE
	.2byte ITEM_ICE_STONE
	.2byte ITEM_FIRE_STONE
	.2byte ITEM_WATER_STONE
	.2byte ITEM_LEAF_STONE
	.2byte ITEM_NONE
	release
	end

SH_Text_Carver:
	.string "I carve stones from the ridge.\n"
	.string "Some of them hum. Have a look.$"

SH_Text_CarverBye:
	.string "Listen to a stone before you\n"
	.string "polish it.$"

SH_Text_CarverPartner:
	.string "You came back from that island.\n"
	.string "You and that quiet friend.\p"
	.string "HELIX kept four of my stones locked\n"
	.string "up. I took them home in the rain.\p"
	.string "This one hums when you walk in. It\n"
	.string "is for {STR_VAR_1}. No charge.$"

SH_Text_CarverShop:
	.string "HELIX's four stones are here too.\n"
	.string "Better in your BAG than in theirs.$"

SH_Text_CarverFull:
	.string "Your BAG is full. The stone can\n"
	.string "wait. Stones are good at that.$"
.endif @ IS_FRLG
