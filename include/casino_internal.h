#ifndef GUARD_CASINO_INTERNAL_H
#define GUARD_CASINO_INTERNAL_H

// Shining Helix casino: game state shared by the rules (src/casino.c) and the card table screen
// (src/casino_table.c).

#define NUM_CARDS 52
#define CARD_RANK(c) ((c) % 13) // 0 = 2 ... 8 = 10, 9 = J, 10 = Q, 11 = K, 12 = A
#define CARD_SUIT(c) ((c) / 13) // 0 = spades, 1 = hearts, 2 = diamonds, 3 = clubs
#define RANK_ACE 12

#define MAX_SEATS 3 // seat 0 is the player
#define HOLDEM_MAX_RAISES 3
#define HOLDEM_MIN_STACK 200 // the most one hand can cost, so nobody has to go all-in

enum { STREET_PREFLOP, STREET_FLOP, STREET_TURN, STREET_RIVER, STREET_SHOWDOWN };

struct Blackjack
{
    u8 player[12];
    u8 dealer[12];
    u8 playerCount;
    u8 dealerCount;
    u16 bet;
};

struct Holdem
{
    u8 hole[MAX_SEATS][2];
    u8 board[5];
    u8 boardCount;
    u8 numSeats;
    bool8 seated[MAX_SEATS];
    bool8 folded[MAX_SEATS];
    bool8 acted[MAX_SEATS];
    u16 stack[MAX_SEATS]; // NPC chips (the player uses coins)
    u16 roundBet[MAX_SEATS];
    u16 currentBet;
    u16 pot;
    u8 raises;
    u8 street;
    u8 toAct;
    bool8 handOver;
};

extern struct Blackjack gCasinoBlackjack;
extern struct Holdem gCasinoHoldem;
extern bool8 gCasinoTableMode;
extern const u8 *const gCasinoSeatNames[MAX_SEATS];

u32 Casino_BlackjackValue(const u8 *cards, u32 count);

#endif // GUARD_CASINO_INTERNAL_H
