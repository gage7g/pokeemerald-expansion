HarborTunnel_MapScripts::
	.byte 0

HarborTunnel_EventScript_Barrier::
	msgbox HarborTunnel_Text_Barrier, MSGBOX_SIGN
	end

HarborTunnel_Text_Barrier:
	.string "WALL UNDER REPAIR\n"
	.string "Since last year.$"

HarborTunnel_EventScript_Worker::
	msgbox HarborTunnel_Text_Worker, MSGBOX_NPC
	end

HarborTunnel_Text_Worker:
	.string "We dug this for the trams. Now\n"
	.string "only HELIX trucks may use it.$"

HarborTunnel_EventScript_Guard::
	msgbox HarborTunnel_Text_Guard, MSGBOX_NPC
	end

HarborTunnel_Text_Guard:
	.string "NIGHTFALL is through here.\p"
	.string "Lights off means nothing in\n"
	.string "that town. Keep walking.$"

HarborTunnel_EventScript_Hider::
	msgbox HarborTunnel_Text_Hider, MSGBOX_NPC
	end

HarborTunnel_Text_Hider:
	.string "I sleep in this side room. The\n"
	.string "guards never check it.\p"
	.string "If a woman by the west street\n"
	.string "asks about the tide, say yes.$"

HarborTunnel_EventScript_Virgil::
	trainerbattle_single TRAINER_BIKER_VIRGIL, HarborTunnel_Text_VirgilIntro, HarborTunnel_Text_VirgilDefeat
	msgbox HarborTunnel_Text_VirgilPost, MSGBOX_AUTOCLOSE
	end

HarborTunnel_Text_VirgilIntro:
	.string "Hear that echo? That's me\n"
	.string "winning!$"

HarborTunnel_Text_VirgilDefeat:
	.string "That echo was me losing.$"

HarborTunnel_Text_VirgilPost:
	.string "It's loud in here. Good. HELIX\n"
	.string "can't hear us complain.$"

HarborTunnel_EventScript_Raul::
	trainerbattle_single TRAINER_CUE_BALL_RAUL, HarborTunnel_Text_RaulIntro, HarborTunnel_Text_RaulDefeat
	msgbox HarborTunnel_Text_RaulPost, MSGBOX_AUTOCLOSE
	end

HarborTunnel_Text_RaulIntro:
	.string "End of the line, kid!$"

HarborTunnel_Text_RaulDefeat:
	.string "End of my line…$"

HarborTunnel_Text_RaulPost:
	.string "The gym up ahead beat our whole\n"
	.string "gang. In the dark!$"

