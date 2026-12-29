@ Shining Helix: the first meetings with the three admins (Gene, Locus, Vector), before and after the battle.
@
@ How to use: the admin's own script in the cave map is one line, for example
@	HollowedCanyon_DigSite_EventScript_Gene::
@		goto HelixScene_EventScript_Gene
@ The scenes start when the player talks to the admin. They use VAR_LAST_TALKED, so no local id is needed, and every
@ step is relative to where the admin stands.
@
@ Free floor each scene needs (admin = 0,0; down is +y). Nothing else is tied to the map:
@	Gene:   exit path. Player on the left: 1 tile right, then 7 down. Any other side: 1 left, then 7 down.
@	Locus:  1 left (player on the left: 1 right; player above: none), 3 down, a last line, then 4 more down.
@	Vector: no path. Vector vanishes on the spot.

@ ------------------------------------------------------------------ GENE (dig site)
HelixScene_EventScript_Gene::
	lock
	applymovement VAR_LAST_TALKED, Common_Movement_FaceAwayPlayer
	waitmovement 0
	fadeoutbgm 1
	call HelixScene_EventScript_LookAhead
	msgbox HelixScene_Text_Gene1, MSGBOX_DEFAULT
	closemessage
	delay 20
	playse SE_PIN
	applymovement VAR_LAST_TALKED, HelixScene_Movement_NoticePlayer
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, 0
	msgbox HelixScene_Text_Gene2, MSGBOX_DEFAULT
	closemessage
	call HelixScene_EventScript_Rumble
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox HelixScene_Text_Gene3, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, HelixScene_Movement_HopAtPlayer
	waitmovement 0
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_1, HelixScene_Text_GeneDefeat
	fadeoutbgm 0
	applymovement VAR_LAST_TALKED, HelixScene_Movement_TurnAwayAndThink
	waitmovement 0
	msgbox HelixScene_Text_Gene4, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FacePlayer
	waitmovement 0
	msgbox HelixScene_Text_Gene5, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RG_RIVAL_EXIT, 0
	call_if_eq VAR_FACING, DIR_NORTH, HelixScene_EventScript_GeneRunsLeft
	call_if_eq VAR_FACING, DIR_WEST, HelixScene_EventScript_GeneRunsLeft
	call_if_eq VAR_FACING, DIR_EAST, HelixScene_EventScript_GeneRunsRight
	call_if_eq VAR_FACING, DIR_SOUTH, HelixScene_EventScript_GeneRunsLeft
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_DIG_SITE_GENE
	playse SE_EXIT
	fadedefaultbgm
	release
	end

HelixScene_EventScript_GeneRunsLeft:
	applymovement LOCALID_PLAYER, HelixScene_Movement_PlayerWatchesExit
	applymovement VAR_LAST_TALKED, HelixScene_Movement_RunLeftAndDown
	waitmovement 0
	return

HelixScene_EventScript_GeneRunsRight:
	applymovement LOCALID_PLAYER, HelixScene_Movement_PlayerWatchesExit
	applymovement VAR_LAST_TALKED, HelixScene_Movement_RunRightAndDown
	waitmovement 0
	return

@ ------------------------------------------------------------------ LOCUS (ice cavern)
HelixScene_EventScript_Locus::
	lock
	applymovement VAR_LAST_TALKED, Common_Movement_FaceAwayPlayer
	waitmovement 0
	fadeoutbgm 1
	delay 40
	msgbox HelixScene_Text_Locus1, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement VAR_LAST_TALKED, Common_Movement_FacePlayer
	waitmovement 0
	delay 20
	playbgm MUS_RG_ENCOUNTER_ROCKET, 0
	msgbox HelixScene_Text_Locus2, MSGBOX_DEFAULT
	closemessage
	delay 20
	msgbox HelixScene_Text_Locus3, MSGBOX_DEFAULT
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_1, HelixScene_Text_LocusDefeat
	fadeoutbgm 0
	delay 30
	msgbox HelixScene_Text_Locus4, MSGBOX_DEFAULT
	closemessage
	call_if_eq VAR_FACING, DIR_NORTH, HelixScene_EventScript_LocusWalksLeft
	call_if_eq VAR_FACING, DIR_WEST, HelixScene_EventScript_LocusWalksLeft
	call_if_eq VAR_FACING, DIR_EAST, HelixScene_EventScript_LocusWalksRight
	call_if_eq VAR_FACING, DIR_SOUTH, HelixScene_EventScript_LocusWalksDown
	delay 30
	applymovement VAR_LAST_TALKED, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 20
	msgbox HelixScene_Text_Locus5, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, HelixScene_Movement_WalkFourDown
	waitmovement 0
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_FROSTBITE_LOCUS
	playse SE_EXIT
	delay 20
	fadeinbgm 1
	release
	end

