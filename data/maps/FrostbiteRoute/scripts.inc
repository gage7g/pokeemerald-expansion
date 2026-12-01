FrostbiteRoute_MapScripts::
	.byte 0

FrostbiteRoute_EventScript_Sign::
	msgbox FrostbiteRoute_Text_Sign, MSGBOX_SIGN
	end

FrostbiteRoute_EventScript_Nob::
	trainerbattle_single TRAINER_HIKER_NOB, FrostbiteRoute_Text_NobIntro, FrostbiteRoute_Text_NobDefeat
	msgbox FrostbiteRoute_Text_NobPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_EventScript_Lola::
	trainerbattle_single TRAINER_BEAUTY_LOLA, FrostbiteRoute_Text_LolaIntro, FrostbiteRoute_Text_LolaDefeat
	msgbox FrostbiteRoute_Text_LolaPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_EventScript_Jovan::
	trainerbattle_single TRAINER_SUPER_NERD_JOVAN, FrostbiteRoute_Text_JovanIntro, FrostbiteRoute_Text_JovanDefeat
	msgbox FrostbiteRoute_Text_JovanPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_EventScript_ItemIceHeal::
	finditem ITEM_ICE_HEAL
	end

FrostbiteRoute_EventScript_ItemNeverMeltIce::
	finditem ITEM_NEVER_MELT_ICE
	end

FrostbiteRoute_Text_Sign:
	.string "FROSTBITE ROUTE\n"
	.string "GLACIA CITY - FROSTBITE CAVERN$"

FrostbiteRoute_Text_NobIntro:
	.string "My beard is full of icicles!\n"
	.string "Let's warm up with a battle!$"

FrostbiteRoute_Text_NobDefeat:
	.string "Still cold. Still lost.$"

FrostbiteRoute_Text_NobPost:
	.string "The ledges only let you jump down.\n"
	.string "Use the stairs to climb!$"

FrostbiteRoute_Text_LolaIntro:
	.string "Snow is so pretty! Almost as\n"
	.string "pretty as my POKéMON!$"

FrostbiteRoute_Text_LolaDefeat:
	.string "Brrr… I lost.$"

FrostbiteRoute_Text_LolaPost:
	.string "Don't fall through the frozen\n"
	.string "ponds. Just kidding!$"

FrostbiteRoute_Text_JovanIntro:
	.string "Ice crystals are perfect hexagons!\n"
	.string "Like my battle plan!$"

FrostbiteRoute_Text_JovanDefeat:
	.string "My plan had a crack in it.$"

FrostbiteRoute_Text_JovanPost:
	.string "HELIX scientists are studying the\n"
	.string "cavern ice. Ancient DNA, I bet.$"
