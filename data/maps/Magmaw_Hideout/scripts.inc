Magmaw_Hideout_MapScripts::
	.byte 0

Magmaw_Hideout_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_10, Magmaw_Hideout_Text_Grunt1Intro, Magmaw_Hideout_Text_Grunt1Defeat
	msgbox Magmaw_Hideout_Text_Grunt1Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_Text_Grunt1Intro:
	.string "How did you get here?!$"

Magmaw_Hideout_Text_Grunt1Defeat:
	.string "Sound the alarm!$"

Magmaw_Hideout_Text_Grunt1Post:
	.string "The BOSS is not here.\n"
	.string "You're too late, kid.$"

Magmaw_Hideout_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_11, Magmaw_Hideout_Text_Grunt2Intro, Magmaw_Hideout_Text_Grunt2Defeat
	msgbox Magmaw_Hideout_Text_Grunt2Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_Text_Grunt2Intro:
	.string "This is HELIX's real home!\n"
	.string "You don't belong!$"

Magmaw_Hideout_Text_Grunt2Defeat:
	.string "Impossible…$"

Magmaw_Hideout_Text_Grunt2Post:
	.string "The cells are down below.\n"
	.string "Nobody gets out of them.$"

Magmaw_Hideout_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_12, Magmaw_Hideout_Text_Grunt3Intro, Magmaw_Hideout_Text_Grunt3Defeat
	msgbox Magmaw_Hideout_Text_Grunt3Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_Text_Grunt3Intro:
	.string "The lab is off limits!$"

Magmaw_Hideout_Text_Grunt3Defeat:
	.string "My samples!$"

Magmaw_Hideout_Text_Grunt3Post:
	.string "The lab goes deeper than you\n"
	.string "could ever imagine.$"

