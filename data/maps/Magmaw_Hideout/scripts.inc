Magmaw_Hideout_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_Magmaw_Hideout_OnTransition	@ raid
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

@ --- cave b additions ---
Magmaw_Hideout_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_28, Magmaw_Hideout_Text_Grunt4Intro, Magmaw_Hideout_Text_Grunt4Defeat
	msgbox Magmaw_Hideout_Text_Grunt4Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_Text_Grunt4Intro:
	.string "Nothing back here but broken\n"
	.string "drills. So go away!$"

Magmaw_Hideout_Text_Grunt4Defeat:
	.string "Fine! Look all you want!$"

Magmaw_Hideout_Text_Grunt4Post:
	.string "We dig, the drills melt, we dig\n"
	.string "again. The BOSS wants to reach\l"
	.string "the heart of the mountain.$"

Magmaw_Hideout_EventScript_Panel::
	msgbox Magmaw_Hideout_Text_Panel, MSGBOX_SIGN
	end

Magmaw_Hideout_Text_Panel:
	.string "GATE CONTROL: Lava level normal.\n"
	.string "Visitors today: 1.\p"
	.string "That must be you.$"

Magmaw_Hideout_EventScript_Orders::
	msgbox Magmaw_Hideout_Text_Orders, MSGBOX_SIGN
	end

Magmaw_Hideout_Text_Orders:
	.string "ORDERS: All staff to the lower\n"
	.string "floors. Leave the gate to the\l"
	.string "night guards.\p"
	.string "Signed, CODON.$"

Magmaw_Hideout_EventScript_ItemFullRestore::
	finditem ITEM_FULL_RESTORE
	end

Magmaw_Hideout_EventScript_ItemPpMax::
	finditem ITEM_PP_MAX
	end

@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file
SHF_Magmaw_Hideout_OnTransition:
	call SHF_Hideout1F_Setup
	end
