#ifndef GUARD_CASINO_H
#define GUARD_CASINO_H

// Shining Helix casino card games (script natives, see data/scripts/casino.inc)
void Casino_CheckCoins(void);
void Casino_BufferCoins(void);
void Blackjack_Deal(void);
void Blackjack_Act(void);
void Blackjack_CanDouble(void);
void Holdem_StartSession(void);
void Holdem_StartHand(void);
void Holdem_Step(void);
void Holdem_PlayerAction(void);

// The full-screen card table (src/casino_table.c), started with special PlayBlackjackTable / PlayHoldemTable
void PlayBlackjackTable(void);
void PlayHoldemTable(void);

#endif // GUARD_CASINO_H
