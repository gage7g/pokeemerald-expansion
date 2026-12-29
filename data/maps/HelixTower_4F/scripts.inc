HelixTower_4F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixTower_4F_OnTransition
	.byte 0

HelixTower_4F_OnTransition:
	setvar VAR_ELEVATOR_FLOOR, 7
	end

HelixTower_4F_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_40, HelixTower_4F_Text_Grunt1Intro, HelixTower_4F_Text_Grunt1Defeat
	msgbox HelixTower_4F_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HelixTower_4F_Text_Grunt1Intro:
	.string "You came up HERE? This carpet\n"
	.string "costs more than your house!$"

HelixTower_4F_Text_Grunt1Defeat:
	.string "Not on the carpet…$"

HelixTower_4F_Text_Grunt1Post:
	.string "The VICE PRESIDENT is out. Down,\n"
	.string "I mean. I mean OUT!$"

HelixTower_4F_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_41, HelixTower_4F_Text_Grunt2Intro, HelixTower_4F_Text_Grunt2Defeat
	msgbox HelixTower_4F_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HelixTower_4F_Text_Grunt2Intro:
	.string "This is CODON's private office!$"

HelixTower_4F_Text_Grunt2Defeat:
	.string "Please do not tell CODON.$"

HelixTower_4F_Text_Grunt2Post:
	.string "Do not sit in the chair. Do not\n"
	.string "touch the computer. Do not!$"

HelixTower_4F_EventScript_Miguel::
	trainerbattle_single TRAINER_SUPER_NERD_MIGUEL, HelixTower_4F_Text_MiguelIntro, HelixTower_4F_Text_MiguelDefeat
	msgbox HelixTower_4F_Text_MiguelPost, MSGBOX_AUTOCLOSE
	end

HelixTower_4F_Text_MiguelIntro:
	.string "I am the secretary. CODON has no\n"
	.string "free time until next spring.$"

HelixTower_4F_Text_MiguelDefeat:
	.string "I will… move the meeting.$"

HelixTower_4F_Text_MiguelPost:
	.string "The computer on the desk frees\n"
	.string "the lower level.\p"
	.string "You also need the black keycard.\n"
	.string "You do not have one. Do you?$"

HelixTower_4F_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_43, HelixTower_4F_Text_Grunt3Intro, HelixTower_4F_Text_Grunt3Defeat
	msgbox HelixTower_4F_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

HelixTower_4F_Text_Grunt3Intro:
	.string "These three won prizes! Hands\n"
	.string "off the VICE PRESIDENT's pets!$"

HelixTower_4F_Text_Grunt3Defeat:
	.string "You win a prize…$"

HelixTower_4F_Text_Grunt3Post:
	.string "CODON never visits them. They\n"
	.string "wait at the glass anyway.$"

HelixTower_4F_EventScript_MonBeldum::
	msgbox HelixTower_4F_Text_MonBeldum, MSGBOX_SIGN
	end

HelixTower_4F_Text_MonBeldum:
	.string "FIRST PRIZE, HEAVIEST SHINY\p"
	.string "It is pulled toward the floor, as\n"
	.string "if something below was calling.$"

HelixTower_4F_EventScript_MonHonedge::
	msgbox HelixTower_4F_Text_MonHonedge, MSGBOX_SIGN
	end

HelixTower_4F_Text_MonHonedge:
	.string "FIRST PRIZE, SHARPEST SHINY\p"
	.string "The cloth keeps reaching for the\n"
	.string "lock.$"

HelixTower_4F_EventScript_MonLarvitar::
	msgbox HelixTower_4F_Text_MonLarvitar, MSGBOX_SIGN
	end

HelixTower_4F_Text_MonLarvitar:
	.string "FIRST PRIZE, RAREST SHINY\p"
	.string "It is crying without a sound.$"

HelixTower_4F_EventScript_Desk::
	lockall
	goto_if_set FLAG_HELIX_TOWER_LIFT_UNLOCKED, HelixTower_4F_EventScript_DeskDone
	msgbox HelixTower_4F_Text_Desk
	msgbox HelixTower_4F_Text_DeskAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HelixTower_4F_EventScript_DeskLeave
	setflag FLAG_HELIX_TOWER_LIFT_UNLOCKED
	playse SE_PC_ON
	waitse
	msgbox HelixTower_4F_Text_DeskFree
	releaseall
	end

HelixTower_4F_EventScript_DeskDone::
	msgbox HelixTower_4F_Text_DeskFree
	releaseall
	end

HelixTower_4F_EventScript_DeskLeave::
	closemessage
	releaseall
	end

HelixTower_4F_Text_Desk:
	.string "CODON's mail is still open.\p"
	.string "“OCTAVIAN, the buyers suspect\n"
	.string "nothing. They pay for paint.”\p"
	.string "“But the thing in MAGMAW wants\n"
	.string "more every week. I wonder which\l"
	.string "of us is the owner now.”$"

HelixTower_4F_Text_DeskAsk:
	.string "LOWER LEVEL: LOCKED\n"
	.string "Release the elevator?$"

HelixTower_4F_Text_DeskFree:
	.string "LOWER LEVEL: RELEASED\p"
	.string "“Put the keycard in the slot in\n"
	.string "the elevator.”$"

HelixTower_4F_EventScript_Computer::
	msgbox HelixTower_4F_Text_Computer, MSGBOX_SIGN
	end

HelixTower_4F_Text_Computer:
	.string "STAFF LIST\p"
	.string "GENE, the canyon. LOCUS, the ice.\n"
	.string "VECTOR, the ruins.\p"
	.string "Next to VECTOR someone typed:\n"
	.string "“status: person?”$"

HelixTower_4F_EventScript_Painting::
	msgbox HelixTower_4F_Text_Painting, MSGBOX_SIGN
	end

HelixTower_4F_Text_Painting:
	.string "A painting of an empty night\n"
	.string "sky.\p"
	.string "One star is painted much too big.\n"
	.string "It looks like an eye.$"

HelixTower_4F_EventScript_Statue::
	msgbox HelixTower_4F_Text_Statue, MSGBOX_SIGN
	end

HelixTower_4F_Text_Statue:
	.string "A golden helix. The plate says:\n"
	.string "“One of us will be perfect.”$"

HelixTower_4F_EventScript_ItemTrophy::
	finditem ITEM_BIG_NUGGET
	end

HelixTower_4F_EventScript_ItemOffice::
	finditem ITEM_RARE_CANDY
	end
