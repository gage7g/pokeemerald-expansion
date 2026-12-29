GlaciaCity_House3_MapScripts::
	.byte 0

GlaciaCity_House3_EventScript_OldWoman::
	lock
	faceplayer
	goto_if_set FLAG_GOT_GLACIA_BELL_REWARD, GlaciaCity_House3_EventScript_Done
	goto_if_set FLAG_FOUND_GLACIA_BELL, GlaciaCity_House3_EventScript_Give
	msgbox GlaciaCity_House3_Text_Quest
	startquest QUEST_SILVER_BELL	@ quest book
	release
	end

GlaciaCity_House3_EventScript_Give::
	msgbox GlaciaCity_House3_Text_Found
	giveitem ITEM_SHELL_BELL
	goto_if_eq VAR_RESULT, FALSE, GlaciaCity_House3_EventScript_NoRoom
	setflag FLAG_GOT_GLACIA_BELL_REWARD
	completequest QUEST_SILVER_BELL	@ quest book
GlaciaCity_House3_EventScript_Done::
	msgbox GlaciaCity_House3_Text_Done
	release
	end

GlaciaCity_House3_EventScript_NoRoom::
	msgbox GlaciaCity_House3_Text_NoRoom
	release
	end

GlaciaCity_House3_Text_Quest:
	.string "My sister and I each had a silver\n"
	.string "bell. We rang them to thank LUGIA.\p"
	.string "She lost hers on FROSTBITE ROUTE,\n"
	.string "down in the hollow with the stairs.\p"
	.string "If you see something shining in the\n"
	.string "snow there, would you bring it?$"

GlaciaCity_House3_Text_Found:
	.string "That sound! That's her bell!\p"
	.string "She will cry when she hears it.\n"
	.string "Please, take mine. We only need one.$"

GlaciaCity_House3_Text_Done:
	.string "We ring it together every evening.\n"
	.string "Thank you, dear.$"

GlaciaCity_House3_Text_NoRoom:
	.string "Oh, your BAG is full. I will wait\n"
	.string "right here.$"
