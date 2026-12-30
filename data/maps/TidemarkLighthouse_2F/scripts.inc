TidemarkLighthouse_2F_MapScripts::
	.byte 0

TidemarkLighthouse_2F_EventScript_ItemBall::
	finditem ITEM_DIVE_BALL, 3
	end

TidemarkLighthouse_2F_EventScript_Log::
	msgbox TidemarkLighthouse_2F_Text_Log, MSGBOX_SIGN
	end

TidemarkLighthouse_2F_Text_Log:
	.string "The LIGHT BOOK. One page is very\n"
	.string "old, and the ink is almost gone.\p"
	.string "“Third night of the storm. The sea\n"
	.string "stood up like a wall.”\p"
	.string "“The wind took our light. We were\n"
	.string "sure it was the end.”\p"
	.string "“Then two silver wings opened over\n"
	.string "the harbor, and the wave broke.”\p"
	.string "“It looked up at the dark tower.\n"
	.string "I think it was looking for us.”\p"
	.string "“From now on the light burns every\n"
	.string "night, so it knows we remember.”$"

