RidgeHollow_B1F_MapScripts::
	.byte 0

@ --- caves_a additions ---
RidgeHollow_B1F_EventScript_Laura::
	trainerbattle_single TRAINER_PSYCHIC_LAURA, RidgeHollow_B1F_Text_LauraIntro, RidgeHollow_B1F_Text_LauraDefeat
	msgbox RidgeHollow_B1F_Text_LauraPost, MSGBOX_AUTOCLOSE
	end

RidgeHollow_B1F_Text_LauraIntro:
	.string "Shh. The stones remember a song.\n"
	.string "Let me play it for you!$"

RidgeHollow_B1F_Text_LauraDefeat:
	.string "You broke my rhythm.$"

RidgeHollow_B1F_Text_LauraPost:
	.string "It's a lullaby. Someone sang it\n"
	.string "to the sea, a long time ago.$"

RidgeHollow_B1F_EventScript_Slab::
	msgbox RidgeHollow_B1F_Text_Slab, MSGBOX_SIGN
	end

RidgeHollow_B1F_Text_Slab:
	.string "Two wings are cut into the stone.\p"
	.string "“When it flew over the ridge, the\n"
	.string "mountain rang like a bell.\p"
	.string "It has not stopped since.”$"

RidgeHollow_B1F_EventScript_ItemStone::
	finditem ITEM_SHINY_STONE
	end

RidgeHollow_B1F_EventScript_ItemRare::
	finditem ITEM_RARE_CANDY
	end
