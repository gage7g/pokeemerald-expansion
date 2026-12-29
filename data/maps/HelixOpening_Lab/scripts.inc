@ Shining Helix opening cutscene, clip 2: Helix's scientists find that micro-doses of Deoxys's DNA plus
@ radiation rewrite a Pokemon's colors: the first synthetic shiny. Then you start the game in your room.
@ The red-haired scientist (left) is a young Apollo, the future gym 4 leader. He stays unnamed here (a secret for later).
@ Where people stand (map.json): chamber 5,4 / scientists 4,5 and 6,5 / Nidorino 5,6 / Gene 5,8. The camera starts at 7,6.
@ Codon is moved to the door mat (7,9) by OnTransition and stays hidden until the end of the experiment.
HelixOpening_Lab_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixOpening_Lab_OnTransition
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Lab_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Lab_OnFrame
	.byte 0

HelixOpening_Lab_OnTransition:
	setflag FLAG_TEMP_1
	setobjectxyperm LOCALID_OPENING_LAB_CODON, 7, 9
	setobjectmovementtype LOCALID_OPENING_LAB_CODON, MOVEMENT_TYPE_FACE_UP
	end

HelixOpening_Lab_OnWarp:
	map_script_2 VAR_TEMP_0, 0, HelixOpening_Lab_EventScript_HidePlayer
	.2byte 0

HelixOpening_Lab_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_OPENING_LAB
	hideobjectat LOCALID_OPENING_LAB_CODON, MAP_HELIX_OPENING_LAB
	end

HelixOpening_Lab_OnFrame:
	map_script_2 VAR_OPENING_STATE, 1, HelixOpening_Lab_EventScript_Scene
	.2byte 0

HelixOpening_Lab_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	call HelixOpening_Lab_EventScript_Prepare
	call HelixOpening_Lab_EventScript_FirstPulse
	call HelixOpening_Lab_EventScript_Alarm
	call HelixOpening_Lab_EventScript_Transform
	call HelixOpening_Lab_EventScript_CodonEnters
	call HelixOpening_Lab_EventScript_LastShot
	setvar VAR_OPENING_STATE, 2
	warpsilent MAP_PALLET_TOWN_PLAYERS_HOUSE_2F, 6, 6
	waitstate
	releaseall
	end

@ 1. The camera glides over to the chamber. Gene walks up and gives the order.
HelixOpening_Lab_EventScript_Prepare:
	special SpawnCameraObject
	delay 40
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraToChamber
	waitmovement LOCALID_CAMERA
	delay 20
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_CheckConsole
	playse SE_PC_LOGIN
	waitmovement LOCALID_OPENING_SCIENTIST_1
	applymovement LOCALID_OPENING_LAB_GENE, HelixOpening_Movement_WalkUpOne
	waitmovement LOCALID_OPENING_LAB_GENE
	applymovement LOCALID_OPENING_SCIENTIST_1, Common_Movement_WalkInPlaceFasterDown
	waitmovement LOCALID_OPENING_SCIENTIST_1
	msgbox HelixOpening_Text_Scientist1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_LabGene1, MSGBOX_DEFAULT
	closemessage
	return

@ 2. The machine charges and the first flash does nothing.
HelixOpening_Lab_EventScript_FirstPulse:
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_CheckConsole
	waitmovement LOCALID_OPENING_SCIENTIST_1
	playse SE_SWITCH
	delay 20
	fadeoutbgm 1
	playse SE_M_CHARGE
	delay 50
	playse SE_THUNDER
	fadescreenspeed FADE_TO_WHITE, 1
	fadescreenspeed FADE_FROM_WHITE, 2
	applymovement LOCALID_OPENING_NIDORINO, HelixOpening_Movement_NidorinoStartled
	playmoncry SPECIES_NIDORINO, CRY_MODE_NORMAL
	waitmovement LOCALID_OPENING_NIDORINO
	waitmoncry
	delay 40
	applymovement LOCALID_OPENING_SCIENTIST_2, Common_Movement_QuestionMark
	playse SE_PIN
	waitmovement LOCALID_OPENING_SCIENTIST_2
	delay 20
	msgbox HelixOpening_Text_LabGene2, MSGBOX_DEFAULT
	closemessage
	delay 30
	return

