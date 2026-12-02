CloudRidge_MapScripts::
	.byte 0

CloudRidge_EventScript_TownSign::
	msgbox CloudRidge_Text_TownSign, MSGBOX_SIGN
	end

CloudRidge_Text_TownSign:
	.string "CLOUD RIDGE\n"
	.string "The town above the clouds.$"

CloudRidge_EventScript_GymSign::
	msgbox CloudRidge_Text_GymSign, MSGBOX_SIGN
	end

CloudRidge_Text_GymSign:
	.string "CLOUD RIDGE POKéMON GYM\n"
	.string "LEADER: TOBIAS\l"
	.string "Still mind, strong fist!$"

CloudRidge_EventScript_Elder::
	msgbox CloudRidge_Text_Elder, MSGBOX_NPC
	end

CloudRidge_Text_Elder:
	.string "On clear days you can see every\n"
	.string "island from up here.\p"
	.string "Long ago LUGIA flew over this\n"
	.string "ridge to drive back the storm.$"

CloudRidge_EventScript_Student::
	msgbox CloudRidge_Text_Student, MSGBOX_NPC
	end

CloudRidge_Text_Student:
	.string "Hyah! TOBIAS says to train the\n"
	.string "mind before the body!$"

CloudRidge_EventScript_Girl::
	msgbox CloudRidge_Text_Girl, MSGBOX_NPC
	end

CloudRidge_Text_Girl:
	.string "The fog rolls in every morning.\n"
	.string "It's like living in the sky!$"

