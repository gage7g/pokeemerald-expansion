Magmaw_Hideout_B2F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, SHF_Magmaw_Hideout_B2F_OnLoadMap	@ raid
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_Magmaw_Hideout_B2F_OnTransition	@ raid
	.byte 0

Magmaw_Hideout_B2F_EventScript_Keeper::
	msgbox Magmaw_Hideout_B2F_Text_Keeper, MSGBOX_NPC
	end

Magmaw_Hideout_B2F_Text_Keeper:
	.string "They took my AMPHAROS because it\n"
	.string "was shiny. The very next day it\l"
	.string "had the wrong color.\p"
	.string "That one is not my AMPHAROS.$"

Magmaw_Hideout_B2F_EventScript_Fighter::
	msgbox Magmaw_Hideout_B2F_Text_Fighter, MSGBOX_NPC
	end

Magmaw_Hideout_B2F_Text_Fighter:
	.string "We dig from six to six. The rock\n"
	.string "is warm, like something breathing.\p"
	.string "Keep your head down and your\n"
	.string "friends close. That is how you\l"
	.string "last in here.$"

Magmaw_Hideout_B2F_EventScript_Scholar::
	msgbox Magmaw_Hideout_B2F_Text_Scholar, MSGBOX_NPC
	end

Magmaw_Hideout_B2F_Text_Scholar:
	.string "I kept the books in the HELIX\n"
	.string "tower. Every number, every night.\p"
	.string "Then I asked where one payment\n"
	.string "went. The next day I was here.\p"
	.string "All of it goes to one place.\n"
	.string "Behind the red door.$"

Magmaw_Hideout_B2F_EventScript_Boy::
	msgbox Magmaw_Hideout_B2F_Text_Boy, MSGBOX_NPC
	end

Magmaw_Hideout_B2F_Text_Boy:
	.string "I am not scared! My big sister\n"
	.string "is a gym trainer in LUMARA.\p"
	.string "She will come. Or you did. That\n"
	.string "counts, too!$"

Magmaw_Hideout_B2F_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_MAGMAW_PRISONER_WATER, Magmaw_Hideout_B2F_EventScript_CaptainAfter
	msgbox Magmaw_Hideout_B2F_Text_CaptainAsk
	checkitem ITEM_FRESH_WATER
	goto_if_eq VAR_RESULT, FALSE, Magmaw_Hideout_B2F_EventScript_CaptainEnd
	removeitem ITEM_FRESH_WATER
	msgbox Magmaw_Hideout_B2F_Text_CaptainThanks
	giveitem ITEM_PP_MAX
	goto_if_eq VAR_RESULT, FALSE, Magmaw_Hideout_B2F_EventScript_CaptainNoRoom
	setflag FLAG_MAGMAW_PRISONER_WATER
	goto Magmaw_Hideout_B2F_EventScript_CaptainAfter

Magmaw_Hideout_B2F_EventScript_CaptainNoRoom::
	additem ITEM_FRESH_WATER
	msgbox Magmaw_Hideout_B2F_Text_CaptainNoRoom
	release
	end

Magmaw_Hideout_B2F_EventScript_CaptainAfter::
	msgbox Magmaw_Hideout_B2F_Text_CaptainAfter
Magmaw_Hideout_B2F_EventScript_CaptainEnd::
	release
	end

Magmaw_Hideout_B2F_Text_CaptainAsk:
	.string "I sailed the ferry until HELIX\n"
	.string "wanted my ship.\p"
	.string "So hot in here… I would trade my\n"
	.string "last treasure for one sip of\l"
	.string "FRESH WATER.$"

Magmaw_Hideout_B2F_Text_CaptainThanks:
	.string "Ahh! Cold as the open sea!\n"
	.string "Here, I hid this in my boot.$"

Magmaw_Hideout_B2F_Text_CaptainNoRoom:
	.string "Your BAG is full. Keep the water\n"
	.string "until you have room.$"

Magmaw_Hideout_B2F_Text_CaptainAfter:
	.string "Crates go out by ship, people come\n"
	.string "in by ship.\p"
	.string "Whoever owns the harbor owns\n"
	.string "MAREA. Remember that.$"

Magmaw_Hideout_B2F_EventScript_Grunt8::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_32, Magmaw_Hideout_B2F_Text_Grunt8Intro, Magmaw_Hideout_B2F_Text_Grunt8Defeat
	msgbox Magmaw_Hideout_B2F_Text_Grunt8Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B2F_Text_Grunt8Intro:
	.string "A visitor? Pick a cell. They are\n"
	.string "all lovely this time of year!$"

