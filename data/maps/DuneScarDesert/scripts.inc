DuneScarDesert_MapScripts::
	.byte 0

DuneScarDesert_EventScript_Sign::
	msgbox DuneScarDesert_Text_Sign, MSGBOX_SIGN
	end

DuneScarDesert_EventScript_Alan::
	trainerbattle_single TRAINER_HIKER_ALAN, DuneScarDesert_Text_AlanIntro, DuneScarDesert_Text_AlanDefeat
	msgbox DuneScarDesert_Text_AlanPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_EventScript_Sheila::
	trainerbattle_single TRAINER_BEAUTY_SHEILA, DuneScarDesert_Text_SheilaIntro, DuneScarDesert_Text_SheilaDefeat
	msgbox DuneScarDesert_Text_SheilaPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_EventScript_Tyron::
	trainerbattle_single TRAINER_PSYCHIC_TYRON, DuneScarDesert_Text_TyronIntro, DuneScarDesert_Text_TyronDefeat
	msgbox DuneScarDesert_Text_TyronPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_EventScript_Guard::
	lock
	faceplayer
	goto_if_set FLAG_BADGE04_GET, DuneScarDesert_EventScript_GuardMoves
	msgbox DuneScarDesert_Text_GuardNoBadge
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

DuneScarDesert_EventScript_GuardMoves::
	msgbox DuneScarDesert_Text_GuardMoves
	closemessage
	applymovement VAR_LAST_TALKED, DuneScarDesert_Movement_GuardAside
	waitmovement 0
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_AEGIS_GUARD
	release
	end

DuneScarDesert_Movement_GuardAside:
	walk_right
	walk_right
	step_end

DuneScarDesert_EventScript_ItemSoftSand::
	finditem ITEM_SOFT_SAND
	end

DuneScarDesert_EventScript_ItemFullHeal::
	finditem ITEM_FULL_HEAL
	end

DuneScarDesert_Text_Sign:
	.string "DUNE SCAR DESERT\n"
	.string "AEGIS RUINS to the north-east.$"

DuneScarDesert_Text_AlanIntro:
	.string "The sand gets in everything!\n"
	.string "Even my battles!$"

DuneScarDesert_Text_AlanDefeat:
	.string "Buried…$"

DuneScarDesert_Text_AlanPost:
	.string "A sandstorm blows here all day.\n"
	.string "ROCK, GROUND and STEEL types\l"
	.string "don't mind it one bit.$"

DuneScarDesert_Text_SheilaIntro:
	.string "I came for a tan, but a battle\n"
	.string "is fine too!$"

DuneScarDesert_Text_SheilaDefeat:
	.string "Ouch, sunburn and a loss.$"

DuneScarDesert_Text_SheilaPost:
	.string "The rocks out here make good\n"
	.string "shade. Rest when you need to.$"

DuneScarDesert_Text_TyronIntro:
	.string "I sense great power in the ruins.\n"
	.string "And in you, maybe. Show me!$"

DuneScarDesert_Text_TyronDefeat:
	.string "My senses were right.$"

DuneScarDesert_Text_TyronPost:
	.string "Something in those ruins is\n"
	.string "sleeping. HELIX wants to wake it.$"

DuneScarDesert_Text_GuardNoBadge:
	.string "These ruins are closed for HELIX\n"
	.string "research. No kids allowed!$"

DuneScarDesert_Text_GuardMoves:
	.string "APOLLO's badge?! He was one of…\p"
	.string "Never mind! Go in, VECTOR will\n"
	.string "deal with you!$"

@ --- gen4 additions ---
DuneScarDesert_EventScript_Stanly::
	trainerbattle_single TRAINER_RUIN_MANIAC_STANLY, DuneScarDesert_Text_StanlyIntro, DuneScarDesert_Text_StanlyDefeat
	msgbox DuneScarDesert_Text_StanlyPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_Text_StanlyIntro:
	.string "Halt! These stones are older than\n"
	.string "your whole family!$"

DuneScarDesert_Text_StanlyDefeat:
	.string "Older than my whole team, too…$"

DuneScarDesert_Text_StanlyPost:
	.string "HELIX broke the west hall when\n"
	.string "they moved in. A thousand years\l"
	.string "old, and they parked a truck in it!$"

DuneScarDesert_EventScript_Sebastian::
	trainerbattle_single TRAINER_BIRD_KEEPER_SEBASTIAN, DuneScarDesert_Text_SebastianIntro, DuneScarDesert_Text_SebastianDefeat
	msgbox DuneScarDesert_Text_SebastianPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_Text_SebastianIntro:
	.string "The wind on this mesa is perfect\n"
	.string "for flying. Look out below!$"

DuneScarDesert_Text_SebastianDefeat:
	.string "Grounded!$"

DuneScarDesert_Text_SebastianPost:
	.string "Hear that whistling? It comes out\n"
	.string "of the hole in the rock behind me.$"

DuneScarDesert_EventScript_Aidan::
	trainerbattle_single TRAINER_SUPER_NERD_AIDAN, DuneScarDesert_Text_AidanIntro, DuneScarDesert_Text_AidanDefeat
	msgbox DuneScarDesert_Text_AidanPost, MSGBOX_AUTOCLOSE
	end

