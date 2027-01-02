Magmaw_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SHF_Magmaw_OnFrameTable	@ raid
	map_script MAP_SCRIPT_ON_LOAD, SHF_Magmaw_OnLoadMap	@ raid
	map_script MAP_SCRIPT_ON_TRANSITION, Magmaw_OnTransition
	.byte 0

Magmaw_OnTransition:
	call SHF_Magmaw_Setup	@ raid
	call SHA_Magmaw_Setup
	end

Magmaw_EventScript_Guard::
	msgbox Magmaw_Text_Guard, MSGBOX_NPC
	end

Magmaw_Text_Guard:
	.string "This island belongs to HELIX.\n"
	.string "Turn back while you still can.$"

Magmaw_EventScript_ItemFireStone::
	finditem ITEM_FIRE_STONE
	end

@ --- gen4 additions ---
Magmaw_EventScript_Sign::
	goto_if_ge VAR_SH_FINALE, SHF_ST_LEAGUE, SHA_Magmaw_EventScript_Sign
	msgbox Magmaw_Text_Sign, MSGBOX_SIGN
	end

Magmaw_Text_Sign:
	.string "MAGMAW LANDING\n"
	.string "HELIX property! Hot lava ahead.$"

Magmaw_EventScript_Boatman::
	goto_if_ge VAR_SH_FINALE, SHF_ST_LEAGUE, SHA_Magmaw_EventScript_Boatman
	goto_if_ge VAR_SH_FINALE, SHF_ST_GENE, SHF_Magmaw_EventScript_Boatman	@ raid
	msgbox Magmaw_Text_Boatman, MSGBOX_NPC
	end

Magmaw_Text_Boatman:
	.string "That's no sea out there. It's\n"
	.string "lava, all the way to the rocks.\p"
	.string "My planks smoke, but they hold.$"

Magmaw_EventScript_Miner::
	msgbox Magmaw_Text_Miner, MSGBOX_NPC
	end

Magmaw_Text_Miner:
	.string "PYRO CAVE is right behind me.\p"
	.string "The rock bridges are narrow, but\n"
	.string "they are older than HELIX.\p"
	.string "A strong POKéMON could shove the\n"
	.string "boulder up by the crater, too.$"

Magmaw_EventScript_Arnie::
	trainerbattle_single TRAINER_BURGLAR_ARNIE, Magmaw_Text_ArnieIntro, Magmaw_Text_ArnieDefeat
	msgbox Magmaw_Text_ArniePost, MSGBOX_AUTOCLOSE
	end

Magmaw_Text_ArnieIntro:
	.string "HELIX pays well for stolen\n"
	.string "POKéMON. Yours look valuable!$"

Magmaw_Text_ArnieDefeat:
	.string "My loot! My pride!$"

Magmaw_Text_ArniePost:
	.string "HELIX takes them all up the\n"
	.string "mountain. Nobody comes back.$"

Magmaw_EventScript_Simon::
	trainerbattle_single TRAINER_BURGLAR_SIMON, Magmaw_Text_SimonIntro, Magmaw_Text_SimonDefeat
	msgbox Magmaw_Text_SimonPost, MSGBOX_AUTOCLOSE
	end

Magmaw_Text_SimonIntro:
	.string "Halt! That cave is our\n"
	.string "hiding place!$"

Magmaw_Text_SimonDefeat:
	.string "Too hot to handle…$"

Magmaw_Text_SimonPost:
	.string "We dug for MAGMAW gold.\p"
	.string "All we got was burnt boots.$"

Magmaw_EventScript_Jason::
	trainerbattle_single TRAINER_TAMER_JASON, Magmaw_Text_JasonIntro, Magmaw_Text_JasonDefeat
	msgbox Magmaw_Text_JasonPost, MSGBOX_AUTOCLOSE
	end

Magmaw_Text_JasonIntro:
	.string "I train my team over open\n"
	.string "lava. Can you keep your cool?$"

Magmaw_Text_JasonDefeat:
	.string "You were cooler than ice.$"

Magmaw_Text_JasonPost:
	.string "The ash gets in your eyes.\p"
	.string "Look twice before you step\n"
	.string "on a rock bridge.$"

