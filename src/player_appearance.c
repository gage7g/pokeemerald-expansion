// Shining Helix: character customization. Five outfits per gender (the Red/Leaf look, the
// Brendan/May look, Islander, Explorer and Night runner), 8 skin tones, 16 hair colors and 16 colors each for the main and accent clothing.
// The player's overworld palettes are rebuilt in RAM from the save's choices whenever they load.
#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_weather.h"
#include "list_menu.h"
#include "malloc.h"
#include "palette.h"
#include "player_appearance.h"
#include "script_menu.h"
#include "sprite.h"
#include "string_util.h"
#include "constants/event_objects.h"
#include "constants/script_menu.h"

#include "data/player_appearance.h"

extern const u16 gObjectEventPal_PlayerFrlg[];
extern const u16 gObjectEventPal_Brendan[];
extern const u16 gObjectEventPal_May[];
extern const u16 gObjectEventPal_IslanderM[];
extern const u16 gObjectEventPal_IslanderF[];
extern const u16 gObjectEventPal_ExplorerM[];
extern const u16 gObjectEventPal_ExplorerF[];
extern const u16 gObjectEventPal_RunnerM[];
extern const u16 gObjectEventPal_RunnerF[];

EWRAM_DATA u16 gPlayerLookPal_Red[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_Green[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_Brendan[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_May[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_IslanderM[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_IslanderF[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_ExplorerM[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_ExplorerF[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_RunnerM[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_RunnerF[16] = {0};

static const u16 sPlayerLookTags[] =
{
    OBJ_EVENT_PAL_TAG_PLAYER_RED,
    OBJ_EVENT_PAL_TAG_PLAYER_GREEN,
    OBJ_EVENT_PAL_TAG_BRENDAN,
    OBJ_EVENT_PAL_TAG_MAY,
    OBJ_EVENT_PAL_TAG_ISLANDER_M,
    OBJ_EVENT_PAL_TAG_ISLANDER_F,
    OBJ_EVENT_PAL_TAG_EXPLORER_M,
    OBJ_EVENT_PAL_TAG_EXPLORER_F,
    OBJ_EVENT_PAL_TAG_RUNNER_M,
    OBJ_EVENT_PAL_TAG_RUNNER_F,
};

static const u8 *const sPlayerOutfitNames[PLAYER_OUTFIT_COUNT] =
{
    COMPOUND_STRING("Classic"),
    COMPOUND_STRING("Traveler"),
    COMPOUND_STRING("Islander"),
    COMPOUND_STRING("Explorer"),
    COMPOUND_STRING("Night runner"),
};

static const u8 sText_Slash[] = _(" / ");

bool32 IsPlayerLookPaletteTag(u16 tag)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sPlayerLookTags); i++)
    {
        if (sPlayerLookTags[i] == tag)
            return TRUE;
    }
    return FALSE;
}

static void BuildPalette(u16 *dest, const u16 *base, enum PlayerLookVariant variant)
{
    const struct PlayerLookSlots *look = &sPlayerLookSlots[variant];
    u32 tone = gSaveBlock2Ptr->playerSkinTone;
    u32 mainColor = gSaveBlock2Ptr->playerMainColor;
    u32 accentColor = gSaveBlock2Ptr->playerAccentColor;
    u32 hairColor = gSaveBlock2Ptr->playerHairColor;
    u32 i;

    if (tone >= PLAYER_SKIN_TONE_COUNT)
        tone = 0;
    if (mainColor >= PLAYER_CLOTHES_COLOR_COUNT)
        mainColor = 0;
    if (accentColor >= PLAYER_CLOTHES_COLOR_COUNT)
        accentColor = 0;
    if (hairColor >= PLAYER_HAIR_COLOR_COUNT)
        hairColor = 0;

    CpuCopy16(base, dest, 16 * sizeof(u16));
    for (i = 0; i < PLAYER_LOOK_MAX_SLOTS; i++)
    {
        if (look->skin[i] != 0)
            dest[look->skin[i]] = look->skinColors[tone][i];
        if (look->main[i] != 0)
            dest[look->main[i]] = look->mainColors[mainColor][i];
        if (look->accent[i] != 0)
            dest[look->accent[i]] = look->accentColors[accentColor][i];
        // last: some sprites share a dark shade between the hair and the outline of the face
        if (look->hair[i] != 0 && hairColor != 0)
            dest[look->hair[i]] = look->hairColors[hairColor][i];
    }
}

void PlayerAppearance_RefreshPalettes(void)
{
    BuildPalette(gPlayerLookPal_Red, gObjectEventPal_PlayerFrlg, PLAYER_LOOK_FRLG_MALE);
    BuildPalette(gPlayerLookPal_Green, gObjectEventPal_PlayerFrlg, PLAYER_LOOK_FRLG_FEMALE);
    BuildPalette(gPlayerLookPal_Brendan, gObjectEventPal_Brendan, PLAYER_LOOK_RSE_MALE);
    BuildPalette(gPlayerLookPal_May, gObjectEventPal_May, PLAYER_LOOK_RSE_FEMALE);
    BuildPalette(gPlayerLookPal_IslanderM, gObjectEventPal_IslanderM, PLAYER_LOOK_ISLANDER_M);
    BuildPalette(gPlayerLookPal_IslanderF, gObjectEventPal_IslanderF, PLAYER_LOOK_ISLANDER_F);
    BuildPalette(gPlayerLookPal_ExplorerM, gObjectEventPal_ExplorerM, PLAYER_LOOK_EXPLORER_M);
    BuildPalette(gPlayerLookPal_ExplorerF, gObjectEventPal_ExplorerF, PLAYER_LOOK_EXPLORER_F);
    BuildPalette(gPlayerLookPal_RunnerM, gObjectEventPal_RunnerM, PLAYER_LOOK_RUNNER_M);
    BuildPalette(gPlayerLookPal_RunnerF, gObjectEventPal_RunnerF, PLAYER_LOOK_RUNNER_F);
}

static void ApplyColors(void)
{
    static u16 *const sBuffers[] =
    {
        gPlayerLookPal_Red, gPlayerLookPal_Green, gPlayerLookPal_Brendan, gPlayerLookPal_May,
        gPlayerLookPal_IslanderM,
        gPlayerLookPal_IslanderF,
        gPlayerLookPal_ExplorerM,
        gPlayerLookPal_ExplorerF,
        gPlayerLookPal_RunnerM,
        gPlayerLookPal_RunnerF,
    };
    u32 i;

    PlayerAppearance_RefreshPalettes();
    for (i = 0; i < ARRAY_COUNT(sPlayerLookTags); i++)
    {
        u8 slot = IndexOfSpritePaletteTag(sPlayerLookTags[i]);
        if (slot != 0xFF)
        {
            LoadPalette(sBuffers[i], OBJ_PLTT_ID(slot), PLTT_SIZE_4BPP);
            UpdateSpritePaletteWithWeather(slot, FALSE);
        }
    }
}

// Applies the save's choices to the player on screen right away (colors and outfit).
void PlayerAppearance_ApplyNow(void)
{
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];

    ApplyColors();
    ObjectEventSetGraphicsId(player, GetPlayerAvatarGraphicsIdByCurrentState());
    ObjectEventTurn(player, player->facingDirection);
}

// The names and number of choices of a part of the look
static const u8 *const *GetChoiceNames(enum PlayerLookPart part, u32 *count)
{
    switch (part)
    {
    case PLAYER_LOOK_PART_OUTFIT:
        *count = PLAYER_OUTFIT_COUNT;
        return sPlayerOutfitNames;
    case PLAYER_LOOK_PART_SKIN:
        *count = PLAYER_SKIN_TONE_COUNT;
        return sPlayerSkinToneNames;
    case PLAYER_LOOK_PART_HAIR:
        *count = PLAYER_HAIR_COLOR_COUNT;
        return sPlayerHairColorNames;
    default:
        *count = PLAYER_CLOTHES_COLOR_COUNT;
        return sPlayerClothesColorNames;
    }
}

static u32 GetChoice(enum PlayerLookPart part)
{
    switch (part)
    {
    case PLAYER_LOOK_PART_OUTFIT: return gSaveBlock2Ptr->playerOutfit;
    case PLAYER_LOOK_PART_SKIN:   return gSaveBlock2Ptr->playerSkinTone;
    case PLAYER_LOOK_PART_MAIN:   return gSaveBlock2Ptr->playerMainColor;
    case PLAYER_LOOK_PART_ACCENT: return gSaveBlock2Ptr->playerAccentColor;
    case PLAYER_LOOK_PART_HAIR:   return gSaveBlock2Ptr->playerHairColor;
    }
    return 0;
}

static void SetChoice(enum PlayerLookPart part, u32 value)
{
    u32 count;

    GetChoiceNames(part, &count);
    if (value >= count)
        return;
    switch (part)
    {
    case PLAYER_LOOK_PART_OUTFIT:
        gSaveBlock2Ptr->playerOutfit = value;
        break;
    case PLAYER_LOOK_PART_SKIN:
        gSaveBlock2Ptr->playerSkinTone = value;
        break;
    case PLAYER_LOOK_PART_MAIN:
        gSaveBlock2Ptr->playerMainColor = value;
        break;
    case PLAYER_LOOK_PART_ACCENT:
        gSaveBlock2Ptr->playerAccentColor = value;
        break;
    case PLAYER_LOOK_PART_HAIR:
        gSaveBlock2Ptr->playerHairColor = value;
        break;
    default:
        break;
    }
}

static const u8 *GetChoiceName(enum PlayerLookPart part)
{
    u32 count;
    const u8 *const *names = GetChoiceNames(part, &count);
    u32 choice = GetChoice(part);

    return names[choice < count ? choice : 0];
}

// STR_VAR_1 = outfit, STR_VAR_2 = skin tone / hair color, STR_VAR_3 = main / accent colors
void PlayerAppearance_BufferSummary(void)
{
    u8 *end;

    StringCopy(gStringVar1, GetChoiceName(PLAYER_LOOK_PART_OUTFIT));
    end = StringCopy(gStringVar2, GetChoiceName(PLAYER_LOOK_PART_SKIN));
    end = StringCopy(end, sText_Slash);
    StringCopy(end, GetChoiceName(PLAYER_LOOK_PART_HAIR));
    end = StringCopy(gStringVar3, GetChoiceName(PLAYER_LOOK_PART_MAIN));
    end = StringCopy(end, sText_Slash);
    StringCopy(end, GetChoiceName(PLAYER_LOOK_PART_ACCENT));
}

// VAR_0x8004 = PLAYER_LOOK_PART_*. Pushes the names of its choices onto the dynamic multichoice stack (for
// dynmultistack) and leaves the current choice in VAR_0x8005: the list starts there, and B goes back to it.
void PlayerAppearance_PushChoices(void)
{
    u32 i, count;
    const u8 *const *names = GetChoiceNames(gSpecialVar_0x8004, &count);

    gSpecialVar_0x8005 = GetChoice(gSpecialVar_0x8004);
    for (i = 0; i < count; i++)
    {
        struct ListMenuItem item;
        u8 *buffer = Alloc(32);
        StringCopy(buffer, names[i]);
        item.name = buffer;
        item.id = i;
        MultichoiceDynamic_PushElement(item);
    }
}

// The cursor moved in the list (DYN_MULTICHOICE_CB_PLAYER_LOOK): show that choice on the player at once
void PlayerAppearance_Preview(u32 choice)
{
    SetChoice(gSpecialVar_0x8004, choice);
    if (gSpecialVar_0x8004 == PLAYER_LOOK_PART_OUTFIT)
        PlayerAppearance_ApplyNow();
    else
        ApplyColors();
}

// VAR_0x8004 = PLAYER_LOOK_PART_*, VAR_RESULT = the choice, or MULTI_B_PRESSED to go back to the old one (VAR_0x8005)
void PlayerAppearance_SetChoice(void)
{
    SetChoice(gSpecialVar_0x8004, gSpecialVar_Result == MULTI_B_PRESSED ? gSpecialVar_0x8005 : gSpecialVar_Result);
    PlayerAppearance_ApplyNow();
}
