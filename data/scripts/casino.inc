@ Shining Helix casino card games for the Lumara casino, played with Game Corner coins.
@ Slots and roulette already exist (playslotmachine / special PlayRoulette).

@ ---------------------------------------------------------------- Blackjack
@ Dealer stands on 17. Blackjack pays 3 to 2. You can double down on your first two cards.
EventScript_Blackjack::
	lockall
EventScript_BlackjackBet::
	callnative Casino_BufferCoins
	message EventScript_Text_BlackjackBet
	waitmessage
	dynmultichoice 0, 0, FALSE, 4, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_Bet10, EventScript_Text_Bet50, EventScript_Text_Bet100, EventScript_Text_CasinoQuit
	switch VAR_RESULT
	case 0, EventScript_BlackjackBet10
	case 1, EventScript_BlackjackBet50
	case 2, EventScript_BlackjackBet100
	goto EventScript_CasinoQuit

EventScript_BlackjackBet10::
	setvar VAR_0x8004, 10
	goto EventScript_BlackjackDeal

EventScript_BlackjackBet50::
	setvar VAR_0x8004, 50
	goto EventScript_BlackjackDeal

EventScript_BlackjackBet100::
	setvar VAR_0x8004, 100
EventScript_BlackjackDeal::
	callnative Casino_CheckCoins
	goto_if_eq VAR_RESULT, FALSE, EventScript_BlackjackNotEnough
	callnative Blackjack_Deal
EventScript_BlackjackTurn::
	goto_if_ne VAR_RESULT, BJ_CONTINUE, EventScript_BlackjackEnd
	message gStringVar4
	waitmessage
	callnative Blackjack_CanDouble
	goto_if_eq VAR_RESULT, TRUE, EventScript_BlackjackMenuDouble
	dynmultichoice 0, 0, TRUE, 2, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_Hit, EventScript_Text_Stand
	goto EventScript_BlackjackAct

EventScript_BlackjackMenuDouble::
	dynmultichoice 0, 0, TRUE, 3, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_Hit, EventScript_Text_Stand, EventScript_Text_Double
EventScript_BlackjackAct::
	copyvar VAR_0x8005, VAR_RESULT
	callnative Blackjack_Act
	goto EventScript_BlackjackTurn

EventScript_BlackjackEnd::
	copyvar VAR_0x8006, VAR_RESULT
	msgbox gStringVar4, MSGBOX_DEFAULT
	switch VAR_0x8006
	case BJ_LOSE, EventScript_BlackjackLose
	case BJ_PUSH, EventScript_BlackjackPush
	case BJ_WIN, EventScript_BlackjackWin
	case BJ_BLACKJACK, EventScript_BlackjackBlackjack
	goto EventScript_BlackjackBet

EventScript_BlackjackLose::
	msgbox EventScript_Text_BlackjackLose, MSGBOX_DEFAULT
	goto EventScript_BlackjackBet

EventScript_BlackjackPush::
	msgbox EventScript_Text_BlackjackPush, MSGBOX_DEFAULT
	goto EventScript_BlackjackBet

EventScript_BlackjackWin::
	playse SE_RG_SHOP
	msgbox EventScript_Text_BlackjackWin, MSGBOX_DEFAULT
	goto EventScript_BlackjackBet

EventScript_BlackjackBlackjack::
	playfanfare MUS_SLOTS_WIN
	msgbox EventScript_Text_BlackjackBlackjack, MSGBOX_DEFAULT
	waitfanfare
	goto EventScript_BlackjackBet

EventScript_BlackjackNotEnough::
	msgbox EventScript_Text_NotEnoughCoins, MSGBOX_DEFAULT
	goto EventScript_BlackjackBet

EventScript_CasinoQuit::
	closemessage
	releaseall
	return

@ ---------------------------------------------------------------- Texas Hold'em
@ Fixed-limit Hold'em against 1 or 2 NPCs (LUCKY and ROSA, 500 chips each). Everyone antes 10,
@ bets are 10 before the turn and 20 after, up to 3 bets a round. You need 200 coins to sit down.
EventScript_Holdem::
	lockall
	message EventScript_Text_HoldemPlayers
	waitmessage
	dynmultichoice 0, 0, FALSE, 3, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_OnePlayer, EventScript_Text_TwoPlayers, EventScript_Text_CasinoQuit
	goto_if_ge VAR_RESULT, 2, EventScript_CasinoQuit
	copyvar VAR_0x8004, VAR_RESULT
	addvar VAR_0x8004, 1
	callnative Holdem_StartSession
