// Shining Helix: casino card games played with Game Corner coins, for the Lumara casino.
// Blackjack (vs the dealer) and limit Texas Hold'em (vs 1 or 2 NPCs). The games run as script menus
// (data/scripts/casino.inc); this file holds the cards, rules, NPC players and texts.
#include "global.h"
#include "coins.h"
#include "event_data.h"
#include "random.h"
#include "string_util.h"
#include "casino.h"
#include "casino_internal.h"
#include "constants/casino.h"
#include "constants/characters.h"


static EWRAM_DATA u8 sDeck[NUM_CARDS] = {0};
static EWRAM_DATA u8 sDeckPos = 0;
EWRAM_DATA struct Blackjack gCasinoBlackjack = {0};
EWRAM_DATA struct Holdem gCasinoHoldem = {0};
EWRAM_DATA bool8 gCasinoTableMode = FALSE; // TRUE on the card table screen (cards are drawn, not written)
static EWRAM_DATA u8 sLineCount = 0;

static const u8 *const sRankNames[13] =
{
    COMPOUND_STRING("2"), COMPOUND_STRING("3"), COMPOUND_STRING("4"), COMPOUND_STRING("5"),
    COMPOUND_STRING("6"), COMPOUND_STRING("7"), COMPOUND_STRING("8"), COMPOUND_STRING("9"),
    COMPOUND_STRING("10"), COMPOUND_STRING("J"), COMPOUND_STRING("Q"), COMPOUND_STRING("K"),
    COMPOUND_STRING("A"),
};

// Suits: red for hearts and diamonds
static const u8 *const sSuitNames[4] =
{
    COMPOUND_STRING("S"),
    COMPOUND_STRING("{COLOR RED}H{COLOR DARK_GRAY}"),
    COMPOUND_STRING("{COLOR RED}D{COLOR DARK_GRAY}"),
    COMPOUND_STRING("C"),
};

static const u8 *const sHandNames[9] =
{
    COMPOUND_STRING("High Card"),
    COMPOUND_STRING("a Pair"),
    COMPOUND_STRING("Two Pair"),
    COMPOUND_STRING("Three of a Kind"),
    COMPOUND_STRING("a Straight"),
    COMPOUND_STRING("a Flush"),
    COMPOUND_STRING("a Full House"),
    COMPOUND_STRING("Four of a Kind"),
    COMPOUND_STRING("a Straight Flush"),
};

const u8 *const gCasinoSeatNames[MAX_SEATS] =
{
    COMPOUND_STRING("You"),
    COMPOUND_STRING("LUCKY"),
    COMPOUND_STRING("ROSA"),
};

static const u8 sText_Space[] = _(" ");
static const u8 sText_Hidden[] = _("??");

// ---------------------------------------------------------------------------
// Cards and text helpers

static void ShuffleDeck(void)
{
    u32 i;
    for (i = 0; i < NUM_CARDS; i++)
        sDeck[i] = i;
    for (i = NUM_CARDS - 1; i > 0; i--)
    {
        u32 j = Random() % (i + 1);
        u8 tmp = sDeck[i];
        sDeck[i] = sDeck[j];
        sDeck[j] = tmp;
    }
    sDeckPos = 0;
}

static u8 DrawCard(void)
{
    if (sDeckPos >= NUM_CARDS)
        ShuffleDeck();
    return sDeck[sDeckPos++];
}

static void AppendCard(u8 *dest, u8 card, bool32 withSuit)
{
    StringAppend(dest, sRankNames[CARD_RANK(card)]);
    if (withSuit)
        StringAppend(dest, sSuitNames[CARD_SUIT(card)]);
}

static void AppendNumber(u8 *dest, u32 num)
{
    u8 buffer[8];
    ConvertIntToDecimalStringN(buffer, num, STR_CONV_MODE_LEFT_ALIGN, 5);
    StringAppend(dest, buffer);
}

// Starts a new line in gStringVar4; every 2 lines start a new page.
static void StartLine(void)
{
    if (sLineCount != 0)
        StringAppend(gStringVar4, (sLineCount % 2) ? COMPOUND_STRING("\n") : COMPOUND_STRING("\p"));
    sLineCount++;
}

static void ClearLog(void)
{
    gStringVar4[0] = EOS;
    sLineCount = 0;
}

