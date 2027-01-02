@ Shining Helix island ferry. Set VAR_0x8004 to the island you are on, then goto SH_EventScript_Ferry.
SH_EventScript_Ferry::
	msgbox SH_Text_FerryHello
	goto SH_EventScript_FerryAsk1

SH_EventScript_FerryAsk1::
	goto_if_eq VAR_0x8004, 1, SH_EventScript_FerryAsk2
	msgbox SH_Text_FerrySail1, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryAsk2
	msgbox SH_Text_FerryAllAboard
	closemessage
	warp MAP_TIDEMARK_TOWN_HARBOR, 8, 5
	waitstate
	release
	end

SH_EventScript_FerryAsk2::
	goto_if_eq VAR_0x8004, 2, SH_EventScript_FerryAsk3
	goto_if_unset FLAG_BADGE01_GET, SH_EventScript_FerryAsk3
	msgbox SH_Text_FerrySail2, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryAsk3
	msgbox SH_Text_FerryAllAboard
	closemessage
	warp MAP_DUSKMURK_TOWN_HARBOR, 8, 5
	waitstate
	release
	end

SH_EventScript_FerryAsk3::
	goto_if_eq VAR_0x8004, 3, SH_EventScript_FerryAsk4
	goto_if_unset FLAG_BADGE02_GET, SH_EventScript_FerryAsk4
	msgbox SH_Text_FerrySail3, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryAsk4
	msgbox SH_Text_FerryAllAboard
	closemessage
	warp MAP_GLACIA_CITY_HARBOR, 8, 5
	waitstate
	release
	end

SH_EventScript_FerryAsk4::
	goto_if_eq VAR_0x8004, 4, SH_EventScript_FerryAsk5
	goto_if_unset FLAG_BADGE03_GET, SH_EventScript_FerryAsk5
	msgbox SH_Text_FerrySail4, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryAsk5
	msgbox SH_Text_FerryAllAboard
	closemessage
	warp MAP_DUNE_SCAR_HARBOR, 8, 5
	waitstate
	release
	end

SH_EventScript_FerryAsk5::
	goto_if_eq VAR_0x8004, 5, SHF_EventScript_FerryAsk6
	goto_if_unset FLAG_BADGE04_GET, SHF_EventScript_FerryAsk6
	msgbox SH_Text_FerrySail5, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHF_EventScript_FerryAsk6
	msgbox SH_Text_FerryAllAboard
	closemessage
	warp MAP_LUMARA_CITY, 48, 60
	waitstate
	release
	end

SH_EventScript_FerryNone::
	msgbox SH_Text_FerryStay
	release
	end

SH_Text_FerryHello:
	.string "The ferry sails all over MAREA.\n"
	.string "Where are you headed?$"

SH_Text_FerryAllAboard:
	.string "All aboard! Hold on tight!$"

SH_Text_FerryStay:
	.string "Come back anytime.$"

SH_Text_FerrySail1:
	.string "Sail to TIDEMARK ISLE?$"

SH_Text_FerrySail2:
	.string "Sail to GLOAMREACH?$"

SH_Text_FerrySail3:
	.string "Sail to FRISKHOLD?$"

SH_Text_FerrySail4:
	.string "Sail to DUNE SCAR?$"

SH_Text_FerrySail5:
	.string "Sail to LUMARA CITY?$"
