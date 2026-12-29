MareaLeague_Lobby_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MareaLeague_Lobby_OnTransition
	.byte 0

MareaLeague_Lobby_OnTransition:
	setrespawn HEAL_LOCATION_INDIGO_PLATEAU
	call EventScript_ResetEliteFour
	cleartrainerflag TRAINER_ELITE_FOUR_HANK
	cleartrainerflag TRAINER_ELITE_FOUR_KAITO
	cleartrainerflag TRAINER_ELITE_FOUR_MIRA
	cleartrainerflag TRAINER_ELITE_FOUR_LUCIEN
	cleartrainerflag TRAINER_CHAMPION_KAIRI
	end

MareaLeague_Lobby_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

MareaLeague_Lobby_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart MareaLeague_Lobby_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
MareaLeague_Lobby_Items::
	.2byte ITEM_ULTRA_BALL
	.2byte ITEM_FULL_RESTORE
	.2byte ITEM_MAX_POTION
	.2byte ITEM_HYPER_POTION
	.2byte ITEM_REVIVE
	.2byte ITEM_FULL_HEAL
	.2byte ITEM_MAX_REPEL
	.2byte ITEM_X_ATTACK
	.2byte ITEM_X_SPEED
	.2byte ITEM_NONE
	release
	end

MareaLeague_Lobby_EventScript_Guard::
	msgbox MareaLeague_Lobby_Text_Guard, MSGBOX_NPC
	end

MareaLeague_Lobby_Text_Guard:
	.string "Beyond this door wait the ELITE\n"
	.string "FOUR: HANK, KAITO, MIRA, LUCIEN.\p"
	.string "Each door shuts behind you. Rest\n"
	.string "and save first. Good luck!$"

MareaLeague_Lobby_EventScript_Guide::
	msgbox MareaLeague_Lobby_Text_Guide, MSGBOX_NPC
	end

MareaLeague_Lobby_Text_Guide:
	.string "Yo, champ in the making!\p"
	.string "HANK: sand and steel. KAITO: birds.\n"
	.string "MIRA: poison. LUCIEN: ghosts.\p"
	.string "And KAIRI? She has one of each. No\n"
	.string "single trick beats her!$"

MareaLeague_Lobby_EventScript_Fan::
	msgbox MareaLeague_Lobby_Text_Fan, MSGBOX_NPC
	end

MareaLeague_Lobby_Text_Fan:
	.string "I saw OSCAR KEEF lose his crown to\n"
	.string "a girl of fifteen. KAIRI cried more\l"
	.string "than he did.\p"
	.string "He lives on CLOUD RIDGE now. They\n"
	.string "say he still trains every day.$"
