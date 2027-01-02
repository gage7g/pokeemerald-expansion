CloudRidge_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SH_CloudRidge_OnFrame	@ capture
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, SH_CloudRidge_OnWarp	@ capture
	.byte 0

CloudRidge_EventScript_TownSign::
	msgbox CloudRidge_Text_TownSign, MSGBOX_SIGN
	end

CloudRidge_Text_TownSign:
	.string "CLOUD RIDGE\n"
	.string "The town above the clouds.$"

CloudRidge_EventScript_GymSign::
	msgbox CloudRidge_Text_GymSign, MSGBOX_SIGN
	end

CloudRidge_Text_GymSign:
	.string "CLOUD RIDGE POKéMON GYM\n"
	.string "LEADER: TOBIAS\l"
	.string "Still mind, strong fist!$"

CloudRidge_EventScript_Elder::
	msgbox CloudRidge_Text_Elder, MSGBOX_NPC
	end

CloudRidge_Text_Elder:
	.string "On clear days you can see every\n"
	.string "island from up here.\p"
	.string "Long ago LUGIA flew over this\n"
	.string "ridge to drive back the storm.$"

CloudRidge_EventScript_Student::
	msgbox CloudRidge_Text_Student, MSGBOX_NPC
	end

CloudRidge_Text_Student:
	.string "Hyah! TOBIAS says to train the\n"
	.string "mind before the body!$"

CloudRidge_EventScript_Girl::
	msgbox CloudRidge_Text_Girl, MSGBOX_NPC
	end

CloudRidge_Text_Girl:
	.string "The fog rolls in every morning.\n"
	.string "It's like living in the sky!$"

@ --- gen4 additions ---
CloudRidge_EventScript_Machoke::
	msgbox CloudRidge_Text_Machoke, MSGBOX_NPC
	end

CloudRidge_Text_Machoke:
	.string "MACHOKE: Choke! Choke!\p"
	.string "(It's holding a boulder up\n"
	.string "with one hand.)$"

CloudRidge_EventScript_Mother::
	msgbox CloudRidge_Text_Mother, MSGBOX_NPC
	end

CloudRidge_Text_Mother:
	.string "The HELIX men came up here with\n"
	.string "a big offer for the shrine.\p"
	.string "TOBIAS sent them back down the\n"
	.string "stairs. Quickly.$"

CloudRidge_EventScript_Boy::
	msgbox CloudRidge_Text_Boy, MSGBOX_NPC
	end

CloudRidge_Text_Boy:
	.string "When the fog is thick I hear\n"
	.string "a deep, low song.\p"
	.string "Mom says it's just the wind.$"

CloudRidge_EventScript_Hiker::
	msgbox CloudRidge_Text_Hiker, MSGBOX_NPC
	end

CloudRidge_Text_Hiker:
	.string "Phew! Made it! My legs feel\n"
	.string "like jelly.\p"
	.string "The shrine is on the top level,\n"
	.string "past the bridge stairs.$"

CloudRidge_EventScript_Gardener::
	msgbox CloudRidge_Text_Gardener, MSGBOX_NPC
	end

CloudRidge_Text_Gardener:
	.string "Cloud water makes the sweetest\n"
	.string "berries. That's my secret!$"

CloudRidge_EventScript_Surveyor::
	msgbox CloudRidge_Text_Surveyor, MSGBOX_NPC
	end

CloudRidge_Text_Surveyor:
	.string "I study storms. Look at this\n"
	.string "chart.\p"
	.string "Every storm in MAREA used to\n"
	.string "turn away right above here.\p"
	.string "Last month, one didn't.$"

CloudRidge_EventScript_Board::
	msgbox CloudRidge_Text_Board, MSGBOX_SIGN
	end

CloudRidge_Text_Board:
	.string "CLOUD RIDGE MARKET SQUARE\p"
	.string "UP THE STAIRS: homes, dojo\n"
	.string "TOP LEVEL, EAST: shrine$"

CloudRidge_EventScript_EmptyHouse::
	msgbox CloudRidge_Text_EmptyHouse, MSGBOX_SIGN
	end

CloudRidge_Text_EmptyHouse:
	.string "It's locked. A note says:\n"
	.string "“Gone to work in LUMARA.”$"

CloudRidge_EventScript_Tablet1::
	msgbox CloudRidge_Text_Tablet1, MSGBOX_SIGN
	end

CloudRidge_Text_Tablet1:
	.string "THE SHRINE OF THE SEA GUARDIAN\p"
	.string "“When the sky fell burning into\n"
	.string "the sea, the waves rose up to\l"
	.string "swallow MAREA.”$"

