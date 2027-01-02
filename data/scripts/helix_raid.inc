@ Shining Helix: the ending, part 1. From the seventh badge to dawn on Magmaw: Chief Pike, number eight, the landing,
@ the four admins (you + a gym leader), Octavian, the switch, Apex Deoxys. Part 2 (one year later, helix_after.inc) starts at SHF_ST_HOME.
@ The maps are connected by dev_scripts/gen4/story_raid.py (people, setup calls, gates). Pictures: raid_art.py. The core: core_room.py.
@
@ Objects hidden by FLAG_TEMP_16 to 1E: every map has a ..._Setup part here, its OnTransition script calls it.
@ VAR_TEMP_C = 1: the partner of this floor already stands next to you.
@ Lost battles: with a partner there is no whiteout, the partner heals you and asks again. Alone: whiteout to the camp at the
@ Magmaw pier. VAR_SH_FINALE and the flags remember everybody you already beat.

@ ================================================================================ shared pieces

SHF_EventScript_Shake::
	setvar VAR_0x8004, 1  @ vertical pan
	setvar VAR_0x8005, 2  @ horizontal pan
	setvar VAR_0x8006, 8  @ num shakes
	setvar VAR_0x8007, 4  @ shake delay
	special ShakeCamera
	waitstate
	return

@ The Pokemon you lost in the tower. Never empty, or its name and its picture would be broken.
SHF_EventScript_CheckLost::
	goto_if_ne VAR_SH_LOST_SPECIES, SPECIES_NONE, SHF_EventScript_Return
	setvar VAR_SH_LOST_SPECIES, SPECIES_EEVEE
SHF_EventScript_Return::
	return

@ An enemy with a wall behind can be talked to from the left, the right and below. Afterwards you always stand below.
SHF_EventScript_StandBelow::
	call_if_eq VAR_FACING, DIR_EAST, SHF_EventScript_BelowFromLeft
	call_if_eq VAR_FACING, DIR_WEST, SHF_EventScript_BelowFromRight
	return

@ The partner stands down right by now: only somebody on the left has to come round (everybody leaves to the left).
SHF_EventScript_StandBelowAgain::
	call_if_eq VAR_FACING, DIR_EAST, SHF_EventScript_BelowFromLeft
	return

SHF_EventScript_BelowFromLeft::
	applymovement LOCALID_PLAYER, SHF_Movement_DownRight
	waitmovement 0
	return

SHF_EventScript_BelowFromRight::
	applymovement LOCALID_PLAYER, SHF_Movement_DownLeft
	waitmovement 0
	return

@ Pick 3 of your Pokemon. VAR_RESULT = FALSE: the player pressed B.
SHF_EventScript_PickThree::
	special HealPlayerParty
	special SavePlayerParty
	fadescreen FADE_TO_BLACK
	special ChooseHalfPartyForBattle
	goto_if_ne VAR_RESULT, FALSE, SHF_EventScript_PickedThree
	special LoadPlayerParty
	setvar VAR_RESULT, FALSE
	return

SHF_EventScript_PickedThree::
	setvar VAR_RESULT, TRUE
	return

@ After setmultitrainerbattle: your 3 + the partner's 3 against one trainer with 6. VAR_RESULT = outcome.
@ This is the engine's multi_2_vs_1 spelled out. The macro decides "3 or 6 Pokemon" from the LAST battle's type: after a wild battle it
@ would keep your full party and then write slots 1-3 over the ones you picked. Here it is always 3.
@ The admins need "Multi Party: Half" (trainers_draft.party), or the battle itself counts 6 a side.
SHF_EventScript_RunPartnerBattle::
	special ReducePlayerPartyToSelectedMons
	setvar VAR_0x8004, FRONTIER_UTIL_FUNC_SET_DATA
	setvar VAR_0x8005, FRONTIER_DATA_SELECTED_MON_ORDER
	special CallFrontierUtilFunc
	setvar VAR_0x8005, MULTI_BATTLE_2_VS_1 | MULTI_BATTLE_CHOOSE_MONS
	callnative BattleSetup_StartMultiBattle
	waitstate
	setvar VAR_0x8004, FRONTIER_UTIL_FUNC_SAVE_PARTY
	special CallFrontierUtilFunc
	special LoadPlayerParty
	specialvar VAR_RESULT, GetBattleOutcome
	return

SHF_EventScript_NextStage::
	addvar VAR_SH_FINALE, 1
	clearflag FLAG_SHF_MET
	setvar VAR_TEMP_C, 0
	return

SHF_Movement_DownRight:
	walk_down
	walk_right
	walk_in_place_faster_up
	step_end

SHF_Movement_DownLeft:
	walk_down
	walk_left
	walk_in_place_faster_up
	step_end

SHF_Movement_PartnerIn:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	step_end

SHF_Movement_Up5:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

SHF_Movement_Up4:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

SHF_Movement_Up2:
	walk_up
	walk_up
	step_end

SHF_Movement_Notice:
	emote_exclamation_mark
	delay_16
	delay_16
	step_end

@ ================================================================================ SCENE 1a: Venessa's gym, after the badge
@ goto this at the end of the badge script (Drakeshire_Gym).
SHF_EventScript_VenessaSends::
	msgbox SHF_Text_Venessa1, MSGBOX_DEFAULT
	msgbox SHF_Text_Venessa2, MSGBOX_DEFAULT
	setvar VAR_SH_FINALE, SHF_ST_PIKE
	setmainquest MAIN_QUEST_TELL_PIKE
	release
	end

SHF_Text_Venessa1:
	.string "VENESSA: One drop of a star, in\n"
	.string "every shiny they sell…\p"
	.string "HELIX came for my dragons twice.\n"
	.string "Now I know what they wanted.$"

SHF_Text_Venessa2:
	.string "VENESSA: This is too big for one\n"
	.string "trainer. Even for you.\p"
	.string "Go to LUMARA. Tell CHIEF PIKE\n"
	.string "what you told me. All of it.$"

@ ================================================================================ Lumara City (scenes 1, 3, 16)
SHF_Lumara_Setup::
	setflag FLAG_TEMP_17
	setflag FLAG_TEMP_18
	setflag FLAG_TEMP_19
	call_if_eq VAR_SH_FINALE, SHF_ST_BEFORE, SHF_Lumara_EventScript_CheckBadge7
	call_if_eq VAR_SH_FINALE, SHF_ST_PIKE, SHF_Lumara_EventScript_ShowPike
	call_if_eq VAR_SH_FINALE, SHF_ST_PIER, SHF_Lumara_EventScript_ShowPier
	return

@ for saves that already had the seventh badge
SHF_Lumara_EventScript_CheckBadge7::
	goto_if_unset FLAG_BADGE07_GET, SHF_EventScript_Return
	setvar VAR_SH_FINALE, SHF_ST_PIKE
	return

SHF_Lumara_EventScript_ShowPike::
	call SHF_EventScript_CheckLost
	clearflag FLAG_TEMP_17
	return

@ It is evening when the ship leaves: dark weather over daylight, so you can always see who is there.
SHF_Lumara_EventScript_ShowPier::
	callnative Script_SH_Daytime
	setweather WEATHER_SHADE
	clearflag FLAG_TEMP_19
	return

SHF_Lumara_EventScript_Rookie::
	msgbox SHF_Lumara_Text_RookieWaits, MSGBOX_NPC
	end

SHF_Lumara_EventScript_Eevee::
	lock
	playmoncry SPECIES_EEVEE, CRY_MODE_WEAK
	msgbox SHF_Lumara_Text_EeveeWaits, MSGBOX_DEFAULT
	waitmoncry
	release
	end

SHF_Lumara_Text_RookieWaits:
	.string "ROOKIE: {PLAYER}! It's really you!\n"
	.string "The CHIEF wants to talk to you.$"

SHF_Lumara_Text_EeveeWaits:
	.string "EEVEE stares at the sea.\n"
	.string "It doesn't blink.$"

@ Under the black screen the player walks to the place in front of Pike.
SHF_Lumara_EventScript_ToPike::
	call_if_eq VAR_FACING, DIR_EAST, SHF_Lumara_EventScript_FromLeft
	call_if_eq VAR_FACING, DIR_SOUTH, SHF_Lumara_EventScript_FromAbove
	return

SHF_Lumara_EventScript_FromLeft::
	applymovement LOCALID_PLAYER, SHF_Movement_DownRight
	waitmovement 0
	return

SHF_Lumara_EventScript_FromAbove::
	applymovement LOCALID_PLAYER, SHF_Lumara_Movement_RoundPike
	waitmovement 0
	return

SHF_Lumara_Movement_RoundPike:
	walk_left
	walk_down
	walk_down
	walk_right
	walk_in_place_faster_up
	step_end

@ ---- SCENE 1: Chief Pike. Script of Pike and the Rookie.
SHF_Lumara_EventScript_Pike::
	lockall
	applymovement LOCALID_RAID_LUM_PIKE, Common_Movement_FacePlayer
	waitmovement 0
	msgbox SHF_Lumara_Text_Pike1, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 4
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 4
	callnative Script_RestoreMapColors
	call SHF_Lumara_EventScript_ToPike
	msgbox SHF_Lumara_Text_Tell, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement LOCALID_RAID_LUM_PIKE, Common_Movement_FaceDown
	waitmovement 0
	fadescreenspeed FADE_FROM_BLACK, 4
	msgbox SHF_Lumara_Text_Rookie1, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Pike2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_RAID_LUM_ROOKIE, Common_Movement_FaceRight
	waitmovement 0
	delay 30
	msgbox SHF_Lumara_Text_Rookie2, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_SEALED_CHAMBER, FALSE
	applymovement LOCALID_RAID_LUM_EEVEE, Common_Movement_FaceLeft
	waitmovement 0
	playmoncry SPECIES_EEVEE, CRY_MODE_WEAK
	waitmoncry
	msgbox SHF_Lumara_Text_Eevee, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Pike3, MSGBOX_DEFAULT
	closemessage
	delay 40
	playbgm MUS_RG_ENCOUNTER_GYM_LEADER, FALSE
	clearflag FLAG_TEMP_18
	addobject LOCALID_RAID_LUM_KAIRI
	applymovement LOCALID_RAID_LUM_KAIRI, SHF_Lumara_Movement_KairiIn
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox SHF_Lumara_Text_Kairi1, MSGBOX_DEFAULT
	closemessage
	playse SE_PIN
	waitse
	msgbox SHF_Lumara_Text_Roll1, MSGBOX_DEFAULT
	playse SE_PIN
	msgbox SHF_Lumara_Text_Roll2, MSGBOX_DEFAULT
	playse SE_PIN
	msgbox SHF_Lumara_Text_Roll3, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Kairi2, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Kairi3, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_FINALE, SHF_ST_GYM8
	setflag FLAG_SH_TOLD_PIKE
	setmainquest MAIN_QUEST_GYM_8
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 4
	callnative Script_RestoreMapColors
	removeobject LOCALID_RAID_LUM_KAIRI
	removeobject LOCALID_RAID_LUM_PIKE
	removeobject LOCALID_RAID_LUM_ROOKIE
	removeobject LOCALID_RAID_LUM_EEVEE
	fadedefaultbgm
	fadescreenspeed FADE_FROM_BLACK, 4
	releaseall
	end

