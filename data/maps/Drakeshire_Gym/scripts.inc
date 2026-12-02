Drakeshire_Gym_MapScripts::
	.byte 0

Drakeshire_Gym_EventScript_Phil::
	trainerbattle_single TRAINER_TAMER_PHIL, Drakeshire_Gym_Text_PhilIntro, Drakeshire_Gym_Text_PhilDefeat
	msgbox Drakeshire_Gym_Text_PhilPost, MSGBOX_AUTOCLOSE
	end

Drakeshire_Gym_Text_PhilIntro:
	.string "The clan's dragons answer only\n"
	.string "to the worthy!$"

Drakeshire_Gym_Text_PhilDefeat:
	.string "You're worthy, I guess.$"

Drakeshire_Gym_Text_PhilPost:
	.string "ICE and FAIRY moves are a\n"
	.string "dragon's worst fear.$"

Drakeshire_Gym_EventScript_Edgar::
	trainerbattle_single TRAINER_TAMER_EDGAR, Drakeshire_Gym_Text_EdgarIntro, Drakeshire_Gym_Text_EdgarDefeat
	msgbox Drakeshire_Gym_Text_EdgarPost, MSGBOX_AUTOCLOSE
	end

Drakeshire_Gym_Text_EdgarIntro:
	.string "Feel the dragon's fire!$"

Drakeshire_Gym_Text_EdgarDefeat:
	.string "Burnt out…$"

Drakeshire_Gym_Text_EdgarPost:
	.string "VENESSA's ace can MEGA EVOLVE.\n"
	.string "Be ready.$"

Drakeshire_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE07_GET, Drakeshire_Gym_EventScript_GymGuyWon
	msgbox Drakeshire_Gym_Text_GymGuy, MSGBOX_NPC
	end

Drakeshire_Gym_EventScript_GymGuyWon::
	msgbox Drakeshire_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

Drakeshire_Gym_EventScript_Leader::
	trainerbattle_single TRAINER_LEADER_VENESSA, Drakeshire_Gym_Text_LeaderIntro, Drakeshire_Gym_Text_LeaderDefeat, Drakeshire_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_VENESSA, Drakeshire_Gym_EventScript_GiveTM
	msgbox Drakeshire_Gym_Text_LeaderPost
	release
	end

Drakeshire_Gym_EventScript_Defeated::
	setflag FLAG_BADGE07_GET
	message Drakeshire_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_RG_OBTAIN_BADGE
	waitfanfare
	goto Drakeshire_Gym_EventScript_GiveTM

Drakeshire_Gym_EventScript_GiveTM::
	msgbox Drakeshire_Gym_Text_TakeThis
	checkitemspace ITEM_TM_DRAGON_CLAW
	goto_if_eq VAR_RESULT, FALSE, Drakeshire_Gym_EventScript_NoRoom
	giveitem ITEM_TM_DRAGON_CLAW
	setflag FLAG_GOT_TM_FROM_VENESSA
	msgbox Drakeshire_Gym_Text_ExplainTM
	release
	end

Drakeshire_Gym_EventScript_NoRoom::
	msgbox Drakeshire_Gym_Text_NoRoom
	release
	end

Drakeshire_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "VENESSA's dragons hit hard and\n"
	.string "fast. Bring ICE and FAIRY moves!$"

Drakeshire_Gym_Text_GymGuyWon:
	.string "A real dragon tamer!$"

Drakeshire_Gym_Text_LeaderIntro:
	.string "VENESSA: I am VENESSA, heir of the\n"
	.string "dragon clan.\p"
	.string "Only those my dragons respect\n"
	.string "may pass. Prove yourself!$"

Drakeshire_Gym_Text_LeaderDefeat:
	.string "VENESSA: …My dragons bow to you.\p"
	.string "Take the DRAKE BADGE, with\n"
	.string "the clan's respect.$"

Drakeshire_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the DRAKE BADGE\n"
	.string "from VENESSA!$"

Drakeshire_Gym_Text_TakeThis:
	.string "VENESSA: Take this, too.$"

Drakeshire_Gym_Text_ExplainTM:
	.string "DRAGON CLAW slashes with\n"
	.string "a dragon's full power.$"

Drakeshire_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

Drakeshire_Gym_Text_LeaderPost:
	.string "VENESSA: If HELIX comes for our\n"
	.string "dragons again, I'll be ready.\l"
	.string "I hope you will be too.$"
