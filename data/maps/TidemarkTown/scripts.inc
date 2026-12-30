TidemarkTown_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, TidemarkTown_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, TidemarkTown_OnFrame
	.byte 0

TidemarkTown_OnFrame:
	map_script_2 VAR_SHA_CALL, 1, SHA_Tidemark_EventScript_PikeCalls
	.2byte 0

TidemarkTown_OnTransition:
	setworldmapflag FLAG_WORLD_MAP_PALLET_TOWN
	call_if_eq VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 0, TidemarkTown_EventScript_ReadyStarterScene
	end

@ First time outside: the lab is ready to give you your first Pokemon (the old Pallet Town lead-in is skipped).
TidemarkTown_EventScript_ReadyStarterScene:
	setvar VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 1
	clearflag FLAG_HIDE_OAK_IN_HIS_LAB
	setvar VAR_MAP_SCENE_PALLET_TOWN_OAK, 1
	setflag FLAG_HIDE_OAK_IN_PALLET_TOWN
	return

@ No Pokemon yet: you can't leave town.
TidemarkTown_EventScript_NeedStarter::
	lockall
	msgbox TidemarkTown_Text_NeedStarter, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

TidemarkTown_EventScript_TownSign::
	msgbox TidemarkTown_Text_TownSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_LabSign::
	msgbox TidemarkTown_Text_LabSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_BeachSign::
	msgbox TidemarkTown_Text_BeachSign, MSGBOX_SIGN
	end

TidemarkTown_EventScript_LighthouseKeeper::
	goto TideQuest_EventScript_Keeper	@ tide quests
	msgbox TidemarkTown_Text_LighthouseKeeper, MSGBOX_NPC
	end

TidemarkTown_EventScript_Pyukumuku::
	goto TideQuest_EventScript_Pyukumuku	@ tide quests
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TidemarkTown_Text_Pyukumuku, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TidemarkTown_EventScript_LittleGirl::
	msgbox TidemarkTown_Text_LittleGirl, MSGBOX_NPC
	end

TidemarkTown_EventScript_Fisher::
	goto TideQuest_EventScript_PyukuFisher	@ tide quests
	msgbox TidemarkTown_Text_Fisher, MSGBOX_NPC
	end

TidemarkTown_EventScript_Woman::
	msgbox TidemarkTown_Text_Woman, MSGBOX_NPC
	end

TidemarkTown_EventScript_Sailor::
	msgbox TidemarkTown_Text_Sailor, MSGBOX_NPC
	end

TidemarkTown_Text_NeedStarter:
	.string "Wild POKéMON live in the tall grass\n"
	.string "up ahead. It's not safe without one!\p"
	.string "PROFESSOR ALMOND's lab is the big\n"
	.string "building in town. Go see him first!$"

TidemarkTown_Text_TownSign:
	.string "TIDEMARK TOWN\n"
	.string "Where the tide writes its name.$"

TidemarkTown_Text_LabSign:
	.string "PROFESSOR ALMOND'S\n"
	.string "POKéMON LAB$"

TidemarkTown_Text_BeachSign:
	.string "TIDEMARK BEACH\n"
	.string "Please take your trash home!$"

TidemarkTown_Text_LighthouseKeeper:
	.string "Long ago, a guardian rose from the\n"
	.string "sea and saved these islands.\p"
	.string "We still pray to it when the\n"
	.string "storms roll in.$"

TidemarkTown_Text_Pyukumuku:
	.string "A PYUKUMUKU washed up on the sand.\n"
	.string "It looks like it wants to go home.$"

TidemarkTown_Text_LittleGirl:
	.string "BROOKS is the strongest! He saves\n"
	.string "everybody at the beach!$"

TidemarkTown_Text_Fisher:
	.string "The tide brought in a bunch of\n"
	.string "PYUKUMUKU again. Poor things.$"

TidemarkTown_Text_Woman:
	.string "PROFESSOR ALMOND's lab is the big\n"
	.string "building up north. He studies\l"
	.string "POKéMON from all over MAREA.$"

