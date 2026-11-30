@ Shining Helix opening cutscene (the player is hidden; the camera sits on an invisible player).
@ Part 1, long ago: Lugia, the guardian of the sea, clashes with Deoxys and seals it inside a crystal.
@ Part 2, ages later: Helix's founders find the crystal. Then you start in your room and pick your look.
@ Helix characters use placeholder sprites.
HelixOpening_Crater_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixOpening_Crater_OnTransition
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Crater_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Crater_OnFrame
	.byte 0

HelixOpening_Crater_OnTransition:
	setflag FLAG_TEMP_1
	setflag FLAG_TEMP_2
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
	@ ---- Part 1: the clash
	msgbox HelixOpening_Text_LongAgo, MSGBOX_DEFAULT
	closemessage
	playmoncry SPECIES_DEOXYS, CRY_MODE_ENCOUNTER
	applymovement LOCALID_OPENING_DEOXYS, HelixOpening_Movement_DeoxysTaunt
	waitmovement 0
	waitmoncry
	msgbox HelixOpening_Text_Guardian, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_OPENING_LUGIA, HelixOpening_Movement_LugiaArrive
	waitmovement 0
	playmoncry SPECIES_LUGIA, CRY_MODE_ENCOUNTER
	waitmoncry
	call HelixOpening_EventScript_Clash
	call HelixOpening_EventScript_Clash
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	call HelixOpening_EventScript_Clash
	msgbox HelixOpening_Text_Sealed, MSGBOX_DEFAULT
	closemessage
	playse SE_RG_DEOXYS_MOVE
	fadescreenspeed FADE_TO_WHITE, 4
	removeobject LOCALID_OPENING_DEOXYS
	clearflag FLAG_TEMP_2
	addobject LOCALID_OPENING_METEORITE
	fadescreenspeed FADE_FROM_WHITE, 4
	waitse
	delay 30
	playmoncry SPECIES_LUGIA, CRY_MODE_NORMAL
	applymovement LOCALID_OPENING_LUGIA, HelixOpening_Movement_LugiaLeave
	waitmovement 0
	removeobject LOCALID_OPENING_LUGIA
	waitmoncry
	msgbox HelixOpening_Text_Prayer, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 6
	msgbox HelixOpening_Text_AgesLater, MSGBOX_DEFAULT
	closemessage
	@ ---- Part 2: Helix finds the crystal
	clearflag FLAG_TEMP_1
	addobject LOCALID_OPENING_OCTAVIAN
	addobject LOCALID_OPENING_CODON
	addobject LOCALID_OPENING_GENE
	addobject LOCALID_OPENING_LOCUS
	fadescreenspeed FADE_FROM_BLACK, 6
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
	msgbox HelixOpening_Text_Title, MSGBOX_DEFAULT
	closemessage
	setvar VAR_OPENING_STATE, 2
	warpsilent MAP_PALLET_TOWN_PLAYERS_HOUSE_2F, 6, 6
	waitstate
	releaseall
	end

@ One hit of the clash: both lunge, a white flash and the ground shakes.
HelixOpening_EventScript_Clash::
	applymovement LOCALID_OPENING_LUGIA, HelixOpening_Movement_LugiaLunge
	applymovement LOCALID_OPENING_DEOXYS, HelixOpening_Movement_DeoxysLunge
	waitmovement LOCALID_OPENING_LUGIA
	waitmovement LOCALID_OPENING_DEOXYS
	playse SE_M_EXPLOSION
	fadescreenspeed FADE_TO_WHITE, 1
	fadescreenspeed FADE_FROM_WHITE, 1
	setvar VAR_0x8004, 2  @ vertical pan
	setvar VAR_0x8005, 2  @ horizontal pan
	setvar VAR_0x8006, 6  @ num shakes
	setvar VAR_0x8007, 3  @ shake delay
	special ShakeCamera
	waitstate
	waitse
	delay 10
	return

HelixOpening_Movement_DeoxysTaunt:
	walk_in_place_faster_down
	jump_in_place_down
	walk_in_place_faster_down
	step_end

HelixOpening_Movement_LugiaArrive:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

HelixOpening_Movement_LugiaLunge:
	walk_in_place_faster_up
	jump_in_place_up
	step_end

HelixOpening_Movement_DeoxysLunge:
	walk_in_place_faster_down
	jump_in_place_down
	step_end

HelixOpening_Movement_LugiaLeave:
	walk_in_place_up
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	step_end

HelixOpening_Movement_Octavian:
	walk_up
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
	walk_up
	face_up
	step_end

HelixOpening_Text_LongAgo:
	.string "Long, long ago…\p"
	.string "Something fell from the stars into\n"
	.string "the Azura Sea.$"

HelixOpening_Text_Guardian:
	.string "From the deep, the guardian of the\n"
	.string "sea rose to meet it.$"

HelixOpening_Text_Sealed:
	.string "With the last of its strength, the\n"
	.string "guardian sealed the invader away…$"

HelixOpening_Text_Prayer:
	.string "The storms calmed.\p"
	.string "And the people of Marea prayed to\n"
	.string "the guardian of the sea.$"

HelixOpening_Text_AgesLater:
	.string "Ages later…$"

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

HelixOpening_Text_Title:
	.string "POKéMON SHINING HELIX$"