SHF_Lumara_Movement_KairiIn:
	walk_left
	walk_left
	walk_left
	walk_left
	step_end

SHF_Lumara_Text_Pike1:
	.string "PIKE: {PLAYER}? CHIEF PIKE, MAREA\n"
	.string "police.\p"
	.string "You were on my missing list for\n"
	.string "two years. I kept your picture\l"
	.string "on my desk.\p"
	.string "Start at the beginning. Rookie,\n"
	.string "write this down.$"

SHF_Lumara_Text_Tell:
	.string "You tell them everything.\n"
	.string "The tower. The cells. The rain.\l"
	.string "The voice behind the red door.\p"
	.string "It takes an hour.\n"
	.string "Nobody interrupts you once.$"

SHF_Lumara_Text_Rookie1:
	.string "ROOKIE: Chief, five people from\n"
	.string "those cells said the same thing.\p"
	.string "One is an old history teacher. He\n"
	.string "drew us a map of the whole place.$"

SHF_Lumara_Text_Pike2:
	.string "PIKE: And HELIX has forty lawyers.\n"
	.string "I need something I can hold up.$"

SHF_Lumara_Text_Rookie2:
	.string "ROOKIE: …I might have something.\p"
	.string "I saved two years for my EEVEE.\n"
	.string "It's a HELIX shiny.\p"
	.string "Every night it sits at the window\n"
	.string "and looks at MAGMAW. Every night.$"

SHF_Lumara_Text_Eevee:
	.string "EEVEE looks at you.\p"
	.string "And for one second, something\n"
	.string "else looks at you, too.$"

SHF_Lumara_Text_Pike3:
	.string "PIKE: …There's one in every town.\n"
	.string "It has been watching all of us.\p"
	.string "I can't put handcuffs on that.\n"
	.string "Get me the CHAMPION.$"

SHF_Lumara_Text_Kairi1:
	.string "KAIRI: No need. I was on my way.\p"
	.string "Seven gym leaders called me about\n"
	.string "you, {PLAYER}. They never agree\l"
	.string "on anything.\p"
	.string "Let's see if they mean it.$"

SHF_Lumara_Text_Roll1:
	.string "BROOKS: The sea is calm, little\n"
	.string "buddy. Just say when.\p"
	.string "MARLEY: Shh… Yes. I'll come.\p"
	.string "GIDEON: HELIX dug up my ice.\n"
	.string "I have been waiting.$"

SHF_Lumara_Text_Roll2:
	.string "APOLLO: …I knew this day would\n"
	.string "come. There is something I must\l"
	.string "tell you all. In person.\p"
	.string "ROYCE: Finally! I've been staring\n"
	.string "at that tower for years!$"

SHF_Lumara_Text_Roll3:
	.string "TOBIAS: I am already packed.\p"
	.string "VENESSA: My dragons are hungry.$"

SHF_Lumara_Text_Kairi2:
	.string "KAIRI: Seven. MAGMAW needs eight.\p"
	.string "And number eight never picks up.\n"
	.string "A new leader. Dark type. Left the\l"
	.string "name on the form empty.$"

SHF_Lumara_Text_Kairi3:
	.string "KAIRI: That door only opens for a\n"
	.string "challenger. So that's you.\p"
	.string "Win your last badge, and bring me\n"
	.string "number eight. Then we go.$"

@ ================================================================================ Noxlight City: gym 8 is closed until scene 1 is done
SHF_Noxlight_Setup::
	goto_if_ge VAR_SH_FINALE, SHF_ST_GYM8, SHF_Noxlight_EventScript_GymOpen
	goto_if_set FLAG_BADGE08_GET, SHF_Noxlight_EventScript_GymOpen
	return

SHF_Noxlight_EventScript_GymOpen::
	setflag FLAG_TEMP_16
	return

SHF_Noxlight_EventScript_Doorman::
	lock
	faceplayer
	goto_if_set FLAG_BADGE07_GET, SHF_Noxlight_EventScript_DoormanPike
	msgbox SHF_Noxlight_Text_Doorman, MSGBOX_DEFAULT
	release
	end

SHF_Noxlight_EventScript_DoormanPike::
	msgbox SHF_Noxlight_Text_DoormanPike, MSGBOX_DEFAULT
	release
	end

SHF_Noxlight_Text_Doorman:
	.string "The GYM is closed. The leader is\n"
	.string "out, and nobody knows where.\p"
	.string "Get your other seven BADGES first.\n"
	.string "Then we'll talk.$"

SHF_Noxlight_Text_DoormanPike:
	.string "The GYM is closed. The leader is\n"
	.string "out, and nobody knows where.\p"
	.string "Are you {PLAYER}? CHIEF PIKE of\n"
	.string "the police is looking for you.\p"
	.string "In LUMARA CITY, between the CENTER\n"
	.string "and the MART.$"

@ ================================================================================ SCENE 2: gym 8, after the badge
@ goto this at the end of Tyler's badge script. Needs no movement: works in any room.
SHF_EventScript_TylerCall::
	msgbox SHF_Text_Tyler1, MSGBOX_DEFAULT
	closemessage
	playse SE_PIN
	waitse
	playse SE_PIN
	waitse
	msgbox SHF_Text_Tyler2, MSGBOX_DEFAULT
	msgbox SHF_Text_Tyler3, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_FINALE, SHF_ST_PIER
	setmainquest MAIN_QUEST_RAID
	release
	end

SHF_Text_Tyler1:
	.string "TYLER: You wanted to know where I\n"
	.string "got that ship?\p"
	.string "Nobody lends a ship to some loud\n"
	.string "kid. But a gym leader can ask.\p"
	.string "So I became one. Took me a year.\n"
	.string "Don't make a face.$"

SHF_Text_Tyler2:
	.string "KAIRI: This is KAIRI. Am I talking\n"
	.string "to number eight?\p"
	.string "TYLER: Depends. Is this about\n"
	.string "HELIX?\p"
	.string "KAIRI: Tonight. LUMARA pier.\p"
	.string "TYLER: Then yes.$"

SHF_Text_Tyler3:
	.string "TYLER: Last time I went to MAGMAW\n"
	.string "to get you out.\p"
	.string "This time we lock the door\n"
	.string "behind us. See you there, loser.$"

@ ================================================================================ SCENE 3: Lumara pier, night. Script of Kairi.
SHF_Lumara_EventScript_PierKairi::
	lock
	faceplayer
	goto_if_set FLAG_SHF_MET, SHF_Lumara_EventScript_PierAsk
	playbgm MUS_RG_ENCOUNTER_GYM_LEADER, FALSE
	msgbox SHF_Lumara_Text_Pier1, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Pier2, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Pier3, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
SHF_Lumara_EventScript_PierAsk::
	msgbox SHF_Lumara_Text_PierAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SHF_Lumara_EventScript_Sail
	msgbox SHF_Lumara_Text_PierLater, MSGBOX_DEFAULT
	closemessage
	fadedefaultbgm
	release
	end

SHF_Lumara_EventScript_Sail::
	closemessage
	fadeoutbgm 4
	fadescreenspeed FADE_TO_BLACK, 4
	msgbox SHF_Lumara_Text_SailCard, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_SHF_MET
	setvar VAR_SH_FINALE, SHF_ST_CAMP
	special HealPlayerParty
	setrespawn HEAL_LOCATION_MAGMAW_CAMP
	warpsilent MAP_MAGMAW, 32, 58
	waitstate
	release
	end

SHF_Lumara_EventScript_PierPike::
	msgbox SHF_Lumara_Text_PierPike, MSGBOX_NPC
	end

SHF_Lumara_EventScript_PierTyler::
	msgbox SHF_Lumara_Text_PierTyler, MSGBOX_NPC
	end

SHF_Lumara_Text_Pier1:
	.string "KAIRI: There you are. That makes\n"
	.string "eight leaders, and you.\p"
	.string "MAGMAW has one gate. It runs on\n"
	.string "the heat of PYRO CAVE, and GENE\l"
	.string "sits on the switch.$"

SHF_Lumara_Text_Pier2:
	.string "KAIRI: So: first the cave. Then\n"
	.string "the gate. Three floors of HELIX.\l"
	.string "And then the red door.$"

SHF_Lumara_Text_Pier3:
	.string "KAIRI: Four admins. Last time you\n"
	.string "stood alone against all of them.\p"
	.string "Not tonight. Every admin gets\n"
	.string "you AND a gym leader.$"

SHF_Lumara_Text_PierAsk:
	.string "KAIRI: Once we land, there's no\n"
	.string "sneaking anymore. Ready?$"

SHF_Lumara_Text_PierLater:
	.string "KAIRI: Take your time. That\n"
	.string "mountain isn't going anywhere.$"

SHF_Lumara_Text_PierPike:
	.string "PIKE: My boats go around the back.\n"
	.string "Nobody swims home tonight.$"

SHF_Lumara_Text_PierTyler:
	.string "TYLER: BROOKS made me wear a life\n"
	.string "vest. If you laugh, I swim.$"

SHF_Lumara_Text_SailCard:
	.string "One ship. No lights.\n"
	.string "Nobody says much.$"

@ ================================================================================ Magmaw, outside (scenes 4, 6a, 12, 14)
SHF_Magmaw_Setup::
	setflag FLAG_TEMP_19
	setflag FLAG_TEMP_1A
	setflag FLAG_TEMP_1C
	setflag FLAG_TEMP_1D
	call_if_lt VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_CheckStone
	call_if_eq VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_ShowTeam
	call_if_ge VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_ShowCamp
	call_if_ge VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Magmaw_EventScript_GateOpen
	call_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_CampGone
	call_if_eq VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_ShowDawn
	return

@ the white stone is there since Locus put it there, on your first day in the cells
SHF_Magmaw_EventScript_CheckStone::
	goto_if_ge VAR_SH_STORY, SH_ST_FIRST_DAY, SHF_EventScript_Return
	setflag FLAG_TEMP_18
	return

SHF_Magmaw_EventScript_ShowTeam::
	callnative Script_SH_Daytime
	clearflag FLAG_TEMP_19
	return

@ Almond and the laptop, Tobias at the gate; the guard in front of it has run away
SHF_Magmaw_EventScript_ShowCamp::
	call SHF_EventScript_CheckLost
	clearflag FLAG_TEMP_1A
	clearflag FLAG_TEMP_1C
	setflag FLAG_TEMP_1B
	return

@ The gate stands on the cave mouth. A door tile takes you in even if something stands on it, so it is rock until the gate opens.
SHF_Magmaw_OnLoad::
	goto_if_ge VAR_SH_FINALE, SHF_ST_LOCUS, SHF_EventScript_Return
	setmetatile 43, 20, 0x0F9, 1
	return

SHF_Magmaw_EventScript_GateOpen::
	setflag FLAG_TEMP_1E
	return

@ the mountain sleeps: no more ash
SHF_Magmaw_EventScript_CampGone::
	setweather WEATHER_NONE
	setflag FLAG_TEMP_1A
	setflag FLAG_TEMP_1C
	return

SHF_Magmaw_EventScript_ShowDawn::
	callnative Script_SH_Daytime
	clearflag FLAG_TEMP_1D
	return

