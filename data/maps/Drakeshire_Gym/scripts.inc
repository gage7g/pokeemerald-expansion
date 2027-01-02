Drakeshire_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, Drakeshire_Gym_OnLoad	@ gym room
	.byte 0

Drakeshire_Gym_EventScript_Phil::
	trainerbattle_single TRAINER_TAMER_PHIL, Drakeshire_Gym_Text_PhilIntro, Drakeshire_Gym_Text_PhilDefeat
	msgbox Drakeshire_Gym_Text_PhilPost, MSGBOX_AUTOCLOSE
	end

Drakeshire_Gym_Text_PhilIntro:
	.string "The clan's dragons answer only\n"
	.string "to the worthy!$"

Drakeshire_Gym_Text_PhilDefeat:
	.string "You're worthy, I guess.$"

Drakeshire_Gym_Text_PhilPost:
	.string "ICE and FAIRY moves are a\n"
	.string "dragon's worst fear.$"

Drakeshire_Gym_EventScript_Edgar::
	trainerbattle_single TRAINER_TAMER_EDGAR, Drakeshire_Gym_Text_EdgarIntro, Drakeshire_Gym_Text_EdgarDefeat
	msgbox Drakeshire_Gym_Text_EdgarPost, MSGBOX_AUTOCLOSE
	end

Drakeshire_Gym_Text_EdgarIntro:
	.string "Feel the dragon's fire!$"

Drakeshire_Gym_Text_EdgarDefeat:
	.string "Burnt out…$"

Drakeshire_Gym_Text_EdgarPost:
	.string "VENESSA's ace can MEGA EVOLVE.\n"
	.string "Be ready.$"

Drakeshire_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE07_GET, Drakeshire_Gym_EventScript_GymGuyWon
	msgbox Drakeshire_Gym_Text_GymGuy, MSGBOX_NPC
	end

Drakeshire_Gym_EventScript_GymGuyWon::
	msgbox Drakeshire_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

Drakeshire_Gym_EventScript_Leader::
	goto_if_set FLAG_BADGE07_GET, Drakeshire_Gym_EventScript_LeaderReady	@ capture
	goto_if_unset FLAG_SH_HELIX_RULE, SH_EventScript_VenessaWaits	@ capture
Drakeshire_Gym_EventScript_LeaderReady::	@ capture
	trainerbattle_single TRAINER_LEADER_VENESSA, Drakeshire_Gym_Text_LeaderIntro, Drakeshire_Gym_Text_LeaderDefeat, Drakeshire_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_VENESSA, Drakeshire_Gym_EventScript_GiveTM
	call SH_EventScript_MegaVenessa	@ megas
	msgbox Drakeshire_Gym_Text_LeaderPost
	goto_if_lt VAR_SH_FINALE, SHF_ST_PIKE, SHF_EventScript_VenessaSends	@ raid
	release
	end

Drakeshire_Gym_EventScript_Defeated::
	setflag FLAG_BADGE07_GET
	message Drakeshire_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto Drakeshire_Gym_EventScript_GiveTM

Drakeshire_Gym_EventScript_GiveTM::
	msgbox Drakeshire_Gym_Text_TakeThis
	checkitemspace ITEM_TM_DRAGON_CLAW
	goto_if_eq VAR_RESULT, FALSE, Drakeshire_Gym_EventScript_NoRoom
	giveitem ITEM_TM_DRAGON_CLAW
	setflag FLAG_GOT_TM_FROM_VENESSA
	msgbox Drakeshire_Gym_Text_ExplainTM
	call SH_EventScript_MegaVenessa	@ megas
	goto_if_lt VAR_SH_FINALE, SHF_ST_PIKE, SHF_EventScript_VenessaSends	@ raid
	release
	end

Drakeshire_Gym_EventScript_NoRoom::
	msgbox Drakeshire_Gym_Text_NoRoom
	goto_if_lt VAR_SH_FINALE, SHF_ST_PIKE, SHF_EventScript_VenessaSends	@ raid
	release
	end

