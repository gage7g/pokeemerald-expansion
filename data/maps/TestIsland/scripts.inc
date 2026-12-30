TestIsland_MapScripts::
	.byte 0

@ Test hooks. Walking onto the trigger tile in Pallet Town sends you here, and back.
TestIsland_EventScript_WarpIn::
	warp MAP_TEST_ISLAND, 9, 7
	waitstate
	end

TestIsland_EventScript_WarpOut::
	warp MAP_TIDEMARK_TOWN, 9, 11
	waitstate
	end

@ Test: proves Gen 4 and up Pokemon and moves exist in this build. Stepping on the tile gives a Gen 9 Pokemon.
TestIsland_EventScript_GiveTestMon::
	lockall
	setvar VAR_TEMP_E, 1
	givemon SPECIES_SPRIGATITO, 5, move1=MOVE_FLOWER_TRICK, move2=MOVE_SCRATCH
	goto_if_eq VAR_RESULT, 2, TestIsland_EventScript_NoRoom
	msgbox TestIsland_Text_GotMon, MSGBOX_DEFAULT
	releaseall
	end

TestIsland_EventScript_NoRoom::
	msgbox TestIsland_Text_NoRoom, MSGBOX_DEFAULT
	releaseall
	end

TestIsland_Text_GotMon:
	.string "You got Sprigatito, a Gen 9 mon!$"

TestIsland_Text_NoRoom:
	.string "No room in your party.$"

@ Test: forced battle with Shadow Lugia (level 10) so you can see its look. Stepping on the tile starts it.
TestIsland_EventScript_ShadowLugiaTest::
	lockall
	setvar VAR_TEMP_D, 1
	givemon SPECIES_LUGIA_SHADOW, 10
	msgbox TestIsland_Text_ShadowLugiaGiven, MSGBOX_DEFAULT
	msgbox TestIsland_Text_ShadowLugia, MSGBOX_DEFAULT
	setwildbattle SPECIES_LUGIA_SHADOW, 10
	dowildbattle
	releaseall
	end

TestIsland_Text_ShadowLugia:
	.string "A dark shape rises from the sea!$"

TestIsland_Text_ShadowLugiaGiven:
	.string "You got a Shadow Lugia too!$"

@ Test: Mega Evolution. Gives the Mega Bracelet and a Camerupt holding Cameruptite, then a trainer battle
@ against a Garchomp holding Garchompite Z, so both sides can Mega Evolve.
TestIsland_EventScript_MegaTest::
	lockall
	setvar VAR_TEMP_C, 1
	checkitem ITEM_MEGA_RING
	goto_if_eq VAR_RESULT, TRUE, TestIsland_EventScript_MegaTestGiveMon
	giveitem ITEM_MEGA_RING
TestIsland_EventScript_MegaTestGiveMon::
	givemon SPECIES_CAMERUPT, 50, item=ITEM_CAMERUPTITE, move1=MOVE_FLAMETHROWER, move2=MOVE_EARTH_POWER, move3=MOVE_ROCK_SLIDE, move4=MOVE_PROTECT
	goto_if_eq VAR_RESULT, 2, TestIsland_EventScript_NoRoom
	msgbox TestIsland_Text_MegaTestIntro, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_TEST_MEGA, TestIsland_Text_MegaTestDefeat
	releaseall
	end

TestIsland_Text_MegaTestIntro:
	.string "You got a Camerupt holding its Mega\n"
	.string "Stone. Time to test Mega Evolution!$"

TestIsland_Text_MegaTestDefeat:
	.string "Mega test done!$"


@ Test: gym gimmicks. Talk to the referee and pick a gym. You fight that gym leader, and the
@ battle starts with the gym's gimmick (weather, terrains, Swamp, Stealth Rock, Magic Room, Dark boost).
@ Your team is healed before and after. The leader's beaten flag is cleared so you can retest.
TestIsland_EventScript_GymReferee::
	lock
	faceplayer
	message TestIsland_Text_GymPick
	waitmessage
	dynmultichoice 0, 0, FALSE, 5, 0, DYN_MULTICHOICE_CB_NONE, TestIsland_Text_Gym1, TestIsland_Text_Gym2, TestIsland_Text_Gym3, TestIsland_Text_Gym4, TestIsland_Text_Gym5, TestIsland_Text_Gym6, TestIsland_Text_Gym7, TestIsland_Text_Gym8, TestIsland_Text_GymCancel
	closemessage
	switch VAR_RESULT
	case 0, TestIsland_EventScript_Gym1
	case 1, TestIsland_EventScript_Gym2
	case 2, TestIsland_EventScript_Gym3
	case 3, TestIsland_EventScript_Gym4
	case 4, TestIsland_EventScript_Gym5
	case 5, TestIsland_EventScript_Gym6
	case 6, TestIsland_EventScript_Gym7
	case 7, TestIsland_EventScript_Gym8
	release
	end

