@ Shining Helix opening cutscene, clip 2: Helix's scientists find that micro-doses of Deoxys's DNA plus
@ radiation rewrite a Pokemon's colors: the first synthetic shiny. Then you start the game in your room.
@ The red-haired scientist (left) is a young Apollo, the future gym 4 leader. He stays unnamed here (a secret for later).
@ Made by dev_scripts/gen4/opening_lab.py from opening_lab_scene.inc: change it there, not here.
@ The hall is exactly one screen wide, so the camera only moves up and down (column 7) and shakes only up and down.
@ Rows on the screen: camera row - 4.5 to + 5.5. The message box covers the last 3 of them, the film bars about 1 each.
@ Camera: 6 (start, head of the machine), 14 (the team), 12 (the whole glass), 10 (Deoxys, last shot).
@ People: chamber 7,12 / scientists 3,14 and 11,14 / Nidorino 7,14 / Gene 7,17 / Codon comes in at 7,21 / two people on the catwalk.
HelixOpening_Lab_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixOpening_Lab_OnTransition
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Lab_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Lab_OnFrame
	.byte 0

HelixOpening_Lab_OnTransition:
	setflag FLAG_TEMP_1 @ the synthetic Nidorino
	setflag FLAG_TEMP_2 @ Codon
	end

HelixOpening_Lab_OnWarp:
	map_script_2 VAR_TEMP_0, 0, HelixOpening_Lab_EventScript_HidePlayer
	.2byte 0

HelixOpening_Lab_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_OPENING_LAB
	end

HelixOpening_Lab_OnFrame:
	map_script_2 VAR_OPENING_STATE, 1, HelixOpening_Lab_EventScript_Scene
	.2byte 0

HelixOpening_Lab_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	call HelixOpening_Lab_EventScript_Glide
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

@ 1. From the head of the machine slowly down the glass to Deoxys and the team.
@ The people on the catwalk have to stand still again before the camera leaves them (they vanish at row 14).
HelixOpening_Lab_EventScript_Glide:
	special SpawnCameraObject
	callnative Script_CutsceneBarsIn, waitstate=1
	applymovement LOCALID_OPENING_LAB_RESEARCHER_1, HelixOpening_Movement_ResearcherWalks
	applymovement LOCALID_OPENING_LAB_RESEARCHER_2, HelixOpening_Movement_ResearcherLooks
	delay 40
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraDownTheGlass
	waitmovement LOCALID_OPENING_LAB_RESEARCHER_1
	waitmovement LOCALID_OPENING_LAB_RESEARCHER_2
	waitmovement LOCALID_CAMERA
	delay 20
	callnative Script_CutsceneBarsOut, waitstate=1
	delay 20
	return

@ 2. Gene walks up and gives the order.
HelixOpening_Lab_EventScript_Prepare:
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_CheckConsole
	playse SE_PC_LOGIN
	applymovement LOCALID_OPENING_LAB_GENE, HelixOpening_Movement_WalkUpOne
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_LAB_GENE
	applymovement LOCALID_OPENING_SCIENTIST_1, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_OPENING_SCIENTIST_2, Common_Movement_WalkInPlaceFasterLeft
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_SCIENTIST_2
	msgbox HelixOpening_Text_Scientist1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_LabGene1, MSGBOX_DEFAULT
	closemessage
	return

