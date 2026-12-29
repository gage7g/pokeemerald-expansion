AegisRuins_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, AegisRuins_B1F_OnLoad
	.byte 0

@ --- caves_a additions ---
AegisRuins_B1F_OnLoad:
	call_if_set FLAG_AEGIS_DOOR_OPEN, AegisRuins_B1F_EventScript_OpenDoor
	end

AegisRuins_B1F_EventScript_Grunt5::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_20, AegisRuins_B1F_Text_Grunt5Intro, AegisRuins_B1F_Text_Grunt5Defeat
	msgbox AegisRuins_B1F_Text_Grunt5Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_B1F_Text_Grunt5Intro:
	.string "I walked this square ten times. I\n"
	.string "am not lost! You are lost!$"

AegisRuins_B1F_Text_Grunt5Defeat:
	.string "We are both lost…$"

AegisRuins_B1F_Text_Grunt5Post:
	.string "The big door in the south wall? It\n"
	.string "only listens to the stone keepers.$"

AegisRuins_B1F_EventScript_Grunt6::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_21, AegisRuins_B1F_Text_Grunt6Intro, AegisRuins_B1F_Text_Grunt6Defeat
	msgbox AegisRuins_B1F_Text_Grunt6Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_B1F_Text_Grunt6Intro:
	.string "The scientists get the shrine. I\n"
	.string "get the dark. Not fair!$"

AegisRuins_B1F_Text_Grunt6Defeat:
	.string "This is not my day.$"

AegisRuins_B1F_Text_Grunt6Post:
	.string "There are carved stones in every\n"
	.string "gallery. I cannot read them.$"

AegisRuins_B1F_EventScript_Scientist1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_22, AegisRuins_B1F_Text_Scientist1Intro, AegisRuins_B1F_Text_Scientist1Defeat
	msgbox AegisRuins_B1F_Text_Scientist1Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_B1F_Text_Scientist1Intro:
	.string "Drills, lasers, acid… The door\n"
	.string "laughs at us all. Will you, too?$"

AegisRuins_B1F_Text_Scientist1Defeat:
	.string "Even you laugh at me!$"

AegisRuins_B1F_Text_Scientist1Post:
	.string "In the end VECTOR just answered\n"
	.string "the questions. Then the door shut.$"

AegisRuins_B1F_EventScript_Stone1::
	msgbox AegisRuins_B1F_Text_Stone1, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Stone1:
	.string "The first stone:\n"
	.string "“Our first shield was made of rock.\l"
	.string "It stood for a hundred nights.”$"

AegisRuins_B1F_EventScript_Stone2::
	msgbox AegisRuins_B1F_Text_Stone2, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Stone2:
	.string "The second stone:\n"
	.string "“On the last night it broke in\l"
	.string "two. Then the dark came in.”$"

AegisRuins_B1F_EventScript_Stone3::
	msgbox AegisRuins_B1F_Text_Stone3, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Stone3:
	.string "The third stone:\n"
	.string "“White wings closed over us.\l"
	.string "LUGIA was our second shield.”$"

AegisRuins_B1F_EventScript_Stone4::
	msgbox AegisRuins_B1F_Text_Stone4, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Stone4:
	.string "The fourth stone:\n"
	.string "“We laid the two halves to sleep.\l"
	.string "Never wake them. Promise.”$"

AegisRuins_B1F_EventScript_Console::
	msgbox AegisRuins_B1F_Text_Console, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Console:
	.string "HELIX FIELD COMPUTER\p"
	.string "“Drill head melted. Again.\n"
	.string "Four carved stones: ask VECTOR.”$"

AegisRuins_B1F_EventScript_Altar::
	msgbox AegisRuins_B1F_Text_Altar, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Altar:
	.string "Three blue marks: a wave, a wing\n"
	.string "and a shield.$"

AegisRuins_B1F_EventScript_Guardian::
	msgbox AegisRuins_B1F_Text_Guardian, MSGBOX_SIGN
	end

AegisRuins_B1F_Text_Guardian:
	.string "A stone keeper. It looks north.$"

AegisRuins_B1F_EventScript_OpenDoor::
	setmetatile 22, 22, 0x281, FALSE
	setmetatile 23, 22, 0x281, FALSE
	setmetatile 24, 22, 0x281, FALSE
	return

AegisRuins_B1F_EventScript_Door::
	lockall
	msgbox AegisRuins_B1F_Text_Door
	releaseall
	end

AegisRuins_B1F_EventScript_Keeper::
	lockall
	goto_if_set FLAG_AEGIS_DOOR_OPEN, AegisRuins_B1F_EventScript_KeeperDone
	msgbox AegisRuins_B1F_Text_KeeperStart, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, AegisRuins_B1F_EventScript_KeeperLeave
	msgbox AegisRuins_B1F_Text_Question1, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, AegisRuins_B1F_EventScript_KeeperWrong
	msgbox AegisRuins_B1F_Text_Question2, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, AegisRuins_B1F_EventScript_KeeperWrong
	msgbox AegisRuins_B1F_Text_Question3, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, AegisRuins_B1F_EventScript_KeeperWrong
	msgbox AegisRuins_B1F_Text_KeeperRight
	closemessage
	playse SE_UNLOCK
	setflag FLAG_AEGIS_DOOR_OPEN
	call AegisRuins_B1F_EventScript_OpenDoor
	special DrawWholeMapView
	releaseall
	end

AegisRuins_B1F_EventScript_KeeperWrong::
	msgbox AegisRuins_B1F_Text_KeeperWrong
	releaseall
	end

AegisRuins_B1F_EventScript_KeeperLeave::
	releaseall
	end

AegisRuins_B1F_EventScript_KeeperDone::
	msgbox AegisRuins_B1F_Text_KeeperDone
	releaseall
	end

AegisRuins_B1F_Text_Door:
	.string "Two halves of a shield are cut into\n"
	.string "the door. It has no lock.\p"
	.string "Maybe the stone keepers on both\n"
	.string "sides know how to open it.$"

AegisRuins_B1F_Text_KeeperStart:
	.string "The stone eyes light up!\p"
	.string "“Three questions. One promise.\n"
	.string "Are you ready?”$"

AegisRuins_B1F_Text_Question1:
	.string "“Our first shield. Was it\n"
	.string "made of iron?”$"

AegisRuins_B1F_Text_Question2:
	.string "“The last night. Did the\n"
	.string "shield break?”$"

AegisRuins_B1F_Text_Question3:
	.string "“The two halves sleep. Shall\n"
	.string "we wake them?”$"

AegisRuins_B1F_Text_KeeperRight:
	.string "“You read the stones. You may pass.\n"
	.string "Keep the promise.”$"

AegisRuins_B1F_Text_KeeperWrong:
	.string "The light in the eyes goes out.\p"
	.string "“Read the four stones of the\n"
	.string "gallery. Then come back.”$"

AegisRuins_B1F_Text_KeeperDone:
	.string "“Keep the promise.”$"

AegisRuins_B1F_EventScript_ItemShinyStone::
	finditem ITEM_SHINY_STONE
	end

AegisRuins_B1F_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

AegisRuins_B1F_EventScript_ItemHyperPotion::
	finditem ITEM_HYPER_POTION
	end