// VAR_0x8004 = coins to bet; VAR_RESULT = TRUE if you have them
void Casino_CheckCoins(void)
{
    gSpecialVar_Result = (GetCoins() >= gSpecialVar_0x8004);
}

// STR_VAR_1 = your coins
void Casino_BufferCoins(void)
{
    ConvertIntToDecimalStringN(gStringVar1, GetCoins(), STR_CONV_MODE_LEFT_ALIGN, 4);
}

// ---------------------------------------------------------------------------
// Blackjack: dealer stands on 17, blackjack pays 3:2, double down on the first two cards.

u32 Casino_BlackjackValue(const u8 *cards, u32 count)
{
    u32 i, total = 0, aces = 0;
    for (i = 0; i < count; i++)
    {
        u32 rank = CARD_RANK(cards[i]);
        if (rank == RANK_ACE)
            total += 11, aces++;
        else if (rank >= 8) // 10, J, Q, K
            total += 10;
        else
            total += rank + 2;
    }
    while (total > 21 && aces > 0)
        total -= 10, aces--;
    return total;
}

static void BufferBlackjackTable(bool32 showDealer)
{
    u32 i;

    ClearLog();
    StartLine();
    StringAppend(gStringVar4, COMPOUND_STRING("DEALER: "));
    for (i = 0; i < gCasinoBlackjack.dealerCount; i++)
    {
        if (i == 1 && !showDealer)
            StringAppend(gStringVar4, sText_Hidden);
        else
            AppendCard(gStringVar4, gCasinoBlackjack.dealer[i], FALSE);
        StringAppend(gStringVar4, sText_Space);
    }
    if (showDealer)
    {
        StringAppend(gStringVar4, COMPOUND_STRING("= "));
        AppendNumber(gStringVar4, Casino_BlackjackValue(gCasinoBlackjack.dealer, gCasinoBlackjack.dealerCount));
    }
    StartLine();
    StringAppend(gStringVar4, COMPOUND_STRING("YOU: "));
    for (i = 0; i < gCasinoBlackjack.playerCount; i++)
    {
        AppendCard(gStringVar4, gCasinoBlackjack.player[i], FALSE);
        StringAppend(gStringVar4, sText_Space);
    }
    StringAppend(gStringVar4, COMPOUND_STRING("= "));
    AppendNumber(gStringVar4, Casino_BlackjackValue(gCasinoBlackjack.player, gCasinoBlackjack.playerCount));
}

static void BlackjackPay(u32 result)
{
    switch (result)
    {
    case BJ_PUSH:
        AddCoins(gCasinoBlackjack.bet);
        break;
    case BJ_WIN:
        AddCoins(gCasinoBlackjack.bet * 2);
        break;
    case BJ_BLACKJACK:
        AddCoins(gCasinoBlackjack.bet + (gCasinoBlackjack.bet * 3) / 2);
        break;
    }
}

// Dealer plays, result is decided and paid.
static u32 BlackjackFinish(void)
{
    u32 player = Casino_BlackjackValue(gCasinoBlackjack.player, gCasinoBlackjack.playerCount);
    u32 dealer, result;

    if (player > 21)
    {
        result = BJ_LOSE;
    }
    else
    {
        while (Casino_BlackjackValue(gCasinoBlackjack.dealer, gCasinoBlackjack.dealerCount) < 17 && gCasinoBlackjack.dealerCount < ARRAY_COUNT(gCasinoBlackjack.dealer))
            gCasinoBlackjack.dealer[gCasinoBlackjack.dealerCount++] = DrawCard();
        dealer = Casino_BlackjackValue(gCasinoBlackjack.dealer, gCasinoBlackjack.dealerCount);
        if (dealer > 21 || player > dealer)
            result = BJ_WIN;
        else if (player == dealer)
            result = BJ_PUSH;
        else
            result = BJ_LOSE;
    }
    BlackjackPay(result);
    BufferBlackjackTable(TRUE);
    return result;
}

