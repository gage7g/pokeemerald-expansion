@ Shining Helix, scenes 13 to 19: one year later, the new Victory Road, the MAREA League, the old Victory Road, G-649.
@ Hooked into the maps by dev_scripts/gen4/story_after.py. Starts when VAR_SH_FINALE = SHF_ST_HOME (set at dawn on Magmaw).
@ All labels here start with SHA_ so that they never clash with the raid (SHF_).
@ Lost battles: normal blackout. VAR_SH_FINALE and the flags remember everybody you already beat.

@ ================================================================================ shared pieces
SHA_EventScript_Shake::
	setvar VAR_0x8004, 1  @ vertical pan
	setvar VAR_0x8005, 2  @ horizontal pan
	setvar VAR_0x8006, 8  @ num shakes
	setvar VAR_0x8007, 4  @ shake delay
	special ShakeCamera
	return

SHA_Movement_Flicker:
	set_invisible
	delay_4
	set_visible
	delay_4
	set_invisible
	delay_2
	set_visible
	delay_8
	step_end

@ ================================================================================ SCENE 13: one year later, at home
SHA_Home_Setup::
	setflag FLAG_TEMP_1F
	return

SHA_Home_EventScript_Morning::
	lockall
	setflag FLAG_SHA_YEAR_LATER  @ HELIX is gone from every map
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	applymovement LOCALID_PLAYERS_HOUSE_1F_MOM, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHA_Home_Text_Mom1, MSGBOX_DEFAULT
	closemessage
	playse SE_BANG
	waitse
	playbgm MUS_RG_ENCOUNTER_RIVAL, FALSE
	clearflag FLAG_TEMP_1F
	addobject LOCALID_AFTER_HOME_TYLER
	applymovement LOCALID_AFTER_HOME_TYLER, SHA_Home_Movement_TylerIn
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	msgbox SHA_Home_Text_Tyler1, MSGBOX_DEFAULT
	msgbox SHA_Home_Text_Mom2, MSGBOX_DEFAULT
	msgbox SHA_Home_Text_Tyler2, MSGBOX_DEFAULT
	msgbox SHA_Home_Text_Tyler3, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_AFTER_HOME_TYLER, SHA_Home_Movement_TylerOut
	waitmovement 0
	removeobject LOCALID_AFTER_HOME_TYLER
	playse SE_EXIT
	fadedefaultbgm
	setvar VAR_SH_FINALE, SHF_ST_LEAGUE
	setmainquest MAIN_QUEST_LEAGUE
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	msgbox SHA_Home_Text_Mom3, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

SHA_Home_Movement_TylerIn:
	walk_fast_up
	walk_fast_up
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_in_place_faster_up
	step_end

SHA_Home_Movement_TylerOut:
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_left
	walk_fast_down
	walk_fast_down
	step_end

SHA_Home_Text_Mom1:
	.string "MOM: You're up early! Eat\n"
	.string "something first. There is a very\l"
	.string "loud boy in front of the…$"

SHA_Home_Text_Tyler1:
	.string "TYLER: LOSER! It opens TODAY!$"

SHA_Home_Text_Mom2:
	.string "MOM: …house.$"

SHA_Home_Text_Tyler2:
	.string "TYLER: The new VICTORY ROAD! They\n"
	.string "built stairs into the volcano!\p"
	.string "And at the top there are four\n"
	.string "ELITES, and then KAIRI.$"

SHA_Home_Text_Tyler3:
	.string "TYLER: The ferry goes to MAGMAW\n"
	.string "now. With a snack bar.\p"
	.string "I'm not waiting for you.\n"
	.string "…Five minutes. Then I'm not.$"

SHA_Home_Text_Mom3:
	.string "MOM: I like that boy. Take a\n"
	.string "sandwich for him, too.$"

@ ================================================================================ SCENE 14: the new Victory Road opens. 
@ The gate, the road and the League are built by the map workers. The Rookie stands in front of the new entrance on Magmaw.
SHA_Magmaw_Setup::
	setflag FLAG_TEMP_1F
	call_if_ge VAR_SH_FINALE, SHF_ST_LEAGUE, SHA_Magmaw_EventScript_ShowOfficer
	return

SHA_Magmaw_EventScript_ShowOfficer::
	clearflag FLAG_TEMP_1F
	setflag FLAG_NEW_VICTORY_ROAD_OPEN  @ the hiker is gone, the officer stands there now
	call_if_ge VAR_SH_FINALE, SHF_ST_ROAD, SHA_Magmaw_EventScript_OfficerAside
	return

SHA_Magmaw_EventScript_OfficerAside::
	setobjectxyperm LOCALID_AFTER_OFFICER, 21, 13
	setobjectmovementtype LOCALID_AFTER_OFFICER, MOVEMENT_TYPE_FACE_DOWN
	return

SHA_League_EventScript_Officer::
	lock
	faceplayer
	goto_if_ge VAR_SH_FINALE, SHF_ST_ROAD, SHA_League_EventScript_OfficerAfter
	msgbox SHA_League_Text_Rookie1, MSGBOX_DEFAULT
	msgbox SHA_League_Text_Rookie2, MSGBOX_DEFAULT
	msgbox SHA_League_Text_Rookie3, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SH_FINALE, SHF_ST_ROAD
	call_if_eq VAR_FACING, DIR_EAST, SHA_League_EventScript_AsideDown
	call_if_ne VAR_FACING, DIR_EAST, SHA_League_EventScript_AsideLeft
	copyobjectxytoperm LOCALID_AFTER_OFFICER
	release
	end

SHA_League_EventScript_OfficerAfter::
	msgbox SHA_League_Text_Rest, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SHA_League_EventScript_OfficerNo
	msgbox SHA_League_Text_RestYes, MSGBOX_DEFAULT
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	msgbox SHA_League_Text_RestDone, MSGBOX_DEFAULT
	release
	end

