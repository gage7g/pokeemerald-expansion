DuneScar_Harbor_MapScripts::
	.byte 0

DuneScar_Harbor_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 4
	goto SH_EventScript_Ferry
