DuneScar_MapScripts::
	.byte 0

DuneScar_EventScript_TownSign::
	msgbox DuneScar_Text_TownSign, MSGBOX_SIGN
	end

DuneScar_EventScript_GymSign::
	msgbox DuneScar_Text_GymSign, MSGBOX_SIGN
	end

DuneScar_EventScript_OldWoman::
	msgbox DuneScar_Text_OldWoman, MSGBOX_NPC
	end

DuneScar_EventScript_Kid::
	msgbox DuneScar_Text_Kid, MSGBOX_NPC
	end

DuneScar_EventScript_Sailor::
	msgbox DuneScar_Text_Sailor, MSGBOX_NPC
	end

DuneScar_EventScript_Hiker::
	msgbox DuneScar_Text_Hiker, MSGBOX_NPC
	end

DuneScar_Text_TownSign:
	.string "DUNE SCAR\n"
	.string "The oasis at the edge of the sands.$"

DuneScar_Text_GymSign:
	.string "DUNE SCAR POKéMON GYM\n"
	.string "LEADER: APOLLO\l"
	.string "The master of scorching sand!$"

DuneScar_Text_OldWoman:
	.string "This oasis has never dried up,\n"
	.string "not once in a thousand years.\p"
	.string "They say the old AEGIS RUINS\n"
	.string "guard the water somehow.$"

DuneScar_Text_Kid:
	.string "Our GYM is inside the big rock!\n"
	.string "It's so cool in there. And hot!$"

DuneScar_Text_Sailor:
	.string "The ferry's in the harbor. It's\n"
	.string "the only shade on the beach!$"

DuneScar_Text_Hiker:
	.string "The desert's that way. Stay on\n"
	.string "the path or you'll walk in circles.$"

@ --- gen4 additions ---
DuneScar_EventScript_DrinkSeller::
	lock
	faceplayer
	msgbox DuneScar_Text_DrinkSeller
	pokemart DuneScar_DrinkSeller_Items
	msgbox gText_PleaseComeAgain
	release
	end

DuneScar_Text_DrinkSeller:
	.string "Cold drinks, straight from the\n"
	.string "oasis! The desert is no place to\l"
	.string "go thirsty.$"

	.align 2
DuneScar_DrinkSeller_Items::
	.2byte ITEM_FRESH_WATER
	.2byte ITEM_SODA_POP
	.2byte ITEM_LEMONADE
	.2byte ITEM_ENERGY_ROOT
	.2byte ITEM_HEAL_POWDER
	.2byte ITEM_NONE
	release
	end

DuneScar_EventScript_CurioSeller::
	lock
	faceplayer
	msgbox DuneScar_Text_CurioSeller
	pokemart DuneScar_CurioSeller_Items
	msgbox gText_PleaseComeAgain
	release
	end

DuneScar_Text_CurioSeller:
	.string "Curios! Trinkets! All dug out of\n"
	.string "the sand by these two hands!$"

	.align 2
DuneScar_CurioSeller_Items::
	.2byte ITEM_HEAT_ROCK
	.2byte ITEM_SMOOTH_ROCK
	.2byte ITEM_HARD_STONE
	.2byte ITEM_CHARCOAL
	.2byte ITEM_DUSK_BALL
	.2byte ITEM_QUICK_BALL
	.2byte ITEM_NONE
	release
	end

DuneScar_EventScript_Girl::
	msgbox DuneScar_Text_Girl, MSGBOX_NPC
	end

DuneScar_Text_Girl:
	.string "There is a little island in the\n"
	.string "middle of the oasis.\p"
	.string "I threw a coin at it and wished\n"
	.string "for a POKéMON that can SURF.$"

DuneScar_EventScript_Lookout::
	msgbox DuneScar_Text_Lookout, MSGBOX_NPC
	end

DuneScar_Text_Lookout:
	.string "From up here you can see the\n"
	.string "whole town!\p"
	.string "The old folks say LUGIA rested on\n"
	.string "this rock and cried one tear.\p"
	.string "And that tear became the oasis.$"