Drakeshire_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "VENESSA's dragons hit hard and\n"
	.string "fast. Bring ICE and FAIRY moves!$"

Drakeshire_Gym_Text_GymGuyWon:
	.string "A real dragon tamer!$"

Drakeshire_Gym_Text_LeaderIntro:
	.string "VENESSA: I am VENESSA, heir of the\n"
	.string "dragon clan.\p"
	.string "Only those my dragons respect\n"
	.string "may pass. Prove yourself!$"

Drakeshire_Gym_Text_LeaderDefeat:
	.string "VENESSA: …My dragons bow to you.\p"
	.string "Take the DRAKE BADGE, with\n"
	.string "the clan's respect.$"

Drakeshire_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the DRAKE BADGE\n"
	.string "from VENESSA!$"

Drakeshire_Gym_Text_TakeThis:
	.string "VENESSA: Take this, too.$"

Drakeshire_Gym_Text_ExplainTM:
	.string "DRAGON CLAW slashes with\n"
	.string "a dragon's full power.$"

Drakeshire_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

Drakeshire_Gym_Text_LeaderPost:
	.string "VENESSA: If HELIX comes for our\n"
	.string "dragons again, I'll be ready.\l"
	.string "I hope you will be too.$"

@ --- gym room (dev_scripts/gen4/gyms.py) ---
Drakeshire_Gym_OnLoad:
	call_if_eq VAR_TEMP_2, 1, Drakeshire_Gym_EventScript_Set_orb1_1
	call_if_eq VAR_TEMP_4, 1, Drakeshire_Gym_EventScript_Set_orb2_1
	call_if_eq VAR_TEMP_5, 1, Drakeshire_Gym_EventScript_Set_orb3_1
	call_if_eq VAR_TEMP_6, 1, Drakeshire_Gym_EventScript_Set_head1_1
	call_if_eq VAR_TEMP_7, 1, Drakeshire_Gym_EventScript_Set_head2_1
	call_if_eq VAR_TEMP_8, 1, Drakeshire_Gym_EventScript_Set_head3_1
	call_if_eq VAR_TEMP_9, 1, Drakeshire_Gym_EventScript_Set_gate_1
	end

Drakeshire_Gym_EventScript_Set_orb1_0::
	setmetatile 3, 17, 0x0FF, 0
	return

Drakeshire_Gym_EventScript_Set_orb1_1::
	setmetatile 3, 17, 0x180, 0
	return

Drakeshire_Gym_EventScript_Set_orb2_0::
	setmetatile 21, 17, 0x109, 0
	return

Drakeshire_Gym_EventScript_Set_orb2_1::
	setmetatile 21, 17, 0x181, 0
	return

Drakeshire_Gym_EventScript_Set_orb3_0::
	setmetatile 12, 19, 0x121, 0
	return

Drakeshire_Gym_EventScript_Set_orb3_1::
	setmetatile 12, 19, 0x182, 0
	return

Drakeshire_Gym_EventScript_Set_head1_0::
	setmetatile 17, 10, 0x0A8, 0
	setmetatile 18, 10, 0x0A9, 0
	setmetatile 19, 10, 0x0AA, 0
	setmetatile 18, 11, 0x0BE, 1
	setmetatile 18, 12, 0x0C6, 0
	return

Drakeshire_Gym_EventScript_Set_head1_1::
	setmetatile 17, 10, 0x183, 0
	setmetatile 18, 10, 0x184, 0
	setmetatile 19, 10, 0x185, 0
	setmetatile 18, 11, 0x186, 1
	setmetatile 18, 12, 0x187, 0
	return

Drakeshire_Gym_EventScript_Set_head2_0::
	setmetatile 5, 10, 0x0A8, 0
	setmetatile 6, 10, 0x0A9, 0
	setmetatile 7, 10, 0x0AA, 0
	setmetatile 6, 11, 0x0B8, 1
	setmetatile 6, 12, 0x0C6, 0
	return

Drakeshire_Gym_EventScript_Set_head2_1::
	setmetatile 5, 10, 0x188, 0
	setmetatile 6, 10, 0x189, 0
	setmetatile 7, 10, 0x18A, 0
	setmetatile 6, 11, 0x18B, 1
	setmetatile 6, 12, 0x18C, 0
	return

