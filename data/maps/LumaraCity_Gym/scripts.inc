LumaraCity_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, LumaraCity_Gym_OnLoad	@ gym room
	.byte 0

LumaraCity_Gym_EventScript_Dalton::
	trainerbattle_single TRAINER_JUGGLER_DALTON, LumaraCity_Gym_Text_DaltonIntro, LumaraCity_Gym_Text_DaltonDefeat
	msgbox LumaraCity_Gym_Text_DaltonPost, MSGBOX_AUTOCLOSE
	end

LumaraCity_Gym_Text_DaltonIntro:
	.string "Bzzt! You walked right into\n"
	.string "my circuit!$"

LumaraCity_Gym_Text_DaltonDefeat:
	.string "Overloaded…$"

LumaraCity_Gym_Text_DaltonPost:
	.string "The coils go back and forth.\n"
	.string "Follow the gaps.$"

LumaraCity_Gym_EventScript_Braxton::
	trainerbattle_single TRAINER_ENGINEER_BRAXTON, LumaraCity_Gym_Text_BraxtonIntro, LumaraCity_Gym_Text_BraxtonDefeat
	msgbox LumaraCity_Gym_Text_BraxtonPost, MSGBOX_AUTOCLOSE
	end

LumaraCity_Gym_Text_BraxtonIntro:
	.string "I wired this whole gym myself!$"

LumaraCity_Gym_Text_BraxtonDefeat:
	.string "My wiring failed!$"

LumaraCity_Gym_Text_BraxtonPost:
	.string "GROUND types shrug off\n"
	.string "ROYCE's shocks.$"

LumaraCity_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE05_GET, LumaraCity_Gym_EventScript_GymGuyWon
	msgbox LumaraCity_Gym_Text_GymGuy, MSGBOX_NPC
	end

LumaraCity_Gym_EventScript_GymGuyWon::
	msgbox LumaraCity_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

LumaraCity_Gym_EventScript_Leader::
	trainerbattle_single TRAINER_LEADER_ROYCE, LumaraCity_Gym_Text_LeaderIntro, LumaraCity_Gym_Text_LeaderDefeat, LumaraCity_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_ROYCE, LumaraCity_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmSurf	@ quest book
	call SH_EventScript_MegaRoyce	@ megas
	msgbox LumaraCity_Gym_Text_LeaderPost
	release
	end

LumaraCity_Gym_EventScript_Defeated::
	setflag FLAG_BADGE05_GET
	message LumaraCity_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto LumaraCity_Gym_EventScript_GiveTM

LumaraCity_Gym_EventScript_GiveTM::
	msgbox LumaraCity_Gym_Text_TakeThis
	checkitemspace ITEM_TM_SHOCK_WAVE
	goto_if_eq VAR_RESULT, FALSE, LumaraCity_Gym_EventScript_NoRoom
	giveitem ITEM_TM_SHOCK_WAVE
	setflag FLAG_GOT_TM_FROM_ROYCE
	msgbox LumaraCity_Gym_Text_ExplainTM
	call SH_EventScript_GiveHmSurf	@ quest book
	call SH_EventScript_MegaRoyce	@ megas
	release
	end

LumaraCity_Gym_EventScript_NoRoom::
	msgbox LumaraCity_Gym_Text_NoRoom
	release
	end

LumaraCity_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "ROYCE fights with ELECTRIC\n"
	.string "TERRAIN up the whole battle.\p"
	.string "GROUND types are your best\n"
	.string "bet. They don't mind shocks!$"

LumaraCity_Gym_Text_GymGuyWon:
	.string "You stopped the current!$"

LumaraCity_Gym_Text_LeaderIntro:
	.string "ROYCE: You feel that? The air\n"
	.string "hums in here!\p"
	.string "My POKéMON never stop moving.\n"
	.string "Try to keep up!$"

LumaraCity_Gym_Text_LeaderDefeat:
	.string "ROYCE: Whoa! You short-circuited\n"
	.string "my whole team!\p"
	.string "Here, the SPARK BADGE!$"

LumaraCity_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the SPARK BADGE\n"
	.string "from ROYCE!$"

LumaraCity_Gym_Text_TakeThis:
	.string "ROYCE: Take this, too.$"