DuneScar_EventScript_Shopper::
	msgbox DuneScar_Text_Shopper, MSGBOX_NPC
	end

DuneScar_Text_Shopper:
	.string "Take FRESH WATER with you if you\n"
	.string "go east. You may meet somebody\l"
	.string "who needs it more than you do.$"

DuneScar_EventScript_BeachKid::
	msgbox DuneScar_Text_BeachKid, MSGBOX_NPC
	end

DuneScar_Text_BeachKid:
	.string "Ow! Ow! Ow! Hot sand!\n"
	.string "Hot sand! Hot sand!$"

DuneScar_EventScript_Fisher::
	msgbox DuneScar_Text_Fisher, MSGBOX_NPC
	end

DuneScar_Text_Fisher:
	.string "See the sandbar out there? Things\n"
	.string "wash up on it all the time.\p"
	.string "You would have to SURF to get\n"
	.string "there, though.$"

DuneScar_EventScript_NoticeBoard::
	msgbox DuneScar_Text_NoticeBoard, MSGBOX_SIGN
	end

DuneScar_Text_NoticeBoard:
	.string "DUNE SCAR NOTICE BOARD\p"
	.string "“Lost in the desert: one antique\n"
	.string "lens. Reward! Ask the old digger\l"
	.string "by the west cliff.”\p"
	.string "“HELIX trucks: stop driving over\n"
	.string "our hedges!”$"

DuneScar_EventScript_OasisStone::
	msgbox DuneScar_Text_OasisStone, MSGBOX_SIGN
	end

DuneScar_Text_OasisStone:
	.string "“Take what you need.\n"
	.string "Leave what you can.\l"
	.string "The water remembers.”$"

DuneScar_EventScript_Digger::
	lock
	faceplayer
	goto_if_set FLAG_DUNE_SCAR_RETURNED_LENS, DuneScar_EventScript_DiggerDone
	goto_if_unset FLAG_FOUND_DUNE_SCAR_LENS, DuneScar_EventScript_DiggerNo
	msgbox DuneScar_Text_DiggerThanks
	checkitemspace ITEM_EXPERT_BELT
	goto_if_eq VAR_RESULT, FALSE, DuneScar_EventScript_DiggerFull
	giveitem ITEM_EXPERT_BELT
	setflag FLAG_DUNE_SCAR_RETURNED_LENS
	completequest QUEST_DIGGERS_LENS	@ quest book
	msgbox DuneScar_Text_DiggerDone
	release
	end

DuneScar_EventScript_DiggerNo::
	startquest QUEST_DIGGERS_LENS	@ quest book
	msgbox DuneScar_Text_DiggerAsk
	release
	end

DuneScar_EventScript_DiggerFull::
	msgbox DuneScar_Text_DiggerFull
	release
	end

DuneScar_EventScript_DiggerDone::
	msgbox DuneScar_Text_DiggerDone
	release
	end

DuneScar_Text_DiggerAsk:
	.string "I dug in this desert for fifty\n"
	.string "years, me and my old lens.\p"
	.string "Then a sandstorm took it, up on\n"
	.string "the big mesa south of the road.\p"
	.string "The only stairs up there face the\n"
	.string "sea. My knees can't do it now.$"

DuneScar_Text_DiggerThanks:
	.string "That's my lens! Not a scratch!\n"
	.string "Then you climbed the mesa!\p"
	.string "You have a digger's heart. Take\n"
	.string "this. I wore it for fifty years.$"

DuneScar_Text_DiggerDone:
	.string "With this lens I can read the\n"
	.string "old stones again.\p"
	.string "There is a hollow in the north\n"
	.string "mesa too. It whispers. Go listen.$"

DuneScar_Text_DiggerFull:
	.string "Oh, but your BAG is full!\n"
	.string "Make some room and come back.$"

DuneScar_EventScript_ItemSunStone::
	finditem ITEM_SUN_STONE
	end
