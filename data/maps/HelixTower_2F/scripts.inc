HelixTower_2F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HelixTower_2F_OnLoad
	map_script MAP_SCRIPT_ON_TRANSITION, HelixTower_2F_OnTransition
	.byte 0

HelixTower_2F_OnLoad:
	call_if_set FLAG_HELIX_TOWER_SHUTTERS, HelixTower_2F_EventScript_GoldOpen
	end

HelixTower_2F_OnTransition:
	setvar VAR_ELEVATOR_FLOOR, 5
	end

HelixTower_2F_EventScript_GoldOpen::
	setmetatile 21, 9, 0x281, 0
	setmetatile 22, 9, 0x282, 0
	setmetatile 21, 10, 0x281, 0
	setmetatile 22, 10, 0x282, 0
	setmetatile 4, 9, 0x281, 0
	setmetatile 5, 9, 0x282, 0
	setmetatile 4, 10, 0x281, 0
	setmetatile 5, 10, 0x282, 0
	setmetatile 4, 17, 0x283, 1
	setmetatile 5, 17, 0x284, 1
	setmetatile 4, 18, 0x285, 1
	setmetatile 5, 18, 0x286, 1
	setmetatile 14, 9, 0x283, 1
	setmetatile 15, 9, 0x284, 1
	setmetatile 14, 10, 0x285, 1
	setmetatile 15, 10, 0x286, 1
	setmetatile 7, 9, 0x28F, 1
	setmetatile 7, 10, 0x291, 1
	setmetatile 12, 1, 0x28F, 1
	setmetatile 12, 2, 0x291, 1
	return

HelixTower_2F_EventScript_VioletOpen::
	setmetatile 4, 17, 0x281, 0
	setmetatile 5, 17, 0x282, 0
	setmetatile 4, 18, 0x281, 0
	setmetatile 5, 18, 0x282, 0
	setmetatile 14, 9, 0x281, 0
	setmetatile 15, 9, 0x282, 0
	setmetatile 14, 10, 0x281, 0
	setmetatile 15, 10, 0x282, 0
	setmetatile 21, 9, 0x287, 1
	setmetatile 22, 9, 0x289, 1
	setmetatile 21, 10, 0x28A, 1
	setmetatile 22, 10, 0x28B, 1
	setmetatile 4, 9, 0x287, 1
	setmetatile 5, 9, 0x289, 1
	setmetatile 4, 10, 0x28A, 1
	setmetatile 5, 10, 0x28B, 1
	setmetatile 7, 9, 0x28D, 1
	setmetatile 7, 10, 0x28E, 1
	setmetatile 12, 1, 0x28D, 1
	setmetatile 12, 2, 0x28E, 1
	return

HelixTower_2F_EventScript_Switch::
	lockall
	msgbox HelixTower_2F_Text_Switch, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HelixTower_2F_EventScript_SwitchLeave
	closemessage
	playse SE_SWITCH
	goto_if_set FLAG_HELIX_TOWER_SHUTTERS, HelixTower_2F_EventScript_SwitchToViolet
	setflag FLAG_HELIX_TOWER_SHUTTERS
	call HelixTower_2F_EventScript_GoldOpen
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	msgbox HelixTower_2F_Text_GoldOpen
	releaseall
	end

HelixTower_2F_EventScript_SwitchToViolet::
	clearflag FLAG_HELIX_TOWER_SHUTTERS
	call HelixTower_2F_EventScript_VioletOpen
	special DrawWholeMapView
	playse SE_UNLOCK
	waitse
	msgbox HelixTower_2F_Text_VioletOpen
	releaseall
	end

HelixTower_2F_EventScript_SwitchLeave::
	closemessage
	releaseall
	end

HelixTower_2F_Text_Switch:
	.string "A shutter switch, violet on one\n"
	.string "side and gold on the other.\p"
	.string "Flip it?$"

HelixTower_2F_Text_GoldOpen:
	.string "The GOLD shutters roll up.\n"
	.string "The VIOLET ones slam shut!$"

HelixTower_2F_Text_VioletOpen:
	.string "The VIOLET shutters roll up.\n"
	.string "The GOLD ones slam shut!$"

HelixTower_2F_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_37, HelixTower_2F_Text_Grunt1Intro, HelixTower_2F_Text_Grunt1Defeat
	msgbox HelixTower_2F_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HelixTower_2F_Text_Grunt1Intro:
	.string "Sales floor! No walk-ins, no\n"
	.string "refunds and no heroes!$"

HelixTower_2F_Text_Grunt1Defeat:
	.string "I want a refund!$"

HelixTower_2F_Text_Grunt1Post:
	.string "Violet or gold. One pair opens,\n"
	.string "the other pair shuts. Security!$"

