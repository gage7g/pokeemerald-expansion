@ Shining Helix: the bike maker in Duskmurk, on the way up from the harbor, gives the player the bike (placed by dev_scripts/gen4/polish.py).
SH_EventScript_BikeMaker::
	lock
	faceplayer
	checkitem ITEM_BICYCLE
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_BikeMakerAfter
	msgbox SH_Text_BikeHello
	checkitemspace ITEM_BICYCLE
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_BikeNoRoom
	giveitem ITEM_BICYCLE
	msgbox SH_Text_BikeHow
	release
	end

SH_EventScript_BikeMakerAfter::
	msgbox SH_Text_BikeAfter
	release
	end

SH_EventScript_BikeNoRoom::
	msgbox SH_Text_BikeNoRoom
	release
	end

SH_Text_BikeHello:
	.string "Careful! Wet paint!\p"
	.string "I build bikes. On an island made\n"
	.string "of mud and planks. I know, I know.\p"
	.string "Nobody here wants to try one. They\n"
	.string "all say: “In this fog?”\p"
	.string "But you just came off the ferry.\n"
	.string "You like to go places! Here!$"

SH_Text_BikeHow:
	.string "It's with your KEY ITEMS. Put it\n"
	.string "on SELECT and you're off in a wink.\p"
	.string "Towns, caves, snow, sand: it rolls\n"
	.string "on all of it. Just not indoors.$"

SH_Text_BikeAfter:
	.string "How does my bike ride?\p"
	.string "It squeaks? That's not a squeak.\n"
	.string "That's its name. It's telling you\l"
	.string "its name.$"

SH_Text_BikeNoRoom:
	.string "Oh. Your BAG is full of stuff.\n"
	.string "Make some room, then we'll ride!$"
