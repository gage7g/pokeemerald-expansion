NightfallCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, NightfallCity_Gym_EventScript_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, NightfallCity_Gym_EventScript_OnTransition
	.byte 0

NightfallCity_Gym_EventScript_Berke::
	trainerbattle_single TRAINER_COOLTRAINER_BERKE, NightfallCity_Gym_Text_BerkeIntro, NightfallCity_Gym_Text_BerkeDefeat
	msgbox NightfallCity_Gym_Text_BerkePost, MSGBOX_AUTOCLOSE
	end

NightfallCity_Gym_Text_BerkeIntro:
	.string "You made it past the first\n"
	.string "light. Lucky.$"

NightfallCity_Gym_Text_BerkeDefeat:
	.string "Not luck, then.$"

NightfallCity_Gym_Text_BerkePost:
	.string "Yellow, blue, yellow, blue…\n"
	.string "I see them in my sleep.$"

NightfallCity_Gym_EventScript_Julie::
	trainerbattle_single TRAINER_COOLTRAINER_JULIE, NightfallCity_Gym_Text_JulieIntro, NightfallCity_Gym_Text_JulieDefeat
	msgbox NightfallCity_Gym_Text_JuliePost, MSGBOX_AUTOCLOSE
	end

NightfallCity_Gym_Text_JulieIntro:
	.string "Shh! Hear that? Neither did I.\n"
	.string "That's how good I am.$"

NightfallCity_Gym_Text_JulieDefeat:
	.string "You heard me coming…$"

NightfallCity_Gym_Text_JuliePost:
	.string "DARK types hate BUG, FIGHTING\n"
	.string "and FAIRY moves.\p"
	.string "I shouldn't tell you that.$"

NightfallCity_Gym_EventScript_Ernest::
	trainerbattle_single TRAINER_BIKER_ERNEST, NightfallCity_Gym_Text_ErnestIntro, NightfallCity_Gym_Text_ErnestDefeat
	msgbox NightfallCity_Gym_Text_ErnestPost, MSGBOX_AUTOCLOSE
	end

NightfallCity_Gym_Text_ErnestIntro:
	.string "I quit the road gang for this.\n"
	.string "Best choice I ever made!$"

NightfallCity_Gym_Text_ErnestDefeat:
	.string "Still worth it!$"

NightfallCity_Gym_Text_ErnestPost:
	.string "The leader took me in when\n"
	.string "nobody else would.$"

NightfallCity_Gym_EventScript_Leroy::
	trainerbattle_single TRAINER_COOLTRAINER_LEROY_2, NightfallCity_Gym_Text_LeroyIntro, NightfallCity_Gym_Text_LeroyDefeat
	msgbox NightfallCity_Gym_Text_LeroyPost, MSGBOX_AUTOCLOSE
	end

NightfallCity_Gym_Text_LeroyIntro:
	.string "The switch behind me? You'll\n"
	.string "have to earn it.$"

NightfallCity_Gym_Text_LeroyDefeat:
	.string "Go on. Flip it.$"

NightfallCity_Gym_Text_LeroyPost:
	.string "The light you came through is\n"
	.string "the one you turn back on.$"

NightfallCity_Gym_EventScript_Michelle::
	trainerbattle_single TRAINER_COOLTRAINER_MICHELLE_2, NightfallCity_Gym_Text_MichelleIntro, NightfallCity_Gym_Text_MichelleDefeat
	msgbox NightfallCity_Gym_Text_MichellePost, MSGBOX_AUTOCLOSE
	end

NightfallCity_Gym_Text_MichelleIntro:
	.string "We train in the dark so HELIX\n"
	.string "can't watch us.$"

NightfallCity_Gym_Text_MichelleDefeat:
	.string "I didn't see that coming.$"

NightfallCity_Gym_Text_MichellePost:
	.string "Our leader never sleeps. Always\n"
	.string "planning something.$"

NightfallCity_Gym_EventScript_Zeek::
	trainerbattle_single TRAINER_CUE_BALL_ZEEK, NightfallCity_Gym_Text_ZeekIntro, NightfallCity_Gym_Text_ZeekDefeat
	msgbox NightfallCity_Gym_Text_ZeekPost, MSGBOX_AUTOCLOSE
	end

NightfallCity_Gym_Text_ZeekIntro:
	.string "Wrong room! But I'll take a\n"
	.string "battle!$"

NightfallCity_Gym_Text_ZeekDefeat:
	.string "You found the right fight.$"

NightfallCity_Gym_Text_ZeekPost:
	.string "One last light and you're on\n"
	.string "the stage. Good luck, kid.$"

NightfallCity_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE08_GET, NightfallCity_Gym_EventScript_GymGuyWon
	msgbox NightfallCity_Gym_Text_GymGuy, MSGBOX_NPC
	end

