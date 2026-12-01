DuskmurkTown_Harbor_MapScripts::
	.byte 0

DuskmurkTown_Harbor_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 2
	goto SH_EventScript_Ferry
