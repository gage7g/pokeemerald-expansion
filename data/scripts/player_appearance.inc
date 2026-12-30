@ Shining Helix: character customization. Changes show on your character right away.
@ Outfits: Classic (Red/Leaf look), Traveler (Brendan/May look), Islander, Explorer, Night runner.
EventScript_CharacterCustomization::
	lockall
EventScript_CharacterCustomizationMenu::
	callnative PlayerAppearance_BufferSummary
	message EventScript_Text_LookSummary
	waitmessage
	dynmultichoice 0, 0, TRUE, 6, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_LookOutfit, EventScript_Text_LookSkin, EventScript_Text_LookHair, EventScript_Text_LookMain, EventScript_Text_LookAccent, EventScript_Text_LookDone
	switch VAR_RESULT
	case 0, EventScript_CharacterCustomizationOutfit
	case 1, EventScript_CharacterCustomizationSkin
	case 2, EventScript_CharacterCustomizationHair
	case 3, EventScript_CharacterCustomizationMain
	case 4, EventScript_CharacterCustomizationAccent
	closemessage
	releaseall
	return

EventScript_CharacterCustomizationOutfit::
	setvar VAR_0x8004, 0
	goto EventScript_CharacterCustomizationPick

@ VAR_0x8004 = enum PlayerLookPart (include/player_appearance.h)
EventScript_CharacterCustomizationSkin::
	setvar VAR_0x8004, 1
	goto EventScript_CharacterCustomizationPick

EventScript_CharacterCustomizationHair::
	setvar VAR_0x8004, 4
	goto EventScript_CharacterCustomizationPick

EventScript_CharacterCustomizationMain::
	setvar VAR_0x8004, 2
	goto EventScript_CharacterCustomizationPick

EventScript_CharacterCustomizationAccent::
	setvar VAR_0x8004, 3
EventScript_CharacterCustomizationPick::
	message EventScript_Text_LookPick
	waitmessage
	callnative PlayerAppearance_PushChoices
	dynmultistack 0, 0, FALSE, 6, FALSE, VAR_0x8005, DYN_MULTICHOICE_CB_PLAYER_LOOK
	callnative PlayerAppearance_SetChoice
	goto EventScript_CharacterCustomizationMenu

@ The stylist in every Pokemon Center (dev_scripts/player_appearance/stylists.py)
EventScript_Stylist::
	lock
	faceplayer
	msgbox EventScript_Text_StylistHello, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, EventScript_StylistBye
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterDown
	waitmovement LOCALID_PLAYER
	call EventScript_CharacterCustomization
	lock
	msgbox EventScript_Text_StylistDone, MSGBOX_DEFAULT
	release
	end

EventScript_StylistBye::
	msgbox EventScript_Text_StylistBye, MSGBOX_DEFAULT
	release
	end

EventScript_Text_StylistHello:
	.string "Hi! I'm a traveling stylist.\n"
	.string "Want a new look? It's free!$"

EventScript_Text_StylistDone:
	.string "Wow! That really suits you.\n"
	.string "Come back any time!$"

EventScript_Text_StylistBye:
	.string "You look great already!$"

EventScript_Text_LookSummary:
	.string "{STR_VAR_1}: {STR_VAR_2}\n"
	.string "Clothes: {STR_VAR_3}$"

EventScript_Text_LookOutfit:
	.string "Change outfit$"

EventScript_Text_LookSkin:
	.string "Skin tone$"

EventScript_Text_LookHair:
	.string "Hair color$"

EventScript_Text_LookMain:
	.string "Main color$"

EventScript_Text_LookAccent:
	.string "Accent color$"

EventScript_Text_LookDone:
	.string "Done$"

EventScript_Text_LookPick:
	.string "Scroll to try them on.\n"
	.string "Press A to pick.$"
