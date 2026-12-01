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
