@ Shining Helix: the ending. Telling the police, the raid on Magmaw, the Boss, Apex Deoxys, one year later, the old Victory Road.
@ DRAFT for the owner. NOT hooked into the game: nothing includes this file yet.
@ Every PH_*, SHF_ST_*, FLAG_SHF_*, FLAG_SH_*, VAR_SH_* and the PARTNER_* names are placeholders (/tmp/finale/placeholders.h).
@ "MISSING n" marks something that does not exist yet; the list is in storyboard.md.
@
@ Objects hidden by FLAG_TEMP_* start hidden: every map has a ..._Setup part here. Its OnTransition script must "call" it.
@ ..._OnFrame tables: add these lines to the map's own ON_FRAME table.
@ Lost battles: with a partner there is no whiteout, the partner heals you and asks again. Alone: whiteout to the camp at the
@ Magmaw pier (raid) or to the last Center (later). VAR_SH_FINALE and the flags remember everybody you already beat.

@ ================================================================================ shared pieces

SHF_EventScript_Shake::
	setvar VAR_0x8004, 1  @ vertical pan
	setvar VAR_0x8005, 2  @ horizontal pan
	setvar VAR_0x8006, 8  @ num shakes
	setvar VAR_0x8007, 4  @ shake delay
	special ShakeCamera
	waitstate
	return

@ An enemy with a wall behind can be talked to from the left, the right and below. Afterwards you always stand below.
SHF_EventScript_StandBelow::
	call_if_eq VAR_FACING, DIR_EAST, SHF_EventScript_BelowFromLeft
	call_if_eq VAR_FACING, DIR_WEST, SHF_EventScript_BelowFromRight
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
	setvar VAR_TEMP_1, 0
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
	setmainquest PH_QUEST_TELL_PIKE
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
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	setflag FLAG_TEMP_5
	setflag FLAG_TEMP_6
	call_if_eq VAR_SH_FINALE, SHF_ST_PIKE, SHF_Lumara_EventScript_ShowPike
	call_if_eq VAR_SH_FINALE, SHF_ST_PIER, SHF_Lumara_EventScript_ShowPier
	call_if_ge VAR_SH_FINALE, SHF_ST_OLD_ROAD, SHF_Lumara_EventScript_RoadOpen
	return

SHF_Lumara_EventScript_ShowPike::
	clearflag FLAG_TEMP_3
	return

SHF_Lumara_EventScript_ShowPier::
	clearflag FLAG_TEMP_5
	return

SHF_Lumara_EventScript_RoadOpen::
	setobjectxyperm PH_LID_ROAD_WORKER, 11, 13
	return

@ ---- SCENE 1: Chief Pike. Script of Pike and the Rookie.
SHF_Lumara_EventScript_Pike::
	lockall
	applymovement PH_LID_LUM_PIKE, Common_Movement_FacePlayer
	waitmovement 0
	msgbox SHF_Lumara_Text_Pike1, MSGBOX_DEFAULT
	closemessage
	fadeoutbgm 4
	fadescreenspeed FADE_TO_BLACK, 4
	setobjectxy LOCALID_PLAYER, 18, 41
	turnobject LOCALID_PLAYER, DIR_NORTH
	msgbox SHF_Lumara_Text_Tell, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement PH_LID_LUM_PIKE, Common_Movement_FaceDown
	waitmovement 0
	fadescreenspeed FADE_FROM_BLACK, 4
	msgbox SHF_Lumara_Text_Rookie1, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Pike2, MSGBOX_DEFAULT
	closemessage
	applymovement PH_LID_LUM_ROOKIE, Common_Movement_FaceRight
	waitmovement 0
	delay 30
	msgbox SHF_Lumara_Text_Rookie2, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_SEALED_CHAMBER, FALSE
	applymovement PH_LID_LUM_EEVEE, Common_Movement_FaceLeft
	waitmovement 0
	playmoncry SPECIES_EEVEE, CRY_MODE_WEAK
	waitmoncry
	msgbox SHF_Lumara_Text_Eevee, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_Pike3, MSGBOX_DEFAULT
	closemessage
	delay 40
	playbgm MUS_RG_ENCOUNTER_GYM_LEADER, FALSE
	clearflag FLAG_TEMP_4
	addobject PH_LID_LUM_KAIRI
	applymovement PH_LID_LUM_KAIRI, SHF_Lumara_Movement_KairiIn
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
	setmainquest MAIN_QUEST_GYM_8
	fadescreenspeed FADE_TO_BLACK, 4
	removeobject PH_LID_LUM_KAIRI
	removeobject PH_LID_LUM_PIKE
	removeobject PH_LID_LUM_ROOKIE
	removeobject PH_LID_LUM_EEVEE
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
	setrespawn PH_HEAL_MAGMAW  @ MISSING 1
	warpsilent MAP_MAGMAW, PH_CAMP_X, PH_CAMP_Y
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
	setflag FLAG_TEMP_5
	setflag FLAG_TEMP_6
	setflag FLAG_TEMP_8
	setflag FLAG_TEMP_9
	call_if_eq VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_ShowTeam
	call_if_ge VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_ShowCamp
	call_if_ge VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Magmaw_EventScript_GateOpen
	call_if_ge VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_CampGone
	call_if_eq VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_ShowDawn
	return

SHF_Magmaw_EventScript_ShowTeam::
	clearflag FLAG_TEMP_5
	return

SHF_Magmaw_EventScript_ShowCamp::
	clearflag FLAG_TEMP_6
	clearflag FLAG_TEMP_8
	return

SHF_Magmaw_EventScript_GateOpen::
	setflag FLAG_TEMP_7
	return

SHF_Magmaw_EventScript_CampGone::
	setflag FLAG_TEMP_6
	setflag FLAG_TEMP_8
	return

SHF_Magmaw_EventScript_ShowDawn::
	clearflag FLAG_TEMP_9
	return

SHF_Magmaw_OnFrame::
	map_script_2 VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_Landing
	map_script_2 VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_Dawn
	.2byte 0

@ ---- SCENE 4: the landing
SHF_Magmaw_EventScript_Landing::
	lockall
	playbgm MUS_RG_ROCKET_HIDEOUT, FALSE
	applymovement LOCALID_PLAYER, SHF_Movement_Up4
	waitmovement 0
	msgbox SHF_Magmaw_Text_Almond1, MSGBOX_DEFAULT
	msgbox SHF_Magmaw_Text_Kairi1, MSGBOX_DEFAULT
	closemessage
	applymovement PH_LID_CAMP_APOLLO, SHF_Magmaw_Movement_StepUp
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
	fadescreenspeed FADE_TO_BLACK, 2
	removeobject PH_LID_CAMP_KAIRI
	removeobject PH_LID_CAMP_VENESSA
	removeobject PH_LID_CAMP_APOLLO
	removeobject PH_LID_CAMP_GIDEON
	removeobject PH_LID_CAMP_TYLER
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
	warp MAP_LUMARA_CITY, PH_LUM_PIER_X, PH_LUM_PIER_Y
	waitstate
	release
	end