@ ---- SCENE 4: the landing
SHF_Magmaw_EventScript_Landing::
	lockall
	playbgm MUS_RG_ROCKET_HIDEOUT, FALSE
	applymovement LOCALID_PLAYER, SHF_Movement_Up4
	waitmovement 0
	msgbox SHF_Magmaw_Text_Almond1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_Kairi1, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_RAID_CAMP_APOLLO, SHF_Magmaw_Movement_StepUp
	waitmovement 0
	msgbox SHF_Magmaw_Text_Apollo1, MSGBOX_DEFAULT
	closemessage
	delay 40
	msgbox SHF_Magmaw_Text_Apollo2, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_Gideon1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_Tyler1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_Kairi2, MSGBOX_DEFAULT
	closemessage
	playmoncry SPECIES_GARCHOMP, CRY_MODE_ENCOUNTER
	waitmoncry
	call SHF_EventScript_Shake
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 2
	callnative Script_RestoreMapColors
	removeobject LOCALID_RAID_CAMP_KAIRI
	removeobject LOCALID_RAID_CAMP_VENESSA
	removeobject LOCALID_RAID_CAMP_APOLLO
	removeobject LOCALID_RAID_CAMP_GIDEON
	removeobject LOCALID_RAID_CAMP_TYLER
	setvar VAR_SH_FINALE, SHF_ST_GENE
	fadescreenspeed FADE_FROM_BLACK, 2
	msgbox SHF_Magmaw_Text_Almond2, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_Magmaw_Movement_StepUp:
	walk_slow_right
	face_down
	step_end

@ Almond heals you all night. After Codon he can also send you straight to the red door (so a lost boss fight costs no long walk).
SHF_Magmaw_EventScript_Almond::
	lock
	faceplayer
	msgbox SHF_Magmaw_Text_AlmondHeal, MSGBOX_DEFAULT
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	goto_if_ge VAR_SH_FINALE, SHF_ST_BOSS, SHF_Magmaw_EventScript_AlmondShortcut
	call_if_eq VAR_SH_FINALE, SHF_ST_GENE, SHF_Magmaw_EventScript_HintGene
	call_if_ge VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Magmaw_EventScript_HintGate
	release
	end

SHF_Magmaw_EventScript_HintGene::
	msgbox SHF_Magmaw_Text_HintGene, MSGBOX_DEFAULT
	return

SHF_Magmaw_EventScript_HintGate::
	msgbox SHF_Magmaw_Text_HintGate, MSGBOX_DEFAULT
	return

SHF_Magmaw_EventScript_AlmondShortcut::
	msgbox SHF_Magmaw_Text_Shortcut, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_Magmaw_EventScript_AlmondEnd
	closemessage
	warp MAP_MAGMAW_HIDEOUT_B2F, 51, 36
	waitstate
SHF_Magmaw_EventScript_AlmondEnd::
	release
	end

@ The boatman sails to the mainland and back all night, so you can always go shopping or change your team.
SHF_Magmaw_EventScript_Boatman::
	lock
	faceplayer
	goto_if_lt VAR_SH_FINALE, SHF_ST_GENE, SHF_Magmaw_EventScript_BoatmanOld
	msgbox SHF_Magmaw_Text_Boatman, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_Magmaw_EventScript_AlmondEnd
	closemessage
	setrespawn HEAL_LOCATION_CELADON_CITY  @ = Lumara City
	warp MAP_LUMARA_CITY, 48, 60
	waitstate
	release
	end

SHF_Magmaw_EventScript_BoatmanOld::
	msgbox Magmaw_Text_Boatman, MSGBOX_DEFAULT
	release
	end

@ The ferry list (sh_ferry.inc) goes on here after Lumara: stop 6. From the new League on it is the one in helix_after.inc.
SHF_EventScript_FerryAsk6::
	goto_if_ge VAR_SH_FINALE, SHF_ST_LEAGUE, SH_EventScript_FerryAsk6
	goto_if_lt VAR_SH_FINALE, SHF_ST_GENE, SH_EventScript_FerryNone
	msgbox SHF_Text_FerrySail6, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryNone
	msgbox SH_Text_FerryAllAboard, MSGBOX_DEFAULT
	closemessage
	call_if_lt VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_RespawnCamp
	warp MAP_MAGMAW, 32, 58
	waitstate
	release
	end

SHF_EventScript_RespawnCamp::
	setrespawn HEAL_LOCATION_MAGMAW_CAMP
	return

@ ---- the steel gate in the mouth of the cave until Gene is beaten, and Tobias.
SHF_Magmaw_EventScript_Gate::
	lockall
	msgbox SHF_Magmaw_Text_GateShut, MSGBOX_DEFAULT
	releaseall
	end

SHF_Magmaw_EventScript_Tobias::
	lock
	faceplayer
	goto_if_ge VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Magmaw_EventScript_TobiasOpen
	msgbox SHF_Magmaw_Text_TobiasShut, MSGBOX_DEFAULT
	release
	end

SHF_Magmaw_EventScript_TobiasOpen::
	msgbox SHF_Magmaw_Text_TobiasOpen, MSGBOX_DEFAULT
	release
	end

SHF_Magmaw_Text_Almond1:
	.string "ALMOND: Watch your step! Bandages\n"
	.string "on the left, soup on the right.\p"
	.string "You didn't think I would stay at\n"
	.string "home, did you?$"

SHF_Magmaw_Text_Kairi1:
	.string "KAIRI: TOBIAS and ROYCE are at the\n"
	.string "gate. BROOKS dives to the cells.\p"
	.string "MARLEY went ahead into the cave.\n"
	.string "She said the rock was crying.$"

SHF_Magmaw_Text_Apollo1:
	.string "APOLLO: Before we go in. I have\n"
	.string "to say this.\p"
	.string "Before I was a gym leader, I wore\n"
	.string "a white coat. A HELIX coat.$"

SHF_Magmaw_Text_Apollo2:
	.string "APOLLO: I was in the lab when they\n"
	.string "cut the first drop out of that\l"
	.string "star. I quit the next morning.\p"
	.string "And I told nobody. That was worse\n"
	.string "than the cut.$"

SHF_Magmaw_Text_Gideon1:
	.string "GIDEON: Cold is honest. So was\n"
	.string "that. Stand with us.$"

SHF_Magmaw_Text_Tyler1:
	.string "TYLER: Everybody here was late for\n"
	.string "something, old man. Come on.$"

SHF_Magmaw_Text_Kairi2:
	.string "KAIRI: VENESSA and I fly to the\n"
	.string "crater and make noise.\p"
	.string "They will all look up. That's when\n"
	.string "you go. {PLAYER}? Come back out.$"

SHF_Magmaw_Text_Almond2:
	.string "ALMOND: PYRO CAVE is to the west,\n"
	.string "past the lava. GENE is on the\l"
	.string "lower floor.\p"
	.string "Come back to me if you need rest.\n"
	.string "As often as you want.$"

SHF_Magmaw_Text_AlmondHeal:
	.string "ALMOND: Sit. Drink. Give me those\n"
	.string "POKé BALLS for a minute.$"

SHF_Magmaw_Text_HintGene:
	.string "ALMOND: The gate stays shut until\n"
	.string "GENE's machine stops. Go through\l"
	.string "PYRO CAVE, to the west.$"

SHF_Magmaw_Text_HintGate:
	.string "ALMOND: The gate is open! It's up\n"
	.string "the mountain, in the north-east.$"

SHF_Magmaw_Text_Shortcut:
	.string "ALMOND: ROYCE got an old elevator\n"
	.string "to work. It stops at the red door.\p"
	.string "Shall we take it?$"

SHF_Magmaw_Text_Boatman:
	.string "I row, I wait, I row. Do you need\n"
	.string "something from the mainland?$"

SHF_Text_FerrySail6:
	.string "Sail to MAGMAW?$"

SHF_Magmaw_Text_GateShut:
	.string "A steel gate, hot as an oven.\n"
	.string "It hums. It won't move.\p"
	.string "The heat comes from PYRO CAVE.$"

SHF_Magmaw_Text_TobiasShut:
	.string "TOBIAS: Breathe in. Breathe out.\p"
	.string "The gate drinks the heat of the\n"
	.string "cave. Stop the machine below, and\l"
	.string "it will open by itself.$"

SHF_Magmaw_Text_TobiasOpen:
	.string "TOBIAS: Forty guards came to close\n"
	.string "the gate again.\p"
	.string "Forty guards are sitting down now.\n"
	.string "Go. Your back is safe.$"

@ ================================================================================ SCENE 5: Gene (Pyro Cave B1F, the statues)
SHF_PyroCave_Setup::
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	call_if_eq VAR_SH_FINALE, SHF_ST_GENE, SHF_PyroCave_EventScript_ShowGene
	call_if_ge VAR_SH_FINALE, SHF_ST_LOCUS, SHF_PyroCave_EventScript_MarleyStays
	return

SHF_PyroCave_EventScript_ShowGene::
	clearflag FLAG_TEMP_16
	return

SHF_PyroCave_EventScript_MarleyStays::
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_17
	setobjectxyperm LOCALID_RAID_MARLEY, 28, 21
	return

SHF_PyroCave_EventScript_Marley::
	lock
	faceplayer
	goto_if_eq VAR_SH_FINALE, SHF_ST_GENE, SHF_PyroCave_EventScript_MarleyWaiting
	msgbox SHF_PyroCave_Text_MarleyStays, MSGBOX_DEFAULT
	release
	end

SHF_PyroCave_EventScript_MarleyWaiting::
	msgbox SHF_PyroCave_Text_MarleyWait, MSGBOX_DEFAULT
	release
	end

SHF_PyroCave_Text_MarleyStays:
	.string "MARLEY: Shh. The machine sleeps.\n"
	.string "The mountain, too. Almost.$"

SHF_PyroCave_EventScript_Gene::
	lockall
	goto_if_eq VAR_TEMP_C, 1, SHF_PyroCave_EventScript_GeneAgain
	goto_if_set FLAG_SHF_MET, SHF_PyroCave_EventScript_GeneShort
	fadeoutbgm 1
	msgbox SHF_PyroCave_Text_Gene1, MSGBOX_DEFAULT
	closemessage
	call SHF_EventScript_StandBelow
	applymovement LOCALID_RAID_GENE, SHF_Movement_Notice
	waitmovement 0
	applymovement LOCALID_RAID_GENE, Common_Movement_FaceDown
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHF_PyroCave_Text_Gene2, MSGBOX_DEFAULT
	closemessage
	call SHF_PyroCave_EventScript_MarleyIn
	msgbox SHF_PyroCave_Text_Marley1, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Gene3, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Marley2, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Gene4, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
	goto SHF_PyroCave_EventScript_GeneReady

@ you came back after a loss and a walk
SHF_PyroCave_EventScript_GeneShort::
	call SHF_EventScript_StandBelow
	applymovement LOCALID_RAID_GENE, Common_Movement_FaceDown
	waitmovement 0
	call SHF_PyroCave_EventScript_MarleyIn
	goto SHF_PyroCave_EventScript_GeneAgainText

SHF_PyroCave_EventScript_GeneAgain::
	call SHF_EventScript_StandBelowAgain
SHF_PyroCave_EventScript_GeneAgainText::
	msgbox SHF_PyroCave_Text_GeneAgain, MSGBOX_DEFAULT
