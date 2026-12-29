LumaraCity_Gym_MapScripts::
	.byte 0

LumaraCity_Gym_EventScript_Dalton::
	trainerbattle_single TRAINER_JUGGLER_DALTON, LumaraCity_Gym_Text_DaltonIntro, LumaraCity_Gym_Text_DaltonDefeat
	msgbox LumaraCity_Gym_Text_DaltonPost, MSGBOX_AUTOCLOSE
	end

LumaraCity_Gym_Text_DaltonIntro:
	.string "Bzzt! You walked right into\n"
	.string "my circuit!$"

LumaraCity_Gym_Text_DaltonDefeat:
	.string "Overloaded…$"

LumaraCity_Gym_Text_DaltonPost:
	.string "The coils go back and forth.\n"
	.string "Follow the gaps.$"

LumaraCity_Gym_EventScript_Braxton::
	trainerbattle_single TRAINER_ENGINEER_BRAXTON, LumaraCity_Gym_Text_BraxtonIntro, LumaraCity_Gym_Text_BraxtonDefeat
	msgbox LumaraCity_Gym_Text_BraxtonPost, MSGBOX_AUTOCLOSE
	end

LumaraCity_Gym_Text_BraxtonIntro:
	.string "I wired this whole gym myself!$"

LumaraCity_Gym_Text_BraxtonDefeat:
	.string "My wiring failed!$"

LumaraCity_Gym_Text_BraxtonPost:
	.string "GROUND types shrug off\n"
	.string "ROYCE's shocks.$"

LumaraCity_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE05_GET, LumaraCity_Gym_EventScript_GymGuyWon
	msgbox LumaraCity_Gym_Text_GymGuy, MSGBOX_NPC
	end

LumaraCity_Gym_EventScript_GymGuyWon::
	msgbox LumaraCity_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

LumaraCity_Gym_EventScript_Leader::
	trainerbattle_single TRAINER_LEADER_ROYCE, LumaraCity_Gym_Text_LeaderIntro, LumaraCity_Gym_Text_LeaderDefeat, LumaraCity_Gym_EventScript_Defeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_ROYCE, LumaraCity_Gym_EventScript_GiveTM
	call SH_EventScript_GiveHmSurf	@ quest book
	msgbox LumaraCity_Gym_Text_LeaderPost
	release
	end

LumaraCity_Gym_EventScript_Defeated::
	setflag FLAG_BADGE05_GET
	message LumaraCity_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto LumaraCity_Gym_EventScript_GiveTM

LumaraCity_Gym_EventScript_GiveTM::
	msgbox LumaraCity_Gym_Text_TakeThis
	checkitemspace ITEM_TM_SHOCK_WAVE
	goto_if_eq VAR_RESULT, FALSE, LumaraCity_Gym_EventScript_NoRoom
	giveitem ITEM_TM_SHOCK_WAVE
	setflag FLAG_GOT_TM_FROM_ROYCE
	msgbox LumaraCity_Gym_Text_ExplainTM
	call SH_EventScript_GiveHmSurf	@ quest book
	release
	end

LumaraCity_Gym_EventScript_NoRoom::
	msgbox LumaraCity_Gym_Text_NoRoom
	release
	end

LumaraCity_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "ROYCE fights with ELECTRIC\n"
	.string "TERRAIN up the whole battle.\p"
	.string "GROUND types are your best\n"
	.string "bet. They don't mind shocks!$"

LumaraCity_Gym_Text_GymGuyWon:
	.string "You stopped the current!$"

LumaraCity_Gym_Text_LeaderIntro:
	.string "ROYCE: You feel that? The air\n"
	.string "hums in here!\p"
	.string "My POKéMON never stop moving.\n"
	.string "Try to keep up!$"

LumaraCity_Gym_Text_LeaderDefeat:
	.string "ROYCE: Whoa! You short-circuited\n"
	.string "my whole team!\p"
	.string "Here, the SPARK BADGE!$"

LumaraCity_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the SPARK BADGE\n"
	.string "from ROYCE!$"

LumaraCity_Gym_Text_TakeThis:
	.string "ROYCE: Take this, too.$"

LumaraCity_Gym_Text_ExplainTM:
	.string "SHOCK WAVE never misses.\n"
	.string "Handy, right?$"

LumaraCity_Gym_Text_NoRoom:
	.string "Your BAG is full. Come back later.$"

LumaraCity_Gym_Text_LeaderPost:
	.string "ROYCE: Keep your eyes on that\n"
	.string "tower, kid. Something's off.$"
