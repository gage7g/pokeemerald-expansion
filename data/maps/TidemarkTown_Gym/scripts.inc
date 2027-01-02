TidemarkTown_Gym_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, TidemarkTown_Gym_OnLoad	@ gym room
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
	.string "Your BAG's full! Come back later.$"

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

@ --- gym room (dev_scripts/gen4/gyms.py) ---
TidemarkTown_Gym_OnLoad:
	call_if_eq VAR_TEMP_1, 1, TidemarkTown_Gym_EventScript_Set_raft1_1
	call_if_eq VAR_TEMP_2, 1, TidemarkTown_Gym_EventScript_Set_raft2_1
	end

TidemarkTown_Gym_EventScript_Set_raft1_0::
	setmetatile 4, 19, 0x135, 1
	setmetatile 5, 19, 0x136, 0
	setmetatile 6, 19, 0x137, 0
	setmetatile 7, 19, 0x138, 1
	setmetatile 15, 19, 0x13B, 1
	setmetatile 16, 19, 0x084, 1
	setmetatile 17, 19, 0x09A, 1
	setmetatile 18, 19, 0x13C, 1
	setmetatile 4, 20, 0x141, 1
	setmetatile 5, 20, 0x142, 0
	setmetatile 6, 20, 0x143, 0
	setmetatile 7, 20, 0x144, 1
	setmetatile 15, 20, 0x14C, 1
	setmetatile 16, 20, 0x14D, 1
	setmetatile 17, 20, 0x14E, 1
	setmetatile 18, 20, 0x141, 1
	setmetatile 4, 21, 0x154, 1
	setmetatile 5, 21, 0x155, 0
	setmetatile 6, 21, 0x156, 0
	setmetatile 7, 21, 0x157, 1
	setmetatile 15, 21, 0x0C8, 1
	setmetatile 16, 21, 0x0BB, 1
	setmetatile 17, 21, 0x15C, 1
	setmetatile 18, 21, 0x15D, 1
	setmetatile 4, 22, 0x162, 1
	setmetatile 5, 22, 0x163, 0
	setmetatile 6, 22, 0x164, 0
	setmetatile 7, 22, 0x165, 1
	setmetatile 15, 22, 0x0D9, 0
	setmetatile 16, 22, 0x0D0, 0
	setmetatile 17, 22, 0x168, 0
	setmetatile 18, 22, 0x169, 1
	return

TidemarkTown_Gym_EventScript_Set_raft1_1::
	setmetatile 4, 19, 0x1A1, 1
	setmetatile 5, 19, 0x1A2, 1
	setmetatile 6, 19, 0x084, 1
	setmetatile 7, 19, 0x085, 1
	setmetatile 15, 19, 0x1A3, 1
	setmetatile 16, 19, 0x1A4, 0
	setmetatile 17, 19, 0x1A5, 0
	setmetatile 18, 19, 0x1A6, 1
	setmetatile 4, 20, 0x141, 1
	setmetatile 5, 20, 0x1A7, 1
	setmetatile 6, 20, 0x14D, 1
	setmetatile 7, 20, 0x1A8, 1
	setmetatile 15, 20, 0x1A9, 1
	setmetatile 16, 20, 0x1AA, 0
	setmetatile 17, 20, 0x1AB, 0
	setmetatile 18, 20, 0x1AC, 1
	setmetatile 4, 21, 0x15D, 1
	setmetatile 5, 21, 0x1AD, 1
	setmetatile 6, 21, 0x1AE, 1
	setmetatile 7, 21, 0x1AF, 1
	setmetatile 15, 21, 0x1B0, 1
	setmetatile 16, 21, 0x1B1, 0
	setmetatile 17, 21, 0x1B2, 0
	setmetatile 18, 21, 0x1B3, 1
	setmetatile 4, 22, 0x169, 1
	setmetatile 5, 22, 0x1B4, 0
	setmetatile 6, 22, 0x0F9, 0
	setmetatile 7, 22, 0x1B5, 1
	setmetatile 15, 22, 0x1B6, 0
	setmetatile 16, 22, 0x1B7, 0
	setmetatile 17, 22, 0x1B8, 0
	setmetatile 18, 22, 0x1B9, 1
	return