TestIsland_EventScript_Gym1::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_BROOKS, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_BROOKS
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym2::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_MARLEY, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_MARLEY
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym3::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_GIDEON, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_GIDEON
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym4::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_APOLLO, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_APOLLO
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym5::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_ROYCE, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_ROYCE
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym6::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_TOBIAS, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_TOBIAS
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym7::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_VENESSA, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_VENESSA
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_Gym8::
	special HealPlayerParty
	trainerbattle_no_intro TRAINER_LEADER_TYLER, TestIsland_Text_GymWin
	cleartrainerflag TRAINER_LEADER_TYLER
	goto TestIsland_EventScript_GymDone

TestIsland_EventScript_GymDone::
	special HealPlayerParty
	msgbox TestIsland_Text_GymAgain, MSGBOX_DEFAULT
	release
	end

TestIsland_Text_GymPick:
	.string "Which gym gimmick do you\n"
	.string "want to test?$"

TestIsland_Text_Gym1:
	.string "Gym 1 Rain$"

TestIsland_Text_Gym2:
	.string "Gym 2 Swamp$"

TestIsland_Text_Gym3:
	.string "Gym 3 Snow$"

TestIsland_Text_Gym4:
	.string "Gym 4 Sun$"

TestIsland_Text_Gym5:
	.string "Gym 5 Electric$"

TestIsland_Text_Gym6:
	.string "Gym 6 Psychic$"

TestIsland_Text_Gym7:
	.string "Gym 7 Rocks$"

TestIsland_Text_Gym8:
	.string "Gym 8 Fight Club$"

TestIsland_Text_GymCancel:
	.string "Cancel$"

TestIsland_Text_GymWin:
	.string "Gimmick test done!$"

TestIsland_Text_GymAgain:
	.string "Your team is healed.\n"
	.string "Talk to me to test another gym!$"

@ Test: the scientist. Talk to him and pick a test from the list (new tests get added here).
@ Walk 2 steps right from where you arrive, face up, and talk to him.
TestIsland_EventScript_Tester::
	lock
	faceplayer
	special HealPlayerParty
	message TestIsland_Text_TesterPick
	waitmessage
	dynmultichoice 0, 0, FALSE, 5, 0, DYN_MULTICHOICE_CB_NONE, TestIsland_Text_TestApex, TestIsland_Text_TestSynthetic, TestIsland_Text_TestTeams, TestIsland_Text_TestQuestBook, TestIsland_Text_TestLook, TestIsland_Text_TestOpening, TestIsland_Text_TestCasino, TestIsland_Text_TestCutsceneFx, TestIsland_Text_TestCancel
	closemessage
	switch VAR_RESULT
	case 0, TestIsland_EventScript_TestApex
	case 1, TestIsland_EventScript_TestSynthetic
	case 2, TestIsland_EventScript_TestTeams
	case 3, TestIsland_EventScript_TestQuestBook
	case 4, TestIsland_EventScript_TestLook
	case 5, TestIsland_EventScript_TestOpening
	case 6, TestIsland_EventScript_TestCasino
	case 7, TestIsland_EventScript_TestCutsceneFx
	release
	end

TestIsland_EventScript_TestDone::
	special HealPlayerParty
	msgbox TestIsland_Text_TesterDone, MSGBOX_DEFAULT
	release
	end

@ Apex Deoxys: optionally get a level 60 Metagross to fight it with, then fight it.
TestIsland_EventScript_TestApex::
	msgbox TestIsland_Text_ApexWantMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, TestIsland_EventScript_TestApexFight
	givemon SPECIES_METAGROSS, 60, nature=NATURE_JOLLY, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_METEOR_MASH, move2=MOVE_EARTHQUAKE, move3=MOVE_BULLET_PUNCH, move4=MOVE_ICE_PUNCH
	goto_if_eq VAR_RESULT, 2, TestIsland_EventScript_NoRoom
	msgbox TestIsland_Text_ApexGotMon, MSGBOX_DEFAULT