Drakeshire_Gym_EventScript_Set_head3_0::
	setmetatile 11, 13, 0x0D1, 0
	setmetatile 12, 13, 0x0A9, 0
	setmetatile 13, 13, 0x0D2, 0
	setmetatile 12, 14, 0x0DD, 1
	setmetatile 12, 15, 0x0C6, 0
	return

Drakeshire_Gym_EventScript_Set_head3_1::
	setmetatile 11, 13, 0x18D, 0
	setmetatile 12, 13, 0x18E, 0
	setmetatile 13, 13, 0x18F, 0
	setmetatile 12, 14, 0x190, 1
	setmetatile 12, 15, 0x191, 0
	return

Drakeshire_Gym_EventScript_Set_gate_0::
	setmetatile 11, 7, 0x076, 0
	setmetatile 12, 7, 0x077, 0
	setmetatile 13, 7, 0x078, 0
	setmetatile 11, 8, 0x088, 0
	setmetatile 12, 8, 0x089, 0
	setmetatile 13, 8, 0x08A, 0
	setmetatile 11, 9, 0x09C, 1
	setmetatile 12, 9, 0x09D, 1
	setmetatile 13, 9, 0x09E, 1
	return

Drakeshire_Gym_EventScript_Set_gate_1::
	setmetatile 11, 7, 0x054, 0
	setmetatile 12, 7, 0x055, 0
	setmetatile 13, 7, 0x056, 0
	setmetatile 11, 8, 0x054, 0
	setmetatile 12, 8, 0x16A, 0
	setmetatile 13, 8, 0x056, 0
	setmetatile 11, 9, 0x192, 0
	setmetatile 12, 9, 0x193, 0
	setmetatile 13, 9, 0x194, 0
	return

Drakeshire_Gym_EventScript_Orb1::
	lockall
	goto_if_eq VAR_TEMP_1, 1, Drakeshire_Gym_EventScript_Orb1Return
	goto_if_eq VAR_TEMP_2, 1, Drakeshire_Gym_EventScript_StandEmpty
	goto_if_ne VAR_TEMP_1, 0, Drakeshire_Gym_EventScript_HandsFull
	setvar VAR_TEMP_2, 1
	setvar VAR_TEMP_1, 1
	call Drakeshire_Gym_EventScript_Set_orb1_1
	special DrawWholeMapView
	playse SE_PIN
	msgbox Drakeshire_Gym_Text_Orb1Take, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Orb1Return::
	setvar VAR_TEMP_2, 0
	setvar VAR_TEMP_1, 0
	call Drakeshire_Gym_EventScript_Set_orb1_0
	special DrawWholeMapView
	msgbox Drakeshire_Gym_Text_Orb1Return, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Head1::
	lockall
	goto_if_eq VAR_TEMP_6, 1, Drakeshire_Gym_EventScript_HeadFull
	goto_if_eq VAR_TEMP_1, 0, Drakeshire_Gym_EventScript_Head1Look
	goto_if_ne VAR_TEMP_1, 1, Drakeshire_Gym_EventScript_HeadWrong
	setvar VAR_TEMP_6, 1
	setvar VAR_TEMP_1, 0
	call Drakeshire_Gym_EventScript_Set_head1_1
	special DrawWholeMapView
	playse SE_UNLOCK
	msgbox Drakeshire_Gym_Text_Head1Set, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_HeadsCheck
	end

Drakeshire_Gym_EventScript_Head1Look::
	msgbox Drakeshire_Gym_Text_Head1Look, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_Text_Orb1Take:
	.string "You lift the RED ORB from its\n"
	.string "stand. It is warm.\p"
	.string "You can carry one at a time.$"

Drakeshire_Gym_Text_Orb1Return:
	.string "You put the RED ORB back.$"

Drakeshire_Gym_Text_Head1Set:
	.string "You lay the RED ORB between\n"
	.string "the stone jaws. The eyes light up!$"

