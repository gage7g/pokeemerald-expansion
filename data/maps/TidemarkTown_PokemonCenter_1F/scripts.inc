TidemarkTown_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

TidemarkTown_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_PALLET_TOWN
	end

TidemarkTown_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

TidemarkTown_PokemonCenter_1F_EventScript_Sailor::
	msgbox TidemarkTown_PokemonCenter_1F_Text_Sailor, MSGBOX_NPC
	end

TidemarkTown_PokemonCenter_1F_Text_Sailor:
	.string "Each island out there is wildly\n"
	.string "different. Snow, desert, swamp…\p"
	.string "And they say the biggest land of\n"
	.string "all is in the middle of the sea.$"
