LumaraCity_MapScripts::
	map_script MAP_SCRIPT_ON_FRAME_TABLE, SH_Lumara_OnFrame	@ capture
	map_script MAP_SCRIPT_ON_TRANSITION, LumaraCity_OnTransition
	.byte 0

LumaraCity_EventScript_Sailor::
	lock
	faceplayer
	setvar VAR_0x8004, 5
	goto SH_EventScript_Ferry

LumaraCity_EventScript_CitySign::
	msgbox LumaraCity_Text_CitySign, MSGBOX_SIGN
	end

LumaraCity_Text_CitySign:
	.string "LUMARA CITY\n"
	.string "The bright heart of MAREA.$"

LumaraCity_EventScript_RoadSign::
	msgbox LumaraCity_Text_RoadSign, MSGBOX_SIGN
	end

LumaraCity_Text_RoadSign:
	.string "VICTORY ROAD\n"
	.string "Closed for repairs.$"

LumaraCity_EventScript_GymSign::
	msgbox LumaraCity_Text_GymSign, MSGBOX_SIGN
	end

LumaraCity_Text_GymSign:
	.string "LUMARA CITY POKéMON GYM\n"
	.string "LEADER: ROYCE\l"
	.string "The current that never stops!$"

LumaraCity_EventScript_TowerGuard::
	goto_if_set FLAG_BADGE05_GET, LumaraCity_EventScript_TowerOpen
	msgbox LumaraCity_Text_TowerGuard, MSGBOX_NPC
	end

LumaraCity_Text_TowerGuard:
	.string "This is HELIX CORPORATION's\n"
	.string "head office. Staff only!\p"
	.string "The shinies we sell? The best\n"
	.string "in all of MAREA. Ha ha!$"

LumaraCity_EventScript_RoadGuard::
	goto SHA_Lumara_EventScript_RoadGuard
	msgbox LumaraCity_Text_RoadGuard, MSGBOX_NPC
	end

LumaraCity_Text_RoadGuard:
	.string "Whoa there! VICTORY ROAD is\n"
	.string "closed. Rocks keep falling.\p"
	.string "Come back when you have all\n"
	.string "eight badges. Maybe.$"

LumaraCity_EventScript_Gentleman::
	msgbox LumaraCity_Text_Gentleman, MSGBOX_NPC
	end

LumaraCity_Text_Gentleman:
	.string "HELIX built that tower in one\n"
	.string "year. Their shiny business is\l"
	.string "booming.\p"
	.string "Everyone in town works for\n"
	.string "them now, one way or another.$"

LumaraCity_EventScript_Woman::
	msgbox LumaraCity_Text_Woman, MSGBOX_NPC
	end

LumaraCity_Text_Woman:
	.string "The ferry leaves from the pier\n"
	.string "on the beach. It goes to every\l"
	.string "island!$"

LumaraCity_EventScript_Kid::
	msgbox LumaraCity_Text_Kid, MSGBOX_NPC
	end

LumaraCity_Text_Kid:
	.string "ROYCE's gym is full of sparks!\n"
	.string "My hair stood straight up!$"

@ --- helix tower ---
LumaraCity_OnTransition:
	call SHF_Lumara_Setup	@ raid
	call SH_Lumara_OnTransition	@ capture
	call SHA_Lumara_Setup
	call_if_set FLAG_BADGE05_GET, LumaraCity_EventScript_TowerGuardAside
	end

LumaraCity_EventScript_TowerOpen::
	msgbox LumaraCity_Text_TowerOpen, MSGBOX_NPC
	end

LumaraCity_Text_TowerOpen:
	.string "Oh! The SPARK BADGE!\p"
	.string "Champions of the GYM are welcome\n"
	.string "in the showroom. Orders from the\l"
	.string "VICE PRESIDENT.\p"
	.string "“Let the kid in,” CODON said.\n"
	.string "Lucky you!$"

LumaraCity_EventScript_TowerGuardAside::
	setobjectxyperm LOCALID_LUMARA_TOWER_GUARD, 35, 27
	return

@ --- gen4 additions ---
LumaraCity_EventScript_Loader::
	msgbox LumaraCity_Text_Loader, MSGBOX_NPC
	end

LumaraCity_Text_Loader:
	.string "Crates in, crates out. All night.\n"
	.string "Don't ask what's inside.\p"
	.string "Hey! I said don't ask!$"

LumaraCity_EventScript_Loader2::
	msgbox LumaraCity_Text_Loader2, MSGBOX_NPC
	end

LumaraCity_Text_Loader2:
	.string "This is the HELIX loading yard.\n"
	.string "Deliveries only, kid.\p"
	.string "If you heard a crate growl,\n"
	.string "no you didn't.$"

