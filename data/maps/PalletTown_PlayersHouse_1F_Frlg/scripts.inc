PalletTown_PlayersHouse_1F_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, PalletTown_PlayersHouse_1F_Frlg_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, PalletTown_PlayersHouse_1F_Frlg_OnFrame
	.byte 0

PalletTown_PlayersHouse_1F_Frlg_OnFrame:
	map_script_2 VAR_SH_FINALE, SHF_ST_HOME, SHA_Home_EventScript_Morning
	.2byte 0

PalletTown_PlayersHouse_1F_Frlg_OnTransition:
	call SHA_Home_Setup
	end

PalletTown_PlayersHouse_1F_EventScript_Mom::
	lock
	faceplayer
	goto_if_set FLAG_BEAT_RIVAL_IN_OAKS_LAB, PalletTown_PlayersHouse_1F_EventScript_MomHeal
	checkplayergender
	call_if_eq VAR_RESULT, MALE, PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouMale
	call_if_eq VAR_RESULT, FEMALE, PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouFemale
	closemessage
	applymovement LOCALID_PLAYERS_HOUSE_1F_MOM, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouMale::
	msgbox PalletTown_PlayersHouse_1F_Text_AllBoysLeaveOakLookingForYou
	return

PalletTown_PlayersHouse_1F_EventScript_MomOakLookingForYouFemale::
	msgbox PalletTown_PlayersHouse_1F_Text_AllGirlsLeaveOakLookingForYou
	return

PalletTown_PlayersHouse_1F_EventScript_MomHeal::
	msgbox PalletTown_PlayersHouse_1F_Text_YouShouldTakeQuickRest
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox PalletTown_PlayersHouse_1F_Text_LookingGreatTakeCare
	call TideQuest_EventScript_Mom	@ tide quests
	release
	end

@ Displays special text if interacted with from side or back (which are normally inaccessible)
PalletTown_PlayersHouse_1F_EventScript_TV::
	lockall
	goto_if_eq VAR_FACING, DIR_NORTH, PalletTown_PlayersHouse_1F_EventScript_TVScreen
	msgbox PalletTown_PlayersHouse_1F_Text_OopsWrongSide
	releaseall
	end

PalletTown_PlayersHouse_1F_EventScript_TVScreen::
	checkplayergender
	call_if_eq VAR_RESULT, MALE, PalletTown_PlayersHouse_1F_EventScript_TVScreenMale
	call_if_eq VAR_RESULT, FEMALE, PalletTown_PlayersHouse_1F_EventScript_TVScreenFemale
	releaseall
	end

PalletTown_PlayersHouse_1F_EventScript_TVScreenMale::
	msgbox PalletTown_PlayersHouse_1F_Text_MovieOnTVFourBoysOnRailroad
	return

PalletTown_PlayersHouse_1F_EventScript_TVScreenFemale::
	msgbox PalletTown_PlayersHouse_1F_Text_MovieOnTVGirlOnBrickRoad
	return

PalletTown_PlayersHouse_1F_Text_AllBoysLeaveOakLookingForYou::
	.string "MOM: …Right.\n"
	.string "All boys leave home someday.\l"
	.string "It said so on TV.\p"
	.string "Oh, yes. PROF. ALMOND was looking\n"
	.string "for you. His lab is in town.$"

PalletTown_PlayersHouse_1F_Text_AllGirlsLeaveOakLookingForYou::
	.string "MOM: …Right.\n"
	.string "All girls dream of traveling.\l"
	.string "It said so on TV.\p"
	.string "Oh, yes. PROF. ALMOND was looking\n"
	.string "for you. His lab is in town.$"

PalletTown_PlayersHouse_1F_Text_YouShouldTakeQuickRest::
	.string "MOM: {PLAYER}!\n"
	.string "You should take a quick rest.$"

PalletTown_PlayersHouse_1F_Text_LookingGreatTakeCare::
	.string "MOM: Oh, good! You and your\n"
	.string "POKéMON are looking great.\l"
	.string "Take care now!$"

PalletTown_PlayersHouse_1F_Text_MovieOnTVFourBoysOnRailroad::
	.string "There's a movie on TV.\n"
	.string "Four boys are walking on railroad\l"
	.string "tracks.\p"
	.string "…I better go, too.$"