SHF_PyroCave_EventScript_GeneReady::
	msgbox SHF_PyroCave_Text_MarleyReady, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_PyroCave_EventScript_GeneWait
	closemessage
	call SHF_EventScript_PickThree
	goto_if_eq VAR_RESULT, FALSE, SHF_PyroCave_EventScript_GeneWait
	setmultitrainerbattle TRAINER_HELIX_ADMIN_GENE_2, SHF_PyroCave_Text_GeneDefeat, TRAINER_NONE, NULL, PARTNER_MARLEY
	call SHF_EventScript_RunPartnerBattle
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, SHF_PyroCave_EventScript_GeneWon
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox SHF_PyroCave_Text_MarleyLost, MSGBOX_DEFAULT
	goto SHF_PyroCave_EventScript_GeneReady

SHF_PyroCave_EventScript_GeneWait::
	msgbox SHF_PyroCave_Text_MarleyWait, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_PyroCave_EventScript_MarleyIn::
	setvar VAR_TEMP_C, 1
	clearflag FLAG_TEMP_17
	addobject LOCALID_RAID_MARLEY
	applymovement LOCALID_RAID_MARLEY, SHF_Movement_PartnerIn
	waitmovement 0
	copyobjectxytoperm LOCALID_RAID_MARLEY
	return

SHF_PyroCave_EventScript_GeneWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_PyroCave_Text_Gene5, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Marley3, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Gene6, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RG_RIVAL_EXIT, FALSE
	applymovement LOCALID_RAID_GENE, SHF_PyroCave_Movement_GeneRuns
	waitmovement 0
	removeobject LOCALID_RAID_GENE
	call Common_EventScript_OutOfCenterPartyHeal
	playse SE_PC_OFF
	waitse
	call SHF_EventScript_Shake
	fadedefaultbgm
	msgbox SHF_PyroCave_Text_Marley4, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_PyroCave_Movement_GeneRuns:
	walk_fast_left
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

SHF_PyroCave_Text_Gene1:
	.string "GENE: No, no, NO! The drill stays\n"
	.string "on! I don't care what the rock\l"
	.string "says!$"

SHF_PyroCave_Text_Gene2:
	.string "GENE: …You. Number six!\p"
	.string "Do you know what you cost me?\n"
	.string "NOBODY carried rocks like you!$"

SHF_PyroCave_Text_Marley1:
	.string "MARLEY: Shh… You'll wake it.$"

SHF_PyroCave_Text_Gene3:
	.string "GENE: MARLEY? Go home and water\n"
	.string "your weeds!$"

SHF_PyroCave_Text_Marley2:
	.string "MARLEY: You dug a hole in my\n"
	.string "island, GENE.\p"
	.string "Nothing grows there now.\n"
	.string "Not one flower.$"

SHF_PyroCave_Text_Gene4:
	.string "GENE: Flowers don't sell!\p"
	.string "Fine. Two of you? Then I'll charge\n"
	.string "double!$"

SHF_PyroCave_Text_GeneAgain:
	.string "GENE: Back for more? The price\n"
	.string "just went up!$"

SHF_PyroCave_Text_MarleyReady:
	.string "MARLEY: Three of yours, three of\n"
	.string "mine. Are you ready?$"

SHF_PyroCave_Text_MarleyWait:
	.string "MARLEY: I'll wait. I'm good at\n"
	.string "waiting.$"

SHF_PyroCave_Text_MarleyLost:
	.string "MARLEY: Shh. Rest. My herbs are\n"
	.string "bitter, but they work.\p"
	.string "Even cut flowers grow back.$"

SHF_PyroCave_Text_GeneDefeat:
	.string "GENE: You know what this COSTS?!$"

SHF_PyroCave_Text_Gene5:
	.string "GENE: Take it! Take the switch!\p"
	.string "I only sold them. I never asked\n"
	.string "whose voice was in the rock.$"

SHF_PyroCave_Text_Marley3:
	.string "MARLEY: But you heard it.$"

SHF_PyroCave_Text_Gene6:
	.string "GENE: …It sold really well.$"

SHF_PyroCave_Text_Marley4:
	.string "MARLEY: Feel that? The mountain\n"
	.string "just breathed out.\p"
	.string "The gate is open. Go. I'll stay\n"
	.string "and keep this machine asleep.$"

@ ================================================================================ SCENE 6: Locus (Magmaw Hideout 1F, before the ladder)
SHF_Hideout1F_Setup::
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	call_if_eq VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Hideout1F_EventScript_ShowLocus
	call_if_ge VAR_SH_FINALE, SHF_ST_VECTOR, SHF_Hideout1F_EventScript_BothStay
	return

SHF_Hideout1F_EventScript_ShowLocus::
	clearflag FLAG_TEMP_16
	return

SHF_Hideout1F_EventScript_BothStay::
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_16
	clearflag FLAG_TEMP_17
	setobjectxyperm LOCALID_RAID_LOCUS, 27, 11
	setobjectxyperm LOCALID_RAID_GIDEON, 28, 12
	return

SHF_Hideout1F_EventScript_Gideon::
	lock
	faceplayer
	goto_if_eq VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Hideout1F_EventScript_GideonWaiting
	msgbox SHF_Hideout1F_Text_Gideon2, MSGBOX_DEFAULT
	release
	end

SHF_Hideout1F_EventScript_GideonWaiting::
	msgbox SHF_Hideout1F_Text_GideonWait, MSGBOX_DEFAULT
	release
	end

SHF_Hideout1F_EventScript_Locus::
	lockall
	goto_if_ge VAR_SH_FINALE, SHF_ST_VECTOR, SHF_Hideout1F_EventScript_LocusDone
	goto_if_eq VAR_TEMP_C, 1, SHF_Hideout1F_EventScript_LocusAgain
	goto_if_set FLAG_SHF_MET, SHF_Hideout1F_EventScript_LocusShort
	fadeoutbgm 1
	delay 40
	msgbox SHF_Hideout1F_Text_Locus1, MSGBOX_DEFAULT
	closemessage
	call SHF_EventScript_StandBelow
	delay 40
	applymovement LOCALID_RAID_LOCUS, Common_Movement_FaceDown
	waitmovement 0
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Hideout1F_Text_Locus2, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	call SHF_Hideout1F_EventScript_GideonIn
	msgbox SHF_Hideout1F_Text_Gideon1, MSGBOX_DEFAULT
	msgbox SHF_Hideout1F_Text_Locus3, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
	goto SHF_Hideout1F_EventScript_LocusReady

SHF_Hideout1F_EventScript_LocusShort::
	call SHF_EventScript_StandBelow
	applymovement LOCALID_RAID_LOCUS, Common_Movement_FaceDown
	waitmovement 0
	call SHF_Hideout1F_EventScript_GideonIn
	goto SHF_Hideout1F_EventScript_LocusAgainText

SHF_Hideout1F_EventScript_LocusAgain::
	call SHF_EventScript_StandBelowAgain
SHF_Hideout1F_EventScript_LocusAgainText::
	msgbox SHF_Hideout1F_Text_LocusAgain, MSGBOX_DEFAULT
SHF_Hideout1F_EventScript_LocusReady::
	msgbox SHF_Hideout1F_Text_GideonReady, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_Hideout1F_EventScript_LocusWait
	closemessage
	call SHF_EventScript_PickThree
	goto_if_eq VAR_RESULT, FALSE, SHF_Hideout1F_EventScript_LocusWait
	setmultitrainerbattle TRAINER_HELIX_ADMIN_LOCUS_2, SHF_Hideout1F_Text_LocusDefeat, TRAINER_NONE, NULL, PARTNER_GIDEON
	call SHF_EventScript_RunPartnerBattle
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, SHF_Hideout1F_EventScript_LocusWon
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox SHF_Hideout1F_Text_GideonLost, MSGBOX_DEFAULT
	goto SHF_Hideout1F_EventScript_LocusReady

SHF_Hideout1F_EventScript_LocusWait::
	msgbox SHF_Hideout1F_Text_GideonWait, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_Hideout1F_EventScript_GideonIn::
	setvar VAR_TEMP_C, 1
	clearflag FLAG_TEMP_17
	addobject LOCALID_RAID_GIDEON
	applymovement LOCALID_RAID_GIDEON, SHF_Movement_PartnerIn
	waitmovement 0
	copyobjectxytoperm LOCALID_RAID_GIDEON
	return

SHF_Hideout1F_EventScript_LocusWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_Hideout1F_Text_Locus4, MSGBOX_DEFAULT
	msgbox SHF_Hideout1F_Text_Locus5, MSGBOX_DEFAULT
	setflag FLAG_SHF_KNOWS_GRAVE
	closemessage
	applymovement LOCALID_RAID_LOCUS, SHF_Hideout1F_Movement_LocusAside
	waitmovement 0
	call Common_EventScript_OutOfCenterPartyHeal
	fadedefaultbgm
	msgbox SHF_Hideout1F_Text_Gideon2, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_Hideout1F_EventScript_LocusDone::
	msgbox SHF_Hideout1F_Text_LocusDone, MSGBOX_DEFAULT
	releaseall
	end

SHF_Hideout1F_Movement_LocusAside:
	walk_slow_left
	walk_slow_left
	walk_slow_left
	face_up
	step_end

SHF_Hideout1F_Text_Locus1:
	.string "LOCUS: I heard you coming.\n"
	.string "I hoped I wouldn't.$"

SHF_Hideout1F_Text_Locus2:
	.string "LOCUS: Your {STR_VAR_1} lies by\n"
	.string "the sea, on this island. I told\l"
	.string "you that once.\p"
	.string "I go there on Sundays. I don't\n"
	.string "know why I am telling you.$"

SHF_Hideout1F_Text_Gideon1:
	.string "GIDEON: Because it's true. Cold is\n"
	.string "honest, LOCUS. Be honest.\p"
	.string "You don't want to stand there.$"

SHF_Hideout1F_Text_Locus3:
	.string "LOCUS: Every gene has its place.\n"
	.string "Mine is in front of this door.\p"
	.string "I never found another one.$"

SHF_Hideout1F_Text_LocusAgain:
	.string "LOCUS: Still here, child?\n"
	.string "…So am I.$"

SHF_Hideout1F_Text_GideonReady:
	.string "GIDEON: Three of yours, three of\n"
	.string "mine. Shall we?$"

SHF_Hideout1F_Text_GideonWait:
	.string "GIDEON: Think first. Ice does\n"
	.string "nothing in a hurry.$"

SHF_Hideout1F_Text_GideonLost:
	.string "GIDEON: A crack is not a break.\n"
	.string "Stand up. I've got you.$"

SHF_Hideout1F_Text_LocusDefeat:
	.string "LOCUS: …In the right order,\n"
	.string "at last.$"

SHF_Hideout1F_Text_Locus4:
	.string "LOCUS: Go down, then. But listen.\p"
	.string "What waits below is not a machine\n"
	.string "and not a treasure. It is hungry.\p"
	.string "We thought we were studying it.$"

SHF_Hideout1F_Text_Locus5:
	.string "LOCUS: The white stone is on the\n"
	.string "south shore, right by the pier.\p"
	.string "Go there when this is over.\n"
	.string "It should be you. Not me.$"

