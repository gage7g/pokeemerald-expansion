@ Made by dev_scripts/gen4/opening_crater.py: change it there.
@ Shining Helix opening cutscene, clip 1b: later that night Helix's four founders land on the island and find what fell: a crystal
@ with Deoxys's core. The player is hidden, a camera object does the filming. Nobody may leave the camera's reach
@ (7 blocks up, 9 down) before the end, or the game removes them: the script's drawing tool checks that.
HelixOpening_Crater_MapScripts::
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Crater_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Crater_OnFrame
	.byte 0

HelixOpening_Crater_OnWarp:
	map_script_2 VAR_TEMP_0, 0, HelixOpening_Crater_EventScript_HidePlayer
	.2byte 0

HelixOpening_Crater_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_OPENING_CRATER
	callnative Script_OpeningNightLight
	end

HelixOpening_Crater_OnFrame:
	map_script_2 VAR_OPENING_STATE, 0, HelixOpening_Crater_EventScript_Scene
	.2byte 0

HelixOpening_Crater_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	special SpawnCameraObject
	callnative Script_CutsceneBarsIn, waitstate=1
	call HelixOpening_Crater_EventScript_Landing
	call HelixOpening_Crater_EventScript_Discovery
	call HelixOpening_Crater_EventScript_Pulse
	call HelixOpening_Crater_EventScript_LastShot
	setvar VAR_OPENING_STATE, 1
	warpsilent MAP_HELIX_OPENING_LAB, 7, 6
	waitstate
	releaseall
	end

@ 1. The boat lies at the shore. Gene runs ahead, Locus follows the signal, Codon looks back, Octavian just walks.
HelixOpening_Crater_EventScript_Landing:
	playbgm MUS_RG_SEVII_CAVE, 0
	delay 50
	applymovement LOCALID_OPENING_GENE, HelixOpening_Movement_Crater_GeneRunsAhead
	applymovement LOCALID_OPENING_LOCUS, HelixOpening_Movement_Crater_LocusFollowsSignal
	applymovement LOCALID_OPENING_CODON, HelixOpening_Movement_Crater_CodonLooksAround
	delay 30
	playse SE_PIN
	delay 50
	applymovement LOCALID_OPENING_OCTAVIAN, HelixOpening_Movement_Crater_OctavianWalks
	applymovement LOCALID_CAMERA, HelixOpening_Movement_Crater_CameraFollow
	delay 240
@ The smoke objects are there once the camera is near enough.
	setvar VAR_0x8004, LOCALID_OPENING_SMOKE
	setvar VAR_0x8005, 900
	setvar VAR_0x8006, 0
	callnative Script_SmokePuffs, waitstate=1
	setvar VAR_0x8004, LOCALID_OPENING_SMOKE_2
	setvar VAR_0x8005, 900
	setvar VAR_0x8006, 0
	callnative Script_SmokePuffs, waitstate=1
	waitmovement LOCALID_CAMERA
	waitmovement LOCALID_OPENING_OCTAVIAN
	waitmovement LOCALID_OPENING_GENE
	waitmovement LOCALID_OPENING_LOCUS
	waitmovement LOCALID_OPENING_CODON
	delay 30
	return

@ 2. At the rim.
HelixOpening_Crater_EventScript_Discovery:
	playse SE_PIN
	msgbox HelixOpening_Text_Locus1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_Gene1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_Codon1, MSGBOX_DEFAULT
	closemessage
	delay 30
	return

@ 3. The core beats once. Everyone jumps back, only Octavian goes closer, and it answers him.
HelixOpening_Crater_EventScript_Pulse:
	playbgm MUS_NONE, 0 @ silence (not fadeoutbgm: a warp can wait forever for paused music)
	playse SE_RG_DEOXYS_MOVE
	playmoncry SPECIES_DEOXYS, CRY_MODE_WEAK
	callnative Script_OpeningCoreFlare
	applymovement LOCALID_OPENING_GENE, HelixOpening_Movement_Crater_RecoilRight
	applymovement LOCALID_OPENING_LOCUS, HelixOpening_Movement_Crater_RecoilLeft
	applymovement LOCALID_OPENING_CODON, HelixOpening_Movement_Crater_RecoilLeft
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 0x7D36 @ RGB(22, 9, 31)
	setvar VAR_0x8006, 9
	callnative Script_GlowPulse, waitstate=1
	setvar VAR_0x8004, 1 @ up and down
	setvar VAR_0x8005, 0 @ sideways
	setvar VAR_0x8006, 8 @ how often
	setvar VAR_0x8007, 3 @ frames each
	special ShakeCamera
	waitstate
	waitmovement LOCALID_OPENING_GENE
	waitmovement LOCALID_OPENING_LOCUS
	waitmovement LOCALID_OPENING_CODON
	waitmoncry
	delay 20
	msgbox HelixOpening_Text_Codon2, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_Gene2, MSGBOX_DEFAULT
	closemessage
	delay 20
	applymovement LOCALID_OPENING_OCTAVIAN, HelixOpening_Movement_Crater_OctavianCloser
	waitmovement LOCALID_OPENING_OCTAVIAN
	delay 20
	callnative Script_OpeningCoreFlare
	playse SE_M_MOONLIGHT
	delay 70
	msgbox HelixOpening_Text_Octavian1, MSGBOX_DEFAULT
	closemessage
	delay 20
	applymovement LOCALID_OPENING_OCTAVIAN, HelixOpening_Movement_Crater_OctavianTurns
	waitmovement LOCALID_OPENING_OCTAVIAN
	msgbox HelixOpening_Text_Octavian2, MSGBOX_DEFAULT
	closemessage
	delay 10
	return

