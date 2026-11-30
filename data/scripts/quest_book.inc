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

@ Story helper: Professor Almond gives you the quest book with the first batch of quests.
EventScript_GiveQuestBook::
	giveitem ITEM_QUEST_BOOK
	startquest QUEST_FIRST_ENTRIES
	return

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