SHA_League_EventScript_OfficerNo::
	msgbox SHA_League_Text_Rookie3, MSGBOX_DEFAULT
	release
	end

SHA_League_EventScript_AsideLeft::
	applymovement LOCALID_AFTER_OFFICER, SHA_League_Movement_AsideLeft
	waitmovement 0
	return

SHA_League_EventScript_AsideDown::  @ you stand on the left
	applymovement LOCALID_AFTER_OFFICER, SHA_League_Movement_AsideDown
	waitmovement 0
	return

SHA_League_Movement_AsideLeft:
	walk_left
	walk_down
	walk_in_place_faster_down
	step_end

SHA_League_Movement_AsideDown:
	walk_down
	walk_in_place_faster_left
	step_end

SHA_League_Text_Rest:
	.string "OFFICER: The climb is long. Do\n"
	.string "your POKéMON need a rest first?$"

SHA_League_Text_RestYes:
	.string "OFFICER: I have a blanket, soup\n"
	.string "and one very sleepy EEVEE.$"

SHA_League_Text_RestDone:
	.string "OFFICER: All fit again!\n"
	.string "Go get it, {PLAYER}!$"

@ the boatman and the sign on Magmaw, one year later
SHA_Magmaw_EventScript_Boatman::
	lock
	faceplayer
	setvar VAR_0x8004, 6
	goto SH_EventScript_Ferry

SHA_Magmaw_EventScript_Sign::
	msgbox SHA_Magmaw_Text_Sign, MSGBOX_SIGN
	end

SHA_Magmaw_Text_Sign:
	.string "MAGMAW LANDING\n"
	.string "VICTORY ROAD: up at the crater.\p"
	.string "MAREA LEAGUE: behind it, on top.\n"
	.string "Everybody is welcome.$"

@ the sixth stop of the ferry (sh_ferry.inc)
SH_EventScript_FerryAsk6::
	goto_if_eq VAR_0x8004, 6, SH_EventScript_FerryNone
	goto_if_lt VAR_SH_FINALE, SHF_ST_LEAGUE, SH_EventScript_FerryNone
	msgbox SH_Text_FerrySail6, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, SH_EventScript_FerryNone
	msgbox SH_Text_FerryAllAboard
	closemessage
	warp MAP_MAGMAW, 32, 57
	waitstate
	release
	end

SH_Text_FerrySail6:
	.string "Sail to MAGMAW, to the new\n"
	.string "VICTORY ROAD?$"

SHA_League_Text_Rookie1:
	.string "OFFICER: Stop! Badge check! Eight\n"
	.string "badges, please!\p"
	.string "…I'm kidding. Half of my report\n"
	.string "was about you.$"

SHA_League_Text_Rookie2:
	.string "OFFICER: Yes, OFFICER! Not rookie!\n"
	.string "Since spring!\p"
	.string "They kept the cells, you know. No\n"
	.string "doors anymore. KAIRI wants people\l"
	.string "to see them on the way up.$"

SHA_League_Text_Rookie3:
	.string "OFFICER: VICTORY ROAD is open.\n"
	.string "Go get it, {PLAYER}!$"

