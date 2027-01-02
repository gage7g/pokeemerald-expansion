HelixTower_B4F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HelixTower_B4F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, HelixTower_B4F_OnTransition
	.byte 0

HelixTower_B4F_OnLoad:
	call_if_set FLAG_HELIX_TOWER_GATE_OPEN, HelixTower_B4F_EventScript_GateOff
	call_if_set FLAG_HELIX_TOWER_FREED_CAGES, HelixTower_B4F_EventScript_CagesOpen
	end

HelixTower_B4F_OnTransition:
	call SH_TowerLab_OnTransition	@ capture
	setvar VAR_ELEVATOR_FLOOR, 0
	call_if_ge VAR_SH_STORY, SH_ST_CODON_BEATEN, HelixTower_B4F_EventScript_NoCodonScene
	end

HelixTower_B4F_EventScript_MonPoochyena::
	msgbox HelixTower_B4F_Text_MonPoochyena, MSGBOX_SIGN
	end

HelixTower_B4F_Text_MonPoochyena:
	.string "CAGE 1: “Volunteer.”\n"
	.string "The tag was written in red ink.$"

HelixTower_B4F_EventScript_MonMeditite::
	msgbox HelixTower_B4F_Text_MonMeditite, MSGBOX_SIGN
	end

HelixTower_B4F_Text_MonMeditite:
	.string "CAGE 2: “Volunteer.”\p"
	.string "It sits very still and hums the\n"
	.string "same note, over and over.$"

HelixTower_B4F_EventScript_MonTrapinch::
	msgbox HelixTower_B4F_Text_MonTrapinch, MSGBOX_SIGN
	end

HelixTower_B4F_Text_MonTrapinch:
	.string "CAGE 3: “Volunteer. Bites.”\n"
	.string "Good for you, little one.$"

HelixTower_B4F_EventScript_NoCodonScene::
	setvar VAR_TEMP_1, 1
	return

@ ---------------------------------------------------------------- the laser gate
HelixTower_B4F_EventScript_GateOff::
	setmetatile 21, 17, 0x281, 0
	setmetatile 22, 17, 0x282, 0
	setmetatile 21, 18, 0x281, 0
	setmetatile 22, 18, 0x282, 0
	setmetatile 39, 19, 0x287, 1
	setmetatile 39, 20, 0x28D, 1
	return

HelixTower_B4F_EventScript_GateSwitch::
	lockall
	goto_if_set FLAG_HELIX_TOWER_GATE_OPEN, HelixTower_B4F_EventScript_GateIsOff
	msgbox HelixTower_B4F_Text_GateSwitch, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HelixTower_B4F_EventScript_Leave
	closemessage
	setflag FLAG_HELIX_TOWER_GATE_OPEN
	playse SE_SWITCH
	call HelixTower_B4F_EventScript_GateOff
	special DrawWholeMapView
	delay 30
	playse SE_UNLOCK
	waitse
HelixTower_B4F_EventScript_GateIsOff::
	msgbox HelixTower_B4F_Text_GateOff
	releaseall
	end

HelixTower_B4F_EventScript_GateSign::
	lockall
	goto_if_set FLAG_HELIX_TOWER_GATE_OPEN, HelixTower_B4F_EventScript_Leave
	msgbox HelixTower_B4F_Text_Gate
	releaseall
	end

HelixTower_B4F_EventScript_Leave::
	closemessage
	releaseall
	end

HelixTower_B4F_Text_GateSwitch:
	.string "LASER GATE, NORTH CORRIDOR\n"
	.string "Turn it off?$"

HelixTower_B4F_Text_GateOff:
	.string "The laser gate is off.$"

HelixTower_B4F_Text_Gate:
	.string "A wall of hot red light!\n"
	.string "The cable runs to the east.$"