TestIsland_EventScript_TestApexFight::
	msgbox TestIsland_Text_ApexIntro, MSGBOX_DEFAULT
	closemessage
	call EventScript_ApexDeoxysBattle
	goto TestIsland_EventScript_TestDone

TestIsland_Text_TesterPick:
	.string "Your team is healed.\n"
	.string "What do you want to test?$"

TestIsland_Text_TestApex:
	.string "Apex Deoxys$"

TestIsland_Text_TestCancel:
	.string "Cancel$"

TestIsland_Text_TesterDone:
	.string "Test done! Your team is healed.\n"
	.string "Talk to me to test again.$"

TestIsland_Text_ApexWantMon:
	.string "Want a level 60 Metagross to\n"
	.string "fight it with?$"

TestIsland_Text_ApexGotMon:
	.string "You got a Metagross!$"

TestIsland_Text_ApexIntro:
	.string "Apex Deoxys is 10 levels above your\n"
	.string "level cap. Watch it change form!$"

@ Synthetic shinies: get a synthetic shiny Mewtwo holding Mewtwonite X (navy, Mega X), then fight a
@ trainer whose whole team is synthetic shinies (navy Mega Mewtwo Y and admin aces).
TestIsland_EventScript_TestSynthetic::
	checkitem ITEM_MEGA_RING
	goto_if_eq VAR_RESULT, TRUE, TestIsland_EventScript_TestSyntheticGive
	giveitem ITEM_MEGA_RING
TestIsland_EventScript_TestSyntheticGive::
	givemon SPECIES_MEWTWO, 60, item=ITEM_MEWTWONITE_X, move1=MOVE_BULK_UP, move2=MOVE_DRAIN_PUNCH, move3=MOVE_ZEN_HEADBUTT, move4=MOVE_ICE_PUNCH
	goto_if_eq VAR_RESULT, 2, TestIsland_EventScript_NoRoom
	goto_if_eq VAR_RESULT, 1, TestIsland_EventScript_TestSyntheticInPC
	setvar VAR_0x8004, PARTY_SIZE
	callnative Script_MakePartyMonSynthetic
	msgbox TestIsland_Text_SyntheticGotMon, MSGBOX_DEFAULT
	trainerbattle_no_intro TRAINER_TEST_SYNTHETIC, TestIsland_Text_SyntheticDefeat
	cleartrainerflag TRAINER_TEST_SYNTHETIC
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_TestSyntheticInPC::
	msgbox TestIsland_Text_SyntheticPartyFull, MSGBOX_DEFAULT
	release
	end

TestIsland_Text_TestSynthetic:
	.string "Synthetic shinies$"

TestIsland_Text_SyntheticGotMon:
	.string "You got a synthetic shiny Mewtwo\n"
	.string "holding Mewtwonite X!$"

TestIsland_Text_SyntheticDefeat:
	.string "Synthetic shiny test done!$"

TestIsland_Text_SyntheticPartyFull:
	.string "Your party was full, so the Mewtwo\n"
	.string "went to the PC as a normal Mewtwo.\p"
	.string "Make room in your party and\n"
	.string "try again.$"