LumaraCity_Gym_Text_ExplainTM:
	.string "SHOCK WAVE never misses.\n"
	.string "Handy, right?$"

LumaraCity_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

LumaraCity_Gym_Text_LeaderPost:
	.string "ROYCE: Keep your eyes on that\n"
	.string "tower, kid. Something's off.$"

@ --- gym room (dev_scripts/gen4/gyms.py) ---
LumaraCity_Gym_OnLoad:
	call_if_eq VAR_TEMP_1, 1, LumaraCity_Gym_EventScript_Set_reel1_1
	call_if_eq VAR_TEMP_1, 2, LumaraCity_Gym_EventScript_Set_reel1_2
	call_if_eq VAR_TEMP_2, 1, LumaraCity_Gym_EventScript_Set_reel2_1
	call_if_eq VAR_TEMP_2, 2, LumaraCity_Gym_EventScript_Set_reel2_2
	call_if_eq VAR_TEMP_4, 1, LumaraCity_Gym_EventScript_Set_reel3_1
	call_if_eq VAR_TEMP_4, 2, LumaraCity_Gym_EventScript_Set_reel3_2
	call_if_eq VAR_TEMP_5, 1, LumaraCity_Gym_EventScript_Set_gate_1
	end

LumaraCity_Gym_EventScript_Set_reel1_0::
	setmetatile 9, 1, 0x01E, 1
	setmetatile 10, 1, 0x01F, 1
	setmetatile 9, 2, 0x034, 1
	setmetatile 10, 2, 0x035, 1
	setmetatile 21, 14, 0x0E4, 1
	setmetatile 21, 15, 0x0A9, 1
	return

LumaraCity_Gym_EventScript_Set_reel1_1::
	setmetatile 9, 1, 0x139, 1
	setmetatile 10, 1, 0x13A, 1
	setmetatile 9, 2, 0x13B, 1
	setmetatile 10, 2, 0x13C, 1
	setmetatile 21, 14, 0x13D, 1
	setmetatile 21, 15, 0x13E, 1
	return

LumaraCity_Gym_EventScript_Set_reel1_2::
	setmetatile 9, 1, 0x13F, 1
	setmetatile 10, 1, 0x140, 1
	setmetatile 9, 2, 0x141, 1
	setmetatile 10, 2, 0x142, 1
	setmetatile 21, 14, 0x143, 1
	setmetatile 21, 15, 0x144, 1
	return

LumaraCity_Gym_EventScript_Set_reel2_0::
	setmetatile 11, 1, 0x020, 1
	setmetatile 12, 1, 0x021, 1
	setmetatile 12, 2, 0x037, 1
	setmetatile 3, 11, 0x0C2, 1
	setmetatile 3, 12, 0x0A9, 1
	return

LumaraCity_Gym_EventScript_Set_reel2_1::
	setmetatile 11, 1, 0x145, 1
	setmetatile 12, 1, 0x146, 1
	setmetatile 12, 2, 0x147, 1
	setmetatile 3, 11, 0x148, 1
	setmetatile 3, 12, 0x13E, 1
	return

LumaraCity_Gym_EventScript_Set_reel2_2::
	setmetatile 11, 1, 0x145, 1
	setmetatile 12, 1, 0x149, 1
	setmetatile 12, 2, 0x14A, 1
	setmetatile 3, 11, 0x14B, 1
	setmetatile 3, 12, 0x144, 1
	return

LumaraCity_Gym_EventScript_Set_reel3_0::
	setmetatile 14, 1, 0x01E, 1
	setmetatile 15, 1, 0x01F, 1
	setmetatile 14, 2, 0x039, 1
	setmetatile 15, 2, 0x03A, 1
	setmetatile 21, 8, 0x09F, 1
	setmetatile 21, 9, 0x0A9, 1
	return

LumaraCity_Gym_EventScript_Set_reel3_1::
	setmetatile 14, 1, 0x139, 1
	setmetatile 15, 1, 0x13A, 1
	setmetatile 14, 2, 0x14C, 1
	setmetatile 15, 2, 0x14D, 1
	setmetatile 21, 8, 0x14E, 1
	setmetatile 21, 9, 0x13E, 1
	return

