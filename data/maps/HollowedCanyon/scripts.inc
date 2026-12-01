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
	walk_up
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
