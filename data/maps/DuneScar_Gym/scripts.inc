DuneScar_Gym_MapScripts::
	.byte 0

DuneScar_Gym_EventScript_Wayne::
	trainerbattle_single TRAINER_HIKER_WAYNE, DuneScar_Gym_Text_WayneIntro, DuneScar_Gym_Text_WayneDefeat
	msgbox DuneScar_Gym_Text_WaynePost, MSGBOX_AUTOCLOSE
	end

DuneScar_Gym_EventScript_Baily::
	trainerbattle_single TRAINER_ENGINEER_BAILY, DuneScar_Gym_Text_BailyIntro, DuneScar_Gym_Text_BailyDefeat
	msgbox DuneScar_Gym_Text_BailyPost, MSGBOX_AUTOCLOSE
	end

DuneScar_Gym_EventScript_Quinn::
	trainerbattle_single TRAINER_BURGLAR_QUINN, DuneScar_Gym_Text_QuinnIntro, DuneScar_Gym_Text_QuinnDefeat
	msgbox DuneScar_Gym_Text_QuinnPost, MSGBOX_AUTOCLOSE
	end

DuneScar_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE04_GET, DuneScar_Gym_EventScript_GymGuyWon
	msgbox DuneScar_Gym_Text_GymGuy, MSGBOX_NPC
	end

DuneScar_Gym_EventScript_GymGuyWon::
	msgbox DuneScar_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

DuneScar_Gym_EventScript_Apollo::
	trainerbattle_single TRAINER_LEADER_APOLLO, DuneScar_Gym_Text_ApolloIntro, DuneScar_Gym_Text_ApolloDefeat, DuneScar_Gym_EventScript_DefeatedApollo, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_APOLLO, DuneScar_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmStrength	@ quest book
	call SH_EventScript_MegaApollo	@ megas
	msgbox DuneScar_Gym_Text_ApolloPost
	release
	end

DuneScar_Gym_EventScript_DefeatedApollo::
	setflag FLAG_BADGE04_GET
	message DuneScar_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto DuneScar_Gym_EventScript_GiveTM

DuneScar_Gym_EventScript_GiveTM::
	msgbox DuneScar_Gym_Text_TakeThis
	checkitemspace ITEM_TM_ROCK_TOMB
	goto_if_eq VAR_RESULT, FALSE, DuneScar_Gym_EventScript_NoRoom
	giveitem ITEM_TM_ROCK_TOMB
	setflag FLAG_GOT_TM_FROM_APOLLO
	msgbox DuneScar_Gym_Text_ExplainTM
	call SH_EventScript_GiveHmStrength	@ quest book
	call SH_EventScript_MegaApollo	@ megas
	release
	end

DuneScar_Gym_EventScript_NoRoom::
	msgbox DuneScar_Gym_Text_NoRoom
	release
	end

DuneScar_Gym_Text_WayneIntro:
	.string "Sweat is just my body cheering!\n"
	.string "Let's go!$"

DuneScar_Gym_Text_WayneDefeat:
	.string "I need water…$"

DuneScar_Gym_Text_WaynePost:
	.string "The rows of scrub go back and forth.\n"
	.string "Take your time.$"

DuneScar_Gym_Text_BailyIntro:
	.string "I keep APOLLO's machines running.\n"
	.string "And I keep intruders out!$"

DuneScar_Gym_Text_BailyDefeat:
	.string "System overheated!$"

DuneScar_Gym_Text_BailyPost:
	.string "APOLLO builds everything himself.\n"
	.string "He's a genius.$"

DuneScar_Gym_Text_QuinnIntro:
	.string "Last stop before the LEADER.\n"
	.string "I'll take your badge hopes!$"

DuneScar_Gym_Text_QuinnDefeat:
	.string "Caught red-handed…$"

DuneScar_Gym_Text_QuinnPost:
	.string "Fine, go on up.$"

DuneScar_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "APOLLO brings harsh sunlight.\n"
	.string "FIRE moves hit even harder!\p"
	.string "WATER and GROUND moves are\n"
	.string "your best friends here.$"

DuneScar_Gym_Text_GymGuyWon:
	.string "You beat the heat!$"

DuneScar_Gym_Text_ApolloIntro:
	.string "APOLLO: A visitor? Few make it\n"
	.string "through the heat.\p"
	.string "I studied fire and earth for a\n"
	.string "long time. Let me show you what\l"
	.string "I learned!$"

DuneScar_Gym_Text_ApolloDefeat:
	.string "APOLLO: …Remarkable.\p"
	.string "Take the SCORCH BADGE.$"

DuneScar_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the SCORCH BADGE\n"
	.string "from APOLLO!$"

DuneScar_Gym_Text_TakeThis:
	.string "APOLLO: This TM is yours too.$"

DuneScar_Gym_Text_ExplainTM:
	.string "ROCK TOMB drops rocks on the foe\n"
	.string "and lowers its SPEED.$"

DuneScar_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

DuneScar_Gym_Text_ApolloPost:
	.string "APOLLO: The ferry can take you to\n"
	.string "the mainland now. LUMARA awaits.$"

@ --- gym room (dev_scripts/gen4/gyms.py) ---
DuneScar_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE04_GET, DuneScar_Gym_EventScript_StatueWon
	msgbox DuneScar_Gym_Text_Statue, MSGBOX_SIGN
	end

DuneScar_Gym_EventScript_StatueWon::
	msgbox DuneScar_Gym_Text_StatueWon, MSGBOX_SIGN
	end

DuneScar_Gym_Text_Statue:
	.string "DUNE SCAR POKéMON GYM\n"
	.string "LEADER: APOLLO$"

DuneScar_Gym_Text_StatueWon:
	.string "DUNE SCAR POKéMON GYM\n"
	.string "LEADER: APOLLO\p"
	.string "WINNING TRAINERS: {PLAYER}$"
@ --- end of gym room ---