// VAR_0x8004 = bet (already checked). Deals a new hand. VAR_RESULT = BJ_CONTINUE or a final result.
// gStringVar4 = the table.
void Blackjack_Deal(void)
{
    bool32 playerBJ, dealerBJ;

    ShuffleDeck();
    gCasinoBlackjack.bet = gSpecialVar_0x8004;
    RemoveCoins(gCasinoBlackjack.bet);
    gCasinoBlackjack.playerCount = 0;
    gCasinoBlackjack.dealerCount = 0;
    gCasinoBlackjack.player[gCasinoBlackjack.playerCount++] = DrawCard();
    gCasinoBlackjack.dealer[gCasinoBlackjack.dealerCount++] = DrawCard();
    gCasinoBlackjack.player[gCasinoBlackjack.playerCount++] = DrawCard();
    gCasinoBlackjack.dealer[gCasinoBlackjack.dealerCount++] = DrawCard();

    playerBJ = (Casino_BlackjackValue(gCasinoBlackjack.player, 2) == 21);
    dealerBJ = (Casino_BlackjackValue(gCasinoBlackjack.dealer, 2) == 21);
    if (playerBJ || dealerBJ)
    {
        u32 result = (playerBJ && dealerBJ) ? BJ_PUSH : (playerBJ ? BJ_BLACKJACK : BJ_LOSE);
        BlackjackPay(result);
        BufferBlackjackTable(TRUE);
        gSpecialVar_Result = result;
        return;
    }
    BufferBlackjackTable(FALSE);
    gSpecialVar_Result = BJ_CONTINUE;
}

// VAR_0x8005 = BJ_ACTION_*. VAR_RESULT = BJ_CONTINUE or a final result. gStringVar4 = the table.
void Blackjack_Act(void)
{
    switch (gSpecialVar_0x8005)
    {
    case BJ_ACTION_HIT:
        if (gCasinoBlackjack.playerCount < ARRAY_COUNT(gCasinoBlackjack.player))
            gCasinoBlackjack.player[gCasinoBlackjack.playerCount++] = DrawCard();
        if (Casino_BlackjackValue(gCasinoBlackjack.player, gCasinoBlackjack.playerCount) >= 21)
        {
            gSpecialVar_Result = BlackjackFinish();
            return;
        }
        BufferBlackjackTable(FALSE);
        gSpecialVar_Result = BJ_CONTINUE;
        return;
    case BJ_ACTION_DOUBLE:
        if (gCasinoBlackjack.playerCount == 2 && GetCoins() >= gCasinoBlackjack.bet)
        {
            RemoveCoins(gCasinoBlackjack.bet);
            gCasinoBlackjack.bet *= 2;
            gCasinoBlackjack.player[gCasinoBlackjack.playerCount++] = DrawCard();
        }
        // fallthrough: you stand after doubling
    case BJ_ACTION_STAND:
    default:
        gSpecialVar_Result = BlackjackFinish();
        return;
    }
}

// VAR_RESULT = TRUE if you can double down now
void Blackjack_CanDouble(void)
{
    gSpecialVar_Result = (gCasinoBlackjack.playerCount == 2 && GetCoins() >= gCasinoBlackjack.bet);
}

// ---------------------------------------------------------------------------
// Poker hand evaluation: a score where a bigger number is a better hand.

static u32 ScoreFiveCards(const u8 *cards)
{
    u8 counts[13] = {0};
    u8 order[5];
    u32 i, j, n = 0, category, score;
    bool32 flush = TRUE, straight = FALSE;
    u32 straightHigh = 0;

    for (i = 0; i < 5; i++)
    {
        counts[CARD_RANK(cards[i])]++;
        if (CARD_SUIT(cards[i]) != CARD_SUIT(cards[0]))
            flush = FALSE;
    }

    // straight check (A-2-3-4-5 counts too)
    for (i = RANK_ACE; i >= 4; i--)
    {
        if (counts[i] && counts[i - 1] && counts[i - 2] && counts[i - 3] && counts[i - 4])
        {
            straight = TRUE;
            straightHigh = i;
            break;
        }
    }
    if (!straight && counts[RANK_ACE] && counts[0] && counts[1] && counts[2] && counts[3])
    {
        straight = TRUE;
        straightHigh = 3; // the five
    }

    // ranks ordered by how many there are, then by rank
    for (j = 4; j >= 1; j--)
    {
        for (i = RANK_ACE + 1; i-- > 0;)
        {
            if (counts[i] == j)
                order[n++] = i;
        }
    }

    if (straight && flush)
        category = 8;
    else if (counts[order[0]] == 4)
        category = 7;
    else if (counts[order[0]] == 3 && n >= 2 && counts[order[1]] == 2)
        category = 6;
    else if (flush)
        category = 5;
    else if (straight)
        category = 4;
    else if (counts[order[0]] == 3)
        category = 3;
    else if (counts[order[0]] == 2 && n >= 2 && counts[order[1]] == 2)
        category = 2;
    else if (counts[order[0]] == 2)
        category = 1;
    else
        category = 0;

    score = category << 20;
    if (category == 8 || category == 4)
    {
        score |= straightHigh << 16;
    }
    else
    {
        for (i = 0; i < n && i < 5; i++)
            score |= order[i] << (16 - i * 4);
    }
    return score;
}

