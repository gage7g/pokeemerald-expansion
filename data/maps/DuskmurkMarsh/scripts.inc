DuskmurkMarsh_MapScripts::
	.byte 0

DuskmurkMarsh_EventScript_Sammy::
	trainerbattle_single TRAINER_BUG_CATCHER_SAMMY, DuskmurkMarsh_Text_SammyIntro, DuskmurkMarsh_Text_SammyDefeat
	msgbox DuskmurkMarsh_Text_SammyPostBattle, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_EventScript_Anthony::
	trainerbattle_single TRAINER_BUG_CATCHER_ANTHONY, DuskmurkMarsh_Text_AnthonyIntro, DuskmurkMarsh_Text_AnthonyDefeat
	msgbox DuskmurkMarsh_Text_AnthonyPostBattle, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_EventScript_ItemGreatBall::
	finditem ITEM_GREAT_BALL
	end

DuskmurkMarsh_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end

DuskmurkMarsh_Text_SammyIntro:
	.string "The marsh bugs are the toughest\n"
	.string "bugs around! Wanna see?$"

DuskmurkMarsh_Text_SammyDefeat:
	.string "Swamped!$"

DuskmurkMarsh_Text_SammyPostBattle:
	.string "My boots are full of mud...$"

DuskmurkMarsh_Text_AnthonyIntro:
	.string "You're not lost, are you? Battle me\n"
	.string "and I'll tell you the way!$"

DuskmurkMarsh_Text_AnthonyDefeat:
	.string "Oof. Okay, okay.$"

DuskmurkMarsh_Text_AnthonyPostBattle:
	.string "Head south to get back to DUSKMURK.$"

@ --- gen4 additions ---
DuskmurkMarsh_EventScript_Colton::
	trainerbattle_single TRAINER_BUG_CATCHER_COLTON, DuskmurkMarsh_Text_ColtonIntro, DuskmurkMarsh_Text_ColtonDefeat
	msgbox DuskmurkMarsh_Text_ColtonPost, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_Text_ColtonIntro:
	.string "Shh! You scared off a SURSKIT!$"

DuskmurkMarsh_Text_ColtonDefeat:
	.string "Now you scared off my team too!$"

DuskmurkMarsh_Text_ColtonPost:
	.string "The bugs all sit on the west shore,\n"
	.string "away from the plank bridge.$"

DuskmurkMarsh_EventScript_Greg::
	trainerbattle_single TRAINER_BUG_CATCHER_GREG, DuskmurkMarsh_Text_GregIntro, DuskmurkMarsh_Text_GregDefeat
	msgbox DuskmurkMarsh_Text_GregPost, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_Text_GregIntro:
	.string "That tunnel is dark. My bugs glow!\n"
	.string "Want to see?$"

DuskmurkMarsh_Text_GregDefeat:
	.string "Lights out...$"

DuskmurkMarsh_Text_GregPost:
	.string "The tunnel goes right under the\n"
	.string "island and out into the canyon.$"

DuskmurkMarsh_EventScript_Mark::
	trainerbattle_single TRAINER_POKEMANIAC_MARK, DuskmurkMarsh_Text_MarkIntro, DuskmurkMarsh_Text_MarkDefeat
	msgbox DuskmurkMarsh_Text_MarkPost, MSGBOX_AUTOCLOSE
	end

DuskmurkMarsh_Text_MarkIntro:
	.string "You cut your way in here too?\n"
	.string "Then you know what lives here!$"

DuskmurkMarsh_Text_MarkDefeat:
	.string "Dragged under!$"

DuskmurkMarsh_Text_MarkPost:
	.string "Slimy things live in this pool.\n"
	.string "I come to look at them. Quietly.$"

DuskmurkMarsh_EventScript_Hermit::
	lock
	faceplayer
	goto_if_set FLAG_DUSKMURK_MARSH_HERMIT_GIFT, DuskmurkMarsh_EventScript_HermitAfter
	msgbox DuskmurkMarsh_Text_Hermit
	checkitemspace ITEM_DUSK_BALL, 3
	goto_if_eq VAR_RESULT, FALSE, DuskmurkMarsh_EventScript_HermitFull
	giveitem ITEM_DUSK_BALL, 3
	setflag FLAG_DUSKMURK_MARSH_HERMIT_GIFT
	release
	end

DuskmurkMarsh_EventScript_HermitFull::
	msgbox DuskmurkMarsh_Text_HermitFull
	release
	end

DuskmurkMarsh_EventScript_HermitAfter::
	msgbox DuskmurkMarsh_Text_HermitAfter
	release
	end

DuskmurkMarsh_Text_Hermit:
	.string "Hm? A visitor. It has been years.\p"
	.string "I left the city to get away from\n"
	.string "HELIX and its shiny signs.\p"
	.string "Take these. They work best where\n"
	.string "the light does not reach.$"

DuskmurkMarsh_Text_HermitFull:
	.string "Your BAG is full! Make some room\n"
	.string "and come back.$"

DuskmurkMarsh_Text_HermitAfter:
	.string "Red trees mark the old burial\n"
	.string "islands. The best things grow there.$"

DuskmurkMarsh_EventScript_Ranger::
	msgbox DuskmurkMarsh_Text_Ranger, MSGBOX_NPC
	end

DuskmurkMarsh_Text_Ranger:
	.string "The planks are old, but they hold.\n"
	.string "Straight over the lake, then east.\p"
	.string "The long way round the west shore is\n"
	.string "full of tall grass, but you may\l"
	.string "find a clearing there.$"

DuskmurkMarsh_EventScript_ItemBigRoot::
	finditem ITEM_BIG_ROOT
	end