@ 3. Coils, cables and glass light up, but the first pulse does nothing and the machine goes dark again.
HelixOpening_Lab_EventScript_FirstPulse:
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_CheckConsole
	applymovement LOCALID_OPENING_SCIENTIST_2, HelixOpening_Movement_CheckConsole
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_SCIENTIST_2
	fadeoutbgm 1
	playse SE_SWITCH
	call HelixOpening_Lab_EventScript_Lights1
	delay 16
	playse SE_M_CHARGE
	setvar VAR_0x8004, 2 @ pulses
	setvar VAR_0x8005, 0x7D54 @ violet: red 20, green 10, blue 31
	setvar VAR_0x8006, 6 @ strength
	callnative Script_GlowPulse, waitstate=1
	playse SE_THUNDER
	fadescreenspeed FADE_TO_WHITE, 1
	call HelixOpening_Lab_EventScript_Lights0
	fadescreenspeed FADE_FROM_WHITE, 2
	applymovement LOCALID_OPENING_NIDORINO, HelixOpening_Movement_NidorinoStartled
	playmoncry SPECIES_NIDORINO, CRY_MODE_NORMAL
	waitmovement LOCALID_OPENING_NIDORINO
	waitmoncry
	delay 50
	applymovement LOCALID_OPENING_SCIENTIST_2, Common_Movement_QuestionMark
	playse SE_PIN
	waitmovement LOCALID_OPENING_SCIENTIST_2
	msgbox HelixOpening_Text_LabGene2, MSGBOX_DEFAULT
	closemessage
	delay 20
	return

@ 4. Before anyone can touch a switch, Deoxys answers. The camera looks up at the whole glass. Alarm!
HelixOpening_Lab_EventScript_Alarm:
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraUpTwo
	waitmovement LOCALID_CAMERA
	delay 20
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	setvar VAR_0x8004, 1 @ pulses
	setvar VAR_0x8005, 0x7D54 @ violet: red 20, green 10, blue 31
	setvar VAR_0x8006, 8 @ strength
	callnative Script_GlowPulse, waitstate=1
	setvar VAR_0x8004, 2 @ vertical pan
	setvar VAR_0x8005, 0 @ horizontal pan
	setvar VAR_0x8006, 12 @ num shakes
	setvar VAR_0x8007, 4 @ shake delay
	special ShakeCamera
	waitstate
	waitmoncry
	playbgm MUS_RG_ENCOUNTER_DEOXYS, 0
	call HelixOpening_Lab_EventScript_Lights2
	applymovement LOCALID_OPENING_SCIENTIST_1, HelixOpening_Movement_ScientistAlarmed
	applymovement LOCALID_OPENING_SCIENTIST_2, HelixOpening_Movement_ScientistBacksOff
	applymovement LOCALID_OPENING_NIDORINO, HelixOpening_Movement_NidorinoLooksAround
	setvar VAR_0x8004, 2 @ alarm pulses
	callnative Script_AlarmPulses, waitstate=1
	waitmovement LOCALID_OPENING_SCIENTIST_1
	waitmovement LOCALID_OPENING_SCIENTIST_2
	waitmovement LOCALID_OPENING_NIDORINO
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraDownTwo
	waitmovement LOCALID_CAMERA
	msgbox HelixOpening_Text_Scientist2, MSGBOX_DEFAULT
	applymovement LOCALID_OPENING_LAB_GENE, Common_Movement_WalkInPlaceFasterLeft
	waitmovement LOCALID_OPENING_LAB_GENE
	msgbox HelixOpening_Text_LabGene3, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_OPENING_LAB_GENE, Common_Movement_WalkInPlaceFasterUp
	waitmovement LOCALID_OPENING_LAB_GENE
	return

@ 5. Lightning jumps from the chamber to the Nidorino. It comes out of the big flash in synthetic colors.
HelixOpening_Lab_EventScript_Transform:
	setvar VAR_0x8004, 1 @ alarm pulses
	callnative Script_AlarmPulses, waitstate=1
	playse SE_M_THUNDERBOLT
	setvar VAR_0x8004, LOCALID_OPENING_DEOXYS_CHAMBER
	setvar VAR_0x8005, LOCALID_OPENING_NIDORINO
	setvar VAR_0x8006, 60 @ frames
	callnative Script_EnergyArcs, waitstate=1
	setvar VAR_0x8004, 3 @ vertical pan
	setvar VAR_0x8005, 0 @ horizontal pan
	setvar VAR_0x8006, 16 @ num shakes
	setvar VAR_0x8007, 3 @ shake delay
	special ShakeCamera
	waitstate
	playse SE_THUNDER2
	fadescreenspeed FADE_TO_WHITE, 0
	fadeoutbgm 0
	call HelixOpening_Lab_EventScript_Lights0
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
	setvar VAR_0x8004, LOCALID_OPENING_NIDORINO_SHINY
	callnative Script_SparkleBurst, waitstate=1
	delay 30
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
	delay 30
	return

