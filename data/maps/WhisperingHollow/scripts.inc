WhisperingHollow_MapScripts::
	.byte 0

WhisperingHollow_EventScript_Foster::
	trainerbattle_single TRAINER_RUIN_MANIAC_FOSTER, WhisperingHollow_Text_FosterIntro, WhisperingHollow_Text_FosterDefeat
	msgbox WhisperingHollow_Text_FosterPost, MSGBOX_AUTOCLOSE
	end

WhisperingHollow_Text_FosterIntro:
	.string "Shhh! The rock is whispering!\n"
	.string "…It says: “Battle that kid!”$"

WhisperingHollow_Text_FosterDefeat:
	.string "It didn't say I would lose…$"

WhisperingHollow_Text_FosterPost:
	.string "The whisper is wind from a crack\n"
	.string "in the north wall.\p"
	.string "There is a room up there. The way\n"
	.string "in is stuffed with a big boulder.$"

WhisperingHollow_EventScript_Listener::
	msgbox WhisperingHollow_Text_Listener, MSGBOX_NPC
	end

WhisperingHollow_Text_Listener:
	.string "“…keep the shield sleeping…”\p"
	.string "That's all it ever whispers to me.\n"
	.string "What does it whisper to you?$"

WhisperingHollow_EventScript_ItemLifeOrb::
	finditem ITEM_LIFE_ORB
	end

@ --- caves_a additions ---
WhisperingHollow_EventScript_Lawson::
	trainerbattle_single TRAINER_RUIN_MANIAC_LAWSON, WhisperingHollow_Text_LawsonIntro, WhisperingHollow_Text_LawsonDefeat
	msgbox WhisperingHollow_Text_LawsonPost, MSGBOX_AUTOCLOSE
	end

WhisperingHollow_Text_LawsonIntro:
	.string "I came to measure the whisper. It\n"
	.string "keeps saying MY name!$"

WhisperingHollow_Text_LawsonDefeat:
	.string "It said I would lose. Hmph!$"

WhisperingHollow_Text_LawsonPost:
	.string "Four carved stones, one circle.\n"
	.string "Stand in the middle and hold still.$"

WhisperingHollow_EventScript_Eye::
	msgbox WhisperingHollow_Text_Eye, MSGBOX_SIGN
	end

WhisperingHollow_Text_Eye:
	.string "An eye is cut into the stone.\n"
	.string "“…I saw it fall…”$"

WhisperingHollow_EventScript_Wing::
	msgbox WhisperingHollow_Text_Wing, MSGBOX_SIGN
	end

WhisperingHollow_Text_Wing:
	.string "A wing is cut into the stone.\n"
	.string "“…she came from the sea…”$"

WhisperingHollow_EventScript_Shield::
	msgbox WhisperingHollow_Text_Shield, MSGBOX_SIGN
	end

WhisperingHollow_Text_Shield:
	.string "A shield is cut into the stone.\n"
	.string "“…two halves, under the hall…”$"

WhisperingHollow_EventScript_Wave::
	msgbox WhisperingHollow_Text_Wave, MSGBOX_SIGN
	end

WhisperingHollow_Text_Wave:
	.string "A wave is cut into the stone.\n"
	.string "“…black water, tall as hills…”$"

WhisperingHollow_EventScript_Gap::
	msgbox WhisperingHollow_Text_Gap, MSGBOX_SIGN
	end

WhisperingHollow_Text_Gap:
	.string "Cold air comes out of a thin crack.\n"
	.string "“…keep the shield sleeping…”$"

WhisperingHollow_EventScript_ItemDuskStone::
	finditem ITEM_DUSK_STONE
	end

WhisperingHollow_EventScript_ItemMaxPotion::
	finditem ITEM_MAX_POTION
	end
