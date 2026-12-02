LumaraCity_MapScripts::
	.byte 0

LumaraCity_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 5
	goto SH_EventScript_Ferry

LumaraCity_EventScript_CitySign::
	msgbox LumaraCity_Text_CitySign, MSGBOX_SIGN
	end

LumaraCity_Text_CitySign:
	.string "LUMARA CITY\n"
	.string "The bright heart of MAREA.$"

LumaraCity_EventScript_RoadSign::
	msgbox LumaraCity_Text_RoadSign, MSGBOX_SIGN
	end

LumaraCity_Text_RoadSign:
	.string "VICTORY ROAD\n"
	.string "Closed for repairs.$"

LumaraCity_EventScript_GymSign::
	msgbox LumaraCity_Text_GymSign, MSGBOX_SIGN
	end

LumaraCity_Text_GymSign:
	.string "LUMARA CITY POKéMON GYM\n"
	.string "LEADER: ROYCE\l"
	.string "The current that never stops!$"

LumaraCity_EventScript_TowerGuard::
	msgbox LumaraCity_Text_TowerGuard, MSGBOX_NPC
	end

LumaraCity_Text_TowerGuard:
	.string "This is HELIX CORPORATION's\n"
	.string "head office. Staff only!\p"
	.string "The shinies we sell? The best\n"
	.string "in all of MAREA. Ha ha!$"

LumaraCity_EventScript_RoadGuard::
	msgbox LumaraCity_Text_RoadGuard, MSGBOX_NPC
	end

LumaraCity_Text_RoadGuard:
	.string "Whoa there! VICTORY ROAD is\n"
	.string "closed. Rocks keep falling.\p"
	.string "Come back when you have all\n"
	.string "eight badges. Maybe.$"

LumaraCity_EventScript_Gentleman::
	msgbox LumaraCity_Text_Gentleman, MSGBOX_NPC
	end

LumaraCity_Text_Gentleman:
	.string "HELIX built that tower in one\n"
	.string "year. Their shiny business is\l"
	.string "booming.\p"
	.string "Everyone in town works for\n"
	.string "them now, one way or another.$"

LumaraCity_EventScript_Woman::
	msgbox LumaraCity_Text_Woman, MSGBOX_NPC
	end

LumaraCity_Text_Woman:
	.string "The ferry leaves from the pier\n"
	.string "on the beach. It goes to every\l"
	.string "island!$"

LumaraCity_EventScript_Kid::
	msgbox LumaraCity_Text_Kid, MSGBOX_NPC
	end

LumaraCity_Text_Kid:
	.string "ROYCE's gym is full of sparks!\n"
	.string "My hair stood straight up!$"

