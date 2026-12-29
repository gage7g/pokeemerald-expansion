CloudRidge_Gym_MapScripts::
	.byte 0

CloudRidge_Gym_EventScript_Luke::
	trainerbattle_single TRAINER_CUE_BALL_LUKE, CloudRidge_Gym_Text_LukeIntro, CloudRidge_Gym_Text_LukeDefeat
	msgbox CloudRidge_Gym_Text_LukePost, MSGBOX_AUTOCLOSE
	end

CloudRidge_Gym_Text_LukeIntro:
	.string "Walk the path, take the punch!$"

CloudRidge_Gym_Text_LukeDefeat:
	.string "Knocked out cold…$"

CloudRidge_Gym_Text_LukePost:
	.string "The walkway winds a lot.\n"
	.string "Don't rush it.$"

CloudRidge_Gym_EventScript_Preston::
	trainerbattle_single TRAINER_PSYCHIC_PRESTON, CloudRidge_Gym_Text_PrestonIntro, CloudRidge_Gym_Text_PrestonDefeat
	msgbox CloudRidge_Gym_Text_PrestonPost, MSGBOX_AUTOCLOSE
	end

CloudRidge_Gym_Text_PrestonIntro:
	.string "I read your thoughts.\n"
	.string "You're nervous.$"

CloudRidge_Gym_Text_PrestonDefeat:
	.string "Okay, I misread you.$"

CloudRidge_Gym_Text_PrestonPost:
	.string "DARK and GHOST moves\n"
	.string "confuse TOBIAS's team.$"

CloudRidge_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE06_GET, CloudRidge_Gym_EventScript_GymGuyWon
	msgbox CloudRidge_Gym_Text_GymGuy, MSGBOX_NPC
	end

CloudRidge_Gym_EventScript_GymGuyWon::
	msgbox CloudRidge_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

CloudRidge_Gym_EventScript_Leader::
	trainerbattle_single TRAINER_LEADER_TOBIAS, CloudRidge_Gym_Text_LeaderIntro, CloudRidge_Gym_Text_LeaderDefeat, CloudRidge_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_TOBIAS, CloudRidge_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmRockSmash	@ quest book
	msgbox CloudRidge_Gym_Text_LeaderPost
	release
	end

CloudRidge_Gym_EventScript_Defeated::
	setflag FLAG_BADGE06_GET
	message CloudRidge_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto CloudRidge_Gym_EventScript_GiveTM

CloudRidge_Gym_EventScript_GiveTM::
	msgbox CloudRidge_Gym_Text_TakeThis
	checkitemspace ITEM_TM_BULK_UP
	goto_if_eq VAR_RESULT, FALSE, CloudRidge_Gym_EventScript_NoRoom
	giveitem ITEM_TM_BULK_UP
	setflag FLAG_GOT_TM_FROM_TOBIAS
	msgbox CloudRidge_Gym_Text_ExplainTM
	call SH_EventScript_GiveHmRockSmash	@ quest book
	release
	end

CloudRidge_Gym_EventScript_NoRoom::
	msgbox CloudRidge_Gym_Text_NoRoom
	release
	end

CloudRidge_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "TOBIAS mixes PSYCHIC and\n"
	.string "FIGHTING POKéMON.\p"
	.string "FLYING and GHOST moves work\n"
	.string "on most of his team!$"

CloudRidge_Gym_Text_GymGuyWon:
	.string "You out-thought TOBIAS!$"

CloudRidge_Gym_Text_LeaderIntro:
	.string "TOBIAS: Breathe in. Breathe out.\p"
	.string "A calm mind sees every move\n"
	.string "before it comes. Begin!$"

CloudRidge_Gym_Text_LeaderDefeat:
	.string "TOBIAS: …Your mind was clearer\n"
	.string "than mine today.\p"
	.string "The MIND BADGE is yours.$"

CloudRidge_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the MIND BADGE\n"
	.string "from TOBIAS!$"

CloudRidge_Gym_Text_TakeThis:
	.string "TOBIAS: Take this, too.$"

CloudRidge_Gym_Text_ExplainTM:
	.string "BULK UP raises ATTACK and\n"
	.string "DEFENSE together.$"

CloudRidge_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

CloudRidge_Gym_Text_LeaderPost:
	.string "TOBIAS: Train both mind and body.\n"
	.string "Never only one.$"