static u32 BestHandScore(const u8 *cards, u32 count)
{
    u8 pick[5];
    u32 a, b, c, d, e, best = 0;

    if (count < 5)
        return 0;
    for (a = 0; a < count; a++)
    for (b = a + 1; b < count; b++)
    for (c = b + 1; c < count; c++)
    for (d = c + 1; d < count; d++)
    for (e = d + 1; e < count; e++)
    {
        u32 score;
        pick[0] = cards[a]; pick[1] = cards[b]; pick[2] = cards[c]; pick[3] = cards[d]; pick[4] = cards[e];
        score = ScoreFiveCards(pick);
        if (score > best)
            best = score;
    }
    return best;
}

static u32 SeatHandScore(u32 seat)
{
    u8 cards[7];
    u32 i, n = 0;

    cards[n++] = gCasinoHoldem.hole[seat][0];
    cards[n++] = gCasinoHoldem.hole[seat][1];
    for (i = 0; i < gCasinoHoldem.boardCount; i++)
        cards[n++] = gCasinoHoldem.board[i];
    return BestHandScore(cards, n);
}

// ---------------------------------------------------------------------------
// Texas Hold'em (fixed-limit): everyone antes, then four betting rounds. You act first each round.

static u32 BetSize(void)
{
    return (gCasinoHoldem.street <= STREET_FLOP) ? HOLDEM_SMALL_BET : HOLDEM_BIG_BET;
}

static void Pay(u32 seat, u32 amount)
{
    if (seat == 0)
        RemoveCoins(amount);
    else
        gCasinoHoldem.stack[seat] -= amount;
    gCasinoHoldem.pot += amount;
    gCasinoHoldem.roundBet[seat] += amount;
}

static u32 SeatsInHand(void)
{
    u32 i, count = 0;
    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        if (gCasinoHoldem.seated[i] && !gCasinoHoldem.folded[i])
            count++;
    }
    return count;
}

static bool32 RoundComplete(void)
{
    u32 i;
    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        if (!gCasinoHoldem.seated[i] || gCasinoHoldem.folded[i])
            continue;
        if (!gCasinoHoldem.acted[i] || gCasinoHoldem.roundBet[i] != gCasinoHoldem.currentBet)
            return FALSE;
    }
    return TRUE;
}

static void AppendBoard(u8 *dest)
{
    u32 i;
    if (gCasinoHoldem.boardCount == 0)
    {
        StringAppend(dest, COMPOUND_STRING("-"));
        return;
    }
    for (i = 0; i < gCasinoHoldem.boardCount; i++)
    {
        AppendCard(dest, gCasinoHoldem.board[i], TRUE);
        StringAppend(dest, sText_Space);
    }
}

static void LogSeatAction(u32 seat, const u8 *action)
{
    StartLine();
    StringAppend(gStringVar4, gCasinoSeatNames[seat]);
    StringAppend(gStringVar4, action);
}

static void DoBetOrRaise(u32 seat)
{
    bool32 isRaise = (gCasinoHoldem.currentBet > 0);
    u32 i;

    gCasinoHoldem.currentBet += BetSize();
    Pay(seat, gCasinoHoldem.currentBet - gCasinoHoldem.roundBet[seat]);
    gCasinoHoldem.raises++;
    for (i = 0; i < gCasinoHoldem.numSeats; i++)
        gCasinoHoldem.acted[i] = FALSE;
    gCasinoHoldem.acted[seat] = TRUE;
    LogSeatAction(seat, isRaise ? COMPOUND_STRING(" raised.") : COMPOUND_STRING(" bet."));
}