TidemarkTown_Text_Sailor:
	.string "Ferries to the other islands\n"
	.string "leave from this harbor.$"

@ --- gen4 additions ---
TidemarkTown_EventScript_BeachKid::
	msgbox TidemarkTown_Text_BeachKid, MSGBOX_NPC
	end

TidemarkTown_Text_BeachKid:
	.string "I jump off the ledge, run up the\n"
	.string "stairs and jump again!\p"
	.string "You can hop down a ledge, but you\n"
	.string "can never climb back up it.$"

TidemarkTown_EventScript_Gardener::
	msgbox TidemarkTown_Text_Gardener, MSGBOX_NPC
	end

TidemarkTown_Text_Gardener:
	.string "I planted every flower in this town.\p"
	.string "The skinny trees are not mine. They\n"
	.string "grow right across the old trails!\p"
	.string "A POKéMON that knows CUT could clear\n"
	.string "them. You need a BADGE for that.$"

TidemarkTown_EventScript_PondMan::
	msgbox TidemarkTown_Text_PondMan, MSGBOX_NPC
	end

TidemarkTown_Text_PondMan:
	.string "My granddaughter lives in the house\n"
	.string "on the east side, below the stairs.\p"
	.string "She collects shells. She would trade\n"
	.string "anything for a real PEARL.$"

TidemarkTown_EventScript_ShoreWoman::
	msgbox TidemarkTown_Text_ShoreWoman, MSGBOX_NPC
	end

TidemarkTown_Text_ShoreWoman:
	.string "See the narrow shore below the\n"
	.string "cliff? It runs north, all the way\l"
	.string "to the inlet on ROUTE 1.\p"
	.string "A big cracked rock blocks the end,\n"
	.string "though.$"

TidemarkTown_EventScript_GymSign::
	msgbox TidemarkTown_Text_GymSign, MSGBOX_SIGN
	end

TidemarkTown_Text_GymSign:
	.string "TIDEMARK TOWN POKéMON GYM\n"
	.string "LEADER: BROOKS\p"
	.string "The lifeguard who never sinks!$"

TidemarkTown_EventScript_ItemIslet::
	finditem ITEM_BIG_PEARL
	end

@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---
TideQuest_EventScript_CountPyuku::
	setvar VAR_0x8009, 0
	call_if_unset FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_7, TideQuest_EventScript_AddOne
	call_if_unset FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_8, TideQuest_EventScript_AddOne
	call_if_unset FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_9, TideQuest_EventScript_AddOne
	call_if_unset FLAG_HIDDEN_ITEM_SSANNE_EXTERIOR_LAVA_COOKIE, TideQuest_EventScript_AddOne
	call_if_unset FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_10, TideQuest_EventScript_AddOne
	call_if_unset FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_11, TideQuest_EventScript_AddOne
	buffernumberstring STR_VAR_1, VAR_0x8009
	return

TideQuest_EventScript_AddOne::
	addvar VAR_0x8009, 1
	return

TideQuest_EventScript_Pyukumuku::
	lock
	playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
	msgbox TideQuest_Text_PyukuStuck, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TideQuest_EventScript_PyukuLater
	closemessage
	playse SE_BALL_THROW
	removeobject VAR_LAST_TALKED
	delay 24
	playse SE_PUDDLE
	delay 16
	startquest QUEST_PYUKUMUKU_RESCUE
	call TideQuest_EventScript_CountPyuku
	goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_PyukuLast
	msgbox TideQuest_Text_PyukuSplash
	release
	end

TideQuest_EventScript_PyukuLast::
	questready QUEST_PYUKUMUKU_RESCUE
	msgbox TideQuest_Text_PyukuLast
	release
	end

TideQuest_EventScript_PyukuLater::
	msgbox TideQuest_Text_PyukuLater
	release
	end

TideQuest_Text_PyukuStuck:
	.string "A PYUKUMUKU is stuck on the sand.\n"
	.string "Toss it back into the sea?$"

TideQuest_Text_PyukuLater:
	.string "PYUKUMUKU does not mind waiting.\n"
	.string "It does not seem to mind anything.$"

