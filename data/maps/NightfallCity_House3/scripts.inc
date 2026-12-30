NightfallCity_House3_MapScripts::
	.byte 0

NightfallCity_House3_EventScript_Person::
	msgbox NightfallCity_House3_Text_Person, MSGBOX_NPC
	end

NightfallCity_House3_Text_Person:
	.string "I tried the gym. It's pitch\n"
	.string "black in there!\p"
	.string "The leader said one thing:\n"
	.string "“You're better than that. Come\l"
	.string "back.”$"

@ --- noxlight rooms ---
NightfallCity_House3_EventScript_NoxBrother::
	lock
	faceplayer
	goto_if_set FLAG_0x0B4, NightfallCity_House3_EventScript_NoxBrotherAfter
	msgbox NightfallCity_House3_Text_NoxBrother
	giveitem ITEM_SCOPE_LENS
	goto_if_eq VAR_RESULT, FALSE, NightfallCity_House3_EventScript_NoxBrotherFull
	setflag FLAG_0x0B4
	msgbox NightfallCity_House3_Text_NoxBrotherAfter
	release
	end

NightfallCity_House3_EventScript_NoxBrotherFull::
	msgbox NightfallCity_House3_Text_NoxBrotherFull
	release
	end

NightfallCity_House3_EventScript_NoxBrotherAfter::
	msgbox NightfallCity_House3_Text_NoxBrotherAfter
	release
	end

NightfallCity_House3_Text_NoxBrother:
	.string "My sister trains with the lights\n"
	.string "on. That's why she loses!\p"
	.string "I train in the dark. I can find\n"
	.string "a weak spot with my eyes shut.\p"
	.string "You look like you need this more\n"
	.string "than I do!$"

NightfallCity_House3_Text_NoxBrotherFull:
	.string "Your BAG is full. I'll keep it\n"
	.string "warm for you.$"

NightfallCity_House3_Text_NoxBrotherAfter:
	.string "Hit the weak spot, not the mask.\n"
	.string "Ninja rule number one!$"

NightfallCity_House3_EventScript_NoxDummy::
	msgbox NightfallCity_House3_Text_NoxDummy, MSGBOX_SIGN
	end

NightfallCity_House3_Text_NoxDummy:
	.string "A training dummy. Someone gave\n"
	.string "it a name tag: “???”$"

NightfallCity_House3_EventScript_NoxMoon::
	msgbox NightfallCity_House3_Text_NoxMoon, MSGBOX_SIGN
	end

NightfallCity_House3_Text_NoxMoon:
	.string "A neon moon buzzes on the wall.\n"
	.string "It's the brightest thing here.$"