@ Trainer teams: fight any of the new Elite Four / champion / Oscar / Helix teams. Raid and
@ post-game fights are double battles (you need 2 Pokemon). Your team is healed before and after.
TestIsland_EventScript_TestTeams::
	message TestIsland_Text_TeamPick
	waitmessage
	dynmultichoice 0, 0, FALSE, 6, 0, DYN_MULTICHOICE_CB_NONE, TestIsland_Text_Team_EliteFourHank, TestIsland_Text_Team_EliteFourKaito, TestIsland_Text_Team_EliteFourMira, TestIsland_Text_Team_EliteFourLucien, TestIsland_Text_Team_ChampionKairi, TestIsland_Text_Team_ExChampionOscar, TestIsland_Text_Team_HelixBossOctavian, TestIsland_Text_Team_HelixBossOctavianPostgame, TestIsland_Text_Team_HelixAdminGene1, TestIsland_Text_Team_HelixAdminGene2, TestIsland_Text_Team_HelixAdminGene3, TestIsland_Text_Team_HelixAdminLocus1, TestIsland_Text_Team_HelixAdminLocus2, TestIsland_Text_Team_HelixAdminLocus3, TestIsland_Text_Team_HelixAdminVector1, TestIsland_Text_Team_HelixAdminVector2, TestIsland_Text_Team_HelixAdminVector3, TestIsland_Text_Team_HelixAdminCodon1, TestIsland_Text_Team_HelixAdminCodon2, TestIsland_Text_Team_HelixAdminCodon3, TestIsland_Text_TestCancel
	closemessage
	switch VAR_RESULT
	case 0, TestIsland_EventScript_Team_EliteFourHank
	case 1, TestIsland_EventScript_Team_EliteFourKaito
	case 2, TestIsland_EventScript_Team_EliteFourMira
	case 3, TestIsland_EventScript_Team_EliteFourLucien
	case 4, TestIsland_EventScript_Team_ChampionKairi
	case 5, TestIsland_EventScript_Team_ExChampionOscar
	case 6, TestIsland_EventScript_Team_HelixBossOctavian
	case 7, TestIsland_EventScript_Team_HelixBossOctavianPostgame
	case 8, TestIsland_EventScript_Team_HelixAdminGene1
	case 9, TestIsland_EventScript_Team_HelixAdminGene2
	case 10, TestIsland_EventScript_Team_HelixAdminGene3
	case 11, TestIsland_EventScript_Team_HelixAdminLocus1
	case 12, TestIsland_EventScript_Team_HelixAdminLocus2
	case 13, TestIsland_EventScript_Team_HelixAdminLocus3
	case 14, TestIsland_EventScript_Team_HelixAdminVector1
	case 15, TestIsland_EventScript_Team_HelixAdminVector2
	case 16, TestIsland_EventScript_Team_HelixAdminVector3
	case 17, TestIsland_EventScript_Team_HelixAdminCodon1
	case 18, TestIsland_EventScript_Team_HelixAdminCodon2
	case 19, TestIsland_EventScript_Team_HelixAdminCodon3
	release
	end

TestIsland_EventScript_Team_EliteFourHank::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_HANK, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_ELITE_FOUR_HANK
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_EliteFourKaito::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_KAITO, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_ELITE_FOUR_KAITO
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_EliteFourMira::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_MIRA, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_ELITE_FOUR_MIRA
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_EliteFourLucien::
	trainerbattle_no_intro TRAINER_ELITE_FOUR_LUCIEN, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_ELITE_FOUR_LUCIEN
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_ChampionKairi::
	trainerbattle_no_intro TRAINER_CHAMPION_KAIRI, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_CHAMPION_KAIRI
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_ExChampionOscar::
	trainerbattle_no_intro TRAINER_EX_CHAMPION_OSCAR, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_EX_CHAMPION_OSCAR
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixBossOctavian::
	trainerbattle_no_intro TRAINER_HELIX_BOSS_OCTAVIAN, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_BOSS_OCTAVIAN
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixBossOctavianPostgame::
	trainerbattle_no_intro TRAINER_HELIX_BOSS_OCTAVIAN_POSTGAME, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_BOSS_OCTAVIAN_POSTGAME
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminGene1::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_1, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_GENE_1
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminGene2::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_2, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_GENE_2
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminGene3::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_3, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_GENE_3
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminLocus1::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_1, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_LOCUS_1
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminLocus2::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_2, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_LOCUS_2
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminLocus3::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_3, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_LOCUS_3
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminVector1::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_1, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_VECTOR_1
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminVector2::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_2, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_VECTOR_2
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminVector3::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_3, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_VECTOR_3
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminCodon1::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_1, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_CODON_1
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminCodon2::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_2, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_CODON_2
	goto TestIsland_EventScript_TestDone

TestIsland_EventScript_Team_HelixAdminCodon3::
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_3, TestIsland_Text_TeamWin
	cleartrainerflag TRAINER_HELIX_ADMIN_CODON_3
	goto TestIsland_EventScript_TestDone

TestIsland_Text_TestTeams:
	.string "Trainer teams$"

TestIsland_Text_TeamPick:
	.string "Which team do you want to fight?$"

TestIsland_Text_TeamWin:
	.string "Team test done!$"

TestIsland_Text_Team_EliteFourHank:
	.string "E4 Hank$"

TestIsland_Text_Team_EliteFourKaito:
	.string "E4 Kaito$"

TestIsland_Text_Team_EliteFourMira:
	.string "E4 Mira$"

TestIsland_Text_Team_EliteFourLucien:
	.string "E4 Lucien$"

TestIsland_Text_Team_ChampionKairi:
	.string "Champion Kairi$"

TestIsland_Text_Team_ExChampionOscar:
	.string "Oscar$"

TestIsland_Text_Team_HelixBossOctavian:
	.string "Octavian raid$"

