@ Shining Helix: the quest book. Opened from the Key Items pocket (or registered to SELECT).
@ Main quest = the current story step. Side quests = every started quest (red ! = go claim the reward,
@ green = finished). Lore = entries unlocked by quests.
EventScript_QuestBook::
	lockall
EventScript_QuestBookMenu::
	callnative QuestBook_BufferDoneCount
	message EventScript_Text_QuestBookTitle
	waitmessage
	dynmultichoice 0, 0, FALSE, 4, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_QuestBookMain, EventScript_Text_QuestBookSide, EventScript_Text_QuestBookLore, EventScript_Text_QuestBookClose
	switch VAR_RESULT
	case 0, EventScript_QuestBookMain
	case 1, EventScript_QuestBookSide
	case 2, EventScript_QuestBookLoreList
	closemessage
	releaseall
	end

EventScript_QuestBookMain::
	callnative QuestBook_BufferMainQuest
	msgbox gStringVar4, MSGBOX_DEFAULT
	goto EventScript_QuestBookMenu

EventScript_QuestBookSide::
	callnative QuestBook_PushSideQuests
	goto_if_eq VAR_RESULT, 0, EventScript_QuestBookNoSide
	message EventScript_Text_QuestBookPickQuest
	waitmessage
	dynmultistack 0, 0, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	goto_if_eq VAR_RESULT, MULTI_B_PRESSED, EventScript_QuestBookMenu
	callnative QuestBook_BufferQuestDetails
	msgbox gStringVar4, MSGBOX_DEFAULT
	goto EventScript_QuestBookSide

EventScript_QuestBookNoSide::
	msgbox EventScript_Text_QuestBookNoSide, MSGBOX_DEFAULT
	goto EventScript_QuestBookMenu

EventScript_QuestBookLoreList::
	callnative QuestBook_PushLore
	goto_if_eq VAR_RESULT, 0, EventScript_QuestBookNoLore
	message EventScript_Text_QuestBookPickLore
	waitmessage
	dynmultistack 0, 0, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	goto_if_eq VAR_RESULT, MULTI_B_PRESSED, EventScript_QuestBookMenu
	callnative QuestBook_BufferLore
	msgbox gStringVar4, MSGBOX_DEFAULT
	goto EventScript_QuestBookLoreList

EventScript_QuestBookNoLore::
	msgbox EventScript_Text_QuestBookNoLore, MSGBOX_DEFAULT
	goto EventScript_QuestBookMenu

@ Story helper: Professor Almond gives you the quest book with the first quest. Safe to call twice.
EventScript_GiveQuestBook::
	startquest QUEST_FIRST_ENTRIES
	checkitem ITEM_QUEST_BOOK
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	giveitem ITEM_QUEST_BOOK
	return

SH_EventScript_Return::
	return

.if IS_FRLG
@ Called after the first rival battle in the lab, and again when you talk to Professor Almond (in case it was missed):
@ the Pokedex (with every region), 5 Poke Balls, running and the quest book. Each part is only given once.
SH_EventScript_StarterKit::
	goto_if_set FLAG_SYS_POKEDEX_GET, SH_EventScript_StarterKitBook
	msgbox SH_Text_KitPokedex
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message SH_Text_KitGotPokedex
	waitmessage
	waitfanfare
	setflag FLAG_SYS_POKEDEX_GET
	special SetUnlockedPokedexFlags
	special EnableNationalPokedex
	setvar VAR_MAP_SCENE_POKEMON_CENTER_TEALA, 1
	setvar VAR_MAP_SCENE_PALLET_TOWN_PROFESSOR_OAKS_LAB, 6
	call SH_EventScript_KitExpShare	@ balance
	giveitem ITEM_POKE_BALL, 5
	goto SH_EventScript_StarterKitBook

@ balance >>> made by dev_scripts/gen4/balance.py
SH_EventScript_KitExpShare::
	msgbox SH_Text_KitExpShare
	giveitem ITEM_EXP_SHARE
	setflag FLAG_GOT_EXP_SHARE_FROM_OAKS_AIDE
	return

SH_Text_KitExpShare:
	.string "ALMOND: And this gadget. With it,\n"
	.string "your whole team learns in battle.\p"
	.string "It is switched on. Use it in the\n"
	.string "KEY ITEMS to switch it off.$"

@ balance <<<
SH_EventScript_StarterKitBook::
	checkitem ITEM_QUEST_BOOK
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	msgbox SH_Text_KitBook
	call EventScript_GiveQuestBook
	msgbox SH_Text_KitMap
	giveitem ITEM_TOWN_MAP
	setflag FLAG_SYS_B_DASH
	msgbox SH_Text_KitGo
	return