HelixTower_2F_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_42, HelixTower_2F_Text_Grunt2Intro, HelixTower_2F_Text_Grunt2Defeat
	msgbox HelixTower_2F_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HelixTower_2F_Text_Grunt2Intro:
	.string "The archive is off limits!\n"
	.string "These files do not exist!$"

HelixTower_2F_Text_Grunt2Defeat:
	.string "File this under accidents…$"

HelixTower_2F_Text_Grunt2Post:
	.string "I read one of the files. Now I\n"
	.string "sleep with the light on.$"

HelixTower_2F_EventScript_Glenn::
	trainerbattle_single TRAINER_SUPER_NERD_GLENN, HelixTower_2F_Text_GlennIntro, HelixTower_2F_Text_GlennDefeat
	msgbox HelixTower_2F_Text_GlennPost, MSGBOX_AUTOCLOSE
	end

HelixTower_2F_Text_GlennIntro:
	.string "Numbers are up 300 percent!\n"
	.string "Do not make them go down!$"

HelixTower_2F_Text_GlennDefeat:
	.string "My quarterly report!$"

HelixTower_2F_Text_GlennPost:
	.string "The manager signs every guest\n"
	.string "pass. The door is right behind\l"
	.string "the violet shutter.$"

HelixTower_2F_EventScript_Zac::
	trainerbattle_single TRAINER_SUPER_NERD_ZAC, HelixTower_2F_Text_ZacIntro, HelixTower_2F_Text_ZacDefeat
	msgbox HelixTower_2F_Text_ZacPost, MSGBOX_AUTOCLOSE
	end

HelixTower_2F_Text_ZacIntro:
	.string "I manage this floor! Nobody gets\n"
	.string "an upstairs pass unless I sign\l"
	.string "it!$"

HelixTower_2F_Text_ZacDefeat:
	.string "Fine! I will sign, I will sign!$"

HelixTower_2F_Text_ZacPost:
	.string "There. The elevator will take you\n"
	.string "to 3F now.\p"
	.string "The COLOR LAB. Do not touch the\n"
	.string "pads in the wrong order.$"

HelixTower_2F_EventScript_Clerk::
	msgbox HelixTower_2F_Text_Clerk, MSGBOX_NPC
	end

HelixTower_2F_Text_Clerk:
	.string "We call buyers all day long.\p"
	.string "“Yes, it is healthy. No, it does\n"
	.string "not need to sleep.”\p"
	.string "I stopped asking who writes\n"
	.string "these lines.$"

HelixTower_2F_EventScript_Trainee::
	msgbox HelixTower_2F_Text_Trainee, MSGBOX_NPC
	end

HelixTower_2F_Text_Trainee:
	.string "My first day! I got a desk, a\n"
	.string "laptop and a paper to sign.\p"
	.string "It said I may never talk about\n"
	.string "the space rock.\p"
	.string "Oh no.$"

HelixTower_2F_EventScript_Floors::
	msgbox HelixTower_2F_Text_Floors, MSGBOX_SIGN
	end

HelixTower_2F_Text_Floors:
	.string "HELIX TOWER\p"
	.string "1F SHOWROOM   2F SALES\n"
	.string "3F COLOR LAB  4F EXECUTIVES\p"
	.string "Someone scratched a small arrow\n"
	.string "below 1F. It points down.$"

HelixTower_2F_EventScript_Chart::
	msgbox HelixTower_2F_Text_Chart, MSGBOX_SIGN
	end

HelixTower_2F_Text_Chart:
	.string "A sales chart. “Synthetic shinies\n"
	.string "fade after 30 days.”\p"
	.string "“Tell buyers it is the light in\n"
	.string "their house.”$"

HelixTower_2F_EventScript_Files::
	msgbox HelixTower_2F_Text_Files, MSGBOX_SIGN
	end

HelixTower_2F_Text_Files:
	.string "Boxes full of letters.\p"
	.string "“Dear HELIX, my shiny KOFFING\n"
	.string "does not know me anymore.”\p"
	.string "All of them are stamped\n"
	.string "NO ANSWER.$"

HelixTower_2F_EventScript_Ledger::
	msgbox HelixTower_2F_Text_Ledger, MSGBOX_SIGN
	end

HelixTower_2F_Text_Ledger:
	.string "THE MANAGER'S LEDGER\p"
	.string "Shiny income: 90 million a month.\n"
	.string "Paid to PROJECT APEX: all of it.\p"
	.string "“The shops are only the wallet.\n"
	.string "Never forget what we feed.”$"

HelixTower_2F_EventScript_ItemArchive::
	finditem ITEM_MAX_ELIXIR
	end

HelixTower_2F_EventScript_ItemManager::
	finditem ITEM_WISE_GLASSES
	end