Magmaw_Hideout_B2F_Text_Grunt8Defeat:
	.string "You broke my good mood.$"

Magmaw_Hideout_B2F_Text_Grunt8Post:
	.string "Cell six has a draft. We cannot\n"
	.string "find out where it comes from.$"

Magmaw_Hideout_B2F_EventScript_Grunt9::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_33, Magmaw_Hideout_B2F_Text_Grunt9Intro, Magmaw_Hideout_B2F_Text_Grunt9Defeat
	msgbox Magmaw_Hideout_B2F_Text_Grunt9Post, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B2F_Text_Grunt9Intro:
	.string "Hey! This is a break room! I am\n"
	.string "on a break!$"

Magmaw_Hideout_B2F_Text_Grunt9Defeat:
	.string "Worst break ever.$"

Magmaw_Hideout_B2F_Text_Grunt9Post:
	.string "The BOSS talks to the red door at\n"
	.string "night. And then listens.$"

Magmaw_Hideout_B2F_EventScript_Jerry::
	trainerbattle_single TRAINER_SCIENTIST_JERRY, Magmaw_Hideout_B2F_Text_JerryIntro, Magmaw_Hideout_B2F_Text_JerryDefeat
	msgbox Magmaw_Hideout_B2F_Text_JerryPost, MSGBOX_AUTOCLOSE
	end

Magmaw_Hideout_B2F_Text_JerryIntro:
	.string "Deeper! The signal is right below\n"
	.string "us! Do not interrupt!$"

Magmaw_Hideout_B2F_Text_JerryDefeat:
	.string "The signal… it laughed.$"

Magmaw_Hideout_B2F_Text_JerryPost:
	.string "It started as a rock from space.\n"
	.string "Now it asks for more shinies by\l"
	.string "their names.$"

Magmaw_Hideout_B2F_EventScript_DoorGuard::
	msgbox Magmaw_Hideout_B2F_Text_DoorGuard, MSGBOX_NPC
	end

Magmaw_Hideout_B2F_Text_DoorGuard:
	.string "The red door opens for the BOSS\n"
	.string "and for nobody else.\p"
	.string "You feel that hum in your teeth?\n"
	.string "It feels you, too.$"

Magmaw_Hideout_B2F_EventScript_Door::
	msgbox Magmaw_Hideout_B2F_Text_Door, MSGBOX_SIGN
	end

Magmaw_Hideout_B2F_Text_Door:
	.string "A heavy red door. No handle, no\n"
	.string "lock, no keyhole.\p"
	.string "Something hums on the other side.\n"
	.string "It almost sounds like a word.$"

Magmaw_Hideout_B2F_EventScript_Plans::
	msgbox Magmaw_Hideout_B2F_Text_Plans, MSGBOX_SIGN
	end

Magmaw_Hideout_B2F_Text_Plans:
	.string "CELL PLAN: five full, one empty.\n"
	.string "Reserved for: “the troublemaker”.\p"
	.string "There is a sketch. It looks a lot\n"
	.string "like you.$"

Magmaw_Hideout_B2F_EventScript_Mail::
	msgbox Magmaw_Hideout_B2F_Text_Mail, MSGBOX_SIGN
	end

Magmaw_Hideout_B2F_Text_Mail:
	.string "FROM GENE: Stop naming the ones\n"
	.string "in the cells. They are numbers.\p"
	.string "FROM LOCUS: They were people when\n"
	.string "they came in.$"

Magmaw_Hideout_B2F_EventScript_ItemBigNugget::
	finditem ITEM_BIG_NUGGET
	end

Magmaw_Hideout_B2F_EventScript_ItemHardStone::
	finditem ITEM_HARD_STONE
	end

Magmaw_Hideout_B2F_EventScript_ItemMaxPotion::
	finditem ITEM_MAX_POTION
	end

Magmaw_Hideout_B2F_EventScript_ItemFullRestore::
	finditem ITEM_FULL_RESTORE
	end

@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file
SHF_Magmaw_Hideout_B2F_OnTransition:
	call SHF_HideoutB2F_Setup
	end

SHF_Magmaw_Hideout_B2F_OnLoadMap:
	call SHF_HideoutB2F_OnLoad
	end
