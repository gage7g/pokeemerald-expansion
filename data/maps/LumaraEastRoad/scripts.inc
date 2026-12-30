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

@ --- gen4 additions ---
LumaraEastRoad_EventScript_BridgeSign::
	msgbox LumaraEastRoad_Text_BridgeSign, MSGBOX_SIGN
	end

LumaraEastRoad_Text_BridgeSign:
	.string "HERON BRIDGE\n"
	.string "Mind the gaps. Don't feed the\l"
	.string "dragons.$"

LumaraEastRoad_EventScript_CampSign::
	msgbox LumaraEastRoad_Text_CampSign, MSGBOX_SIGN
	end

LumaraEastRoad_Text_CampSign:
	.string "LAKESIDE CAMP\n"
	.string "Leave the lake as you found it.$"

LumaraEastRoad_EventScript_Camper::
	msgbox LumaraEastRoad_Text_Camper, MSGBOX_NPC
	end

LumaraEastRoad_Text_Camper:
	.string "We camp here every autumn.\p"
	.string "At night you can hear dragons\n"
	.string "singing under the bridge.$"

LumaraEastRoad_EventScript_Ranger::
	msgbox LumaraEastRoad_Text_Ranger, MSGBOX_NPC
	end

LumaraEastRoad_Text_Ranger:
	.string "The long bridge starts at the\n"
	.string "north shore. Follow the path!\p"
	.string "The old lake trail south of here\n"
	.string "is full of fallen rocks. You'd\l"
	.string "have to smash your way through.$"

LumaraEastRoad_EventScript_Hiker::
	msgbox LumaraEastRoad_Text_Hiker, MSGBOX_NPC
	end

LumaraEastRoad_Text_Hiker:
	.string "This cave is DRAKE'S PASS.\p"
	.string "On the other side it is always\n"
	.string "autumn. The dragons like it so.$"

LumaraEastRoad_EventScript_Nolan::
	trainerbattle_single TRAINER_FISHERMAN_NOLAN, LumaraEastRoad_Text_NolanIntro, LumaraEastRoad_Text_NolanDefeat
	msgbox LumaraEastRoad_Text_NolanPost, MSGBOX_AUTOCLOSE
	end

LumaraEastRoad_Text_NolanIntro:
	.string "Shh! Something huge just pulled\n"
	.string "my line under!$"

LumaraEastRoad_Text_NolanDefeat:
	.string "It got away… and so did you.$"

LumaraEastRoad_Text_NolanPost:
	.string "Little islands out there have\n"
	.string "things only a surfer can reach.$"

LumaraEastRoad_EventScript_Cole::
	trainerbattle_single TRAINER_TAMER_COLE, LumaraEastRoad_Text_ColeIntro, LumaraEastRoad_Text_ColeDefeat
	msgbox LumaraEastRoad_Text_ColePost, MSGBOX_AUTOCLOSE
	end

LumaraEastRoad_Text_ColeIntro:
	.string "These flowers calm my beasts.\n"
	.string "But not that much!$"

LumaraEastRoad_Text_ColeDefeat:
	.string "Easy, easy! Sit!$"

LumaraEastRoad_Text_ColePost:
	.string "Someone strong could push that\n"
	.string "boulder east of the meadow.$"

LumaraEastRoad_EventScript_ItemPPUp::
	finditem ITEM_PP_UP
	end

LumaraEastRoad_EventScript_ItemMysticWater::
	finditem ITEM_MYSTIC_WATER
	end

LumaraEastRoad_EventScript_Girl::
	lock
	faceplayer
	goto_if_set FLAG_LUMARA_EAST_BELL_DONE, LumaraEastRoad_EventScript_GirlAfter
	goto_if_set FLAG_LUMARA_EAST_BELL, LumaraEastRoad_EventScript_GirlThanks
	msgbox LumaraEastRoad_Text_GirlAsk
	startquest QUEST_ALTARIAS_BELL	@ quest book
	release
	end

LumaraEastRoad_EventScript_GirlThanks::
	msgbox LumaraEastRoad_Text_GirlThanks
	giveitem ITEM_ALTARIANITE
	goto_if_eq VAR_RESULT, FALSE, LumaraEastRoad_EventScript_GirlNoRoom
	setflag FLAG_LUMARA_EAST_BELL_DONE
	completequest QUEST_ALTARIAS_BELL	@ quest book
	msgbox LumaraEastRoad_Text_GirlAfter
	release
	end

LumaraEastRoad_EventScript_GirlNoRoom::
	msgbox LumaraEastRoad_Text_GirlNoRoom
	release
	end

LumaraEastRoad_EventScript_GirlAfter::
	msgbox LumaraEastRoad_Text_GirlAfter
	release
	end

LumaraEastRoad_EventScript_Bell::
	lock
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message LumaraEastRoad_Text_Bell
	waitfanfare
	waitmessage
	waitbuttonpress
	closemessage
	removeobject VAR_LAST_TALKED
	setflag FLAG_LUMARA_EAST_BELL
	questready QUEST_ALTARIAS_BELL	@ quest book
	release
	end

LumaraEastRoad_Text_GirlAsk:
	.string "My ALTARIA dropped her little\n"
	.string "silver bell!\p"
	.string "We were picking berries in the\n"
	.string "grove, east along the north\l"
	.string "shore, behind a small tree.$"

LumaraEastRoad_Text_GirlThanks:
	.string "The silver bell! ALTARIA will\n"
	.string "be so happy!\p"
	.string "She keeps this blue stone in her\n"
	.string "feathers. She wants you to have it!$"

LumaraEastRoad_Text_GirlNoRoom:
	.string "Oh, your BAG is full. Make some\n"
	.string "room and come back!$"

LumaraEastRoad_Text_GirlAfter:
	.string "Hear that? ALTARIA is ringing\n"
	.string "her bell!$"

LumaraEastRoad_Text_Bell:
	.string "You found a little silver bell\n"
	.string "in the grass!$"
