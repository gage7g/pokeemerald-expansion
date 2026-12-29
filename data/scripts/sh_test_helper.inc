@ TEST ONLY, made by dev_scripts/gen4/link_victory.py: the helper in Tidemark. Take it out before release (--no-test).
SH_EventScript_TestHelper::
	lock
	faceplayer
	message SH_Text_TestHello
	waitmessage
	dynmultichoice 0, 0, FALSE, 6, 0, DYN_MULTICHOICE_CB_NONE, SH_Text_TestKit, SH_Text_TestTestIsland, SH_Text_TestDuskmurkTown, SH_Text_TestGlaciaCity, SH_Text_TestDuneScar, SH_Text_TestLumaraCity, SH_Text_TestHelixTower_1F, SH_Text_TestCloudRidge, SH_Text_TestDrakeshire, SH_Text_TestNightfallCity, SH_Text_TestMagmaw, SH_Text_TestNewVictoryRoad_1F, SH_Text_TestMareaLeague_Lobby, SH_Text_TestOldVictoryRoad_1F, SH_Text_TestCancel
	closemessage
	switch VAR_RESULT
	case 0, SH_EventScript_TestKit
	case 1, SH_EventScript_TestTestIsland
	case 2, SH_EventScript_TestDuskmurkTown
	case 3, SH_EventScript_TestGlaciaCity
	case 4, SH_EventScript_TestDuneScar
	case 5, SH_EventScript_TestLumaraCity
	case 6, SH_EventScript_TestHelixTower_1F
	case 7, SH_EventScript_TestCloudRidge
	case 8, SH_EventScript_TestDrakeshire
	case 9, SH_EventScript_TestNightfallCity
	case 10, SH_EventScript_TestMagmaw
	case 11, SH_EventScript_TestNewVictoryRoad_1F
	case 12, SH_EventScript_TestMareaLeague_Lobby
	case 13, SH_EventScript_TestOldVictoryRoad_1F
	release
	end

SH_EventScript_TestTestIsland::
	warp MAP_TEST_ISLAND, 9, 7
	waitstate
	release
	end

SH_EventScript_TestDuskmurkTown::
	warp MAP_DUSKMURK_TOWN, 24, 24
	waitstate
	release
	end

SH_EventScript_TestGlaciaCity::
	warp MAP_GLACIA_CITY, 10, 43
	waitstate
	release
	end

SH_EventScript_TestDuneScar::
	warp MAP_DUNE_SCAR, 37, 14
	waitstate
	release
	end

SH_EventScript_TestLumaraCity::
	warp MAP_LUMARA_CITY, 14, 39
	waitstate
	release
	end

SH_EventScript_TestHelixTower_1F::
	warp MAP_HELIX_TOWER_1F, 18, 24
	waitstate
	release
	end

SH_EventScript_TestCloudRidge::
	warp MAP_CLOUD_RIDGE, 9, 37
	waitstate
	release
	end

SH_EventScript_TestDrakeshire::
	warp MAP_DRAKESHIRE, 22, 36
	waitstate
	release
	end

SH_EventScript_TestNightfallCity::
	warp MAP_NIGHTFALL_CITY, 14, 27
	waitstate
	release
	end

SH_EventScript_TestMagmaw::
	warp MAP_MAGMAW, 14, 33
	waitstate
	release
	end

SH_EventScript_TestNewVictoryRoad_1F::
	warp MAP_NEW_VICTORY_ROAD_1F, 28, 43
	waitstate
	release
	end

SH_EventScript_TestMareaLeague_Lobby::
	warp MAP_MAREA_LEAGUE_LOBBY, 12, 15
	waitstate
	release
	end

SH_EventScript_TestOldVictoryRoad_1F::
	warp MAP_OLD_VICTORY_ROAD_1F, 29, 46
	waitstate
	release
	end

SH_EventScript_TestKit::
	givemon SPECIES_METAGROSS, 80, move1=MOVE_METEOR_MASH, move2=MOVE_EARTHQUAKE, move3=MOVE_ZEN_HEADBUTT, move4=MOVE_BULLET_PUNCH
	givemon SPECIES_BIBAREL, 80, move1=MOVE_SURF, move2=MOVE_CUT, move3=MOVE_STRENGTH, move4=MOVE_ROCK_SMASH
	setflag FLAG_SYS_POKEMON_GET
	setflag FLAG_SYS_B_DASH
	setflag FLAG_BADGE01_GET
	setflag FLAG_BADGE02_GET
	setflag FLAG_BADGE03_GET
	setflag FLAG_BADGE04_GET
	setflag FLAG_BADGE05_GET
	setflag FLAG_BADGE06_GET
	setflag FLAG_BADGE07_GET
	giveitem ITEM_CARD_KEY
	giveitem ITEM_MAX_REPEL, 20
	special HealPlayerParty
	msgbox SH_Text_TestKitDone, MSGBOX_DEFAULT
	release
	end

SH_Text_TestHello:
	.string "TEST HELPER: Use me on a test save\n"
	.string "only. Where do you want to go?$"

SH_Text_TestKitDone:
	.string "You got a strong team, 7 badges,\n"
	.string "the keycard and Repels.\p"
	.string "BIBAREL knows Cut, Surf, Strength\n"
	.string "and Rock Smash.$"

SH_Text_TestKit:
	.string "Test team + badges$"

SH_Text_TestCancel:
	.string "Cancel$"

SH_Text_TestTestIsland:
	.string "Test Island$"

SH_Text_TestDuskmurkTown:
	.string "Duskmurk$"

SH_Text_TestGlaciaCity:
	.string "Glacia$"

SH_Text_TestDuneScar:
	.string "Dune Scar$"

SH_Text_TestLumaraCity:
	.string "Lumara$"

SH_Text_TestHelixTower_1F:
	.string "Helix tower$"

SH_Text_TestCloudRidge:
	.string "Cloud Ridge$"

SH_Text_TestDrakeshire:
	.string "Drakeshire$"

SH_Text_TestNightfallCity:
	.string "Noxlight$"

SH_Text_TestMagmaw:
	.string "Magmaw$"

SH_Text_TestNewVictoryRoad_1F:
	.string "New Victory Road$"

SH_Text_TestMareaLeague_Lobby:
	.string "Marea League$"

SH_Text_TestOldVictoryRoad_1F:
	.string "Old Victory Road$"

