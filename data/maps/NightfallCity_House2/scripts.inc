NightfallCity_House2_MapScripts::
	.byte 0

NightfallCity_House2_EventScript_Person::
	msgbox NightfallCity_House2_Text_Person, MSGBOX_NPC
	end

NightfallCity_House2_Text_Person:
	.string "I turn the lamp off at nine and\n"
	.string "listen at the floor.\p"
	.string "Some nights there's a radio\n"
	.string "humming under the dock.$"

@ --- noxlight rooms ---
NightfallCity_House2_EventScript_NoxNoibat::
	lock
	faceplayer
	playmoncry SPECIES_NOIBAT, CRY_MODE_NORMAL
	msgbox NightfallCity_House2_Text_NoxNoibat
	waitmoncry
	release
	end

NightfallCity_House2_Text_NoxNoibat:
	.string "NOIBAT turns both ears to the\n"
	.string "floor and holds very still.$"

NightfallCity_House2_EventScript_NoxRadio::
	msgbox NightfallCity_House2_Text_NoxRadio, MSGBOX_SIGN
	end

NightfallCity_House2_Text_NoxRadio:
	.string "Static… static… then a voice.\p"
	.string "“…the tide is coming in. Say\n"
	.string "again, the tide is coming in…”\p"
	.string "Static.$"