CloudRidge_EventScript_Tablet2::
	msgbox CloudRidge_Text_Tablet2, MSGBOX_SIGN
	end

CloudRidge_Text_Tablet2:
	.string "“From the deep came LUGIA.\n"
	.string "Its wings held back the wall of\l"
	.string "water for forty days.”$"

CloudRidge_EventScript_Tablet3::
	msgbox CloudRidge_Text_Tablet3, MSGBOX_SIGN
	end

CloudRidge_Text_Tablet3:
	.string "“The thing from the sky slept.\n"
	.string "LUGIA returned to the deep.\p"
	.string "Keep the bell and the sea calm,\n"
	.string "or both will wake.”$"

CloudRidge_EventScript_Keeper::
	lock
	faceplayer
	goto_if_set FLAG_SH_LUGIA_WAITS, SH_CloudRidge_EventScript_LugiaWaits	@ capture
	goto_if_set FLAG_CLOUD_RIDGE_OFFERING, CloudRidge_EventScript_KeeperDone
	checkitem ITEM_BIG_PEARL
	goto_if_eq VAR_RESULT, TRUE, CloudRidge_EventScript_KeeperGive
	msgbox CloudRidge_Text_KeeperAsk
	startquest QUEST_SHRINE_OFFERING	@ quest book
	release
	end

CloudRidge_EventScript_KeeperGive::
	msgbox CloudRidge_Text_KeeperGive
	checkitemspace ITEM_MYSTIC_WATER
	goto_if_eq VAR_RESULT, FALSE, CloudRidge_EventScript_KeeperFull
	removeitem ITEM_BIG_PEARL
	giveitem ITEM_MYSTIC_WATER
	setflag FLAG_CLOUD_RIDGE_OFFERING
	completequest QUEST_SHRINE_OFFERING	@ quest book
	release
	end

CloudRidge_EventScript_KeeperFull::
	startquest QUEST_SHRINE_OFFERING	@ quest book
	msgbox CloudRidge_Text_KeeperFull
	release
	end

CloudRidge_EventScript_KeeperDone::
	msgbox CloudRidge_Text_KeeperDone
	release
	end

CloudRidge_Text_KeeperAsk:
	.string "I keep the shrine of LUGIA.\p"
	.string "We used to offer it a BIG PEARL\n"
	.string "every spring.\p"
	.string "HELIX buys them all now. If you\n"
	.string "find one in the sand or by a\l"
	.string "lake, please bring it here.$"

CloudRidge_Text_KeeperGive:
	.string "A BIG PEARL! It still smells\n"
	.string "of the sea.\p"
	.string "LUGIA, watch over this child…\p"
	.string "Here. This was blessed at the\n"
	.string "shrine long ago.$"

CloudRidge_Text_KeeperFull:
	.string "Your BAG is full. Make some\n"
	.string "room first.$"

CloudRidge_Text_KeeperDone:
	.string "Listen… The low song is back.\n"
	.string "It hasn't sung in years.$"

CloudRidge_EventScript_Vendor::
	lock
	faceplayer
	msgbox CloudRidge_Text_Vendor
	pokemart CloudRidge_VendorItems
	msgbox CloudRidge_Text_VendorBye
	release
	end

	.align 2
CloudRidge_VendorItems::
	.2byte ITEM_FRESH_WATER
	.2byte ITEM_SODA_POP
	.2byte ITEM_LEMONADE
	.2byte ITEM_MOOMOO_MILK
	.2byte ITEM_ENERGY_POWDER
	.2byte ITEM_HEAL_POWDER
	.2byte ITEM_REVIVAL_HERB
	.2byte ITEM_NONE
	release
	end

CloudRidge_Text_Vendor:
	.string "Mountain herbs! Cold milk!\n"
	.string "Bitter, but good for you!$"

CloudRidge_Text_VendorBye:
	.string "Mind the stairs going down!$"

CloudRidge_EventScript_Hideki::
	trainerbattle_single TRAINER_BLACK_BELT_HIDEKI, CloudRidge_Text_HidekiIntro, CloudRidge_Text_HidekiDefeat
	msgbox CloudRidge_Text_HidekiPost, MSGBOX_AUTOCLOSE
	end

CloudRidge_Text_HidekiIntro:
	.string "The yard is my classroom!\n"
	.string "Lesson one: ME!$"

CloudRidge_Text_HidekiDefeat:
	.string "Class dismissed…$"

CloudRidge_Text_HidekiPost:
	.string "TOBIAS makes us carry these\n"
	.string "boulders. For breakfast.$"

CloudRidge_EventScript_ItemWoods::
	finditem ITEM_FULL_RESTORE
	end

CloudRidge_EventScript_ItemDojo::
	finditem ITEM_BLACK_BELT
	end