static void DoCheckOrCall(u32 seat)
{
    u32 toCall = gCasinoHoldem.currentBet - gCasinoHoldem.roundBet[seat];
    if (toCall > 0)
    {
        Pay(seat, toCall);
        LogSeatAction(seat, COMPOUND_STRING(" called."));
    }
    else
    {
        LogSeatAction(seat, COMPOUND_STRING(" checked."));
    }
    gCasinoHoldem.acted[seat] = TRUE;
}

static void DoFold(u32 seat)
{
    gCasinoHoldem.folded[seat] = TRUE;
    gCasinoHoldem.acted[seat] = TRUE;
    LogSeatAction(seat, COMPOUND_STRING(" folded."));
}

// How good an NPC thinks its hand is, 0 to 100
static u32 NpcHandStrength(u32 seat)
{
    u32 r1 = CARD_RANK(gCasinoHoldem.hole[seat][0]);
    u32 r2 = CARD_RANK(gCasinoHoldem.hole[seat][1]);

    if (gCasinoHoldem.street == STREET_PREFLOP)
    {
        u32 strength;
        if (r1 == r2)
            return 55 + r1 * 3; // pairs: 55 (twos) to 91 (aces)
        strength = (r1 + r2) * 2 + (max(r1, r2) == RANK_ACE ? 10 : 0);
        if (CARD_SUIT(gCasinoHoldem.hole[seat][0]) == CARD_SUIT(gCasinoHoldem.hole[seat][1]))
            strength += 6;
        if (r1 == r2 + 1 || r2 == r1 + 1)
            strength += 4;
        return min(strength, 70);
    }
    else
    {
        static const u8 sCategoryStrength[9] = {15, 45, 65, 75, 82, 86, 92, 97, 100};
        u32 score = SeatHandScore(seat);
        u32 category = score >> 20;
        u32 topRank = (score >> 16) & 0xF;
        return min(sCategoryStrength[category] + topRank / 2, 100);
    }
}

static void NpcAct(u32 seat)
{
    u32 strength = NpcHandStrength(seat);
    u32 roll = Random() % 100;
    bool32 canRaise = (gCasinoHoldem.raises < HOLDEM_MAX_RAISES);
    u32 toCall = gCasinoHoldem.currentBet - gCasinoHoldem.roundBet[seat];

    if (toCall == 0)
    {
        if (canRaise && (strength >= 62 || roll < 8))
            DoBetOrRaise(seat);
        else
            DoCheckOrCall(seat);
    }
    else
    {
        u32 callLine = (gCasinoHoldem.street == STREET_PREFLOP) ? 25 : 40;
        if (canRaise && strength >= 78 && roll < 70)
            DoBetOrRaise(seat);
        else if (strength >= callLine || roll < 15)
            DoCheckOrCall(seat);
        else
            DoFold(seat);
    }
}

static void AwardPot(void)
{
    u32 i, best = 0, winners = 0, share, leftover;
    u32 scores[MAX_SEATS] = {0};
    bool32 showdown = (SeatsInHand() > 1);

    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        if (!gCasinoHoldem.seated[i] || gCasinoHoldem.folded[i])
            continue;
        scores[i] = showdown ? SeatHandScore(i) : 1;
        if (scores[i] > best)
            best = scores[i];
    }
    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        if (gCasinoHoldem.seated[i] && !gCasinoHoldem.folded[i] && scores[i] == best)
            winners++;
    }

    if (showdown)
    {
        if (!gCasinoTableMode)
        {
            StartLine();
            StringAppend(gStringVar4, COMPOUND_STRING("Board: "));
            AppendBoard(gStringVar4);
        }
        for (i = 0; i < gCasinoHoldem.numSeats; i++)
        {
            if (!gCasinoHoldem.seated[i] || gCasinoHoldem.folded[i])
                continue;
            StartLine();
            StringAppend(gStringVar4, gCasinoSeatNames[i]);
            StringAppend(gStringVar4, COMPOUND_STRING(": "));
            if (!gCasinoTableMode)
            {
                AppendCard(gStringVar4, gCasinoHoldem.hole[i][0], TRUE);
                StringAppend(gStringVar4, sText_Space);
                AppendCard(gStringVar4, gCasinoHoldem.hole[i][1], TRUE);
                StringAppend(gStringVar4, COMPOUND_STRING(", "));
            }
            StringAppend(gStringVar4, sHandNames[scores[i] >> 20]);
        }
    }

    share = gCasinoHoldem.pot / winners;
    leftover = gCasinoHoldem.pot - share * winners;
    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        if (!gCasinoHoldem.seated[i] || gCasinoHoldem.folded[i] || scores[i] != best)
            continue;
        if (i == 0)
            AddCoins(share + leftover);
        else
            gCasinoHoldem.stack[i] += share + leftover;
        leftover = 0;
        StartLine();
        StringAppend(gStringVar4, gCasinoSeatNames[i]);
        StringAppend(gStringVar4, (winners > 1) ? COMPOUND_STRING(" split the pot: ") : COMPOUND_STRING(" won the pot: "));
        AppendNumber(gStringVar4, share);
        StringAppend(gStringVar4, COMPOUND_STRING(" coins!"));
    }
    gCasinoHoldem.pot = 0;
    gCasinoHoldem.handOver = TRUE;
}