TestIsland_Text_Team_HelixBossOctavianPostgame:
	.string "Octavian post$"

TestIsland_Text_Team_HelixAdminGene1:
	.string "Gene 1$"

TestIsland_Text_Team_HelixAdminGene2:
	.string "Gene raid$"

TestIsland_Text_Team_HelixAdminGene3:
	.string "Gene post$"

TestIsland_Text_Team_HelixAdminLocus1:
	.string "Locus 1$"

TestIsland_Text_Team_HelixAdminLocus2:
	.string "Locus raid$"

TestIsland_Text_Team_HelixAdminLocus3:
	.string "Locus post$"

TestIsland_Text_Team_HelixAdminVector1:
	.string "Vector 1$"

TestIsland_Text_Team_HelixAdminVector2:
	.string "Vector raid$"

TestIsland_Text_Team_HelixAdminVector3:
	.string "Vector post$"

TestIsland_Text_Team_HelixAdminCodon1:
	.string "Codon 1$"

TestIsland_Text_Team_HelixAdminCodon2:
	.string "Codon raid$"

TestIsland_Text_Team_HelixAdminCodon3:
	.string "Codon post$"


@ Shadow Lugia's overworld sprite, standing on the right side of the island so you can see it.
TestIsland_EventScript_ShadowLugiaStatue::
	lock
	faceplayer
	playmoncry SPECIES_LUGIA_SHADOW, CRY_MODE_NORMAL
	msgbox TestIsland_Text_ShadowLugiaStatue, MSGBOX_DEFAULT
	waitmoncry
	release
	end

TestIsland_Text_ShadowLugiaStatue:
	.string "Shadow Lugia's overworld sprite.\n"
	.string "Its party icon is new too!$"

@ Quest book: gives the book and fills it with test data (all 8 Tidemark Isle quests: 5 in progress,
@ Mom's Pantry ready to claim, First Entries and the Lighthouse Keeper done, the lore entry, and main
@ quest step 2). Open it from the Key Items pocket in your bag.
TestIsland_EventScript_TestQuestBook::
	checkitem ITEM_QUEST_BOOK
	goto_if_eq VAR_RESULT, TRUE, TestIsland_EventScript_TestQuestBookFill
	giveitem ITEM_QUEST_BOOK
TestIsland_EventScript_TestQuestBookFill::
	startquest QUEST_PYUKUMUKU_RESCUE
	startquest QUEST_SHELL_COLLECTOR
	startquest QUEST_TIDE_POOL_FISHING
	startquest QUEST_LOST_LETTER
	startquest QUEST_LIFEGUARD_DRILL
	questready QUEST_MOMS_PANTRY
	completequest QUEST_FIRST_ENTRIES
	completequest QUEST_LIGHTHOUSE_KEEPER
	unlocklore LORE_SEA_GUARDIAN
	setmainquest MAIN_QUEST_GYM_1
	msgbox TestIsland_Text_QuestBookReady, MSGBOX_DEFAULT
	release
	end

TestIsland_Text_TestQuestBook:
	.string "Quest book$"

TestIsland_Text_QuestBookReady:
	.string "The quest book is filled with test\n"
	.string "quests. Open it from the Key Items\l"
	.string "pocket in your bag!$"

@ Character customization: change your outfit, skin tone and clothing colors (watch your character).
TestIsland_EventScript_TestLook::
	call EventScript_CharacterCustomization
	release
	end

TestIsland_Text_TestLook:
	.string "Customize look$"

@ Opening cutscene: plays both clips, then puts you in the player's room in Pallet Town to pick your look
@ (the same as a new game).
TestIsland_EventScript_TestOpening::
	setvar VAR_OPENING_STATE, 0
	warp MAP_HELIX_OPENING_CRATER, 15, 14
	waitstate
	release
	end

TestIsland_Text_TestOpening:
	.string "Opening cutscene$"

@ Casino: gives the Coin Case and tops you up to 1000 coins, then pick a game.
TestIsland_EventScript_TestCasino::
	checkitem ITEM_COIN_CASE
	goto_if_eq VAR_RESULT, TRUE, TestIsland_EventScript_TestCasinoCoins
	giveitem ITEM_COIN_CASE
	setflag FLAG_GOT_COIN_CASE
TestIsland_EventScript_TestCasinoCoins::
	checkcoins VAR_TEMP_1
	goto_if_ge VAR_TEMP_1, 1000, TestIsland_EventScript_TestCasinoPick
	addcoins 1000
