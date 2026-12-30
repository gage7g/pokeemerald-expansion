DuskRoad_MapScripts::
	.byte 0

DuskRoad_EventScript_RoadSign::
	msgbox DuskRoad_Text_RoadSign, MSGBOX_SIGN
	end

DuskRoad_Text_RoadSign:
	.string "DUSK ROAD\n"
	.string "North: DRAKESHIRE\l"
	.string "South: NOXLIGHT$"

DuskRoad_EventScript_TunnelSign::
	msgbox DuskRoad_Text_TunnelSign, MSGBOX_SIGN
	end

DuskRoad_Text_TunnelSign:
	.string "HARBOR TUNNEL\n"
	.string "HELIX toll road. Keep moving.\p"
	.string "Somebody scratched below it:\n"
	.string "“Look for the tide.”$"

DuskRoad_EventScript_Hiker::
	msgbox DuskRoad_Text_Hiker, MSGBOX_NPC
	end

DuskRoad_Text_Hiker:
	.string "Two years ago this road was\n"
	.string "full of families.\p"
	.string "Now it's bikers and HELIX\n"
	.string "trucks. Watch your step.$"

DuskRoad_EventScript_Girl::
	msgbox DuskRoad_Text_Girl, MSGBOX_NPC
	end

DuskRoad_Text_Girl:
	.string "There's a secret grove right\n"
	.string "behind those bushes!\p"
	.string "You need something sharp to\n"
	.string "get in. I'm too small.$"

DuskRoad_EventScript_Guard::
	msgbox DuskRoad_Text_Guard, MSGBOX_NPC
	end

DuskRoad_Text_Guard:
	.string "State your business in\n"
	.string "NOXLIGHT!\p"
	.string "…Shopping? Good answer. HELIX\n"
	.string "shops are the only shops.$"

DuskRoad_EventScript_Guard2::
	msgbox DuskRoad_Text_Guard2, MSGBOX_NPC
	end

DuskRoad_Text_Guard2:
	.string "My shift ended six hours ago.\p"
	.string "HELIX says tired people don't\n"
	.string "ask questions. Yawn…$"

DuskRoad_EventScript_Angler::
	msgbox DuskRoad_Text_Angler, MSGBOX_NPC
	end

DuskRoad_Text_Angler:
	.string "This brook runs into the sea.\p"
	.string "If you SURF out there, turn\n"
	.string "north. There's a quiet beach\l"
	.string "under the cliffs.$"

DuskRoad_EventScript_Runaway::
	msgbox DuskRoad_Text_Runaway, MSGBOX_NPC
	end

DuskRoad_Text_Runaway:
	.string "I used to own a bakery in\n"
	.string "NOXLIGHT.\p"
	.string "HELIX doubled the rent until\n"
	.string "I gave them the keys.\p"
	.string "If you go there, be kind to\n"
	.string "people. They're worn out.$"

DuskRoad_EventScript_Jaxon::
	trainerbattle_single TRAINER_BIKER_JAXON, DuskRoad_Text_JaxonIntro, DuskRoad_Text_JaxonDefeat
	msgbox DuskRoad_Text_JaxonPost, MSGBOX_AUTOCLOSE
	end

DuskRoad_Text_JaxonIntro:
	.string "This road's ours after dark!\n"
	.string "And it's always getting dark!$"

DuskRoad_Text_JaxonDefeat:
	.string "My engine stalled…$"

DuskRoad_Text_JaxonPost:
	.string "HELIX pays us to scare folks\n"
	.string "off. You don't look scared.$"

DuskRoad_EventScript_Corey::
	trainerbattle_single TRAINER_CUE_BALL_COREY, DuskRoad_Text_CoreyIntro, DuskRoad_Text_CoreyDefeat
	msgbox DuskRoad_Text_CoreyPost, MSGBOX_AUTOCLOSE
	end

DuskRoad_Text_CoreyIntro:
	.string "Nobody walks past my rock!$"

DuskRoad_Text_CoreyDefeat:
	.string "You rolled right over me!$"

DuskRoad_Text_CoreyPost:
	.string "There's a boulder down by the\n"
	.string "shore I can't move. Can you?$"

DuskRoad_EventScript_Lao::
	trainerbattle_single TRAINER_BIKER_LAO, DuskRoad_Text_LaoIntro, DuskRoad_Text_LaoDefeat
	msgbox DuskRoad_Text_LaoPost, MSGBOX_AUTOCLOSE
	end

DuskRoad_Text_LaoIntro:
	.string "I train here for the last gym.\n"
	.string "Help me warm up!$"

DuskRoad_Text_LaoDefeat:
	.string "And I thought I was ready…$"

DuskRoad_Text_LaoPost:
	.string "I got lost in that gym twice.\n"
	.string "The lights catch everyone.$"

DuskRoad_EventScript_Ruben::
	trainerbattle_single TRAINER_BIKER_RUBEN, DuskRoad_Text_RubenIntro, DuskRoad_Text_RubenDefeat
	msgbox DuskRoad_Text_RubenPost, MSGBOX_AUTOCLOSE
	end

DuskRoad_Text_RubenIntro:
	.string "Toll time! Pay with a battle!$"

DuskRoad_Text_RubenDefeat:
	.string "I'm broke!$"

DuskRoad_Text_RubenPost:
	.string "The tunnel's just west. Don't\n"
	.string "breathe the truck fumes.$"

DuskRoad_EventScript_ItemGrove::
	finditem ITEM_DUSK_STONE
	end

DuskRoad_EventScript_ItemPoint::
	finditem ITEM_RAZOR_CLAW
	end

DuskRoad_EventScript_ItemCove::
	finditem ITEM_PEARL_STRING
	end

DuskRoad_EventScript_ItemMegaAbsolite::
	finditem ITEM_ABSOLITE
	end