@ 3. Deoxys answers from inside the chamber. The alarm goes off, but Gene won't stop.
HelixOpening_Lab_EventScript_Alarm:
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	setvar VAR_0x8004, 0 @ vertical pan
	setvar VAR_0x8005, 1 @ horizontal pan
	setvar VAR_0x8006, 12 @ num shakes
	setvar VAR_0x8007, 4 @ shake delay
	special ShakeCamera
	waitstate
	waitmoncry
	playbgm MUS_RG_ENCOUNTER_DEOXYS, 0
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_ScientistAlarmed
	applymovement LOCALID_OPENING_SCIENTIST_2, HelixOpening_Movement_ScientistBacksOff
	applymovement LOCALID_OPENING_NIDORINO, HelixOpening_Movement_NidorinoLooksAround
	setvar VAR_0x8004, 3 @ alarm pulses
	callnative Script_AlarmPulses, waitstate=1
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_SCIENTIST_2
	waitmovement LOCALID_OPENING_NIDORINO
	msgbox HelixOpening_Text_Scientist2, MSGBOX_DEFAULT
	applymovement LOCALID_OPENING_LAB_GENE, HelixOpening_Movement_GeneInsists
	waitmovement LOCALID_OPENING_LAB_GENE
	msgbox HelixOpening_Text_LabGene3, MSGBOX_DEFAULT
	closemessage
	setvar VAR_0x8004, 2 @ alarm pulses
	callnative Script_AlarmPulses, waitstate=1
	return

@ 4. The big flash. Nidorino comes out of it in synthetic colors.
HelixOpening_Lab_EventScript_Transform:
	setvar VAR_0x8004, 2 @ vertical pan
	setvar VAR_0x8005, 2 @ horizontal pan
	setvar VAR_0x8006, 16 @ num shakes
	setvar VAR_0x8007, 3 @ shake delay
	special ShakeCamera
	waitstate
	playse SE_THUNDER2
	fadescreenspeed FADE_TO_WHITE, 0
	fadeoutbgm 0
	removeobject LOCALID_OPENING_NIDORINO
	clearflag FLAG_TEMP_1
	addobject LOCALID_OPENING_NIDORINO_SHINY
	setvar VAR_0x8004, LOCALID_OPENING_NIDORINO_SHINY
	setvar VAR_0x8005, SPECIES_NIDORINO
	callnative Script_MakeObjectSynthetic
	waitse
	delay 40
	fadescreenspeed FADE_FROM_WHITE, 4
	delay 30
	playse SE_SHINY
	waitse
	applymovement LOCALID_OPENING_NIDORINO_SHINY, HelixOpening_Movement_NidorinoLooksAtItself
	playmoncry SPECIES_NIDORINO, CRY_MODE_NORMAL
	waitmovement LOCALID_OPENING_NIDORINO_SHINY
	waitmoncry
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_ScientistAmazed
	applymovement LOCALID_OPENING_SCIENTIST_2, HelixOpening_Movement_ScientistReturns
	playse SE_PIN
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_SCIENTIST_2
	msgbox HelixOpening_Text_Scientist3, MSGBOX_DEFAULT
	playbgm MUS_RG_ROCKET_HIDEOUT, 0
	msgbox HelixOpening_Text_LabGene4, MSGBOX_DEFAULT
	closemessage
	delay 20
	return

@ 5. Codon heard the alarm and comes in to see the result.
HelixOpening_Lab_EventScript_CodonEnters:
	playse SE_SLIDING_DOOR
	showobjectat LOCALID_OPENING_LAB_CODON, MAP_HELIX_OPENING_LAB
	applymovement LOCALID_OPENING_LAB_CODON, HelixOpening_Movement_CodonWalk
	applymovement LOCALID_OPENING_LAB_GENE, HelixOpening_Movement_GeneSeesCodon
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_ScientistSeesCodon
	applymovement LOCALID_OPENING_SCIENTIST_2, HelixOpening_Movement_ScientistSeesCodon
	waitmovement LOCALID_OPENING_LAB_CODON
	waitmovement LOCALID_OPENING_LAB_GENE
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_SCIENTIST_2
	msgbox HelixOpening_Text_LabCodon1, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_OPENING_LAB_CODON, HelixOpening_Movement_CodonLooksAtNidorino
	waitmovement LOCALID_OPENING_LAB_CODON
	msgbox HelixOpening_Text_LabCodon2, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_LabGene5, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_OPENING_LAB_CODON, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_OPENING_LAB_GENE, Common_Movement_WalkInPlaceFasterUp
	waitmovement LOCALID_OPENING_LAB_CODON
	waitmovement LOCALID_OPENING_LAB_GENE
	delay 20
	msgbox HelixOpening_Text_LabCodon3, MSGBOX_DEFAULT
	closemessage
	return

