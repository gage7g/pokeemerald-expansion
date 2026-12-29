HollowedCanyon_DigSite_B1F_MapScripts::
	.byte 0

@ --- caves_a additions ---
HollowedCanyon_DigSite_B1F_EventScript_Grunt7::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_16, HollowedCanyon_DigSite_B1F_Text_Grunt7Intro, HollowedCanyon_DigSite_B1F_Text_Grunt7Defeat
	msgbox HollowedCanyon_DigSite_B1F_Text_Grunt7Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_B1F_Text_Grunt7Intro:
	.string "You broke a tank? No? Well, I am\n"
	.string "going to say you did!$"

HollowedCanyon_DigSite_B1F_Text_Grunt7Defeat:
	.string "Now I have to clean this up…$"

HollowedCanyon_DigSite_B1F_Text_Grunt7Post:
	.string "The tanks wash the fossils. Then\n"
	.string "the white coats take the DNA out.$"

HollowedCanyon_DigSite_B1F_EventScript_Grunt8::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_17, HollowedCanyon_DigSite_B1F_Text_Grunt8Intro, HollowedCanyon_DigSite_B1F_Text_Grunt8Defeat
	msgbox HollowedCanyon_DigSite_B1F_Text_Grunt8Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_B1F_Text_Grunt8Intro:
	.string "Intruder in the lab! I always\n"
	.string "wanted to shout that!$"

HollowedCanyon_DigSite_B1F_Text_Grunt8Defeat:
	.string "Can I shout it again?$"

HollowedCanyon_DigSite_B1F_Text_Grunt8Post:
	.string "ADMIN GENE is up the steps. She\n"
	.string "found something in the crater.$"

HollowedCanyon_DigSite_B1F_EventScript_Scientist1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_18, HollowedCanyon_DigSite_B1F_Text_Scientist1Intro, HollowedCanyon_DigSite_B1F_Text_Scientist1Defeat
	msgbox HollowedCanyon_DigSite_B1F_Text_Scientist1Post, MSGBOX_AUTOCLOSE
	end

HollowedCanyon_DigSite_B1F_Text_Scientist1Intro:
	.string "Do not touch the samples! They\n"
	.string "are older than the islands!$"

HollowedCanyon_DigSite_B1F_Text_Scientist1Defeat:
	.string "My samples!$"

HollowedCanyon_DigSite_B1F_Text_Scientist1Post:
	.string "Old DNA does not fight back. That\n"
	.string "is why we test the shinies on it.$"

HollowedCanyon_DigSite_B1F_EventScript_Scientist2::
	msgbox HollowedCanyon_DigSite_B1F_Text_Scientist2, MSGBOX_NPC
	end

HollowedCanyon_DigSite_B1F_Text_Scientist2:
	.string "These fossils? A cover story.\n"
	.string "The real prize was in the crater.\p"
	.string "A stone that is not from here. It\n"
	.string "hums. It has a pulse!\p"
	.string "ADMIN GENE sent it away by boat\n"
	.string "this morning. I am glad it is gone.$"

HollowedCanyon_DigSite_B1F_EventScript_Notes1::
	msgbox HollowedCanyon_DigSite_B1F_Text_Notes1, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_B1F_Text_Notes1:
	.string "LAB LOG 12\p"
	.string "“Fossil DNA joined to sample D.\n"
	.string "Colour changed. Heart stopped.”\p"
	.string "LAB LOG 19\p"
	.string "“Colour changed. Heart beating.\n"
	.string "ADMIN GENE smiled today.”$"

HollowedCanyon_DigSite_B1F_EventScript_Notes2::
	msgbox HollowedCanyon_DigSite_B1F_Text_Notes2, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_B1F_Text_Notes2:
	.string "SHIPPING LIST\p"
	.string "18 fossils: LUMARA tower\n"
	.string "1 crater stone: MAGMAW, by night\p"
	.string "“Do not write MAGMAW down!”\n"
	.string "Too late, somebody did.$"

HollowedCanyon_DigSite_B1F_EventScript_Crater::
	msgbox HollowedCanyon_DigSite_B1F_Text_Crater, MSGBOX_SIGN
	end

HollowedCanyon_DigSite_B1F_Text_Crater:
	.string "A round hole, burned smooth like\n"
	.string "glass. Whatever fell here is gone.$"

HollowedCanyon_DigSite_B1F_EventScript_Panel::
	lockall
	goto_if_set FLAG_DIG_SITE_GATE_OPEN, HollowedCanyon_DigSite_B1F_EventScript_PanelDone
	msgbox HollowedCanyon_DigSite_B1F_Text_Panel, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, HollowedCanyon_DigSite_B1F_EventScript_PanelNo
	playse SE_SWITCH
	setflag FLAG_DIG_SITE_GATE_OPEN
	msgbox HollowedCanyon_DigSite_B1F_Text_PanelOpened
	releaseall
	end

HollowedCanyon_DigSite_B1F_EventScript_PanelNo::
	releaseall
	end

HollowedCanyon_DigSite_B1F_EventScript_PanelDone::
	msgbox HollowedCanyon_DigSite_B1F_Text_PanelDone
	releaseall
	end

HollowedCanyon_DigSite_B1F_Text_Panel:
	.string "GATE CONTROL: STORE ROOM\n"
	.string "Status: SHUT\p"
	.string "Open the steel gate?$"

HollowedCanyon_DigSite_B1F_Text_PanelOpened:
	.string "Clunk! Far above, a steel gate\n"
	.string "slid open.$"

HollowedCanyon_DigSite_B1F_Text_PanelDone:
	.string "GATE CONTROL: STORE ROOM\n"
	.string "Status: OPEN$"

HollowedCanyon_DigSite_B1F_EventScript_ItemThickClub::
	finditem ITEM_THICK_CLUB
	end

HollowedCanyon_DigSite_B1F_EventScript_ItemSuperPotion::
	finditem ITEM_SUPER_POTION
	end
