TidemarkTown_Gym_MapScripts::
	.byte 0

TidemarkTown_Gym_EventScript_GymGuy::
	msgbox TidemarkTown_Gym_Text_GymGuy, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_Statue::
	msgbox TidemarkTown_Gym_Text_Statue, MSGBOX_SIGN
	end

TidemarkTown_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "Sorry, BROOKS isn't here right now.\n"
	.string "He ran out to help PYUKUMUKU that\l"
	.string "washed up on the beaches.\p"
	.string "Find him out there, and he'll give\n"
	.string "you a battle!$"

TidemarkTown_Gym_Text_Statue:
	.string "TIDEMARK POKéMON GYM\n"
	.string "LEADER: BROOKS$"
