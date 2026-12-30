MareaLeague_Plaza_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MareaLeague_Plaza_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, MareaLeague_Plaza_OnFrame
	.byte 0

MareaLeague_Plaza_OnFrame:
	map_script_2 VAR_MAP_SCENE_INDIGO_PLATEAU_EXTERIOR, 1, SHA_Plaza_EventScript_Credits
	.2byte 0

MareaLeague_Plaza_OnTransition:
	call SHA_Plaza_Setup
	end

MareaLeague_Plaza_EventScript_Hiker::
	msgbox MareaLeague_Plaza_Text_Hiker, MSGBOX_NPC
	end

MareaLeague_Plaza_Text_Hiker:
	.string "Phew! What a climb. You can see all\n"
	.string "five islands from up here.\p"
	.string "That dark spot by LUMARA? The old\n"
	.string "VICTORY ROAD. It fell in on itself\l"
	.string "years ago.$"

MareaLeague_Plaza_EventScript_Boy::
	msgbox MareaLeague_Plaza_Text_Boy, MSGBOX_NPC
	end

MareaLeague_Plaza_Text_Boy:
	.string "I threw a coin in the pool and\n"
	.string "wished to be champion.\p"
	.string "Then I threw in one for you.$"

MareaLeague_Plaza_EventScript_Challenger::
	msgbox MareaLeague_Plaza_Text_Challenger, MSGBOX_NPC
	end

MareaLeague_Plaza_Text_Challenger:
	.string "Four battles in a row, then KAIRI,\n"
	.string "and no going back in between!\p"
	.string "Buy more potions than you think\n"
	.string "you need. Trust me.$"

MareaLeague_Plaza_EventScript_Mother::
	msgbox MareaLeague_Plaza_Text_Mother, MSGBOX_NPC
	end

MareaLeague_Plaza_Text_Mother:
	.string "My son dug in these tunnels for\n"
	.string "HELIX. Not because he wanted to.\p"
	.string "Now people come here to be happy.\n"
	.string "You did that, dear.$"

MareaLeague_Plaza_EventScript_Sign::
	msgbox MareaLeague_Plaza_Text_Sign, MSGBOX_SIGN
	end

MareaLeague_Plaza_Text_Sign:
	.string "MAREA LEAGUE\n"
	.string "“Four doors and one crown.”$"

MareaLeague_Plaza_EventScript_Bird::
	msgbox MareaLeague_Plaza_Text_Bird, MSGBOX_SIGN
	end

MareaLeague_Plaza_Text_Bird:
	.string "A stone sea bird. The plate says:\p"
	.string "“It sang, and the sea lay down.”$"

MareaLeague_Plaza_EventScript_NookEmpty::
	releaseall
	end

MareaLeague_Plaza_EventScript_NookFull::
	msgbox MareaLeague_Plaza_Text_NookFull
	releaseall
	end

MareaLeague_Plaza_Text_Nook:
	.string "Something glints in the dust!$"

MareaLeague_Plaza_Text_NookFull:
	.string "Your BAG is full. You put it back.$"

MareaLeague_Plaza_EventScript_Nook1::
	lockall
	goto_if_set FLAG_HIDE_POKEMON_MANSION_1F_PROTEIN, MareaLeague_Plaza_EventScript_NookEmpty
	msgbox MareaLeague_Plaza_Text_Nook
	giveitem ITEM_MAX_REVIVE
	goto_if_eq VAR_RESULT, FALSE, MareaLeague_Plaza_EventScript_NookFull
	setflag FLAG_HIDE_POKEMON_MANSION_1F_PROTEIN
	releaseall
	end

MareaLeague_Plaza_EventScript_Nook2::
	lockall
	goto_if_set FLAG_HIDE_SILPH_CO_11F_ZINC, MareaLeague_Plaza_EventScript_NookEmpty
	msgbox MareaLeague_Plaza_Text_Nook
	giveitem ITEM_BIG_NUGGET
	goto_if_eq VAR_RESULT, FALSE, MareaLeague_Plaza_EventScript_NookFull
	setflag FLAG_HIDE_SILPH_CO_11F_ZINC
	releaseall
	end
