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

@ --- gen4 additions ---
FrostbiteRoute_EventScript_Dudley::
	trainerbattle_single TRAINER_HIKER_DUDLEY, FrostbiteRoute_Text_DudleyIntro, FrostbiteRoute_Text_DudleyDefeat
	msgbox FrostbiteRoute_Text_DudleyPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_Text_DudleyIntro:
	.string "I ate three hot buns before this\n"
	.string "climb. I feel unstoppable!$"

FrostbiteRoute_Text_DudleyDefeat:
	.string "I feel… very full.$"

FrostbiteRoute_Text_DudleyPost:
	.string "Walk around the pond or slide\n"
	.string "across it. Your choice!$"

FrostbiteRoute_EventScript_Dawn::
	trainerbattle_single TRAINER_LASS_DAWN, FrostbiteRoute_Text_DawnIntro, FrostbiteRoute_Text_DawnDefeat
	msgbox FrostbiteRoute_Text_DawnPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_Text_DawnIntro:
	.string "My mittens match my POKéMON!\n"
	.string "Want to see?$"

FrostbiteRoute_Text_DawnDefeat:
	.string "We still look the cutest!$"

FrostbiteRoute_Text_DawnPost:
	.string "I saw someone walk in right next\n"
	.string "to the ice fall and not come out.$"

FrostbiteRoute_EventScript_Warren::
	trainerbattle_single TRAINER_COOLTRAINER_WARREN, FrostbiteRoute_Text_WarrenIntro, FrostbiteRoute_Text_WarrenDefeat
	msgbox FrostbiteRoute_Text_WarrenPost, MSGBOX_AUTOCLOSE
	end

FrostbiteRoute_Text_WarrenIntro:
	.string "Past me is the cavern, and it is\n"
	.string "crawling with HELIX.\p"
	.string "Prove you can handle it!$"

FrostbiteRoute_Text_WarrenDefeat:
	.string "All right. You can handle it.$"

FrostbiteRoute_Text_WarrenPost:
	.string "Heal up before you go in. The\n"
	.string "people in there do not play fair.$"

FrostbiteRoute_EventScript_Guide::
	msgbox FrostbiteRoute_Text_Guide, MSGBOX_NPC
	end

FrostbiteRoute_Text_Guide:
	.string "The grey snow is trodden flat, so\n"
	.string "it is safe to walk on.\p"
	.string "Wild POKéMON hide in the bright,\n"
	.string "deep drifts.\p"
	.string "And once you step on blue ice, you\n"
	.string "slide until something stops you!$"

FrostbiteRoute_EventScript_SummitSign::
	msgbox FrostbiteRoute_Text_SummitSign, MSGBOX_SIGN
	end

FrostbiteRoute_Text_SummitSign:
	.string "FROSTBITE CAVERN\n"
	.string "KEEP OUT!\p"
	.string "It is signed HELIX CORPORATION.$"

FrostbiteRoute_EventScript_ItemDawnStone::
	finditem ITEM_DAWN_STONE
	end

FrostbiteRoute_EventScript_ItemIceStone::
	finditem ITEM_ICE_STONE
	end

FrostbiteRoute_EventScript_Bell::
	lockall
	goto_if_set FLAG_FOUND_GLACIA_BELL, FrostbiteRoute_EventScript_BellGone
	msgbox FrostbiteRoute_Text_Bell
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	waitfanfare
	setflag FLAG_FOUND_GLACIA_BELL
	questready QUEST_SILVER_BELL	@ quest book
	releaseall
	end

FrostbiteRoute_EventScript_BellGone::
	msgbox FrostbiteRoute_Text_BellGone
	releaseall
	end

FrostbiteRoute_Text_Bell:
	.string "Something shines in the ice chunk…\p"
	.string "It is a small silver bell!\n"
	.string "Someone in GLACIA must miss it.$"

FrostbiteRoute_Text_BellGone:
	.string "Just a chunk of clear ice.$"
