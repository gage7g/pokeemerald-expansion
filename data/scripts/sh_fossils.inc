@ Shining Helix: the bone digger in Professor Almond's lab wakes up any fossil (placed by dev_scripts/gen4/polish.py).
@ Takes the first fossil found in the BAG. The fossil only leaves the BAG when there is room for the POKeMON.
.macro sh_fossil item:req, species:req
	setvar VAR_0x8008, \item
	setvar VAR_0x8009, \species
	checkitem \item
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_FossilAsk
.endm

SH_EventScript_FossilDigger::
	lock
	faceplayer
	sh_fossil ITEM_OLD_AMBER, SPECIES_AERODACTYL
	sh_fossil ITEM_HELIX_FOSSIL, SPECIES_OMANYTE
	sh_fossil ITEM_DOME_FOSSIL, SPECIES_KABUTO
	sh_fossil ITEM_ROOT_FOSSIL, SPECIES_LILEEP
	sh_fossil ITEM_CLAW_FOSSIL, SPECIES_ANORITH
	sh_fossil ITEM_ARMOR_FOSSIL, SPECIES_SHIELDON
	sh_fossil ITEM_SKULL_FOSSIL, SPECIES_CRANIDOS
	sh_fossil ITEM_COVER_FOSSIL, SPECIES_TIRTOUGA
	sh_fossil ITEM_PLUME_FOSSIL, SPECIES_ARCHEN
	sh_fossil ITEM_JAW_FOSSIL, SPECIES_TYRUNT
	sh_fossil ITEM_SAIL_FOSSIL, SPECIES_AMAURA
	msgbox SH_Text_FossilNone
	release
	end

SH_EventScript_FossilAsk::
	bufferitemname STR_VAR_2, VAR_0x8008
	msgbox SH_Text_FossilAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FossilNo
	msgbox SH_Text_FossilStart
	closemessage
	fadescreen FADE_TO_BLACK
	playse SE_M_DETECT
	delay 40
	playse SE_M_HEAL_BELL
	delay 60
	fadescreen FADE_FROM_BLACK
	givemon VAR_0x8009, 20
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, SH_EventScript_FossilNoRoom
	copyvar VAR_TEMP_2, VAR_RESULT
	copyvar VAR_TEMP_1, VAR_0x8009	@ the PC message names this species
	removeitem VAR_0x8008
	bufferspeciesname STR_VAR_1, VAR_0x8009
	playmoncry VAR_0x8009, CRY_MODE_NORMAL
	msgbox SH_Text_FossilAwake
	waitmoncry
	playfanfare MUS_LEVEL_UP
	message SH_Text_FossilGot
	waitmessage
	waitfanfare
	msgbox gText_NicknameThisPokemon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FossilNamed
	goto_if_eq VAR_TEMP_2, MON_GIVEN_TO_PC, SH_EventScript_FossilNamePC
	call Common_EventScript_GetGiftMonPartySlot
	call Common_EventScript_NameReceivedPartyMon
	goto SH_EventScript_FossilNamed

SH_EventScript_FossilNamePC::
	call Common_EventScript_NameReceivedBoxMon
SH_EventScript_FossilNamed::
	call_if_eq VAR_TEMP_2, MON_GIVEN_TO_PC, Common_EventScript_TransferredToPC
	msgbox SH_Text_FossilBye
	release
	end

SH_EventScript_FossilNo::
	msgbox SH_Text_FossilNo
	release
	end

SH_EventScript_FossilNoRoom::
	msgbox SH_Text_FossilNoRoom
	release
	end

SH_Text_FossilNone:
	.string "I dug up bones for forty years.\n"
	.string "Now I wake them up, right here!\p"
	.string "Bring me a fossil, or a piece of\n"
	.string "OLD AMBER. HOLLOWED CANYON is full\l"
	.string "of old things.\p"
	.string "HELIX wakes them to sell them.\n"
	.string "I only want to say hello.$"

SH_Text_FossilAsk:
	.string "Hold on. Is that a real\n"
	.string "{STR_VAR_2} in your BAG?\p"
	.string "Something is asleep in there. The\n"
	.string "machine over there can wake it.\p"
	.string "Shall we try?$"

SH_Text_FossilStart:
	.string "Stand back. This thing hums.$"

SH_Text_FossilAwake:
	.string "Good morning, little one!\n"
	.string "You slept very, very long.$"

SH_Text_FossilGot:
	.string "{PLAYER} received {STR_VAR_1}!$"

SH_Text_FossilBye:
	.string "Be patient with it. The world has\n"
	.string "changed a lot since breakfast.$"

SH_Text_FossilNo:
	.string "It has waited for ages. It can\n"
	.string "wait a little more.$"

SH_Text_FossilNoRoom:
	.string "You have no room for it, not even\n"
	.string "in your PC! Keep it for now.$"
