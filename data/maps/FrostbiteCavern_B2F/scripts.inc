FrostbiteCavern_B2F_MapScripts::
	.byte 0

FrostbiteCavern_B2F_EventScript_ItemDawnStone::
	finditem ITEM_DAWN_STONE
	end

FrostbiteCavern_B2F_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

FrostbiteCavern_B2F_EventScript_ItemMaxEther::
	finditem ITEM_MAX_ETHER
	end

FrostbiteCavern_B2F_EventScript_Diary::
	msgbox FrostbiteCavern_B2F_Text_Diary, MSGBOX_SIGN
	end

FrostbiteCavern_B2F_Text_Diary:
	.string "LOCUS: The sleeper under the ice\n"
	.string "did not wake for us.\p"
	.string "It only opened one eye and\n"
	.string "looked straight at the sky.$"

FrostbiteCavern_B2F_EventScript_Freezer::
	msgbox FrostbiteCavern_B2F_Text_Freezer, MSGBOX_SIGN
	end

FrostbiteCavern_B2F_Text_Freezer:
	.string "A giant freezer. Hundreds of\n"
	.string "tiny tubes shine behind the glass.$"