TideQuest_Text_PyukuSplash:
	.string "SPLASH!\p"
	.string "A small white hand came out of the\n"
	.string "water and gave a thumbs up.\p"
	.string "...Was that its insides?\p"
	.string "Still on the sand: {STR_VAR_1}$"

TideQuest_Text_PyukuLast:
	.string "SPLASH!\p"
	.string "Six small white hands waved from\n"
	.string "the water. That was the last one!\p"
	.string "Go tell the FISHERMAN on the beach\n"
	.string "in TIDEMARK TOWN.$"

TideQuest_EventScript_PyukuFisher::
	lock
	faceplayer
	getqueststate QUEST_PYUKUMUKU_RESCUE
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_PyukuFisherDone
	call TideQuest_EventScript_CountPyuku
	goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_PyukuReward
	getqueststate QUEST_PYUKUMUKU_RESCUE
	goto_if_ne VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_PyukuFisherWait
	startquest QUEST_PYUKUMUKU_RESCUE
	msgbox TideQuest_Text_PyukuFisherAsk
	release
	end

TideQuest_EventScript_PyukuFisherWait::
	msgbox TideQuest_Text_PyukuFisherWait
	release
	end

TideQuest_EventScript_PyukuFisherDone::
	msgbox TideQuest_Text_PyukuRewardDone
	release
	end

TideQuest_Text_PyukuFisherAsk:
	.string "The tide brought in a bunch of\n"
	.string "PYUKUMUKU again. Poor things.\p"
	.string "They are too lazy to crawl back.\p"
	.string "Would you toss them into the sea?\n"
	.string "They love it. Really!\p"
	.string "Three got stuck on this beach, and\n"
	.string "three in the cove on ROUTE 1.$"

TideQuest_Text_PyukuFisherWait:
	.string "You toss them back? Good, good!\p"
	.string "Still on the sand: {STR_VAR_1}\p"
	.string "Look on this beach and in the cove\n"
	.string "on ROUTE 1.$"

TideQuest_EventScript_PyukuReward::
	msgbox TideQuest_Text_PyukuRewardThanks
	giveitem ITEM_SUPER_POTION, 5
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_PyukuRewardFull
	completequest QUEST_PYUKUMUKU_RESCUE
	closemessage
	msgbox TideQuest_Text_PyukuRewardDone
	release
	end

TideQuest_EventScript_PyukuRewardFull::
	questready QUEST_PYUKUMUKU_RESCUE
	msgbox TideQuest_Text_PyukuRewardFull
	release
	end

TideQuest_Text_PyukuRewardThanks:
	.string "All six are back in the sea!\n"
	.string "BROOKS could not do it faster!\p"
	.string "Take these. My wife packs far too\n"
	.string "many of them for me.$"

TideQuest_Text_PyukuRewardDone:
	.string "I can hear them out there. Pyu!\n"
	.string "Pyu! That means “thank you”.\p"
	.string "They will be back on the sand in a\n"
	.string "week. That is just how they are.$"

TideQuest_Text_PyukuRewardFull:
	.string "Oh, your BAG is full.\p"
	.string "Make some room and come back. I\n"
	.string "will keep it safe for you.$"

TideQuest_EventScript_NoBattleYet::
	msgbox TideQuest_Text_NoBattleYet, MSGBOX_NPC
	end

TideQuest_Text_NoBattleYet:
	.string "No POKéMON yet? Then no battle,\n"
	.string "and no swimming past the rocks!$"

TideQuest_EventScript_Richard::
	goto_if_unset FLAG_SYS_POKEMON_GET, TideQuest_EventScript_NoBattleYet
	trainerbattle_single TRAINER_SWIMMER_MALE_RICHARD, TideQuest_Text_RichardIntro, TideQuest_Text_RichardDefeat, TideQuest_EventScript_RichardBeaten
	msgbox TideQuest_Text_RichardPost, MSGBOX_AUTOCLOSE
	end

TideQuest_EventScript_RichardBeaten::
	msgbox TideQuest_Text_RichardPost
	call TideQuest_EventScript_DrillCheck
	release
	end

