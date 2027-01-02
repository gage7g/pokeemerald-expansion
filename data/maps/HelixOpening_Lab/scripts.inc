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
HelixOpening_Lab_EventScript_Lights0:
	setmetatile 1, 2, 0x01B, 1
	setmetatile 2, 2, 0x01C, 1
	setmetatile 3, 2, 0x01D, 1
	setmetatile 4, 2, 0x01E, 1
	setmetatile 10, 2, 0x024, 1
	setmetatile 11, 2, 0x025, 1
	setmetatile 12, 2, 0x026, 1
	setmetatile 13, 2, 0x027, 1
	setmetatile 1, 3, 0x02A, 1
	setmetatile 2, 3, 0x02B, 1
	setmetatile 3, 3, 0x02C, 1
	setmetatile 11, 3, 0x034, 1
	setmetatile 12, 3, 0x035, 1
	setmetatile 13, 3, 0x036, 1
	setmetatile 4, 4, 0x03C, 1
	setmetatile 5, 4, 0x03D, 1
	setmetatile 6, 4, 0x03E, 1
	setmetatile 8, 4, 0x040, 1
	setmetatile 9, 4, 0x041, 1
	setmetatile 10, 4, 0x042, 1
	setmetatile 4, 5, 0x04B, 1
	setmetatile 5, 5, 0x04C, 1
	setmetatile 6, 5, 0x04D, 1
	setmetatile 7, 5, 0x04E, 1
	setmetatile 8, 5, 0x04F, 1
	setmetatile 9, 5, 0x050, 1
	setmetatile 10, 5, 0x051, 1
	setmetatile 4, 6, 0x05A, 1
	setmetatile 5, 6, 0x05B, 1
	setmetatile 6, 6, 0x05C, 1
	setmetatile 7, 6, 0x05D, 1
	setmetatile 8, 6, 0x05E, 1
	setmetatile 9, 6, 0x05F, 1
	setmetatile 10, 6, 0x060, 1
	setmetatile 2, 7, 0x067, 1
	setmetatile 3, 7, 0x068, 1
	setmetatile 4, 7, 0x069, 1
	setmetatile 5, 7, 0x06A, 1
	setmetatile 6, 7, 0x06B, 1
	setmetatile 7, 7, 0x06C, 1
	setmetatile 8, 7, 0x06D, 1
	setmetatile 9, 7, 0x06E, 1
	setmetatile 10, 7, 0x06F, 1
	setmetatile 11, 7, 0x070, 1
	setmetatile 12, 7, 0x071, 1
	setmetatile 0, 8, 0x074, 1
	setmetatile 1, 8, 0x075, 1
	setmetatile 2, 8, 0x076, 1
	setmetatile 3, 8, 0x077, 1
	setmetatile 4, 8, 0x078, 1
	setmetatile 5, 8, 0x079, 1
	setmetatile 6, 8, 0x07A, 1
	setmetatile 7, 8, 0x07B, 1
	setmetatile 8, 8, 0x07C, 1
	setmetatile 9, 8, 0x07D, 1
	setmetatile 10, 8, 0x07E, 1
	setmetatile 11, 8, 0x07F, 1
	setmetatile 12, 8, 0x080, 1
	setmetatile 13, 8, 0x081, 1
	setmetatile 14, 8, 0x082, 1
	setmetatile 0, 9, 0x083, 1
	setmetatile 1, 9, 0x084, 1
	setmetatile 4, 9, 0x087, 1
	setmetatile 5, 9, 0x088, 1
	setmetatile 6, 9, 0x089, 1
	setmetatile 7, 9, 0x08A, 1
	setmetatile 8, 9, 0x08B, 1
	setmetatile 9, 9, 0x08C, 1
	setmetatile 10, 9, 0x08D, 1
	setmetatile 13, 9, 0x090, 1
	setmetatile 14, 9, 0x091, 1
	setmetatile 0, 10, 0x092, 1
	setmetatile 1, 10, 0x093, 1
	setmetatile 2, 10, 0x094, 1
	setmetatile 3, 10, 0x095, 1
	setmetatile 4, 10, 0x096, 1
	setmetatile 5, 10, 0x097, 1
	setmetatile 6, 10, 0x098, 1
	setmetatile 7, 10, 0x099, 1
	setmetatile 8, 10, 0x09A, 1
	setmetatile 9, 10, 0x09B, 1
	setmetatile 10, 10, 0x09C, 1
	setmetatile 11, 10, 0x09D, 1
	setmetatile 12, 10, 0x09E, 1
	setmetatile 13, 10, 0x09F, 1
	setmetatile 14, 10, 0x0A0, 1
	setmetatile 0, 11, 0x0A1, 1
	setmetatile 1, 11, 0x0A2, 1
	setmetatile 2, 11, 0x0A3, 1
	setmetatile 3, 11, 0x0A4, 1
	setmetatile 4, 11, 0x0A5, 1
	setmetatile 5, 11, 0x0A6, 1
	setmetatile 6, 11, 0x0A7, 1
	setmetatile 7, 11, 0x0A8, 1
	setmetatile 8, 11, 0x0A9, 1
	setmetatile 9, 11, 0x0AA, 1
	setmetatile 10, 11, 0x0AB, 1
	setmetatile 11, 11, 0x0AC, 1
	setmetatile 12, 11, 0x0AD, 1
	setmetatile 13, 11, 0x0AE, 1
	setmetatile 14, 11, 0x0AF, 1
	setmetatile 2, 12, 0x0B2, 1
	setmetatile 3, 12, 0x0B3, 1
	setmetatile 4, 12, 0x0B4, 1
	setmetatile 5, 12, 0x0B5, 1
	setmetatile 6, 12, 0x0B6, 1
	setmetatile 7, 12, 0x0B7, 1
	setmetatile 8, 12, 0x0B8, 1
	setmetatile 9, 12, 0x0B9, 1
	setmetatile 10, 12, 0x0BA, 1
	setmetatile 11, 12, 0x0BB, 1
	setmetatile 12, 12, 0x0BC, 1
	setmetatile 4, 13, 0x0C3, 1
	setmetatile 5, 13, 0x0C4, 1
	setmetatile 6, 13, 0x0C5, 1
	setmetatile 7, 13, 0x0C6, 1
	setmetatile 8, 13, 0x0C7, 1
	setmetatile 9, 13, 0x0C8, 1
	setmetatile 10, 13, 0x0C9, 1
	setmetatile 4, 14, 0x0D1, 0
	setmetatile 5, 14, 0x0D2, 0
	setmetatile 6, 14, 0x0D3, 1
	setmetatile 7, 14, 0x0D4, 0
	setmetatile 8, 14, 0x0D5, 1
	setmetatile 9, 14, 0x0D6, 0
	setmetatile 10, 14, 0x0D7, 0
	setmetatile 2, 15, 0x0DE, 0
	setmetatile 3, 15, 0x0DF, 0
	setmetatile 5, 15, 0x0E1, 0
	setmetatile 6, 15, 0x0E2, 0
	setmetatile 7, 15, 0x0E3, 0
	setmetatile 8, 15, 0x0E4, 0
	setmetatile 9, 15, 0x0E5, 0
	setmetatile 11, 15, 0x0E7, 0
	setmetatile 12, 15, 0x0E8, 0
	setmetatile 4, 16, 0x0EF, 0
	setmetatile 5, 16, 0x0F0, 0
	setmetatile 9, 16, 0x0F2, 0
	setmetatile 10, 16, 0x0F3, 0
	setmetatile 5, 17, 0x0FD, 0
	setmetatile 9, 17, 0x101, 0
	setmetatile 4, 18, 0x10B, 0
	setmetatile 5, 18, 0x10C, 0
	setmetatile 9, 18, 0x110, 0
	setmetatile 10, 18, 0x111, 0
	setmetatile 2, 19, 0x118, 0
	setmetatile 3, 19, 0x119, 0
	setmetatile 4, 19, 0x11A, 0
	setmetatile 5, 19, 0x11B, 0
	setmetatile 9, 19, 0x11F, 0
	setmetatile 10, 19, 0x120, 0
	setmetatile 11, 19, 0x121, 0
	setmetatile 12, 19, 0x122, 0
	setmetatile 5, 20, 0x128, 0
	setmetatile 9, 20, 0x12C, 0
	setmetatile 5, 21, 0x132, 1
	setmetatile 9, 21, 0x136, 1
	special DrawWholeMapView
	return

