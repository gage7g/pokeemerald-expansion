OldVictoryRoad_Champion_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, OldVictoryRoad_Champion_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, OldVictoryRoad_Champion_OnFrame
	.byte 0

OldVictoryRoad_Champion_OnFrame:
	map_script_2 VAR_SH_FINALE, SHF_ST_GENESECT, SHA_OldChampion_EventScript_GenesectAgain
	map_script_2 VAR_SH_FINALE, SHF_ST_OLD_ROAD, SHA_OldChampion_EventScript_Octavian
	.2byte 0

OldVictoryRoad_Champion_OnTransition:
	call SHA_OldChampion_Setup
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
	.string "The pod of G-649. The glass broke\n"
	.string "from the inside.$"

OldVictoryRoad_Champion_EventScript_Machine::
	msgbox OldVictoryRoad_Champion_Text_Machine, MSGBOX_SIGN
	end

OldVictoryRoad_Champion_Text_Machine:
	.string "PROJECT G-649. Paint: finished.\n"
	.string "Mind: it still says no.$"
