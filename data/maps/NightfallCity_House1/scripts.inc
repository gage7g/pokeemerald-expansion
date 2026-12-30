NightfallCity_House1_MapScripts::
	.byte 0

NightfallCity_House1_EventScript_Person::
	msgbox NightfallCity_House1_Text_Person, MSGBOX_NPC
	end

NightfallCity_House1_Text_Person:
	.string "HELIX buys up every house on\n"
	.string "this street.\p"
	.string "My grandson works nights at\n"
	.string "the dock. He forgot his own\l"
	.string "birthday.$"

@ --- noxlight rooms ---
NightfallCity_House1_EventScript_NoxBuyer::
	msgbox NightfallCity_House1_Text_NoxBuyer, MSGBOX_NPC
	end

NightfallCity_House1_Text_NoxBuyer:
	.string "HELIX offers a fair price for\n"
	.string "this flat. More than fair.\p"
	.string "All she has to do is sign. I\n"
	.string "have been here since breakfast.\p"
	.string "…She keeps giving me soup.\n"
	.string "It's very good soup.$"

NightfallCity_House1_EventScript_NoxPhoto::
	msgbox NightfallCity_House1_Text_NoxPhoto, MSGBOX_SIGN
	end

NightfallCity_House1_Text_NoxPhoto:
	.string "A photo of a boy in a dock\n"
	.string "worker's cap.\p"
	.string "“To GRANNY. Home by six!”\n"
	.string "The dates stop two years ago.$"

NightfallCity_House1_EventScript_NoxBoxes::
	msgbox NightfallCity_House1_Text_NoxBoxes, MSGBOX_SIGN
	end

NightfallCity_House1_Text_NoxBoxes:
	.string "Moving boxes with a HELIX logo.\p"
	.string "Somebody has filled them with\n"
	.string "soup cans and taped them shut.$"
