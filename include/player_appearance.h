#ifndef GUARD_PLAYER_APPEARANCE_H
#define GUARD_PLAYER_APPEARANCE_H

// Shining Helix: character customization (outfit, skin tone, hair color, clothing colors).
// Outfit 0 = the Red/Leaf look, outfit 1 = the Brendan/May look,
// outfits 2-4 = our own (Islander, Explorer, Night runner); every look can be recolored.

enum PlayerLookVariant
{
    PLAYER_LOOK_FRLG_MALE,
    PLAYER_LOOK_FRLG_FEMALE,
    PLAYER_LOOK_RSE_MALE,
    PLAYER_LOOK_RSE_FEMALE,
    PLAYER_LOOK_ISLANDER_M,
    PLAYER_LOOK_ISLANDER_F,
    PLAYER_LOOK_EXPLORER_M,
    PLAYER_LOOK_EXPLORER_F,
    PLAYER_LOOK_RUNNER_M,
    PLAYER_LOOK_RUNNER_F,
    PLAYER_LOOK_VARIANT_COUNT,
};

#define PLAYER_OUTFIT_KANTO 0
#define PLAYER_OUTFIT_HOENN 1
// Shining Helix: extra outfits
#define PLAYER_OUTFIT_ISLANDER 2
#define PLAYER_OUTFIT_EXPLORER 3
#define PLAYER_OUTFIT_NIGHT_RUNNER 4
#define PLAYER_OUTFIT_COUNT 5

// VAR_0x8004 in the scripts
enum PlayerLookPart
{
    PLAYER_LOOK_PART_OUTFIT,
    PLAYER_LOOK_PART_SKIN,
    PLAYER_LOOK_PART_MAIN,
    PLAYER_LOOK_PART_ACCENT,
    PLAYER_LOOK_PART_HAIR,
};

extern u16 gPlayerLookPal_Red[16];
extern u16 gPlayerLookPal_Green[16];
extern u16 gPlayerLookPal_Brendan[16];
extern u16 gPlayerLookPal_May[16];
extern u16 gPlayerLookPal_IslanderM[16];
extern u16 gPlayerLookPal_IslanderF[16];
extern u16 gPlayerLookPal_ExplorerM[16];
extern u16 gPlayerLookPal_ExplorerF[16];
extern u16 gPlayerLookPal_RunnerM[16];
extern u16 gPlayerLookPal_RunnerF[16];

bool32 IsPlayerLookPaletteTag(u16 tag);
void PlayerAppearance_RefreshPalettes(void);
void PlayerAppearance_ApplyNow(void);

// Script natives
void PlayerAppearance_BufferSummary(void);
void PlayerAppearance_PushChoices(void);
void PlayerAppearance_SetChoice(void);

void PlayerAppearance_Preview(u32 choice);

#endif // GUARD_PLAYER_APPEARANCE_H
