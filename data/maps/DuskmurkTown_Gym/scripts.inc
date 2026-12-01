DuskmurkTown_Gym_MapScripts::
	.byte 0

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
	release
	end

DuskmurkTown_Gym_EventScript_NoRoom::
	msgbox DuskmurkTown_Gym_Text_NoRoom
	release
	end

DuskmurkTown_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "MARLEY's team loves the damp and the\n"
	.string "dark. The whole field turns to swamp,\l"
	.string "so your POKéMON will slow down!\p"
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
