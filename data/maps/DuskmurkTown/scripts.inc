DuskmurkTown_MapScripts::
	.byte 0

DuskmurkTown_EventScript_TownSign::
	msgbox DuskmurkTown_Text_TownSign, MSGBOX_SIGN
	end

DuskmurkTown_EventScript_OldWoman::
	msgbox DuskmurkTown_Text_OldWoman, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Boy::
	msgbox DuskmurkTown_Text_Boy, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Sailor::
	msgbox DuskmurkTown_Text_Sailor, MSGBOX_NPC
	end

DuskmurkTown_EventScript_Fisher::
	msgbox DuskmurkTown_Text_Fisher, MSGBOX_NPC
	end

DuskmurkTown_Text_TownSign:
	.string "DUSKMURK TOWN\n"
	.string "Low light, warm hearts.$"

DuskmurkTown_Text_OldWoman:
	.string "The marsh up north swallows the\n"
	.string "sun. Stay on the path, dearie.$"

DuskmurkTown_Text_Boy:
	.string "Our GYM LEADER, MARLEY, grows the\n"
	.string "creepiest plants on the island!$"

DuskmurkTown_Text_Sailor:
	.string "The ferry back to TIDEMARK is in\n"
	.string "the harbor building.$"

DuskmurkTown_Text_Fisher:
	.string "Strange folks in fancy coats keep\n"
	.string "heading toward the canyon lately...$"

@ --- gen4 additions ---
DuskmurkTown_EventScript_Herbalist::
	lock
	faceplayer
	goto_if_set FLAG_DUSKMURK_HERBALIST_QUEST, DuskmurkTown_EventScript_HerbalistAfter
	checkitem ITEM_TINY_MUSHROOM
	goto_if_eq VAR_RESULT, TRUE, DuskmurkTown_EventScript_HerbalistHave
	msgbox DuskmurkTown_Text_HerbalistAsk
	startquest QUEST_FOG_TEA	@ quest book
	release
	end

DuskmurkTown_EventScript_HerbalistHave::
	msgbox DuskmurkTown_Text_HerbalistHave, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, DuskmurkTown_EventScript_HerbalistNo
	checkitemspace ITEM_MIRACLE_SEED, 1
	goto_if_eq VAR_RESULT, FALSE, DuskmurkTown_EventScript_HerbalistFull
	removeitem ITEM_TINY_MUSHROOM
	msgbox DuskmurkTown_Text_HerbalistThanks
	giveitem ITEM_MIRACLE_SEED, 1
	setflag FLAG_DUSKMURK_HERBALIST_QUEST
	completequest QUEST_FOG_TEA	@ quest book
	release
	end

DuskmurkTown_EventScript_HerbalistNo::
	startquest QUEST_FOG_TEA	@ quest book
	msgbox DuskmurkTown_Text_HerbalistAsk
	release
	end

DuskmurkTown_EventScript_HerbalistFull::
	msgbox DuskmurkTown_Text_HerbalistFull
	release
	end

DuskmurkTown_EventScript_HerbalistAfter::
	msgbox DuskmurkTown_Text_HerbalistAfter
	release
	end

DuskmurkTown_Text_HerbalistAsk:
	.string "I brew tea against the fog cough,\n"
	.string "but I ran out of mushrooms.\p"
	.string "A TINYMUSHROOM would do. They hide\n"
	.string "in the marsh, under the red trees.$"

DuskmurkTown_Text_HerbalistHave:
	.string "Oh! Is that a TINYMUSHROOM?\n"
	.string "May I have it?$"

DuskmurkTown_Text_HerbalistThanks:
	.string "Wonderful! The whole town will\n"
	.string "breathe easier tonight.\p"
	.string "Please take this. It fell from the\n"
	.string "oldest tree in the marsh.$"

DuskmurkTown_Text_HerbalistFull:
	.string "Your BAG is full! Make some room\n"
	.string "and come back.$"

DuskmurkTown_Text_HerbalistAfter:
	.string "The tea is brewing. Mind the hedge!\n"
	.string "Only a thin tree blocks my old path.$"

DuskmurkTown_EventScript_BellKeeper::
	msgbox DuskmurkTown_Text_BellKeeper, MSGBOX_NPC
	end

DuskmurkTown_Text_BellKeeper:
	.string "This is the BELL TOWER. We rang it\n"
	.string "for anyone lost in the fog.\p"
	.string "Since the white coats came to the\n"
	.string "island, the bell rings by itself.\p"
	.string "I locked the door. I will not go\n"
	.string "up there again.$"

DuskmurkTown_EventScript_Girl::
	msgbox DuskmurkTown_Text_Girl, MSGBOX_NPC
	end

DuskmurkTown_Text_Girl:
	.string "The fog ate the old boardwalk, so\n"
	.string "nobody visits the west islet now.\p"
	.string "You would need a POKéMON that can\n"
	.string "SURF to get there!$"

DuskmurkTown_EventScript_Reedcutter::
	msgbox DuskmurkTown_Text_Reedcutter, MSGBOX_NPC
	end

DuskmurkTown_Text_Reedcutter:
	.string "I cut reeds, my wife weaves them.\n"
	.string "Everything here is made of reeds.\p"
	.string "Well, except the GYM. That one is\n"
	.string "made of vines and bad dreams.$"

DuskmurkTown_EventScript_Dockhand::
	msgbox DuskmurkTown_Text_Dockhand, MSGBOX_NPC
	end

DuskmurkTown_Text_Dockhand:
	.string "Mind the gaps between the planks.\p"
	.string "I dropped a pearl near the lookout\n"
	.string "sign up north. Never found it.$"

DuskmurkTown_EventScript_TowerDoor::
	msgbox DuskmurkTown_Text_TowerDoor, MSGBOX_SIGN
	end

DuskmurkTown_Text_TowerDoor:
	.string "BELL TOWER\n"
	.string "The door is chained shut.$"

DuskmurkTown_EventScript_Memorial::
	msgbox DuskmurkTown_Text_Memorial, MSGBOX_SIGN
	end

DuskmurkTown_Text_Memorial:
	.string "To those the fog kept.\n"
	.string "May the guardian of the sea\l"
	.string "carry them home.$"

DuskmurkTown_EventScript_LookoutSign::
	msgbox DuskmurkTown_Text_LookoutSign, MSGBOX_SIGN
	end

DuskmurkTown_Text_LookoutSign:
	.string "MURKWATER LOOKOUT\n"
	.string "On clear days you can see the sea.\p"
	.string "Someone scratched below:\n"
	.string "There are no clear days.$"

DuskmurkTown_EventScript_ItemLeafStone::
	finditem ITEM_LEAF_STONE
	end
