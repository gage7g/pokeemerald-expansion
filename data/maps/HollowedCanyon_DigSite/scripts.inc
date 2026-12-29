HollowedCanyon_DigSite_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, HollowedCanyon_DigSite_OnLoad
	.byte 0

HollowedCanyon_DigSite_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT, HollowedCanyon_DigSite_Text_Grunt1Intro, HollowedCanyon_DigSite_Text_GruntDefeat
	msgbox HollowedCanyon_DigSite_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_2, HollowedCanyon_DigSite_Text_Grunt2Intro, HollowedCanyon_DigSite_Text_GruntDefeat
	msgbox HollowedCanyon_DigSite_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_3, HollowedCanyon_DigSite_Text_Grunt3Intro, HollowedCanyon_DigSite_Text_GruntDefeat
	msgbox HollowedCanyon_DigSite_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_EventScript_Gene::
	goto HelixScene_EventScript_Gene

HollowedCanyon_DigSite_EventScript_ItemRevive::
	finditem ITEM_REVIVE
	end

HollowedCanyon_DigSite_EventScript_ItemNugget::
	finditem ITEM_NUGGET
	end

HollowedCanyon_DigSite_Text_GruntDefeat:
	.string "Ugh! The boss won't like this.$"

HollowedCanyon_DigSite_Text_Grunt1Intro:
	.string "A kid in the dig site?\n"
	.string "HELIX doesn't do visitors!$"

HollowedCanyon_DigSite_Text_Grunt1Post:
	.string "We're digging up old fossils.\n"
	.string "Their DNA is worth a fortune!$"

HollowedCanyon_DigSite_Text_Grunt2Intro:
	.string "You can't be down here!\n"
	.string "This is company property!$"

HollowedCanyon_DigSite_Text_Grunt2Post:
	.string "ADMIN GENE is in the back.\n"
	.string "She'll put you in your place.$"

HollowedCanyon_DigSite_Text_Grunt3Intro:
	.string "Last line before ADMIN GENE!\n"
	.string "You're not getting past me!$"

HollowedCanyon_DigSite_Text_Grunt3Post:
	.string "Go on, then. It's your funeral.$"

HollowedCanyon_DigSite_Text_GeneIntro:
	.string "GENE: So you're the kid who keeps\n"
	.string "poking around our business.\p"
	.string "Every fossil in this canyon holds\n"
	.string "old DNA. Our shinies need it.\p"
	.string "I can't let you mess that up!$"

HollowedCanyon_DigSite_Text_GeneDefeat:
	.string "GENE: Tch… Not bad at all.$"

HollowedCanyon_DigSite_Text_GeneAfter:
	.string "GENE: Fine. We already took what\n"
	.string "we came for.\p"
	.string "HELIX has bases on every island.\n"
	.string "You can't stop all of them!$"

@ --- caves_a additions ---
HollowedCanyon_DigSite_OnLoad:
	call_if_set FLAG_DIG_SITE_GATE_OPEN, HollowedCanyon_DigSite_EventScript_OpenGate
	end

HollowedCanyon_DigSite_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_13, HollowedCanyon_DigSite_Text_Grunt4Intro, HollowedCanyon_DigSite_Text_Grunt4Defeat
	msgbox HollowedCanyon_DigSite_Text_Grunt4Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_Text_Grunt4Intro:
	.string "Break time is over! Finally,\n"
	.string "something fun to do!$"

HollowedCanyon_DigSite_Text_Grunt4Defeat:
	.string "Back to digging…$"

HollowedCanyon_DigSite_Text_Grunt4Post:
	.string "That big skeleton? Found it on\n"
	.string "day three.\p"
	.string "ADMIN GENE only wanted one tooth.$"

HollowedCanyon_DigSite_EventScript_Grunt5::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_14, HollowedCanyon_DigSite_Text_Grunt5Intro, HollowedCanyon_DigSite_Text_Grunt5Defeat
	msgbox HollowedCanyon_DigSite_Text_Grunt5Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_Text_Grunt5Intro:
	.string "Who let you up on the deck? Hard\n"
	.string "hats only!$"

HollowedCanyon_DigSite_Text_Grunt5Defeat:
	.string "My hat! My pride!$"

HollowedCanyon_DigSite_Text_Grunt5Post:
	.string "The lab is down the ladder. The\n"
	.string "tanks down there give me chills.$"

HollowedCanyon_DigSite_EventScript_Grunt6::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_15, HollowedCanyon_DigSite_Text_Grunt6Intro, HollowedCanyon_DigSite_Text_Grunt6Defeat
	msgbox HollowedCanyon_DigSite_Text_Grunt6Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_Text_Grunt6Intro:
	.string "The lab is off limits! Turn\n"
	.string "around, kid!$"

HollowedCanyon_DigSite_Text_Grunt6Defeat:
	.string "You turned ME around!$"

HollowedCanyon_DigSite_Text_Grunt6Post:
	.string "There is a second way out of the\n"
	.string "lab. A steel gate shuts it off.\p"
	.string "You can only open it from below.$"

HollowedCanyon_DigSite_EventScript_Worker::
	msgbox HollowedCanyon_DigSite_Text_Worker, MSGBOX_NPC
	end

HollowedCanyon_DigSite_Text_Worker:
	.string "I am just a digger. HELIX pays\n"
	.string "double, so I do not ask much.\p"
	.string "But why bury a dig this big under\n"
	.string "guards? It is only old bones…$"

HollowedCanyon_DigSite_EventScript_Sign::
	msgbox HollowedCanyon_DigSite_Text_Sign, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_Text_Sign:
	.string "HELIX CORPORATION\p"
	.string "“Shining a light on the past!”\p"
	.string "Somebody wrote under it:\n"
	.string "“Then why do we dig in the dark?”$"

HollowedCanyon_DigSite_EventScript_Bones::
	msgbox HollowedCanyon_DigSite_Text_Bones, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_Text_Bones:
	.string "A giant sea POKéMON, turned to\n"
	.string "stone. The canyon was an ocean once.\p"
	.string "One tooth has been sawed off.$"

HollowedCanyon_DigSite_EventScript_Rota::
	msgbox HollowedCanyon_DigSite_Text_Rota, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_Text_Rota:
	.string "SHIFT PLAN\p"
	.string "“Night team: carry the crater box\n"
	.string "to the boat. No lights. No talk.”$"

HollowedCanyon_DigSite_EventScript_Gate::
	msgbox HollowedCanyon_DigSite_Text_Gate, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_Text_Gate:
	.string "A steel gate with HELIX stripes.\n"
	.string "There is no handle on this side.$"

HollowedCanyon_DigSite_EventScript_ItemOldAmber::
	finditem ITEM_OLD_AMBER
	end

HollowedCanyon_DigSite_EventScript_ItemRareBone::
	finditem ITEM_RARE_BONE
	end

HollowedCanyon_DigSite_EventScript_OpenGate::
	setmetatile 16, 34, 0x281, FALSE
	setmetatile 16, 35, 0x281, FALSE
	return
