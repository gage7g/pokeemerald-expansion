@ Shining Helix opening cutscene, clip 1: years before the story, Helix's founders find the meteorite
@ with Deoxys's core. The player is hidden (the camera sits on an invisible player). Placeholder sprites.
HelixOpening_Crater_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixOpening_Crater_OnTransition
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Crater_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Crater_OnFrame
	.byte 0

HelixOpening_Crater_OnTransition:
	setvar VAR_DEOXYS_INTERACTION_NUM, 0
	special SetDeoxysRockPalette
	end

HelixOpening_Crater_OnWarp:
	map_script_2 VAR_TEMP_0, 0, HelixOpening_Crater_EventScript_HidePlayer
	.2byte 0

HelixOpening_Crater_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_OPENING_CRATER
	end

HelixOpening_Crater_OnFrame:
	map_script_2 VAR_OPENING_STATE, 0, HelixOpening_Crater_EventScript_Scene
	.2byte 0

HelixOpening_Crater_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	delay 30
	msgbox HelixOpening_Text_YearsAgo, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_OPENING_OCTAVIAN, HelixOpening_Movement_Octavian
	applymovement LOCALID_OPENING_CODON, HelixOpening_Movement_Codon
	applymovement LOCALID_OPENING_GENE, HelixOpening_Movement_Gene
	applymovement LOCALID_OPENING_LOCUS, HelixOpening_Movement_Locus
	waitmovement LOCALID_OPENING_OCTAVIAN
	waitmovement LOCALID_OPENING_CODON
	waitmovement LOCALID_OPENING_GENE
	waitmovement LOCALID_OPENING_LOCUS
	delay 20
	msgbox HelixOpening_Text_Locus1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_Gene1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_Codon1, MSGBOX_DEFAULT
	closemessage
	playse SE_RG_DEOXYS_MOVE
	fadescreenspeed FADE_TO_WHITE, 4
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	fadescreenspeed FADE_FROM_WHITE, 4
	waitmoncry
	waitse
	msgbox HelixOpening_Text_Gene2, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_Octavian1, MSGBOX_DEFAULT
	closemessage
	delay 30
	fadescreenspeed FADE_TO_BLACK, 6
	msgbox HelixOpening_Text_Later, MSGBOX_DEFAULT
	closemessage
	setvar VAR_OPENING_STATE, 1
	warpsilent MAP_HELIX_OPENING_LAB, 7, 8
	waitstate
	releaseall
	end

HelixOpening_Movement_Octavian:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

HelixOpening_Movement_Codon:
	delay_16
	walk_up
	walk_up
	walk_up
	walk_left
	walk_up
	face_up
	step_end

HelixOpening_Movement_Gene:
	delay_16
	delay_16
	walk_up
	walk_up
	walk_up
	walk_right
	walk_up
	walk_up
	face_up
	step_end

HelixOpening_Movement_Locus:
	delay_16
	delay_16
	delay_16
	walk_up
	walk_up
	walk_up
	walk_up
	face_up
	step_end

HelixOpening_Text_YearsAgo:
	.string "Years ago…\p"
	.string "On a lonely island far out in the\n"
	.string "Azura Sea…$"

HelixOpening_Text_Locus1:
	.string "LOCUS: The readings are off the\n"
	.string "charts, sir. This is the impact site.$"

HelixOpening_Text_Gene1:
	.string "GENE: It's a crystal…\n"
	.string "And something inside it is moving!$"

HelixOpening_Text_Codon1:
	.string "CODON: A dormant core. Whatever this\n"
	.string "is, it fell from space.$"

HelixOpening_Text_Gene2:
	.string "GENE: Did you feel that?\n"
	.string "It's… alive.$"

HelixOpening_Text_Octavian1:
	.string "OCTAVIAN: Then it belongs to us.\p"
	.string "Take it to the lab.\n"
	.string "Quietly.$"

HelixOpening_Text_Later:
	.string "Some time later…$"