SHF_Magmaw_EventScript_BoatmanOld::
	msgbox SHF_Magmaw_Text_BoatmanOld, MSGBOX_DEFAULT
	release
	end

@ Add to the ferry list (sh_ferry.inc) after Lumara: stop 6.
SHF_EventScript_FerryAsk6::
	goto_if_eq VAR_0x8004, 6, SH_EventScript_FerryNone
	goto_if_lt VAR_SH_FINALE, SHF_ST_GENE, SH_EventScript_FerryNone
	msgbox SHF_Text_FerrySail6, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryNone
	msgbox SH_Text_FerryAllAboard, MSGBOX_DEFAULT
	closemessage
	setrespawn PH_HEAL_MAGMAW  @ MISSING 1
	warp MAP_MAGMAW, PH_CAMP_X, PH_CAMP_Y
	waitstate
	release
	end

@ ---- the gate. Script of the guard at (43,21) before Gene is beaten, and of Tobias.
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

SHF_Magmaw_Text_BoatmanOld:
	.string "That's no sea out there. It's\n"
	.string "lava, all the way to the rocks.$"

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
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	call_if_eq VAR_SH_FINALE, SHF_ST_GENE, SHF_PyroCave_EventScript_ShowGene
	return

SHF_PyroCave_EventScript_ShowGene::
	clearflag FLAG_TEMP_2
	return

SHF_PyroCave_EventScript_Gene::
	lockall
	goto_if_eq VAR_TEMP_1, 1, SHF_PyroCave_EventScript_GeneAgain
	goto_if_set FLAG_SHF_MET, SHF_PyroCave_EventScript_GeneShort
	fadeoutbgm 1
	msgbox SHF_PyroCave_Text_Gene1, MSGBOX_DEFAULT
	closemessage
	call SHF_EventScript_StandBelow
	applymovement PH_LID_GENE, SHF_Movement_Notice
	waitmovement 0
	applymovement PH_LID_GENE, Common_Movement_FaceDown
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
	applymovement PH_LID_GENE, Common_Movement_FaceDown
	waitmovement 0
	call SHF_PyroCave_EventScript_MarleyIn
SHF_PyroCave_EventScript_GeneAgain::
	call SHF_EventScript_StandBelow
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
	setvar VAR_TEMP_1, 1
	clearflag FLAG_TEMP_3
	addobject PH_LID_MARLEY
	applymovement PH_LID_MARLEY, SHF_Movement_PartnerIn
	waitmovement 0
	return

SHF_PyroCave_EventScript_GeneWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_PyroCave_Text_Gene5, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Marley3, MSGBOX_DEFAULT
	msgbox SHF_PyroCave_Text_Gene6, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RG_RIVAL_EXIT, FALSE
	applymovement PH_LID_GENE, SHF_PyroCave_Movement_GeneRuns
	waitmovement 0
	removeobject PH_LID_GENE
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
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	call_if_eq VAR_SH_FINALE, SHF_ST_LOCUS, SHF_Hideout1F_EventScript_ShowLocus
	return

SHF_Hideout1F_EventScript_ShowLocus::
	clearflag FLAG_TEMP_2
	return

SHF_Hideout1F_EventScript_Locus::
	lockall
	goto_if_eq VAR_SH_FINALE, SHF_ST_VECTOR, SHF_Hideout1F_EventScript_LocusDone
	goto_if_eq VAR_TEMP_1, 1, SHF_Hideout1F_EventScript_LocusAgain
	goto_if_set FLAG_SHF_MET, SHF_Hideout1F_EventScript_LocusShort
	fadeoutbgm 1
	delay 40
	msgbox SHF_Hideout1F_Text_Locus1, MSGBOX_DEFAULT
	closemessage
	call SHF_EventScript_StandBelow
	delay 40
	applymovement PH_LID_LOCUS, Common_Movement_FaceDown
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
	applymovement PH_LID_LOCUS, Common_Movement_FaceDown
	waitmovement 0
	call SHF_Hideout1F_EventScript_GideonIn
SHF_Hideout1F_EventScript_LocusAgain::
	call SHF_EventScript_StandBelow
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
	setvar VAR_TEMP_1, 1
	clearflag FLAG_TEMP_3
	addobject PH_LID_GIDEON
	applymovement PH_LID_GIDEON, SHF_Movement_PartnerIn
	waitmovement 0
	return

SHF_Hideout1F_EventScript_LocusWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_Hideout1F_Text_Locus4, MSGBOX_DEFAULT
	msgbox SHF_Hideout1F_Text_Locus5, MSGBOX_DEFAULT
	setflag FLAG_SHF_KNOWS_GRAVE
	closemessage
	applymovement PH_LID_LOCUS, SHF_Hideout1F_Movement_LocusAside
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
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	call_if_ge VAR_SH_FINALE, SHF_ST_VECTOR, SHF_HideoutB1F_EventScript_ShowRoyce
	call_if_eq VAR_SH_FINALE, SHF_ST_VECTOR, SHF_HideoutB1F_EventScript_ShowVector
	return

SHF_HideoutB1F_EventScript_ShowRoyce::
	clearflag FLAG_TEMP_4
	return

SHF_HideoutB1F_EventScript_ShowVector::
	clearflag FLAG_TEMP_2
	return

SHF_HideoutB1F_EventScript_Royce::
	msgbox SHF_HideoutB1F_Text_Royce, MSGBOX_NPC
	end

SHF_HideoutB1F_EventScript_Vector::
	lockall
	goto_if_eq VAR_TEMP_1, 1, SHF_HideoutB1F_EventScript_VectorAgain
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
	applymovement PH_LID_VECTOR, SHF_HideoutB1F_Movement_Flicker
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHF_HideoutB1F_Text_Vector4, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
	goto SHF_HideoutB1F_EventScript_VectorReady

SHF_HideoutB1F_EventScript_VectorShort::
	call SHF_EventScript_StandBelow
	call SHF_HideoutB1F_EventScript_ApolloIn
SHF_HideoutB1F_EventScript_VectorAgain::
	call SHF_EventScript_StandBelow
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
	setvar VAR_TEMP_1, 1
	clearflag FLAG_TEMP_3
	addobject PH_LID_APOLLO
	applymovement PH_LID_APOLLO, SHF_Movement_PartnerIn
	waitmovement 0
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
	applymovement PH_LID_VECTOR, SHF_HideoutB1F_Movement_FlickerOut
	waitmovement 0
	playse SE_PC_OFF
	removeobject PH_LID_VECTOR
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
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	call_if_ge VAR_SH_FINALE, SHF_ST_CAMP, SHF_HideoutB2F_EventScript_GuardGone
	call_if_ge VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB2F_EventScript_ShowBrooks
	call_if_eq VAR_SH_FINALE, SHF_ST_CODON, SHF_HideoutB2F_EventScript_ShowCodon
	call_if_ge VAR_SH_FINALE, SHF_ST_BOSS, SHF_HideoutB2F_EventScript_TylerWaits
	return