NightfallCity_Gym_EventScript_GymGuyWon::
	msgbox NightfallCity_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

NightfallCity_Gym_EventScript_Leader::
	trainerbattle_single TRAINER_LEADER_TYLER, NightfallCity_Gym_Text_LeaderIntro, NightfallCity_Gym_Text_LeaderDefeat, NightfallCity_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_TYLER, NightfallCity_Gym_EventScript_GiveTM
	msgbox NightfallCity_Gym_Text_LeaderPost
	goto_if_lt VAR_SH_FINALE, SHF_ST_PIER, SHF_EventScript_TylerCall	@ raid
	release
	end

NightfallCity_Gym_EventScript_Defeated::
	setflag FLAG_BADGE08_GET
	message NightfallCity_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto NightfallCity_Gym_EventScript_GiveTM

NightfallCity_Gym_EventScript_GiveTM::
	msgbox NightfallCity_Gym_Text_TakeThis
	checkitemspace ITEM_TM_TAUNT
	goto_if_eq VAR_RESULT, FALSE, NightfallCity_Gym_EventScript_NoRoom
	giveitem ITEM_TM_TAUNT
	setflag FLAG_GOT_TM_FROM_TYLER
	msgbox NightfallCity_Gym_Text_ExplainTM
	goto_if_lt VAR_SH_FINALE, SHF_ST_PIER, SHF_EventScript_TylerCall	@ raid
	release
	end

NightfallCity_Gym_EventScript_NoRoom::
	msgbox NightfallCity_Gym_Text_NoRoom
	goto_if_lt VAR_SH_FINALE, SHF_ST_PIER, SHF_EventScript_TylerCall	@ raid
	release
	end

NightfallCity_Gym_Text_GymGuy:
	.string "Yo, champ! It's dark in here,\n"
	.string "so keep your voice down.\p"
	.string "The leader is ??? to me, too.\n"
	.string "I only know the type: DARK!\p"
	.string "Glowing lights are watched. If\n"
	.string "one catches you, you're out.\p"
	.string "A switch turns YELLOW lights\n"
	.string "off and BLUE lights on. Then\l"
	.string "it goes the other way round.$"

NightfallCity_Gym_Text_GymGuyWon:
	.string "You beat ???! And it was who?!\p"
	.string "I should have known that voice!$"

NightfallCity_Gym_Text_LeaderIntro:
	.string "TYLER: Surprised? Good.\p"
	.string "I sold everything I had to find\n"
	.string "the island where they kept you.\p"
	.string "Somebody had to blow the doors\n"
	.string "open. You're welcome, loser.\p"
	.string "Now show me those two years\n"
	.string "didn't break you. No mercy!$"

NightfallCity_Gym_Text_LeaderDefeat:
	.string "TYLER: …Heh. There you are.\p"
	.string "I knew HELIX couldn't crush\n"
	.string "you. That's my job.\p"
	.string "Take the SHADE BADGE.\n"
	.string "You earned it.$"

NightfallCity_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the SHADE BADGE\n"
	.string "from TYLER!$"

NightfallCity_Gym_Text_TakeThis:
	.string "TYLER: Take this, too.$"

NightfallCity_Gym_Text_ExplainTM:
	.string "TAUNT stops a foe from using\n"
	.string "anything but attacks.\p"
	.string "You'd know. It always worked\n"
	.string "on you.$"

NightfallCity_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

NightfallCity_Gym_Text_LeaderPost:
	.string "TYLER: Get some rest. Then we\n"
	.string "finish HELIX.\p"
	.string "Together. Don't make me say it\n"
	.string "twice.$"

NightfallCity_Gym_EventScript_OnTransition::
	call_if_set FLAG_BADGE08_GET, NightfallCity_Gym_EventScript_KeepLit
	end

NightfallCity_Gym_EventScript_KeepLit::
	setvar VAR_TEMP_2, 1
	return

NightfallCity_Gym_EventScript_OnLoad::
	call_if_eq VAR_TEMP_1, 1, NightfallCity_Gym_EventScript_BlueOn
	call_if_eq VAR_TEMP_2, 1, NightfallCity_Gym_EventScript_MoonOn
	end