TideQuest_Text_RichardIntro:
	.string "Lifeguard on duty! No running, no\n"
	.string "diving...\p"
	.string "...but battles are always allowed!$"

TideQuest_Text_RichardDefeat:
	.string "I need a lifeguard!$"

TideQuest_Text_RichardPost:
	.string "NORA watches the other end of this\n"
	.string "beach, past the pier.$"

TideQuest_EventScript_Nora::
	goto_if_unset FLAG_SYS_POKEMON_GET, TideQuest_EventScript_NoBattleYet
	trainerbattle_single TRAINER_SWIMMER_FEMALE_NORA, TideQuest_Text_NoraIntro, TideQuest_Text_NoraDefeat, TideQuest_EventScript_NoraBeaten
	msgbox TideQuest_Text_NoraPost, MSGBOX_AUTOCLOSE
	end

TideQuest_EventScript_NoraBeaten::
	msgbox TideQuest_Text_NoraPost
	call TideQuest_EventScript_DrillCheck
	release
	end

TideQuest_Text_NoraIntro:
	.string "I have pulled nine people out of\n"
	.string "the sea this summer.\p"
	.string "Six of them were RICHARD!$"

TideQuest_Text_NoraDefeat:
	.string "You are no beginner!$"

TideQuest_Text_NoraPost:
	.string "REECE keeps watch over the cove on\n"
	.string "ROUTE 1. He never blinks.$"

TideQuest_EventScript_ShellGirl::
	lock
	faceplayer
	getqueststate QUEST_SHELL_COLLECTOR
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_ShellGirlDone
	goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_ShellReward
	goto_if_eq VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_ShellGirlWait
	msgbox TideQuest_Text_ShellGirlAsk
	startquest QUEST_SHELL_COLLECTOR
	call TideQuest_EventScript_ShellCount
	goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_ShellReward
	release
	end

TideQuest_EventScript_ShellGirlWait::
	call_if_unset FLAG_TIDE_SHELL_TOWN, TideQuest_EventScript_ShellHintTown
	call_if_unset FLAG_TIDE_SHELL_COVE, TideQuest_EventScript_ShellHintCove
	call_if_unset FLAG_TIDE_SHELL_POINT, TideQuest_EventScript_ShellHintPoint
	release
	end

TideQuest_EventScript_ShellGirlDone::
	msgbox TideQuest_Text_ShellRewardDone
	release
	end

TideQuest_EventScript_ShellHintTown::
	msgbox TideQuest_Text_ShellHintTown
	return

TideQuest_Text_ShellHintTown:
	.string "One shell is right here on this\n"
	.string "beach! I can almost smell it.$"

TideQuest_EventScript_ShellHintCove::
	msgbox TideQuest_Text_ShellHintCove
	return

TideQuest_Text_ShellHintCove:
	.string "One shell is in the cove, at the\n"
	.string "north end of ROUTE 1.$"

TideQuest_EventScript_ShellHintPoint::
	msgbox TideQuest_Text_ShellHintPoint
	return

TideQuest_Text_ShellHintPoint:
	.string "One is on the beach at TIDEMARK\n"
	.string "POINT. Go through the woods!$"

TideQuest_Text_ShellGirlAsk:
	.string "I am building the biggest sand\n"
	.string "castle in all of MAREA!\p"
	.string "It needs three special shells: a\n"
	.string "king, a queen and a guard.\p"
	.string "One is on this beach. One is in\n"
	.string "the cove on ROUTE 1.\p"
	.string "And one is at TIDEMARK POINT, but\n"
	.string "that is too far for my legs.\p"
	.string "Can you bring them to me? Please?$"

TideQuest_EventScript_ShellReward::
	msgbox TideQuest_Text_ShellRewardThanks
	giveitem ITEM_PEARL, 1
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_ShellRewardFull
	completequest QUEST_SHELL_COLLECTOR
	closemessage
	msgbox TideQuest_Text_ShellRewardDone
	release
	end

