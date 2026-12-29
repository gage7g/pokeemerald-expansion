TidemarkTown_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_Gym_OnTransition
	.byte 0

@ Brooks is out on the beach until you find him at the north cove on Route 1.
TidemarkTown_Gym_OnTransition:
	setflag FLAG_HIDE_GYM_BROOKS
	goto_if_unset FLAG_TALKED_BROOKS_COVE, TidemarkTown_Gym_EventScript_End
	clearflag FLAG_HIDE_GYM_BROOKS
TidemarkTown_Gym_EventScript_End:
	end

TidemarkTown_Gym_EventScript_Luis::
	trainerbattle_single TRAINER_SWIMMER_MALE_LUIS, TidemarkTown_Gym_Text_LuisIntro, TidemarkTown_Gym_Text_LuisDefeat
	msgbox TidemarkTown_Gym_Text_LuisPost, MSGBOX_AUTOCLOSE
	end

TidemarkTown_Gym_EventScript_Diana::
	trainerbattle_single TRAINER_PICNICKER_DIANA, TidemarkTown_Gym_Text_DianaIntro, TidemarkTown_Gym_Text_DianaDefeat
	msgbox TidemarkTown_Gym_Text_DianaPost, MSGBOX_AUTOCLOSE
	end

TidemarkTown_Gym_Text_LuisIntro:
	.string "Splash! The tide brought you\n"
	.string "right to me!$"

TidemarkTown_Gym_Text_LuisDefeat:
	.string "Washed out…$"

TidemarkTown_Gym_Text_LuisPost:
	.string "BROOKS trains out in the waves\n"
	.string "every morning. He's tough!$"

TidemarkTown_Gym_Text_DianaIntro:
	.string "This dock is my lookout spot.\n"
	.string "Nobody gets by without a battle!$"

TidemarkTown_Gym_Text_DianaDefeat:
	.string "You made a big splash!$"

TidemarkTown_Gym_Text_DianaPost:
	.string "ELECTRIC and GRASS moves are\n"
	.string "great against BROOKS's team.$"

TidemarkTown_Gym_EventScript_GymGuy::
	goto_if_set FLAG_BADGE01_GET, TidemarkTown_Gym_EventScript_GymGuyWon
	goto_if_set FLAG_TALKED_BROOKS_COVE, TidemarkTown_Gym_EventScript_GymGuyBack
	msgbox TidemarkTown_Gym_Text_GymGuy, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_GymGuyBack::
	msgbox TidemarkTown_Gym_Text_GymGuyBack, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_GymGuyWon::
	msgbox TidemarkTown_Gym_Text_GymGuyWon, MSGBOX_NPC
	end

TidemarkTown_Gym_EventScript_Brooks::
	call TideQuest_EventScript_BrooksReward	@ tide quests
	trainerbattle_single TRAINER_LEADER_BROOKS, TidemarkTown_Gym_Text_BrooksIntro, TidemarkTown_Gym_Text_BrooksDefeat, TidemarkTown_Gym_EventScript_DefeatedBrooks, NO_MUSIC
	goto_if_unset FLAG_GOT_TM_FROM_BROOKS, TidemarkTown_Gym_EventScript_GiveTM
	msgbox TidemarkTown_Gym_Text_BrooksPostBattle
	release
	end

TidemarkTown_Gym_EventScript_DefeatedBrooks::
	setflag FLAG_BADGE01_GET
	message TidemarkTown_Gym_Text_ReceivedBadge
	waitmessage
	playfanfare MUS_OBTAIN_BADGE
	waitfanfare
	goto TidemarkTown_Gym_EventScript_GiveTM
	end

TidemarkTown_Gym_EventScript_GiveTM::
	msgbox TidemarkTown_Gym_Text_TakeThis
	checkitemspace ITEM_TM_WATER_PULSE
	goto_if_eq VAR_RESULT, FALSE, TidemarkTown_Gym_EventScript_NoRoom
	giveitem ITEM_TM_WATER_PULSE
	setflag FLAG_GOT_TM_FROM_BROOKS
	msgbox TidemarkTown_Gym_Text_ExplainTM
	release
	end

TidemarkTown_Gym_EventScript_NoRoom::
	msgbox TidemarkTown_Gym_Text_NoRoom
	release
	end