Drakeshire_Gym_Text_Head1Look:
	.string "A stone dragon with open jaws.\p"
	.string "A RED plate shines below it.$"

Drakeshire_Gym_EventScript_Orb2::
	lockall
	goto_if_eq VAR_TEMP_1, 2, Drakeshire_Gym_EventScript_Orb2Return
	goto_if_eq VAR_TEMP_4, 1, Drakeshire_Gym_EventScript_StandEmpty
	goto_if_ne VAR_TEMP_1, 0, Drakeshire_Gym_EventScript_HandsFull
	setvar VAR_TEMP_4, 1
	setvar VAR_TEMP_1, 2
	call Drakeshire_Gym_EventScript_Set_orb2_1
	special DrawWholeMapView
	playse SE_PIN
	msgbox Drakeshire_Gym_Text_Orb2Take, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Orb2Return::
	setvar VAR_TEMP_4, 0
	setvar VAR_TEMP_1, 0
	call Drakeshire_Gym_EventScript_Set_orb2_0
	special DrawWholeMapView
	msgbox Drakeshire_Gym_Text_Orb2Return, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Head2::
	lockall
	goto_if_eq VAR_TEMP_7, 1, Drakeshire_Gym_EventScript_HeadFull
	goto_if_eq VAR_TEMP_1, 0, Drakeshire_Gym_EventScript_Head2Look
	goto_if_ne VAR_TEMP_1, 2, Drakeshire_Gym_EventScript_HeadWrong
	setvar VAR_TEMP_7, 1
	setvar VAR_TEMP_1, 0
	call Drakeshire_Gym_EventScript_Set_head2_1
	special DrawWholeMapView
	playse SE_UNLOCK
	msgbox Drakeshire_Gym_Text_Head2Set, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_HeadsCheck
	end

Drakeshire_Gym_EventScript_Head2Look::
	msgbox Drakeshire_Gym_Text_Head2Look, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_Text_Orb2Take:
	.string "You lift the BLUE ORB from its\n"
	.string "stand. It is warm.\p"
	.string "You can carry one at a time.$"

Drakeshire_Gym_Text_Orb2Return:
	.string "You put the BLUE ORB back.$"

Drakeshire_Gym_Text_Head2Set:
	.string "You lay the BLUE ORB between\n"
	.string "the stone jaws. The eyes light up!$"

Drakeshire_Gym_Text_Head2Look:
	.string "A stone dragon with open jaws.\p"
	.string "A BLUE plate shines below it.$"

Drakeshire_Gym_EventScript_Orb3::
	lockall
	goto_if_eq VAR_TEMP_1, 3, Drakeshire_Gym_EventScript_Orb3Return
	goto_if_eq VAR_TEMP_5, 1, Drakeshire_Gym_EventScript_StandEmpty
	goto_if_ne VAR_TEMP_1, 0, Drakeshire_Gym_EventScript_HandsFull
	setvar VAR_TEMP_5, 1
	setvar VAR_TEMP_1, 3
	call Drakeshire_Gym_EventScript_Set_orb3_1
	special DrawWholeMapView
	playse SE_PIN
	msgbox Drakeshire_Gym_Text_Orb3Take, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Orb3Return::
	setvar VAR_TEMP_5, 0
	setvar VAR_TEMP_1, 0
	call Drakeshire_Gym_EventScript_Set_orb3_0
	special DrawWholeMapView
	msgbox Drakeshire_Gym_Text_Orb3Return, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Head3::
	lockall
	goto_if_eq VAR_TEMP_8, 1, Drakeshire_Gym_EventScript_HeadFull
	goto_if_eq VAR_TEMP_1, 0, Drakeshire_Gym_EventScript_Head3Look
	goto_if_ne VAR_TEMP_1, 3, Drakeshire_Gym_EventScript_HeadWrong
	setvar VAR_TEMP_8, 1
	setvar VAR_TEMP_1, 0
	call Drakeshire_Gym_EventScript_Set_head3_1
	special DrawWholeMapView
	playse SE_UNLOCK
	msgbox Drakeshire_Gym_Text_Head3Set, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_HeadsCheck
	end