SHF_Hideout1F_Text_Gideon2:
	.string "GIDEON: I'll stay with this one.\n"
	.string "Somebody should.\p"
	.string "Go on. The ladder is free.$"

SHF_Hideout1F_Text_LocusDone:
	.string "LOCUS looks at the wall.\p"
	.string "LOCUS: …Go, child.$"

@ ================================================================================ SCENE 7: Vector (Magmaw Hideout B1F, before the ladder)
SHF_HideoutB1F_Setup::
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	setflag FLAG_TEMP_18
	call_if_eq VAR_SH_FINALE, SHF_ST_VECTOR, SHF_HideoutB1F_EventScript_ShowVector
	call_if_ge VAR_SH_FINALE, SHF_ST_VECTOR, SHF_HideoutB1F_EventScript_ShowRoyce
	call_if_ge VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB1F_EventScript_ApolloStays
	return

SHF_HideoutB1F_EventScript_ShowRoyce::
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_18
	return

SHF_HideoutB1F_EventScript_ShowVector::
	clearflag FLAG_TEMP_16
	return

SHF_HideoutB1F_EventScript_ApolloStays::
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_17
	setobjectxyperm LOCALID_RAID_APOLLO, 54, 39
	return

SHF_HideoutB1F_EventScript_Apollo::
	lock
	goto_if_eq VAR_SH_FINALE, SHF_ST_VECTOR, SHF_HideoutB1F_EventScript_ApolloWaiting
	msgbox SHF_HideoutB1F_Text_ApolloStays, MSGBOX_DEFAULT
	release
	end

SHF_HideoutB1F_EventScript_ApolloWaiting::
	faceplayer
	msgbox SHF_HideoutB1F_Text_ApolloWait, MSGBOX_DEFAULT
	release
	end

SHF_HideoutB1F_Text_ApolloStays:
	.string "APOLLO looks at the empty spot\n"
	.string "in front of the ladder.\p"
	.string "APOLLO: …I never said sorry to\n"
	.string "that one. Go on, {PLAYER}.$"

SHF_HideoutB1F_EventScript_Royce::
	msgbox SHF_HideoutB1F_Text_Royce, MSGBOX_NPC
	end

SHF_HideoutB1F_EventScript_Vector::
	lockall
	goto_if_eq VAR_TEMP_C, 1, SHF_HideoutB1F_EventScript_VectorAgain
	goto_if_set FLAG_SHF_MET, SHF_HideoutB1F_EventScript_VectorShort
	fadeoutbgm 1
	playse SE_PC_LOGIN
	call SHF_EventScript_StandBelow
	msgbox SHF_HideoutB1F_Text_Vector1, MSGBOX_DEFAULT
	closemessage
	delay 30
	msgbox SHF_HideoutB1F_Text_Vector2, MSGBOX_DEFAULT
	closemessage
	call SHF_HideoutB1F_EventScript_ApolloIn
	msgbox SHF_HideoutB1F_Text_Apollo1, MSGBOX_DEFAULT
	msgbox SHF_HideoutB1F_Text_Vector3, MSGBOX_DEFAULT
	msgbox SHF_HideoutB1F_Text_Apollo2, MSGBOX_DEFAULT
	closemessage
	playse SE_RG_HELP_ERROR
	applymovement LOCALID_RAID_VECTOR, SHF_HideoutB1F_Movement_Flicker
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHF_HideoutB1F_Text_Vector4, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
	goto SHF_HideoutB1F_EventScript_VectorReady

SHF_HideoutB1F_EventScript_VectorShort::
	call SHF_EventScript_StandBelow
	call SHF_HideoutB1F_EventScript_ApolloIn
	goto SHF_HideoutB1F_EventScript_VectorAgainText

SHF_HideoutB1F_EventScript_VectorAgain::
	call SHF_EventScript_StandBelowAgain
SHF_HideoutB1F_EventScript_VectorAgainText::
	msgbox SHF_HideoutB1F_Text_VectorAgain, MSGBOX_DEFAULT
SHF_HideoutB1F_EventScript_VectorReady::
	msgbox SHF_HideoutB1F_Text_ApolloReady, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_HideoutB1F_EventScript_VectorWait
	closemessage
	call SHF_EventScript_PickThree
	goto_if_eq VAR_RESULT, FALSE, SHF_HideoutB1F_EventScript_VectorWait
	setmultitrainerbattle TRAINER_HELIX_ADMIN_VECTOR_2, SHF_HideoutB1F_Text_VectorDefeat, TRAINER_NONE, NULL, PARTNER_APOLLO
	call SHF_EventScript_RunPartnerBattle
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, SHF_HideoutB1F_EventScript_VectorWon
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox SHF_HideoutB1F_Text_ApolloLost, MSGBOX_DEFAULT
	goto SHF_HideoutB1F_EventScript_VectorReady

SHF_HideoutB1F_EventScript_VectorWait::
	msgbox SHF_HideoutB1F_Text_ApolloWait, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_HideoutB1F_EventScript_ApolloIn::
	setvar VAR_TEMP_C, 1
	clearflag FLAG_TEMP_17
	addobject LOCALID_RAID_APOLLO
	applymovement LOCALID_RAID_APOLLO, SHF_Movement_PartnerIn
	waitmovement 0
	copyobjectxytoperm LOCALID_RAID_APOLLO
	return

SHF_HideoutB1F_EventScript_VectorWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_HideoutB1F_Text_Vector5, MSGBOX_DEFAULT
	message SHF_HideoutB1F_Text_VectorAsk
	waitmessage
	dynmultichoice 0, 0, TRUE, 3, 0, DYN_MULTICHOICE_CB_NONE, SHF_HideoutB1F_Text_AnswerFriend, SHF_HideoutB1F_Text_AnswerBrave, SHF_HideoutB1F_Text_AnswerNone
	closemessage
	delay 40
	msgbox SHF_HideoutB1F_Text_Vector6, MSGBOX_DEFAULT
	msgbox SHF_HideoutB1F_Text_Vector7, MSGBOX_DEFAULT
	msgbox SHF_HideoutB1F_Text_Apollo3, MSGBOX_DEFAULT
	msgbox SHF_HideoutB1F_Text_Vector8, MSGBOX_DEFAULT
	closemessage
	playse SE_M_TELEPORT
	applymovement LOCALID_RAID_VECTOR, SHF_HideoutB1F_Movement_FlickerOut
	waitmovement 0
	playse SE_PC_OFF
	removeobject LOCALID_RAID_VECTOR
	call Common_EventScript_OutOfCenterPartyHeal
	fadedefaultbgm
	msgbox SHF_HideoutB1F_Text_Apollo4, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_HideoutB1F_Movement_Flicker:
	set_invisible
	delay_4
	set_visible
	delay_8
	set_invisible
	delay_4
	set_visible
	delay_16
	step_end

SHF_HideoutB1F_Movement_FlickerOut:
	set_invisible
	delay_4
	set_visible
	delay_16
	set_invisible
	delay_8
	set_visible
	delay_4
	set_invisible
	delay_16
	step_end

SHF_HideoutB1F_Text_Royce:
	.string "ROYCE: Hear that? That's right!\n"
	.string "Nothing! No hum!\p"
	.string "I cut the lights, the lab and the\n"
	.string "coffee machine.\p"
	.string "The red door still pulls power,\n"
	.string "but not from any cable I know.$"

SHF_HideoutB1F_Text_Vector1:
	.string "VECTOR: Number six. Heartbeat: 96.\p"
	.string "Behind the barrels it was 140.$"

SHF_HideoutB1F_Text_Vector2:
	.string "VECTOR: I saw you that night. I\n"
	.string "did not log it.\p"
	.string "I still can not find the error\n"
	.string "that made me do that.$"

SHF_HideoutB1F_Text_Apollo1:
	.string "APOLLO: It wasn't an error,\n"
	.string "old friend.$"

SHF_HideoutB1F_Text_Vector3:
	.string "VECTOR: Dr. APOLLO. Status: left.\n"
	.string "Reason: blank.\p"
	.string "You were at my funeral.$"

SHF_HideoutB1F_Text_Apollo2:
	.string "APOLLO: I was. I said goodbye.\p"
	.string "And the next morning, CODON\n"
	.string "switched you on.$"

SHF_HideoutB1F_Text_Vector4:
	.string "VECTOR: This body never sleeps.\n"
	.string "It was not asked if it wants to.\p"
	.string "Order: guard the ladder. Orders\n"
	.string "come first. Starting.$"

SHF_HideoutB1F_Text_VectorAgain:
	.string "VECTOR: Second attempt.\n"
	.string "…Good.$"

SHF_HideoutB1F_Text_ApolloReady:
	.string "APOLLO: Three of yours, three of\n"
	.string "mine. Ready?$"

SHF_HideoutB1F_Text_ApolloWait:
	.string "APOLLO: Of course. Preparation is\n"
	.string "half of any experiment.$"

SHF_HideoutB1F_Text_ApolloLost:
	.string "APOLLO: A failed test still\n"
	.string "teaches you something.\p"
	.string "There. Your team is well again.$"

SHF_HideoutB1F_Text_VectorDefeat:
	.string "VECTOR: Result: as hoped.\n"
	.string "Error. As… hoped?$"

SHF_HideoutB1F_Text_Vector5:
	.string "VECTOR: One question is open. It\n"
	.string "slows down everything else.$"

SHF_HideoutB1F_Text_VectorAsk:
	.string "VECTOR: In the tower, your\n"
	.string "{STR_VAR_1} could run. Why did it\l"
	.string "not run?$"

SHF_HideoutB1F_Text_AnswerFriend:
	.string "We were friends.$"

SHF_HideoutB1F_Text_AnswerBrave:
	.string "It was brave.$"

SHF_HideoutB1F_Text_AnswerNone:
	.string "I don't know.$"

SHF_HideoutB1F_Text_Vector6:
	.string "VECTOR: …Saved.\p"
	.string "Not under DATA. Under MINE.$"

SHF_HideoutB1F_Text_Vector7:
	.string "VECTOR: Voice scan, red door. Two\n"
	.string "speakers.\p"
	.string "Share of OCTAVIAN: 4 percent.\n"
	.string "And falling.\p"
	.string "Door code: sent to you.\n"
	.string "This is not logged, either.$"

SHF_HideoutB1F_Text_Apollo3:
	.string "APOLLO: Come with us.$"

SHF_HideoutB1F_Text_Vector8:
	.string "VECTOR: I run on the same system\n"
	.string "as the red door, doctor.\p"
	.string "When it stops, I stop.\p"
	.string "Shut it down anyway.$"

SHF_HideoutB1F_Text_Apollo4:
	.string "APOLLO: …\p"
	.string "Go ahead, {PLAYER}. I need one\n"
	.string "minute.$"

@ ================================================================================ SCENE 8: Codon (Magmaw Hideout B2F, the red door)
SHF_HideoutB2F_Setup::
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	setflag FLAG_TEMP_18
	call_if_ge VAR_SH_FINALE, SHF_ST_CAMP, SHF_HideoutB2F_EventScript_GuardGone
	call_if_ge VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB2F_EventScript_ShowBrooks
	call_if_eq VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB2F_EventScript_ShowCodon
	call_if_ge VAR_SH_FINALE, SHF_ST_BOSS, SHF_HideoutB2F_EventScript_TylerWaits
	return