@ 4. They go to fetch the boat's crew. The last picture is the crystal alone. It beats once more.
HelixOpening_Crater_EventScript_LastShot:
	applymovement LOCALID_OPENING_GENE, HelixOpening_Movement_Crater_GeneLeaves
	applymovement LOCALID_OPENING_LOCUS, HelixOpening_Movement_Crater_LocusLeaves
	applymovement LOCALID_OPENING_CODON, HelixOpening_Movement_Crater_CodonLeaves
	applymovement LOCALID_OPENING_OCTAVIAN, HelixOpening_Movement_Crater_OctavianLeaves
	delay 100
	playse SE_M_GUST
	applymovement LOCALID_CAMERA, HelixOpening_Movement_Crater_CameraToCrystal
	waitmovement LOCALID_CAMERA
	waitmovement LOCALID_OPENING_OCTAVIAN
	waitmovement LOCALID_OPENING_GENE
	waitmovement LOCALID_OPENING_LOCUS
	waitmovement LOCALID_OPENING_CODON
	delay 40
	playse SE_RG_DEOXYS_MOVE
	callnative Script_OpeningCoreFlare
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 0x7D36 @ RGB(22, 9, 31)
	setvar VAR_0x8006, 6
	callnative Script_GlowPulse, waitstate=1
	delay 40
	fadescreenspeed FADE_TO_BLACK, 4
	applymovement LOCALID_CAMERA, HelixOpening_Movement_Crater_CameraBack
	delay 20
	msgbox HelixOpening_Text_Later, MSGBOX_DEFAULT
	closemessage
	waitmovement LOCALID_CAMERA
	special RemoveCameraObject
	return

HelixOpening_Movement_Crater_CameraFollow:
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

HelixOpening_Movement_Crater_CameraToCrystal:
	walk_slow_up
	walk_slow_up
	step_end

HelixOpening_Movement_Crater_CameraBack:
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	walk_faster_down
	step_end

HelixOpening_Movement_Crater_GeneRunsAhead:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_in_place_faster_down
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_in_place_faster_down
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	walk_fast_up
	walk_fast_up
	walk_fast_up
	face_up
	delay_16
	delay_16
	delay_16
	delay_16
	walk_fast_right
	walk_fast_right
	face_up
	step_end

HelixOpening_Movement_Crater_LocusFollowsSignal:
	delay_16
	delay_16
	walk_in_place_down
	delay_16
	delay_16
	delay_16
	walk_left
	walk_up
	walk_up
	walk_up
	walk_up
	face_down
	delay_16
	delay_16
	delay_16
	walk_up
	walk_up
	face_left
	delay_16
	delay_16
	delay_16
	delay_16
	walk_up
	walk_up
	walk_up
	walk_left
	delay_16
	delay_16
	walk_left
	walk_up
	walk_up
	walk_left
	walk_left
	walk_left
	face_up
	step_end

HelixOpening_Movement_Crater_CodonLooksAround:
	walk_in_place_down
	delay_16
	delay_16
	delay_16
	delay_16
	walk_in_place_left
	delay_16
	delay_16
	delay_16
	delay_16
	walk_in_place_right
	delay_16
	delay_16
	delay_16
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	face_right
	delay_16
	delay_16
	delay_16
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_left
	walk_up
	face_up
	step_end

HelixOpening_Movement_Crater_OctavianWalks:
	walk_slow_left
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	walk_slow_up
	step_end

HelixOpening_Movement_Crater_RecoilLeft:
	face_up
	lock_facing_direction
	walk_fast_left
	unlock_facing_direction
	step_end

HelixOpening_Movement_Crater_RecoilRight:
	face_up
	lock_facing_direction
	walk_fast_right
	unlock_facing_direction
	step_end

HelixOpening_Movement_Crater_OctavianCloser:
	walk_slow_up
	step_end

HelixOpening_Movement_Crater_OctavianTurns:
	walk_in_place_faster_down
	step_end

HelixOpening_Movement_Crater_GeneLeaves:
	walk_left
	walk_left
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

HelixOpening_Movement_Crater_LocusLeaves:
	delay_16
	delay_16
	delay_16
	walk_right
	walk_right
	walk_right
	walk_right
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

HelixOpening_Movement_Crater_CodonLeaves:
	delay_16
	walk_right
	walk_right
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

HelixOpening_Movement_Crater_OctavianLeaves:
	walk_in_place_faster_up
	delay_16
	delay_16
	delay_16
	delay_16
	delay_16
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	step_end

HelixOpening_Text_Locus1:
	.string "LOCUS: The readings are off the\n"
	.string "charts, sir. This is the place.$"

HelixOpening_Text_Gene1:
	.string "GENE: It's a crystal…\n"
	.string "And something inside is moving!$"

HelixOpening_Text_Codon1:
	.string "CODON: It fell from space, and it's\n"
	.string "not even cracked. Careful.$"

HelixOpening_Text_Codon2:
	.string "CODON: OCTAVIAN! Get back!$"

HelixOpening_Text_Gene2:
	.string "GENE: Did you feel that?\n"
	.string "It's… alive.$"

HelixOpening_Text_Octavian1:
	.string "OCTAVIAN: Then it belongs to us.$"

HelixOpening_Text_Octavian2:
	.string "OCTAVIAN: Take it to the lab.\n"
	.string "Quietly.$"

HelixOpening_Text_Later:
	.string "Some time later…$"
