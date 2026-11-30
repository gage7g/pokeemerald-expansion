@ Shining Helix: character customization. Changes show on your character right away.
@ Outfit 1 = cap and jacket (Red/Leaf look), Outfit 2 = bandana (Brendan/May look).
EventScript_CharacterCustomization::
	lockall
EventScript_CharacterCustomizationMenu::
	callnative PlayerAppearance_BufferSummary
	message EventScript_Text_LookSummary
	waitmessage
	dynmultichoice 0, 0, TRUE, 5, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_LookOutfit, EventScript_Text_LookSkin, EventScript_Text_LookMain, EventScript_Text_LookAccent, EventScript_Text_LookDone
	switch VAR_RESULT
	case 0, EventScript_CharacterCustomizationOutfit
	case 1, EventScript_CharacterCustomizationSkin
	case 2, EventScript_CharacterCustomizationMain
	case 3, EventScript_CharacterCustomizationAccent
	closemessage
	releaseall
	return

EventScript_CharacterCustomizationOutfit::
	setvar VAR_0x8004, 0
	callnative PlayerAppearance_Cycle
	goto EventScript_CharacterCustomizationMenu

EventScript_CharacterCustomizationSkin::
	setvar VAR_0x8004, 1
	callnative PlayerAppearance_Cycle
	goto EventScript_CharacterCustomizationMenu

EventScript_CharacterCustomizationMain::
	setvar VAR_0x8004, 2
	goto EventScript_CharacterCustomizationColor

EventScript_CharacterCustomizationAccent::
	setvar VAR_0x8004, 3
EventScript_CharacterCustomizationColor::
	message EventScript_Text_LookPickColor
	waitmessage
	callnative PlayerAppearance_PushColorChoices
	dynmultistack 0, 0, FALSE, 5, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	goto_if_eq VAR_RESULT, MULTI_B_PRESSED, EventScript_CharacterCustomizationMenu
	callnative PlayerAppearance_SetChoice
	goto EventScript_CharacterCustomizationMenu

EventScript_Text_LookSummary:
	.string "{STR_VAR_1}, skin {STR_VAR_2}\n"
	.string "Clothes: {STR_VAR_3}$"

EventScript_Text_LookOutfit:
	.string "Change outfit$"

EventScript_Text_LookSkin:
	.string "Skin tone$"

EventScript_Text_LookMain:
	.string "Main color$"

EventScript_Text_LookAccent:
	.string "Accent color$"

EventScript_Text_LookDone:
	.string "Done$"

EventScript_Text_LookPickColor:
	.string "Pick a color.$"
