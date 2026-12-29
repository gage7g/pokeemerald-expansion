HelixTower_1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, HelixTower_1F_OnTransition
	.byte 0

HelixTower_1F_OnTransition:
	setvar VAR_ELEVATOR_FLOOR, 4
	end

HelixTower_1F_EventScript_Reception1::
	msgbox HelixTower_1F_Text_Reception1, MSGBOX_NPC
	end

HelixTower_1F_Text_Reception1:
	.string "Welcome to HELIX CORPORATION!\n"
	.string "A brighter future, by design.\p"
	.string "The showroom is on your left,\n"
	.string "the shop is on your right.\p"
	.string "The elevator? Staff only, dear.$"

HelixTower_1F_EventScript_Reception2::
	msgbox HelixTower_1F_Text_Reception2, MSGBOX_NPC
	end

HelixTower_1F_Text_Reception2:
	.string "Our Vice President CODON has\n"
	.string "the corner office on 4F.\p"
	.string "I have never seen CODON take the\n"
	.string "elevator up in the morning.\p"
	.string "Always down. But there is no\n"
	.string "floor below this one…$"

HelixTower_1F_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart HelixTower_1F_Mart_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
HelixTower_1F_Mart_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_LUXURY_BALL
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_REVIVE
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_NONE
	release
	end

HelixTower_1F_EventScript_Buyer::
	msgbox HelixTower_1F_Text_Buyer, MSGBOX_NPC
	end

HelixTower_1F_Text_Buyer:
	.string "Two million for a STARYU?\n"
	.string "I will take three.\p"
	.string "My last one lost its color after\n"
	.string "a month. They said that is\l"
	.string "normal.$"

HelixTower_1F_EventScript_Beauty::
	msgbox HelixTower_1F_Text_Beauty, MSGBOX_NPC
	end

HelixTower_1F_Text_Beauty:
	.string "They all glow so beautifully!\p"
	.string "…But not one of them has blinked\n"
	.string "since I came in.$"

HelixTower_1F_EventScript_Boy::
	msgbox HelixTower_1F_Text_Boy, MSGBOX_NPC
	end

HelixTower_1F_Text_Boy:
	.string "Mom says a real shiny is just\n"
	.string "luck.\p"
	.string "HELIX says luck is for people\n"
	.string "without money.$"

HelixTower_1F_EventScript_Waiting::
	msgbox HelixTower_1F_Text_Waiting, MSGBOX_NPC
	end

HelixTower_1F_Text_Waiting:
	.string "I sold them my MAREEP so that\n"
	.string "they could “improve” it.\p"
	.string "I want to see it again. I have\n"
	.string "been waiting for nine days.$"

HelixTower_1F_EventScript_Worker::
	msgbox HelixTower_1F_Text_Worker, MSGBOX_NPC
	end

HelixTower_1F_Text_Worker:
	.string "I polish the golden helix twice\n"
	.string "a day.\p"
	.string "Funny. It is warm. And at night\n"
	.string "it hums.$"

HelixTower_1F_EventScript_Guard::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_36, HelixTower_1F_Text_GuardIntro, HelixTower_1F_Text_GuardDefeat
	msgbox HelixTower_1F_Text_GuardPost, MSGBOX_AUTOCLOSE
	end

HelixTower_1F_Text_GuardIntro:
	.string "Hold it! The lift is for staff.\n"
	.string "You are that kid from the\l"
	.string "islands!$"

HelixTower_1F_Text_GuardDefeat:
	.string "You are not on the guest list…$"

HelixTower_1F_Text_GuardPost:
	.string "Fine, ride up. The real security\n"
	.string "is waiting on 2F.$"

HelixTower_1F_EventScript_Randall::
	trainerbattle_single TRAINER_ROCKER_RANDALL, HelixTower_1F_Text_RandallIntro, HelixTower_1F_Text_RandallDefeat
	msgbox HelixTower_1F_Text_RandallPost, MSGBOX_AUTOCLOSE
	end

HelixTower_1F_Text_RandallIntro:
	.string "They pay me to play happy tunes\n"
	.string "here. Want a loud one?$"

HelixTower_1F_Text_RandallDefeat:
	.string "Unplugged!$"

HelixTower_1F_Text_RandallPost:
	.string "Between songs I hear thumping.\n"
	.string "From under the floor, man.$"

HelixTower_1F_EventScript_MonMareep::
	msgbox HelixTower_1F_Text_MonMareep, MSGBOX_SIGN
	end

HelixTower_1F_Text_MonMareep:
	.string "SHINY MAREEP\p"
	.string "“Wool that never needs washing.”\n"
	.string "Price: 900,000$"

HelixTower_1F_EventScript_MonStaryu::
	msgbox HelixTower_1F_Text_MonStaryu, MSGBOX_SIGN
	end

HelixTower_1F_Text_MonStaryu:
	.string "SHINY STARYU\p"
	.string "“The jewel of any living room.”\n"
	.string "Price: 2,000,000$"

HelixTower_1F_EventScript_MonRiolu::
	msgbox HelixTower_1F_Text_MonRiolu, MSGBOX_SIGN
	end

HelixTower_1F_Text_MonRiolu:
	.string "SHINY RIOLU\p"
	.string "“Loyal from day one. Guaranteed.”\n"
	.string "Price: 3,500,000$"

HelixTower_1F_EventScript_MonAron::
	msgbox HelixTower_1F_Text_MonAron, MSGBOX_SIGN
	end

HelixTower_1F_Text_MonAron:
	.string "SHINY ARON\p"
	.string "“Factory fresh.”\n"
	.string "…Someone crossed out FACTORY.$"

HelixTower_1F_EventScript_MonMawile::
	msgbox HelixTower_1F_Text_MonMawile, MSGBOX_SIGN
	end

HelixTower_1F_Text_MonMawile:
	.string "SHINY MAWILE\p"
	.string "“Do not tap the glass.”\p"
	.string "Somebody tapped the glass.\n"
	.string "There is a bite mark in it.$"

HelixTower_1F_EventScript_Statue::
	msgbox HelixTower_1F_Text_Statue, MSGBOX_SIGN
	end

HelixTower_1F_Text_Statue:
	.string "THE GOLDEN HELIX\p"
	.string "“We found the future in the sky\n"
	.string "and brought it down to MAREA.”\l"
	.string "OCTAVIAN, founder$"

HelixTower_1F_EventScript_Chart::
	msgbox HelixTower_1F_Text_Chart, MSGBOX_SIGN
	end

HelixTower_1F_Text_Chart:
	.string "SALES THIS YEAR\p"
	.string "The line goes straight up.\n"
	.string "A tiny note says: “WHO CARES?\l"
	.string "SEND IT ALL TO PROJECT APEX.”$"

HelixTower_1F_EventScript_Map::
	msgbox HelixTower_1F_Text_Map, MSGBOX_SIGN
	end

HelixTower_1F_Text_Map:
	.string "A map of MAREA. HELIX offices\n"
	.string "are marked with golden pins.\p"
	.string "There is a pin on every island\n"
	.string "and a tiny black one in the\l"
	.string "volcano MAGMAW.$"