LumaraCity_Gym_EventScript_Set_reel3_2::
	setmetatile 14, 1, 0x13F, 1
	setmetatile 15, 1, 0x140, 1
	setmetatile 14, 2, 0x14F, 1
	setmetatile 15, 2, 0x150, 1
	setmetatile 21, 8, 0x151, 1
	setmetatile 21, 9, 0x144, 1
	return

LumaraCity_Gym_EventScript_Set_gate_0::
	setmetatile 10, 6, 0x076, 0
	setmetatile 11, 6, 0x077, 0
	setmetatile 12, 6, 0x078, 0
	setmetatile 13, 6, 0x079, 0
	setmetatile 14, 6, 0x07A, 0
	setmetatile 10, 7, 0x086, 0
	setmetatile 11, 7, 0x087, 0
	setmetatile 12, 7, 0x088, 0
	setmetatile 13, 7, 0x089, 0
	setmetatile 14, 7, 0x08A, 0
	setmetatile 10, 8, 0x098, 1
	setmetatile 11, 8, 0x099, 1
	setmetatile 12, 8, 0x09A, 1
	setmetatile 13, 8, 0x09B, 1
	setmetatile 14, 8, 0x09C, 1
	return

LumaraCity_Gym_EventScript_Set_gate_1::
	setmetatile 10, 6, 0x152, 0
	setmetatile 11, 6, 0x153, 0
	setmetatile 12, 6, 0x154, 0
	setmetatile 13, 6, 0x155, 0
	setmetatile 14, 6, 0x156, 0
	setmetatile 10, 7, 0x157, 0
	setmetatile 11, 7, 0x158, 0
	setmetatile 12, 7, 0x159, 0
	setmetatile 13, 7, 0x15A, 0
	setmetatile 14, 7, 0x157, 0
	setmetatile 10, 8, 0x15B, 1
	setmetatile 11, 8, 0x15C, 0
	setmetatile 12, 8, 0x15D, 0
	setmetatile 13, 8, 0x15E, 0
	setmetatile 14, 8, 0x15B, 1
	return

LumaraCity_Gym_EventScript_Reel1::
	lockall
	goto_if_eq VAR_TEMP_5, 1, LumaraCity_Gym_EventScript_ReelsLocked
	msgbox LumaraCity_Gym_Text_Reel1, MSGBOX_DEFAULT
	closemessage
	playse SE_CLICK
	addvar VAR_TEMP_1, 1
	goto_if_eq VAR_TEMP_1, 1, LumaraCity_Gym_EventScript_Reel1Coin
	goto_if_eq VAR_TEMP_1, 2, LumaraCity_Gym_EventScript_Reel1Bolt
	setvar VAR_TEMP_1, 0
	call LumaraCity_Gym_EventScript_Set_reel1_0
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Star, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_EventScript_Reel1Coin::
	call LumaraCity_Gym_EventScript_Set_reel1_1
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Coin, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_EventScript_Reel1Bolt::
	call LumaraCity_Gym_EventScript_Set_reel1_2
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Bolt, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_Text_Reel1:
	.string "This console turns the left\n"
	.string "reel above the stage.\p"
	.string "You pull the lever…$"

LumaraCity_Gym_EventScript_Reel2::
	lockall
	goto_if_eq VAR_TEMP_5, 1, LumaraCity_Gym_EventScript_ReelsLocked
	msgbox LumaraCity_Gym_Text_Reel2, MSGBOX_DEFAULT
	closemessage
	playse SE_CLICK
	addvar VAR_TEMP_2, 1
	goto_if_eq VAR_TEMP_2, 1, LumaraCity_Gym_EventScript_Reel2Coin
	goto_if_eq VAR_TEMP_2, 2, LumaraCity_Gym_EventScript_Reel2Bolt
	setvar VAR_TEMP_2, 0
	call LumaraCity_Gym_EventScript_Set_reel2_0
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Star, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_EventScript_Reel2Coin::
	call LumaraCity_Gym_EventScript_Set_reel2_1
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Coin, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_EventScript_Reel2Bolt::
	call LumaraCity_Gym_EventScript_Set_reel2_2
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Bolt, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_Text_Reel2:
	.string "This console turns the middle\n"
	.string "reel above the stage.\p"
	.string "You pull the lever…$"