static void NextStreet(void)
{
    u32 i;

    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        gCasinoHoldem.roundBet[i] = 0;
        gCasinoHoldem.acted[i] = FALSE;
    }
    gCasinoHoldem.currentBet = 0;
    gCasinoHoldem.raises = 0;
    gCasinoHoldem.toAct = 0;
    gCasinoHoldem.street++;

    switch (gCasinoHoldem.street)
    {
    case STREET_FLOP:
        gCasinoHoldem.board[gCasinoHoldem.boardCount++] = DrawCard();
        gCasinoHoldem.board[gCasinoHoldem.boardCount++] = DrawCard();
        gCasinoHoldem.board[gCasinoHoldem.boardCount++] = DrawCard();
        StartLine();
        StringAppend(gStringVar4, COMPOUND_STRING("The flop is dealt."));
        break;
    case STREET_TURN:
    case STREET_RIVER:
        gCasinoHoldem.board[gCasinoHoldem.boardCount++] = DrawCard();
        StartLine();
        StringAppend(gStringVar4, (gCasinoHoldem.street == STREET_TURN) ? COMPOUND_STRING("The turn is dealt.") : COMPOUND_STRING("The river is dealt."));
        break;
    default:
        AwardPot();
        break;
    }
}

static void BufferPlayerTurn(void)
{
    u32 toCall = gCasinoHoldem.currentBet - gCasinoHoldem.roundBet[0];

    if (gCasinoTableMode) // the table screen shows the cards and the pot itself
        return;

    StartLine();
    StringAppend(gStringVar4, COMPOUND_STRING("Board: "));
    AppendBoard(gStringVar4);
    StartLine();
    StringAppend(gStringVar4, COMPOUND_STRING("You: "));
    AppendCard(gStringVar4, gCasinoHoldem.hole[0][0], TRUE);
    StringAppend(gStringVar4, sText_Space);
    AppendCard(gStringVar4, gCasinoHoldem.hole[0][1], TRUE);
    StringAppend(gStringVar4, COMPOUND_STRING("  Pot "));
    AppendNumber(gStringVar4, gCasinoHoldem.pot);
    if (toCall > 0)
    {
        StringAppend(gStringVar4, COMPOUND_STRING("  Call "));
        AppendNumber(gStringVar4, toCall);
    }
}

// VAR_0x8004 = number of NPCs (1 or 2). Seats the NPCs with fresh chips.
void Holdem_StartSession(void)
{
    u32 i;

    gCasinoHoldem.numSeats = 1 + ((gSpecialVar_0x8004 >= 2) ? 2 : 1);
    for (i = 0; i < MAX_SEATS; i++)
    {
        gCasinoHoldem.seated[i] = (i < gCasinoHoldem.numSeats);
        gCasinoHoldem.stack[i] = HOLDEM_NPC_STACK;
    }
}