DuneScarDesert_Text_AidanIntro:
	.string "I climbed all this way to measure\n"
	.string "the sand. You will do instead!$"

DuneScarDesert_Text_AidanDefeat:
	.string "I measured wrong!$"

DuneScarDesert_Text_AidanPost:
	.string "I saw something shine on the\n"
	.string "upper step, behind the big rock.\p"
	.string "I was too tired to go and look.$"

DuneScarDesert_EventScript_Stone1::
	msgbox DuneScarDesert_Text_Stone1, MSGBOX_SIGN
	end

DuneScarDesert_Text_Stone1:
	.string "“When the sea forgot its shore,\n"
	.string "we built a shield of stone.”$"

DuneScarDesert_EventScript_Stone2::
	msgbox DuneScarDesert_Text_Stone2, MSGBOX_SIGN
	end

DuneScarDesert_Text_Stone2:
	.string "“The shield broke. Then came the\n"
	.string "great wings, white as salt.”$"

DuneScarDesert_EventScript_Stone3::
	msgbox DuneScarDesert_Text_Stone3, MSGBOX_SIGN
	end

DuneScarDesert_Text_Stone3:
	.string "“LUGIA stood where our wall had\n"
	.string "stood, and the dark turned back.”$"

DuneScarDesert_EventScript_Stone4::
	msgbox DuneScarDesert_Text_Stone4, MSGBOX_SIGN
	end

DuneScarDesert_Text_Stone4:
	.string "Most of it is worn away…\n"
	.string "“…keep the shield sleeping…”$"

DuneScarDesert_EventScript_Circle::
	msgbox DuneScarDesert_Text_Circle, MSGBOX_SIGN
	end

DuneScarDesert_Text_Circle:
	.string "The four stones all lean toward\n"
	.string "the middle of the circle.$"

DuneScarDesert_EventScript_Traveler::
	lock
	faceplayer
	goto_if_set FLAG_DUNE_SCAR_DESERT_GAVE_WATER, DuneScarDesert_EventScript_TravelerDone
	checkitem ITEM_FRESH_WATER
	goto_if_eq VAR_RESULT, FALSE, DuneScarDesert_EventScript_TravelerNo
	msgbox DuneScarDesert_Text_TravelerThanks
	checkitemspace ITEM_SAFETY_GOGGLES
	goto_if_eq VAR_RESULT, FALSE, DuneScarDesert_EventScript_TravelerFull
	removeitem ITEM_FRESH_WATER
	giveitem ITEM_SAFETY_GOGGLES
	setflag FLAG_DUNE_SCAR_DESERT_GAVE_WATER
	completequest QUEST_THIRSTY_TRAVELER	@ quest book
	msgbox DuneScarDesert_Text_TravelerDone
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	playse SE_EXIT
	delay 30
	fadescreen FADE_FROM_BLACK
	release
	end

DuneScarDesert_EventScript_TravelerNo::
	startquest QUEST_THIRSTY_TRAVELER	@ quest book
	msgbox DuneScarDesert_Text_TravelerAsk
	release
	end

DuneScarDesert_EventScript_TravelerFull::
	startquest QUEST_THIRSTY_TRAVELER	@ quest book
	msgbox DuneScarDesert_Text_TravelerFull
	release
	end

DuneScarDesert_EventScript_TravelerDone::
	msgbox DuneScarDesert_Text_TravelerDone
	release
	end

DuneScarDesert_Text_TravelerAsk:
	.string "My canteen… has a hole in it…\p"
	.string "Would you have some FRESH WATER?\n"
	.string "They sell it at the DUNE SCAR\l"
	.string "market…$"

DuneScarDesert_Text_TravelerThanks:
	.string "FRESH WATER! For me? You are a\n"
	.string "lifesaver! …Glug, glug, glug…\p"
	.string "Aaah! Here, I don't need these.\n"
	.string "I'm going home!$"

DuneScarDesert_Text_TravelerDone:
	.string "Those goggles keep the sand out\n"
	.string "of a POKéMON's eyes.\p"
	.string "If you walk south, look for the\n"
	.string "stairs on the sea side.$"

DuneScarDesert_Text_TravelerFull:
	.string "Oh, but your BAG is full!\n"
	.string "Make some room and come back.$"

DuneScarDesert_EventScript_Lens::
	lock
	msgbox DuneScarDesert_Text_Lens
	playse SE_SUCCESS
	waitse
	setflag FLAG_FOUND_DUNE_SCAR_LENS
	questready QUEST_DIGGERS_LENS	@ quest book
	removeobject VAR_LAST_TALKED
	release
	end

DuneScarDesert_Text_Lens:
	.string "{PLAYER} dug an old brass LENS out\n"
	.string "of the sand!\p"
	.string "Somebody in DUNE SCAR must be\n"
	.string "missing this.$"

DuneScarDesert_EventScript_ItemWaterStone::
	finditem ITEM_WATER_STONE
	end