TidemarkTown_Gym_EventScript_Statue::
	goto_if_set FLAG_BADGE01_GET, TidemarkTown_Gym_EventScript_StatueWon
	msgbox TidemarkTown_Gym_Text_Statue, MSGBOX_SIGN
	end

TidemarkTown_Gym_EventScript_StatueWon::
	msgbox TidemarkTown_Gym_Text_StatueWon, MSGBOX_SIGN
	end

TidemarkTown_Gym_Text_GymGuy:
	.string "Hey, champ in the making!\p"
	.string "Sorry, BROOKS isn't here right now.\n"
	.string "He ran out to help PYUKUMUKU that\l"
	.string "washed up on the beaches.\p"
	.string "Try the cove at the north end of\n"
	.string "ROUTE 1. He'll battle you after!$"

TidemarkTown_Gym_Text_GymGuyBack:
	.string "BROOKS is back! His WATER POKéMON\n"
	.string "love the rain he brings with him.\p"
	.string "ELECTRIC and GRASS moves will help.\n"
	.string "Watch out, his LANTURN can't be\l"
	.string "hurt by ELECTRIC moves!$"

TidemarkTown_Gym_Text_GymGuyWon:
	.string "You beat BROOKS! That was awesome!$"

TidemarkTown_Gym_Text_BrooksIntro:
	.string "BROOKS: Hey, little buddy! Thanks\n"
	.string "for helping me with those PYUKUMUKU.\p"
	.string "But don't think I'll go easy on you.\n"
	.string "The tide's coming in, and it's\l"
	.string "bringing the rain with it!$"

TidemarkTown_Gym_Text_BrooksDefeat:
	.string "Whoa! You really grew up, huh?\p"
	.string "Here. You earned the TIDE BADGE.$"

TidemarkTown_Gym_Text_ReceivedBadge:
	.string "{PLAYER} received the TIDE BADGE\n"
	.string "from BROOKS!$"

TidemarkTown_Gym_Text_TakeThis:
	.string "BROOKS: And take this too.\n"
	.string "A gift from your big bro!$"

TidemarkTown_Gym_Text_ExplainTM:
	.string "That's WATER PULSE. It hits hard,\n"
	.string "and it can confuse the target.\p"
	.string "Go see the world out there, kid.\n"
	.string "The ferry's waiting for you!$"

TidemarkTown_Gym_Text_NoRoom:
	.string "Your bag's full! Come back later.$"

TidemarkTown_Gym_Text_BrooksPostBattle:
	.string "BROOKS: The other islands are tough.\n"
	.string "Make me proud out there!$"

TidemarkTown_Gym_Text_Statue:
	.string "TIDEMARK POKéMON GYM\n"
	.string "LEADER: BROOKS$"

TidemarkTown_Gym_Text_StatueWon:
	.string "TIDEMARK POKéMON GYM\n"
	.string "LEADER: BROOKS\p"
	.string "WINNING TRAINERS: {PLAYER}$"

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_BrooksReward::
	getqueststate QUEST_LIFEGUARD_DRILL
	goto_if_ne VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_BrooksRewardNo
	lock
	faceplayer
	goto TideQuest_EventScript_DrillReward

TideQuest_EventScript_BrooksRewardNo::
	return

TideQuest_EventScript_DrillReward::
	msgbox TideQuest_Text_DrillRewardThanks
	giveitem ITEM_MYSTIC_WATER, 1
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_DrillRewardFull
	completequest QUEST_LIFEGUARD_DRILL
	closemessage
	msgbox TideQuest_Text_DrillRewardDone
	closemessage
	return

TideQuest_EventScript_DrillRewardFull::
	questready QUEST_LIFEGUARD_DRILL
	msgbox TideQuest_Text_DrillRewardFull
	closemessage
	return

TideQuest_Text_DrillRewardThanks:
	.string "BROOKS: You beat all three of my\n"
	.string "lifeguards? No way!\p"
	.string "A promise is a promise, kid.$"

TideQuest_Text_DrillRewardDone:
	.string "It makes WATER moves stronger. I\n"
	.string "wore one when I was your size.$"

TideQuest_Text_DrillRewardFull:
	.string "BROOKS: Whoa, your BAG is full!\n"
	.string "I will hold on to your prize.$"

@ --- end of tide quests ---
