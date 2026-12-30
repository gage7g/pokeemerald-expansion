TidemarkLighthouse_3F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, TidemarkLighthouse_3F_EventScript_OnLoad
	.byte 0

TidemarkLighthouse_3F_EventScript_OnLoad::
	call_if_set FLAG_0x0AF, TidemarkLighthouse_3F_EventScript_Light
	end

TidemarkLighthouse_3F_EventScript_Light::
	setmetatile 5, 3, 0x296, 1
	setmetatile 6, 3, 0x297, 1
	setmetatile 7, 3, 0x298, 1
	setmetatile 5, 4, 0x299, 1
	setmetatile 6, 4, 0x29A, 1
	setmetatile 7, 4, 0x29B, 1
	setmetatile 5, 5, 0x29C, 1
	setmetatile 6, 5, 0x29D, 1
	setmetatile 7, 5, 0x29E, 1
	setmetatile 5, 6, 0x29F, 1
	setmetatile 6, 6, 0x2A0, 1
	setmetatile 7, 6, 0x2A1, 1
	return

TidemarkLighthouse_3F_EventScript_Marina::
	lock
	faceplayer
	goto_if_set FLAG_0x0AF, TidemarkLighthouse_3F_EventScript_MarinaLit
	getqueststate QUEST_LIGHTHOUSE_KEEPER
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TidemarkLighthouse_3F_EventScript_MarinaLens
	msgbox TidemarkLighthouse_3F_Text_Marina
	release
	end

TidemarkLighthouse_3F_EventScript_MarinaLit::
	msgbox TidemarkLighthouse_3F_Text_MarinaLit
	release
	end

TidemarkLighthouse_3F_EventScript_MarinaLens::
	msgbox TidemarkLighthouse_3F_Text_MarinaLens
	checkitemspace ITEM_DAMP_ROCK
	goto_if_eq VAR_RESULT, FALSE, TidemarkLighthouse_3F_EventScript_MarinaFull
	closemessage
	fadescreen FADE_TO_BLACK
	playse SE_CLICK
	delay 40
	playse SE_CLICK
	delay 30
	setflag FLAG_0x0AF
	call TidemarkLighthouse_3F_EventScript_Light
	special DrawWholeMapView
	fadescreen FADE_FROM_BLACK
	playse SE_SWITCH
	delay 40
	msgbox TidemarkLighthouse_3F_Text_MarinaTurn
	closemessage
	delay 30
	playmoncry SPECIES_LUGIA, CRY_MODE_NORMAL
	waitmoncry
	delay 20
	msgbox TidemarkLighthouse_3F_Text_MarinaHeard
	giveitem ITEM_DAMP_ROCK
	msgbox TidemarkLighthouse_3F_Text_MarinaGift
	release
	end

TidemarkLighthouse_3F_EventScript_MarinaFull::
	msgbox TidemarkLighthouse_3F_Text_MarinaFull
	release
	end

TidemarkLighthouse_3F_EventScript_Lamp::
	lockall
	goto_if_set FLAG_0x0AF, TidemarkLighthouse_3F_EventScript_LampLit
	msgbox TidemarkLighthouse_3F_Text_LampDark
	releaseall
	end

TidemarkLighthouse_3F_EventScript_LampLit::
	msgbox TidemarkLighthouse_3F_Text_LampLit
	releaseall
	end

TidemarkLighthouse_3F_EventScript_Window::
	msgbox TidemarkLighthouse_3F_Text_Window, MSGBOX_SIGN
	end

TidemarkLighthouse_3F_Text_Window:
	.string "You can see all of TIDEMARK ISLE\n"
	.string "from up here.\p"
	.string "Far out, the water is so deep it\n"
	.string "looks black.$"

TidemarkLighthouse_3F_Text_Marina:
	.string "Hi! I'm MARINA. I keep the light.\n"
	.string "Or I would, if we had one.\p"
	.string "The storm broke the lens in three.\n"
	.string "GRANDPA is looking for the pieces.\l"
	.string "He's down in TIDEMARK.\p"
	.string "Could you help him? He won't say\n"
	.string "it, but his knees are bad.$"

TidemarkLighthouse_3F_Text_MarinaLens:
	.string "GRANDPA sent the lens up! You found\n"
	.string "all three pieces? You?\p"
	.string "Nobody lights a lamp like this\n"
	.string "alone. Come here. Hold that side.\p"
	.string "Ready? One… two…$"

TidemarkLighthouse_3F_Text_MarinaTurn:
	.string "MARINA: It works! Look how far out\n"
	.string "it goes…$"

TidemarkLighthouse_3F_Text_MarinaHeard:
	.string "…Did you hear that?\p"
	.string "It came from under the water. It\n"
	.string "sounded… happy.\p"
	.string "GRANDPA always said something out\n"
	.string "there watches for our light.\p"
	.string "Here. This washed up on the night\n"
	.string "of the storm. It never gets dry.$"

TidemarkLighthouse_3F_Text_MarinaGift:
	.string "If the sea ever sounds angry, come\n"
	.string "up here and make sure the lamp is\l"
	.string "still burning. Promise?$"

TidemarkLighthouse_3F_Text_MarinaLit:
	.string "Every night at sunset, I wind the\n"
	.string "lamp and say good night to the sea.\p"
	.string "Some nights it answers.$"

TidemarkLighthouse_3F_Text_MarinaFull:
	.string "Oh, wait, your BAG is full! I want\n"
	.string "to give you something for this.\p"
	.string "Make some room first. We'll light\n"
	.string "it together.$"

TidemarkLighthouse_3F_Text_LampDark:
	.string "The great lamp. There is an empty\n"
	.string "ring where the lens should be.$"

TidemarkLighthouse_3F_Text_LampLit:
	.string "The great lamp. It's warm, and it\n"
	.string "hums a little.$"

