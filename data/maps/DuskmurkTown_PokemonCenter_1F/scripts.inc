DuskmurkTown_PokemonCenter_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, DuskmurkTown_PokemonCenter_1F_OnTransition
	map_script MAP_SCRIPT_ON_RESUME, CableClub_OnResume
	.byte 0

DuskmurkTown_PokemonCenter_1F_OnTransition:
	setrespawn HEAL_LOCATION_VIRIDIAN_CITY
	end

DuskmurkTown_PokemonCenter_1F_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end