TestIsland_EventScript_TestCasinoPick::
	message TestIsland_Text_CasinoPick
	waitmessage
	dynmultichoice 0, 0, FALSE, 5, 0, DYN_MULTICHOICE_CB_NONE, TestIsland_Text_CasinoSlots, TestIsland_Text_CasinoRoulette, TestIsland_Text_CasinoBlackjack, TestIsland_Text_CasinoHoldem, TestIsland_Text_TestCancel
	closemessage
	switch VAR_RESULT
	case 0, TestIsland_EventScript_CasinoSlots
	case 1, TestIsland_EventScript_CasinoRoulette
	case 2, TestIsland_EventScript_CasinoBlackjack
	case 3, TestIsland_EventScript_CasinoHoldem
	release
	end

TestIsland_EventScript_CasinoSlots::
	setvar VAR_TEMP_1, 0
	playslotmachine VAR_TEMP_1
	release
	end

TestIsland_EventScript_CasinoRoulette::
	setvar VAR_0x8004, 0
	special PlayRoulette
	release
	end

TestIsland_EventScript_CasinoBlackjack::
	special PlayBlackjackTable
	release
	end

TestIsland_EventScript_CasinoHoldem::
	special PlayHoldemTable
	release
	end

TestIsland_Text_TestCasino:
	.string "Casino games$"

TestIsland_Text_CasinoPick:
	.string "You have the Coin Case and at\n"
	.string "least 1000 coins. Pick a game!$"

TestIsland_Text_CasinoSlots:
	.string "Slots$"

TestIsland_Text_CasinoRoulette:
	.string "Roulette$"

TestIsland_Text_CasinoBlackjack:
	.string "Blackjack$"

TestIsland_Text_CasinoHoldem:
	.string "Texas Hold'em$"

@ Cutscene effects (src/helix_cutscene.c): plays every effect one after another. Lightning goes from the
@ scientist to the referee two steps to the left. The background smoke goes on while the text is open.
TestIsland_EventScript_TestCutsceneFx::
	callnative Script_CutsceneBarsIn, waitstate=1
	msgbox TestIsland_Text_FxBars, MSGBOX_DEFAULT
	closemessage
	fadescreenspeed FADE_TO_BLACK, 1
	fadescreenspeed FADE_FROM_BLACK, 1
	delay 20
	setvar VAR_0x8004, 120 @ x on the screen
	setvar VAR_0x8005, 88 @ y on the screen
	callnative Script_MeteorFall, waitstate=1
	delay 20
	setvar VAR_0x8004, 2 @ pulses
	setvar VAR_0x8005, RGB(18, 6, 31) @ violet
	setvar VAR_0x8006, 8 @ strength
	callnative Script_GlowPulse, waitstate=1
	delay 20
	setvar VAR_0x8004, LOCALID_TEST_ISLAND_TESTER
	setvar VAR_0x8005, LOCALID_TEST_ISLAND_GYM_REFEREE
	setvar VAR_0x8006, 90 @ frames
	playse SE_THUNDER
	callnative Script_EnergyArcs, waitstate=1
	delay 20
	setvar VAR_0x8004, LOCALID_TEST_ISLAND_TESTER
	playse SE_SHINY
	callnative Script_SparkleBurst, waitstate=1
	delay 20
	setvar VAR_0x8004, LOCALID_TEST_ISLAND_GYM_REFEREE
	setvar VAR_0x8005, 90 @ frames
	setvar VAR_0x8006, 1 @ wait for it
	callnative Script_SmokePuffs, waitstate=1
	setvar VAR_0x8004, LOCALID_TEST_ISLAND_TESTER
	setvar VAR_0x8005, 300 @ frames
	setvar VAR_0x8006, 0 @ in the background
	callnative Script_SmokePuffs, waitstate=1
	msgbox TestIsland_Text_FxSmoke, MSGBOX_DEFAULT
	closemessage
	callnative Script_CutsceneBarsOut, waitstate=1
	goto TestIsland_EventScript_TestDone

TestIsland_Text_TestCutsceneFx:
	.string "Cutscene effects$"

TestIsland_Text_FxBars:
	.string "The film bars are in. This text\n"
	.string "should be easy to read.\p"
	.string "Next: a fade, the meteor, a violet\n"
	.string "glow, lightning, sparkles and smoke.$"

TestIsland_Text_FxSmoke:
	.string "Smoke rises in the background while\n"
	.string "you read this. Now the bars go out.$"