HelixScene_EventScript_LocusWalksLeft:
	applymovement LOCALID_PLAYER, HelixScene_Movement_PlayerWatchesExit
	applymovement VAR_LAST_TALKED, HelixScene_Movement_WalkLeftAndDown
	waitmovement 0
	return

HelixScene_EventScript_LocusWalksRight:
	applymovement LOCALID_PLAYER, HelixScene_Movement_PlayerWatchesExit
	applymovement VAR_LAST_TALKED, HelixScene_Movement_WalkRightAndDown
	waitmovement 0
	return

HelixScene_EventScript_LocusWalksDown:
	applymovement VAR_LAST_TALKED, HelixScene_Movement_WalkThreeDown
	waitmovement 0
	return

@ ------------------------------------------------------------------ VECTOR (ruins shrine). Vector is an AI: it scans you, and it
@ leaves like a screen being switched off.
HelixScene_EventScript_Vector::
	lock
	fadeoutbgm 1
	playse SE_PC_LOGIN
	call HelixScene_EventScript_LookAhead
	msgbox HelixScene_Text_Vector1, MSGBOX_DEFAULT
	closemessage
	playse SE_PIN
	applymovement VAR_LAST_TALKED, HelixScene_Movement_NoticePlayer
	waitmovement 0
	playse SE_M_LOCK_ON
	fadescreenspeed FADE_TO_WHITE, 2
	fadescreenspeed FADE_FROM_WHITE, 2
	waitse
	applymovement LOCALID_PLAYER, Common_Movement_ExclamationMark
	waitmovement 0
	msgbox HelixScene_Text_Vector2, MSGBOX_DEFAULT
	closemessage
	playbgm MUS_RG_ENCOUNTER_ROCKET, 0
	playse SE_M_TELEPORT
	applymovement VAR_LAST_TALKED, HelixScene_Movement_Flicker
	waitmovement 0
	msgbox HelixScene_Text_Vector3, MSGBOX_DEFAULT
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_1, HelixScene_Text_VectorDefeat
	fadeoutbgm 0
	playse SE_RG_HELP_ERROR
	applymovement VAR_LAST_TALKED, HelixScene_Movement_Malfunction
	waitmovement 0
	msgbox HelixScene_Text_Vector4, MSGBOX_DEFAULT
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FacePlayer
	waitmovement 0
	msgbox HelixScene_Text_Vector5, MSGBOX_DEFAULT
	closemessage
	playse SE_M_TELEPORT
	applymovement VAR_LAST_TALKED, HelixScene_Movement_FlickerOut
	waitmovement 0
	playse SE_PC_OFF
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_AEGIS_VECTOR
	delay 40
	applymovement LOCALID_PLAYER, Common_Movement_QuestionMark
	waitmovement 0
	msgbox HelixScene_Text_VectorCard, MSGBOX_DEFAULT
	giveitem ITEM_CARD_KEY @ opens the lab floor of the Helix tower in Lumara
	closemessage
	fadeinbgm 1
	release
	end

@ ------------------------------------------------------------------ shared pieces
@ The camera glides 2 tiles up past the admin and comes back.
HelixScene_EventScript_LookAhead:
	special SpawnCameraObject
	applymovement LOCALID_CAMERA, HelixScene_Movement_CameraUp
	waitmovement LOCALID_CAMERA
	delay 40
	applymovement LOCALID_CAMERA, HelixScene_Movement_CameraDown
	waitmovement LOCALID_CAMERA
	special RemoveCameraObject
	return

HelixScene_EventScript_Rumble:
	setvar VAR_0x8004, 1 @ vertical pan
	setvar VAR_0x8005, 1 @ horizontal pan
	setvar VAR_0x8006, 8 @ num shakes
	setvar VAR_0x8007, 5 @ shake delay
	special ShakeCamera
	waitstate
	return

HelixScene_Movement_CameraUp:
	walk_slow_up
	walk_slow_up
	step_end

HelixScene_Movement_CameraDown:
	walk_slow_down
	walk_slow_down
	step_end

HelixScene_Movement_NoticePlayer:
	emote_exclamation_mark
	delay_16
	face_player
	step_end

