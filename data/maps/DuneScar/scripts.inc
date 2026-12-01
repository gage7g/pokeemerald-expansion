DuneScar_MapScripts::
	.byte 0

DuneScar_EventScript_TownSign::
	msgbox DuneScar_Text_TownSign, MSGBOX_SIGN
	end

DuneScar_EventScript_GymSign::
	msgbox DuneScar_Text_GymSign, MSGBOX_SIGN
	end

DuneScar_EventScript_OldWoman::
	msgbox DuneScar_Text_OldWoman, MSGBOX_NPC
	end

DuneScar_EventScript_Kid::
	msgbox DuneScar_Text_Kid, MSGBOX_NPC
	end

DuneScar_EventScript_Sailor::
	msgbox DuneScar_Text_Sailor, MSGBOX_NPC
	end

DuneScar_EventScript_Hiker::
	msgbox DuneScar_Text_Hiker, MSGBOX_NPC
	end

DuneScar_Text_TownSign:
	.string "DUNE SCAR\n"
	.string "The oasis at the edge of the sands.$"

DuneScar_Text_GymSign:
	.string "DUNE SCAR POKéMON GYM\n"
	.string "LEADER: APOLLO\l"
	.string "The scientist of scorching sand!$"

DuneScar_Text_OldWoman:
	.string "This oasis has never dried up,\n"
	.string "not once in a thousand years.\p"
	.string "They say the old AEGIS RUINS\n"
	.string "guard the water somehow.$"

DuneScar_Text_Kid:
	.string "Our GYM is inside the big rock!\n"
	.string "It's so cool in there. And hot!$"

DuneScar_Text_Sailor:
	.string "The ferry's in the harbor. It's\n"
	.string "the only shade on the beach!$"

DuneScar_Text_Hiker:
	.string "The desert's that way. Stay on\n"
	.string "the path or you'll walk in circles.$"