@ ---------------------------------------------------------------- the cages
HelixTower_B4F_EventScript_CagesOpen::
	setmetatile 3, 19, 0x322, 1
	setmetatile 4, 19, 0x323, 1
	setmetatile 5, 19, 0x324, 1
	setmetatile 3, 20, 0x325, 1
	setmetatile 4, 20, 0x326, 1
	setmetatile 5, 20, 0x327, 1
	setmetatile 3, 21, 0x328, 1
	setmetatile 4, 21, 0x329, 1
	setmetatile 5, 21, 0x32A, 1
	setmetatile 7, 19, 0x322, 1
	setmetatile 8, 19, 0x323, 1
	setmetatile 9, 19, 0x324, 1
	setmetatile 7, 20, 0x325, 1
	setmetatile 8, 20, 0x326, 1
	setmetatile 9, 20, 0x327, 1
	setmetatile 7, 21, 0x328, 1
	setmetatile 8, 21, 0x329, 1
	setmetatile 9, 21, 0x32A, 1
	setmetatile 5, 23, 0x322, 1
	setmetatile 6, 23, 0x323, 1
	setmetatile 7, 23, 0x324, 1
	setmetatile 5, 24, 0x325, 1
	setmetatile 6, 24, 0x326, 1
	setmetatile 7, 24, 0x327, 1
	setmetatile 5, 25, 0x328, 1
	setmetatile 6, 25, 0x329, 1
	setmetatile 7, 25, 0x32A, 1
	setmetatile 10, 16, 0x28E, 1
	setmetatile 10, 17, 0x28F, 1
	return

HelixTower_B4F_EventScript_Lever::
	lockall
	goto_if_set FLAG_HELIX_TOWER_FREED_CAGES, HelixTower_B4F_EventScript_CagesEmpty
	msgbox HelixTower_B4F_Text_Lever, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HelixTower_B4F_EventScript_Leave
	checkitemspace ITEM_EVIOLITE
	goto_if_eq VAR_RESULT, FALSE, HelixTower_B4F_EventScript_BagFull
	closemessage
	playse SE_SWITCH
	waitse
	fadescreen FADE_TO_BLACK
	setflag FLAG_HELIX_TOWER_FREED_CAGES
	call HelixTower_B4F_EventScript_CagesOpen
	removeobject LOCALID_HELIX_TOWER_POOCHYENA
	removeobject LOCALID_HELIX_TOWER_MEDITITE
	removeobject LOCALID_HELIX_TOWER_TRAPINCH
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	fadescreen FADE_FROM_BLACK
	msgbox HelixTower_B4F_Text_Freed
	giveitem ITEM_EVIOLITE
	releaseall
	end

HelixTower_B4F_EventScript_BagFull::
	msgbox HelixTower_B4F_Text_BagFull
	releaseall
	end

HelixTower_B4F_EventScript_CagesEmpty::
	msgbox HelixTower_B4F_Text_CagesEmpty
	releaseall
	end

HelixTower_B4F_Text_Lever:
	.string "A lever: OPEN ALL CAGES.\n"
	.string "Pull it?$"

HelixTower_B4F_Text_Freed:
	.string "The cages slide open! Three\n"
	.string "POKéMON run for the air vent.\p"
	.string "One of them turns around and\n"
	.string "leaves something for you.$"

HelixTower_B4F_Text_BagFull:
	.string "Your BAG is full. Make some room\n"
	.string "first, they may leave a gift.$"

HelixTower_B4F_Text_CagesEmpty:
	.string "The cages are empty. Good.$"

@ ---------------------------------------------------------------- the recovery machine
HelixTower_B4F_EventScript_Heal::
	lockall
	msgbox HelixTower_B4F_Text_Heal, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HelixTower_B4F_EventScript_Leave
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox HelixTower_B4F_Text_Healed
	releaseall
	end

HelixTower_B4F_Text_Heal:
	.string "A staff recovery machine.\n"
	.string "Rest your POKéMON?$"

HelixTower_B4F_Text_Healed:
	.string "Your POKéMON are full of energy!$"

@ ---------------------------------------------------------------- CODON
HelixTower_B4F_EventScript_MeetFarLeft::
	lockall
	applymovement LOCALID_PLAYER, HelixTower_B4F_Movement_StepRight
	waitmovement 0
	goto HelixTower_B4F_EventScript_CodonScene

HelixTower_B4F_EventScript_MeetFarRight::
	lockall
	applymovement LOCALID_PLAYER, HelixTower_B4F_Movement_StepLeft
	waitmovement 0
HelixTower_B4F_EventScript_MeetRight::
	lockall
	applymovement LOCALID_PLAYER, HelixTower_B4F_Movement_StepLeft
	waitmovement 0
HelixTower_B4F_EventScript_MeetLeft::
	lockall