// Starts a hand. VAR_RESULT = TRUE, or FALSE if you have under 200 coins, or 2 if every NPC has left.
// gStringVar4 = anyone leaving the table.
void Holdem_StartHand(void)
{
    u32 i, players = 1;

    ClearLog();
    if (GetCoins() < HOLDEM_MIN_STACK)
    {
        gSpecialVar_Result = FALSE;
        return;
    }
    for (i = 1; i < gCasinoHoldem.numSeats; i++)
    {
        if (gCasinoHoldem.seated[i] && gCasinoHoldem.stack[i] < HOLDEM_MIN_STACK)
        {
            gCasinoHoldem.seated[i] = FALSE;
            LogSeatAction(i, COMPOUND_STRING(" is out of chips and left."));
        }
        if (gCasinoHoldem.seated[i])
            players++;
    }
    if (players < 2)
    {
        gSpecialVar_Result = 2; // nobody left to play against (gStringVar4 says who left)
        return;
    }

    ShuffleDeck();
    gCasinoHoldem.pot = 0;
    gCasinoHoldem.boardCount = 0;
    gCasinoHoldem.street = STREET_PREFLOP;
    gCasinoHoldem.currentBet = 0;
    gCasinoHoldem.raises = 0;
    gCasinoHoldem.toAct = 0;
    gCasinoHoldem.handOver = FALSE;
    for (i = 0; i < gCasinoHoldem.numSeats; i++)
    {
        gCasinoHoldem.folded[i] = !gCasinoHoldem.seated[i];
        gCasinoHoldem.acted[i] = FALSE;
        gCasinoHoldem.roundBet[i] = 0;
        if (gCasinoHoldem.seated[i])
        {
            gCasinoHoldem.hole[i][0] = DrawCard();
            gCasinoHoldem.hole[i][1] = DrawCard();
            Pay(i, HOLDEM_ANTE);
            gCasinoHoldem.roundBet[i] = 0; // the ante isn't part of the betting round
        }
    }
    StartLine();
    StringAppend(gStringVar4, COMPOUND_STRING("Everyone puts in "));
    AppendNumber(gStringVar4, HOLDEM_ANTE);
    StringAppend(gStringVar4, COMPOUND_STRING(" coins."));
    gSpecialVar_Result = TRUE;
}

// Runs the NPCs until it's your turn or the hand is over.
// VAR_RESULT = HOLDEM_NEED_* or HOLDEM_HAND_OVER. gStringVar4 = what happened.
void Holdem_Step(void)
{
    while (TRUE)
    {
        u32 seat;

        if (gCasinoHoldem.handOver)
        {
            gSpecialVar_Result = HOLDEM_HAND_OVER;
            return;
        }
        if (SeatsInHand() <= 1)
        {
            AwardPot();
            continue;
        }
        if (RoundComplete())
        {
            NextStreet();
            continue;
        }

        seat = gCasinoHoldem.toAct;
        gCasinoHoldem.toAct = (gCasinoHoldem.toAct + 1) % gCasinoHoldem.numSeats;
        if (!gCasinoHoldem.seated[seat] || gCasinoHoldem.folded[seat])
            continue;
        if (gCasinoHoldem.acted[seat] && gCasinoHoldem.roundBet[seat] == gCasinoHoldem.currentBet)
            continue;

        if (seat == 0)
        {
            gCasinoHoldem.toAct = 0; // wait here for your choice
            BufferPlayerTurn();
            if (gCasinoHoldem.currentBet == gCasinoHoldem.roundBet[0])
                gSpecialVar_Result = HOLDEM_NEED_CHECK_OR_BET;
            else if (gCasinoHoldem.raises < HOLDEM_MAX_RAISES)
                gSpecialVar_Result = HOLDEM_NEED_CALL_OR_RAISE;
            else
                gSpecialVar_Result = HOLDEM_NEED_CALL_ONLY;
            return;
        }
        NpcAct(seat);
    }
}

// VAR_0x8005 = HOLDEM_ACTION_*. Clears the log for the next Holdem_Step.
void Holdem_PlayerAction(void)
{
    ClearLog();
    switch (gSpecialVar_0x8005)
    {
    case HOLDEM_ACTION_BET_RAISE:
        if (gCasinoHoldem.raises < HOLDEM_MAX_RAISES)
        {
            DoBetOrRaise(0);
            break;
        }
        // fallthrough: call when raises are capped
    case HOLDEM_ACTION_CHECK_CALL:
        DoCheckOrCall(0);
        break;
    case HOLDEM_ACTION_FOLD:
    default:
        DoFold(0);
        break;
    }
    gCasinoHoldem.toAct = 1;
}
