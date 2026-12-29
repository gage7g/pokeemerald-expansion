HelixTower_3F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixTower_3F_OnTransition
	.byte 0

HelixTower_3F_OnTransition:
	setvar VAR_ELEVATOR_FLOOR, 6
	end

HelixTower_3F_EventScript_Erik::
	trainerbattle_single TRAINER_SUPER_NERD_ERIK, HelixTower_3F_Text_ErikIntro, HelixTower_3F_Text_ErikDefeat
	msgbox HelixTower_3F_Text_ErikPost, MSGBOX_AUTOCLOSE
	end

HelixTower_3F_Text_ErikIntro:
	.string "Smile! This is the photo studio.\n"
	.string "You are ruining the shot!$"

HelixTower_3F_Text_ErikDefeat:
	.string "Delete that picture!$"

HelixTower_3F_Text_ErikPost:
	.string "We photograph them on day one.\n"
	.string "On day thirty nobody wants to\l"
	.string "look at them.$"

HelixTower_3F_EventScript_Avery::
	trainerbattle_single TRAINER_SUPER_NERD_AVERY, HelixTower_3F_Text_AveryIntro, HelixTower_3F_Text_AveryDefeat
	msgbox HelixTower_3F_Text_AveryPost, MSGBOX_AUTOCLOSE
	end

HelixTower_3F_Text_AveryIntro:
	.string "Careful! One wrong drop and your\n"
	.string "hair turns lime green!$"

HelixTower_3F_Text_AveryDefeat:
	.string "I spilled the blue one…$"

HelixTower_3F_Text_AveryPost:
	.string "The color is only paint. What it\n"
	.string "does inside is not my job.$"

HelixTower_3F_EventScript_Grunt::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_39, HelixTower_3F_Text_GruntIntro, HelixTower_3F_Text_GruntDefeat
	msgbox HelixTower_3F_Text_GruntPost, MSGBOX_AUTOCLOSE
	end

HelixTower_3F_Text_GruntIntro:
	.string "These are the rejects. Wrong\n"
	.string "colors. Nobody will miss them.\p"
	.string "Nobody will miss you either!$"

HelixTower_3F_Text_GruntDefeat:
	.string "Even the rejects laugh at me…$"

HelixTower_3F_Text_GruntPost:
	.string "They go down to the lab at night.\n"
	.string "I only push the cart.$"

HelixTower_3F_EventScript_Derek::
	trainerbattle_single TRAINER_SUPER_NERD_DEREK, HelixTower_3F_Text_DerekIntro, HelixTower_3F_Text_DerekDefeat
	msgbox HelixTower_3F_Text_DerekPost, MSGBOX_AUTOCLOSE
	end

HelixTower_3F_Text_DerekIntro:
	.string "Did you take teal? Ha! Everybody\n"
	.string "takes teal first!$"

HelixTower_3F_Text_DerekDefeat:
	.string "Back to the hall with me.$"

HelixTower_3F_Text_DerekPost:
	.string "The red pad here only brings you\n"
	.string "back to the lift. Read the dye\l"
	.string "order in the kitchen!$"

HelixTower_3F_EventScript_Leslie::
	trainerbattle_single TRAINER_SUPER_NERD_LESLIE, HelixTower_3F_Text_LeslieIntro, HelixTower_3F_Text_LeslieDefeat
	msgbox HelixTower_3F_Text_LesliePost, MSGBOX_AUTOCLOSE
	end

HelixTower_3F_Text_LeslieIntro:
	.string "You solved the dye order? Then\n"
	.string "you are clever enough to be\l"
	.string "dangerous!$"

HelixTower_3F_Text_LeslieDefeat:
	.string "My perfect formula, spoiled!$"

HelixTower_3F_Text_LesliePost:
	.string "I cleared you for 4F. Go and ask\n"
	.string "CODON yourself.\p"
	.string "Ask what the colors are FOR.$"

HelixTower_3F_EventScript_MonScyther::
	msgbox HelixTower_3F_Text_MonScyther, MSGBOX_SIGN
	end

HelixTower_3F_Text_MonScyther:
	.string "It holds a pose for the camera.\n"
	.string "Its eyes follow you.$"

HelixTower_3F_EventScript_MonKoffing::
	msgbox HelixTower_3F_Text_MonKoffing, MSGBOX_SIGN
	end

HelixTower_3F_Text_MonKoffing:
	.string "REJECT 77: “Smells wrong.”\n"
	.string "It bumps softly against the bars.$"

HelixTower_3F_EventScript_MonBaltoy::
	msgbox HelixTower_3F_Text_MonBaltoy, MSGBOX_SIGN
	end

HelixTower_3F_Text_MonBaltoy:
	.string "REJECT 81: “Will not stop\n"
	.string "spinning.”\p"
	.string "It is spinning very slowly now.$"

HelixTower_3F_EventScript_MonZubat::
	msgbox HelixTower_3F_Text_MonZubat, MSGBOX_SIGN
	end

HelixTower_3F_Text_MonZubat:
	.string "REJECT 90: “Too real.”\p"
	.string "This one was born shiny. HELIX\n"
	.string "threw it away.$"

HelixTower_3F_EventScript_Pads::
	msgbox HelixTower_3F_Text_Pads, MSGBOX_SIGN
	end

HelixTower_3F_Text_Pads:
	.string "COLOR LAB PADS\p"
	.string "Follow the dye order from the\n"
	.string "lift to the CHIEF's office.\p"
	.string "New staff: the order hangs in\n"
	.string "the dye kitchen. GOLD pad.$"

HelixTower_3F_EventScript_Order::
	msgbox HelixTower_3F_Text_Order, MSGBOX_SIGN
	end

HelixTower_3F_Text_Order:
	.string "DYE ORDER FOR A PERFECT SHINY\p"
	.string "First VIOLET. Then ORANGE.\n"
	.string "Then RED.\p"
	.string "TEAL is never used. TEAL is a\n"
	.string "waste of time.$"

HelixTower_3F_EventScript_Tank::
	msgbox HelixTower_3F_Text_Tank, MSGBOX_SIGN
	end

HelixTower_3F_Text_Tank:
	.string "SAMPLE G: “Before color.”\p"
	.string "A shadow floats inside. It opens\n"
	.string "one eye.$"

HelixTower_3F_EventScript_Computer::
	msgbox HelixTower_3F_Text_Computer, MSGBOX_SIGN
	end

HelixTower_3F_Text_Computer:
	.string "RESEARCH MAIL\p"
	.string "“The sample from the star does\n"
	.string "not only change the color.”\p"
	.string "“Each shiny sends something back.\n"
	.string "Like an echo. Like an ear.”$"

HelixTower_3F_EventScript_Chief::
	msgbox HelixTower_3F_Text_Chief, MSGBOX_SIGN
	end

HelixTower_3F_Text_Chief:
	.string "THE CHIEF'S SCREEN\p"
	.string "“Request 114: more POKéMON, more\n"
	.string "kinds, faster.”\p"
	.string "Sent by: PROJECT APEX.\p"
	.string "There is no person's name on it.$"

HelixTower_3F_EventScript_Item::
	finditem ITEM_ASSAULT_VEST
	end
