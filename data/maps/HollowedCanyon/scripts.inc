HollowedCanyon_MapScripts::
	.byte 0

HollowedCanyon_EventScript_Sign::
	msgbox HollowedCanyon_Text_Sign, MSGBOX_SIGN
	end

HollowedCanyon_EventScript_Hiker::
	trainerbattle_single TRAINER_HIKER_MARCOS, HollowedCanyon_Text_HikerIntro, HollowedCanyon_Text_HikerDefeat
	msgbox HollowedCanyon_Text_HikerPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_EventScript_Picnicker::
	trainerbattle_single TRAINER_PICNICKER_ALMA, HollowedCanyon_Text_PicnickerIntro, HollowedCanyon_Text_PicnickerDefeat
	msgbox HollowedCanyon_Text_PicnickerPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_EventScript_Camper::
	trainerbattle_single TRAINER_CAMPER_FLINT, HollowedCanyon_Text_CamperIntro, HollowedCanyon_Text_CamperDefeat
	msgbox HollowedCanyon_Text_CamperPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_EventScript_Guard::
	lock
	faceplayer
	goto_if_set FLAG_BADGE02_GET, HollowedCanyon_EventScript_GuardMoves
	msgbox HollowedCanyon_Text_GuardNoBadge
	closemessage
	applymovement VAR_LAST_TALKED, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

HollowedCanyon_EventScript_GuardMoves::
	msgbox HollowedCanyon_Text_GuardMoves
	closemessage
	applymovement VAR_LAST_TALKED, HollowedCanyon_Movement_GuardAside
	waitmovement 0
	removeobject VAR_LAST_TALKED
	setflag FLAG_HIDE_HOLLOWED_CANYON_GUARD
	release
	end

HollowedCanyon_Movement_GuardAside:
	walk_right
	walk_right
	walk_down
	step_end

HollowedCanyon_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end

HollowedCanyon_EventScript_ItemHyperPotion::
	finditem ITEM_HYPER_POTION
	end

HollowedCanyon_Text_Sign:
	.string "HOLLOWED CANYON\n"
	.string "Watch your step on the ledges.$"

HollowedCanyon_Text_HikerIntro:
	.string "These red rocks are older than\n"
	.string "anyone! Let's rock and roll!$"

HollowedCanyon_Text_HikerDefeat:
	.string "Crumbled like sandstone…$"

HollowedCanyon_Text_HikerPost:
	.string "Those white-coat folks dug into the\n"
	.string "big mesa up north. What for?$"

HollowedCanyon_Text_PicnickerIntro:
	.string "A picnic in the canyon! Want to\n"
	.string "battle before lunch?$"

HollowedCanyon_Text_PicnickerDefeat:
	.string "I lost my appetite…$"

HollowedCanyon_Text_PicnickerPost:
	.string "Jump down the ledges and you're\n"
	.string "back on the canyon floor fast.$"

HollowedCanyon_Text_CamperIntro:
	.string "I'm camping out here all week!\n"
	.string "My POKéMON are tough as stone!$"

HollowedCanyon_Text_CamperDefeat:
	.string "Not tough enough, I guess.$"

HollowedCanyon_Text_CamperPost:
	.string "At night you can hear drilling\n"
	.string "from inside the rocks…$"

HollowedCanyon_Text_GuardNoBadge:
	.string "HELIX CORPORATION dig site.\n"
	.string "No visitors. Scram, kid!$"

HollowedCanyon_Text_GuardMoves:
	.string "Huh? That's MARLEY's badge…\p"
	.string "…Fine. ADMIN GENE will deal with\n"
	.string "you herself. Go on in, if you dare.$"

@ --- gen4 additions ---
HollowedCanyon_EventScript_Liam::
	trainerbattle_single TRAINER_CAMPER_LIAM, HollowedCanyon_Text_LiamIntro, HollowedCanyon_Text_LiamDefeat
	msgbox HollowedCanyon_Text_LiamPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_Text_LiamIntro:
	.string "I climbed down and now I cannot get\n"
	.string "back up! Battle me!$"

HollowedCanyon_Text_LiamDefeat:
	.string "Today is not my day.$"

