DuskmurkTown_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, DuskmurkTown_Gym_OnLoad	@ gym room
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
	.string "Your BAG is full.$"

DuskmurkTown_Gym_Text_MarleyPostBattle:
	.string "MARLEY: The marsh will remember you.$"

@ --- gym room (dev_scripts/gen4/gyms.py) ---
DuskmurkTown_Gym_OnLoad:
	call_if_eq VAR_TEMP_1, 1, DuskmurkTown_Gym_EventScript_Set_lamp1_1
	call_if_eq VAR_TEMP_2, 1, DuskmurkTown_Gym_EventScript_Set_lamp2_1
	call_if_eq VAR_TEMP_4, 1, DuskmurkTown_Gym_EventScript_Set_lamp3_1
	end

DuskmurkTown_Gym_EventScript_Set_lamp1_0::
	setmetatile 10, 16, 0x12F, 1
	setmetatile 11, 16, 0x130, 1
	setmetatile 12, 16, 0x12F, 1
	setmetatile 10, 17, 0x13C, 0
	setmetatile 11, 17, 0x13D, 1
	setmetatile 12, 17, 0x13C, 0
	setmetatile 1, 18, 0x142, 1
	setmetatile 2, 18, 0x143, 0
	setmetatile 3, 18, 0x144, 1
	setmetatile 10, 18, 0x14B, 0
	setmetatile 11, 18, 0x14C, 0
	setmetatile 12, 18, 0x14B, 0
	setmetatile 1, 19, 0x155, 1
	setmetatile 2, 19, 0x156, 1
	setmetatile 3, 19, 0x157, 1
	setmetatile 2, 20, 0x166, 0
	setmetatile 3, 20, 0x167, 1
	return

DuskmurkTown_Gym_EventScript_Set_lamp1_1::
	setmetatile 10, 16, 0x1DA, 1
	setmetatile 11, 16, 0x1DB, 1
	setmetatile 12, 16, 0x1DC, 1
	setmetatile 10, 17, 0x1DD, 0
	setmetatile 11, 17, 0x1DE, 1
	setmetatile 12, 17, 0x1DF, 0
	setmetatile 1, 18, 0x098, 1
	setmetatile 2, 18, 0x12B, 0
	setmetatile 3, 18, 0x1E0, 1
	setmetatile 10, 18, 0x1E1, 0
	setmetatile 11, 18, 0x1E2, 0
	setmetatile 12, 18, 0x1E3, 0
	setmetatile 1, 19, 0x1E4, 1
	setmetatile 2, 19, 0x136, 0
	setmetatile 3, 19, 0x1E5, 1
	setmetatile 2, 20, 0x12B, 0
	setmetatile 3, 20, 0x09C, 1
	return

DuskmurkTown_Gym_EventScript_Set_lamp2_0::
	setmetatile 3, 7, 0x086, 0
	setmetatile 4, 7, 0x087, 1
	setmetatile 5, 7, 0x088, 1
	setmetatile 3, 8, 0x09A, 0
	setmetatile 4, 8, 0x09B, 1
	setmetatile 5, 8, 0x09C, 1
	setmetatile 3, 9, 0x0AB, 0
	setmetatile 4, 9, 0x0AC, 0
	setmetatile 5, 9, 0x0AD, 0
	setmetatile 20, 18, 0x153, 0
	setmetatile 21, 18, 0x154, 1
	setmetatile 19, 19, 0x163, 1
	setmetatile 20, 19, 0x164, 1
	setmetatile 21, 19, 0x165, 1
	setmetatile 20, 20, 0x166, 0
	setmetatile 21, 20, 0x16E, 1
	return

DuskmurkTown_Gym_EventScript_Set_lamp2_1::
	setmetatile 3, 7, 0x1E6, 0
	setmetatile 4, 7, 0x1E7, 1
	setmetatile 5, 7, 0x1E8, 1
	setmetatile 3, 8, 0x1E9, 0
	setmetatile 4, 8, 0x1EA, 1
	setmetatile 5, 8, 0x1EB, 1
	setmetatile 3, 9, 0x1EC, 0
	setmetatile 4, 9, 0x1ED, 0
	setmetatile 5, 9, 0x1EE, 0
	setmetatile 20, 18, 0x12B, 0
	setmetatile 21, 18, 0x098, 1
	setmetatile 19, 19, 0x0CD, 1
	setmetatile 20, 19, 0x136, 0
	setmetatile 21, 19, 0x098, 1
	setmetatile 20, 20, 0x12B, 0
	setmetatile 21, 20, 0x098, 1
	return

