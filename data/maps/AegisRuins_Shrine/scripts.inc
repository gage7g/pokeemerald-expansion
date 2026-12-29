AegisRuins_Shrine_MapScripts::
	.byte 0

@ --- caves_a additions ---
AegisRuins_Shrine_EventScript_Grunt7::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_23, AegisRuins_Shrine_Text_Grunt7Intro, AegisRuins_Shrine_Text_Grunt7Defeat
	msgbox AegisRuins_Shrine_Text_Grunt7Post, MSGBOX_AUTOCLOSE
	end

AegisRuins_Shrine_Text_Grunt7Intro:
	.string "You got past the stone keepers?\n"
	.string "They would not even look at me!$"

AegisRuins_Shrine_Text_Grunt7Defeat:
	.string "Fine. Go and meet VECTOR.$"

AegisRuins_Shrine_Text_Grunt7Post:
	.string "When the floor hums, my teeth hurt.\n"
	.string "I want a normal job.$"

AegisRuins_Shrine_EventScript_Altar::
	msgbox AegisRuins_Shrine_Text_Altar, MSGBOX_SIGN
	end

AegisRuins_Shrine_Text_Altar:
	.string "“AEGIS, the shield of MAREA, lies\n"
	.string "broken under the desert.\p"
	.string "“LUGIA stood where the wall had\n"
	.string "stood, and the dark turned back.\p"
	.string "“If the dark comes again, do not\n"
	.string "look for the shield. Be one.”$"

AegisRuins_Shrine_EventScript_Console::
	msgbox AegisRuins_Shrine_Text_Console, MSGBOX_SIGN
	end

AegisRuins_Shrine_Text_Console:
	.string "UPLOAD TO LUMARA TOWER: 100%\p"
	.string "“Shrine pattern matches sample D.\n"
	.string "Fear response in sample D: HIGH.”$"

AegisRuins_Shrine_EventScript_Guardian::
	msgbox AegisRuins_Shrine_Text_Guardian, MSGBOX_SIGN
	end

AegisRuins_Shrine_Text_Guardian:
	.string "The tallest keeper. Its shield is\n"
	.string "worn smooth by a thousand hands.$"