TidemarkTown_Gym_EventScript_Set_raft2_0::
	setmetatile 7, 15, 0x067, 0
	setmetatile 8, 15, 0x068, 1
	setmetatile 9, 15, 0x100, 1
	setmetatile 10, 15, 0x101, 0
	setmetatile 7, 16, 0x110, 1
	setmetatile 8, 16, 0x078, 1
	setmetatile 9, 16, 0x111, 1
	setmetatile 10, 16, 0x112, 1
	setmetatile 12, 17, 0x121, 1
	setmetatile 13, 17, 0x122, 0
	setmetatile 14, 17, 0x123, 0
	setmetatile 15, 17, 0x124, 0
	setmetatile 12, 18, 0x12C, 1
	setmetatile 13, 18, 0x12D, 1
	setmetatile 14, 18, 0x12E, 1
	setmetatile 15, 18, 0x12F, 1
	return

TidemarkTown_Gym_EventScript_Set_raft2_1::
	setmetatile 7, 15, 0x1BA, 0
	setmetatile 8, 15, 0x1BB, 0
	setmetatile 9, 15, 0x1BC, 0
	setmetatile 10, 15, 0x1BD, 0
	setmetatile 7, 16, 0x1BE, 1
	setmetatile 8, 16, 0x1BF, 1
	setmetatile 9, 16, 0x1C0, 1
	setmetatile 10, 16, 0x1C1, 1
	setmetatile 12, 17, 0x120, 1
	setmetatile 13, 17, 0x1C2, 1
	setmetatile 14, 17, 0x16C, 1
	setmetatile 15, 17, 0x1C3, 0
	setmetatile 12, 18, 0x088, 1
	setmetatile 13, 18, 0x1C4, 1
	setmetatile 14, 18, 0x1C5, 1
	setmetatile 15, 18, 0x1C6, 1
	return

TidemarkTown_Gym_EventScript_Crank1::
	lockall
	playse SE_PIN
	goto_if_eq VAR_TEMP_1, 1, TidemarkTown_Gym_EventScript_Crank1Back
	msgbox TidemarkTown_Gym_Text_Crank1Out, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_1, 1
	call TidemarkTown_Gym_EventScript_Set_raft1_1
	goto TidemarkTown_Gym_EventScript_RaftMoved
	end

TidemarkTown_Gym_EventScript_Crank1Back::
	msgbox TidemarkTown_Gym_Text_Crank1Back, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_1, 0
	call TidemarkTown_Gym_EventScript_Set_raft1_0
	goto TidemarkTown_Gym_EventScript_RaftMoved
	end

TidemarkTown_Gym_Text_Crank1Out:
	.string "You turn the wheel…\p"
	.string "The big raft floats to the east\n"
	.string "bank!$"

TidemarkTown_Gym_Text_Crank1Back:
	.string "You turn the wheel…\p"
	.string "The big raft floats to the west\n"
	.string "bank!$"

TidemarkTown_Gym_EventScript_Crank2::
	lockall
	playse SE_PIN
	goto_if_eq VAR_TEMP_2, 1, TidemarkTown_Gym_EventScript_Crank2Back
	msgbox TidemarkTown_Gym_Text_Crank2Out, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_2, 1
	call TidemarkTown_Gym_EventScript_Set_raft2_1
	goto TidemarkTown_Gym_EventScript_RaftMoved
	end

TidemarkTown_Gym_EventScript_Crank2Back::
	msgbox TidemarkTown_Gym_Text_Crank2Back, MSGBOX_DEFAULT
	closemessage
	setvar VAR_TEMP_2, 0
	call TidemarkTown_Gym_EventScript_Set_raft2_0
	goto TidemarkTown_Gym_EventScript_RaftMoved
	end

TidemarkTown_Gym_Text_Crank2Out:
	.string "You turn the wheel…\p"
	.string "Out on the water, the small raft\n"
	.string "swings over to the pier!$"

TidemarkTown_Gym_Text_Crank2Back:
	.string "You turn the wheel…\p"
	.string "The small raft comes back to this\n"
	.string "side of the water.$"

TidemarkTown_Gym_EventScript_RaftMoved::
	special DrawWholeMapView
	playse SE_PUDDLE
	waitse
	releaseall
	end
@ --- end of gym room ---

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