Drakeshire_Gym_EventScript_Head3Look::
	msgbox Drakeshire_Gym_Text_Head3Look, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_Text_Orb3Take:
	.string "You lift the GREEN ORB from its\n"
	.string "stand. It is warm.\p"
	.string "You can carry one at a time.$"

Drakeshire_Gym_Text_Orb3Return:
	.string "You put the GREEN ORB back.$"

Drakeshire_Gym_Text_Head3Set:
	.string "You lay the GREEN ORB between\n"
	.string "the stone jaws. The eyes light up!$"

Drakeshire_Gym_Text_Head3Look:
	.string "A stone dragon with open jaws.\p"
	.string "A GREEN plate shines below it.$"

Drakeshire_Gym_EventScript_HeadsCheck::
	goto_if_ne VAR_TEMP_6, 1, Drakeshire_Gym_EventScript_OrbEnd
	goto_if_ne VAR_TEMP_7, 1, Drakeshire_Gym_EventScript_OrbEnd
	goto_if_ne VAR_TEMP_8, 1, Drakeshire_Gym_EventScript_OrbEnd
	closemessage
	setvar VAR_TEMP_9, 1
	call Drakeshire_Gym_EventScript_Set_gate_1
	special DrawWholeMapView
	playse SE_TRUCK_DOOR
	waitse
	msgbox Drakeshire_Gym_Text_ClawsOpen, MSGBOX_DEFAULT
Drakeshire_Gym_EventScript_OrbEnd::
	closemessage
	releaseall
	end

Drakeshire_Gym_EventScript_StandEmpty::
	msgbox Drakeshire_Gym_Text_StandEmpty, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_HandsFull::
	msgbox Drakeshire_Gym_Text_HandsFull, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_HeadFull::
	msgbox Drakeshire_Gym_Text_HeadFull, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_HeadWrong::
	msgbox Drakeshire_Gym_Text_HeadWrong, MSGBOX_DEFAULT
	goto Drakeshire_Gym_EventScript_OrbEnd
	end

Drakeshire_Gym_EventScript_Claws::
	goto_if_eq VAR_TEMP_9, 1, Drakeshire_Gym_EventScript_ClawsDown
	msgbox Drakeshire_Gym_Text_Claws, MSGBOX_SIGN
Drakeshire_Gym_EventScript_ClawsDown::
	end

Drakeshire_Gym_Text_ClawsOpen:
	.string "The floor shakes…\p"
	.string "The stone claws sink into the\n"
	.string "ground. The way is open!$"

Drakeshire_Gym_Text_StandEmpty:
	.string "The golden stand is empty.$"

Drakeshire_Gym_Text_HandsFull:
	.string "You already carry an ORB.\p"
	.string "You can carry one at a time.$"

Drakeshire_Gym_Text_HeadFull:
	.string "The dragon guards its ORB.\n"
	.string "Its eyes glow softly.$"

Drakeshire_Gym_Text_HeadWrong:
	.string "The stone jaws do not take it.\p"
	.string "The colour does not match the\n"
	.string "plate below.$"

Drakeshire_Gym_Text_Claws:
	.string "Stone claws bar the way.\p"
	.string "Words are cut into the floor:\n"
	.string "“Give each dragon its own ORB.”$"

Drakeshire_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE07_GET, Drakeshire_Gym_EventScript_StatueWon
	msgbox Drakeshire_Gym_Text_Statue, MSGBOX_SIGN
	end

Drakeshire_Gym_EventScript_StatueWon::
	msgbox Drakeshire_Gym_Text_StatueWon, MSGBOX_SIGN
	end

Drakeshire_Gym_Text_Statue:
	.string "DRAKESHIRE POKéMON GYM\n"
	.string "LEADER: VENESSA$"

Drakeshire_Gym_Text_StatueWon:
	.string "DRAKESHIRE POKéMON GYM\n"
	.string "LEADER: VENESSA\p"
	.string "WINNING TRAINERS: {PLAYER}$"
@ --- end of gym room ---
