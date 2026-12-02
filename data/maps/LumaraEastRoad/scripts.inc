LumaraEastRoad_MapScripts::
	.byte 0

LumaraEastRoad_EventScript_Sign::
	msgbox LumaraEastRoad_Text_Sign, MSGBOX_SIGN
	end

LumaraEastRoad_Text_Sign:
	.string "LUMARA EAST ROAD\n"
	.string "LUMARA CITY - DRAKESHIRE$"

LumaraEastRoad_EventScript_ItemDragonFang::
	finditem ITEM_DRAGON_FANG
	end

LumaraEastRoad_EventScript_Malik::
	trainerbattle_single TRAINER_BIKER_MALIK, LumaraEastRoad_Text_MalikIntro, LumaraEastRoad_Text_MalikDefeat
	msgbox LumaraEastRoad_Text_MalikPost, MSGBOX_AUTOCLOSE
	end

LumaraEastRoad_Text_MalikIntro:
	.string "Out of my lane, kid!$"

LumaraEastRoad_Text_MalikDefeat:
	.string "Flat tire…$"

LumaraEastRoad_Text_MalikPost:
	.string "DRAKESHIRE folks hate HELIX.\n"
	.string "They poach dragons, you know.$"

LumaraEastRoad_EventScript_Grace::
	trainerbattle_single TRAINER_BEAUTY_GRACE, LumaraEastRoad_Text_GraceIntro, LumaraEastRoad_Text_GraceDefeat
	msgbox LumaraEastRoad_Text_GracePost, MSGBOX_AUTOCLOSE
	end

LumaraEastRoad_Text_GraceIntro:
	.string "The lake is so pretty at dusk.\n"
	.string "Battle me while we wait!$"

LumaraEastRoad_Text_GraceDefeat:
	.string "You ruined the view!$"

LumaraEastRoad_Text_GracePost:
	.string "Dragons drink from the lake\n"
	.string "up ahead. Be quiet near it.$"

LumaraEastRoad_EventScript_Koji::
	trainerbattle_single TRAINER_CUE_BALL_KOJI, LumaraEastRoad_Text_KojiIntro, LumaraEastRoad_Text_KojiDefeat
	msgbox LumaraEastRoad_Text_KojiPost, MSGBOX_AUTOCLOSE
	end

LumaraEastRoad_Text_KojiIntro:
	.string "Nobody passes without a fight!$"

LumaraEastRoad_Text_KojiDefeat:
	.string "You passed. Fine.$"

LumaraEastRoad_Text_KojiPost:
	.string "VENESSA is tougher than me.\n"
	.string "Way tougher.$"

