CloudRidge_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, CloudRidge_Gym_OnLoad	@ gym room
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
	goto_if_set FLAG_BADGE06_GET, CloudRidge_Gym_EventScript_LeaderReady	@ capture
	goto_if_unset FLAG_SH_HELIX_RULE, SH_EventScript_TobiasWaits	@ capture
CloudRidge_Gym_EventScript_LeaderReady::	@ capture
	trainerbattle_single TRAINER_LEADER_TOBIAS, CloudRidge_Gym_Text_LeaderIntro, CloudRidge_Gym_Text_LeaderDefeat, CloudRidge_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_TOBIAS, CloudRidge_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmRockSmash	@ quest book
	call SH_EventScript_MegaTobias	@ megas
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
	call SH_EventScript_MegaTobias	@ megas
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

@ --- gym room (dev_scripts/gen4/gyms.py) ---
CloudRidge_Gym_OnLoad:
	call_if_eq VAR_TEMP_1, 1, CloudRidge_Gym_EventScript_Set_gong_1
	end

CloudRidge_Gym_EventScript_Set_gong_0::
	setmetatile 15, 8, 0x09C, 1
	setmetatile 16, 8, 0x09D, 1
	setmetatile 10, 13, 0x0E4, 1
	setmetatile 11, 13, 0x0E5, 1
	setmetatile 12, 13, 0x0E6, 1
	setmetatile 13, 13, 0x0E7, 1
	setmetatile 10, 14, 0x095, 1
	setmetatile 11, 14, 0x096, 1
	setmetatile 12, 14, 0x097, 1
	setmetatile 13, 14, 0x0F3, 1
	return

CloudRidge_Gym_EventScript_Set_gong_1::
	setmetatile 15, 8, 0x1C6, 1
	setmetatile 16, 8, 0x1C7, 1
	setmetatile 10, 13, 0x1C8, 0
	setmetatile 11, 13, 0x1C9, 0
	setmetatile 12, 13, 0x1CA, 0
	setmetatile 13, 13, 0x1CB, 0
	setmetatile 10, 14, 0x1CC, 1
	setmetatile 11, 14, 0x1CD, 1
	setmetatile 12, 14, 0x1CE, 1
	setmetatile 13, 14, 0x1CF, 1
	return

CloudRidge_Gym_EventScript_Gong::
	lockall
	goto_if_eq VAR_TEMP_1, 1, CloudRidge_Gym_EventScript_GongAgain
	msgbox CloudRidge_Gym_Text_Gong, MSGBOX_DEFAULT
	closemessage
	playse SE_M_HEAL_BELL
	waitse
	setvar VAR_TEMP_1, 1
	call CloudRidge_Gym_EventScript_Set_gong_1
	special DrawWholeMapView
	msgbox CloudRidge_Gym_Text_GongRing, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

CloudRidge_Gym_EventScript_GongAgain::
	msgbox CloudRidge_Gym_Text_GongAgain, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

CloudRidge_Gym_Text_Gong:
	.string "A bronze gong.\p"
	.string "You strike it once…$"

CloudRidge_Gym_Text_GongRing:
	.string "The sound rolls over the clouds.\p"
	.string "Below, four stones rise from the\n"
	.string "mist and hang in the air!$"

CloudRidge_Gym_Text_GongAgain:
	.string "The gong still hums. The stones\n"
	.string "are floating below.$"

CloudRidge_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE06_GET, CloudRidge_Gym_EventScript_StatueWon
	msgbox CloudRidge_Gym_Text_Statue, MSGBOX_SIGN
	end

CloudRidge_Gym_EventScript_StatueWon::
	msgbox CloudRidge_Gym_Text_StatueWon, MSGBOX_SIGN
	end

CloudRidge_Gym_Text_Statue:
	.string "CLOUD RIDGE POKéMON GYM\n"
	.string "LEADER: TOBIAS$"

CloudRidge_Gym_Text_StatueWon:
	.string "CLOUD RIDGE POKéMON GYM\n"
	.string "LEADER: TOBIAS\p"
	.string "WINNING TRAINERS: {PLAYER}$"
@ --- end of gym room ---
