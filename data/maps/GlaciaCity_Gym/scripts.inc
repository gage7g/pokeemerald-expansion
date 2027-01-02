GlaciaCity_Gym_MapScripts::
	.byte 0

GlaciaCity_Gym_EventScript_Tamia::
	trainerbattle_single TRAINER_BEAUTY_TAMIA, GlaciaCity_Gym_Text_TamiaIntro, GlaciaCity_Gym_Text_TamiaDefeat
	msgbox GlaciaCity_Gym_Text_TamiaPost, MSGBOX_AUTOCLOSE
	end

GlaciaCity_Gym_EventScript_Franklin::
	trainerbattle_single TRAINER_HIKER_FRANKLIN, GlaciaCity_Gym_Text_FranklinIntro, GlaciaCity_Gym_Text_FranklinDefeat
	msgbox GlaciaCity_Gym_Text_FranklinPost, MSGBOX_AUTOCLOSE
	end

GlaciaCity_Gym_EventScript_Lori::
	trainerbattle_single TRAINER_BEAUTY_LORI, GlaciaCity_Gym_Text_LoriIntro, GlaciaCity_Gym_Text_LoriDefeat
	msgbox GlaciaCity_Gym_Text_LoriPost, MSGBOX_AUTOCLOSE
	end

GlaciaCity_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE03_GET, GlaciaCity_Gym_EventScript_GymGuyWon
	msgbox GlaciaCity_Gym_Text_GymGuy, MSGBOX_NPC
	end

GlaciaCity_Gym_EventScript_GymGuyWon::
	msgbox GlaciaCity_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

GlaciaCity_Gym_EventScript_Gideon::
	trainerbattle_single TRAINER_LEADER_GIDEON, GlaciaCity_Gym_Text_GideonIntro, GlaciaCity_Gym_Text_GideonDefeat, GlaciaCity_Gym_EventScript_DefeatedGideon, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_GIDEON, GlaciaCity_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmFly	@ quest book
	msgbox GlaciaCity_Gym_Text_GideonPost
	release
	end

GlaciaCity_Gym_EventScript_DefeatedGideon::
	setflag FLAG_BADGE03_GET
	message GlaciaCity_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto GlaciaCity_Gym_EventScript_GiveTM

GlaciaCity_Gym_EventScript_GiveTM::
	msgbox GlaciaCity_Gym_Text_TakeThis
	checkitemspace ITEM_TM_HAIL
	goto_if_eq VAR_RESULT, FALSE, GlaciaCity_Gym_EventScript_NoRoom
	giveitem ITEM_TM_HAIL
	setflag FLAG_GOT_TM_FROM_GIDEON
	msgbox GlaciaCity_Gym_Text_ExplainTM
	call SH_EventScript_GiveHmFly	@ quest book
	release
	end

GlaciaCity_Gym_EventScript_NoRoom::
	msgbox GlaciaCity_Gym_Text_NoRoom
	release
	end

GlaciaCity_Gym_Text_TamiaIntro:
	.string "The cold makes my POKéMON sharp.\n"
	.string "Can you keep up?$"

GlaciaCity_Gym_Text_TamiaDefeat:
	.string "I'm frozen stiff…$"

GlaciaCity_Gym_Text_TamiaPost:
	.string "The bushes go around and around.\n"
	.string "Look for the gaps!$"

GlaciaCity_Gym_Text_FranklinIntro:
	.string "I climbed every peak on FRISKHOLD.\n"
	.string "This garden is nothing!$"

GlaciaCity_Gym_Text_FranklinDefeat:
	.string "Slipped on the ice!$"

GlaciaCity_Gym_Text_FranklinPost:
	.string "FIRE and FIGHTING moves melt\n"
	.string "right through GIDEON's ice.$"

GlaciaCity_Gym_Text_LoriIntro:
	.string "You made it to the inner ring?\n"
	.string "Then you face me first!$"

GlaciaCity_Gym_Text_LoriDefeat:
	.string "Thawed out…$"

GlaciaCity_Gym_Text_LoriPost:
	.string "GIDEON is waiting on the snow.\n"
	.string "Good luck. You'll need it.$"

GlaciaCity_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "GIDEON battles in falling SNOW. It\n"
	.string "makes his ICE types much tougher!\p"
	.string "FIRE, FIGHTING, ROCK and STEEL\n"
	.string "hit his team hard!$"

GlaciaCity_Gym_Text_GymGuyWon:
	.string "You broke through the frost!$"

GlaciaCity_Gym_Text_GideonIntro:
	.string "GIDEON: Cold is honest. It shows\n"
	.string "every crack in a trainer.\p"
	.string "Let's see what cracks you have!$"

GlaciaCity_Gym_Text_GideonDefeat:
	.string "…Your fire burns true.\p"
	.string "Take the FROST BADGE.$"

GlaciaCity_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the FROST BADGE\n"
	.string "from GIDEON!$"

GlaciaCity_Gym_Text_TakeThis:
	.string "GIDEON: Take this as well.$"

GlaciaCity_Gym_Text_ExplainTM:
	.string "That TM is HAIL. It brings a storm\n"
	.string "of ice that hurts all but ICE types.$"

GlaciaCity_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

GlaciaCity_Gym_Text_GideonPost:
	.string "GIDEON: HELIX keeps something in\n"
	.string "FROSTBITE CAVERN. Be careful.$"

@ --- gym room (dev_scripts/gen4/gyms.py) ---
GlaciaCity_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE03_GET, GlaciaCity_Gym_EventScript_StatueWon
	msgbox GlaciaCity_Gym_Text_Statue, MSGBOX_SIGN
	end

GlaciaCity_Gym_EventScript_StatueWon::
	msgbox GlaciaCity_Gym_Text_StatueWon, MSGBOX_SIGN
	end

GlaciaCity_Gym_Text_Statue:
	.string "GLACIA POKéMON GYM\n"
	.string "LEADER: GIDEON$"

GlaciaCity_Gym_Text_StatueWon:
	.string "GLACIA POKéMON GYM\n"
	.string "LEADER: GIDEON\p"
	.string "WINNING TRAINERS: {PLAYER}$"
@ --- end of gym room ---