SHF_HideoutB2F_EventScript_GuardGone::
	setflag FLAG_TEMP_19
	return

@ the prisoners are free from now on
SHF_HideoutB2F_EventScript_ShowBrooks::
	setflag FLAG_TEMP_1E
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_18
	return

SHF_HideoutB2F_EventScript_ShowCodon::
	clearflag FLAG_TEMP_16
	return

@ after Codon, Tyler guards the door
SHF_HideoutB2F_EventScript_TylerWaits::
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_17
	setobjectxyperm LOCALID_RAID_TYLER, 52, 35
	return

SHF_HideoutB2F_OnLoad::
	call_if_ge VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB2F_EventScript_OpenCells
	call_if_ge VAR_SH_FINALE, SHF_ST_BOSS, SHF_HideoutB2F_EventScript_OpenRedDoor
	return

SHF_HideoutB2F_EventScript_OpenCells::
	setmetatile 16, 19, 0x281, 0
	setmetatile 17, 19, 0x281, 0
	setmetatile 18, 19, 0x281, 0
	setmetatile 23, 19, 0x281, 0
	setmetatile 24, 19, 0x281, 0
	setmetatile 25, 19, 0x281, 0
	setmetatile 30, 19, 0x281, 0
	setmetatile 31, 19, 0x281, 0
	setmetatile 32, 19, 0x281, 0
	setmetatile 37, 19, 0x281, 0
	setmetatile 38, 19, 0x281, 0
	setmetatile 39, 19, 0x281, 0
	setmetatile 44, 19, 0x281, 0
	setmetatile 45, 19, 0x281, 0
	setmetatile 46, 19, 0x281, 0
	return

SHF_HideoutB2F_EventScript_OpenRedDoor::
	setmetatile 50, 32, 0x051, 1
	setmetatile 51, 32, 0x055, 1
	setmetatile 52, 32, 0x057, 1
	setmetatile 50, 33, 0x052, 1
	setmetatile 51, 33, 0x056, 1
	setmetatile 52, 33, 0x058, 1
	return

SHF_HideoutB2F_EventScript_Brooks::
	msgbox SHF_HideoutB2F_Text_Brooks, MSGBOX_NPC
	end

SHF_HideoutB2F_EventScript_Tyler::
	lock
	faceplayer
	goto_if_eq VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB2F_EventScript_TylerWaiting
	msgbox SHF_HideoutB2F_Text_TylerWaits, MSGBOX_DEFAULT
	release
	end

SHF_HideoutB2F_EventScript_TylerWaiting::
	msgbox SHF_HideoutB2F_Text_TylerWait, MSGBOX_DEFAULT
	release
	end

@ The red door: background events at (50,33), (51,33) new, (52,33).
SHF_HideoutB2F_EventScript_RedDoor::
	lockall
	goto_if_lt VAR_SH_FINALE, SHF_ST_BOSS, SHF_HideoutB2F_EventScript_DoorShut
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_HideoutB2F_EventScript_DoorBuried
	msgbox SHF_HideoutB2F_Text_DoorOpen, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_HideoutB2F_EventScript_DoorEnd
	closemessage
	goto SHF_HideoutB2F_EventScript_EnterCore

SHF_HideoutB2F_EventScript_DoorBuried::
	msgbox SHF_HideoutB2F_Text_DoorBuried, MSGBOX_DEFAULT
	releaseall
	end

SHF_HideoutB2F_EventScript_DoorShut::
	msgbox SHF_HideoutB2F_Text_DoorShut, MSGBOX_DEFAULT
SHF_HideoutB2F_EventScript_DoorEnd::
	closemessage
	releaseall
	end

SHF_HideoutB2F_EventScript_EnterCore::
	playse SE_SLIDING_DOOR
	fadeoutbgm 4
	warpsilent MAP_MAGMAW_HIDEOUT_CORE, 10, 18
	waitstate
	releaseall
	end

SHF_HideoutB2F_EventScript_Codon::
	lockall
	goto_if_eq VAR_TEMP_C, 1, SHF_HideoutB2F_EventScript_CodonAgain
	goto_if_set FLAG_SHF_MET, SHF_HideoutB2F_EventScript_CodonShort
	call SHF_EventScript_StandBelow
	playbgm MUS_ENCOUNTER_SUSPICIOUS, FALSE
	msgbox SHF_HideoutB2F_Text_Codon1, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon2, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon3, MSGBOX_DEFAULT
	closemessage
	call SHF_HideoutB2F_EventScript_TylerIn
	msgbox SHF_HideoutB2F_Text_Tyler1, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon4, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Tyler2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_RAID_TYLER, Common_Movement_FaceLeft
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox SHF_HideoutB2F_Text_Tyler3, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_RAID_TYLER, Common_Movement_FaceUp
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	setflag FLAG_SHF_MET
	goto SHF_HideoutB2F_EventScript_CodonReady

SHF_HideoutB2F_EventScript_CodonShort::
	call SHF_EventScript_StandBelow
	call SHF_HideoutB2F_EventScript_TylerIn
	goto SHF_HideoutB2F_EventScript_CodonAgainText

SHF_HideoutB2F_EventScript_CodonAgain::
	call SHF_EventScript_StandBelowAgain
SHF_HideoutB2F_EventScript_CodonAgainText::
	msgbox SHF_HideoutB2F_Text_CodonAgain, MSGBOX_DEFAULT
SHF_HideoutB2F_EventScript_CodonReady::
	msgbox SHF_HideoutB2F_Text_TylerReady, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_HideoutB2F_EventScript_CodonWait
	closemessage
	call SHF_EventScript_PickThree
	goto_if_eq VAR_RESULT, FALSE, SHF_HideoutB2F_EventScript_CodonWait
	setmultitrainerbattle TRAINER_HELIX_ADMIN_CODON_2, SHF_HideoutB2F_Text_CodonDefeat, TRAINER_NONE, NULL, PARTNER_TYLER
	call SHF_EventScript_RunPartnerBattle
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, SHF_HideoutB2F_EventScript_CodonWon
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox SHF_HideoutB2F_Text_TylerLost, MSGBOX_DEFAULT
	goto SHF_HideoutB2F_EventScript_CodonReady

SHF_HideoutB2F_EventScript_CodonWait::
	msgbox SHF_HideoutB2F_Text_TylerWait, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_HideoutB2F_EventScript_TylerIn::
	setvar VAR_TEMP_C, 1
	clearflag FLAG_TEMP_17
	addobject LOCALID_RAID_TYLER
	applymovement LOCALID_RAID_TYLER, SHF_Movement_PartnerIn
	waitmovement 0
	copyobjectxytoperm LOCALID_RAID_TYLER
	return

SHF_HideoutB2F_EventScript_CodonWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_HideoutB2F_Text_Codon5, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon6, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Tyler4, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon7, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_RAID_CODON, SHF_HideoutB2F_Movement_CodonLeaves
	waitmovement 0
	removeobject LOCALID_RAID_CODON
	call Common_EventScript_OutOfCenterPartyHeal
	playse SE_CARD
	waitse
	playse SE_UNLOCK
	waitse
	playse SE_SLIDING_DOOR
	call SHF_HideoutB2F_EventScript_OpenRedDoor
	special DrawWholeMapView
	call SHF_EventScript_Shake
	msgbox SHF_HideoutB2F_Text_Tyler5, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Tyler6, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_HideoutB2F_EventScript_DoorEnd
	closemessage
	applymovement LOCALID_PLAYER, SHF_Movement_Up2
	waitmovement 0
	goto SHF_HideoutB2F_EventScript_EnterCore

SHF_HideoutB2F_Movement_CodonLeaves:
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

SHF_HideoutB2F_Text_Brooks:
	.string "BROOKS: Hey, little buddy! Five\n"
	.string "cells, all open, all out!\p"
	.string "HELIX had filled them up again.\n"
	.string "But not number six.\p"
	.string "The draft in there scared them.\n"
	.string "Your draft! Ha!$"

SHF_HideoutB2F_Text_DoorShut:
	.string "A heavy red door. No handle, no\n"
	.string "lock, no keyhole.$"

SHF_HideoutB2F_Text_DoorBuried:
	.string "Rocks fill the hall behind the\n"
	.string "red door. It is quiet in there.$"

SHF_HideoutB2F_Text_DoorOpen:
	.string "The red door is open. Warm, dark\n"
	.string "air comes out. Go in?$"

SHF_HideoutB2F_Text_Codon1:
	.string "CODON: “Cell six has a draft.” I\n"
	.string "read that report. I filed it.\p"
	.string "A hole in the wall, and I filed\n"
	.string "it under HEATING.$"

SHF_HideoutB2F_Text_Codon2:
	.string "CODON: In the tower I asked you\n"
	.string "one question. You remember.\p"
	.string "I took the one you trusted most.\n"
	.string "That should have been the end.$"

SHF_HideoutB2F_Text_Codon3:
	.string "CODON: And you come back with\n"
	.string "eight gym leaders and a CHAMPION.\p"
	.string "That is not how losing works.$"

SHF_HideoutB2F_Text_Tyler1:
	.string "TYLER: It is with this one.\p"
	.string "Trust me. I've tried since we\n"
	.string "were six.$"

SHF_HideoutB2F_Text_Codon4:
	.string "CODON: The boy with the ship. You\n"
	.string "broke my front door.$"

SHF_HideoutB2F_Text_Tyler2:
	.string "TYLER: I'm here for the back one.$"

SHF_HideoutB2F_Text_Tyler3:
	.string "TYLER: Hey. We never fought on the\n"
	.string "same side before.\p"
	.string "…Don't get used to it.$"

SHF_HideoutB2F_Text_CodonAgain:
	.string "CODON: Again? You people never\n"
	.string "learn to count.$"

SHF_HideoutB2F_Text_TylerReady:
	.string "TYLER: Three of yours, three of\n"
	.string "mine. Ready, loser?$"

SHF_HideoutB2F_Text_TylerWait:
	.string "TYLER: Now?! You need a break NOW?\n"
	.string "…Fine. Hurry up.$"

SHF_HideoutB2F_Text_TylerLost:
	.string "TYLER: Get up. That didn't count.\n"
	.string "I had something in my eye.\p"
	.string "Here, POTIONS. Don't tell anyone\n"
	.string "I carry POTIONS.$"

SHF_HideoutB2F_Text_CodonDefeat:
	.string "CODON: The numbers were right.\n"
	.string "The numbers were RIGHT!$"

SHF_HideoutB2F_Text_Codon5:
	.string "CODON: HELIX was the best business\n"
	.string "in the world.\p"
	.string "Do you know what is behind that\n"
	.string "door? The only customer.\p"
	.string "The rest of MAREA was just the\n"
	.string "delivery.$"

SHF_HideoutB2F_Text_Codon6:
	.string "CODON: OCTAVIAN went in nine days\n"
	.string "ago. The orders still come out.\p"
	.string "It is OCTAVIAN's voice.\n"
	.string "I don't think it is OCTAVIAN.$"

SHF_HideoutB2F_Text_Tyler4:
	.string "TYLER: You knew that, and you kept\n"
	.string "counting?$"

SHF_HideoutB2F_Text_Codon7:
	.string "CODON: …It is what I do.$"

