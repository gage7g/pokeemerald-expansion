#ifndef GUARD_PLAYER_APPEARANCE_H
#define GUARD_PLAYER_APPEARANCE_H

// Shining Helix: character customization (outfit, skin tone, clothing colors).
// Outfit 0 = the Red/Leaf look, outfit 1 = the Brendan/May look; every look can be recolored.

enum PlayerLookVariant
{
    PLAYER_LOOK_FRLG_MALE,
    PLAYER_LOOK_FRLG_FEMALE,
    PLAYER_LOOK_RSE_MALE,
    PLAYER_LOOK_RSE_FEMALE,
    PLAYER_LOOK_VARIANT_COUNT,
};

#define PLAYER_OUTFIT_KANTO 0
#define PLAYER_OUTFIT_HOENN 1

extern u16 gPlayerLookPal_Red[16];
extern u16 gPlayerLookPal_Green[16];
extern u16 gPlayerLookPal_Brendan[16];
extern u16 gPlayerLookPal_May[16];

bool32 IsPlayerLookPaletteTag(u16 tag);
void PlayerAppearance_RefreshPalettes(void);
void PlayerAppearance_ApplyNow(void);

// Script natives
void PlayerAppearance_Cycle(void);
void PlayerAppearance_BufferSummary(void);
void PlayerAppearance_PushColorChoices(void);
void PlayerAppearance_SetChoice(void);

#endif // GUARD_PLAYER_APPEARANCE_H
