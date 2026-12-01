@ Shining Helix opening cutscene, clip 2: Helix's scientists find that micro-doses of Deoxys's DNA plus
@ radiation rewrite a Pokemon's colors: the first synthetic shiny. Then you start the game in your room.
@ The red-haired scientist (left) is a young Apollo, the future gym 4 leader. He stays unnamed here (a secret for later).
HelixOpening_Lab_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixOpening_Lab_OnTransition
	map_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, HelixOpening_Lab_OnWarp
	map_script MAP_SCRIPT_ON_FRAME_TABLE, HelixOpening_Lab_OnFrame
	.byte 0

HelixOpening_Lab_OnTransition:
	setflag FLAG_TEMP_1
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
	delay 30
	msgbox HelixOpening_Text_Scientist1, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_LabGene1, MSGBOX_DEFAULT
	closemessage
	playse SE_THUNDER
	fadescreenspeed FADE_TO_WHITE, 2
	removeobject LOCALID_OPENING_NIDORINO
	clearflag FLAG_TEMP_1
	addobject LOCALID_OPENING_NIDORINO_SHINY
	setvar VAR_0x8004, LOCALID_OPENING_NIDORINO_SHINY
	setvar VAR_0x8005, SPECIES_NIDORINO
	callnative Script_MakeObjectSynthetic
	fadescreenspeed FADE_FROM_WHITE, 2
	waitse
	playse SE_SHINY
	playmoncry SPECIES_NIDORINO, CRY_MODE_NORMAL
	waitmoncry
	msgbox HelixOpening_Text_Scientist2, MSGBOX_DEFAULT
	msgbox HelixOpening_Text_LabGene2, MSGBOX_DEFAULT
	applymovement LOCALID_OPENING_LAB_CODON, HelixOpening_Movement_CodonWalk
	waitmovement 0
	msgbox HelixOpening_Text_LabCodon1, MSGBOX_DEFAULT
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

HelixOpening_Movement_CodonWalk:
	walk_left
	walk_left
	face_left
	step_end

HelixOpening_Text_Scientist1:
	.string "SCIENTIST: The micro-dose is ready.\n"
	.string "Deoxys DNA, with the radiation pulse.$"

HelixOpening_Text_LabGene1:
	.string "GENE: Run it.$"

HelixOpening_Text_Scientist2:
	.string "SCIENTIST: Its colors… they changed!\p"
	.string "The DNA rewrote its pigment.\n"
	.string "It's a shiny Pokémon! Instantly!$"

HelixOpening_Text_LabGene2:
	.string "GENE: Collectors on every island will\n"
	.string "pay a fortune for these.$"

HelixOpening_Text_LabCodon1:
	.string "CODON: Then this is where Helix\n"
	.string "begins.$"

HelixOpening_Text_Title:
	.string "POKéMON SHINING HELIX$"
