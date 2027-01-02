PyroCave_B1F_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SHF_PyroCave_B1F_OnTransition	@ raid
	.byte 0

PyroCave_B1F_EventScript_Heart::
	msgbox PyroCave_B1F_Text_Heart, MSGBOX_SIGN
	end

PyroCave_B1F_Text_Heart:
	.string "“Here beats the heart of MAGMAW.\p"
	.string "Do not feed it. Do not wake it.\p"
	.string "It is not alone down here.”$"

PyroCave_B1F_EventScript_Austina::
	trainerbattle_single TRAINER_COOLTRAINER_AUSTINA, PyroCave_B1F_Text_AustinaIntro, PyroCave_B1F_Text_AustinaDefeat
	msgbox PyroCave_B1F_Text_AustinaPost, MSGBOX_AUTOCLOSE
	end

PyroCave_B1F_Text_AustinaIntro:
	.string "One slip here and you are toast!\n"
	.string "Shall we?$"

PyroCave_B1F_Text_AustinaDefeat:
	.string "I slipped up!$"

PyroCave_B1F_Text_AustinaPost:
	.string "The statues were here long\n"
	.string "before HELIX. Before anybody.$"

PyroCave_B1F_EventScript_Colby::
	trainerbattle_single TRAINER_COOLTRAINER_COLBY, PyroCave_B1F_Text_ColbyIntro, PyroCave_B1F_Text_ColbyDefeat
	msgbox PyroCave_B1F_Text_ColbyPost, MSGBOX_AUTOCLOSE
	end

PyroCave_B1F_Text_ColbyIntro:
	.string "You crossed the lava sea?\n"
	.string "Then you are worth my time!$"

PyroCave_B1F_Text_ColbyDefeat:
	.string "Worth every second.$"

PyroCave_B1F_Text_ColbyPost:
	.string "I found red stones up here that\n"
	.string "feel warm, like a hand.$"

PyroCave_B1F_EventScript_ItemLifeOrb::
	finditem ITEM_LIFE_ORB
	end

PyroCave_B1F_EventScript_ItemFlamePlate::
	finditem ITEM_FLAME_PLATE
	end

PyroCave_B1F_EventScript_ItemMaxElixir::
	finditem ITEM_MAX_ELIXIR
	end

PyroCave_B1F_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

@ ---- raid (dev_scripts/gen4/story_raid.py), keep this block at the end of the file
SHF_PyroCave_B1F_OnTransition:
	call SHF_PyroCave_Setup
	end
