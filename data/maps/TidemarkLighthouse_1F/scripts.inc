TidemarkLighthouse_1F_MapScripts::
	.byte 0

TidemarkLighthouse_1F_EventScript_Sailor::
	lock
	faceplayer
	goto_if_set FLAG_0x0AF, TidemarkLighthouse_1F_EventScript_SailorLit
	msgbox TidemarkLighthouse_1F_Text_Sailor
	release
	end

TidemarkLighthouse_1F_EventScript_SailorLit::
	msgbox TidemarkLighthouse_1F_Text_SailorLit
	release
	end

TidemarkLighthouse_1F_EventScript_Wingull::
	lock
	faceplayer
	playmoncry SPECIES_WINGULL, CRY_MODE_NORMAL
	msgbox TidemarkLighthouse_1F_Text_Wingull
	waitmoncry
	release
	end

TidemarkLighthouse_1F_Text_Sailor:
	.string "I sailed home by this light for\n"
	.string "thirty years.\p"
	.string "Last month I nearly hit the rocks.\n"
	.string "The lamp up there is still dark.\p"
	.string "The keeper is on the top floor. She\n"
	.string "could use some good news.$"

TidemarkLighthouse_1F_Text_SailorLit:
	.string "Look at that! I saw the light from\n"
	.string "the far side of the bay.\p"
	.string "I put my boat back in the water\n"
	.string "this morning.$"

TidemarkLighthouse_1F_Text_Wingull:
	.string "WINGULL is guarding a sandwich.\n"
	.string "It's not its sandwich.$"

TidemarkLighthouse_1F_EventScript_Chart::
	msgbox TidemarkLighthouse_1F_Text_Chart, MSGBOX_SIGN
	end

TidemarkLighthouse_1F_Text_Chart:
	.string "An old sea chart of MAREA.\p"
	.string "Someone drew a great silver bird\n"
	.string "over the deepest water, and wrote:\l"
	.string "“It sleeps here.”$"

