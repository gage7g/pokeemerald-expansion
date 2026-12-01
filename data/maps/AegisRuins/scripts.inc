AegisRuins_MapScripts::
	.byte 0

AegisRuins_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_7, AegisRuins_Text_Grunt1Intro, AegisRuins_Text_GruntDefeat
	msgbox AegisRuins_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_8, AegisRuins_Text_Grunt2Intro, AegisRuins_Text_GruntDefeat
	msgbox AegisRuins_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_9, AegisRuins_Text_Grunt3Intro, AegisRuins_Text_GruntDefeat
	msgbox AegisRuins_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_EventScript_Vector::
	lock
	faceplayer
	msgbox AegisRuins_Text_VectorIntro
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_1, AegisRuins_Text_VectorDefeat
	msgbox AegisRuins_Text_VectorAfter
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_AEGIS_VECTOR
	fadescreen FADE_FROM_BLACK
	release
	end

AegisRuins_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

AegisRuins_EventScript_ItemStarPiece::
	finditem ITEM_STAR_PIECE
	end

AegisRuins_Text_GruntDefeat:
	.string "The ruins are cursed, I swear!$"

AegisRuins_Text_Grunt1Intro:
	.string "You got past the guard?\n"
	.string "You won't get past me!$"

AegisRuins_Text_Grunt1Post:
	.string "The walls have carvings of a big\n"
	.string "bird guarding the islands.$"

AegisRuins_Text_Grunt2Intro:
	.string "These ruins are full of old\n"
	.string "secrets. And they're ours now!$"

AegisRuins_Text_Grunt2Post:
	.string "VECTOR gives me the creeps.\n"
	.string "That face is just a screen!$"

AegisRuins_Text_Grunt3Intro:
	.string "I'm scanning the shrine. Don't\n"
	.string "mess up my readings!$"

AegisRuins_Text_Grunt3Post:
	.string "The readings say something in\n"
	.string "here protected MAREA long ago.$"

AegisRuins_Text_VectorIntro:
	.string "VECTOR: …Unknown subject detected.\p"
	.string "GENE and LOCUS logged your\n"
	.string "interference. Probability you\l"
	.string "leave here: low.\p"
	.string "Starting removal.$"

AegisRuins_Text_VectorDefeat:
	.string "VECTOR: Error. Error. Recalculating…$"

AegisRuins_Text_VectorAfter:
	.string "VECTOR: The shrine data is already\n"
	.string "uploaded to the tower in LUMARA.\p"
	.string "CODON will finish what I started.$"
