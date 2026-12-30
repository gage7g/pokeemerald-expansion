Drakeshire_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, Drakeshire_OnTransition
	.byte 0

Drakeshire_EventScript_TownSign::
	msgbox Drakeshire_Text_TownSign, MSGBOX_SIGN
	end

Drakeshire_Text_TownSign:
	.string "DRAKESHIRE\n"
	.string "Home of the dragon clan.$"

Drakeshire_EventScript_GymSign::
	msgbox Drakeshire_Text_GymSign, MSGBOX_SIGN
	end

Drakeshire_Text_GymSign:
	.string "DRAKESHIRE POKéMON GYM\n"
	.string "LEADER: VENESSA\l"
	.string "Heir of the dragon clan!$"

Drakeshire_EventScript_Keeper::
	msgbox Drakeshire_Text_Keeper, MSGBOX_NPC
	end

Drakeshire_Text_Keeper:
	.string "This lake is the dragons'\n"
	.string "sanctuary. Nobody may harm them.\p"
	.string "HELIX poachers came last month.\n"
	.string "VENESSA chased them all off!$"

Drakeshire_EventScript_ClanMember::
	msgbox Drakeshire_Text_ClanMember, MSGBOX_NPC
	end

Drakeshire_Text_ClanMember:
	.string "VENESSA will lead our clan one\n"
	.string "day. She guards the sanctuary\l"
	.string "with her life.$"

Drakeshire_EventScript_Kid::
	msgbox Drakeshire_Text_Kid, MSGBOX_NPC
	end

Drakeshire_Text_Kid:
	.string "When I grow up I'm gonna ride\n"
	.string "a dragon over the whole sea!$"

@ --- gen4 additions ---
Drakeshire_EventScript_LakeSign::
	msgbox Drakeshire_Text_LakeSign, MSGBOX_SIGN
	end

Drakeshire_Text_LakeSign:
	.string "SANCTUARY LAKE\n"
	.string "No nets, no hooks, no HELIX.$"

Drakeshire_EventScript_Sparrer::
	msgbox Drakeshire_Text_Sparrer, MSGBOX_NPC
	end

Drakeshire_Text_Sparrer:
	.string "The great hall is five hundred\n"
	.string "years old, like our clan.\p"
	.string "Every statue on this avenue is\n"
	.string "a dragon that kept us safe.$"

Drakeshire_EventScript_Traveler::
	msgbox Drakeshire_Text_Traveler, MSGBOX_NPC
	end

Drakeshire_Text_Traveler:
	.string "Red leaves, gold leaves… it is\n"
	.string "never summer in DRAKESHIRE.\p"
	.string "They say dragon breath keeps\n"
	.string "the valley warm and dry.$"

Drakeshire_EventScript_GateGuard::
	msgbox Drakeshire_Text_GateGuard, MSGBOX_NPC
	end

Drakeshire_Text_GateGuard:
	.string "This is the south gate. The road\n"
	.string "behind it is dangerous now.\p"
	.string "Only those who carry VENESSA's\n"
	.string "badge may pass.$"

Drakeshire_OnTransition:
	call_if_set FLAG_BADGE07_GET, Drakeshire_EventScript_OpenGate
	end

Drakeshire_EventScript_OpenGate:
	setflag FLAG_TEMP_11 @ the guard at the south gate goes home
	return

Drakeshire_EventScript_ItemDracoPlate::
	finditem ITEM_DRACO_PLATE
	end

Drakeshire_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

Drakeshire_EventScript_Smith::
	lock
	faceplayer
	goto_if_set FLAG_DRAKESHIRE_CHARM_DONE, Drakeshire_EventScript_SmithAfter
	goto_if_set FLAG_DRAKESHIRE_CHARM, Drakeshire_EventScript_SmithThanks
	msgbox Drakeshire_Text_SmithAsk
	startquest QUEST_SCALE_CHARM	@ quest book
	release
	end

Drakeshire_EventScript_SmithThanks::
	msgbox Drakeshire_Text_SmithThanks
	giveitem ITEM_LEFTOVERS
	goto_if_eq VAR_RESULT, FALSE, Drakeshire_EventScript_SmithNoRoom
	setflag FLAG_DRAKESHIRE_CHARM_DONE
	completequest QUEST_SCALE_CHARM	@ quest book
	msgbox Drakeshire_Text_SmithAfter
	release
	end

Drakeshire_EventScript_SmithNoRoom::
	msgbox Drakeshire_Text_SmithNoRoom
	release
	end

Drakeshire_EventScript_SmithAfter::
	msgbox Drakeshire_Text_SmithAfter
	release
	end

Drakeshire_EventScript_Charm::
	lock
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message Drakeshire_Text_Charm
	waitfanfare
	waitmessage
	waitbuttonpress
	closemessage
	removeobject VAR_LAST_TALKED
	setflag FLAG_DRAKESHIRE_CHARM
	questready QUEST_SCALE_CHARM	@ quest book
	release
	end

Drakeshire_Text_SmithAsk:
	.string "I carve charms for the clan.\p"
	.string "A gust blew my best SCALE CHARM\n"
	.string "over the hedge in the hall's\l"
	.string "west garden.\p"
	.string "I'm too old to cut my way in.$"

Drakeshire_Text_SmithThanks:
	.string "My SCALE CHARM! Not a scratch!\p"
	.string "You have a good heart. Here,\n"
	.string "share this with your team.$"

Drakeshire_Text_SmithNoRoom:
	.string "Oh, your BAG is full. Make some\n"
	.string "room and come back!$"

Drakeshire_Text_SmithAfter:
	.string "Wear your scars like scales,\n"
	.string "young one.$"

Drakeshire_Text_Charm:
	.string "You found a charm carved from\n"
	.string "a dragon scale!$"

Drakeshire_EventScript_ItemMegaSalamencite::
	finditem ITEM_SALAMENCITE
	end
