Magmaw_Hideout_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_Magmaw_Hideout_B1F_OnTransition	@ raid
	.byte 0

Magmaw_Hideout_B1F_EventScript_Grunt5::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_29, Magmaw_Hideout_B1F_Text_Grunt5Intro, Magmaw_Hideout_B1F_Text_Grunt5Defeat
	msgbox Magmaw_Hideout_B1F_Text_Grunt5Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B1F_Text_Grunt5Intro:
	.string "The machines are so loud that\n"
	.string "nobody will hear you scream!$"

Magmaw_Hideout_B1F_Text_Grunt5Defeat:
	.string "WHAT? I SAID, I LOST!$"

Magmaw_Hideout_B1F_Text_Grunt5Post:
	.string "These engines run on the heat of\n"
	.string "the mountain, day and night.$"

Magmaw_Hideout_B1F_EventScript_Gideon::
	trainerbattle_single TRAINER_SCIENTIST_GIDEON, Magmaw_Hideout_B1F_Text_GideonIntro, Magmaw_Hideout_B1F_Text_GideonDefeat
	msgbox Magmaw_Hideout_B1F_Text_GideonPost, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B1F_Text_GideonIntro:
	.string "Careful! One spark and the whole\n"
	.string "hall goes up!$"

Magmaw_Hideout_B1F_Text_GideonDefeat:
	.string "Phew. No sparks.$"

Magmaw_Hideout_B1F_Text_GideonPost:
	.string "The power all goes to one door on\n"
	.string "the lowest floor. Not a lab. Not\l"
	.string "a cell. One door.$"

Magmaw_Hideout_B1F_EventScript_Grunt6::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_30, Magmaw_Hideout_B1F_Text_Grunt6Intro, Magmaw_Hideout_B1F_Text_Grunt6Defeat
	msgbox Magmaw_Hideout_B1F_Text_Grunt6Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B1F_Text_Grunt6Intro:
	.string "I come up here to nap! Now look\n"
	.string "what you did!$"

Magmaw_Hideout_B1F_Text_Grunt6Defeat:
	.string "Back to sleep…$"

Magmaw_Hideout_B1F_Text_Grunt6Post:
	.string "Nobody checks this ledge. That is\n"
	.string "why I hide my snacks here.$"

Magmaw_Hideout_B1F_EventScript_Grunt7::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_31, Magmaw_Hideout_B1F_Text_Grunt7Intro, Magmaw_Hideout_B1F_Text_Grunt7Defeat
	msgbox Magmaw_Hideout_B1F_Text_Grunt7Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B1F_Text_Grunt7Intro:
	.string "Nobody goes down to the cells\n"
	.string "without a pass from CODON!$"

Magmaw_Hideout_B1F_Text_Grunt7Defeat:
	.string "I never saw you. Got it?$"

Magmaw_Hideout_B1F_Text_Grunt7Post:
	.string "It is hot down there. And quiet.\n"
	.string "I hate the quiet.$"

Magmaw_Hideout_B1F_EventScript_ItemBlackSludge::
	finditem ITEM_BLACK_SLUDGE
	end

Magmaw_Hideout_B1F_EventScript_ItemMetalCoat::
	finditem ITEM_METAL_COAT
	end

Magmaw_Hideout_B1F_EventScript_ItemMaxElixir::
	finditem ITEM_MAX_ELIXIR
	end

Magmaw_Hideout_B1F_EventScript_ItemMagnet::
	finditem ITEM_MAGNET
	end

Magmaw_Hideout_B1F_EventScript_Board::
	msgbox Magmaw_Hideout_B1F_Text_Board, MSGBOX_SIGN
	end

Magmaw_Hideout_B1F_Text_Board:
	.string "SUBJECT D changes shape again.\n"
	.string "It copies every shine we feed it.\p"
	.string "In red: WHO IS FEEDING WHOM?$"

Magmaw_Hideout_B1F_EventScript_Computer::
	msgbox Magmaw_Hideout_B1F_Text_Computer, MSGBOX_SIGN
	end

Magmaw_Hideout_B1F_Text_Computer:
	.string "MAIL FROM: VECTOR\p"
	.string "My old body could not finish the\n"
	.string "work. This new one never sleeps.$"

Magmaw_Hideout_B1F_EventScript_Meter::
	msgbox Magmaw_Hideout_B1F_Text_Meter, MSGBOX_SIGN
	end

Magmaw_Hideout_B1F_Text_Meter:
	.string "POWER USE: Lights 2, Lab 9,\n"
	.string "LOWEST DOOR 89.$"

Magmaw_Hideout_B1F_EventScript_Diary::
	msgbox Magmaw_Hideout_B1F_Text_Diary, MSGBOX_SIGN
	end

Magmaw_Hideout_B1F_Text_Diary:
	.string "A diary lies open.\p"
	.string "“Day 212. The voice in the rock\n"
	.string "said my name. I told the BOSS.\p"
	.string "The BOSS said: I know. It says\n"
	.string "mine, too.”$"

Magmaw_Hideout_B1F_EventScript_Log::
	msgbox Magmaw_Hideout_B1F_Text_Log, MSGBOX_SIGN
	end

Magmaw_Hideout_B1F_Text_Log:
	.string "GUARD LOG: The ones in the cells\n"
	.string "dig from six to six.\p"
	.string "If one falls, wake another.$"

@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file
SHF_Magmaw_Hideout_B1F_OnTransition:
	call SHF_HideoutB1F_Setup
	end