HelixTower_B4F_EventScript_CodonScene::
	setvar VAR_TEMP_1, 1
	fadeoutbgm 4
	applymovement LOCALID_PLAYER, HelixTower_B4F_Movement_WalkIn
	waitmovement 0
	delay 30
	msgbox SH_TowerLab_Text_Codon1
	closemessage
	applymovement LOCALID_HELIX_TOWER_CODON, HelixTower_B4F_Movement_Turn
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SH_TowerLab_Text_Codon2
	msgbox SH_TowerLab_Text_Codon3
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_1, SH_TowerLab_Text_CodonDefeat
	setflag FLAG_HELIX_TOWER_CODON_BEATEN
	goto SH_TowerLab_EventScript_AfterCodon

@ ################################################################
@ ###  HOOK: the capture scene starts here.                    ###
@ ###  When it runs: Codon was just beaten, everything is      ###
@ ###  locked, the player stands on (21, 11) facing up, Codon  ###
@ ###  (LOCALID_HELIX_TOWER_CODON) on (21, 9) facing down.     ###
@ ###  Tiles (20,9) to (23,15) are free floor for the others.  ###
@ ###  Replace the lines below with:  goto <your scene>        ###
@ ################################################################
HelixTower_EventScript_AfterCodon::
	msgbox HelixTower_B4F_Text_CodonAfter
	closemessage
	fadedefaultbgm
	releaseall
	end

HelixTower_B4F_EventScript_Codon::
	lock
	faceplayer
	msgbox HelixTower_B4F_Text_CodonAfter
	release
	end

HelixTower_B4F_Movement_StepLeft:
	walk_left
	step_end

HelixTower_B4F_Movement_StepRight:
	walk_right
	step_end

HelixTower_B4F_Movement_WalkIn:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

HelixTower_B4F_Movement_Turn:
	face_down
	delay_16
	step_end

HelixTower_B4F_Text_Codon1:
	.string "CODON: No sign. No stairs. Not\n"
	.string "on any plan of this tower.\p"
	.string "And still you found the button.$"

HelixTower_B4F_Text_Codon2:
	.string "CODON: You beat GENE. You beat\n"
	.string "LOCUS. You made VECTOR restart.\p"
	.string "Upstairs we sell a pretty color.\n"
	.string "It keeps the lights on.\p"
	.string "Down here we grow what the money\n"
	.string "is really for.\p"
	.string "You have cost me three bases.\n"
	.string "I will not let you cost me this.$"

HelixTower_B4F_Text_CodonDefeat:
	.string "CODON: …Interesting. So it was\n"
	.string "right about you.$"

HelixTower_B4F_Text_CodonAfter:
	.string "CODON: Do you know what my mind\n"
	.string "keeps asking me?\p"
	.string "If the shinies are only the bait,\n"
	.string "what are we fishing for?$"

HelixTower_B4F_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_44, HelixTower_B4F_Text_Grunt1Intro, HelixTower_B4F_Text_Grunt1Defeat
	msgbox HelixTower_B4F_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HelixTower_B4F_Text_Grunt1Intro:
	.string "How did you get a black keycard?\n"
	.string "Those are for the admins!$"

HelixTower_B4F_Text_Grunt1Defeat:
	.string "Sound the alarm! Oh. No signal.$"

HelixTower_B4F_Text_Grunt1Post:
	.string "There is no signal down here. It\n"
	.string "wants it quiet.$"

HelixTower_B4F_EventScript_Otis::
	trainerbattle_single TRAINER_SUPER_NERD_GLENN_2, HelixTower_B4F_Text_OtisIntro, HelixTower_B4F_Text_OtisDefeat
	msgbox HelixTower_B4F_Text_OtisPost, MSGBOX_AUTOCLOSE
	end

HelixTower_B4F_Text_OtisIntro:
	.string "Do not wake the tanks! They dream\n"
	.string "together, you know!$"

HelixTower_B4F_Text_OtisDefeat:
	.string "They felt that. All of them.$"

HelixTower_B4F_Text_OtisPost:
	.string "All the tanks dream the same\n"
	.string "dream. A black triangle in space.$"

HelixTower_B4F_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_45, HelixTower_B4F_Text_Grunt2Intro, HelixTower_B4F_Text_Grunt2Defeat
	msgbox HelixTower_B4F_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HelixTower_B4F_Text_Grunt2Intro:
	.string "Feeding time is over! Get away\n"
	.string "from the cages!$"