SHF_HideoutB2F_EventScript_GuardGone::
	setflag FLAG_TEMP_5
	return

SHF_HideoutB2F_EventScript_ShowBrooks::
	clearflag FLAG_TEMP_4
	return

SHF_HideoutB2F_EventScript_ShowCodon::
	clearflag FLAG_TEMP_2
	return

@ after Codon, Tyler guards the door
SHF_HideoutB2F_EventScript_TylerWaits::
	clearflag FLAG_TEMP_3
	setobjectxyperm PH_LID_TYLER, 52, 35
	return

SHF_HideoutB2F_EventScript_Brooks::
	msgbox SHF_HideoutB2F_Text_Brooks, MSGBOX_NPC
	end

SHF_HideoutB2F_EventScript_Tyler::
	msgbox SHF_HideoutB2F_Text_TylerWaits, MSGBOX_NPC
	end

@ The red door: background events at (50,33), (51,33) new, (52,33).
SHF_HideoutB2F_EventScript_RedDoor::
	lockall
	goto_if_lt VAR_SH_FINALE, SHF_ST_BOSS, SHF_HideoutB2F_EventScript_DoorShut
	msgbox SHF_HideoutB2F_Text_DoorOpen, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_HideoutB2F_EventScript_DoorEnd
	closemessage
	goto SHF_HideoutB2F_EventScript_EnterCore

SHF_HideoutB2F_EventScript_DoorShut::
	msgbox SHF_HideoutB2F_Text_DoorShut, MSGBOX_DEFAULT
SHF_HideoutB2F_EventScript_DoorEnd::
	closemessage
	releaseall
	end

SHF_HideoutB2F_EventScript_EnterCore::
	playse SE_SLIDING_DOOR
	fadeoutbgm 4
	warpsilent PH_MAP_CORE, PH_CORE_X, PH_CORE_Y  @ MISSING 2
	waitstate
	releaseall
	end

SHF_HideoutB2F_EventScript_Codon::
	lockall
	goto_if_eq VAR_TEMP_1, 1, SHF_HideoutB2F_EventScript_CodonAgain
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
	applymovement PH_LID_TYLER, Common_Movement_FaceLeft
	applymovement LOCALID_PLAYER, Common_Movement_FaceRight
	waitmovement 0
	msgbox SHF_HideoutB2F_Text_Tyler3, MSGBOX_DEFAULT
	closemessage
	applymovement PH_LID_TYLER, Common_Movement_FaceUp
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	setflag FLAG_SHF_MET
	goto SHF_HideoutB2F_EventScript_CodonReady

SHF_HideoutB2F_EventScript_CodonShort::
	call SHF_EventScript_StandBelow
	call SHF_HideoutB2F_EventScript_TylerIn
SHF_HideoutB2F_EventScript_CodonAgain::
	call SHF_EventScript_StandBelow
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
	setvar VAR_TEMP_1, 1
	clearflag FLAG_TEMP_3
	addobject PH_LID_TYLER
	applymovement PH_LID_TYLER, SHF_Movement_PartnerIn
	waitmovement 0
	return

SHF_HideoutB2F_EventScript_CodonWon::
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_HideoutB2F_Text_Codon5, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon6, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Tyler4, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Codon7, MSGBOX_DEFAULT
	closemessage
	applymovement PH_LID_CODON, SHF_HideoutB2F_Movement_CodonLeaves
	waitmovement 0
	removeobject PH_LID_CODON
	call Common_EventScript_OutOfCenterPartyHeal
	playse SE_CARD
	waitse
	playse SE_UNLOCK
	waitse
	msgbox SHF_HideoutB2F_Text_Tyler5, MSGBOX_DEFAULT
	msgbox SHF_HideoutB2F_Text_Tyler6, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_HideoutB2F_EventScript_DoorEnd
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp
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
@ Layout from the entrance (X,Y), going up: free floor (X-3,Y-8) to (X+4,Y). Octavian (X,Y-7), chamber (X,Y-9), console (X+3,Y-7).
SHF_Core_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_Core_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SHF_Core_OnFrame
	.byte 0

SHF_Core_OnTransition:
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	setflag FLAG_TEMP_4
	copyvar VAR_OBJ_GFX_ID_0, VAR_SH_LOST_SPECIES
	addvar VAR_OBJ_GFX_ID_0, OBJ_EVENT_MON
	call_if_eq VAR_SH_FINALE, SHF_ST_APEX, SHF_Core_EventScript_ApexIsHere
	end

SHF_Core_EventScript_ApexIsHere::
	clearflag FLAG_TEMP_3
	clearflag FLAG_TEMP_4
	return

SHF_Core_OnFrame:
	map_script_2 VAR_SH_FINALE, SHF_ST_BOSS, SHF_Core_EventScript_Boss
	map_script_2 VAR_SH_FINALE, SHF_ST_SHUTDOWN, SHF_Core_EventScript_Shutdown
	map_script_2 VAR_SH_FINALE, SHF_ST_APEX, SHF_Core_EventScript_ApexAgain
	.2byte 0

@ ---- SCENE 9: Octavian. Loss = whiteout to the camp; Almond's elevator brings you back; short version from then on.
SHF_Core_EventScript_Boss::
	lockall
	playbgm MUS_SEALED_CHAMBER, FALSE
	applymovement LOCALID_PLAYER, SHF_Movement_Up5
	waitmovement 0
	goto_if_set FLAG_SHF_MET, SHF_Core_EventScript_BossShort
	msgbox SHF_Core_Text_Octavian1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian2, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement PH_LID_CORE_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Core_Text_Octavian3, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian4, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian5, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys2, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Octavian6, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_SHF_MET
	goto SHF_Core_EventScript_BossBattle

SHF_Core_EventScript_BossShort::
	applymovement PH_LID_CORE_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Core_Text_OctavianAgain, MSGBOX_DEFAULT
	closemessage
SHF_Core_EventScript_BossBattle::
	@ MISSING 3: boss level = your highest level. Until then the levels in the .party file count.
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

@ ---- SCENE 10: the console. (Also starts here if the game was reset in between.)
SHF_Core_EventScript_Shutdown::
	lockall
	playbgm MUS_RG_ENCOUNTER_DEOXYS, FALSE
	fadescreen FADE_TO_BLACK
	setobjectxy LOCALID_PLAYER, PH_CONSOLE_X, PH_CONSOLE_Y
	turnobject LOCALID_PLAYER, DIR_NORTH
	turnobject PH_LID_CORE_OCTAVIAN, DIR_SOUTH
	fadescreen FADE_FROM_BLACK
	bufferspeciesname STR_VAR_1, VAR_SH_LOST_SPECIES
	msgbox SHF_Core_Text_Console, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Deoxys3, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_WHITE, 4
	clearflag FLAG_TEMP_2
	addobject PH_LID_CORE_SHAPE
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
	fadescreenspeed FADE_TO_BLACK, 0
	removeobject PH_LID_CORE_SHAPE
	waitse
	delay 90
	msgbox SHF_Core_Text_AllOverMarea, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_FINALE, SHF_ST_APEX
	clearflag FLAG_SHF_MET

