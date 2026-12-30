NightfallCity_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, NightfallCity_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

NightfallCity_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_VERMILION_CITY
	end

NightfallCity_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

@ --- noxlight rooms ---
NightfallCity_PokemonCenter_1F_EventScript_NoxWorker::
	msgbox NightfallCity_PokemonCenter_1F_Text_NoxWorker, MSGBOX_NPC
	end

NightfallCity_PokemonCenter_1F_Text_NoxWorker:
	.string "This is the only door in town\n"
	.string "that HELIX never locks.\p"
	.string "So I come here on my break. I\n"
	.string "just sit and look at the light.$"

NightfallCity_PokemonCenter_1F_EventScript_NoxReporter::
	msgbox NightfallCity_PokemonCenter_1F_Text_NoxReporter, MSGBOX_NPC
	end

NightfallCity_PokemonCenter_1F_Text_NoxReporter:
	.string "I want to print the truth about\n"
	.string "this town.\p"
	.string "Every paper on the mainland\n"
	.string "belongs to HELIX now.\p"
	.string "So I write it on the backs of\n"
	.string "receipts and leave them around.$"