HelixScene_Movement_HopAtPlayer:
	face_player
	lock_facing_direction
	jump_in_place_down
	unlock_facing_direction
	delay_8
	step_end

HelixScene_Movement_TurnAwayAndThink:
	emote_x
	face_away_player
	delay_16
	delay_16
	step_end

HelixScene_Movement_PlayerWatchesExit:
	delay_16
	delay_8
	walk_in_place_faster_down
	step_end

HelixScene_Movement_RunLeftAndDown:
	walk_fast_left
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

HelixScene_Movement_RunRightAndDown:
	walk_fast_right
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	step_end

HelixScene_Movement_WalkLeftAndDown:
	walk_left
HelixScene_Movement_WalkThreeDown:
	walk_down
	walk_down
	walk_down
	step_end

HelixScene_Movement_WalkRightAndDown:
	walk_right
	walk_down
	walk_down
	walk_down
	step_end

HelixScene_Movement_WalkFourDown:
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

HelixScene_Movement_Flicker:
	set_invisible
	delay_4
	set_visible
	delay_8
	set_invisible
	delay_4
	set_visible
	delay_16
	step_end

HelixScene_Movement_Malfunction:
	walk_in_place_faster_left
	delay_8
	walk_in_place_faster_up
	delay_8
	walk_in_place_faster_right
	delay_8
	walk_in_place_faster_down
	emote_x
	step_end

HelixScene_Movement_FlickerOut:
	set_invisible
	delay_4
	set_visible
	delay_16
	set_invisible
	delay_8
	set_visible
	delay_8
	set_invisible
	delay_16
	set_visible
	delay_4
	set_invisible
	delay_16
	step_end

HelixScene_Text_Gene1:
	.string "GENE: Keep digging! I want every\n"
	.string "last fossil out of this rock!$"

HelixScene_Text_Gene2:
	.string "GENE: …You're not one of mine.\p"
	.string "So you're the kid who keeps\n"
	.string "poking around our business.$"

HelixScene_Text_Gene3:
	.string "GENE: Hear that? Every fossil in\n"
	.string "this canyon holds old DNA.\p"
	.string "Our shinies need it. I can't let\n"
	.string "you mess that up!$"

HelixScene_Text_GeneDefeat:
	.string "GENE: Tch… Not bad at all.$"

HelixScene_Text_Gene4:
	.string "GENE: Fine. We already took what\n"
	.string "we came for.$"

HelixScene_Text_Gene5:
	.string "GENE: HELIX has bases on every\n"
	.string "island, kid.\p"
	.string "You can't stop all of them!$"

HelixScene_Text_Locus1:
	.string "LOCUS: I heard you coming.$"

HelixScene_Text_Locus2:
	.string "LOCUS: So GENE couldn't stop you.$"

HelixScene_Text_Locus3:
	.string "LOCUS: Every gene has its place,\n"
	.string "child. Yours is not here.\p"
	.string "Let me show you where it is.$"

HelixScene_Text_LocusDefeat:
	.string "LOCUS: …An error in the sequence.$"

HelixScene_Text_Locus4:
	.string "LOCUS: No matter. The samples are\n"
	.string "already on their way to DUNE SCAR.$"

HelixScene_Text_Locus5:
	.string "LOCUS: VECTOR will not be as\n"
	.string "patient as I was.$"

HelixScene_Text_Vector1:
	.string "VECTOR: Shrine scan at 98 percent.$"

HelixScene_Text_Vector2:
	.string "VECTOR: …Unknown subject detected.\p"
	.string "Match found. GENE and LOCUS both\n"
	.string "logged your interference.$"

HelixScene_Text_Vector3:
	.string "VECTOR: Probability that you\n"
	.string "leave here: low.\p"
	.string "Starting removal.$"

HelixScene_Text_VectorDefeat:
	.string "VECTOR: Error. Error.\n"
	.string "Recalculating…$"

HelixScene_Text_Vector4:
	.string "VECTOR: Result… not… expected.$"

HelixScene_Text_Vector5:
	.string "VECTOR: It changes nothing. The\n"
	.string "shrine data is already uploaded\l"
	.string "to the tower in LUMARA.\p"
	.string "CODON will finish what I started.$"

HelixScene_Text_VectorCard::
	.string "Something black is lying where\n"
	.string "VECTOR stood.\p"
	.string "It's a card with the HELIX logo.\n"
	.string "“LUMARA TOWER. LIFT ACCESS.”$"
