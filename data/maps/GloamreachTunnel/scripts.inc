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
