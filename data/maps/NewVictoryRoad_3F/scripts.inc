NewVictoryRoad_3F_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, NewVictoryRoad_3F_OnLoad
	.byte 0

NewVictoryRoad_3F_OnLoad:
	call_if_eq VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1, 100, NewVictoryRoad_3F_EventScript_OpenGate1
	call_if_eq VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2, 100, NewVictoryRoad_3F_EventScript_OpenGate2
	end

NewVictoryRoad_3F_EventScript_OpenGate1::
	setmetatile 26, 35, 0x281, 0
	setmetatile 26, 36, 0x281, 0
	setmetatile 27, 35, 0x281, 0
	setmetatile 27, 36, 0x281, 0
	setmetatile 28, 35, 0x281, 0
	setmetatile 28, 36, 0x281, 0
	setmetatile 29, 35, 0x281, 0
	setmetatile 29, 36, 0x281, 0
	return

NewVictoryRoad_3F_EventScript_Plate1::
	lockall
	goto_if_eq VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1, 100, NewVictoryRoad_3F_EventScript_PlateDone
	call NewVictoryRoad_3F_EventScript_OpenGate1
	playse SE_ICE_BREAK
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1, 100
	releaseall
	end

NewVictoryRoad_3F_EventScript_OpenGate2::
	setmetatile 31, 16, 0x281, 0
	setmetatile 31, 17, 0x281, 0
	setmetatile 32, 16, 0x281, 0
	setmetatile 32, 17, 0x281, 0
	setmetatile 33, 16, 0x281, 0
	setmetatile 33, 17, 0x281, 0
	return

NewVictoryRoad_3F_EventScript_Plate2::
	lockall
	goto_if_eq VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2, 100, NewVictoryRoad_3F_EventScript_PlateDone
	call NewVictoryRoad_3F_EventScript_OpenGate2
	playse SE_ICE_BREAK
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2, 100
	releaseall
	end

NewVictoryRoad_3F_EventScript_PlateDone::
	releaseall
	end

NewVictoryRoad_3F_EventScript_Hint::
	msgbox NewVictoryRoad_3F_Text_Hint, MSGBOX_SIGN
	end

NewVictoryRoad_3F_Text_Hint:
	.string "One stone opens the way in.\n"
	.string "One stone opens the way up.$"

NewVictoryRoad_3F_EventScript_Owen::
	trainerbattle_single TRAINER_COOLTRAINER_OWEN, NewVictoryRoad_3F_Text_OwenIntro, NewVictoryRoad_3F_Text_OwenDefeat
	msgbox NewVictoryRoad_3F_Text_OwenPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_3F_Text_OwenIntro:
	.string "The sun never shines in here. So\n"
	.string "I brought my own!$"

NewVictoryRoad_3F_Text_OwenDefeat:
	.string "Lights out.$"

NewVictoryRoad_3F_Text_OwenPost:
	.string "There is a balcony up the stairs.\n"
	.string "Best view of the lava sea.$"

NewVictoryRoad_3F_EventScript_Brooke::
	trainerbattle_single TRAINER_COOLTRAINER_BROOKE, NewVictoryRoad_3F_Text_BrookeIntro, NewVictoryRoad_3F_Text_BrookeDefeat
	msgbox NewVictoryRoad_3F_Text_BrookePost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_3F_Text_BrookeIntro:
	.string "Mind the edge! Lava on the left,\n"
	.string "lava on the right!$"

NewVictoryRoad_3F_Text_BrookeDefeat:
	.string "I am the one who fell.$"

NewVictoryRoad_3F_Text_BrookePost:
	.string "I lost to HANK three times. His\n"
	.string "sandstorm gets in everything.$"

NewVictoryRoad_3F_EventScript_Jaclyn::
	trainerbattle_single TRAINER_PSYCHIC_JACLYN, NewVictoryRoad_3F_Text_JaclynIntro, NewVictoryRoad_3F_Text_JaclynDefeat
	msgbox NewVictoryRoad_3F_Text_JaclynPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_3F_Text_JaclynIntro:
	.string "I dreamed of this battle. You had\n"
	.string "the same shoes on.$"

NewVictoryRoad_3F_Text_JaclynDefeat:
	.string "In my dream, I won.$"

NewVictoryRoad_3F_Text_JaclynPost:
	.string "LUCIEN of the ELITE FOUR taught me\n"
	.string "to read dreams. He is kind, for\l"
	.string "somebody so pale.$"