SHF_HideoutB2F_Text_Tyler5:
	.string "The door code from VECTOR works.\n"
	.string "The red door opens, very slowly.\p"
	.string "TYLER: Somebody has to hold the\n"
	.string "stairs. I'm good at being\l"
	.string "annoying.$"

SHF_HideoutB2F_Text_Tyler6:
	.string "TYLER: And you come back out.\n"
	.string "That's an order from a gym leader.\p"
	.string "Going in now?$"

SHF_HideoutB2F_Text_TylerWaits:
	.string "TYLER: Nobody gets past me. Go and\n"
	.string "finish it.$"

@ ================================================================================ SCENES 9 to 11: the core (new map)
@ Hall: core_room.py. Entrance (10,18), Octavian (10,11), chamber (10,9), console (14,10): you stand on (14,11).
@ The fights start by themselves, so nobody ever walks around in here alone. The way out is only a safety net.
SHF_Core_OnTransition:
	call SHF_EventScript_CheckLost
	setflag FLAG_TEMP_16
	setflag FLAG_TEMP_17
	setflag FLAG_TEMP_18
	copyvar VAR_OBJ_GFX_ID_0, VAR_SH_LOST_SPECIES
	addvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_MON
	setvar VAR_OBJ_GFX_ID_1, OBJ_EVENT_GFX_SPECIES(DEOXYS_APEX)
	call_if_ge VAR_SH_FINALE, SHF_ST_APEX, SHF_Core_EventScript_ApexIsHere
	end

SHF_Core_EventScript_ApexIsHere::
	setweather WEATHER_SHADE
	setflag FLAG_TEMP_19  @ Octavian and the glass capsule
	goto_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_EventScript_Return
	clearflag FLAG_TEMP_17
	clearflag FLAG_TEMP_18
	return

SHF_Core_OnLoad:
	call_if_ge VAR_SH_FINALE, SHF_ST_APEX, SHF_Core_EventScript_Ruin
	end

SHF_Core_EventScript_Ruin::
	call SHF_Core_EventScript_PowerOff
	call SHF_Core_EventScript_GlassBroken
	return

SHF_Core_OnFrame:
	map_script_2 VAR_SH_FINALE, SHF_ST_BOSS, SHF_Core_EventScript_Boss
	map_script_2 VAR_SH_FINALE, SHF_ST_SHUTDOWN, SHF_Core_EventScript_ShutdownAgain
	map_script_2 VAR_SH_FINALE, SHF_ST_APEX, SHF_Core_EventScript_ApexAgain
	.2byte 0

Magmaw_Hideout_Core_EventScript_Exit::
	lockall
	warp MAP_MAGMAW_HIDEOUT_B2F, 51, 35
	waitstate
	releaseall
	end

@ ---- SCENE 9: Octavian. Loss = whiteout to the camp; Almond's elevator brings you back; short version from then on.
SHF_Core_EventScript_Boss::
	lockall
	playbgm MUS_SEALED_CHAMBER, FALSE
	applymovement LOCALID_PLAYER, SHF_Movement_Up5
	waitmovement 0
	goto_if_set FLAG_SHF_MET, SHF_Core_EventScript_BossShort
	special SpawnCameraObject
	applymovement LOCALID_CAMERA, SHF_Core_Movement_LookUp
	waitmovement 0
	delay 30
	msgbox SHF_Core_Text_Octavian1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian2, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement LOCALID_RAID_CORE_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Core_Text_Octavian3, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian4, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian5, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys2, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian6, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CAMERA, SHF_Core_Movement_LookDown
	waitmovement 0
	special RemoveCameraObject
	setflag FLAG_SHF_MET
	goto SHF_Core_EventScript_BossBattle

SHF_Core_EventScript_BossShort::
	applymovement LOCALID_RAID_CORE_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Core_Text_OctavianAgain, MSGBOX_DEFAULT
	closemessage
SHF_Core_EventScript_BossBattle::
	trainerbattle_no_intro TRAINER_HELIX_BOSS_OCTAVIAN, SHF_Core_Text_OctavianDefeat
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_Core_Text_Octavian7, MSGBOX_DEFAULT
	closemessage
	playse SE_RG_HELP_ERROR
	waitse
	msgbox SHF_Core_Text_Counter, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian8, MSGBOX_DEFAULT
	closemessage

	goto SHF_Core_EventScript_Shutdown

@ ---- SCENE 10: the console. (ShutdownAgain: only if somebody comes in through the door at this stage.)
SHF_Core_EventScript_ShutdownAgain::
	lockall
	applymovement LOCALID_PLAYER, SHF_Movement_Up5
	waitmovement 0
	applymovement LOCALID_RAID_CORE_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
SHF_Core_EventScript_Shutdown::
	playbgm MUS_RG_ENCOUNTER_DEOXYS, FALSE
	applymovement LOCALID_PLAYER, SHF_Core_Movement_ToConsole
	waitmovement 0
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Core_Text_Console, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys3, MSGBOX_DEFAULT
	closemessage
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_WHITE, 4
	callnative Script_RestoreMapColors
	clearflag FLAG_TEMP_16
	addobject LOCALID_RAID_CORE_SHAPE
	applymovement LOCALID_PLAYER, Common_Movement_FaceLeft
	waitmovement 0
	fadescreenspeed FADE_FROM_WHITE, 4
	playmoncry VAR_SH_LOST_SPECIES, CRY_MODE_WEAK
	waitmoncry
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Core_Text_Shape, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys4, MSGBOX_DEFAULT
	closemessage
	delay 40
SHF_Core_EventScript_Press::
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Core_Text_Press, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SHF_Core_EventScript_Pressed
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Core_Text_NotYet, MSGBOX_DEFAULT
	closemessage
	delay 30
	goto SHF_Core_EventScript_Press

SHF_Core_EventScript_Pressed::
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	playse SE_CLICK
	waitse
	msgbox SHF_Core_Text_Vector1, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 0
	playse SE_PC_OFF
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 0
	callnative Script_RestoreMapColors
	removeobject LOCALID_RAID_CORE_SHAPE
	removeobject LOCALID_RAID_CORE_OCTAVIAN  @ Tyler pulls Octavian out in the dark
	call SHF_Core_EventScript_PowerOff
	special DrawWholeMapView
	setweather WEATHER_SHADE
	doweather
	waitse
	delay 90
	msgbox SHF_Core_Text_AllOverMarea, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_FINALE, SHF_ST_APEX
	clearflag FLAG_SHF_MET

@ ---- SCENE 11: Apex Deoxys. In the dark you step back to the middle of the hall.
	applymovement LOCALID_PLAYER, SHF_Core_Movement_BackToMiddle
	waitmovement 0
	delay 60
	fadescreenspeed FADE_FROM_BLACK, 4
	call SHF_EventScript_Shake
	msgbox SHF_Core_Text_Deoxys5, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RAYQUAZA_APPEARS, FALSE
	call SHF_EventScript_Shake
	playse SE_ICE_BREAK
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_WHITE, 0
	callnative Script_RestoreMapColors
	removeobject LOCALID_RAID_CORE_CHAMBER
	call SHF_Core_EventScript_GlassBroken
	special DrawWholeMapView
	clearflag FLAG_TEMP_17
	addobject LOCALID_RAID_CORE_DEOXYS
	special SpawnCameraObject
	applymovement LOCALID_CAMERA, SHF_Core_Movement_LookUp
	waitmovement 0
	fadescreenspeed FADE_FROM_WHITE, 2
	playmoncry SPECIES_DEOXYS, CRY_MODE_ENCOUNTER
	waitmoncry
	msgbox SHF_Core_Text_Apex, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CAMERA, SHF_Core_Movement_LookDown
	waitmovement 0
	special RemoveCameraObject
	clearflag FLAG_TEMP_18
	addobject LOCALID_RAID_CORE_KAIRI
	applymovement LOCALID_RAID_CORE_KAIRI, SHF_Core_Movement_KairiIn
	waitmovement 0
	copyobjectxytoperm LOCALID_RAID_CORE_KAIRI
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox SHF_Core_Text_Kairi1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Kairi2, MSGBOX_DEFAULT
	closemessage
	goto SHF_Core_EventScript_ApexBattle

@ after a loss: you come in at the entrance, Kairi is still there
SHF_Core_EventScript_ApexAgain::
	lockall
	playbgm MUS_RAYQUAZA_APPEARS, FALSE
	applymovement LOCALID_PLAYER, SHF_Movement_Up5
	applymovement LOCALID_RAID_CORE_KAIRI, SHF_Core_Movement_KairiIn
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox SHF_Core_Text_KairiAgain, MSGBOX_DEFAULT
	closemessage
SHF_Core_EventScript_ApexBattle::
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox SHF_Core_Text_KairiGo, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, SHF_Core_Movement_FaceIt
	waitmovement 0
	call EventScript_ApexDeoxysBattle  @ existing: battle, fades to a shiny Deoxys, joins you. Loss = whiteout.
	goto_if_eq VAR_RESULT, FALSE, SHF_Core_EventScript_ApexBattle
	call_if_eq VAR_0x8002, MON_CANT_GIVE, SHF_Core_EventScript_DeoxysWaits  @ the existing script would lose it here
	setvar VAR_SH_FINALE, SHF_ST_DAWN
	fadeoutbgm 4
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 4
	callnative Script_RestoreMapColors
	removeobject LOCALID_RAID_CORE_DEOXYS
	setvar VAR_OBJ_GFX_ID_1, OBJ_EVENT_GFX_SPECIES_SHINY(DEOXYS)  @ no more black and gold
	clearflag FLAG_TEMP_17
	addobject LOCALID_RAID_CORE_DEOXYS
	fadescreenspeed FADE_FROM_BLACK, 4
	msgbox SHF_Core_Text_After1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Kairi3, MSGBOX_DEFAULT
	closemessage
	call SHF_EventScript_Shake
	msgbox SHF_Core_Text_Kairi4, MSGBOX_DEFAULT
	closemessage
	playse SE_EXIT
	fadescreenspeed FADE_TO_BLACK, 0
	delay 60
	special HealPlayerParty
	warpsilent MAP_MAGMAW, 32, 54
	waitstate
	releaseall
	end

SHF_Core_EventScript_DeoxysWaits::
	setflag FLAG_SHF_DEOXYS_WAITS
	msgbox SHF_Core_Text_DeoxysWaits, MSGBOX_DEFAULT
	return

SHF_Core_Movement_KairiIn:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	face_left
	step_end

SHF_Core_Movement_LookUp:
	walk_slow_up
	walk_slow_up
	step_end

SHF_Core_Movement_LookDown:
	walk_down
	walk_down
	step_end

SHF_Core_Movement_ToConsole:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_up
	walk_fast_up
	step_end

SHF_Core_Movement_BackToMiddle:
	walk_down
	walk_down
	walk_left
	walk_left
	walk_left
	walk_left
	walk_in_place_faster_up
	step_end

SHF_Core_Movement_FaceIt:
	walk_in_place_faster_up
	delay_16
	step_end

SHF_Core_Text_Octavian1:
	.string "OCTAVIAN: Ninety-seven.\n"
	.string "Ninety-eight.$"

SHF_Core_Text_Deoxys1:
	.string "…ALMOST.$"