@ 6. Last look at the chamber: Deoxys is awake. Fade out, then the title line.
HelixOpening_Lab_EventScript_LastShot:
	fadeoutbgm 1
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraUpOne
	waitmovement LOCALID_CAMERA
	delay 30
	playse SE_RG_DEOXYS_MOVE
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	fadescreenspeed FADE_TO_WHITE, 3
	fadescreenspeed FADE_FROM_WHITE, 3
	waitmoncry
	delay 30
	fadescreenspeed FADE_TO_BLACK, 6
	playse SE_INTRO_BLAST
	msgbox HelixOpening_Text_Title, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraBack
	waitmovement LOCALID_CAMERA
	special RemoveCameraObject
	return

HelixOpening_Movement_CameraToChamber:
	walk_slow_left
	walk_slow_left
	step_end

HelixOpening_Movement_CameraUpOne:
	walk_slow_up
	step_end

@ Unseen (black screen): back to where the camera started.
HelixOpening_Movement_CameraBack:
	walk_faster_down
	walk_faster_right
	walk_faster_right
	step_end

HelixOpening_Movement_WalkUpOne:
	walk_up
	step_end

HelixOpening_Movement_CheckConsole:
	walk_in_place_faster_up
	delay_16
	walk_in_place_up
	walk_in_place_up
	step_end

HelixOpening_Movement_NidorinoStartled:
	emote_exclamation_mark
	jump_in_place_down
	step_end

HelixOpening_Movement_NidorinoLooksAround:
	walk_in_place_faster_left
	delay_16
	walk_in_place_faster_right
	delay_16
	walk_in_place_faster_left
	delay_16
	walk_in_place_faster_down
	step_end

HelixOpening_Movement_NidorinoLooksAtItself:
	walk_in_place_faster_right
	delay_16
	delay_16
	walk_in_place_faster_left
	delay_16
	delay_16
	walk_in_place_faster_down
	jump_in_place_down
	step_end

HelixOpening_Movement_ScientistAlarmed:
	emote_double_exclamation_mark
	walk_in_place_fast_up
	walk_in_place_fast_up
	walk_in_place_fast_up
	walk_in_place_faster_down
	step_end

@ The second scientist steps away from the chamber (6,5 to 6,6) without turning around.
HelixOpening_Movement_ScientistBacksOff:
	emote_double_exclamation_mark
	face_up
	lock_facing_direction
	walk_fast_down
	unlock_facing_direction
	step_end

HelixOpening_Movement_ScientistReturns:
	emote_exclamation_mark
	walk_up
	walk_in_place_faster_left
	step_end

HelixOpening_Movement_ScientistAmazed:
	emote_exclamation_mark
	walk_in_place_faster_right
	step_end

HelixOpening_Movement_ScientistSeesCodon:
	delay_16
	walk_in_place_faster_down
	step_end

HelixOpening_Movement_GeneInsists:
	walk_in_place_faster_left
	step_end

HelixOpening_Movement_GeneSeesCodon:
	delay_16
	walk_in_place_faster_down
	delay_16
	delay_16
	delay_16
	walk_in_place_faster_right
	step_end

@ From the door mat (7,9) to the free spot on Gene's right (6,7).
HelixOpening_Movement_CodonWalk:
	delay_16
	walk_up
	walk_left
	walk_up
	walk_in_place_faster_left
	step_end

HelixOpening_Movement_CodonLooksAtNidorino:
	walk_in_place_faster_up
	delay_16
	delay_16
	delay_16
	walk_in_place_faster_left
	step_end

HelixOpening_Text_Scientist1:
	.string "SCIENTIST: The micro-dose is ready.\n"
	.string "Deoxys DNA, then the radiation.$"

HelixOpening_Text_LabGene1:
	.string "GENE: Then what are we waiting\n"
	.string "for? Run it.$"

HelixOpening_Text_LabGene2:
	.string "GENE: …That's all?\n"
	.string "Turn it up.$"

HelixOpening_Text_Scientist2:
	.string "SCIENTIST: The readings are\n"
	.string "spiking! It's Deoxys!\p"
	.string "We have to shut it down!$"

HelixOpening_Text_LabGene3:
	.string "GENE: Don't you dare.$"

HelixOpening_Text_Scientist3:
	.string "SCIENTIST: Its colors… changed!\p"
	.string "The DNA rewrote its pigment.\n"
	.string "It's a shiny Pokémon!$"

HelixOpening_Text_LabGene4:
	.string "GENE: Collectors on every island\n"
	.string "will pay a fortune for these.$"

HelixOpening_Text_LabCodon1:
	.string "CODON: I heard the alarm.$"

HelixOpening_Text_LabCodon2:
	.string "CODON: …So it works.$"

HelixOpening_Text_LabGene5:
	.string "GENE: And we can make more.\n"
	.string "As many as we want.$"

HelixOpening_Text_LabCodon3:
	.string "CODON: Then this is where Helix\n"
	.string "begins.$"

HelixOpening_Text_Title:
	.string "POKéMON SHINING HELIX$"
