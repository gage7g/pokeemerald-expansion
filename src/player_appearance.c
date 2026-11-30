// Shining Helix: character customization. Two outfits per gender (the Red/Leaf look and the
// Brendan/May look), 4 skin tones and 9 colors each for the main and accent clothing.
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

#include "data/player_appearance.h"

extern const u16 gObjectEventPal_PlayerFrlg[];
extern const u16 gObjectEventPal_Brendan[];
extern const u16 gObjectEventPal_May[];

EWRAM_DATA u16 gPlayerLookPal_Red[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_Green[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_Brendan[16] = {0};
EWRAM_DATA u16 gPlayerLookPal_May[16] = {0};

static const u16 sPlayerLookTags[] =
{
    OBJ_EVENT_PAL_TAG_PLAYER_RED,
    OBJ_EVENT_PAL_TAG_PLAYER_GREEN,
    OBJ_EVENT_PAL_TAG_BRENDAN,
    OBJ_EVENT_PAL_TAG_MAY,
};

static const u8 sText_Outfit1[] = _("Outfit 1");
static const u8 sText_Outfit2[] = _("Outfit 2");
static const u8 sText_Tone[] = _("Tone ");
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
    u32 i;

    if (tone >= PLAYER_SKIN_TONE_COUNT)
        tone = 0;
    if (mainColor >= PLAYER_CLOTHES_COLOR_COUNT)
        mainColor = 0;
    if (accentColor >= PLAYER_CLOTHES_COLOR_COUNT)
        accentColor = 0;

    CpuCopy16(base, dest, 16 * sizeof(u16));
    for (i = 0; i < PLAYER_LOOK_MAX_SLOTS; i++)
    {
        if (look->skin[i] != 0)
            dest[look->skin[i]] = look->skinColors[tone][i];
        if (look->main[i] != 0)
            dest[look->main[i]] = look->mainColors[mainColor][i];
        if (look->accent[i] != 0)
            dest[look->accent[i]] = look->accentColors[accentColor][i];
    }
}

void PlayerAppearance_RefreshPalettes(void)
{
    BuildPalette(gPlayerLookPal_Red, gObjectEventPal_PlayerFrlg, PLAYER_LOOK_FRLG_MALE);
    BuildPalette(gPlayerLookPal_Green, gObjectEventPal_PlayerFrlg, PLAYER_LOOK_FRLG_FEMALE);
    BuildPalette(gPlayerLookPal_Brendan, gObjectEventPal_Brendan, PLAYER_LOOK_RSE_MALE);
    BuildPalette(gPlayerLookPal_May, gObjectEventPal_May, PLAYER_LOOK_RSE_FEMALE);
}

// Applies the save's choices to the player on screen right away (colors and outfit).
void PlayerAppearance_ApplyNow(void)
{
    static u16 *const sBuffers[] = {gPlayerLookPal_Red, gPlayerLookPal_Green, gPlayerLookPal_Brendan, gPlayerLookPal_May};
    struct ObjectEvent *player = &gObjectEvents[gPlayerAvatar.objectEventId];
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
    ObjectEventSetGraphicsId(player, GetPlayerAvatarGraphicsIdByCurrentState());
    ObjectEventTurn(player, player->facingDirection);
}

// VAR_0x8004: 0 = next outfit, 1 = next skin tone
void PlayerAppearance_Cycle(void)
{
    if (gSpecialVar_0x8004 == 0)
        gSaveBlock2Ptr->playerOutfit ^= 1;
    else
        gSaveBlock2Ptr->playerSkinTone = (gSaveBlock2Ptr->playerSkinTone + 1) % PLAYER_SKIN_TONE_COUNT;
    PlayerAppearance_ApplyNow();
}

// STR_VAR_1 = outfit, STR_VAR_2 = skin tone, STR_VAR_3 = main / accent colors
void PlayerAppearance_BufferSummary(void)
{
    u8 *end;
    u32 mainColor = gSaveBlock2Ptr->playerMainColor % PLAYER_CLOTHES_COLOR_COUNT;
    u32 accentColor = gSaveBlock2Ptr->playerAccentColor % PLAYER_CLOTHES_COLOR_COUNT;

    StringCopy(gStringVar1, gSaveBlock2Ptr->playerOutfit ? sText_Outfit2 : sText_Outfit1);
    end = StringCopy(gStringVar2, sText_Tone);
    ConvertIntToDecimalStringN(end, gSaveBlock2Ptr->playerSkinTone + 1, STR_CONV_MODE_LEFT_ALIGN, 1);
    end = StringCopy(gStringVar3, sPlayerClothesColorNames[mainColor]);
    end = StringCopy(end, sText_Slash);
    StringCopy(end, sPlayerClothesColorNames[accentColor]);
}

// Pushes the clothing color names onto the dynamic multichoice stack (for dynmultistack)
void PlayerAppearance_PushColorChoices(void)
{
    u32 i;
    for (i = 0; i < PLAYER_CLOTHES_COLOR_COUNT; i++)
    {
        struct ListMenuItem item;
        u8 *buffer = Alloc(32);
        StringCopy(buffer, sPlayerClothesColorNames[i]);
        item.name = buffer;
        item.id = i;
        MultichoiceDynamic_PushElement(item);
    }
}

// VAR_0x8004: 2 = main color, 3 = accent color; VAR_RESULT = the color picked
void PlayerAppearance_SetChoice(void)
{
    u32 value = gSpecialVar_Result;

    if (value >= PLAYER_CLOTHES_COLOR_COUNT)
        return;
    if (gSpecialVar_0x8004 == 2)
        gSaveBlock2Ptr->playerMainColor = value;
    else if (gSpecialVar_0x8004 == 3)
        gSaveBlock2Ptr->playerAccentColor = value;
    PlayerAppearance_ApplyNow();
}
