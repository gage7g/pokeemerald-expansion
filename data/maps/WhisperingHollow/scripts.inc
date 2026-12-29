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