PalletTown_PlayersHouse_1F_Text_MovieOnTVGirlOnBrickRoad::
	.string "There's a movie on TV.\n"
	.string "A girl with her hair in pigtails is\l"
	.string "walking up a brick road.\p"
	.string "…I better go, too.$"

PalletTown_PlayersHouse_1F_Text_OopsWrongSide::
	.string "Oops, wrong side…$"

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_Mom::
	getqueststate QUEST_MOMS_PANTRY
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_MomBack
	goto_if_ne VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_MomCheck
	msgbox TideQuest_Text_MomAsk
	startquest QUEST_MOMS_PANTRY
	checkitem ITEM_ORAN_BERRY, 4
	goto_if_eq VAR_RESULT, TRUE, TideQuest_EventScript_MomHave
	return

TideQuest_EventScript_MomBack::
	return

TideQuest_EventScript_MomCheck::
	checkitem ITEM_ORAN_BERRY, 4
	goto_if_eq VAR_RESULT, TRUE, TideQuest_EventScript_MomHave
	goto_if_unset FLAG_TIDE_SKWOVET_ROUTE1, TideQuest_EventScript_MomWait
	goto_if_unset FLAG_TIDE_SKWOVET_WOODS, TideQuest_EventScript_MomWait
	checkitemspace ITEM_SOOTHE_BELL
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_MomFull
	msgbox TideQuest_Text_MomAte
	goto TideQuest_EventScript_MomReward

TideQuest_EventScript_MomWait::
	msgbox TideQuest_Text_MomWait
	return

TideQuest_EventScript_MomHave::
	msgbox TideQuest_Text_MomHave, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TideQuest_EventScript_MomNo
	checkitemspace ITEM_SOOTHE_BELL
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_MomFull
	removeitem ITEM_ORAN_BERRY, 4
	msgbox TideQuest_Text_MomThanks
	goto TideQuest_EventScript_MomReward

TideQuest_EventScript_MomNo::
	msgbox TideQuest_Text_MomNo
	return

TideQuest_EventScript_MomFull::
	msgbox TideQuest_Text_MomFull
	return

TideQuest_EventScript_MomReward::
	completequest QUEST_MOMS_PANTRY
	giveitem ITEM_SOOTHE_BELL
	msgbox TideQuest_Text_MomDone
	return

TideQuest_Text_MomAsk:
	.string "MOM: Oh, {PLAYER}, one more thing.\p"
	.string "I want to cook something nice, but\n"
	.string "the pantry is empty!\p"
	.string "Could you bring me 4 ORAN BERRIES?\p"
	.string "Look on ROUTE 1 and in the woods.\n"
	.string "The SKWOVET find them first.$"

TideQuest_Text_MomWait:
	.string "MOM: I still need 4 ORAN BERRIES\n"
	.string "for dinner.\p"
	.string "Follow the SKWOVET on ROUTE 1 and\n"
	.string "in the woods. Bring a napkin.$"

TideQuest_Text_MomHave:
	.string "MOM: Oh, you have 4 ORAN BERRIES!\n"
	.string "May I cook them?$"

TideQuest_Text_MomNo:
	.string "MOM: Keep them for your POKéMON,\n"
	.string "then. Dinner can wait.$"

TideQuest_Text_MomFull:
	.string "MOM: I have a present for you, but\n"
	.string "your BAG is full! Make some room.$"

TideQuest_Text_MomThanks:
	.string "MOM: Thank you! Can you smell it?\n"
	.string "It is almost done.\p"
	.string "Eat first. The world can wait for\n"
	.string "one more bowl.$"

TideQuest_Text_MomAte:
	.string "MOM: Not enough berries left? You\n"
	.string "ate them on the way, did you not?\p"
	.string "Ha ha! You did that when you were\n"
	.string "little, too. I will make noodles.$"

TideQuest_Text_MomDone:
	.string "MOM: I wore that BELL on my own\n"
	.string "journey. Now it is yours.\p"
	.string "There is always a plate for you\n"
	.string "here. Come home sometimes.$"

@ --- end of tide quests ---