NightfallCity_Gym_EventScript_BlueOn::
	setmetatile 11, 10, 0x286, 0
	setmetatile 11, 12, 0x286, 0
	setmetatile 18, 14, 0x286, 0
	setmetatile 9, 17, 0x286, 0
	setmetatile 7, 19, 0x286, 0
	setmetatile 15, 19, 0x286, 0
	setmetatile 13, 20, 0x286, 0
	setmetatile 5, 21, 0x286, 0
	setmetatile 17, 21, 0x286, 0
	setmetatile 4, 23, 0x286, 0
	setmetatile 7, 26, 0x286, 0
	setmetatile 4, 13, 0x287, 0
	setmetatile 7, 13, 0x287, 0
	setmetatile 15, 13, 0x287, 0
	setmetatile 3, 15, 0x287, 0
	setmetatile 13, 17, 0x287, 0
	setmetatile 3, 18, 0x287, 0
	setmetatile 19, 18, 0x287, 0
	setmetatile 9, 20, 0x287, 0
	setmetatile 18, 23, 0x287, 0
	setmetatile 15, 26, 0x287, 0
	setmetatile 11, 14, 0x28A, 1
	setmetatile 2, 20, 0x28A, 1
	setmetatile 20, 20, 0x28A, 1
	return

NightfallCity_Gym_EventScript_YellowOn::
	setmetatile 11, 10, 0x285, 0
	setmetatile 11, 12, 0x285, 0
	setmetatile 18, 14, 0x285, 0
	setmetatile 9, 17, 0x285, 0
	setmetatile 7, 19, 0x285, 0
	setmetatile 15, 19, 0x285, 0
	setmetatile 13, 20, 0x285, 0
	setmetatile 5, 21, 0x285, 0
	setmetatile 17, 21, 0x285, 0
	setmetatile 4, 23, 0x285, 0
	setmetatile 7, 26, 0x285, 0
	setmetatile 4, 13, 0x288, 0
	setmetatile 7, 13, 0x288, 0
	setmetatile 15, 13, 0x288, 0
	setmetatile 3, 15, 0x288, 0
	setmetatile 13, 17, 0x288, 0
	setmetatile 3, 18, 0x288, 0
	setmetatile 19, 18, 0x288, 0
	setmetatile 9, 20, 0x288, 0
	setmetatile 18, 23, 0x288, 0
	setmetatile 15, 26, 0x288, 0
	setmetatile 11, 14, 0x289, 1
	setmetatile 2, 20, 0x289, 1
	setmetatile 20, 20, 0x289, 1
	return

NightfallCity_Gym_EventScript_MoonOn::
	setmetatile 10, 4, 0x29F, 0
	setmetatile 11, 4, 0x2A0, 0
	setmetatile 12, 4, 0x2A1, 0
	setmetatile 10, 5, 0x2A2, 0
	setmetatile 11, 5, 0x2A3, 0
	setmetatile 12, 5, 0x2A4, 0
	setmetatile 10, 6, 0x2A5, 0
	setmetatile 11, 6, 0x2A6, 0
	setmetatile 12, 6, 0x2A7, 0
	return

NightfallCity_Gym_EventScript_Switch::
	lockall
	playse SE_SWITCH
	goto_if_eq VAR_TEMP_1, 0, NightfallCity_Gym_EventScript_ToBlue
	setvar VAR_TEMP_1, 0
	call NightfallCity_Gym_EventScript_YellowOn
	special DrawWholeMapView
	waitse
	msgbox NightfallCity_Gym_Text_Yellow
	releaseall
	end

NightfallCity_Gym_EventScript_ToBlue::
	setvar VAR_TEMP_1, 1
	call NightfallCity_Gym_EventScript_BlueOn
	special DrawWholeMapView
	waitse
	msgbox NightfallCity_Gym_Text_Blue
	releaseall
	end

NightfallCity_Gym_EventScript_Caught::
	lockall
	playse SE_PIN
	msgbox NightfallCity_Gym_Text_Caught
	closemessage
	warp MAP_NIGHTFALL_CITY_GYM, 11, 27
	waitstate
	releaseall
	end

NightfallCity_Gym_EventScript_StageLights::
	lockall
	setvar VAR_TEMP_2, 1
	msgbox NightfallCity_Gym_Text_Voice
	closemessage
	delay 30
	playse SE_SWITCH
	call NightfallCity_Gym_EventScript_MoonOn
	special DrawWholeMapView
	waitse
	delay 30
	applymovement 1, Common_Movement_FaceDown
	waitmovement 0
	msgbox NightfallCity_Gym_Text_Voice2
	releaseall
	end

NightfallCity_Gym_EventScript_ItemGym::
	finditem ITEM_BLACK_GLASSES
	end

NightfallCity_Gym_Text_Yellow:
	.string "Click! The YELLOW lights are on\n"
	.string "and the BLUE ones are off.$"

NightfallCity_Gym_Text_Blue:
	.string "Click! The BLUE lights are on\n"
	.string "and the YELLOW ones are off.$"

NightfallCity_Gym_Text_Caught:
	.string "The spotlight caught you!\p"
	.string "You were marched back to the\n"
	.string "door.$"

NightfallCity_Gym_Text_Voice:
	.string "???: Took you long enough.$"

NightfallCity_Gym_Text_Voice2:
	.string "???: Come up here. I want to\n"
	.string "see your face when you lose.$"