DuskmurkTown_Gym_EventScript_Set_lamp3_0::
	setmetatile 17, 7, 0x093, 1
	setmetatile 18, 7, 0x094, 1
	setmetatile 19, 7, 0x095, 0
	setmetatile 17, 8, 0x0A5, 1
	setmetatile 18, 8, 0x0A6, 1
	setmetatile 19, 8, 0x0A7, 0
	setmetatile 9, 9, 0x0B1, 1
	setmetatile 10, 9, 0x0B2, 0
	setmetatile 11, 9, 0x0B3, 0
	setmetatile 12, 9, 0x0B4, 0
	setmetatile 13, 9, 0x0B5, 1
	setmetatile 17, 9, 0x0B9, 0
	setmetatile 18, 9, 0x0BA, 0
	setmetatile 19, 9, 0x0AB, 0
	setmetatile 9, 10, 0x0C4, 1
	setmetatile 10, 10, 0x0C5, 1
	setmetatile 11, 10, 0x0C6, 1
	setmetatile 12, 10, 0x0C7, 1
	setmetatile 13, 10, 0x0C8, 1
	setmetatile 10, 11, 0x0D7, 0
	setmetatile 11, 11, 0x0D8, 0
	setmetatile 12, 11, 0x0D9, 0
	setmetatile 13, 11, 0x0DA, 1
	return

DuskmurkTown_Gym_EventScript_Set_lamp3_1::
	setmetatile 17, 7, 0x1EF, 1
	setmetatile 18, 7, 0x1F0, 1
	setmetatile 19, 7, 0x1F1, 0
	setmetatile 17, 8, 0x1F2, 1
	setmetatile 18, 8, 0x1F3, 1
	setmetatile 19, 8, 0x1F4, 0
	setmetatile 9, 9, 0x1F5, 1
	setmetatile 10, 9, 0x1F6, 0
	setmetatile 11, 9, 0x068, 0
	setmetatile 12, 9, 0x1F7, 0
	setmetatile 13, 9, 0x1F8, 1
	setmetatile 17, 9, 0x1F9, 0
	setmetatile 18, 9, 0x1FA, 0
	setmetatile 19, 9, 0x1FB, 0
	setmetatile 9, 10, 0x1FC, 1
	setmetatile 10, 10, 0x1FD, 0
	setmetatile 11, 10, 0x056, 0
	setmetatile 12, 10, 0x1FE, 0
	setmetatile 13, 10, 0x1FF, 1
	setmetatile 10, 11, 0x200, 0
	setmetatile 11, 11, 0x068, 0
	setmetatile 12, 11, 0x201, 0
	setmetatile 13, 11, 0x202, 1
	return

DuskmurkTown_Gym_EventScript_Lamp1::
	lockall
	goto_if_eq VAR_TEMP_1, 1, DuskmurkTown_Gym_EventScript_LampLit
	msgbox DuskmurkTown_Gym_Text_LampDark, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_1, 1
	call DuskmurkTown_Gym_EventScript_Set_lamp1_1
	special DrawWholeMapView
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox DuskmurkTown_Gym_Text_Lamp1, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

DuskmurkTown_Gym_Text_Lamp1:
	.string "Warm light spreads.\p"
	.string "The brambles on the west side\n"
	.string "shrink back!$"

DuskmurkTown_Gym_EventScript_Lamp2::
	lockall
	goto_if_eq VAR_TEMP_2, 1, DuskmurkTown_Gym_EventScript_LampLit
	msgbox DuskmurkTown_Gym_Text_LampDark, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_2, 1
	call DuskmurkTown_Gym_EventScript_Set_lamp2_1
	special DrawWholeMapView
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox DuskmurkTown_Gym_Text_Lamp2, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

DuskmurkTown_Gym_Text_Lamp2:
	.string "Warm light spreads.\p"
	.string "The brambles on the east side\n"
	.string "shrink back!$"

DuskmurkTown_Gym_EventScript_Lamp3::
	lockall
	goto_if_eq VAR_TEMP_4, 1, DuskmurkTown_Gym_EventScript_LampLit
	msgbox DuskmurkTown_Gym_Text_LampDark, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_4, 1
	call DuskmurkTown_Gym_EventScript_Set_lamp3_1
	special DrawWholeMapView
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox DuskmurkTown_Gym_Text_Lamp3, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

DuskmurkTown_Gym_Text_Lamp3:
	.string "Warm light spreads.\p"
	.string "The brambles on the sand path\n"
	.string "shrink back!$"

DuskmurkTown_Gym_EventScript_LampLit::
	msgbox DuskmurkTown_Gym_Text_LampLit, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

DuskmurkTown_Gym_Text_LampDark:
	.string "A cold garden lantern.\p"
	.string "You light the wick…$"

DuskmurkTown_Gym_Text_LampLit:
	.string "The lantern burns quietly.$"

DuskmurkTown_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE02_GET, DuskmurkTown_Gym_EventScript_StatueWon
	msgbox DuskmurkTown_Gym_Text_Statue, MSGBOX_SIGN
	end

DuskmurkTown_Gym_EventScript_StatueWon::
	msgbox DuskmurkTown_Gym_Text_StatueWon, MSGBOX_SIGN
	end

DuskmurkTown_Gym_Text_Statue:
	.string "DUSKMURK POKéMON GYM\n"
	.string "LEADER: MARLEY$"

DuskmurkTown_Gym_Text_StatueWon:
	.string "DUSKMURK POKéMON GYM\n"
	.string "LEADER: MARLEY\p"
	.string "WINNING TRAINERS: {PLAYER}$"
@ --- end of gym room ---
