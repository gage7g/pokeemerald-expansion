OldVictoryRoad_1F_MapScripts::
	.byte 0

OldVictoryRoad_1F_EventScript_Plaque::
	msgbox OldVictoryRoad_1F_Text_Plaque, MSGBOX_SIGN
	end

OldVictoryRoad_1F_Text_Plaque:
	.string "MAREA LEAGUE, FIRST HALL.\p"
	.string "“Whoever walks this carpet walks\n"
	.string "it alone.”\l"
	.string "Half of the letters are gone.$"

OldVictoryRoad_1F_EventScript_Rubble::
	msgbox OldVictoryRoad_1F_Text_Rubble, MSGBOX_SIGN
	end

OldVictoryRoad_1F_Text_Rubble:
	.string "The great north door is buried.\n"
	.string "No way through here.$"

OldVictoryRoad_1F_EventScript_Statue::
	msgbox OldVictoryRoad_1F_Text_Statue, MSGBOX_SIGN
	end

OldVictoryRoad_1F_Text_Statue:
	.string "WINNERS OF THE OLD LEAGUE:\n"
	.string "OSCAR KEEF. The rest is dust.$"

OldVictoryRoad_1F_EventScript_StatueBroken::
	msgbox OldVictoryRoad_1F_Text_StatueBroken, MSGBOX_SIGN
	end

OldVictoryRoad_1F_Text_StatueBroken:
	.string "Only the paws are left. The name\n"
	.string "plate says: KAIRI MARLOWE.$"

OldVictoryRoad_1F_EventScript_Digger::
	msgbox OldVictoryRoad_1F_Text_Digger, MSGBOX_NPC
	end

OldVictoryRoad_1F_Text_Digger:
	.string "Boss lets me keep the lamps lit.\n"
	.string "Three more floors like this one,\l"
	.string "if they have not fallen in.\p"
	.string "Watch the bridges. The old ones\n"
	.string "are only half there.$"

OldVictoryRoad_1F_EventScript_Paul::
	trainerbattle_single TRAINER_COOLTRAINER_PAUL, OldVictoryRoad_1F_Text_PaulIntro, OldVictoryRoad_1F_Text_PaulDefeat
	msgbox OldVictoryRoad_1F_Text_PaulPost, MSGBOX_AUTOCLOSE
	end

OldVictoryRoad_1F_Text_PaulIntro:
	.string "I came for treasure. You came for\n"
	.string "trouble. Deal!$"

OldVictoryRoad_1F_Text_PaulDefeat:
	.string "Trouble wins.$"

OldVictoryRoad_1F_Text_PaulPost:
	.string "Somebody else is in here. Lab\n"
	.string "boots. Fresh tracks, going up.$"

OldVictoryRoad_1F_EventScript_ItemRelicCrown::
	finditem ITEM_RELIC_CROWN
	end

OldVictoryRoad_1F_EventScript_ItemMaxPotion::
	finditem ITEM_MAX_POTION
	end