EventScript_HoldemHand::
	callnative Holdem_StartHand
	goto_if_eq VAR_RESULT, FALSE, EventScript_HoldemNoCoins
	goto_if_eq VAR_RESULT, 2, EventScript_HoldemNoPlayers
EventScript_HoldemStep::
	callnative Holdem_Step
	copyvar VAR_0x8006, VAR_RESULT
	goto_if_eq VAR_0x8006, HOLDEM_HAND_OVER, EventScript_HoldemOver
	message gStringVar4
	waitmessage
	switch VAR_0x8006
	case HOLDEM_NEED_CHECK_OR_BET, EventScript_HoldemMenuCheck
	case HOLDEM_NEED_CALL_OR_RAISE, EventScript_HoldemMenuCall
	goto EventScript_HoldemMenuCallOnly

EventScript_HoldemMenuCheck::
	dynmultichoice 0, 0, TRUE, 3, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_Check, EventScript_Text_Bet, EventScript_Text_Fold
	goto EventScript_HoldemAct

EventScript_HoldemMenuCall::
	dynmultichoice 0, 0, TRUE, 3, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_Call, EventScript_Text_Raise, EventScript_Text_Fold
	goto EventScript_HoldemAct

EventScript_HoldemMenuCallOnly::
	dynmultichoice 0, 0, TRUE, 2, 0, DYN_MULTICHOICE_CB_NONE, EventScript_Text_Call, EventScript_Text_Fold
	goto_if_eq VAR_RESULT, 0, EventScript_HoldemAct
	setvar VAR_RESULT, HOLDEM_ACTION_FOLD
EventScript_HoldemAct::
	copyvar VAR_0x8005, VAR_RESULT
	callnative Holdem_PlayerAction
	goto EventScript_HoldemStep

EventScript_HoldemOver::
	msgbox gStringVar4, MSGBOX_DEFAULT
	callnative Casino_BufferCoins
	msgbox EventScript_Text_HoldemAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, EventScript_HoldemHand
	goto EventScript_CasinoQuit

EventScript_HoldemNoCoins::
	msgbox EventScript_Text_HoldemNoCoins, MSGBOX_DEFAULT
	goto EventScript_CasinoQuit

EventScript_HoldemNoPlayers::
	msgbox gStringVar4, MSGBOX_DEFAULT
	msgbox EventScript_Text_HoldemNoPlayers, MSGBOX_DEFAULT
	goto EventScript_CasinoQuit

@ ---------------------------------------------------------------- Texts
EventScript_Text_BlackjackBet:
	.string "BLACKJACK  Coins: {STR_VAR_1}\n"
	.string "How much do you bet?$"

EventScript_Text_Bet10:
	.string "10 coins$"

EventScript_Text_Bet50:
	.string "50 coins$"

EventScript_Text_Bet100:
	.string "100 coins$"

EventScript_Text_CasinoQuit:
	.string "Quit$"

EventScript_Text_Hit:
	.string "Hit$"

EventScript_Text_Stand:
	.string "Stand$"

EventScript_Text_Double:
	.string "Double$"

EventScript_Text_BlackjackLose:
	.string "The dealer wins this hand.$"

EventScript_Text_BlackjackPush:
	.string "A tie! Your bet comes back.$"

EventScript_Text_BlackjackWin:
	.string "You win!$"

EventScript_Text_BlackjackBlackjack:
	.string "Blackjack! It pays 3 to 2!$"

EventScript_Text_NotEnoughCoins:
	.string "You don't have enough coins.$"

EventScript_Text_HoldemPlayers:
	.string "TEXAS HOLD'EM\n"
	.string "How many players will you face?$"

EventScript_Text_OnePlayer:
	.string "1 player$"

EventScript_Text_TwoPlayers:
	.string "2 players$"

EventScript_Text_Check:
	.string "Check$"

EventScript_Text_Bet:
	.string "Bet$"

EventScript_Text_Call:
	.string "Call$"

EventScript_Text_Raise:
	.string "Raise$"

EventScript_Text_Fold:
	.string "Fold$"

EventScript_Text_HoldemAgain:
	.string "You have {STR_VAR_1} coins.\n"
	.string "Play another hand?$"

EventScript_Text_HoldemNoCoins:
	.string "You need at least 200 coins\n"
	.string "to sit at this table.$"

EventScript_Text_HoldemNoPlayers:
	.string "Nobody is left to play against.\n"
	.string "You cleaned out the table!$"