@ ---- SCENE 11: Apex Deoxys
	delay 60
	fadescreenspeed FADE_FROM_BLACK, 4
	call SHF_EventScript_Shake
	msgbox SHF_Core_Text_Deoxys5, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RAYQUAZA_APPEARS, FALSE
	call SHF_EventScript_Shake
	playse SE_ICE_BREAK
	fadescreenspeed FADE_TO_WHITE, 0
	removeobject PH_LID_CORE_CHAMBER
	removeobject PH_LID_CORE_OCTAVIAN
	clearflag FLAG_TEMP_3
	addobject PH_LID_CORE_DEOXYS
	fadescreenspeed FADE_FROM_WHITE, 2
	playmoncry SPECIES_DEOXYS, CRY_MODE_ENCOUNTER
	waitmoncry
	msgbox SHF_Core_Text_Apex, MSGBOX_DEFAULT
	closemessage
	clearflag FLAG_TEMP_4
	addobject PH_LID_CORE_KAIRI
	applymovement PH_LID_CORE_KAIRI, SHF_Core_Movement_KairiIn
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Core_Text_Kairi1, MSGBOX_DEFAULT
	msgbox SHF_Core_Text_Kairi2, MSGBOX_DEFAULT
	closemessage
	goto SHF_Core_EventScript_ApexBattle

@ after a loss: you come in at the entrance, Kairi is still there
SHF_Core_EventScript_ApexAgain::
	lockall
	removeobject PH_LID_CORE_CHAMBER
	removeobject PH_LID_CORE_OCTAVIAN
	playbgm MUS_RAYQUAZA_APPEARS, FALSE
	applymovement LOCALID_PLAYER, SHF_Movement_Up5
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
	fadescreenspeed FADE_TO_BLACK, 4
	removeobject PH_LID_CORE_DEOXYS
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
	warpsilent MAP_MAGMAW, PH_CAMP_X, PH_DAWN_Y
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
	setrespawn HEAL_LOCATION_PALLET_TOWN  @ = Tidemark Town
	warpsilent MAP_PALLET_TOWN_PLAYERS_HOUSE_1F, PH_HOME_X, PH_HOME_Y
	waitstate
	releaseall
	end

@ Background event on the white stone, (41,58) on the south shore. Readable from the raid on.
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

@ ================================================================================ SCENE 13: one year later, at home
SHF_Home_Setup::
	setflag FLAG_TEMP_2
	return

SHF_Home_OnFrame::
	map_script_2 VAR_SH_FINALE, SHF_ST_HOME, SHF_Home_EventScript_Morning
	.2byte 0

SHF_Home_EventScript_Morning::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	applymovement PH_LID_HOME_MOM, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Home_Text_Mom1, MSGBOX_DEFAULT
	closemessage
	playse SE_BANG
	waitse
	playbgm MUS_RG_ENCOUNTER_RIVAL, FALSE
	clearflag FLAG_TEMP_2
	addobject PH_LID_HOME_TYLER
	applymovement PH_LID_HOME_TYLER, SHF_Home_Movement_TylerIn
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_Home_Text_Tyler1, MSGBOX_DEFAULT
	msgbox SHF_Home_Text_Mom2, MSGBOX_DEFAULT
	msgbox SHF_Home_Text_Tyler2, MSGBOX_DEFAULT
	msgbox SHF_Home_Text_Tyler3, MSGBOX_DEFAULT
	closemessage
	applymovement PH_LID_HOME_TYLER, SHF_Home_Movement_TylerOut
	waitmovement 0
	removeobject PH_LID_HOME_TYLER
	playse SE_EXIT
	fadedefaultbgm
	setvar VAR_SH_FINALE, SHF_ST_LEAGUE
	setmainquest MAIN_QUEST_LEAGUE
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	msgbox SHF_Home_Text_Mom3, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHF_Home_Movement_TylerIn:
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_in_place_faster_up
	step_end

SHF_Home_Movement_TylerOut:
	walk_fast_left
	walk_fast_left
	walk_fast_left
	step_end

SHF_Home_Text_Mom1:
	.string "MOM: You're up early! Eat\n"
	.string "something first. There is a very\l"
	.string "loud boy in front of the…$"

SHF_Home_Text_Tyler1:
	.string "TYLER: LOSER! It opens TODAY!$"

SHF_Home_Text_Mom2:
	.string "MOM: …house.$"

SHF_Home_Text_Tyler2:
	.string "TYLER: The new VICTORY ROAD! They\n"
	.string "built stairs into the volcano!\p"
	.string "And at the top there are four\n"
	.string "ELITES, and then KAIRI.$"

SHF_Home_Text_Tyler3:
	.string "TYLER: The ferry goes to MAGMAW\n"
	.string "now. With a snack bar.\p"
	.string "I'm not waiting for you.\n"
	.string "…Five minutes. Then I'm not.$"

SHF_Home_Text_Mom3:
	.string "MOM: I like that boy. Take a\n"
	.string "sandwich for him, too.$"

@ ================================================================================ SCENE 14: the new Victory Road opens. Script of the Rookie at the gate.
@ The gate, the road and the League are built by the map workers. The Rookie stands in front of the new entrance on Magmaw.
SHF_League_EventScript_RookieGate::
	lock
	faceplayer
	goto_if_ge VAR_SH_FINALE, SHF_ST_ROAD, SHF_League_EventScript_RookieAfter
	msgbox SHF_League_Text_Rookie1, MSGBOX_DEFAULT
	msgbox SHF_League_Text_Rookie2, MSGBOX_DEFAULT
	closemessage
	playse SE_UNLOCK
	waitse
	setvar VAR_SH_FINALE, SHF_ST_ROAD
SHF_League_EventScript_RookieAfter::
	msgbox SHF_League_Text_Rookie3, MSGBOX_DEFAULT
	release
	end

SHF_League_Text_Rookie1:
	.string "OFFICER: Stop! Badge check! Eight\n"
	.string "badges, please!\p"
	.string "…I'm kidding. Half of my report\n"
	.string "was about you.$"

SHF_League_Text_Rookie2:
	.string "OFFICER: Yes, OFFICER! Not rookie!\n"
	.string "Since spring!\p"
	.string "They kept the cells, you know. No\n"
	.string "doors anymore. KAIRI wants people\l"
	.string "to see them on the way up.$"

SHF_League_Text_Rookie3:
	.string "OFFICER: VICTORY ROAD is open.\n"
	.string "Go get it, {PLAYER}!$"

