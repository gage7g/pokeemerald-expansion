FrostbiteCavern_B1F_MapScripts::
	.byte 0

FrostbiteCavern_B1F_EventScript_Ivan::
	trainerbattle_single TRAINER_SCIENTIST_IVAN, FrostbiteCavern_B1F_Text_IvanIntro, FrostbiteCavern_B1F_Text_IvanDefeat
	msgbox FrostbiteCavern_B1F_Text_IvanPost, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_B1F_Text_IvanIntro:
	.string "Don't bump the glass! Those\n"
	.string "cells are older than FRISKHOLD.$"

FrostbiteCavern_B1F_Text_IvanDefeat:
	.string "You've ruined a whole week of\n"
	.string "thawing!$"

FrostbiteCavern_B1F_Text_IvanPost:
	.string "We wake up sleeping cells and\n"
	.string "copy the shine out of them.\p"
	.string "GENE calls it progress. I just\n"
	.string "call it cold.$"

FrostbiteCavern_B1F_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_26, FrostbiteCavern_B1F_Text_Grunt4Intro, FrostbiteCavern_B1F_Text_Grunt4Defeat
	msgbox FrostbiteCavern_B1F_Text_Grunt4Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_B1F_Text_Grunt4Intro:
	.string "You again? I mean… who are you?$"

FrostbiteCavern_B1F_Text_Grunt4Defeat:
	.string "I should have worn mittens.$"

FrostbiteCavern_B1F_Text_Grunt4Post:
	.string "My boots froze to the floor on\n"
	.string "my first day here.$"

FrostbiteCavern_B1F_EventScript_Grunt5::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_27, FrostbiteCavern_B1F_Text_Grunt5Intro, FrostbiteCavern_B1F_Text_Grunt5Defeat
	msgbox FrostbiteCavern_B1F_Text_Grunt5Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_B1F_Text_Grunt5Intro:
	.string "The ladder is for HELIX staff!\n"
	.string "Show me your card!$"

FrostbiteCavern_B1F_Text_Grunt5Defeat:
	.string "You could have just lied…$"

FrostbiteCavern_B1F_Text_Grunt5Post:
	.string "LOCUS is on the floor below, by\n"
	.string "the big freezer.$"

FrostbiteCavern_B1F_EventScript_ItemWaterStone::
	finditem ITEM_WATER_STONE
	end

FrostbiteCavern_B1F_EventScript_ItemIceHealB1::
	finditem ITEM_ICE_HEAL
	end

FrostbiteCavern_B1F_EventScript_Board::
	msgbox FrostbiteCavern_B1F_Text_Board, MSGBOX_SIGN
	end

FrostbiteCavern_B1F_Text_Board:
	.string "Cells to wake: 40. Awake: 31.\n"
	.string "Shiny so far: 31.\p"
	.string "Below it: “Colors still wrong.”$"

FrostbiteCavern_B1F_EventScript_Terminal::
	msgbox FrostbiteCavern_B1F_Text_Terminal, MSGBOX_SIGN
	end

FrostbiteCavern_B1F_Text_Terminal:
	.string "SHIPPING LIST: 12 crates, DUNE\n"
	.string "SCAR. 9 crates, MAGMAW.\p"
	.string "Note: MAGMAW wants them alive.$"

FrostbiteCavern_B1F_EventScript_ItemMegaFroslassite::
	finditem ITEM_FROSLASSITE
	end
