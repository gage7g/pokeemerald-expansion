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

@ --- gen4 additions ---
GlaciaCity_EventScript_Lamplighter::
	msgbox GlaciaCity_Text_Lamplighter, MSGBOX_NPC
	end

GlaciaCity_Text_Lamplighter:
	.string "I light every blue lamp in GLACIA\n"
	.string "before the sun goes down.\p"
	.string "Forty lamps, no ladder.\n"
	.string "My GALLADE is very tall.$"

GlaciaCity_EventScript_Fisher::
	msgbox GlaciaCity_Text_Fisher, MSGBOX_NPC
	end

GlaciaCity_Text_Fisher:
	.string "The MAGIKARP freeze solid out\n"
	.string "here in winter. In spring they\l"
	.string "swim off like nothing happened.$"

GlaciaCity_EventScript_Dockworker::
	msgbox GlaciaCity_Text_Dockworker, MSGBOX_NPC
	end

GlaciaCity_Text_Dockworker:
	.string "Those HELIX crates came in on the\n"
	.string "night ferry, a dozen at a time.\p"
	.string "They were cold as ice, and one\n"
	.string "of them was scratching back.$"

GlaciaCity_EventScript_Kid::
	msgbox GlaciaCity_Text_Kid, MSGBOX_NPC
	end

GlaciaCity_Text_Kid:
	.string "I'm building a snow SNORLAX!\n"
	.string "It will be done when I'm grown up.$"

GlaciaCity_EventScript_Woman::
	msgbox GlaciaCity_Text_Woman, MSGBOX_NPC
	end

GlaciaCity_Text_Woman:
	.string "The terraces keep the snow from\n"
	.string "sliding into our kitchens.\p"
	.string "Hop off the ledges if you are\n"
	.string "in a hurry. Everyone does!$"

GlaciaCity_EventScript_Man::
	msgbox GlaciaCity_Text_Man, MSGBOX_NPC
	end

GlaciaCity_Text_Man:
	.string "There is an old pine blocking the\n"
	.string "trail on the east bank.\p"
	.string "A POKéMON that knows CUT could\n"
	.string "get through.$"

GlaciaCity_EventScript_LockedGym::
	msgbox GlaciaCity_Text_LockedGym, MSGBOX_SIGN
	end

GlaciaCity_Text_LockedGym:
	.string "GIDEON's house. A note says:\n"
	.string "“I am at the GYM. Dress warm.”$"

GlaciaCity_EventScript_LockedBank::
	msgbox GlaciaCity_Text_LockedBank, MSGBOX_SIGN
	end

GlaciaCity_Text_LockedBank:
	.string "It's locked. A HELIX CORPORATION\n"
	.string "offer is nailed to the door.\p"
	.string "Someone wrote NO across it.$"

GlaciaCity_EventScript_ItemGrove::
	finditem ITEM_RARE_CANDY
	end
