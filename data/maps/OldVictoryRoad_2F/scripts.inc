OldVictoryRoad_2F_MapScripts::
	.byte 0

OldVictoryRoad_2F_EventScript_Sign::
	msgbox OldVictoryRoad_2F_Text_Sign, MSGBOX_SIGN
	end

OldVictoryRoad_2F_Text_Sign:
	.string "TO THE FOUR ROOMS. An old rule is\n"
	.string "cut below:\p"
	.string "“One loss, and you start again.\n"
	.string "No tears on the marble.”$"

OldVictoryRoad_2F_EventScript_Machine::
	msgbox OldVictoryRoad_2F_Text_Machine, MSGBOX_SIGN
	end

OldVictoryRoad_2F_Text_Machine:
	.string "A HELIX machine, still warm.\n"
	.string "Somebody carried it down here not\l"
	.string "long ago.$"

OldVictoryRoad_2F_EventScript_Tank::
	msgbox OldVictoryRoad_2F_Text_Tank, MSGBOX_SIGN
	end

OldVictoryRoad_2F_Text_Tank:
	.string "An empty tank. The label reads:\n"
	.string "G-3. The glass broke from inside.$"

OldVictoryRoad_2F_EventScript_Statue::
	msgbox OldVictoryRoad_2F_Text_Statue, MSGBOX_SIGN
	end

OldVictoryRoad_2F_Text_Statue:
	.string "A stone guard. Dust covers it, but\n"
	.string "not the floor. Someone swept.$"

OldVictoryRoad_2F_EventScript_Rodette::
	trainerbattle_single TRAINER_PSYCHIC_RODETTE, OldVictoryRoad_2F_Text_RodetteIntro, OldVictoryRoad_2F_Text_RodetteDefeat
	msgbox OldVictoryRoad_2F_Text_RodettePost, MSGBOX_AUTOCLOSE
	end

OldVictoryRoad_2F_Text_RodetteIntro:
	.string "Shh. The old ELITE FOUR still\n"
	.string "battle here. Can you hear them?$"

OldVictoryRoad_2F_Text_RodetteDefeat:
	.string "They are clapping for you.$"

OldVictoryRoad_2F_Text_RodettePost:
	.string "One voice does not belong here. It\n"
	.string "sounds like metal. It counts.$"

OldVictoryRoad_2F_EventScript_Mary::
	trainerbattle_single TRAINER_COOLTRAINER_MARY, OldVictoryRoad_2F_Text_MaryIntro, OldVictoryRoad_2F_Text_MaryDefeat
	msgbox OldVictoryRoad_2F_Text_MaryPost, MSGBOX_AUTOCLOSE
	end

OldVictoryRoad_2F_Text_MaryIntro:
	.string "This was the third room. My mom\n"
	.string "lost here. I will not!$"

OldVictoryRoad_2F_Text_MaryDefeat:
	.string "Runs in the family.$"

OldVictoryRoad_2F_Text_MaryPost:
	.string "Some people in lab coats ran past\n"
	.string "me. They dropped a lot of boxes.$"

OldVictoryRoad_2F_EventScript_ItemReaperCloth::
	finditem ITEM_REAPER_CLOTH
	end

OldVictoryRoad_2F_EventScript_ItemMaxElixir::
	finditem ITEM_MAX_ELIXIR
	end

OldVictoryRoad_2F_EventScript_NookEmpty::
	releaseall
	end

OldVictoryRoad_2F_EventScript_NookFull::
	msgbox OldVictoryRoad_2F_Text_NookFull
	releaseall
	end

OldVictoryRoad_2F_Text_Nook:
	.string "Something glints in the dust!$"

OldVictoryRoad_2F_Text_NookFull:
	.string "Your BAG is full. You put it back.$"

OldVictoryRoad_2F_EventScript_Nook1::
	lockall
	goto_if_set FLAG_HIDE_ROCK_TUNNEL_1F_ESCAPE_ROPE, OldVictoryRoad_2F_EventScript_NookEmpty
	msgbox OldVictoryRoad_2F_Text_Nook
	giveitem ITEM_RELIC_VASE
	goto_if_eq VAR_RESULT, FALSE, OldVictoryRoad_2F_EventScript_NookFull
	setflag FLAG_HIDE_ROCK_TUNNEL_1F_ESCAPE_ROPE
	releaseall
	end