@ Talking to Professor Almond: the First Entries quest.
SH_EventScript_AlmondQuests::
	goto_if_unset FLAG_BEAT_RIVAL_IN_OAKS_LAB, SH_EventScript_Return
	call SH_EventScript_StarterKit
	getqueststate QUEST_FIRST_ENTRIES
	goto_if_ne VAR_RESULT, QUEST_STATE_READY, SH_EventScript_Return
	msgbox SH_Text_FirstEntries
	giveitem ITEM_POKE_BALL, 5
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_FirstEntriesFull
	completequest QUEST_FIRST_ENTRIES
	release
	end	@ no Pokedex check in the same talk

SH_EventScript_FirstEntriesFull::
	msgbox SH_Text_FirstEntriesFull
	return

@ The Gym Leaders give you the HMs, right after their TM. Each one is only given once.
SH_EventScript_GiveHmCut::
	checkitem ITEM_HM_CUT
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	msgbox SH_Text_HmCut
	giveitem ITEM_HM_CUT
	return

SH_EventScript_GiveHmFly::
	checkitem ITEM_HM_FLY
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	msgbox SH_Text_HmFly
	giveitem ITEM_HM_FLY
	return

SH_EventScript_GiveHmStrength::
	checkitem ITEM_HM_STRENGTH
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	msgbox SH_Text_HmStrength
	giveitem ITEM_HM_STRENGTH
	return

SH_EventScript_GiveHmSurf::
	checkitem ITEM_HM_SURF
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	msgbox SH_Text_HmSurf
	giveitem ITEM_HM_SURF
	return

SH_EventScript_GiveHmRockSmash::
	checkitem ITEM_HM_ROCK_SMASH
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_Return
	msgbox SH_Text_HmRockSmash
	giveitem ITEM_HM_ROCK_SMASH
	return

SH_Text_KitPokedex:
	.string "ALMOND: Wait, {PLAYER}!\n"
	.string "One more thing before you go.\p"
	.string "This is a POKéDEX. It keeps notes\n"
	.string "on every POKéMON you meet.$"

SH_Text_KitGotPokedex:
	.string "{PLAYER} received the POKéDEX\n"
	.string "from PROF. ALMOND!$"

SH_Text_KitBook:
	.string "ALMOND: Take this book, too. Write\n"
	.string "down who needs your help.\p"
	.string "It also tells you where to go next.\n"
	.string "You will find it with your\l"
	.string "KEY ITEMS.$"

SH_Text_KitMap:
	.string "ALMOND: And a map of MAREA. Five\n"
	.string "islands, and a lot in between!$"

SH_Text_KitGo:
	.string "ALMOND: Catch 5 kinds of POKéMON\n"
	.string "and come back to show me!\p"
	.string "Hold the B Button to run.\n"
	.string "Now go. MAREA is waiting!$"

SH_Text_FirstEntries:
	.string "ALMOND: Five kinds of POKéMON!\n"
	.string "What a good start!\p"
	.string "Here, you will need more of these.$"

SH_Text_FirstEntriesFull:
	.string "ALMOND: Oh, your BAG is full.\n"
	.string "Make some room and come back.$"

SH_Text_HmCut:
	.string "MARLEY: One more thing. CUT clears\n"
	.string "the small trees off old trails.\p"
	.string "Teach it to a POKéMON. Quietly.$"

SH_Text_HmFly:
	.string "GIDEON: And FLY. A strong bird can\n"
	.string "carry you to any town you know.$"

SH_Text_HmStrength:
	.string "APOLLO: And this. With STRENGTH\n"
	.string "your POKéMON can push boulders.$"

SH_Text_HmSurf:
	.string "ROYCE: Oh, and take SURF! Ride a\n"
	.string "POKéMON right across the water!$"

SH_Text_HmRockSmash:
	.string "TOBIAS: One last lesson. ROCK SMASH\n"
	.string "breaks the cracked rocks.$"

.endif @ IS_FRLG

EventScript_Text_QuestBookTitle:
	.string "QUEST BOOK\n"
	.string "Quests finished: {STR_VAR_1}$"

EventScript_Text_QuestBookMain:
	.string "Main quest$"

EventScript_Text_QuestBookSide:
	.string "Side quests$"

EventScript_Text_QuestBookLore:
	.string "Lore$"

EventScript_Text_QuestBookClose:
	.string "Close$"

EventScript_Text_QuestBookPickQuest:
	.string "Which quest?$"

EventScript_Text_QuestBookPickLore:
	.string "Which entry?$"

EventScript_Text_QuestBookNoSide:
	.string "You haven't started any side\n"
	.string "quests yet. Talk to people!$"

EventScript_Text_QuestBookNoLore:
	.string "No lore entries yet.$"