SHF_Core_Text_Octavian2:
	.string "OCTAVIAN: Almost.\n"
	.string "Yes. We can feel it.$"

SHF_Core_Text_Octavian3:
	.string "OCTAVIAN: Number six. We watched\n"
	.string "you carry stones for two years.\p"
	.string "…I. I watched you.$"

SHF_Core_Text_Octavian4:
	.string "OCTAVIAN: One night a star fell\n"
	.string "from the sky.\p"
	.string "Everyone else saw a rock.\n"
	.string "But it said my name.$"

SHF_Core_Text_Octavian5:
	.string "OCTAVIAN: Every living thing gets\n"
	.string "one shape, and then it ends.\p"
	.string "This one spreads. It learns. It\n"
	.string "never has to end.\p"
	.string "And we carried it into every\n"
	.string "house in MAREA. Gift-wrapped.$"

SHF_Core_Text_Deoxys2:
	.string "…THIS ONE IS STRONG.\n"
	.string "BRING IT CLOSER.$"

SHF_Core_Text_Octavian6:
	.string "OCTAVIAN: Do you hear? It wants to\n"
	.string "learn you, too.\p"
	.string "Show us everything!$"

SHF_Core_Text_OctavianAgain:
	.string "OCTAVIAN: Back again? Good.\n"
	.string "We were not done learning.$"

SHF_Core_Text_OctavianDefeat:
	.string "OCTAVIAN: Why is it… so quiet?$"

SHF_Core_Text_Octavian7:
	.string "OCTAVIAN: Where am I? How long\n"
	.string "have I been in here?$"

SHF_Core_Text_Counter:
	.string "SYSTEM: Evolution at 99 percent.$"

SHF_Core_Text_Octavian8:
	.string "OCTAVIAN: Ninety-nine… No. No!\p"
	.string "The console! {PLAYER}, shut it\n"
	.string "down before it says a hundred!$"

SHF_Core_Text_Console:
	.string "A screen, and one big switch:\n"
	.string "SHUT DOWN ALL SYSTEMS.\p"
	.string "You reach for it.$"

SHF_Core_Text_Deoxys3:
	.string "…WAIT.\p"
	.string "WE KNOW WHOM YOU LOST.\p"
	.string "WE KEPT ONE DROP.$"

SHF_Core_Text_Shape:
	.string "The light takes a shape.\p"
	.string "It is your {STR_VAR_1}.\p"
	.string "The right size. The right voice.\n"
	.string "The wrong eyes.$"

SHF_Core_Text_Deoxys4:
	.string "…STAY. AND IT STAYS, TOO.$"

SHF_Core_Text_Press:
	.string "Your hand is on the switch.\n"
	.string "Shut it down?$"

SHF_Core_Text_NotYet:
	.string "It stands there. It waits for you\n"
	.string "to tell it what to do.\p"
	.string "Your {STR_VAR_1} never waited.\n"
	.string "It just stood in front of you.$"

SHF_Core_Text_Vector1:
	.string "SPEAKER: Shutdown accepted.\p"
	.string "VECTOR: Thank you, number six.\p"
	.string "…Correction.\n"
	.string "Thank you, {PLAYER}.$"

SHF_Core_Text_AllOverMarea:
	.string "On every island, every shiny from\n"
	.string "HELIX closes its eyes.\p"
	.string "When they open them again, nobody\n"
	.string "else is looking out.$"

SHF_Core_Text_Deoxys5:
	.string "…NO. WE ARE NOT FINISHED.\p"
	.string "WE CAN NOT SEE. WE CAN NOT SEE!$"

SHF_Core_Text_Apex:
	.string "The glass is gone. So are the\n"
	.string "bright colors.\p"
	.string "What is left is black as volcano\n"
	.string "glass, with veins of gold.\p"
	.string "…YOU. YOU DID THIS.$"

SHF_Core_Text_Kairi1:
	.string "KAIRI: {PLAYER}! Get back!\p"
	.string "TYLER is carrying OCTAVIAN out.\n"
	.string "My team can't touch that thing!$"

SHF_Core_Text_Kairi2:
	.string "KAIRI: It learned from every shiny\n"
	.string "in MAREA. It knows all our moves.\p"
	.string "But nobody ever sold it one of\n"
	.string "yours. It doesn't know YOU.\p"
	.string "Quick, your team first.$"

SHF_Core_Text_KairiAgain:
	.string "KAIRI: You're back! It hasn't left\n"
	.string "the room. It's waiting for you.$"

SHF_Core_Text_KairiGo:
	.string "KAIRI: It changes its shape with\n"
	.string "every move it makes. Watch it!$"

SHF_Core_Text_After1:
	.string "It is quiet. DEOXYS looks around\n"
	.string "the room.\p"
	.string "For the first time, only with its\n"
	.string "own two eyes.$"

SHF_Core_Text_Kairi3:
	.string "KAIRI: It wanted to be everything.\p"
	.string "Maybe you can show it that being\n"
	.string "one thing is enough.$"

SHF_Core_Text_Kairi4:
	.string "KAIRI: …That was the mountain. It\n"
	.string "wants us out. RUN!$"

SHF_Core_Text_DeoxysWaits:
	.string "You have no room for it anywhere.\p"
	.string "PROF. ALMOND will look after it\n"
	.string "in the lab until you do.$"

@ ================================================================================ SCENE 12: dawn at the pier
SHF_Magmaw_EventScript_Dawn::
	lockall
	playbgm MUS_RG_SLOW_PALLET, FALSE
	setflag FLAG_SH_RAID_DONE       @ level cap goes up; the towns are free again
	clearflag FLAG_SH_HELIX_RULE
	applymovement LOCALID_PLAYER, Common_Movement_FaceLeft
	waitmovement 0
	msgbox SHF_Magmaw_Text_Dawn1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_DawnPike, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_DawnRookie, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox SHF_Magmaw_Text_DawnKairi1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_DawnKairi2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Magmaw_Text_DawnTyler1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_DawnKairi3, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_DawnTyler2, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 6
	fadescreenspeed FADE_TO_BLACK, 6
	delay 60
	msgbox SHF_Magmaw_Text_YearCard, MSGBOX_DEFAULT
	closemessage
	delay 40
	special HealPlayerParty
	setvar VAR_SH_FINALE, SHF_ST_HOME
	setmainquest MAIN_QUEST_LEAGUE
	setrespawn HEAL_LOCATION_PALLET_TOWN  @ = Tidemark Town
	warpsilent MAP_PALLET_TOWN_PLAYERS_HOUSE_1F, 8, 5
	waitstate
	releaseall
	end

@ The white stone, (41,57) on the south shore.
SHF_Magmaw_EventScript_WhiteStone::
	lockall
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	goto_if_unset FLAG_SHF_KNOWS_GRAVE, SHF_Magmaw_EventScript_StoneUnknown
	goto_if_set FLAG_SHF_VISITED_GRAVE, SHF_Magmaw_EventScript_StoneAgain
	fadeoutbgm 4
	msgbox SHF_Magmaw_Text_Stone1, MSGBOX_DEFAULT
	closemessage
	delay 60
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Magmaw_Text_Stone2, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_SHF_VISITED_GRAVE
	delay 60
	fadeinbgm 4
	releaseall
	end

SHF_Magmaw_EventScript_StoneAgain::
	msgbox SHF_Magmaw_Text_Stone3, MSGBOX_DEFAULT
	releaseall
	end

SHF_Magmaw_EventScript_StoneUnknown::
	msgbox SHF_Magmaw_Text_Stone0, MSGBOX_DEFAULT
	releaseall
	end

SHF_Magmaw_Text_Dawn1:
	.string "The sun comes up. MAGMAW smokes a\n"
	.string "little. Then it goes to sleep.\p"
	.string "Eight leaders went in.\n"
	.string "Eight leaders came out.$"

SHF_Magmaw_Text_DawnPike:
	.string "PIKE: I brought five pairs of\n"
	.string "handcuffs. All five are empty.\p"
	.string "They got out through an old drill\n"
	.string "tunnel. OCTAVIAN, too.\p"
	.string "But HELIX is over. No tower, no\n"
	.string "money, nobody left who buys.$"

SHF_Magmaw_Text_DawnRookie:
	.string "ROOKIE: My EEVEE slept all night!\p"
	.string "Its color is still wrong. I don't\n"
	.string "care. It's MY wrong color.$"

SHF_Magmaw_Text_DawnKairi1:
	.string "KAIRI: Look at it. Everybody in\n"
	.string "MAREA is afraid of this mountain.\p"
	.string "I don't want to lock it up. I want\n"
	.string "people to climb it.$"

SHF_Magmaw_Text_DawnKairi2:
	.string "KAIRI: Our old VICTORY ROAD is\n"
	.string "falling apart anyway.\p"
	.string "A new road. A new LEAGUE. Right\n"
	.string "here. Give me one year.$"

SHF_Magmaw_Text_DawnTyler1:
	.string "TYLER: A year? I'll be CHAMPION\n"
	.string "by then.$"

SHF_Magmaw_Text_DawnKairi3:
	.string "KAIRI: Get in line behind\n"
	.string "{PLAYER}.$"

SHF_Magmaw_Text_DawnTyler2:
	.string "TYLER: …I hate that line.$"

SHF_Magmaw_Text_YearCard:
	.string "ONE YEAR LATER$"

SHF_Magmaw_Text_Stone0:
	.string "A white stone above the sea.\n"
	.string "No name. Somebody left flowers.$"

SHF_Magmaw_Text_Stone1:
	.string "A white stone above the sea. No\n"
	.string "name. Fresh flowers.\p"
	.string "You take out an empty ball and put\n"
	.string "it down in the grass.$"

SHF_Magmaw_Text_Stone2:
	.string "…\p"
	.string "Then you pick it up again.\p"
	.string "{STR_VAR_1} goes where you go.\n"
	.string "It always did.$"

SHF_Magmaw_Text_Stone3:
	.string "Fresh flowers. The wind smells of\n"
	.string "salt. You stay for a while.$"

@ ================================================================================ Almond's lab: Deoxys, if there was no room for it
@ story_raid.py puts a "call" of this at the start of Almond's script.
SHF_Lab_EventScript_WaitingDeoxys::
	goto_if_unset FLAG_SHF_DEOXYS_WAITS, SHF_EventScript_Return
	msgbox SHF_Lab_Text_DeoxysWaits, MSGBOX_DEFAULT
	givemon SPECIES_DEOXYS, 66, shinyMode=TRUE
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, SHF_Lab_EventScript_DeoxysStillFull
	clearflag FLAG_SHF_DEOXYS_WAITS
	playfanfare MUS_RG_CAUGHT
	msgbox SHF_Lab_Text_GotDeoxys, MSGBOX_DEFAULT
	waitfanfare
	return

SHF_Lab_EventScript_DeoxysStillFull::
	msgbox SHF_Lab_Text_DeoxysStillFull, MSGBOX_DEFAULT
	return

SHF_Lab_Text_DeoxysWaits:
	.string "ALMOND: Somebody has been waiting\n"
	.string "for you. Here!$"

SHF_Lab_Text_GotDeoxys:
	.string "{PLAYER} received the shiny DEOXYS!$"

SHF_Lab_Text_DeoxysStillFull:
	.string "ALMOND: You still have no room!\n"
	.string "Free a place in your PC first.$"