LumaraCity_EventScript_Seller::
	msgbox LumaraCity_Text_Seller, MSGBOX_NPC
	end

LumaraCity_Text_Seller:
	.string "HELIX shinies! Brighter than\n"
	.string "nature ever made them!\p"
	.string "Only 500,000 for a sample!\n"
	.string "No? Then stop breathing on it.$"

LumaraCity_EventScript_Lass::
	msgbox LumaraCity_Text_Lass, MSGBOX_NPC
	end

LumaraCity_Text_Lass:
	.string "This fountain never stops, not\n"
	.string "even in a storm.\p"
	.string "The water comes from under the\n"
	.string "old garden, way out west.$"

LumaraCity_EventScript_GardenLady::
	msgbox LumaraCity_Text_GardenLady, MSGBOX_NPC
	end

LumaraCity_Text_GardenLady:
	.string "You found my garden! Hardly\n"
	.string "anyone cuts through anymore.\p"
	.string "Before the tower, people came\n"
	.string "here to thank LUGIA for calm\l"
	.string "seas.\p"
	.string "Now they thank the tower.\n"
	.string "Hmph!$"

LumaraCity_EventScript_Beauty::
	msgbox LumaraCity_Text_Beauty, MSGBOX_NPC
	end

LumaraCity_Text_Beauty:
	.string "The east road goes all the way\n"
	.string "to DRAKESHIRE.\p"
	.string "Wear something fireproof.$"

LumaraCity_EventScript_FatMan::
	msgbox LumaraCity_Text_FatMan, MSGBOX_NPC
	end

LumaraCity_Text_FatMan:
	.string "My house used to have a sea\n"
	.string "view. And quiet.\p"
	.string "HELIX built towers on every\n"
	.string "corner. Now I have neither.$"

LumaraCity_EventScript_BeachBoy::
	msgbox LumaraCity_Text_BeachBoy, MSGBOX_NPC
	end

LumaraCity_Text_BeachBoy:
	.string "I found a shiny shell here!\n"
	.string "HELIX bought it for 10.\p"
	.string "I bet more things wash up\n"
	.string "in the sand!$"

LumaraCity_EventScript_Worker::
	msgbox LumaraCity_Text_Worker, MSGBOX_NPC
	end

LumaraCity_Text_Worker:
	.string "Old VICTORY ROAD is one big\n"
	.string "crack inside. We sealed it.\p"
	.string "Funny thing. At night I still\n"
	.string "see lights in there.$"

LumaraCity_EventScript_Clerk::
	msgbox LumaraCity_Text_Clerk, MSGBOX_NPC
	end

LumaraCity_Text_Clerk:
	.string "I type HELIX reports all day.\p"
	.string "There's one word they always\n"
	.string "make me black out: DEOXYS.\p"
	.string "…You didn't hear that.$"

LumaraCity_EventScript_Commuter::
	msgbox LumaraCity_Text_Commuter, MSGBOX_NPC
	end

LumaraCity_Text_Commuter:
	.string "Straight north is CLOUD RIDGE.\n"
	.string "Straight south is the pier.\p"
	.string "LUMARA is big, but it's easy\n"
	.string "to walk.$"

LumaraCity_EventScript_LaneMan::
	msgbox LumaraCity_Text_LaneMan, MSGBOX_NPC
	end

LumaraCity_Text_LaneMan:
	.string "Shh. I like this back lane.\p"
	.string "From here you can see the\n"
	.string "loading yard behind HELIX.\p"
	.string "Those trucks never stop.$"

LumaraCity_EventScript_Pidgey::
	lock
	faceplayer
	playmoncry SPECIES_PIDGEY, CRY_MODE_NORMAL
	msgbox LumaraCity_Text_Pidgey
	waitmoncry
	release
	end

LumaraCity_Text_Pidgey:
	.string "PIDGEY: Coo? Coo!$"

LumaraCity_EventScript_ParkSign::
	msgbox LumaraCity_Text_ParkSign, MSGBOX_SIGN
	end

LumaraCity_Text_ParkSign:
	.string "LUMARA PARK\n"
	.string "A green spot in the bright city.\p"
	.string "Please don't feed the PIDGEY.\n"
	.string "They know where you live.$"

LumaraCity_EventScript_HelixSign::
	msgbox LumaraCity_Text_HelixSign, MSGBOX_SIGN
	end

LumaraCity_Text_HelixSign:
	.string "HELIX CORPORATION\n"
	.string "HEAD OFFICE\p"
	.string "“A brighter future, by design.”$"