HelixTower_B4F_Text_Grunt2Defeat:
	.string "I only hold the keys!$"

HelixTower_B4F_Text_Grunt2Post:
	.string "I count them every night. Every\n"
	.string "night there is one less.$"

HelixTower_B4F_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_46, HelixTower_B4F_Text_Grunt3Intro, HelixTower_B4F_Text_Grunt3Defeat
	msgbox HelixTower_B4F_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

HelixTower_B4F_Text_Grunt3Intro:
	.string "These servers know every POKéMON\n"
	.string "in MAREA. Yours too!$"

HelixTower_B4F_Text_Grunt3Defeat:
	.string "Database error!$"

HelixTower_B4F_Text_Grunt3Post:
	.string "Every shiny we sell reports back\n"
	.string "here. What it eats. What it\l"
	.string "fears.$"

HelixTower_B4F_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_47, HelixTower_B4F_Text_Grunt4Intro, HelixTower_B4F_Text_Grunt4Defeat
	msgbox HelixTower_B4F_Text_Grunt4Post, MSGBOX_AUTOCLOSE
	end

HelixTower_B4F_Text_Grunt4Intro:
	.string "CODON said nobody gets past\n"
	.string "me. So nobody does!$"

HelixTower_B4F_Text_Grunt4Defeat:
	.string "CODON is going to be calm about\n"
	.string "this. That is the worst part.$"

HelixTower_B4F_Text_Grunt4Post:
	.string "Go on, then. I have never seen\n"
	.string "anyone come back out.$"

HelixTower_B4F_EventScript_Screen1::
	msgbox HelixTower_B4F_Text_Screen1, MSGBOX_SIGN
	end

HelixTower_B4F_Text_Screen1:
	.string "TANK HALL\p"
	.string "G tanks: normal POKéMON, waiting.\n"
	.string "V tanks: one drop of the star,\l"
	.string "one flash of light.\p"
	.string "“Success” means: new color.\n"
	.string "“Side effect” means: it listens.$"

HelixTower_B4F_EventScript_Screen2::
	msgbox HelixTower_B4F_Text_Screen2, MSGBOX_SIGN
	end

HelixTower_B4F_Text_Screen2:
	.string "SPECIMEN D: DEOXYS\p"
	.string "A virus from space that fell to\n"
	.string "MAREA inside a meteorite.\p"
	.string "“It can copy any POKéMON it has\n"
	.string "tasted. It has tasted 412.”$"

HelixTower_B4F_EventScript_Console::
	msgbox HelixTower_B4F_Text_Console, MSGBOX_SIGN
	end

HelixTower_B4F_Text_Console:
	.string "TRANSPORT LOG\p"
	.string "SPECIMEN D was moved to MAGMAW.\n"
	.string "It is too strong for this lab.\p"
	.string "“The tower stays open as a\n"
	.string "decoy. Let the hero come here.”$"

HelixTower_B4F_EventScript_Server::
	msgbox HelixTower_B4F_Text_Server, MSGBOX_SIGN
	end

HelixTower_B4F_Text_Server:
	.string "LIVE FEED: 9,731 SHINIES\p"
	.string "Heartbeats, hunger, fear. Every\n"
	.string "number runs to one address:\l"
	.string "APEX.$"

HelixTower_B4F_EventScript_Shard::
	msgbox HelixTower_B4F_Text_Shard, MSGBOX_SIGN
	end

HelixTower_B4F_Text_Shard:
	.string "A black shard of the meteorite.\n"
	.string "It turns slowly toward you.$"

HelixTower_B4F_EventScript_Core::
	msgbox HelixTower_B4F_Text_Core, MSGBOX_SIGN
	end

HelixTower_B4F_Text_Core:
	.string "THE FIRST STRAND\p"
	.string "Made from the DNA of DEOXYS.\p"
	.string "“Shiny color is the side effect.\n"
	.string "Not the goal.”$"

HelixTower_B4F_EventScript_EmptyTank::
	msgbox HelixTower_B4F_Text_EmptyTank, MSGBOX_SIGN
	end

HelixTower_B4F_Text_EmptyTank:
	.string "An empty tank with a fresh label:\p"
	.string "“RESERVED FOR THE CHILD'S\n"
	.string "STRONGEST PARTNER.”$"

HelixTower_B4F_EventScript_Item::
	finditem ITEM_MAX_REVIVE
	end
