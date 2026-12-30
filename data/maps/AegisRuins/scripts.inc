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
	goto HelixScene_EventScript_Vector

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

@ --- caves_a additions ---
AegisRuins_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_19, AegisRuins_Text_Grunt4Intro, AegisRuins_Text_Grunt4Defeat
	msgbox AegisRuins_Text_Grunt4Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_Text_Grunt4Intro:
	.string "Stop right there! This hall has\n"
	.string "been closed for a thousand years!$"

AegisRuins_Text_Grunt4Defeat:
	.string "And it is still too open…$"

AegisRuins_Text_Grunt4Post:
	.string "VECTOR is two floors down, in the\n"
	.string "shrine. It never sleeps.$"

AegisRuins_EventScript_Larry::
	trainerbattle_single TRAINER_RUIN_MANIAC_LARRY, AegisRuins_Text_LarryIntro, AegisRuins_Text_LarryDefeat
	msgbox AegisRuins_Text_LarryPost, MSGBOX_AUTOCLOSE
	end

AegisRuins_Text_LarryIntro:
	.string "HELIX nails cables into these\n"
	.string "walls! Are you one of them?$"

AegisRuins_Text_LarryDefeat:
	.string "You fight too fair to be HELIX.$"

AegisRuins_Text_LarryPost:
	.string "Read the stones, all of them. The\n"
	.string "keeper below will ask you things.$"

AegisRuins_EventScript_Stone1::
	msgbox AegisRuins_Text_Stone1, MSGBOX_SIGN
	end

AegisRuins_Text_Stone1:
	.string "“AEGIS is our word for shield.\n"
	.string "Walk softly. It is sleeping.”$"

AegisRuins_EventScript_Stone2::
	msgbox AegisRuins_Text_Stone2, MSGBOX_SIGN
	end

AegisRuins_Text_Stone2:
	.string "“Stone keeps the door. Wings keep\n"
	.string "the sea. You keep the promise.”$"

AegisRuins_EventScript_Guardian::
	msgbox AegisRuins_Text_Guardian, MSGBOX_SIGN
	end

AegisRuins_Text_Guardian:
	.string "A stone keeper with a round shield.\n"
	.string "The eyes seem to follow you.$"

AegisRuins_EventScript_Console::
	msgbox AegisRuins_Text_Console, MSGBOX_SIGN
	end

AegisRuins_Text_Console:
	.string "HELIX FIELD COMPUTER\p"
	.string "“Hall mapped. Keepers: no power\n"
	.string "source found. They still turn.”$"

AegisRuins_EventScript_Altar::
	msgbox AegisRuins_Text_Altar, MSGBOX_SIGN
	end

AegisRuins_Text_Altar:
	.string "A blue glass orb. Something moves\n"
	.string "inside, slow as a tide.$"

AegisRuins_EventScript_ItemKingsRock::
	finditem ITEM_KINGS_ROCK
	end

AegisRuins_EventScript_ItemProtector::
	finditem ITEM_PROTECTOR
	end

AegisRuins_EventScript_ItemMegaGolurkite::
	finditem ITEM_GOLURKITE
	end