@ 6. Codon heard the alarm. Gene makes room, so the two stand side by side in the middle.
HelixOpening_Lab_EventScript_CodonEnters:
	playse SE_SLIDING_DOOR
	clearflag FLAG_TEMP_2
	addobject LOCALID_OPENING_LAB_CODON
	applymovement LOCALID_OPENING_LAB_CODON, HelixOpening_Movement_CodonWalk
	applymovement LOCALID_OPENING_LAB_GENE, HelixOpening_Movement_GeneMakesRoom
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
	delay 50
	msgbox HelixOpening_Text_LabCodon3, MSGBOX_DEFAULT
	closemessage
	delay 30
	return

@ 7. The camera moves up to Deoxys. Nobody is at the switches, and still the glass lights up. Black, then the title line.
HelixOpening_Lab_EventScript_LastShot:
	fadeoutbgm 1
	callnative Script_CutsceneBarsIn, waitstate=1
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraUpFour
	waitmovement LOCALID_CAMERA
	delay 60
	playse SE_RG_DEOXYS_MOVE
	call HelixOpening_Lab_EventScript_Lights1
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	setvar VAR_0x8004, 2 @ pulses
	setvar VAR_0x8005, 0x7D54 @ violet: red 20, green 10, blue 31
	setvar VAR_0x8006, 8 @ strength
	callnative Script_GlowPulse, waitstate=1
	waitmoncry
	delay 40
	fadescreenspeed FADE_TO_BLACK, 6
	callnative Script_CutsceneBarsOut, waitstate=1
	playse SE_INTRO_BLAST
	msgbox HelixOpening_Text_Title, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_CAMERA, HelixOpening_Movement_CameraBack
	waitmovement LOCALID_CAMERA
	special RemoveCameraObject
	return

@ The blocks that change: 0 calm, 1 charged, 2 alarm.
@LIGHTS@
HelixOpening_Movement_CameraDownTheGlass:
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	walk_slow_down
	step_end

HelixOpening_Movement_CameraUpTwo:
	walk_slow_up
	walk_slow_up
	step_end

HelixOpening_Movement_CameraDownTwo:
	walk_down
	walk_down
	step_end

HelixOpening_Movement_CameraUpFour:
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

@ Unseen (black screen): back to where the camera started.
HelixOpening_Movement_CameraBack:
	walk_faster_up
	walk_faster_up
	walk_faster_up
	walk_faster_up
	step_end

HelixOpening_Movement_ResearcherWalks:
	walk_slow_right
	walk_slow_right
	walk_in_place_faster_down
	step_end

HelixOpening_Movement_ResearcherLooks:
	delay_16
	walk_in_place_faster_up
	delay_16
	delay_16
	walk_in_place_faster_left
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
	walk_in_place_faster_right
	step_end

@ The second scientist steps away from the desk (11,14 to 11,15) without turning around.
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

@ The first scientist comes one step closer (3,14 to 4,14).
HelixOpening_Movement_ScientistAmazed:
	emote_exclamation_mark
	walk_right
	step_end

HelixOpening_Movement_ScientistSeesCodon:
	delay_16
	delay_16
	walk_in_place_faster_down
	step_end

@ Gene turns to the door and steps to the left (7,16 to 6,16).
HelixOpening_Movement_GeneMakesRoom:
	delay_16
	walk_in_place_faster_down
	delay_16
	walk_left
	walk_in_place_faster_down
	delay_16
	delay_16
	walk_in_place_faster_right
	step_end

@ From the door (7,21) over the Helix mark to Gene's right side (8,16).
HelixOpening_Movement_CodonWalk:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_right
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
	.string "SCIENTIST: The micro-dose is set.\n"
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
