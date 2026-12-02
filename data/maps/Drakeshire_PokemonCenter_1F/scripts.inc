Drakeshire_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Drakeshire_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

Drakeshire_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_FUCHSIA_CITY
	end

Drakeshire_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end
