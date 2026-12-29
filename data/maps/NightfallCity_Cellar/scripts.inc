NightfallCity_Cellar_MapScripts::
	.byte 0

NightfallCity_Cellar_EventScript_Banner::
	msgbox NightfallCity_Cellar_Text_Banner, MSGBOX_SIGN
	end

NightfallCity_Cellar_Text_Banner:
	.string "A silver-winged banner hangs\n"
	.string "over the waves.\p"
	.string "“The tide always comes back.”$"

NightfallCity_Cellar_EventScript_Map::
	msgbox NightfallCity_Cellar_Text_Map, MSGBOX_SIGN
	end

NightfallCity_Cellar_Text_Map:
	.string "A map of MAREA, full of pins.\p"
	.string "Red string leads from the dock\n"
	.string "to a volcano island.$"

NightfallCity_Cellar_EventScript_Detective::
	msgbox NightfallCity_Cellar_Text_Detective, MSGBOX_NPC
	end

NightfallCity_Cellar_Text_Detective:
	.string "I hand in my HELIX reports by\n"
	.string "day. By night I work here.\p"
	.string "We need the CHAMPION and every\n"
	.string "GYM LEADER with us before we\l"
	.string "move on their island.$"

NightfallCity_Cellar_EventScript_Keeper::
	msgbox NightfallCity_Cellar_Text_Keeper, MSGBOX_NPC
	end

NightfallCity_Cellar_Text_Keeper:
	.string "You found us! Good. HELIX\n"
	.string "never looks down.\p"
	.string "We hide people who ran away\n"
	.string "from the labs.$"

NightfallCity_Cellar_EventScript_Rester::
	msgbox NightfallCity_Cellar_Text_Rester, MSGBOX_NPC
	end

NightfallCity_Cellar_Text_Rester:
	.string "Real sleep. In a real bed.\n"
	.string "I'd almost forgotten.$"

NightfallCity_Cellar_EventScript_Scout::
	msgbox NightfallCity_Cellar_Text_Scout, MSGBOX_NPC
	end

NightfallCity_Cellar_Text_Scout:
	.string "Somebody pays for all of this.\n"
	.string "Food, beds, boats, everything.\p"
	.string "They never give a name. They\n"
	.string "just say “Find the island.”$"

NightfallCity_Cellar_EventScript_Radio::
	lock
	faceplayer
	goto_if_set FLAG_NIGHTFALL_RADIO_DONE, NightfallCity_Cellar_EventScript_RadioAfter
	goto_if_set FLAG_NIGHTFALL_FOUND_RADIO_PART, NightfallCity_Cellar_EventScript_RadioThanks
	msgbox NightfallCity_Cellar_Text_RadioAsk
	release
	end

NightfallCity_Cellar_EventScript_RadioThanks::
	msgbox NightfallCity_Cellar_Text_RadioThanks
	giveitem ITEM_ASSAULT_VEST
	goto_if_eq VAR_RESULT, FALSE, NightfallCity_Cellar_EventScript_RadioNoRoom
	setflag FLAG_NIGHTFALL_RADIO_DONE
	msgbox NightfallCity_Cellar_Text_RadioAfter
	release
	end

NightfallCity_Cellar_EventScript_RadioNoRoom::
	msgbox NightfallCity_Cellar_Text_RadioNoRoom
	release
	end

NightfallCity_Cellar_EventScript_RadioAfter::
	msgbox NightfallCity_Cellar_Text_RadioAfter
	release
	end

NightfallCity_Cellar_Text_RadioAsk:
	.string "This radio reaches every\n"
	.string "island, if I had a crystal.\p"
	.string "HELIX took ours. The grunt who\n"
	.string "did it walked off along the\l"
	.string "dock, by the bollards.$"

NightfallCity_Cellar_Text_RadioThanks:
	.string "Our RADIO CRYSTAL! Listen…\n"
	.string "there! Voices from TIDEMARK!\p"
	.string "Take this. We sewed it down\n"
	.string "here, one stitch a night.$"

NightfallCity_Cellar_Text_RadioNoRoom:
	.string "Your BAG is full. Make some\n"
	.string "room and come back.$"

NightfallCity_Cellar_Text_RadioAfter:
	.string "TIDEMARK, GLOAMREACH, everyone\n"
	.string "is still out there.\p"
	.string "We're not alone anymore.$"