NewVictoryRoad_3F_EventScript_Ray::
	trainerbattle_double TRAINER_COOL_COUPLE_RAY_TYRA, NewVictoryRoad_3F_Text_RayIntro, NewVictoryRoad_3F_Text_RayDefeat, NewVictoryRoad_3F_Text_RayFew
	msgbox NewVictoryRoad_3F_Text_RayPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_3F_EventScript_Tyra::
	trainerbattle_double TRAINER_COOL_COUPLE_RAY_TYRA, NewVictoryRoad_3F_Text_TyraIntro, NewVictoryRoad_3F_Text_TyraDefeat, NewVictoryRoad_3F_Text_TyraFew
	msgbox NewVictoryRoad_3F_Text_TyraPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_3F_Text_RayIntro:
	.string "RAY: Two of us, one last hall!$"

NewVictoryRoad_3F_Text_RayDefeat:
	.string "RAY: We needed a third…$"

NewVictoryRoad_3F_Text_RayFew:
	.string "RAY: We fight as a pair. Bring at\n"
	.string "least two POKéMON.$"

NewVictoryRoad_3F_Text_RayPost:
	.string "RAY: Go on. KAIRI is waiting. She\n"
	.string "never skips a challenger.$"

NewVictoryRoad_3F_Text_TyraIntro:
	.string "TYRA: Nobody gets by us both!$"

NewVictoryRoad_3F_Text_TyraDefeat:
	.string "TYRA: You split us up!$"

NewVictoryRoad_3F_Text_TyraFew:
	.string "TYRA: You need two POKéMON to\n"
	.string "face us!$"

NewVictoryRoad_3F_Text_TyraPost:
	.string "TYRA: We met on this road. Good\n"
	.string "memories. Mostly lava.$"

NewVictoryRoad_3F_EventScript_Yuji::
	trainerbattle_single TRAINER_COOLTRAINER_YUJI, NewVictoryRoad_3F_Text_YujiIntro, NewVictoryRoad_3F_Text_YujiDefeat
	msgbox NewVictoryRoad_3F_Text_YujiPost, MSGBOX_AUTOCLOSE
	end

NewVictoryRoad_3F_Text_YujiIntro:
	.string "I beat this whole road. I just\n"
	.string "like the view too much to leave.$"

NewVictoryRoad_3F_Text_YujiDefeat:
	.string "Now you have the best view.$"

NewVictoryRoad_3F_Text_YujiPost:
	.string "Three times I stood at the door of\n"
	.string "the LEAGUE. Three times I turned\l"
	.string "around. Do not be like me.$"

NewVictoryRoad_3F_EventScript_ItemChoiceBand::
	finditem ITEM_CHOICE_BAND
	end

NewVictoryRoad_3F_EventScript_ItemMaxPotion::
	finditem ITEM_MAX_POTION
	end

NewVictoryRoad_3F_EventScript_ItemFullRestore::
	finditem ITEM_FULL_RESTORE
	end

NewVictoryRoad_3F_EventScript_NookEmpty::
	releaseall
	end

NewVictoryRoad_3F_EventScript_NookFull::
	msgbox NewVictoryRoad_3F_Text_NookFull
	releaseall
	end

NewVictoryRoad_3F_Text_Nook:
	.string "Something glints in the dust!$"

NewVictoryRoad_3F_Text_NookFull:
	.string "Your BAG is full. You put it back.$"

NewVictoryRoad_3F_EventScript_Nook1::
	lockall
	goto_if_set FLAG_HIDE_VIRIDIAN_CITY_POTION, NewVictoryRoad_3F_EventScript_NookEmpty
	msgbox NewVictoryRoad_3F_Text_Nook
	giveitem ITEM_STAR_PIECE
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_3F_EventScript_NookFull
	setflag FLAG_HIDE_VIRIDIAN_CITY_POTION
	releaseall
	end

NewVictoryRoad_3F_EventScript_Nook2::
	lockall
	goto_if_set FLAG_HIDE_POKEMON_MANSION_2F_HP_UP, NewVictoryRoad_3F_EventScript_NookEmpty
	msgbox NewVictoryRoad_3F_Text_Nook
	giveitem ITEM_MAX_REVIVE
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_3F_EventScript_NookFull
	setflag FLAG_HIDE_POKEMON_MANSION_2F_HP_UP
	releaseall
	end

NewVictoryRoad_3F_EventScript_Nook3::
	lockall
	goto_if_set FLAG_HIDE_POKEMON_MANSION_2F_ZINC, NewVictoryRoad_3F_EventScript_NookEmpty
	msgbox NewVictoryRoad_3F_Text_Nook
	giveitem ITEM_BIG_NUGGET
	goto_if_eq VAR_RESULT, FALSE, NewVictoryRoad_3F_EventScript_NookFull
	setflag FLAG_HIDE_POKEMON_MANSION_2F_ZINC
	releaseall
	end
