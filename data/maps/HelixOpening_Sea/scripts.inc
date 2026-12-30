@ Made by dev_scripts/gen4/opening_crater.py: change it there.
@ Shining Helix opening cutscene, clip 1a: a stormy night at sea. The camera (it sits on the hidden player) rises out of the dark
@ over the waves until the lonely island stands on the horizon. A meteor strikes it. Then clip 1b, HelixOpening_Crater.
HelixOpening_Sea_MapScripts::
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Sea_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Sea_OnFrame
	.byte 0

HelixOpening_Sea_OnWarp:
	map_script_2 VAR_TEMP_0, 0, HelixOpening_Sea_EventScript_HidePlayer
	.2byte 0

HelixOpening_Sea_EventScript_HidePlayer::
	hideobjectat LOCALID_PLAYER, MAP_HELIX_OPENING_SEA
	end

HelixOpening_Sea_OnFrame:
	map_script_2 VAR_OPENING_STATE, 0, HelixOpening_Sea_EventScript_Scene
	.2byte 0

HelixOpening_Sea_EventScript_Scene::
	lockall
	setvar VAR_TEMP_0, 1
	special SpawnCameraObject
	callnative Script_CutsceneBarsIn, waitstate=1
	delay 40
	msgbox HelixOpening_Text_YearsAgo, MSGBOX_DEFAULT
	closemessage
	delay 20
	applymovement LOCALID_CAMERA, HelixOpening_Movement_Sea_CameraRise
	playse SE_M_GUST
	delay 150
	playse SE_THUNDER
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 0x7ED2 @ RGB(18, 22, 31)
	setvar VAR_0x8006, 6
	callnative Script_GlowPulse, waitstate=1
	delay 70
	playse SE_M_GUST
	waitmovement LOCALID_CAMERA
	delay 50
	playse SE_M_GUST2
@ The point on the screen is the island's summit.
	setvar VAR_0x8004, 156
	setvar VAR_0x8005, 73
	callnative Script_MeteorFall, waitstate=1
@ A second, longer flash: the blast. Behind the white the island catches fire.
	playse SE_M_EXPLOSION
	fadescreenswapbuffers FADE_TO_WHITE
	call HelixOpening_Sea_EventScript_IslandBurns
	delay 10
	fadescreenswapbuffers FADE_FROM_WHITE, 1
	setvar VAR_0x8004, 2 @ up and down
	setvar VAR_0x8005, 0 @ sideways
	setvar VAR_0x8006, 16 @ how often
	setvar VAR_0x8007, 3 @ frames each
	special ShakeCamera
	waitstate
	delay 50
	playse SE_THUNDER2
	setvar VAR_0x8004, 1 @ up and down
	setvar VAR_0x8005, 0 @ sideways
	setvar VAR_0x8006, 8 @ how often
	setvar VAR_0x8007, 4 @ frames each
	special ShakeCamera
	waitstate
	delay 80
	fadescreenspeed FADE_TO_BLACK, 3
	applymovement LOCALID_CAMERA, HelixOpening_Movement_Sea_CameraBack
	delay 40
	msgbox HelixOpening_Text_Smoke, MSGBOX_DEFAULT
	closemessage
	waitmovement LOCALID_CAMERA
	special RemoveCameraObject
	warpsilent MAP_HELIX_OPENING_CRATER, 8, 20
	waitstate
	releaseall
	end

HelixOpening_Sea_EventScript_IslandBurns::
	setmetatile 11, 1, 0xE2, FALSE
	setmetatile 12, 1, 0xE3, FALSE
	setmetatile 13, 1, 0xE4, FALSE
	setmetatile 10, 2, 0xE5, FALSE
	setmetatile 11, 2, 0xE6, FALSE
	setmetatile 12, 2, 0xE7, FALSE
	setmetatile 13, 2, 0xE8, FALSE
	setmetatile 10, 3, 0xE9, FALSE
	setmetatile 11, 3, 0xEA, FALSE
	setmetatile 12, 3, 0xEB, FALSE
	setmetatile 9, 4, 0xEC, FALSE
	setmetatile 10, 4, 0xED, FALSE
	setmetatile 11, 4, 0xEE, FALSE
	setmetatile 12, 4, 0xEF, FALSE
	setmetatile 8, 5, 0xF0, FALSE
	setmetatile 9, 5, 0xF1, FALSE
	setmetatile 10, 5, 0xF2, FALSE
	setmetatile 11, 5, 0xF3, FALSE
	setmetatile 12, 5, 0xF4, FALSE
	setmetatile 7, 6, 0xF5, FALSE
	setmetatile 8, 6, 0xF6, FALSE
	setmetatile 9, 6, 0xF7, FALSE
	setmetatile 10, 6, 0xF8, FALSE
	setmetatile 11, 6, 0xF9, FALSE
	setmetatile 12, 6, 0xFA, FALSE
	setmetatile 13, 6, 0xFB, FALSE
	setmetatile 9, 7, 0xFC, FALSE
	setmetatile 10, 7, 0xFD, FALSE
	setmetatile 11, 7, 0xFE, FALSE
	setmetatile 9, 8, 0xFF, FALSE
	setmetatile 10, 8, 0x100, FALSE
	setmetatile 11, 8, 0x101, FALSE
	setmetatile 9, 9, 0x102, FALSE
	setmetatile 10, 9, 0x103, FALSE
	setmetatile 11, 9, 0x104, FALSE
	setmetatile 10, 10, 0x105, FALSE
	setmetatile 11, 10, 0x106, FALSE
	special DrawWholeMapView
	return

HelixOpening_Movement_Sea_CameraRise:
	walk_up
	walk_up
	walk_up
	walk_up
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

HelixOpening_Movement_Sea_CameraBack:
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
	walk_faster_down
	step_end

HelixOpening_Text_YearsAgo:
	.string "Years ago…\p"
	.string "On a lonely island, far out in\n"
	.string "the Azura Sea…$"

HelixOpening_Text_Smoke:
	.string "Before the smoke had cleared,\n"
	.string "someone came for it.$"