LumaraCity_EventScript_EastSign::
	msgbox LumaraCity_Text_EastSign, MSGBOX_SIGN
	end

LumaraCity_Text_EastSign:
	.string "EAST - LUMARA EAST ROAD\n"
	.string "and DRAKESHIRE$"

LumaraCity_EventScript_Locket::
	goto_if_set FLAG_LUMARA_FOUND_LOCKET, LumaraCity_EventScript_LocketEmpty
	lockall
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message LumaraCity_Text_Locket
	waitmessage
	waitfanfare
	msgbox LumaraCity_Text_Locket2
	setflag FLAG_LUMARA_FOUND_LOCKET
	questready QUEST_LOST_LOCKET	@ quest book
	releaseall
	end

LumaraCity_EventScript_LocketEmpty::
	msgbox LumaraCity_Text_LocketEmpty, MSGBOX_SIGN
	end

LumaraCity_Text_Locket:
	.string "{PLAYER} found an old locket\n"
	.string "under the rock!$"

LumaraCity_Text_Locket2:
	.string "There's a tiny picture inside:\n"
	.string "a boy on a fishing boat.$"

LumaraCity_Text_LocketEmpty:
	.string "Only sand under this rock now.$"

LumaraCity_EventScript_Fisher::
	lock
	faceplayer
	goto_if_set FLAG_LUMARA_LOCKET_DONE, LumaraCity_EventScript_FisherDone
	goto_if_set FLAG_LUMARA_FOUND_LOCKET, LumaraCity_EventScript_FisherGive
	msgbox LumaraCity_Text_FisherAsk
	startquest QUEST_LOST_LOCKET	@ quest book
	release
	end

LumaraCity_EventScript_FisherGive::
	msgbox LumaraCity_Text_FisherGive
	checkitemspace ITEM_SHELL_BELL
	goto_if_eq VAR_RESULT, FALSE, LumaraCity_EventScript_FisherFull
	giveitem ITEM_SHELL_BELL
	setflag FLAG_LUMARA_LOCKET_DONE
	completequest QUEST_LOST_LOCKET	@ quest book
	release
	end

LumaraCity_EventScript_FisherFull::
	msgbox LumaraCity_Text_FisherFull
	release
	end

LumaraCity_EventScript_FisherDone::
	msgbox LumaraCity_Text_FisherDone
	release
	end

LumaraCity_Text_FisherAsk:
	.string "I dropped my locket on the\n"
	.string "beach. My dad gave it to me.\p"
	.string "I looked everywhere, but my\n"
	.string "back won't bend to look under\l"
	.string "the rock out west.$"

LumaraCity_Text_FisherGive:
	.string "That's it! That's my locket!\p"
	.string "You're a good kid. Take this.\n"
	.string "It served me well.$"

LumaraCity_Text_FisherFull:
	.string "Your BAG is full. Make some\n"
	.string "room first.$"

LumaraCity_Text_FisherDone:
	.string "The sea takes, the sea gives.\n"
	.string "Thanks again, kid.$"

LumaraCity_EventScript_Kirk::
	trainerbattle_single TRAINER_JUGGLER_KIRK, LumaraCity_Text_KirkIntro, LumaraCity_Text_KirkDefeat
	msgbox LumaraCity_Text_KirkPost, MSGBOX_AUTOCLOSE
	end

LumaraCity_Text_KirkIntro:
	.string "Step right up! Watch the balls!\n"
	.string "Oops, there goes a real one!$"

LumaraCity_Text_KirkDefeat:
	.string "The crowd goes mild…$"

LumaraCity_Text_KirkPost:
	.string "I used to perform in the\n"
	.string "plaza. HELIX moved me here.$"

LumaraCity_EventScript_Walter::
	trainerbattle_single TRAINER_GENTLEMAN_WALTER, LumaraCity_Text_WalterIntro, LumaraCity_Text_WalterDefeat
	msgbox LumaraCity_Text_WalterPost, MSGBOX_AUTOCLOSE
	end

LumaraCity_Text_WalterIntro:
	.string "A battle by the sea at dusk.\n"
	.string "How refined!$"

LumaraCity_Text_WalterDefeat:
	.string "Splendidly done.$"

LumaraCity_Text_WalterPost:
	.string "I refuse to buy a HELIX shiny.\p"
	.string "My partners shine because I\n"
	.string "brush them.$"

LumaraCity_EventScript_ItemGarden::
	finditem ITEM_SHINY_STONE
	end

LumaraCity_EventScript_ItemIslet::
	finditem ITEM_STAR_PIECE
	end

LumaraCity_EventScript_ItemAlley::
	finditem ITEM_ULTRA_BALL
	end
