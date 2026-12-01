GlaciaCity_MapScripts::
	.byte 0

GlaciaCity_EventScript_CitySign::
	msgbox GlaciaCity_Text_CitySign, MSGBOX_SIGN
	end

GlaciaCity_EventScript_GymSign::
	msgbox GlaciaCity_Text_GymSign, MSGBOX_SIGN
	end

GlaciaCity_EventScript_OldMan::
	msgbox GlaciaCity_Text_OldMan, MSGBOX_NPC
	end

GlaciaCity_EventScript_Girl::
	msgbox GlaciaCity_Text_Girl, MSGBOX_NPC
	end

GlaciaCity_EventScript_Sailor::
	msgbox GlaciaCity_Text_Sailor, MSGBOX_NPC
	end

GlaciaCity_EventScript_Hiker::
	msgbox GlaciaCity_Text_Hiker, MSGBOX_NPC
	end

GlaciaCity_Text_CitySign:
	.string "GLACIA CITY\n"
	.string "Where the snow never melts.$"

GlaciaCity_Text_GymSign:
	.string "GLACIA CITY POKéMON GYM\n"
	.string "LEADER: GIDEON\l"
	.string "The frost that never breaks!$"

GlaciaCity_Text_OldMan:
	.string "The ponds here froze over a\n"
	.string "hundred years ago and never thawed.\p"
	.string "Folks say LUGIA's song keeps\n"
	.string "the cold away from our homes.$"

GlaciaCity_Text_Girl:
	.string "GIDEON trains out on the frozen\n"
	.string "ponds every single morning!$"

GlaciaCity_Text_Sailor:
	.string "Brr! The ferry's warm inside the\n"
	.string "harbor building. Come on in!$"

GlaciaCity_Text_Hiker:
	.string "FROSTBITE ROUTE is up ahead.\p"
	.string "I saw people in white coats\n"
	.string "hauling crates into the cavern…$"
