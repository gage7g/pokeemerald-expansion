FrostbiteCavern_MapScripts::
	.byte 0

FrostbiteCavern_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_4, FrostbiteCavern_Text_Grunt1Intro, FrostbiteCavern_Text_GruntDefeat
	msgbox FrostbiteCavern_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_5, FrostbiteCavern_Text_Grunt2Intro, FrostbiteCavern_Text_GruntDefeat
	msgbox FrostbiteCavern_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_6, FrostbiteCavern_Text_Grunt3Intro, FrostbiteCavern_Text_GruntDefeat
	msgbox FrostbiteCavern_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_EventScript_Locus::
	lock
	faceplayer
	msgbox FrostbiteCavern_Text_LocusIntro
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_1, FrostbiteCavern_Text_LocusDefeat
	msgbox FrostbiteCavern_Text_LocusAfter
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_FROSTBITE_LOCUS
	fadescreen FADE_FROM_BLACK
	release
	end

FrostbiteCavern_EventScript_ItemUltraBall::
	finditem ITEM_ULTRA_BALL
	end

FrostbiteCavern_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

FrostbiteCavern_Text_GruntDefeat:
	.string "Too cold to fight properly…$"

FrostbiteCavern_Text_Grunt1Intro:
	.string "Hey! This cavern belongs to\n"
	.string "HELIX now. Turn around!$"

FrostbiteCavern_Text_Grunt1Post:
	.string "The ice down here keeps old\n"
	.string "POKéMON cells perfectly fresh.$"

FrostbiteCavern_Text_Grunt2Intro:
	.string "ADMIN LOCUS said nobody gets in.\n"
	.string "Nobody means YOU!$"

FrostbiteCavern_Text_Grunt2Post:
	.string "LOCUS doesn't yell. That's what\n"
	.string "makes LOCUS scary.$"

FrostbiteCavern_Text_Grunt3Intro:
	.string "I'm freezing out here guarding\n"
	.string "this hall. At least battle me!$"

FrostbiteCavern_Text_Grunt3Post:
	.string "Go on. LOCUS is right up there.$"

FrostbiteCavern_Text_LocusIntro:
	.string "LOCUS: So GENE couldn't stop you.\p"
	.string "Every gene has its place, child.\n"
	.string "Yours is not here.\p"
	.string "Let me show you where it is!$"

FrostbiteCavern_Text_LocusDefeat:
	.string "LOCUS: …An error in the sequence.$"

FrostbiteCavern_Text_LocusAfter:
	.string "LOCUS: The samples are already on\n"
	.string "their way to DUNE SCAR.\p"
	.string "VECTOR will not be as patient\n"
	.string "as I was.$"

@ --- cave b additions ---
FrostbiteCavern_EventScript_Gilbert::
	trainerbattle_single TRAINER_COOLTRAINER_GILBERT, FrostbiteCavern_Text_GilbertIntro, FrostbiteCavern_Text_GilbertDefeat
	msgbox FrostbiteCavern_Text_GilbertPost, MSGBOX_AUTOCLOSE
	end

FrostbiteCavern_Text_GilbertIntro:
	.string "My beard froze solid an hour ago.\p"
	.string "A hot battle will thaw it!$"

FrostbiteCavern_Text_GilbertDefeat:
	.string "Now my pride is frozen, too.$"

FrostbiteCavern_Text_GilbertPost:
	.string "HELIX carries boxes up and down\n"
	.string "that ladder all night long.\p"
	.string "The boxes hum. Boxes should\n"
	.string "not hum.$"

FrostbiteCavern_EventScript_ItemNeverMeltIce::
	finditem ITEM_NEVER_MELT_ICE
	end

FrostbiteCavern_EventScript_CrateNote::
	msgbox FrostbiteCavern_Text_CrateNote, MSGBOX_SIGN
	end

FrostbiteCavern_Text_CrateNote:
	.string "HELIX SAMPLE 12: ICE CORE\n"
	.string "Keep below zero at all times.\p"
	.string "Someone added: “So do we.”$"
