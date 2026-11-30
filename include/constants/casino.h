#ifndef GUARD_CONSTANTS_CASINO_H
#define GUARD_CONSTANTS_CASINO_H

// Shining Helix casino card games (blackjack and Texas Hold'em), played with Game Corner coins.

// Blackjack results (VAR_RESULT after Blackjack_Deal / Blackjack_Hit / Blackjack_Finish)
#define BJ_CONTINUE   0 // the player decides: hit, stand or double
#define BJ_LOSE       1
#define BJ_PUSH       2
#define BJ_WIN        3
#define BJ_BLACKJACK  4

// Blackjack player actions (VAR_0x8005)
#define BJ_ACTION_HIT     0
#define BJ_ACTION_STAND   1
#define BJ_ACTION_DOUBLE  2

// Hold'em: what the game needs next (VAR_RESULT after Holdem_Step)
#define HOLDEM_NEED_CHECK_OR_BET    0 // nobody has bet: Check, Bet or Fold
#define HOLDEM_NEED_CALL_OR_RAISE   1 // facing a bet: Call, Raise or Fold
#define HOLDEM_NEED_CALL_ONLY       2 // facing a bet, raises are capped: Call or Fold
#define HOLDEM_HAND_OVER            3

// Hold'em player actions (VAR_0x8005)
#define HOLDEM_ACTION_CHECK_CALL  0
#define HOLDEM_ACTION_BET_RAISE   1
#define HOLDEM_ACTION_FOLD        2

#define HOLDEM_ANTE        10
#define HOLDEM_SMALL_BET   10 // pre-flop and flop
#define HOLDEM_BIG_BET     20 // turn and river
#define HOLDEM_NPC_STACK   500

#endif // GUARD_CONSTANTS_CASINO_H