TideQuest_EventScript_ShellRewardFull::
	questready QUEST_SHELL_COLLECTOR
	msgbox TideQuest_Text_ShellRewardFull
	release
	end

TideQuest_Text_ShellRewardThanks:
	.string "Those are the ones! A king, a\n"
	.string "queen, and the guard looks grumpy!\p"
	.string "You can have this one. It is just\n"
	.string "round and white. So boring!$"

TideQuest_Text_ShellRewardDone:
	.string "My castle will stand forever! Or\n"
	.string "until the tide comes in.\p"
	.string "Do you know the SHELL HOUSE? She\n"
	.string "likes boring round ones.$"

TideQuest_Text_ShellRewardFull:
	.string "Oh, your BAG is full.\p"
	.string "Make some room and come back. I\n"
	.string "will keep it safe for you.$"

TideQuest_EventScript_ShellCount::
	setvar VAR_0x8009, 0
	call_if_unset FLAG_TIDE_SHELL_TOWN, TideQuest_EventScript_AddOne
	call_if_unset FLAG_TIDE_SHELL_COVE, TideQuest_EventScript_AddOne
	call_if_unset FLAG_TIDE_SHELL_POINT, TideQuest_EventScript_AddOne
	return

TideQuest_EventScript_ShellFound::
	call TideQuest_EventScript_ShellCount
	getqueststate QUEST_SHELL_COLLECTOR
	goto_if_eq VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_ShellWhose
	goto_if_ne VAR_0x8009, 0, TideQuest_EventScript_Back
	questready QUEST_SHELL_COLLECTOR
	msgbox TideQuest_Text_ShellAll
	return

TideQuest_EventScript_ShellWhose::
	msgbox TideQuest_Text_ShellWhose
	return

TideQuest_Text_ShellAll:
	.string "That makes three! Bring them to\n"
	.string "the girl on the beach in TIDEMARK.$"

TideQuest_Text_ShellWhose:
	.string "Somebody on the town beach would\n"
	.string "love to have this.$"

TideQuest_EventScript_ShellTown::
	lock
	playfanfare MUS_OBTAIN_ITEM
	message TideQuest_Text_ShellTown
	waitmessage
	waitfanfare
	removeobject VAR_LAST_TALKED
	call TideQuest_EventScript_ShellFound
	release
	end

TideQuest_Text_ShellTown:
	.string "{PLAYER} found a pink shell with\n"
	.string "tiny spikes, like a crown!$"

TideQuest_EventScript_Keeper::
	lock
	faceplayer
	getqueststate QUEST_LIGHTHOUSE_KEEPER
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_KeeperDone
	goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_KeeperReward
	goto_if_eq VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_KeeperHints
	msgbox TideQuest_Text_KeeperAsk
	startquest QUEST_LIGHTHOUSE_KEEPER
	call TideQuest_EventScript_LensCount
	goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_KeeperReward
	goto TideQuest_EventScript_KeeperHints

TideQuest_EventScript_KeeperHints::
	call_if_unset FLAG_TIDE_LENS_SHORE, TideQuest_EventScript_LensHintShore
	call_if_unset FLAG_TIDE_LENS_COVE, TideQuest_EventScript_LensHintCove
	call_if_unset FLAG_TIDE_LENS_WOODS, TideQuest_EventScript_LensHintWoods
	release
	end

TideQuest_EventScript_KeeperDone::
	msgbox TideQuest_Text_KeeperRewardDone
	release
	end

TideQuest_EventScript_LensHintShore::
	msgbox TideQuest_Text_LensHintShore
	return

TideQuest_Text_LensHintShore:
	.string "One piece fell down the cliff, to\n"
	.string "the shore below the LIGHTHOUSE.$"

TideQuest_EventScript_LensHintCove::
	msgbox TideQuest_Text_LensHintCove
	return

TideQuest_Text_LensHintCove:
	.string "The waves took one to the cove on\n"
	.string "ROUTE 1. Look west, by the trees.$"

TideQuest_EventScript_LensHintWoods::
	msgbox TideQuest_Text_LensHintWoods
	return