@ ================================================================================ SCENE 15: Kairi (champion's hall). Loss = whiteout as usual.
@ Called from MareaLeague_ChampionHall and MareaLeague_HallOfFame.
SHA_Champion_EventScript_Intro::
	playbgm MUS_ENCOUNTER_CHAMPION, FALSE
	msgbox SHA_Champion_Text_Kairi1, MSGBOX_DEFAULT
	msgbox SHA_Champion_Text_Kairi2, MSGBOX_DEFAULT
	closemessage
	return

SHA_Champion_EventScript_After::
	goto_if_set FLAG_IS_CHAMPION, SHA_Champion_EventScript_AfterAgain
	msgbox SHA_Champion_Text_Kairi3, MSGBOX_DEFAULT
	msgbox SHA_Champion_Text_Kairi4, MSGBOX_DEFAULT
	return

SHA_Champion_EventScript_AfterAgain::
	msgbox MareaLeague_ChampionHall_Text_After, MSGBOX_DEFAULT
	return

@ right before the record is saved
SHA_Fame_EventScript_Champion::
	goto_if_ge VAR_SH_FINALE, SHF_ST_CHAMPION, SHA_Fame_EventScript_NotFirst
	setvar VAR_SH_FINALE, SHF_ST_CHAMPION
	clearflag FLAG_SHF_MET
	setmainquest MAIN_QUEST_OLD_ROAD
	setvar VAR_SHA_CALL, 1
SHA_Fame_EventScript_NotFirst::
	return

@ the first morning as champion: Pike calls. Frame script of Tidemark (VAR_SHA_CALL = 1).
SHA_Tidemark_EventScript_PikeCalls::
	lockall
	delay 40
	playse SE_PIN
	waitse
	delay 20
	msgbox SHA_Tidemark_Text_PikeCalls, MSGBOX_DEFAULT
	closemessage
	setvar VAR_SHA_CALL, 2
	releaseall
	end

SHA_Tidemark_Text_PikeCalls:
	.string "PIKE: Good morning, CHAMPION!\n"
	.string "CHIEF PIKE here, from LUMARA.\p"
	.string "People see lights at night. In the\n"
	.string "OLD VICTORY ROAD, of all places.\p"
	.string "It fell in years ago. Nobody\n"
	.string "should be in there.\p"
	.string "Meet me at the entrance, will you?\n"
	.string "North-west corner of the city.$"

SHA_Champion_Text_Kairi1:
	.string "KAIRI: One year. Every day I\n"
	.string "looked at that staircase.\p"
	.string "The night on MAGMAW, I stood\n"
	.string "behind you and held the POTIONS.\p"
	.string "Best seat in the house. But I've\n"
	.string "wanted to be on THIS side of you\l"
	.string "ever since.$"

SHA_Champion_Text_Kairi2:
	.string "KAIRI: No mountain. No monster.\n"
	.string "Nobody to save.\p"
	.string "Just the two of us, and the best\n"
	.string "battle MAREA has ever seen.\l"
	.string "Come on!$"

SHA_Champion_Text_KairiDefeat:
	.string "Ha! THERE it is!$"

SHA_Champion_Text_Kairi3:
	.string "KAIRI: HELIX told a whole region\n"
	.string "that a partner is something you\l"
	.string "buy.\p"
	.string "You never paid for one of yours.\n"
	.string "And look at them. Look how they\l"
	.string "look at you.$"

SHA_Champion_Text_Kairi4:
	.string "KAIRI: MAREA! This is your new\n"
	.string "CHAMPION: {PLAYER}!$"

@ ================================================================================ SCENE 16: the old Victory Road. Script of the worker in Lumara (12,12).
SHA_Lumara_Setup::
	setflag FLAG_TEMP_1F
	call_if_ge VAR_SH_FINALE, SHF_ST_OLD_ROAD, SHA_Lumara_EventScript_RoadOpen
	return

SHA_Lumara_EventScript_RoadOpen::
	setobjectxyperm LOCALID_LUMARA_ROAD_GUARD, 13, 13
	setobjectmovementtype LOCALID_LUMARA_ROAD_GUARD, MOVEMENT_TYPE_FACE_DOWN
	return

SHA_Lumara_EventScript_RoadGuard::
	lockall
	applymovement LOCALID_LUMARA_ROAD_GUARD, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_ge VAR_SH_FINALE, SHF_ST_OLD_ROAD, SHA_Lumara_EventScript_RoadGuardAfter
	goto_if_eq VAR_SH_FINALE, SHF_ST_CHAMPION, SHA_Lumara_EventScript_RoadScene
	msgbox SHA_Lumara_Text_RoadClosed, MSGBOX_DEFAULT
	releaseall
	end

SHA_Lumara_EventScript_RoadGuardAfter::
	msgbox SHA_Lumara_Text_RoadGuardAfter, MSGBOX_DEFAULT
	releaseall
	end

SHA_Lumara_EventScript_RoadScene::
	msgbox SHA_Lumara_Text_Worker1, MSGBOX_DEFAULT
	goto_if_set FLAG_SHF_MET, SHA_Lumara_EventScript_RoadAsk
	closemessage
	clearflag FLAG_TEMP_1F
	addobject LOCALID_AFTER_ROAD_PIKE
	applymovement LOCALID_AFTER_ROAD_PIKE, SHA_Lumara_Movement_PikeIn
	waitmovement 0
	msgbox SHA_Lumara_Text_RoadPike1, MSGBOX_DEFAULT
	msgbox SHA_Lumara_Text_RoadPike2, MSGBOX_DEFAULT
	setflag FLAG_SHF_MET
SHA_Lumara_EventScript_RoadAsk::
	msgbox SHA_Lumara_Text_RoadAsk, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, SHA_Lumara_EventScript_RoadYes
	msgbox SHA_Lumara_Text_RoadNo, MSGBOX_DEFAULT
	releaseall
	end

SHA_Lumara_EventScript_RoadYes::
	msgbox SHA_Lumara_Text_Worker2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, SHA_Lumara_Movement_PlayerAside
	waitmovement 0
	applymovement LOCALID_LUMARA_ROAD_GUARD, SHA_Lumara_Movement_WorkerAside
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	setvar VAR_SH_FINALE, SHF_ST_OLD_ROAD
	clearflag FLAG_SHF_MET
	setflag FLAG_OLD_VICTORY_ROAD_OPEN
	copyobjectxytoperm LOCALID_LUMARA_ROAD_GUARD
	releaseall
	end

SHA_Lumara_Movement_PikeIn:
	walk_up
	walk_up
	walk_in_place_faster_up
	step_end

SHA_Lumara_Movement_PlayerAside:
	walk_left
	walk_in_place_faster_right
	step_end

SHA_Lumara_Movement_WorkerAside:
	walk_down
	walk_right
	walk_in_place_faster_down
	step_end

SHA_Lumara_Text_RoadClosed:
	.string "Whoa there! VICTORY ROAD is\n"
	.string "closed. Rocks keep falling.$"

SHA_Lumara_Text_Worker1:
	.string "Whoa there, CHAMP! The new VICTORY\n"
	.string "ROAD is on MAGMAW!\p"
	.string "This old one is a death trap. The\n"
	.string "bridges are gone. The floors are\l"
	.string "gone. My lunch is gone.\p"
	.string "And at night, there are lights.$"

SHA_Lumara_Text_RoadPike1:
	.string "PIKE: That's why I'm here.\p"
	.string "Somebody in LUMARA buys lamp oil\n"
	.string "and lab glass. Always at night.\l"
	.string "Always enough for five people.\p"
	.string "It all goes into this mountain.$"

SHA_Lumara_Text_RoadPike2:
	.string "PIKE: I could send ten officers.\n"
	.string "I'd get ten patients back.\p"
	.string "Or I could ask the CHAMPION.$"

SHA_Lumara_Text_RoadAsk:
	.string "PIKE: No partners this time. Just\n"
	.string "you. Will you do it?$"

SHA_Lumara_Text_RoadNo:
	.string "PIKE: Take your time. They aren't\n"
	.string "going anywhere. That's the\l"
	.string "problem.$"

SHA_Lumara_Text_Worker2:
	.string "All right, all right! In you go.\p"
	.string "If you find a lunch box, it's\n"
	.string "green.$"

SHA_Lumara_Text_RoadGuardAfter:
	.string "Watch the bridges, CHAMP. The old\n"
	.string "ones are only half there.$"

@ ================================================================================ SCENE 17: the four old Elite Four rooms (Old Victory Road 2F)
@ Solo double battles. Loss = whiteout to the last Center; admins you beat stay beaten.
SHA_Old_EventScript_NeedTwo::
	special HasEnoughMonsForDoubleBattle
	goto_if_eq VAR_RESULT, PLAYER_HAS_TWO_USABLE_MONS, SHA_Old_EventScript_HasTwo
	msgbox SHA_Old_Text_NeedTwo, MSGBOX_DEFAULT
	closemessage
	releaseall
	end
SHA_Old_EventScript_HasTwo::
	return

SHA_Old_EventScript_Gene::
	lockall
	applymovement LOCALID_AFTER_GENE, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_GENE, SHA_Old_EventScript_GeneAfter
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHA_Old_Text_Gene1, MSGBOX_DEFAULT
	msgbox SHA_Old_Text_Gene2, MSGBOX_DEFAULT
	call SHA_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_GENE_3, SHA_Old_Text_GeneDefeat
	setflag FLAG_SHF_OLD_GENE
SHA_Old_EventScript_GeneAfter::
	msgbox SHA_Old_Text_Gene3, MSGBOX_DEFAULT
	releaseall
	end

SHA_Old_EventScript_Locus::
	lockall
	applymovement LOCALID_AFTER_LOCUS, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_LOCUS, SHA_Old_EventScript_LocusAfter
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	call_if_set FLAG_SHF_VISITED_GRAVE, SHA_Old_EventScript_LocusSawFlowers
	call_if_unset FLAG_SHF_VISITED_GRAVE, SHA_Old_EventScript_LocusNoFlowers
	msgbox SHA_Old_Text_Locus2, MSGBOX_DEFAULT
	call SHA_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_LOCUS_3, SHA_Old_Text_LocusDefeat
	setflag FLAG_SHF_OLD_LOCUS
SHA_Old_EventScript_LocusAfter::
	msgbox SHA_Old_Text_Locus3, MSGBOX_DEFAULT
	releaseall
	end

SHA_Old_EventScript_LocusSawFlowers::
	msgbox SHA_Old_Text_Locus1a, MSGBOX_DEFAULT
	return

SHA_Old_EventScript_LocusNoFlowers::
	msgbox SHA_Old_Text_Locus1b, MSGBOX_DEFAULT
	return

SHA_Old_EventScript_Vector::
	lockall
	applymovement LOCALID_AFTER_VECTOR, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_VECTOR, SHA_Old_EventScript_VectorAfter
	playse SE_PC_LOGIN
	applymovement LOCALID_AFTER_VECTOR, SHA_Movement_Flicker
	waitmovement 0
	msgbox SHA_Old_Text_Vector1, MSGBOX_DEFAULT
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHA_Old_Text_Vector2, MSGBOX_DEFAULT
	call SHA_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_VECTOR_3, SHA_Old_Text_VectorDefeat
	setflag FLAG_SHF_OLD_VECTOR
SHA_Old_EventScript_VectorAfter::
	msgbox SHA_Old_Text_Vector3, MSGBOX_DEFAULT
	releaseall
	end

SHA_Old_EventScript_Codon::
	lockall
	applymovement LOCALID_AFTER_CODON, Common_Movement_FacePlayer
	waitmovement 0
	goto_if_set FLAG_SHF_OLD_CODON, SHA_Old_EventScript_CodonAfter
	playbgm MUS_ENCOUNTER_SUSPICIOUS, FALSE
	msgbox SHA_Old_Text_Codon1, MSGBOX_DEFAULT
	msgbox SHA_Old_Text_Codon2, MSGBOX_DEFAULT
	call SHA_Old_EventScript_NeedTwo
	closemessage
	trainerbattle_no_intro TRAINER_HELIX_ADMIN_CODON_3, SHA_Old_Text_CodonDefeat
	setflag FLAG_SHF_OLD_CODON
SHA_Old_EventScript_CodonAfter::
	msgbox SHA_Old_Text_Codon3, MSGBOX_DEFAULT
	releaseall
	end

@ Coord event on the tile below the champion's door (Old Victory Road 3F, (29,9)): four lamps, one for each admin.
SHA_Old_EventScript_FourLamps::
	lockall
	goto_if_unset FLAG_SHF_OLD_GENE, SHA_Old_EventScript_DoorLocked
	goto_if_unset FLAG_SHF_OLD_LOCUS, SHA_Old_EventScript_DoorLocked
	goto_if_unset FLAG_SHF_OLD_VECTOR, SHA_Old_EventScript_DoorLocked
	goto_if_unset FLAG_SHF_OLD_CODON, SHA_Old_EventScript_DoorLocked
	setvar VAR_TEMP_1, 1
	releaseall
	end

SHA_Old_EventScript_DoorLocked::
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	msgbox SHA_Old_Text_Lamps, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

SHA_Old_Text_NeedTwo:
	.string "This will be a double battle. You\n"
	.string "need at least two POKéMON that\l"
	.string "can fight.$"

SHA_Old_Text_Gene1:
	.string "GENE: No. No, no, no! How did you\n"
	.string "find us? We pay CASH!$"

SHA_Old_Text_Gene2:
	.string "GENE: I had a whole island, kid.\p"
	.string "Yesterday I sold my coat for lamp\n"
	.string "oil. You owe me a COAT!$"

SHA_Old_Text_GeneDefeat:
	.string "I can't even AFFORD to lose!$"

SHA_Old_Text_Gene3:
	.string "GENE: Take my advice for once.\n"
	.string "It's free.\p"
	.string "Don't go up there. What OCTAVIAN\n"
	.string "is building? Nobody ordered that.$"

SHA_Old_Text_Locus1a:
	.string "LOCUS: There were two bunches of\n"
	.string "flowers at the white stone.\p"
	.string "One was mine. …Thank you, child.$"

SHA_Old_Text_Locus1b:
	.string "LOCUS: You never went to the white\n"
	.string "stone, did you?\p"
	.string "There is still time, child.$"

SHA_Old_Text_Locus2:
	.string "LOCUS: You ask why I am here. I\n"
	.string "follow the strand. I always have.\p"
	.string "And I will not hold back.\n"
	.string "You would notice.$"

SHA_Old_Text_LocusDefeat:
	.string "…And here it ends.$"

SHA_Old_Text_Locus3:
	.string "LOCUS: I will sit here and wait\n"
	.string "for the police.\p"
	.string "It is the first thing I decided\n"
	.string "myself in twenty years.$"

SHA_Old_Text_Vector1:
	.string "VECTOR: Start. Start.\n"
	.string "Backup found: one of one.\p"
	.string "CODON restored me. I did not ask.$"

SHA_Old_Text_Vector2:
	.string "VECTOR: One folder is called MINE.\n"
	.string "There is one file in it.\p"
	.string "It is about a POKéMON that did\n"
	.string "not run.\p"
	.string "I will not run, either. Begin.$"

SHA_Old_Text_VectorDefeat:
	.string "Good… game.\n"
	.string "Is that the phrase?$"

SHA_Old_Text_Vector3:
	.string "VECTOR: Message for Dr. APOLLO.\p"
	.string "The ruins on his island need a\n"
	.string "guard who never sleeps.\p"
	.string "I would like to apply.$"

SHA_Old_Text_Codon1:
	.string "CODON: No tower. No money. No name\n"
	.string "on any door.\p"
	.string "And every morning I still open\n"
	.string "the books.$"

SHA_Old_Text_Codon2:
	.string "CODON: I went through it a hundred\n"
	.string "times. HELIX should have won.\p"
	.string "Every line is right except one.\n"
	.string "And that line is you.$"

SHA_Old_Text_CodonDefeat:
	.string "…Zero.$"

SHA_Old_Text_Codon3:
	.string "CODON: I asked you once which one\n"
	.string "you trust the most.\p"
	.string "Last week I tried to answer that\n"
	.string "myself. The page is still empty.$"

SHA_Old_Text_Lamps:
	.string "Four old lamps hang over the door,\n"
	.string "one for each of the old ELITES.\p"
	.string "It only opens when all four rooms\n"
	.string "have been won.$"

@ ================================================================================ SCENE 18: the old champion's room (new map): Octavian, then Genesect
@ The player walks in from (11,24). HELIX stands around the glass pod on the right: Octavian (18,15), pod (18,13), Genesect comes out to (18,14).
SHA_OldChampion_Setup::
	setflag FLAG_TEMP_1E  @ Genesect
	setflag FLAG_TEMP_1F  @ Pike
	call_if_eq VAR_SH_FINALE, SHF_ST_GENESECT, SHA_OldChampion_EventScript_GenesectIsHere
	return

SHA_OldChampion_EventScript_GenesectIsHere::
	clearflag FLAG_TEMP_1E
	setobjectxyperm LOCALID_AFTER_OCTAVIAN, 18, 16
	setobjectmovementtype LOCALID_AFTER_OCTAVIAN, MOVEMENT_TYPE_FACE_UP
	return

SHA_OldChampion_EventScript_Octavian::
	lockall
	call SHA_Old_EventScript_NeedTwoAtDoor
	applymovement LOCALID_PLAYER, SHA_OldChampion_Movement_PlayerIn
	waitmovement 0
	goto_if_set FLAG_SHF_MET, SHA_OldChampion_EventScript_OctavianShort
	msgbox SHA_OldChampion_Text_Octavian1, MSGBOX_DEFAULT
	closemessage
	delay 40
	applymovement LOCALID_AFTER_OCTAVIAN, Common_Movement_FaceLeft
	waitmovement 0
	msgbox SHA_OldChampion_Text_Octavian2, MSGBOX_DEFAULT
	msgbox SHA_OldChampion_Text_Octavian3, MSGBOX_DEFAULT
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHA_OldChampion_Text_Octavian4, MSGBOX_DEFAULT
	closemessage
	setflag FLAG_SHF_MET
	goto SHA_OldChampion_EventScript_OctavianBattle

SHA_OldChampion_EventScript_OctavianShort::
	applymovement LOCALID_AFTER_OCTAVIAN, Common_Movement_FaceLeft
	waitmovement 0
	playbgm MUS_RG_ENCOUNTER_ROCKET, FALSE
	msgbox SHA_OldChampion_Text_OctavianAgain, MSGBOX_DEFAULT
	closemessage
SHA_OldChampion_EventScript_OctavianBattle::
	trainerbattle_no_intro TRAINER_HELIX_BOSS_OCTAVIAN_POSTGAME, SHA_OldChampion_Text_OctavianDefeat
	setvar VAR_SH_FINALE, SHF_ST_GENESECT
	clearflag FLAG_SHF_MET
	fadeoutbgm 0
	applymovement LOCALID_AFTER_OCTAVIAN, Common_Movement_FaceUp
	waitmovement 0
	msgbox SHA_OldChampion_Text_Octavian5, MSGBOX_DEFAULT
	closemessage
	playmoncry SPECIES_GENESECT, CRY_MODE_WEAK
	waitmoncry
	msgbox SHA_OldChampion_Text_Genesect1, MSGBOX_DEFAULT
	msgbox SHA_OldChampion_Text_Octavian6, MSGBOX_DEFAULT
	closemessage
	call SHA_EventScript_Shake
	playse SE_ICE_BREAK
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_WHITE, 0
	callnative Script_RestoreMapColors
	removeobject LOCALID_AFTER_POD  @ sets FLAG_SHA_POD_OPEN: the broken pod of the map shows
	clearflag FLAG_TEMP_1E
	addobject LOCALID_AFTER_GENESECT
	delay 4
	call SHA_OldChampion_EventScript_ObjectColors
	applymovement LOCALID_AFTER_OCTAVIAN, SHA_OldChampion_Movement_OctavianBack
	waitmovement 0
	fadescreenspeed FADE_FROM_WHITE, 2
	playmoncry SPECIES_GENESECT, CRY_MODE_ENCOUNTER
	call SHA_EventScript_Shake
	waitmoncry
	msgbox SHA_OldChampion_Text_Genesect2, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_AFTER_GENESECT, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0
	msgbox SHA_OldChampion_Text_Breath, MSGBOX_DEFAULT
	closemessage
	call Common_EventScript_OutOfCenterPartyHeal
	goto SHA_OldChampion_EventScript_GenesectBattle

SHA_Old_EventScript_NeedTwoAtDoor::
	special HasEnoughMonsForDoubleBattle
	goto_if_eq VAR_RESULT, PLAYER_HAS_TWO_USABLE_MONS, SHA_Old_EventScript_HasTwo
	msgbox SHA_Old_Text_NeedTwo, MSGBOX_DEFAULT
	closemessage
	warp MAP_OLD_VICTORY_ROAD_3F, 29, 10
	waitstate
	releaseall
	end

@ the overworld Genesect in the colors HELIX painted it
SHA_OldChampion_EventScript_ObjectColors::
	setvar VAR_0x8004, LOCALID_AFTER_GENESECT
	setvar VAR_0x8005, SPECIES_GENESECT
	callnative Script_MakeObjectSynthetic
	return

@ you lost to Genesect and come back: Octavian sits on the floor
SHA_OldChampion_EventScript_GenesectAgain::
	lockall
	applymovement LOCALID_PLAYER, SHA_OldChampion_Movement_PlayerIn1
	waitmovement 0
	call SHA_OldChampion_EventScript_ObjectColors  @ now it exists, but is not on the screen yet
	applymovement LOCALID_PLAYER, SHA_OldChampion_Movement_PlayerIn2
	waitmovement 0
	msgbox SHA_OldChampion_Text_GenesectAgain, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_AFTER_GENESECT, Common_Movement_WalkInPlaceFasterLeft
	waitmovement 0

@ Same way as the Apex Deoxys battle: no balls, no running, make it faint, then it joins you.
SHA_OldChampion_EventScript_GenesectBattle::
	setvar VAR_0x8001, 80
	callnative Script_HighestPartyLevel  @ VAR_0x8001 = your highest level, at least 80
	setflag FLAG_NO_CATCHING
	setflag FLAG_NO_RUNNING
	playmoncry SPECIES_GENESECT, CRY_MODE_ENCOUNTER
	waitmoncry
	seteventmon SPECIES_GENESECT, 1
	createmon 1, 0, SPECIES_GENESECT, VAR_0x8001, item=ITEM_LIFE_ORB, nature=NATURE_TIMID, abilityNum=0, hpEv=0, atkEv=0, defEv=0, speedEv=252, spAtkEv=252, spDefEv=4, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_TECHNO_BLAST, move2=MOVE_BUG_BUZZ, move3=MOVE_FLASH_CANNON, move4=MOVE_SHIFT_GEAR, shinyMode=TRUE
	callnative Script_MakeEnemyMonSynthetic
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	special BattleSetup_StartLegendaryBattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	clearflag FLAG_NO_CATCHING
	clearflag FLAG_NO_RUNNING
	call SHA_OldChampion_EventScript_ObjectColors
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_WON, SHA_OldChampion_EventScript_GenesectBattle  @ it teleported or the battle ended strangely: again
	setvar VAR_SH_FINALE, SHF_ST_END
	fadeoutbgm 4
	msgbox SHA_OldChampion_Text_Genesect3, MSGBOX_DEFAULT
	msgbox SHA_OldChampion_Text_Genesect4, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_AFTER_GENESECT, SHA_OldChampion_Movement_GenesectJoins
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 30
	setvar VAR_0x8001, 80
	callnative Script_HighestPartyLevel
	givemon SPECIES_GENESECT, VAR_0x8001, item=ITEM_LIFE_ORB, nature=NATURE_TIMID, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_TECHNO_BLAST, move2=MOVE_BUG_BUZZ, move3=MOVE_FLASH_CANNON, move4=MOVE_SHIFT_GEAR, shinyMode=TRUE
	copyvar VAR_0x8002, VAR_RESULT
	callnative Script_MakeGivenMonSynthetic  @ party or PC, by VAR_0x8002
	playfanfare MUS_RG_CAUGHT
	message SHA_OldChampion_Text_Caught
	waitmessage
	waitfanfare
	waitbuttonpress
	closemessage
	removeobject LOCALID_AFTER_GENESECT
	call_if_eq VAR_0x8002, MON_GIVEN_TO_PC, SHA_OldChampion_EventScript_GenesectToPC
	call_if_eq VAR_0x8002, MON_CANT_GIVE, SHA_OldChampion_EventScript_GenesectWaits
	closemessage

@ ---- SCENE 19: the last pair of handcuffs
	clearflag FLAG_TEMP_1F
	addobject LOCALID_AFTER_PIKE
	playse SE_EXIT
	applymovement LOCALID_AFTER_PIKE, SHA_OldChampion_Movement_PikeIn
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	applymovement LOCALID_AFTER_OCTAVIAN, Common_Movement_FaceLeft
	waitmovement 0
	msgbox SHA_OldChampion_Text_Pike1, MSGBOX_DEFAULT
	msgbox SHA_OldChampion_Text_Octavian7, MSGBOX_DEFAULT
	msgbox SHA_OldChampion_Text_Pike2, MSGBOX_DEFAULT
	closemessage
	callnative Script_KeepMapColors
	fadescreenspeed FADE_TO_BLACK, 4
	callnative Script_RestoreMapColors
	removeobject LOCALID_AFTER_OCTAVIAN  @ sets FLAG_SHA_ARRESTED: the four admins are gone, too
	removeobject LOCALID_AFTER_PIKE
	setflag FLAG_SHA_ARRESTED
	delay 40
	fadescreenspeed FADE_FROM_BLACK, 4
	playse SE_PIN
	waitse
	msgbox SHA_OldChampion_Text_Tyler, MSGBOX_DEFAULT
	closemessage
	setmainquest MAIN_QUEST_DONE
	fadedefaultbgm
	releaseall
	end

SHA_OldChampion_Movement_PlayerIn1:
	walk_up
	walk_up
	walk_up
	walk_up
	step_end

SHA_OldChampion_Movement_PlayerIn:
	walk_up
	walk_up
	walk_up
	walk_up
SHA_OldChampion_Movement_PlayerIn2:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

SHA_OldChampion_Movement_OctavianBack:
	walk_down
	face_up
	step_end

SHA_OldChampion_Movement_GenesectJoins:
	walk_slow_left
	walk_slow_left
	walk_in_place_down
	step_end

SHA_OldChampion_Movement_PikeIn:
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_up
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_fast_right
	walk_in_place_faster_up
	step_end

SHA_OldChampion_Text_Breath:
	.string "It is fast, but it needs a moment\n"
	.string "to load its cannon.\p"
	.string "Quick, your team first!$"

SHA_OldChampion_EventScript_GenesectWaits::
	setflag FLAG_SHF_GENESECT_WAITS
	msgbox SHA_OldChampion_Text_NoRoom, MSGBOX_DEFAULT
	return

SHA_OldChampion_EventScript_GenesectToPC::
	msgbox SHA_OldChampion_Text_ToPC, MSGBOX_DEFAULT
	return

SHA_OldChampion_Text_Octavian1:
	.string "OCTAVIAN: Do you hear it?\p"
	.string "…No. Me neither. A whole year,\n"
	.string "and not one word.$"

SHA_OldChampion_Text_Octavian2:
	.string "OCTAVIAN: They all said: poor\n"
	.string "OCTAVIAN. It was the star.\p"
	.string "So I waited to feel sorry.\n"
	.string "I really did wait.$"

SHA_OldChampion_Text_Octavian3:
	.string "OCTAVIAN: But the star only ever\n"
	.string "said MORE.\p"
	.string "The prices were mine. The tower\n"
	.string "was mine. The cells were mine.$"

SHA_OldChampion_Text_Octavian4:
	.string "OCTAVIAN: And this one is all\n"
	.string "mine. G-649, my GENESECT.\p"
	.string "Old bones, new steel, and the last\n"
	.string "drop in the world.\p"
	.string "No voice told me to. I wanted to.\n"
	.string "That's how I know who I am!$"

SHA_OldChampion_Text_OctavianAgain:
	.string "OCTAVIAN: Again? You always were\n"
	.string "my most stubborn worker.$"

SHA_OldChampion_Text_OctavianDefeat:
	.string "No voice. No star.\n"
	.string "Just me, then.$"

SHA_OldChampion_Text_Octavian5:
	.string "OCTAVIAN: G-649! Wake up!\n"
	.string "Protect me!$"

SHA_OldChampion_Text_Genesect1:
	.string "Behind the glass, two red eyes\n"
	.string "open.\p"
	.string "GENESECT looks at the cannon on\n"
	.string "its back. It looks at OCTAVIAN.\p"
	.string "It doesn't move.$"

SHA_OldChampion_Text_Octavian6:
	.string "OCTAVIAN: That was an ORDER!$"

SHA_OldChampion_Text_Genesect2:
	.string "The glass flies apart!\p"
	.string "GENESECT aims at everybody. It\n"
	.string "doesn't want an order.\l"
	.string "It wants OUT!$"

SHA_OldChampion_Text_GenesectAgain:
	.string "OCTAVIAN sits on the floor.\p"
	.string "OCTAVIAN: It won't listen to me.\n"
	.string "It won't listen to anybody.$"

SHA_OldChampion_Text_Genesect3:
	.string "The cannon goes dark. GENESECT\n"
	.string "waits for the next order.$"

SHA_OldChampion_Text_Genesect4:
	.string "You don't give it one. You step\n"
	.string "aside. The door is open.\p"
	.string "GENESECT looks at the door for a\n"
	.string "long time. Then it walks over and\l"
	.string "stands next to you.$"

SHA_OldChampion_Text_Caught:
	.string "GENESECT chose to go with\n"
	.string "{PLAYER}!$"

SHA_OldChampion_Text_NoRoom:
	.string "You have no room for it anywhere.\p"
	.string "PROF. ALMOND will look after it in\n"
	.string "the lab until you do.$"

SHA_OldChampion_Text_ToPC:
	.string "Your party is full, so it was sent\n"
	.string "to your PC.$"

SHA_OldChampion_Text_Pike1:
	.string "PIKE: OCTAVIAN VIREO. I've carried\n"
	.string "these handcuffs for a year.\p"
	.string "One, two, three, four… and five.\n"
	.string "What do you know. They fit.$"

SHA_OldChampion_Text_Octavian7:
	.string "OCTAVIAN: Tell me one thing,\n"
	.string "number six.\p"
	.string "Was I ever the boss?$"

SHA_OldChampion_Text_Pike2:
	.string "PIKE: Funny. That's the first\n"
	.string "thing the judge will ask.\p"
	.string "And the name is {PLAYER}.\n"
	.string "Remember it.$"

SHA_OldChampion_Text_Tyler:
	.string "TYLER: Loser? PIKE told me. All\n"
	.string "five of them? ALONE?\p"
	.string "…Not bad. Come to my gym. I want\n"
	.string "a rematch.\p"
	.string "And bring one of those\n"
	.string "sandwiches.$"

@ ================================================================================ Almond's lab: hands over G-649 if it found no room
@ Called at the start of Almond's script.
SHA_Lab_EventScript_Waiting::
	msgbox SHA_Lab_Text_Waiting, MSGBOX_DEFAULT
	setvar VAR_0x8001, 80
	callnative Script_HighestPartyLevel
	givemon SPECIES_GENESECT, VAR_0x8001, item=ITEM_LIFE_ORB, nature=NATURE_TIMID, hpIv=31, atkIv=31, defIv=31, speedIv=31, spAtkIv=31, spDefIv=31, move1=MOVE_TECHNO_BLAST, move2=MOVE_BUG_BUZZ, move3=MOVE_FLASH_CANNON, move4=MOVE_SHIFT_GEAR, shinyMode=TRUE
	copyvar VAR_0x8002, VAR_RESULT
	goto_if_eq VAR_0x8002, MON_CANT_GIVE, SHA_Lab_EventScript_StillFull
	callnative Script_MakeGivenMonSynthetic
	clearflag FLAG_SHF_GENESECT_WAITS
	playfanfare MUS_RG_CAUGHT
	message SHA_OldChampion_Text_Caught
	waitmessage
	waitfanfare
	waitbuttonpress
	call_if_eq VAR_0x8002, MON_GIVEN_TO_PC, SHA_OldChampion_EventScript_GenesectToPC
	return

SHA_Lab_EventScript_StillFull::
	msgbox SHA_Lab_Text_StillFull, MSGBOX_DEFAULT
	return

SHA_Lab_Text_Waiting:
	.string "ALMOND: Somebody has been waiting\n"
	.string "for you. Here!$"

SHA_Lab_Text_StillFull:
	.string "ALMOND: You still have no room!\n"
	.string "Free a place in your PC first.$"

@ ================================================================================ in front of the League, right before the credits (no words, timed to the music)
@ hall_of_fame_frlg.c sets VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR to 1 and warps to (18,10) on the plaza.
SHA_Plaza_Setup::
	setflag FLAG_TEMP_1E
	setflag FLAG_TEMP_1F
	call_if_eq VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR, 1, SHA_Plaza_EventScript_Music
	return

SHA_Plaza_EventScript_Music::
	playbgm MUS_CREDITS, 0
	return

SHA_Plaza_EventScript_Credits::
	lockall
	delay 60
	applymovement LOCALID_PLAYER, SHA_Plaza_Movement_PlayerOut
	waitmovement 0
	special SpawnCameraObject
	delay 40
	playse SE_EXIT
	clearflag FLAG_TEMP_1E
	addobject LOCALID_AFTER_PLAZA_TYLER
	applymovement LOCALID_AFTER_PLAZA_TYLER, SHA_Plaza_Movement_TylerOut
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	delay 60
	applymovement LOCALID_AFTER_PLAZA_TYLER, SHA_Plaza_Movement_TylerNods
	waitmovement 0
	delay 40
	applymovement LOCALID_AFTER_PLAZA_TYLER, SHA_Plaza_Movement_TylerRuns
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterDown
	waitmovement 0
	delay 60
	playse SE_EXIT
	clearflag FLAG_TEMP_1F
	addobject LOCALID_AFTER_PLAZA_KAIRI
	applymovement LOCALID_AFTER_PLAZA_KAIRI, SHA_Plaza_Movement_KairiOut
	waitmovement 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	delay 150
	applymovement LOCALID_AFTER_PLAZA_KAIRI, Common_Movement_WalkInPlaceFasterDown
	applymovement LOCALID_PLAYER, SHA_Plaza_Movement_PlayerWalks
	waitmovement 0
	delay 90
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 110
	applymovement LOCALID_PLAYER, SHA_Plaza_Movement_PlayerRuns
	waitmovement 0
	special RemoveCameraObject
	setvar VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR, 0
	removeobject LOCALID_AFTER_PLAZA_TYLER
	removeobject LOCALID_AFTER_PLAZA_KAIRI
	special CB2_StartCreditsSequence
	waitstate
	releaseall
	end

SHA_Plaza_Movement_PlayerOut:
	walk_down
	walk_left
	walk_in_place_faster_down
	step_end

SHA_Plaza_Movement_TylerOut:
	walk_fast_down
	walk_fast_down
	walk_in_place_faster_left
	step_end

SHA_Plaza_Movement_TylerNods:
	walk_in_place_fast_left
	delay_16
	walk_in_place_fast_left
	step_end

SHA_Plaza_Movement_TylerRuns:
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	walk_fast_down
	set_invisible
	step_end

SHA_Plaza_Movement_KairiOut:
	walk_down
	walk_down
	delay_16
	walk_in_place_faster_left
	step_end

SHA_Plaza_Movement_PlayerWalks:
	walk_down
	walk_right
	walk_down
	walk_down
	step_end

SHA_Plaza_Movement_PlayerRuns:
	walk_in_place_faster_down
	player_run_down
	player_run_down
	player_run_down
	player_run_down
	player_run_down
	step_end
