HollowedCanyon_DigSite_MapScripts::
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
