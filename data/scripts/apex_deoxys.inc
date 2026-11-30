@ Shining Helix: the Apex Deoxys boss fight.
@ Call this in the story right after the Boss is beaten and the champion heals your team.
@ - Apex Deoxys is 10 levels above your level cap, with perfect IVs and full EVs.
@ - Its Apex ability shifts its form by the move it uses (attack move = Attack Forme, priority attack =
@   Speed Forme, status move = Defense Forme) and gives +1 to that form's stats on every shift.
@ - Poke Balls and running are blocked.
@ - Win: its Apex power fades and it becomes a regular shiny Deoxys that joins you (legendary rule:
@   make it faint, then it is caught automatically). VAR_RESULT is TRUE.
@ - Lose: normal whiteout.
EventScript_ApexDeoxysBattle::
	callnative Script_SetApexDeoxysLevels
	setflag FLAG_NO_CATCHING
	setflag FLAG_NO_RUNNING
	playmoncry SPECIES_DEOXYS, CRY_MODE_ENCOUNTER
	waitmoncry
	seteventmon SPECIES_DEOXYS_APEX, 1
	createmon 1, 0, SPECIES_DEOXYS_APEX, VAR_0x8000, nature=NATURE_HASTY, abilityNum=0, hpEv=0, atkEv=252, defEv=0, speedEv=6, spAtkEv=252, spDefEv=0, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_PSYCHO_BOOST, move2=MOVE_SUPERPOWER, move3=MOVE_EXTREME_SPEED, move4=MOVE_RECOVER
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_NO_CATCHING
	clearflag FLAG_NO_RUNNING
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, EventScript_ApexDeoxysWon
	setvar VAR_RESULT, FALSE
	return

EventScript_ApexDeoxysWon::
	callnative Script_SetApexDeoxysLevels
	msgbox EventScript_Text_ApexFades, MSGBOX_DEFAULT
	playmoncry SPECIES_DEOXYS, CRY_MODE_NORMAL
	waitmoncry
	givemon SPECIES_DEOXYS, VAR_0x8001, shinyMode=TRUE
	copyvar VAR_0x8002, VAR_RESULT
	playfanfare MUS_RG_CAUGHT
	msgbox EventScript_Text_DeoxysJoined, MSGBOX_DEFAULT
	waitfanfare
	call_if_eq VAR_0x8002, 1, EventScript_ApexDeoxysSentToPC
	setvar VAR_RESULT, TRUE
	return

EventScript_ApexDeoxysSentToPC::
	msgbox EventScript_Text_DeoxysToPC, MSGBOX_DEFAULT
	return

EventScript_Text_ApexFades:
	.string "The Apex energy drained out of\n"
	.string "Deoxys…\p"
	.string "Its obsidian and gold faded away.\n"
	.string "It became a shiny Deoxys!$"

EventScript_Text_DeoxysJoined:
	.string "{PLAYER} caught the shiny Deoxys!$"

EventScript_Text_DeoxysToPC:
	.string "Your party is full, so Deoxys was\n"
	.string "sent to the PC.$"