HelixOpening_Lab_EventScript_Lights1:
	setmetatile 1, 2, 0x139, 1
	setmetatile 2, 2, 0x13A, 1
	setmetatile 3, 2, 0x13B, 1
	setmetatile 4, 2, 0x13C, 1
	setmetatile 10, 2, 0x13D, 1
	setmetatile 11, 2, 0x13E, 1
	setmetatile 12, 2, 0x13F, 1
	setmetatile 13, 2, 0x140, 1
	setmetatile 1, 3, 0x141, 1
	setmetatile 2, 3, 0x142, 1
	setmetatile 3, 3, 0x143, 1
	setmetatile 11, 3, 0x144, 1
	setmetatile 12, 3, 0x145, 1
	setmetatile 13, 3, 0x146, 1
	setmetatile 4, 4, 0x147, 1
	setmetatile 5, 4, 0x148, 1
	setmetatile 6, 4, 0x149, 1
	setmetatile 8, 4, 0x14A, 1
	setmetatile 9, 4, 0x14B, 1
	setmetatile 10, 4, 0x14C, 1
	setmetatile 4, 5, 0x14D, 1
	setmetatile 5, 5, 0x14E, 1
	setmetatile 6, 5, 0x14F, 1
	setmetatile 7, 5, 0x150, 1
	setmetatile 8, 5, 0x151, 1
	setmetatile 9, 5, 0x152, 1
	setmetatile 10, 5, 0x153, 1
	setmetatile 4, 6, 0x154, 1
	setmetatile 5, 6, 0x155, 1
	setmetatile 6, 6, 0x156, 1
	setmetatile 7, 6, 0x157, 1
	setmetatile 8, 6, 0x158, 1
	setmetatile 9, 6, 0x159, 1
	setmetatile 10, 6, 0x15A, 1
	setmetatile 2, 7, 0x15B, 1
	setmetatile 3, 7, 0x15C, 1
	setmetatile 4, 7, 0x15D, 1
	setmetatile 5, 7, 0x15E, 1
	setmetatile 6, 7, 0x15F, 1
	setmetatile 7, 7, 0x160, 1
	setmetatile 8, 7, 0x161, 1
	setmetatile 9, 7, 0x162, 1
	setmetatile 10, 7, 0x163, 1
	setmetatile 11, 7, 0x164, 1
	setmetatile 12, 7, 0x165, 1
	setmetatile 0, 8, 0x166, 1
	setmetatile 1, 8, 0x167, 1
	setmetatile 2, 8, 0x168, 1
	setmetatile 3, 8, 0x169, 1
	setmetatile 4, 8, 0x16A, 1
	setmetatile 5, 8, 0x16B, 1
	setmetatile 6, 8, 0x16C, 1
	setmetatile 7, 8, 0x16D, 1
	setmetatile 8, 8, 0x16E, 1
	setmetatile 9, 8, 0x16F, 1
	setmetatile 10, 8, 0x170, 1
	setmetatile 11, 8, 0x171, 1
	setmetatile 12, 8, 0x172, 1
	setmetatile 13, 8, 0x173, 1
	setmetatile 14, 8, 0x174, 1
	setmetatile 0, 9, 0x175, 1
	setmetatile 1, 9, 0x176, 1
	setmetatile 4, 9, 0x177, 1
	setmetatile 5, 9, 0x178, 1
	setmetatile 6, 9, 0x179, 1
	setmetatile 7, 9, 0x17A, 1
	setmetatile 8, 9, 0x17B, 1
	setmetatile 9, 9, 0x17C, 1
	setmetatile 10, 9, 0x17D, 1
	setmetatile 13, 9, 0x090, 1
	setmetatile 14, 9, 0x091, 1
	setmetatile 0, 10, 0x092, 1
	setmetatile 1, 10, 0x093, 1
	setmetatile 2, 10, 0x094, 1
	setmetatile 3, 10, 0x095, 1
	setmetatile 4, 10, 0x17E, 1
	setmetatile 5, 10, 0x17F, 1
	setmetatile 6, 10, 0x180, 1
	setmetatile 7, 10, 0x181, 1
	setmetatile 8, 10, 0x182, 1
	setmetatile 9, 10, 0x183, 1
	setmetatile 10, 10, 0x184, 1
	setmetatile 11, 10, 0x09D, 1
	setmetatile 12, 10, 0x09E, 1
	setmetatile 13, 10, 0x09F, 1
	setmetatile 14, 10, 0x0A0, 1
	setmetatile 0, 11, 0x0A1, 1
	setmetatile 1, 11, 0x0A2, 1
	setmetatile 2, 11, 0x0A3, 1
	setmetatile 3, 11, 0x0A4, 1
	setmetatile 4, 11, 0x185, 1
	setmetatile 5, 11, 0x186, 1
	setmetatile 6, 11, 0x187, 1
	setmetatile 7, 11, 0x188, 1
	setmetatile 8, 11, 0x189, 1
	setmetatile 9, 11, 0x18A, 1
	setmetatile 10, 11, 0x18B, 1
	setmetatile 11, 11, 0x0AC, 1
	setmetatile 12, 11, 0x0AD, 1
	setmetatile 13, 11, 0x0AE, 1
	setmetatile 14, 11, 0x0AF, 1
	setmetatile 2, 12, 0x0B2, 1
	setmetatile 3, 12, 0x18C, 1
	setmetatile 4, 12, 0x18D, 1
	setmetatile 5, 12, 0x18E, 1
	setmetatile 6, 12, 0x18F, 1
	setmetatile 7, 12, 0x190, 1
	setmetatile 8, 12, 0x191, 1
	setmetatile 9, 12, 0x192, 1
	setmetatile 10, 12, 0x193, 1
	setmetatile 11, 12, 0x194, 1
	setmetatile 12, 12, 0x0BC, 1
	setmetatile 4, 13, 0x195, 1
	setmetatile 5, 13, 0x196, 1
	setmetatile 6, 13, 0x197, 1
	setmetatile 7, 13, 0x198, 1
	setmetatile 8, 13, 0x199, 1
	setmetatile 9, 13, 0x19A, 1
	setmetatile 10, 13, 0x19B, 1
	setmetatile 4, 14, 0x19C, 0
	setmetatile 5, 14, 0x19D, 0
	setmetatile 6, 14, 0x19E, 1
	setmetatile 7, 14, 0x19F, 0
	setmetatile 8, 14, 0x1A0, 1
	setmetatile 9, 14, 0x1A1, 0
	setmetatile 10, 14, 0x1A2, 0
	setmetatile 2, 15, 0x1A3, 0
	setmetatile 3, 15, 0x1A4, 0
	setmetatile 5, 15, 0x0E1, 0
	setmetatile 6, 15, 0x1A5, 0
	setmetatile 7, 15, 0x1A6, 0
	setmetatile 8, 15, 0x1A7, 0
	setmetatile 9, 15, 0x0E5, 0
	setmetatile 11, 15, 0x1A8, 0
	setmetatile 12, 15, 0x1A9, 0
	setmetatile 4, 16, 0x1AA, 0
	setmetatile 5, 16, 0x1AB, 0
	setmetatile 9, 16, 0x1AC, 0
	setmetatile 10, 16, 0x1AD, 0
	setmetatile 5, 17, 0x0FD, 0
	setmetatile 9, 17, 0x101, 0
	setmetatile 4, 18, 0x1AE, 0
	setmetatile 5, 18, 0x1AF, 0
	setmetatile 9, 18, 0x1B0, 0
	setmetatile 10, 18, 0x1B1, 0
	setmetatile 2, 19, 0x1B2, 0
	setmetatile 3, 19, 0x1B3, 0
	setmetatile 4, 19, 0x1B4, 0
	setmetatile 5, 19, 0x1B5, 0
	setmetatile 9, 19, 0x1B6, 0
	setmetatile 10, 19, 0x1B7, 0
	setmetatile 11, 19, 0x1B8, 0
	setmetatile 12, 19, 0x1B9, 0
	setmetatile 5, 20, 0x128, 0
	setmetatile 9, 20, 0x12C, 0
	setmetatile 5, 21, 0x132, 1
	setmetatile 9, 21, 0x136, 1
	special DrawWholeMapView
	return