Magmaw_EventScript_Lewis::
	trainerbattle_single TRAINER_BURGLAR_LEWIS, Magmaw_Text_LewisIntro, Magmaw_Text_LewisDefeat
	msgbox Magmaw_Text_LewisPost, MSGBOX_AUTOCLOSE
	end

Magmaw_Text_LewisIntro:
	.string "You're sneaking to the hideout!\n"
	.string "So was I!$"

Magmaw_Text_LewisDefeat:
	.string "Then you go first.$"

Magmaw_Text_LewisPost:
	.string "That guard never sleeps.\p"
	.string "I've been watching for a week.$"

Magmaw_EventScript_ItemHeatRock::
	finditem ITEM_HEAT_ROCK
	end

Magmaw_EventScript_ItemFlameOrb::
	finditem ITEM_FLAME_ORB
	end

Magmaw_EventScript_ItemMaxRevive::
	finditem ITEM_MAX_REVIVE
	end

Magmaw_EventScript_Deserter::
	lock
	faceplayer
	goto_if_set FLAG_MAGMAW_DESERTER_DONE, Magmaw_EventScript_DeserterAfter
	goto_if_set FLAG_MAGMAW_DATA_LOG, Magmaw_EventScript_DeserterThanks
	msgbox Magmaw_Text_DeserterAsk
	startquest QUEST_DATA_LOG	@ quest book
	release
	end

Magmaw_EventScript_DeserterThanks::
	msgbox Magmaw_Text_DeserterThanks
	giveitem ITEM_LIFE_ORB
	goto_if_eq VAR_RESULT, FALSE, Magmaw_EventScript_DeserterNoRoom
	setflag FLAG_MAGMAW_DESERTER_DONE
	completequest QUEST_DATA_LOG	@ quest book
	msgbox Magmaw_Text_DeserterAfter
	release
	end

Magmaw_EventScript_DeserterNoRoom::
	msgbox Magmaw_Text_DeserterNoRoom
	release
	end

Magmaw_EventScript_DeserterAfter::
	msgbox Magmaw_Text_DeserterAfter
	release
	end

Magmaw_EventScript_DataLog::
	lock
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message Magmaw_Text_DataLog
	waitfanfare
	waitmessage
	waitbuttonpress
	closemessage
	removeobject VAR_LAST_TALKED
	setflag FLAG_MAGMAW_DATA_LOG
	questready QUEST_DATA_LOG	@ quest book
	release
	end

Magmaw_Text_DeserterAsk:
	.string "Shh! I quit HELIX last night.\p"
	.string "My DATA LOG proves what they do\n"
	.string "to the shiny POKéMON.\p"
	.string "I dropped it on the island in\n"
	.string "the crater when I ran.$"

Magmaw_Text_DeserterThanks:
	.string "My DATA LOG! Now the whole\n"
	.string "region will learn the truth.\p"
	.string "Take this. I built it in their\n"
	.string "lab, but you'll use it well.$"

Magmaw_Text_DeserterNoRoom:
	.string "Oh, your BAG is full. Make some\n"
	.string "room and come back!$"

Magmaw_Text_DeserterAfter:
	.string "I'll bring the log to the\n"
	.string "detectives on the mainland.$"

Magmaw_Text_DataLog:
	.string "You found a scorched DATA LOG!\p"
	.string "It says: Subject D is awake\n"
	.string "again. It wants more shinies.$"

Magmaw_EventScript_CraterGuard::
	msgbox Magmaw_Text_CraterGuard, MSGBOX_NPC
	end

Magmaw_Text_CraterGuard:
	.string "This tunnel goes right through the\n"
	.string "heart of the volcano.\p"
	.string "It's far too hot in there. Maybe in\n"
	.string "a year, when MAGMAW calms down.$"

Magmaw_EventScript_ItemMegaHoundoominite::
	finditem ITEM_HOUNDOOMINITE
	end

@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file
SHF_Magmaw_OnLoadMap:
	call SHF_Magmaw_OnLoad
	end

SHF_Magmaw_OnFrameTable:
	map_script_2 VAR_SH_FINALE, SHF_ST_CAMP, SHF_Magmaw_EventScript_Landing
	map_script_2 VAR_SH_FINALE, SHF_ST_DAWN, SHF_Magmaw_EventScript_Dawn
	.2byte 0
