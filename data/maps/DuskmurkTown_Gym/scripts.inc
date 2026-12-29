DuskmurkTown_Gym_MapScripts::
	.byte 0

DuskmurkTown_Gym_EventScript_Tina::
	trainerbattle_single TRAINER_PICNICKER_TINA, DuskmurkTown_Gym_Text_TinaIntro, DuskmurkTown_Gym_Text_TinaDefeat
	msgbox DuskmurkTown_Gym_Text_TinaPost, MSGBOX_AUTOCLOSE
	end

DuskmurkTown_Gym_EventScript_Kay::
	trainerbattle_single TRAINER_LASS_KAY, DuskmurkTown_Gym_Text_KayIntro, DuskmurkTown_Gym_Text_KayDefeat
	msgbox DuskmurkTown_Gym_Text_KayPost, MSGBOX_AUTOCLOSE
	end

DuskmurkTown_Gym_EventScript_Bridget::
	trainerbattle_single TRAINER_BEAUTY_BRIDGET, DuskmurkTown_Gym_Text_BridgetIntro, DuskmurkTown_Gym_Text_BridgetDefeat
	msgbox DuskmurkTown_Gym_Text_BridgetPost, MSGBOX_AUTOCLOSE
	end

DuskmurkTown_Gym_Text_TinaIntro:
	.string "Lost in the hedges already?\n"
	.string "The marsh swallows the careless!$"

DuskmurkTown_Gym_Text_TinaDefeat:
	.string "Okay, okay, you found your way!$"

DuskmurkTown_Gym_Text_TinaPost:
	.string "The path bends left before it\n"
	.string "lets you go up. Remember that.$"

DuskmurkTown_Gym_Text_KayIntro:
	.string "Shh… Do you hear the hedges\n"
	.string "whisper? That's my POKéMON!$"

DuskmurkTown_Gym_Text_KayDefeat:
	.string "The whispers stopped…$"

DuskmurkTown_Gym_Text_KayPost:
	.string "MARLEY's POKéMON love to poison\n"
	.string "and to haunt. Bring ANTIDOTES.$"

DuskmurkTown_Gym_Text_BridgetIntro:
	.string "Nobody walks the sand path to\n"
	.string "MARLEY without getting past me!$"

DuskmurkTown_Gym_Text_BridgetDefeat:
	.string "My garden wilted…$"

DuskmurkTown_Gym_Text_BridgetPost:
	.string "Go on. MARLEY is waiting at\n"
	.string "the end of the sand.$"

DuskmurkTown_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE02_GET, DuskmurkTown_Gym_EventScript_GymGuyWon
	msgbox DuskmurkTown_Gym_Text_GymGuy, MSGBOX_NPC
	end

DuskmurkTown_Gym_EventScript_GymGuyWon::
	msgbox DuskmurkTown_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

DuskmurkTown_Gym_EventScript_Marley::
	trainerbattle_single TRAINER_LEADER_MARLEY, DuskmurkTown_Gym_Text_MarleyIntro, DuskmurkTown_Gym_Text_MarleyDefeat, DuskmurkTown_Gym_EventScript_DefeatedMarley, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_MARLEY, DuskmurkTown_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmCut	@ quest book
	msgbox DuskmurkTown_Gym_Text_MarleyPostBattle
	release
	end

DuskmurkTown_Gym_EventScript_DefeatedMarley::
	setflag FLAG_BADGE02_GET
	message DuskmurkTown_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto DuskmurkTown_Gym_EventScript_GiveTM
	end

DuskmurkTown_Gym_EventScript_GiveTM::
	msgbox DuskmurkTown_Gym_Text_TakeThis
	checkitemspace ITEM_TM_GIGA_DRAIN
	goto_if_eq VAR_RESULT, FALSE, DuskmurkTown_Gym_EventScript_NoRoom
	giveitem ITEM_TM_GIGA_DRAIN
	setflag FLAG_GOT_TM_FROM_MARLEY
	msgbox DuskmurkTown_Gym_Text_ExplainTM
	call SH_EventScript_GiveHmCut	@ quest book
	release
	end

DuskmurkTown_Gym_EventScript_NoRoom::
	msgbox DuskmurkTown_Gym_Text_NoRoom
	release
	end

DuskmurkTown_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "MARLEY's team loves the damp and\n"
	.string "the dark.\p"
	.string "The whole field turns to swamp, so\n"
	.string "your POKéMON will slow down!\p"
	.string "Hit hard and hit fast!$"

DuskmurkTown_Gym_Text_GymGuyWon:
	.string "You cleared the swamp! Nice!$"

DuskmurkTown_Gym_Text_MarleyIntro:
	.string "MARLEY: Shh... you'll wake them.\p"
	.string "My POKéMON grow in places the sun\n"
	.string "forgot. Let's see if you wilt.$"

DuskmurkTown_Gym_Text_MarleyDefeat:
	.string "...You didn't wilt at all.\p"
	.string "Take the GLOOM BADGE. You earned it.$"

DuskmurkTown_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the GLOOM BADGE\n"
	.string "from MARLEY!$"

DuskmurkTown_Gym_Text_TakeThis:
	.string "MARLEY: And this. A little\n"
	.string "something from my garden.$"

DuskmurkTown_Gym_Text_ExplainTM:
	.string "GIGA DRAIN. It drinks your foe's\n"
	.string "strength to heal your own.\p"
	.string "...Be careful in the canyon east of\n"
	.string "the marsh. Something's wrong there.$"

DuskmurkTown_Gym_Text_NoRoom:
	.string "Your bag is full.$"

DuskmurkTown_Gym_Text_MarleyPostBattle:
	.string "MARLEY: The marsh will remember you.$"
