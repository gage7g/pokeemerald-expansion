GloamreachTunnel_MapScripts::
	.byte 0

GloamreachTunnel_EventScript_Hiker::
	msgbox GloamreachTunnel_Text_Hiker, MSGBOX_NPC
	end

GloamreachTunnel_EventScript_ItemEscapeRope::
	finditem ITEM_ESCAPE_ROPE
	end

GloamreachTunnel_Text_Hiker:
	.string "This tunnel cuts under the ridge.\n"
	.string "Past it, the whole land turns red.\p"
	.string "Men in white coats have been\n"
	.string "digging out there. Day and night!$"

@ --- caves_a additions ---
GloamreachTunnel_EventScript_Lenny::
	trainerbattle_single TRAINER_HIKER_LENNY, GloamreachTunnel_Text_LennyIntro, GloamreachTunnel_Text_LennyDefeat
	msgbox GloamreachTunnel_Text_LennyPost, MSGBOX_AUTOCLOSE
	end

GloamreachTunnel_Text_LennyIntro:
	.string "The high road has the best view!\n"
	.string "And the best battles!$"

GloamreachTunnel_Text_LennyDefeat:
	.string "What a tumble!$"

GloamreachTunnel_Text_LennyPost:
	.string "There is a ladder at the east end\n"
	.string "of this ledge.\p"
	.string "It goes down to the glowing\n"
	.string "garden. You have to see it!$"

GloamreachTunnel_EventScript_Lucas::
	trainerbattle_single TRAINER_HIKER_LUCAS, GloamreachTunnel_Text_LucasIntro, GloamreachTunnel_Text_LucasDefeat
	msgbox GloamreachTunnel_Text_LucasPost, MSGBOX_AUTOCLOSE
	end

GloamreachTunnel_Text_LucasIntro:
	.string "Red sand on my boots, moss on my\n"
	.string "hat. I love this tunnel!$"

GloamreachTunnel_Text_LucasDefeat:
	.string "Now there is mud on my face…$"

GloamreachTunnel_Text_LucasPost:
	.string "The canyon is just ahead. Watch\n"
	.string "out for men in white coats.$"

GloamreachTunnel_EventScript_Oliver::
	trainerbattle_single TRAINER_HIKER_OLIVER, GloamreachTunnel_Text_OliverIntro, GloamreachTunnel_Text_OliverDefeat
	msgbox GloamreachTunnel_Text_OliverPost, MSGBOX_AUTOCLOSE
	end

GloamreachTunnel_Text_OliverIntro:
	.string "Careful on the bridge! I built it\n"
	.string "myself. Want to test it?$"

GloamreachTunnel_Text_OliverDefeat:
	.string "Creak… crack!$"

GloamreachTunnel_Text_OliverPost:
	.string "See the little shore south of the\n"
	.string "bridge? I dropped something there.\p"
	.string "You would need to SURF to reach it.$"

GloamreachTunnel_EventScript_Sign1::
	msgbox GloamreachTunnel_Text_Sign1, MSGBOX_SIGN
	end

GloamreachTunnel_Text_Sign1:
	.string "GLOAMREACH TUNNEL\p"
	.string "South: DUSKMURK MARSH\n"
	.string "East: HOLLOWED CANYON$"

GloamreachTunnel_EventScript_Sign2::
	msgbox GloamreachTunnel_Text_Sign2, MSGBOX_SIGN
	end

GloamreachTunnel_Text_Sign2:
	.string "GLOAMREACH TUNNEL\p"
	.string "South: HOLLOWED CANYON\n"
	.string "West: DUSKMURK MARSH$"

GloamreachTunnel_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end

GloamreachTunnel_EventScript_ItemDampRock::
	finditem ITEM_DAMP_ROCK
	end

GloamreachTunnel_EventScript_ItemRareCandy::
	finditem ITEM_RARE_CANDY
	end

GloamreachTunnel_EventScript_ItemMegaExcadrite::
	finditem ITEM_EXCADRITE
	end