LumaraCity_Gym_EventScript_Reel3::
	lockall
	goto_if_eq VAR_TEMP_5, 1, LumaraCity_Gym_EventScript_ReelsLocked
	msgbox LumaraCity_Gym_Text_Reel3, MSGBOX_DEFAULT
	closemessage
	playse SE_CLICK
	addvar VAR_TEMP_4, 1
	goto_if_eq VAR_TEMP_4, 1, LumaraCity_Gym_EventScript_Reel3Coin
	goto_if_eq VAR_TEMP_4, 2, LumaraCity_Gym_EventScript_Reel3Bolt
	setvar VAR_TEMP_4, 0
	call LumaraCity_Gym_EventScript_Set_reel3_0
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Star, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_EventScript_Reel3Coin::
	call LumaraCity_Gym_EventScript_Set_reel3_1
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Coin, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_EventScript_Reel3Bolt::
	call LumaraCity_Gym_EventScript_Set_reel3_2
	special DrawWholeMapView
	msgbox LumaraCity_Gym_Text_Bolt, MSGBOX_DEFAULT
	goto LumaraCity_Gym_EventScript_ReelDone
	end

LumaraCity_Gym_Text_Reel3:
	.string "This console turns the right\n"
	.string "reel above the stage.\p"
	.string "You pull the lever…$"

LumaraCity_Gym_EventScript_ReelDone::
	goto_if_ne VAR_TEMP_1, 2, LumaraCity_Gym_EventScript_ReelEnd
	goto_if_ne VAR_TEMP_2, 2, LumaraCity_Gym_EventScript_ReelEnd
	goto_if_ne VAR_TEMP_4, 2, LumaraCity_Gym_EventScript_ReelEnd
	closemessage
	setvar VAR_TEMP_5, 1
	call LumaraCity_Gym_EventScript_Set_gate_1
	special DrawWholeMapView
	playse SE_SUCCESS
	waitse
	msgbox LumaraCity_Gym_Text_Jackpot, MSGBOX_DEFAULT
LumaraCity_Gym_EventScript_ReelEnd::
	closemessage
	releaseall
	end

LumaraCity_Gym_EventScript_ReelsLocked::
	msgbox LumaraCity_Gym_Text_ReelsLocked, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

LumaraCity_Gym_EventScript_Coil::
	goto_if_eq VAR_TEMP_5, 1, LumaraCity_Gym_EventScript_CoilOff
	msgbox LumaraCity_Gym_Text_Coil, MSGBOX_SIGN
	end

LumaraCity_Gym_EventScript_CoilOff::
	msgbox LumaraCity_Gym_Text_CoilOff, MSGBOX_SIGN
	end

LumaraCity_Gym_Text_Star:
	.string "The reel stops on a STAR.$"

LumaraCity_Gym_Text_Coin:
	.string "The reel stops on a COIN.$"

LumaraCity_Gym_Text_Bolt:
	.string "The reel stops on a BOLT!$"

LumaraCity_Gym_Text_Jackpot:
	.string "BOLT, BOLT, BOLT!\p"
	.string "The current at the stage steps\n"
	.string "is off!$"

LumaraCity_Gym_Text_ReelsLocked:
	.string "Three BOLTS! The reels are\n"
	.string "locked in place.$"

LumaraCity_Gym_Text_Coil:
	.string "Zzzt! The current blocks the way\n"
	.string "to the stage.\p"
	.string "A plate says: “Three BOLTS cut\n"
	.string "the power.”$"

LumaraCity_Gym_Text_CoilOff:
	.string "The big coil is quiet now.$"

LumaraCity_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE05_GET, LumaraCity_Gym_EventScript_StatueWon
	msgbox LumaraCity_Gym_Text_Statue, MSGBOX_SIGN
	end

LumaraCity_Gym_EventScript_StatueWon::
	msgbox LumaraCity_Gym_Text_StatueWon, MSGBOX_SIGN
	end

LumaraCity_Gym_Text_Statue:
	.string "LUMARA POKéMON GYM\n"
	.string "LEADER: ROYCE$"

LumaraCity_Gym_Text_StatueWon:
	.string "LUMARA POKéMON GYM\n"
	.string "LEADER: ROYCE\p"
	.string "WINNING TRAINERS: {PLAYER}$"
@ --- end of gym room ---