HollowedCanyon_Text_LiamPost:
	.string "The ledge in this pass only goes\n"
	.string "one way: down to the river.$"

HollowedCanyon_EventScript_Herman::
	trainerbattle_single TRAINER_POKEMANIAC_HERMAN, HollowedCanyon_Text_HermanIntro, HollowedCanyon_Text_HermanDefeat
	msgbox HollowedCanyon_Text_HermanPost, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_Text_HermanIntro:
	.string "Fossils! Bones! Teeth!\n"
	.string "This river bed has them all!$"

HollowedCanyon_Text_HermanDefeat:
	.string "Extinct...$"

HollowedCanyon_Text_HermanPost:
	.string "A long time ago this whole valley\n"
	.string "was under water.$"

HollowedCanyon_EventScript_Prospector::
	lock
	faceplayer
	goto_if_set FLAG_HOLLOWED_CANYON_PROSPECTOR_QUEST, HollowedCanyon_EventScript_ProspectorAfter
	checkitem ITEM_RED_SHARD
	goto_if_eq VAR_RESULT, TRUE, HollowedCanyon_EventScript_ProspectorHave
	msgbox HollowedCanyon_Text_ProspectorAsk
	startquest QUEST_LUCKY_SHARD	@ quest book
	release
	end

HollowedCanyon_EventScript_ProspectorHave::
	msgbox HollowedCanyon_Text_ProspectorHave, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HollowedCanyon_EventScript_ProspectorNo
	checkitemspace ITEM_HARD_STONE, 1
	goto_if_eq VAR_RESULT, FALSE, HollowedCanyon_EventScript_ProspectorFull
	removeitem ITEM_RED_SHARD
	msgbox HollowedCanyon_Text_ProspectorThanks
	giveitem ITEM_HARD_STONE, 1
	setflag FLAG_HOLLOWED_CANYON_PROSPECTOR_QUEST
	completequest QUEST_LUCKY_SHARD	@ quest book
	release
	end

HollowedCanyon_EventScript_ProspectorNo::
	startquest QUEST_LUCKY_SHARD	@ quest book
	msgbox HollowedCanyon_Text_ProspectorAsk
	release
	end

HollowedCanyon_EventScript_ProspectorFull::
	msgbox HollowedCanyon_Text_ProspectorFull
	release
	end

HollowedCanyon_EventScript_ProspectorAfter::
	msgbox HollowedCanyon_Text_ProspectorAfter
	release
	end

HollowedCanyon_Text_ProspectorAsk:
	.string "I lost my lucky RED SHARD down in\n"
	.string "the dry river.\p"
	.string "I was resting by three stones, all\n"
	.string "in a row. It must be close to them.$"

HollowedCanyon_Text_ProspectorHave:
	.string "That is my lucky RED SHARD!\n"
	.string "Can I have it back?$"

HollowedCanyon_Text_ProspectorThanks:
	.string "You found it! My luck is back.\p"
	.string "Here, this stone is no good for\n"
	.string "digging, but it packs a punch.$"

HollowedCanyon_Text_ProspectorFull:
	.string "Your BAG is full! Make some room\n"
	.string "and come back.$"

HollowedCanyon_Text_ProspectorAfter:
	.string "With my luck back, I may find gold\n"
	.string "before HELIX digs it all up!$"

HollowedCanyon_EventScript_Traveler::
	msgbox HollowedCanyon_Text_Traveler, MSGBOX_NPC
	end

HollowedCanyon_Text_Traveler:
	.string "Water! Real water!\p"
	.string "The river dried up when the digging\n"
	.string "started. Only this pool is left.$"

HollowedCanyon_EventScript_Worker::
	msgbox HollowedCanyon_Text_Worker, MSGBOX_NPC
	end

HollowedCanyon_Text_Worker:
	.string "I drive the drill for HELIX. Good\n"
	.string "pay, no questions.\p"
	.string "They want something that fell from\n"
	.string "the sky, not gold.$"

HollowedCanyon_EventScript_ItemFireStone::
	finditem ITEM_FIRE_STONE
	end

HollowedCanyon_EventScript_ItemMegaSkarmorite::
	finditem ITEM_SKARMORITE
	end