@ ================================================================================ SCENE 15: Kairi (champion's hall). Loss = whiteout as usual.
SHF_Champion_EventScript_Kairi::
	lockall
	applymovement LOCALID_PLAYER, SHF_Movement_Up4
	waitmovement 0
	playbgm MUS_ENCOUNTER_CHAMPION, FALSE
	msgbox SHF_Champion_Text_Kairi1, MSGBOX_DEFAULT
	msgbox SHF_Champion_Text_Kairi2, MSGBOX_DEFAULT
	closemessage
	trainerbattle_no_intro TRAINER_CHAMPION_KAIRI, SHF_Champion_Text_KairiDefeat
	setvar VAR_SH_FINALE, SHF_ST_CHAMPION
	setflag FLAG_IS_CHAMPION
	setmainquest MAIN_QUEST_DONE
	playbgm MUS_HALL_OF_FAME_ROOM, FALSE
	msgbox SHF_Champion_Text_Kairi3, MSGBOX_DEFAULT
	msgbox SHF_Champion_Text_Kairi4, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 4
	warp PH_MAP_HALL_OF_FAME, PH_HALL_X, PH_HALL_Y  @ the room's own script plays the record scene and EnterHallOfFame
	waitstate
	releaseall
	end

SHF_Champion_Text_Kairi1:
	.string "KAIRI: One year. Every day I\n"
	.string "looked at that staircase.\p"
	.string "The night on MAGMAW, I stood\n"
	.string "behind you and held the POTIONS.\p"
	.string "Best seat in the house. But I've\n"
	.string "wanted to be on THIS side of you\l"
	.string "ever since.$"

SHF_Champion_Text_Kairi2:
	.string "KAIRI: No mountain. No monster.\n"
	.string "Nobody to save.\p"
	.string "Just the two of us, and the best\n"
	.string "battle MAREA has ever seen.\l"
	.string "Come on!$"

SHF_Champion_Text_KairiDefeat:
	.string "KAIRI: Ha! THERE it is!$"

SHF_Champion_Text_Kairi3:
	.string "KAIRI: HELIX told a whole region\n"
	.string "that a partner is something you\l"
	.string "buy.\p"
	.string "You never paid for one of yours.\n"
	.string "And look at them. Look how they\l"
	.string "look at you.$"

SHF_Champion_Text_Kairi4:
	.string "KAIRI: MAREA! This is your new\n"
	.string "CHAMPION: {PLAYER}!$"

@ ================================================================================ SCENE 16: the old Victory Road. Script of the worker in Lumara (12,12).
SHF_Lumara_EventScript_RoadGuard::
	lockall
	goto_if_ge VAR_SH_FINALE, SHF_ST_OLD_ROAD, SHF_Lumara_EventScript_RoadGuardAfter
	applymovement PH_LID_ROAD_WORKER, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_eq VAR_SH_FINALE, SHF_ST_CHAMPION, SHF_Lumara_EventScript_RoadScene
	msgbox SHF_Lumara_Text_RoadClosed, MSGBOX_DEFAULT
	releaseall
	end

SHF_Lumara_EventScript_RoadGuardAfter::
	msgbox SHF_Lumara_Text_RoadGuardAfter, MSGBOX_DEFAULT
	releaseall
	end

SHF_Lumara_EventScript_RoadScene::
	msgbox SHF_Lumara_Text_Worker1, MSGBOX_DEFAULT
	goto_if_set FLAG_SHF_MET, SHF_Lumara_EventScript_RoadAsk
	closemessage
	clearflag FLAG_TEMP_6
	addobject PH_LID_ROAD_PIKE
	applymovement PH_LID_ROAD_PIKE, SHF_Lumara_Movement_PikeIn
	waitmovement 0
	msgbox SHF_Lumara_Text_RoadPike1, MSGBOX_DEFAULT
	msgbox SHF_Lumara_Text_RoadPike2, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
SHF_Lumara_EventScript_RoadAsk::
	msgbox SHF_Lumara_Text_RoadAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SHF_Lumara_EventScript_RoadYes
	msgbox SHF_Lumara_Text_RoadNo, MSGBOX_DEFAULT
	releaseall
	end

SHF_Lumara_EventScript_RoadYes::
	msgbox SHF_Lumara_Text_Worker2, MSGBOX_DEFAULT
	closemessage
	applymovement PH_LID_ROAD_WORKER, SHF_Lumara_Movement_WorkerAside
	waitmovement 0
	call SHF_EventScript_NextStage
	setobjectxyperm PH_LID_ROAD_WORKER, 11, 13
	setmainquest PH_QUEST_OLD_ROAD
	releaseall
	end

SHF_Lumara_Movement_PikeIn:
	walk_up
	walk_up
	walk_in_place_faster_up
	step_end

SHF_Lumara_Movement_WorkerAside:
	walk_down
	walk_left
	face_right
	step_end

SHF_Lumara_Text_RoadClosed:
	.string "Whoa there! VICTORY ROAD is\n"
	.string "closed. Rocks keep falling.$"

SHF_Lumara_Text_Worker1:
	.string "Whoa there, CHAMP! The new VICTORY\n"
	.string "ROAD is on MAGMAW!\p"
	.string "This old one is a death trap. The\n"
	.string "bridges are gone. The floors are\l"
	.string "gone. My lunch is gone.\p"
	.string "And at night, there are lights.$"

SHF_Lumara_Text_RoadPike1:
	.string "PIKE: That's why I'm here.\p"
	.string "Somebody in LUMARA buys lamp oil\n"
	.string "and lab glass. Always at night.\l"
	.string "Always enough for five people.\p"
	.string "It all goes into this mountain.$"

SHF_Lumara_Text_RoadPike2:
	.string "PIKE: I could send ten officers.\n"
	.string "I'd get ten patients back.\p"
	.string "Or I could ask the CHAMPION.$"

SHF_Lumara_Text_RoadAsk:
	.string "PIKE: No partners this time. Just\n"
	.string "you. Will you do it?$"

SHF_Lumara_Text_RoadNo:
	.string "PIKE: Take your time. They aren't\n"
	.string "going anywhere. That's the\l"
	.string "problem.$"

SHF_Lumara_Text_Worker2:
	.string "All right, all right! In you go.\p"
	.string "If you find a lunch box, it's\n"
	.string "green.$"

SHF_Lumara_Text_RoadGuardAfter:
	.string "Watch the bridges, CHAMP. The old\n"
	.string "ones are only half there.$"

@ ================================================================================ SCENE 17: the four old Elite Four rooms (Old Victory Road 2F)
@ Solo double battles. Loss = whiteout to the last Center; admins you beat stay beaten.
SHF_Old_EventScript_NeedTwo::
	special HasEnoughMonsForDoubleBattle
	goto_if_eq VAR_RESULT, PLAYER_HAS_TWO_USABLE_MONS, SHF_Old_EventScript_HasTwo
	msgbox SHF_Old_Text_NeedTwo, MSGBOX_DEFAULT
	closemessage
	releaseall
	end
SHF_Old_EventScript_HasTwo::
	return

SHF_Old_EventScript_Gene::
	lockall
	applymovement PH_LID_OLD_GENE, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_GENE, SHF_Old_EventScript_GeneAfter
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHF_Old_Text_Gene1, MSGBOX_DEFAULT
	msgbox SHF_Old_Text_Gene2, MSGBOX_DEFAULT
	call SHF_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_3, SHF_Old_Text_GeneDefeat
	setflag FLAG_SHF_OLD_GENE
SHF_Old_EventScript_GeneAfter::
	msgbox SHF_Old_Text_Gene3, MSGBOX_DEFAULT
	releaseall
	end

SHF_Old_EventScript_Locus::
	lockall
	applymovement PH_LID_OLD_LOCUS, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_LOCUS, SHF_Old_EventScript_LocusAfter
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	call_if_set FLAG_SHF_VISITED_GRAVE, SHF_Old_EventScript_LocusSawFlowers
	call_if_unset FLAG_SHF_VISITED_GRAVE, SHF_Old_EventScript_LocusNoFlowers
	msgbox SHF_Old_Text_Locus2, MSGBOX_DEFAULT
	call SHF_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_3, SHF_Old_Text_LocusDefeat
	setflag FLAG_SHF_OLD_LOCUS
SHF_Old_EventScript_LocusAfter::
	msgbox SHF_Old_Text_Locus3, MSGBOX_DEFAULT
	releaseall
	end

SHF_Old_EventScript_LocusSawFlowers::
	msgbox SHF_Old_Text_Locus1a, MSGBOX_DEFAULT
	return

SHF_Old_EventScript_LocusNoFlowers::
	msgbox SHF_Old_Text_Locus1b, MSGBOX_DEFAULT
	return

SHF_Old_EventScript_Vector::
	lockall
	applymovement PH_LID_OLD_VECTOR, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_VECTOR, SHF_Old_EventScript_VectorAfter
	playse SE_PC_LOGIN
	applymovement PH_LID_OLD_VECTOR, SHF_HideoutB1F_Movement_Flicker
	waitmovement 0
	msgbox SHF_Old_Text_Vector1, MSGBOX_DEFAULT
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHF_Old_Text_Vector2, MSGBOX_DEFAULT
	call SHF_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_3, SHF_Old_Text_VectorDefeat
	setflag FLAG_SHF_OLD_VECTOR
SHF_Old_EventScript_VectorAfter::
	msgbox SHF_Old_Text_Vector3, MSGBOX_DEFAULT
	releaseall
	end

SHF_Old_EventScript_Codon::
	lockall
	applymovement PH_LID_OLD_CODON, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_CODON, SHF_Old_EventScript_CodonAfter
	playbgm MUS_ENCOUNTER_SUSPICIOUS, FALSE
	msgbox SHF_Old_Text_Codon1, MSGBOX_DEFAULT
	msgbox SHF_Old_Text_Codon2, MSGBOX_DEFAULT
	call SHF_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_3, SHF_Old_Text_CodonDefeat
	setflag FLAG_SHF_OLD_CODON
SHF_Old_EventScript_CodonAfter::
	msgbox SHF_Old_Text_Codon3, MSGBOX_DEFAULT
	releaseall
	end

@ Coord event on the tile below the champion's door (Old Victory Road 3F, (29,9)): four lamps, one for each admin.
SHF_Old_EventScript_FourLamps::
	lockall
	goto_if_unset FLAG_SHF_OLD_GENE, SHF_Old_EventScript_DoorLocked
	goto_if_unset FLAG_SHF_OLD_LOCUS, SHF_Old_EventScript_DoorLocked
	goto_if_unset FLAG_SHF_OLD_VECTOR, SHF_Old_EventScript_DoorLocked
	goto_if_unset FLAG_SHF_OLD_CODON, SHF_Old_EventScript_DoorLocked
	setvar VAR_TEMP_1, 1
	releaseall
	end

SHF_Old_EventScript_DoorLocked::
	msgbox SHF_Old_Text_Lamps, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

SHF_Old_Text_NeedTwo:
	.string "This will be a double battle. You\n"
	.string "need at least two POKéMON that\l"
	.string "can fight.$"

SHF_Old_Text_Gene1:
	.string "GENE: No. No, no, no! How did you\n"
	.string "find us? We pay CASH!$"

SHF_Old_Text_Gene2:
	.string "GENE: I had a whole island, kid.\p"
	.string "Yesterday I sold my coat for lamp\n"
	.string "oil. You owe me a COAT!$"

SHF_Old_Text_GeneDefeat:
	.string "GENE: I can't even AFFORD to lose!$"

SHF_Old_Text_Gene3:
	.string "GENE: Take my advice for once.\n"
	.string "It's free.\p"
	.string "Don't go up there. What OCTAVIAN\n"
	.string "is building? Nobody ordered that.$"

SHF_Old_Text_Locus1a:
	.string "LOCUS: There were two bunches of\n"
	.string "flowers at the white stone.\p"
	.string "One was mine. …Thank you, child.$"

SHF_Old_Text_Locus1b:
	.string "LOCUS: You never went to the white\n"
	.string "stone, did you?\p"
	.string "There is still time, child.$"

SHF_Old_Text_Locus2:
	.string "LOCUS: You ask why I am here. I\n"
	.string "follow the strand. I always have.\p"
	.string "And I will not hold back.\n"
	.string "You would notice.$"

SHF_Old_Text_LocusDefeat:
	.string "LOCUS: …And here it ends.$"

SHF_Old_Text_Locus3:
	.string "LOCUS: I will sit here and wait\n"
	.string "for the police.\p"
	.string "It is the first thing I decided\n"
	.string "myself in twenty years.$"

SHF_Old_Text_Vector1:
	.string "VECTOR: Start. Start.\n"
	.string "Backup found: one of one.\p"
	.string "CODON restored me. I did not ask.$"

SHF_Old_Text_Vector2:
	.string "VECTOR: One folder is called MINE.\n"
	.string "There is one file in it.\p"
	.string "It is about a POKéMON that did\n"
	.string "not run.\p"
	.string "I will not run, either. Begin.$"

SHF_Old_Text_VectorDefeat:
	.string "VECTOR: Good… game.\n"
	.string "Is that the phrase?$"

SHF_Old_Text_Vector3:
	.string "VECTOR: Message for Dr. APOLLO.\p"
	.string "The ruins on his island need a\n"
	.string "guard who never sleeps.\p"
	.string "I would like to apply.$"

SHF_Old_Text_Codon1:
	.string "CODON: No tower. No money. No name\n"
	.string "on any door.\p"
	.string "And every morning I still open\n"
	.string "the books.$"

SHF_Old_Text_Codon2:
	.string "CODON: I went through it a hundred\n"
	.string "times. HELIX should have won.\p"
	.string "Every line is right except one.\n"
	.string "And that line is you.$"

SHF_Old_Text_CodonDefeat:
	.string "CODON: …Zero.$"

SHF_Old_Text_Codon3:
	.string "CODON: I asked you once which one\n"
	.string "you trust the most.\p"
	.string "Last week I tried to answer that\n"
	.string "myself. The page is still empty.$"

SHF_Old_Text_Lamps:
	.string "Four old lamps hang over the door,\n"
	.string "one for each of the old ELITES.\p"
	.string "It only opens when all four rooms\n"
	.string "have been won.$"

@ ================================================================================ SCENE 18: the old champion's room (new map): Octavian, then Genesect
@ Layout from the entrance (X,Y), going up: Octavian (X,Y-6), glass capsule (X,Y-8).
SHF_OldChampion_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_OldChampion_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SHF_OldChampion_OnFrame
	.byte 0

SHF_OldChampion_OnTransition:
	setflag FLAG_TEMP_2
	setflag FLAG_TEMP_3
	call_if_eq VAR_SH_FINALE, SHF_ST_GENESECT, SHF_OldChampion_EventScript_GenesectIsHere
	end

SHF_OldChampion_EventScript_GenesectIsHere::
	clearflag FLAG_TEMP_2
	return

SHF_OldChampion_OnFrame:
	map_script_2 VAR_SH_FINALE, SHF_ST_OLD_ROAD, SHF_OldChampion_EventScript_Octavian
	map_script_2 VAR_SH_FINALE, SHF_ST_GENESECT, SHF_OldChampion_EventScript_GenesectAgain
	.2byte 0

SHF_OldChampion_EventScript_Octavian::
	lockall
	call SHF_Old_EventScript_NeedTwoAtDoor
	applymovement LOCALID_PLAYER, SHF_Movement_Up4
	waitmovement 0
	goto_if_set FLAG_SHF_MET, SHF_OldChampion_EventScript_OctavianShort
	msgbox SHF_OldChampion_Text_Octavian1, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement PH_LID_OLDC_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_OldChampion_Text_Octavian2, MSGBOX_DEFAULT
	msgbox SHF_OldChampion_Text_Octavian3, MSGBOX_DEFAULT
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHF_OldChampion_Text_Octavian4, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_SHF_MET
	goto SHF_OldChampion_EventScript_OctavianBattle

SHF_OldChampion_EventScript_OctavianShort::
	applymovement PH_LID_OLDC_OCTAVIAN, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHF_OldChampion_Text_OctavianAgain, MSGBOX_DEFAULT
	closemessage
SHF_OldChampion_EventScript_OctavianBattle::
	trainerbattle_no_intro TRAINER_HELIX_BOSS_OCTAVIAN_POSTGAME, SHF_OldChampion_Text_OctavianDefeat
	call SHF_EventScript_NextStage
	fadeoutbgm 0
	msgbox SHF_OldChampion_Text_Octavian5, MSGBOX_DEFAULT
	closemessage
	playmoncry SPECIES_GENESECT, CRY_MODE_WEAK
	waitmoncry
	msgbox SHF_OldChampion_Text_Genesect1, MSGBOX_DEFAULT
	msgbox SHF_OldChampion_Text_Octavian6, MSGBOX_DEFAULT
	closemessage
	playse SE_ICE_BREAK
	fadescreenspeed FADE_TO_WHITE, 0
	removeobject PH_LID_OLDC_CAPSULE
	clearflag FLAG_TEMP_2
	addobject PH_LID_OLDC_GENESECT
	fadescreenspeed FADE_FROM_WHITE, 2
	call SHF_EventScript_Shake
	msgbox SHF_OldChampion_Text_Genesect2, MSGBOX_DEFAULT
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal  @ your own team, one breath before the last fight
	goto SHF_OldChampion_EventScript_GenesectBattle

SHF_Old_EventScript_NeedTwoAtDoor::
	special HasEnoughMonsForDoubleBattle
	goto_if_eq VAR_RESULT, PLAYER_HAS_TWO_USABLE_MONS, SHF_Old_EventScript_HasTwo
	msgbox SHF_Old_Text_NeedTwo, MSGBOX_DEFAULT
	closemessage
	warp MAP_LUMARA_CITY, 13, 13  @ goes to (29,10) on Old Victory Road 3F once that map exists
	waitstate
	releaseall
	end

@ you lost to Genesect and come back: Octavian sits on the floor
SHF_OldChampion_EventScript_GenesectAgain::
	lockall
	removeobject PH_LID_OLDC_CAPSULE
	applymovement LOCALID_PLAYER, SHF_Movement_Up4
	waitmovement 0
	msgbox SHF_OldChampion_Text_GenesectAgain, MSGBOX_DEFAULT
	closemessage

@ Same way as the existing Apex Deoxys battle: no balls, no running, make it faint, then it joins you.
SHF_OldChampion_EventScript_GenesectBattle::
	setvar VAR_0x8000, 80  @ MISSING 3: highest level in your party, at least 80
	setflag FLAG_NO_CATCHING
	setflag FLAG_NO_RUNNING
	playmoncry SPECIES_GENESECT, CRY_MODE_ENCOUNTER
	waitmoncry
	seteventmon SPECIES_GENESECT, 1
	createmon 1, 0, SPECIES_GENESECT, VAR_0x8000, item=ITEM_LIFE_ORB, nature=NATURE_TIMID, abilityNum=0, hpEv=0, atkEv=0, defEv=0, speedEv=252, spAtkEv=252, spDefEv=4, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_TECHNO_BLAST, move2=MOVE_BUG_BUZZ, move3=MOVE_FLASH_CANNON, move4=MOVE_SHIFT_GEAR, shinyMode=TRUE
	@ MISSING 4: give the enemy its synthetic colors (Script_MakePartyMonSynthetic only does your own party)
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_NO_CATCHING
	clearflag FLAG_NO_RUNNING
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, SHF_OldChampion_EventScript_GenesectBattle
	setvar VAR_SH_FINALE, SHF_ST_END
	fadeoutbgm 4
	msgbox SHF_OldChampion_Text_Genesect3, MSGBOX_DEFAULT
	msgbox SHF_OldChampion_Text_Genesect4, MSGBOX_DEFAULT
	closemessage
	removeobject PH_LID_OLDC_GENESECT
	givemon SPECIES_GENESECT, VAR_0x8000, shinyMode=TRUE
	copyvar VAR_0x8002, VAR_RESULT
	call_if_eq VAR_0x8002, MON_GIVEN_TO_PARTY, SHF_OldChampion_EventScript_GenesectColors
	@ MISSING 4: synthetic colors also when it goes to the PC
	call_if_eq VAR_0x8002, MON_CANT_GIVE, SHF_OldChampion_EventScript_GenesectWaits
	playfanfare MUS_RG_CAUGHT
	message SHF_OldChampion_Text_Caught
	waitmessage
	waitfanfare
	waitbuttonpress
	call_if_eq VAR_0x8002, MON_GIVEN_TO_PC, SHF_OldChampion_EventScript_GenesectToPC
	closemessage

@ ---- SCENE 19: the last pair of handcuffs
	clearflag FLAG_TEMP_3
	addobject PH_LID_OLDC_PIKE
	applymovement PH_LID_OLDC_PIKE, SHF_Movement_Up4
	waitmovement 0
	msgbox SHF_OldChampion_Text_Pike1, MSGBOX_DEFAULT
	msgbox SHF_OldChampion_Text_Octavian7, MSGBOX_DEFAULT
	msgbox SHF_OldChampion_Text_Pike2, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 4
	removeobject PH_LID_OLDC_OCTAVIAN
	removeobject PH_LID_OLDC_PIKE
	fadescreenspeed FADE_FROM_BLACK, 4
	playse SE_PIN
	waitse
	msgbox SHF_OldChampion_Text_Tyler, MSGBOX_DEFAULT
	closemessage
	setmainquest MAIN_QUEST_DONE
	fadedefaultbgm
	releaseall
	end

SHF_OldChampion_EventScript_GenesectColors::
	setvar VAR_0x8004, PARTY_SIZE
	callnative Script_MakePartyMonSynthetic
	return

SHF_OldChampion_EventScript_GenesectWaits::
	setflag FLAG_SHF_GENESECT_WAITS
	msgbox SHF_Core_Text_DeoxysWaits, MSGBOX_DEFAULT
	return

SHF_OldChampion_EventScript_GenesectToPC::
	msgbox SHF_OldChampion_Text_ToPC, MSGBOX_DEFAULT
	return

SHF_OldChampion_Text_Octavian1:
	.string "OCTAVIAN: Do you hear it?\p"
	.string "…No. Me neither. A whole year,\n"
	.string "and not one word.$"

SHF_OldChampion_Text_Octavian2:
	.string "OCTAVIAN: They all said: poor\n"
	.string "OCTAVIAN. It was the star.\p"
	.string "So I waited to feel sorry.\n"
	.string "I really did wait.$"

SHF_OldChampion_Text_Octavian3:
	.string "OCTAVIAN: But the star only ever\n"
	.string "said MORE.\p"
	.string "The prices were mine. The tower\n"
	.string "was mine. The cells were mine.$"

SHF_OldChampion_Text_Octavian4:
	.string "OCTAVIAN: And this one is all\n"
	.string "mine. G-649, my GENESECT.\p"
	.string "Old bones, new steel, and the last\n"
	.string "drop in the world.\p"
	.string "No voice told me to. I wanted to.\n"
	.string "That's how I know who I am!$"

SHF_OldChampion_Text_OctavianAgain:
	.string "OCTAVIAN: Again? You always were\n"
	.string "my most stubborn worker.$"

SHF_OldChampion_Text_OctavianDefeat:
	.string "OCTAVIAN: No voice. No star.\n"
	.string "Just me, then.$"

SHF_OldChampion_Text_Octavian5:
	.string "OCTAVIAN: G-649! Wake up!\n"
	.string "Protect me!$"

SHF_OldChampion_Text_Genesect1:
	.string "Behind the glass, two red eyes\n"
	.string "open.\p"
	.string "GENESECT looks at the cannon on\n"
	.string "its back. It looks at OCTAVIAN.\p"
	.string "It doesn't move.$"

SHF_OldChampion_Text_Octavian6:
	.string "OCTAVIAN: That was an ORDER!$"

SHF_OldChampion_Text_Genesect2:
	.string "The glass flies apart!\p"
	.string "GENESECT aims at everybody. It\n"
	.string "doesn't want an order.\l"
	.string "It wants OUT!$"

SHF_OldChampion_Text_GenesectAgain:
	.string "OCTAVIAN sits on the floor.\p"
	.string "OCTAVIAN: It won't listen to me.\n"
	.string "It won't listen to anybody.$"

SHF_OldChampion_Text_Genesect3:
	.string "The cannon goes dark. GENESECT\n"
	.string "waits for the next order.$"

SHF_OldChampion_Text_Genesect4:
	.string "You don't give it one. You step\n"
	.string "aside. The door is open.\p"
	.string "GENESECT looks at the door for a\n"
	.string "long time. Then it walks over and\l"
	.string "stands next to you.$"

SHF_OldChampion_Text_Caught:
	.string "GENESECT chose to go with\n"
	.string "{PLAYER}!$"

SHF_OldChampion_Text_ToPC:
	.string "Your party is full, so it was sent\n"
	.string "to your PC.$"

SHF_OldChampion_Text_Pike1:
	.string "PIKE: OCTAVIAN VIREO. I've carried\n"
	.string "these handcuffs for a year.\p"
	.string "One, two, three, four… and five.\n"
	.string "What do you know. They fit.$"

SHF_OldChampion_Text_Octavian7:
	.string "OCTAVIAN: Tell me one thing,\n"
	.string "number six.\p"
	.string "Was I ever the boss?$"

SHF_OldChampion_Text_Pike2:
	.string "PIKE: Funny. That's the first\n"
	.string "thing the judge will ask.\p"
	.string "And the name is {PLAYER}.\n"
	.string "Remember it.$"

SHF_OldChampion_Text_Tyler:
	.string "TYLER: Loser? PIKE told me. All\n"
	.string "five of them? ALONE?\p"
	.string "…Not bad. Come to my gym. I want\n"
	.string "a rematch.\p"
	.string "And bring one of those\n"
	.string "sandwiches.$"

@ ================================================================================ Almond's lab: hands over a legendary that found no room
@ call this at the start of Almond's script. VAR_RESULT = TRUE if something was handed over.
SHF_Lab_EventScript_WaitingPokemon::
	call_if_set FLAG_SHF_DEOXYS_WAITS, SHF_Lab_EventScript_GiveDeoxys
	call_if_set FLAG_SHF_GENESECT_WAITS, SHF_Lab_EventScript_GiveGenesect
	return

SHF_Lab_EventScript_GiveDeoxys::
	msgbox SHF_Lab_Text_Waiting, MSGBOX_DEFAULT
	callnative Script_SetApexDeoxysLevels
	givemon SPECIES_DEOXYS, VAR_0x8001, shinyMode=TRUE
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, SHF_Lab_EventScript_StillFull
	clearflag FLAG_SHF_DEOXYS_WAITS
	playfanfare MUS_RG_CAUGHT
	waitfanfare
	return

SHF_Lab_EventScript_GiveGenesect::
	msgbox SHF_Lab_Text_Waiting, MSGBOX_DEFAULT
	givemon SPECIES_GENESECT, 80, shinyMode=TRUE
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, SHF_Lab_EventScript_StillFull
	call_if_eq VAR_RESULT, MON_GIVEN_TO_PARTY, SHF_OldChampion_EventScript_GenesectColors
	clearflag FLAG_SHF_GENESECT_WAITS
	playfanfare MUS_RG_CAUGHT
	waitfanfare
	return

SHF_Lab_EventScript_StillFull::
	msgbox SHF_Lab_Text_StillFull, MSGBOX_DEFAULT
	return

SHF_Lab_Text_Waiting:
	.string "ALMOND: Somebody has been waiting\n"
	.string "for you. Here!$"

SHF_Lab_Text_StillFull:
	.string "ALMOND: You still have no room!\n"
	.string "Free a place in your PC first.$"
