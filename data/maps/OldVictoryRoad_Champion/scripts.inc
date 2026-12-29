OldVictoryRoad_Champion_MapScripts::
	.byte 0

@ ===== HOOKS (not scripted yet): the HELIX remnants and the synthetic shiny Genesect =====
@ Room for people: admins at (7, 12) (9, 11) (13, 11) (15, 12), the BOSS at (11, 10), Genesect at (11, 7).
@ Flags kept for it: FLAG_HIDE_OLD_VICTORY_HELIX, FLAG_HIDE_OLD_VICTORY_GENESECT, FLAG_OLD_VICTORY_SCENE_DONE.
@ Hide flags are not set anywhere yet: set them in the scene that needs them.

OldVictoryRoad_Champion_EventScript_HookEnter:: @ HOOK: runs once per visit when the player steps on row 17
	setvar VAR_TEMP_1, 1
	@ TODO finale: goto_if_set FLAG_OLD_VICTORY_SCENE_DONE, ... then the HELIX scene
	end

OldVictoryRoad_Champion_EventScript_HookHelixRemnants:: @ HOOK: Codon, Gene, Locus, Vector, then Octavian (double battles)
	end

OldVictoryRoad_Champion_EventScript_HookGenesect:: @ HOOK: synthetic shiny Genesect (faints, then is caught)
	end

OldVictoryRoad_Champion_EventScript_Throne::
	msgbox OldVictoryRoad_Champion_Text_Throne, MSGBOX_SIGN
	end

OldVictoryRoad_Champion_Text_Throne:
	.string "The seat of the first champions.\n"
	.string "The dust on it is thick.$"

OldVictoryRoad_Champion_EventScript_Pod::
	msgbox OldVictoryRoad_Champion_Text_Pod, MSGBOX_SIGN
	end

OldVictoryRoad_Champion_Text_Pod:
	.string "The pod is open. The glass broke\n"
	.string "from the inside.$"

OldVictoryRoad_Champion_EventScript_Machine::
	msgbox OldVictoryRoad_Champion_Text_Machine, MSGBOX_SIGN
	end

OldVictoryRoad_Champion_Text_Machine:
	.string "PROJECT G-649. Paint: finished.\n"
	.string "Mind: it still says no.$"
