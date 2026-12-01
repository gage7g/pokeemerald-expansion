GlaciaCity_Harbor_MapScripts::
	.byte 0

GlaciaCity_Harbor_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 3
	goto SH_EventScript_Ferry