HelixOpening_Lab_EventScript_Lights2:
	setmetatile 1, 2, 0x139, 1
	setmetatile 2, 2, 0x13A, 1
	setmetatile 3, 2, 0x13B, 1
	setmetatile 4, 2, 0x13C, 1
	setmetatile 10, 2, 0x13D, 1
	setmetatile 11, 2, 0x13E, 1
	setmetatile 12, 2, 0x13F, 1
	setmetatile 13, 2, 0x140, 1
	setmetatile 1, 3, 0x1BA, 1
	setmetatile 2, 3, 0x1BB, 1
	setmetatile 3, 3, 0x143, 1
	setmetatile 11, 3, 0x144, 1
	setmetatile 12, 3, 0x1BC, 1
	setmetatile 13, 3, 0x1BD, 1
	setmetatile 4, 4, 0x1BE, 1
	setmetatile 5, 4, 0x1BF, 1
	setmetatile 6, 4, 0x1C0, 1
	setmetatile 8, 4, 0x1C1, 1
	setmetatile 9, 4, 0x1C2, 1
	setmetatile 10, 4, 0x1C3, 1
	setmetatile 4, 5, 0x1C4, 1
	setmetatile 5, 5, 0x1C5, 1
	setmetatile 6, 5, 0x1C6, 1
	setmetatile 7, 5, 0x1C7, 1
	setmetatile 8, 5, 0x1C8, 1
	setmetatile 9, 5, 0x1C9, 1
	setmetatile 10, 5, 0x1CA, 1
	setmetatile 4, 6, 0x1CB, 1
	setmetatile 5, 6, 0x1CC, 1
	setmetatile 6, 6, 0x1CD, 1
	setmetatile 7, 6, 0x1CE, 1
	setmetatile 8, 6, 0x1CF, 1
	setmetatile 9, 6, 0x1D0, 1
	setmetatile 10, 6, 0x1D1, 1
	setmetatile 2, 7, 0x1D2, 1
	setmetatile 3, 7, 0x1D3, 1
	setmetatile 4, 7, 0x1D4, 1
	setmetatile 5, 7, 0x1D5, 1
	setmetatile 6, 7, 0x1D6, 1
	setmetatile 7, 7, 0x1D7, 1
	setmetatile 8, 7, 0x1D8, 1
	setmetatile 9, 7, 0x1D9, 1
	setmetatile 10, 7, 0x1DA, 1
	setmetatile 11, 7, 0x1DB, 1
	setmetatile 12, 7, 0x1DC, 1
	setmetatile 0, 8, 0x1DD, 1
	setmetatile 1, 8, 0x1DE, 1
	setmetatile 2, 8, 0x1DF, 1
	setmetatile 3, 8, 0x1E0, 1
	setmetatile 4, 8, 0x1E1, 1
	setmetatile 5, 8, 0x1E2, 1
	setmetatile 6, 8, 0x1E3, 1
	setmetatile 7, 8, 0x1E4, 1
	setmetatile 8, 8, 0x1E5, 1
	setmetatile 9, 8, 0x1E6, 1
	setmetatile 10, 8, 0x1E7, 1
	setmetatile 11, 8, 0x1E8, 1
	setmetatile 12, 8, 0x1E9, 1
	setmetatile 13, 8, 0x1EA, 1
	setmetatile 14, 8, 0x1EB, 1
	setmetatile 0, 9, 0x1EC, 1
	setmetatile 1, 9, 0x1ED, 1
	setmetatile 4, 9, 0x1EE, 1
	setmetatile 5, 9, 0x1EF, 1
	setmetatile 6, 9, 0x1F0, 1
	setmetatile 7, 9, 0x1F1, 1
	setmetatile 8, 9, 0x1F2, 1
	setmetatile 9, 9, 0x1F3, 1
	setmetatile 10, 9, 0x1F4, 1
	setmetatile 13, 9, 0x1F5, 1
	setmetatile 14, 9, 0x1F6, 1
	setmetatile 0, 10, 0x1F7, 1
	setmetatile 1, 10, 0x1F8, 1
	setmetatile 2, 10, 0x1F9, 1
	setmetatile 3, 10, 0x1FA, 1
	setmetatile 4, 10, 0x1FB, 1
	setmetatile 5, 10, 0x1FC, 1
	setmetatile 6, 10, 0x1FD, 1
	setmetatile 7, 10, 0x1FE, 1
	setmetatile 8, 10, 0x1FF, 1
	setmetatile 9, 10, 0x200, 1
	setmetatile 10, 10, 0x201, 1
	setmetatile 11, 10, 0x202, 1
	setmetatile 12, 10, 0x203, 1
	setmetatile 13, 10, 0x204, 1
	setmetatile 14, 10, 0x205, 1
	setmetatile 0, 11, 0x206, 1
	setmetatile 1, 11, 0x207, 1
	setmetatile 2, 11, 0x208, 1
	setmetatile 3, 11, 0x209, 1
	setmetatile 4, 11, 0x20A, 1
	setmetatile 5, 11, 0x20B, 1
	setmetatile 6, 11, 0x20C, 1
	setmetatile 7, 11, 0x20D, 1
	setmetatile 8, 11, 0x20E, 1
	setmetatile 9, 11, 0x20F, 1
	setmetatile 10, 11, 0x210, 1
	setmetatile 11, 11, 0x211, 1
	setmetatile 12, 11, 0x212, 1
	setmetatile 13, 11, 0x213, 1
	setmetatile 14, 11, 0x214, 1
	setmetatile 2, 12, 0x215, 1
	setmetatile 3, 12, 0x216, 1
	setmetatile 4, 12, 0x217, 1
	setmetatile 5, 12, 0x218, 1
	setmetatile 6, 12, 0x219, 1
	setmetatile 7, 12, 0x21A, 1
	setmetatile 8, 12, 0x21B, 1
	setmetatile 9, 12, 0x21C, 1
	setmetatile 10, 12, 0x21D, 1
	setmetatile 11, 12, 0x21E, 1
	setmetatile 12, 12, 0x21F, 1
	setmetatile 4, 13, 0x220, 1
	setmetatile 5, 13, 0x221, 1
	setmetatile 6, 13, 0x222, 1
	setmetatile 7, 13, 0x223, 1
	setmetatile 8, 13, 0x224, 1
	setmetatile 9, 13, 0x225, 1
	setmetatile 10, 13, 0x226, 1
	setmetatile 4, 14, 0x19C, 0
	setmetatile 5, 14, 0x19D, 0
	setmetatile 6, 14, 0x227, 1
	setmetatile 7, 14, 0x228, 0
	setmetatile 8, 14, 0x229, 1
	setmetatile 9, 14, 0x1A1, 0
	setmetatile 10, 14, 0x1A2, 0
	setmetatile 2, 15, 0x22A, 0
	setmetatile 3, 15, 0x22B, 0
	setmetatile 5, 15, 0x22C, 0
	setmetatile 6, 15, 0x22D, 0
	setmetatile 7, 15, 0x22E, 0
	setmetatile 8, 15, 0x22F, 0
	setmetatile 9, 15, 0x230, 0
	setmetatile 11, 15, 0x231, 0
	setmetatile 12, 15, 0x232, 0
	setmetatile 4, 16, 0x233, 0
	setmetatile 5, 16, 0x234, 0
	setmetatile 9, 16, 0x235, 0
	setmetatile 10, 16, 0x236, 0
	setmetatile 5, 17, 0x237, 0
	setmetatile 9, 17, 0x238, 0
	setmetatile 4, 18, 0x239, 0
	setmetatile 5, 18, 0x23A, 0
	setmetatile 9, 18, 0x23B, 0
	setmetatile 10, 18, 0x23C, 0
	setmetatile 2, 19, 0x23D, 0
	setmetatile 3, 19, 0x23E, 0
	setmetatile 4, 19, 0x23F, 0
	setmetatile 5, 19, 0x240, 0
	setmetatile 9, 19, 0x241, 0
	setmetatile 10, 19, 0x242, 0
	setmetatile 11, 19, 0x243, 0
	setmetatile 12, 19, 0x244, 0
	setmetatile 5, 20, 0x245, 0
	setmetatile 9, 20, 0x246, 0
	setmetatile 5, 21, 0x247, 1
	setmetatile 9, 21, 0x248, 1
	special DrawWholeMapView
	return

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
	.string "DEOXYS DNA, then the radiation.$"

HelixOpening_Text_LabGene1:
	.string "GENE: Then what are we waiting\n"
	.string "for? Run it.$"

HelixOpening_Text_LabGene2:
	.string "GENE: …That's all?\n"
	.string "Turn it up.$"

HelixOpening_Text_Scientist2:
	.string "SCIENTIST: The readings are\n"
	.string "spiking! It's DEOXYS!\p"
	.string "We have to shut it down!$"

HelixOpening_Text_LabGene3:
	.string "GENE: Don't you dare.$"

HelixOpening_Text_Scientist3:
	.string "SCIENTIST: Its colors… changed!\p"
	.string "The DNA rewrote its pigment.\n"
	.string "It's a shiny POKéMON!$"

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
	.string "CODON: Then this is where HELIX\n"
	.string "begins.$"

HelixOpening_Text_Title:
	.string "POKéMON SHINING HELIX$"
