// Shining Helix: small helpers for the main story scripts (data/scripts/story_capture.inc).
#include "global.h"
#include "caps.h"
#include "event_data.h"
#include "mail.h"
#include "malloc.h"
#include "overworld.h"
#include "palette.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "sprite.h"
#include "constants/event_objects.h"
#include "constants/items.h"

// Takes the Pokemon in party slot VAR_0x8004 away for good. VAR_RESULT = its held item, or ITEM_NONE.
// Never the last one and never an egg (the elevator and the scene check that, too).
void Script_SH_LoseChosenMon(void)
{
    u32 slot = gSpecialVar_0x8004;
    struct Pokemon *mon;

    gSpecialVar_Result = ITEM_NONE;
    if (slot >= PARTY_SIZE || CountPartyNonEggMons() < 2)
        return;
    mon = &gParties[B_TRAINER_PLAYER][slot];
    if (GetMonData(mon, MON_DATA_SPECIES) == SPECIES_NONE || GetMonData(mon, MON_DATA_IS_EGG))
        return;
    if (MonHasMail(mon))
        TakeMailFromMon(mon); // frees the letter's place in the save
    gSpecialVar_Result = GetMonData(mon, MON_DATA_HELD_ITEM);
    ZeroMonData(mon);
    CompactPartySlots();
    CalculatePlayerPartyCount();
}

// VAR_OBJ_GFX_ID_0 = walking picture of the Pokemon in party slot VAR_0x8004 (its own colors, too).
void Script_SH_SetChosenMonGfx(void)
{
    struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004 < PARTY_SIZE ? gSpecialVar_0x8004 : 0];
    u32 gfx = GetMonData(mon, MON_DATA_SPECIES) + OBJ_EVENT_MON;

    if (IsMonShiny(mon))
        gfx += OBJ_EVENT_MON_SHINY;
    if (GetMonGender(mon) == MON_FEMALE)
        gfx += OBJ_EVENT_MON_FEMALE;
    VarSet(VAR_OBJ_GFX_ID_0, gfx);
}

// VAR_0x8000 = level of Shadow Lugia in battle: 2 above your level cap, or your strongest Pokemon's level if that is higher.
// VAR_0x8001 = your level cap (what you get after the battle). VAR_0x8002 = 3 below the cap (the friend from the cells).
void Script_SH_SetLevels(void)
{
    u32 i, losses, cap = GetCurrentLevelCap(), boss;

    if (cap > MAX_LEVEL)
        cap = MAX_LEVEL;
    boss = cap + 2;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(mon, MON_DATA_IS_EGG))
            boss = max(boss, GetMonData(mon, MON_DATA_LEVEL));
    }
    // Nobody can train or shop on Magmaw: from the second loss on the boss gets 3 levels weaker each time.
    losses = VarGet(VAR_SH_LOSSES);
    if (losses >= 2)
        boss -= min(boss - 20, (losses - 1) * 3);
    gSpecialVar_0x8000 = min(boss, MAX_LEVEL);
    gSpecialVar_0x8001 = cap;
    gSpecialVar_0x8002 = cap - 3;
}

// A white flash in the rain: fading out makes the darker rain colors the new normal colors, so every flash would leave
// the map darker for good. Keep the real colors before the fade and put them back while the screen is white.
struct KeptColors
{
    u16 colors[PLTT_BUFFER_SIZE];
    u16 tags[16];
};
static EWRAM_DATA struct KeptColors *sKept = NULL;

void Script_SH_KeepColors(void)
{
    u32 i;

    sKept = Alloc(sizeof(*sKept));
    if (sKept == NULL)
        return;
    CpuCopy16(gPlttBufferUnfaded, sKept->colors, sizeof(sKept->colors));
    for (i = 0; i < 16; i++)
        sKept->tags[i] = GetSpritePaletteTagByPaletteNum(i);
}

void Script_SH_RestoreColors(void)
{
    u32 i;

    if (sKept == NULL)
        return;
    CpuCopy16(sKept->colors, gPlttBufferUnfaded, BG_PLTT_SIZE);
    for (i = 0; i < 16; i++) // people who came or went in the meantime have fresh colors already
    {
        if (sKept->tags[i] == GetSpritePaletteTagByPaletteNum(i))
            CpuCopy16(&sKept->colors[OBJ_PLTT_ID(i)], &gPlttBufferUnfaded[OBJ_PLTT_ID(i)], PLTT_SIZE_4BPP);
    }
    TRY_FREE_AND_SET_NULL(sKept);
}

// "The sun comes out", "Good morning": these scenes play by day, whatever the real clock says. The next warp ends it.
void Script_SH_Daytime(void)
{
    SetTimeOfDay(11);
}