TideQuest_Text_LensHintWoods:
	.string "And a MURKROW took one to the\n"
	.string "upper pond in the woods. A thief!$"

TideQuest_Text_KeeperAsk:
	.string "Long ago, a guardian rose from the\n"
	.string "sea and saved these islands.\p"
	.string "I kept the light at TIDEMARK POINT\n"
	.string "burning for it, every night.\p"
	.string "Then a storm hit the tower, and\n"
	.string "the lens broke into three pieces.\p"
	.string "The stones are up again, but the\n"
	.string "lamp is still dark.\p"
	.string "I am too old to climb around.\n"
	.string "Would you look for them, please?$"

TideQuest_EventScript_KeeperReward::
	msgbox TideQuest_Text_KeeperRewardThanks
	giveitem ITEM_RARE_CANDY, 1
	goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_KeeperRewardFull
	completequest QUEST_LIGHTHOUSE_KEEPER
	unlocklore LORE_SEA_GUARDIAN
	playfanfare MUS_OBTAIN_ITEM
	message TideQuest_Text_LorePage
	waitmessage
	waitfanfare
	msgbox TideQuest_Text_KeeperRewardDone
	release
	end

TideQuest_EventScript_KeeperRewardFull::
	questready QUEST_LIGHTHOUSE_KEEPER
	msgbox TideQuest_Text_KeeperRewardFull
	release
	end

TideQuest_Text_KeeperRewardThanks:
	.string "All three! Look, they still fit.\p"
	.string "Hold the lens up to the sun. Can\n"
	.string "you see the old carving?\p"
	.string "Two wide wings, over the waves. My\n"
	.string "grandmother cut it into the glass.\p"
	.string "She used to say: “Never let the\n"
	.string "light die. It is not for ships.”$"

TideQuest_Text_KeeperRewardDone:
	.string "MARINA is waiting for this in the\n"
	.string "LIGHTHOUSE. I will send it up now.\l"
	.string "Go and see her light the lamp!\p"
	.string "On stormy nights I hear something\n"
	.string "sing, far out below the waves.\p"
	.string "It is not the wind.\n"
	.string "I know the wind.$"

TideQuest_Text_KeeperRewardFull:
	.string "Oh, your BAG is full.\p"
	.string "Make some room and come back. I\n"
	.string "will keep it safe for you.$"

TideQuest_Text_LorePage:
	.string "The QUEST BOOK has a new page\n"
	.string "under “Lore”!$"

TideQuest_EventScript_LensCount::
	setvar VAR_0x8009, 0
	call_if_unset FLAG_TIDE_LENS_SHORE, TideQuest_EventScript_AddOne
	call_if_unset FLAG_TIDE_LENS_COVE, TideQuest_EventScript_AddOne
	call_if_unset FLAG_TIDE_LENS_WOODS, TideQuest_EventScript_AddOne
	return

TideQuest_EventScript_LensFound::
	playfanfare MUS_OBTAIN_ITEM
	message TideQuest_Text_LensGot
	waitmessage
	waitfanfare
	removeobject VAR_LAST_TALKED
	call TideQuest_EventScript_LensCount
	getqueststate QUEST_LIGHTHOUSE_KEEPER
	goto_if_eq VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_LensWhose
	goto_if_ne VAR_0x8009, 0, TideQuest_EventScript_LensEnd
	questready QUEST_LIGHTHOUSE_KEEPER
	msgbox TideQuest_Text_LensAll
	release
	end

TideQuest_EventScript_LensWhose::
	msgbox TideQuest_Text_LensWhose
	release
	end

TideQuest_EventScript_LensEnd::
	closemessage
	release
	end

TideQuest_Text_LensGot:
	.string "{PLAYER} found a piece of thick,\n"
	.string "curved glass!$"

TideQuest_Text_LensWhose:
	.string "It must be from a very big lamp.\n"
	.string "Does somebody in TIDEMARK miss it?$"

TideQuest_Text_LensAll:
	.string "All 3 pieces of the lens! Bring\n"
	.string "them to the old man in TIDEMARK.$"

@ --- end of tide quests ---
