// Shining Helix: the casino card table screen (blackjack and Texas Hold'em), like the slots and roulette.
// A green felt table, cards that slide out of the deck and flip over, a coin counter and, for Hold'em,
// LUCKY and ROSA at the table. The rules live in src/casino.c; this file draws and animates them.
//
// Scripts: special PlayBlackjackTable / special PlayHoldemTable (they return to the script when you leave).
#include "global.h"
#include "bg.h"
#include "casino.h"
#include "casino_internal.h"
#include "coins.h"
#include "event_data.h"
#include "field_screen_effect.h"
#include "gpu_regs.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "menu_helpers.h"
#include "overworld.h"
#include "palette.h"
#include "script.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "string_util.h"
#include "task.h"
#include "text.h"
#include "window.h"
#include "constants/casino.h"
#include "constants/rgb.h"
#include "constants/songs.h"

// ---------------------------------------------------------------------------- graphics

static const u16 sTable_Pal[]   = INCGFX_U16("graphics/casino/table.png", ".gbapal");
static const u32 sTable_Tiles[] = INCGFX_U32("graphics/casino/table.png", ".4bpp");
static const u16 sTable_Map[]   = INCBIN_U16("graphics/casino/table.bin");
static const u16 sCards_Pal[]   = INCGFX_U16("graphics/casino/cards.png", ".gbapal");
static const u32 sCards_Gfx[]   = INCGFX_U32("graphics/casino/cards.png", ".4bpp");

// Text: 0 clear, 1 shadow, 2 white (also the {COLOR DARK_GRAY} code), 3 gold, 4 red ({COLOR RED}), 15 box
static const u16 sText_Pal[16] =
{
    [0] = RGB(0, 0, 0),
    [1] = RGB(3, 6, 4),
    [2] = RGB(31, 31, 30),
    [3] = RGB(30, 23, 7),
    [4] = RGB(31, 10, 10),
    [5] = RGB(12, 3, 3),
    [15] = RGB(2, 7, 4),
};

#define CARD_FRAME_BACK  0
#define CARD_FRAME(card) ((card) + 1)
#define NUM_CARD_FRAMES  54
#define CARD_TILES_SIZE  (32 * 32 / 2)

#define TAG_CARD_PAL 0x4D70

#define CARD_FRAME_IMG(n) {sCards_Gfx + (n) * CARD_TILES_SIZE / 4, CARD_TILES_SIZE}
static const struct SpriteFrameImage sCardImages[NUM_CARD_FRAMES] =
{
    CARD_FRAME_IMG(0),  CARD_FRAME_IMG(1),  CARD_FRAME_IMG(2),  CARD_FRAME_IMG(3),  CARD_FRAME_IMG(4),
    CARD_FRAME_IMG(5),  CARD_FRAME_IMG(6),  CARD_FRAME_IMG(7),  CARD_FRAME_IMG(8),  CARD_FRAME_IMG(9),
    CARD_FRAME_IMG(10), CARD_FRAME_IMG(11), CARD_FRAME_IMG(12), CARD_FRAME_IMG(13), CARD_FRAME_IMG(14),
    CARD_FRAME_IMG(15), CARD_FRAME_IMG(16), CARD_FRAME_IMG(17), CARD_FRAME_IMG(18), CARD_FRAME_IMG(19),
    CARD_FRAME_IMG(20), CARD_FRAME_IMG(21), CARD_FRAME_IMG(22), CARD_FRAME_IMG(23), CARD_FRAME_IMG(24),
    CARD_FRAME_IMG(25), CARD_FRAME_IMG(26), CARD_FRAME_IMG(27), CARD_FRAME_IMG(28), CARD_FRAME_IMG(29),
    CARD_FRAME_IMG(30), CARD_FRAME_IMG(31), CARD_FRAME_IMG(32), CARD_FRAME_IMG(33), CARD_FRAME_IMG(34),
    CARD_FRAME_IMG(35), CARD_FRAME_IMG(36), CARD_FRAME_IMG(37), CARD_FRAME_IMG(38), CARD_FRAME_IMG(39),
    CARD_FRAME_IMG(40), CARD_FRAME_IMG(41), CARD_FRAME_IMG(42), CARD_FRAME_IMG(43), CARD_FRAME_IMG(44),
    CARD_FRAME_IMG(45), CARD_FRAME_IMG(46), CARD_FRAME_IMG(47), CARD_FRAME_IMG(48), CARD_FRAME_IMG(49),
    CARD_FRAME_IMG(50), CARD_FRAME_IMG(51), CARD_FRAME_IMG(52), CARD_FRAME_IMG(53),
};

#define CARD_ANIM(n) static const union AnimCmd sAnim_Card##n[] = { ANIMCMD_FRAME(n, 1), ANIMCMD_END };
CARD_ANIM(0)  CARD_ANIM(1)  CARD_ANIM(2)  CARD_ANIM(3)  CARD_ANIM(4)  CARD_ANIM(5)  CARD_ANIM(6)
CARD_ANIM(7)  CARD_ANIM(8)  CARD_ANIM(9)  CARD_ANIM(10) CARD_ANIM(11) CARD_ANIM(12) CARD_ANIM(13)
CARD_ANIM(14) CARD_ANIM(15) CARD_ANIM(16) CARD_ANIM(17) CARD_ANIM(18) CARD_ANIM(19) CARD_ANIM(20)
CARD_ANIM(21) CARD_ANIM(22) CARD_ANIM(23) CARD_ANIM(24) CARD_ANIM(25) CARD_ANIM(26) CARD_ANIM(27)
CARD_ANIM(28) CARD_ANIM(29) CARD_ANIM(30) CARD_ANIM(31) CARD_ANIM(32) CARD_ANIM(33) CARD_ANIM(34)
CARD_ANIM(35) CARD_ANIM(36) CARD_ANIM(37) CARD_ANIM(38) CARD_ANIM(39) CARD_ANIM(40) CARD_ANIM(41)
CARD_ANIM(42) CARD_ANIM(43) CARD_ANIM(44) CARD_ANIM(45) CARD_ANIM(46) CARD_ANIM(47) CARD_ANIM(48)
CARD_ANIM(49) CARD_ANIM(50) CARD_ANIM(51) CARD_ANIM(52) CARD_ANIM(53)

static const union AnimCmd *const sCardAnims[NUM_CARD_FRAMES] =
{
    sAnim_Card0,  sAnim_Card1,  sAnim_Card2,  sAnim_Card3,  sAnim_Card4,  sAnim_Card5,  sAnim_Card6,
    sAnim_Card7,  sAnim_Card8,  sAnim_Card9,  sAnim_Card10, sAnim_Card11, sAnim_Card12, sAnim_Card13,
    sAnim_Card14, sAnim_Card15, sAnim_Card16, sAnim_Card17, sAnim_Card18, sAnim_Card19, sAnim_Card20,
    sAnim_Card21, sAnim_Card22, sAnim_Card23, sAnim_Card24, sAnim_Card25, sAnim_Card26, sAnim_Card27,
    sAnim_Card28, sAnim_Card29, sAnim_Card30, sAnim_Card31, sAnim_Card32, sAnim_Card33, sAnim_Card34,
    sAnim_Card35, sAnim_Card36, sAnim_Card37, sAnim_Card38, sAnim_Card39, sAnim_Card40, sAnim_Card41,
    sAnim_Card42, sAnim_Card43, sAnim_Card44, sAnim_Card45, sAnim_Card46, sAnim_Card47, sAnim_Card48,
    sAnim_Card49, sAnim_Card50, sAnim_Card51, sAnim_Card52, sAnim_Card53,
};

static const union AffineAnimCmd sAffineAnim_None[] = { AFFINEANIMCMD_END };
static const union AffineAnimCmd *const sCardAffineAnims[] = { sAffineAnim_None };

static const struct OamData sOam_Card =
{
    .affineMode = ST_OAM_AFFINE_NORMAL,
    .objMode = ST_OAM_OBJ_NORMAL,
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
    .priority = 1,
};

static void SpriteCB_Card(struct Sprite *sprite);

static const struct SpriteTemplate sSpriteTemplate_Card =
{
    .tileTag = TAG_NONE,
    .paletteTag = TAG_CARD_PAL,
    .oam = &sOam_Card,
    .anims = sCardAnims,
    .images = sCardImages,
    .affineAnims = sCardAffineAnims,
    .callback = SpriteCB_Card,
};

static const struct SpritePalette sCardsSpritePal = {sCards_Pal, TAG_CARD_PAL};

// ---------------------------------------------------------------------------- windows

enum { WIN_TOP, WIN_MSG, WIN_COUNT };

static const struct WindowTemplate sWindowTemplates[] =
{
    [WIN_TOP] = { .bg = 0, .tilemapLeft = 1, .tilemapTop = 1, .width = 28, .height = 4, .paletteNum = 15, .baseBlock = 1 },
    [WIN_MSG] = { .bg = 0, .tilemapLeft = 1, .tilemapTop = 15, .width = 28, .height = 4, .paletteNum = 15, .baseBlock = 1 + 28 * 4 },
    DUMMY_WIN_TEMPLATE,
};

static const struct BgTemplate sBgTemplates[] =
{
    { .bg = 0, .charBaseIndex = 0, .mapBaseIndex = 31, .screenSize = 0, .paletteMode = 0, .priority = 0, .baseTile = 0 },
    { .bg = 3, .charBaseIndex = 2, .mapBaseIndex = 30, .screenSize = 0, .paletteMode = 0, .priority = 3, .baseTile = 0 },
};

static const u8 sTextColors[]   = {TEXT_COLOR_TRANSPARENT, 2, 1};
static const u8 sGoldColors[]   = {TEXT_COLOR_TRANSPARENT, 3, 1};

// ---------------------------------------------------------------------------- layout

#define DECK_BJ_X       208
#define DECK_BJ_Y       60
#define BJ_DEALER_X     56
#define BJ_DEALER_Y     60
#define BJ_PLAYER_X     56
#define BJ_PLAYER_Y     104
#define BJ_STEP         22

#define DECK_HE_X       120
#define DECK_HE_Y       52
#define HE_BOARD_X      72
#define HE_BOARD_Y      84
#define HE_BOARD_STEP   24
#define HE_PLAYER_X     108
#define HE_PLAYER_Y     114
#define HE_HOLE_STEP    24

static const s16 sSeatPos[3][2] = { {HE_PLAYER_X, HE_PLAYER_Y}, {30, 60}, {186, 60} };

#define MAX_TABLE_CARDS 16

// ---------------------------------------------------------------------------- state

enum { GAME_BLACKJACK, GAME_HOLDEM };

struct CasinoTable
{
    u8 game;
    u8 state;
    u8 cardSprites[MAX_TABLE_CARDS];
    u8 numCards;
    // blackjack: cards shown so far
    u8 bjPlayerShown;
    u8 bjDealerShown;
    u8 bjHoleSprite;
    bool8 bjHoleHidden;
    u8 bjResult;
    // Hold'em
    u8 holeSprites[3][2];
    u8 boardShown;
    bool8 holeShown[3];
    bool8 revealed[3];
    u8 heResult;
    // menus
    u8 cursor;
    u8 numChoices;
    const u8 *choices[4];
    u8 choiceIds[4];
    u16 wait;
};

static EWRAM_DATA struct CasinoTable *sTable = NULL;

static void CB2_LoadCasinoTable(void);
static void Task_CasinoTable(u8 taskId);

// ---------------------------------------------------------------------------- cards

// Sprite data
#define sState      data[0]
#define sTimer      data[1]
#define sStartX     data[2]
#define sStartY     data[3]
#define sTargetX    data[4]
#define sTargetY    data[5]
#define sFace       data[6]
#define sFlipToFace data[7]

enum { CARD_MOVING, CARD_SHRINK, CARD_GROW, CARD_IDLE };

#define MOVE_FRAMES 12
#define FLIP_FRAMES 6

static void SetCardScaleX(struct Sprite *sprite, s32 scale)
{
    if (scale < 0x10)
        scale = 0x10;
    SetOamMatrix(sprite->oam.matrixNum, 0x10000 / scale, 0, 0, 0x100);
}

static void SpriteCB_Card(struct Sprite *sprite)
{
    switch (sprite->sState)
    {
    case CARD_MOVING:
        if (sprite->sTimer < 0)
        {
            sprite->sTimer++;
            sprite->invisible = TRUE;
            break;
        }
        sprite->invisible = FALSE;
        if (sprite->sTimer == 0)
            PlaySE(SE_RG_CARD_FLIP);
        sprite->sTimer++;
        sprite->x = sprite->sStartX + (sprite->sTargetX - sprite->sStartX) * sprite->sTimer / MOVE_FRAMES;
        sprite->y = sprite->sStartY + (sprite->sTargetY - sprite->sStartY) * sprite->sTimer / MOVE_FRAMES;
        if (sprite->sTimer >= MOVE_FRAMES)
        {
            sprite->sTimer = 0;
            sprite->sState = sprite->sFlipToFace ? CARD_SHRINK : CARD_IDLE;
        }
        break;
    case CARD_SHRINK:
        sprite->sTimer++;
        SetCardScaleX(sprite, 0x100 - 0xF0 * sprite->sTimer / FLIP_FRAMES);
        if (sprite->sTimer >= FLIP_FRAMES)
        {
            StartSpriteAnim(sprite, sprite->sFace);
            PlaySE(SE_RG_CARD_OPEN);
            sprite->sTimer = 0;
            sprite->sState = CARD_GROW;
        }
        break;
    case CARD_GROW:
        sprite->sTimer++;
        SetCardScaleX(sprite, 0x10 + 0xF0 * sprite->sTimer / FLIP_FRAMES);
        if (sprite->sTimer >= FLIP_FRAMES)
        {
            SetCardScaleX(sprite, 0x100);
            sprite->sFlipToFace = FALSE;
            sprite->sState = CARD_IDLE;
        }
        break;
    }
}

// Deals a card from the deck to (x, y). It flips face up on arrival unless faceDown.
// delay = frames to wait before it starts moving.
static u8 DealCard(u8 card, s16 deckX, s16 deckY, s16 x, s16 y, bool32 faceDown, s16 delay)
{
    u8 spriteId;
    struct Sprite *sprite;

    if (sTable->numCards >= MAX_TABLE_CARDS)
        return MAX_SPRITES;
    spriteId = CreateSprite(&sSpriteTemplate_Card, deckX, deckY, sTable->numCards);
    if (spriteId == MAX_SPRITES)
        return spriteId;
    sTable->cardSprites[sTable->numCards++] = spriteId;
    sprite = &gSprites[spriteId];
    sprite->affineAnimPaused = TRUE;
    SetCardScaleX(sprite, 0x100);
    StartSpriteAnim(sprite, CARD_FRAME_BACK);
    sprite->sState = CARD_MOVING;
    sprite->sTimer = -delay;
    sprite->sStartX = deckX;
    sprite->sStartY = deckY;
    sprite->sTargetX = x;
    sprite->sTargetY = y;
    sprite->sFace = CARD_FRAME(card);
    sprite->sFlipToFace = !faceDown;
    sprite->invisible = (delay > 0);
    return spriteId;
}

static void FlipCardUp(u8 spriteId, u8 card)
{
    struct Sprite *sprite = &gSprites[spriteId];
    sprite->sFace = CARD_FRAME(card);
    sprite->sFlipToFace = TRUE;
    sprite->sTimer = 0;
    sprite->sState = CARD_SHRINK;
}

static bool32 CardsBusy(void)
{
    u32 i;
    for (i = 0; i < sTable->numCards; i++)
    {
        if (gSprites[sTable->cardSprites[i]].sState != CARD_IDLE)
            return TRUE;
    }
    return FALSE;
}

static void ClearCards(void)
{
    u32 i;
    for (i = 0; i < sTable->numCards; i++)
        DestroySpriteAndFreeResources(&gSprites[sTable->cardSprites[i]]);
    sTable->numCards = 0;
    LoadSpritePalette(&sCardsSpritePal); // DestroySpriteAndFreeResources frees the palette too
}

#undef sState
#undef sTimer
#undef sStartX
#undef sStartY
#undef sTargetX
#undef sTargetY
#undef sFace
#undef sFlipToFace

// ---------------------------------------------------------------------------- text

static void PrintTop(const u8 *line1, const u8 *line2)
{
    FillWindowPixelBuffer(WIN_TOP, PIXEL_FILL(15));
    AddTextPrinterParameterized4(WIN_TOP, FONT_NORMAL, 4, 1, 0, 0, sTextColors, TEXT_SKIP_DRAW, line1);
    if (line2 != NULL)
        AddTextPrinterParameterized4(WIN_TOP, FONT_NORMAL, 4, 17, 0, 0, sTextColors, TEXT_SKIP_DRAW, line2);
    CopyWindowToVram(WIN_TOP, COPYWIN_FULL);
}

// Prints a message (can have several pages); check IsTextPrinterActiveOnWindow(WIN_MSG) to wait for it.
static void PrintMessage(const u8 *str)
{
    FillWindowPixelBuffer(WIN_MSG, PIXEL_FILL(15));
    if (str != gStringVar4)
    {
        StringExpandPlaceholders(gStringVar4, str);
        str = gStringVar4;
    }
    AddTextPrinterParameterized4(WIN_MSG, FONT_NORMAL, 4, 1, 0, 0, sTextColors, GetPlayerTextSpeedDelay(), str);
    CopyWindowToVram(WIN_MSG, COPYWIN_FULL);
}

static void DrawChoices(const u8 *prompt)
{
    u32 i;
    FillWindowPixelBuffer(WIN_MSG, PIXEL_FILL(15));
    AddTextPrinterParameterized4(WIN_MSG, FONT_NORMAL, 4, 1, 0, 0, sTextColors, TEXT_SKIP_DRAW, prompt);
    for (i = 0; i < sTable->numChoices; i++)
    {
        u8 x = 4 + i * 54;
        if (i == sTable->cursor)
        {
            AddTextPrinterParameterized4(WIN_MSG, FONT_NORMAL, x, 17, 0, 0, sGoldColors, TEXT_SKIP_DRAW, COMPOUND_STRING("▶"));
            AddTextPrinterParameterized4(WIN_MSG, FONT_NORMAL, x + 8, 17, 0, 0, sGoldColors, TEXT_SKIP_DRAW, sTable->choices[i]);
        }
        else
        {
            AddTextPrinterParameterized4(WIN_MSG, FONT_NORMAL, x + 8, 17, 0, 0, sTextColors, TEXT_SKIP_DRAW, sTable->choices[i]);
        }
    }
    CopyWindowToVram(WIN_MSG, COPYWIN_FULL);
}

static void SetChoices(u32 count, const u8 *a, u8 aId, const u8 *b, u8 bId, const u8 *c, u8 cId, const u8 *d, u8 dId)
{
    sTable->numChoices = count;
    sTable->cursor = 0;
    sTable->choices[0] = a; sTable->choiceIds[0] = aId;
    sTable->choices[1] = b; sTable->choiceIds[1] = bId;
    sTable->choices[2] = c; sTable->choiceIds[2] = cId;
    sTable->choices[3] = d; sTable->choiceIds[3] = dId;
}

#define CHOICE_NONE 0xFF
#define CHOICE_BACK 0xFE

// Returns the picked choice id, CHOICE_BACK for B, or CHOICE_NONE while still choosing.
static u8 HandleChoiceInput(const u8 *prompt)
{
    if (JOY_NEW(DPAD_LEFT) && sTable->cursor > 0)
    {
        sTable->cursor--;
        PlaySE(SE_SELECT);
        DrawChoices(prompt);
    }
    else if (JOY_NEW(DPAD_RIGHT) && sTable->cursor < sTable->numChoices - 1)
    {
        sTable->cursor++;
        PlaySE(SE_SELECT);
        DrawChoices(prompt);
    }
    else if (JOY_NEW(A_BUTTON))
    {
        PlaySE(SE_SELECT);
        return sTable->choiceIds[sTable->cursor];
    }
    else if (JOY_NEW(B_BUTTON))
    {
        return CHOICE_BACK;
    }
    return CHOICE_NONE;
}

static u8 *AppendNum(u8 *dest, u32 num)
{
    return ConvertIntToDecimalStringN(dest, num, STR_CONV_MODE_LEFT_ALIGN, 5);
}

// ---------------------------------------------------------------------------- screen setup

static void VBlankCB_CasinoTable(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

static void CB2_CasinoTable(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    RunTextPrinters();
    UpdatePaletteFade();
}

static void Task_FadeToTable(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        DestroyTask(taskId);
        SetVBlankCallback(NULL);
        SetMainCallback2(CB2_LoadCasinoTable);
    }
}

static void OpenTable(u8 game)
{
    sTable = AllocZeroed(sizeof(*sTable));
    sTable->game = game;
    LockPlayerFieldControls();
    BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
    CreateTask(Task_FadeToTable, 0);
}

// Script specials (waitstate): open the table, then return to the script.
void PlayBlackjackTable(void)
{
    OpenTable(GAME_BLACKJACK);
}

void PlayHoldemTable(void)
{
    OpenTable(GAME_HOLDEM);
}

static void CB2_LoadCasinoTable(void)
{
    switch (gMain.state)
    {
    case 0:
        SetVBlankCallback(NULL);
        ScanlineEffect_Stop();
        SetVBlankHBlankCallbacksToNull();
        ResetVramOamAndBgCntRegs();
        ResetAllBgsCoordinates();
        ResetPaletteFade();
        ResetSpriteData();
        FreeAllSpritePalettes();
        ResetTasks();
        DmaFill16(3, 0, (void *)VRAM, VRAM_SIZE);
        break;
    case 1:
        ResetBgsAndClearDma3BusyFlags(FALSE);
        InitBgsFromTemplates(0, sBgTemplates, ARRAY_COUNT(sBgTemplates));
        InitWindows(sWindowTemplates);
        DeactivateAllTextPrinters();
        break;
    case 2:
        LoadPalette(sTable_Pal, BG_PLTT_ID(0), PLTT_SIZE_4BPP);
        LoadPalette(sText_Pal, BG_PLTT_ID(15), PLTT_SIZE_4BPP);
        LoadBgTiles(3, sTable_Tiles, sizeof(sTable_Tiles), 0);
        LoadBgTilemap(3, sTable_Map, 32 * 32 * 2, 0);
        LoadSpritePalette(&sCardsSpritePal);
        break;
    case 3:
        FillWindowPixelBuffer(WIN_TOP, PIXEL_FILL(15));
        FillWindowPixelBuffer(WIN_MSG, PIXEL_FILL(15));
        PutWindowTilemap(WIN_TOP);
        PutWindowTilemap(WIN_MSG);
        CopyWindowToVram(WIN_TOP, COPYWIN_FULL);
        CopyWindowToVram(WIN_MSG, COPYWIN_FULL);
        break;
    case 4:
        SetGpuReg(REG_OFFSET_DISPCNT, DISPCNT_MODE_0 | DISPCNT_OBJ_1D_MAP | DISPCNT_OBJ_ON);
        ShowBg(0);
        ShowBg(3);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        SetVBlankCallback(VBlankCB_CasinoTable);
        SetMainCallback2(CB2_CasinoTable);
        gCasinoTableMode = TRUE;
        PlayBGM(MUS_RG_GAME_CORNER);
        CreateTask(Task_CasinoTable, 0);
        return;
    }
    gMain.state++;
}

static void Task_LeaveTable(u8 taskId)
{
    if (!gPaletteFade.active)
    {
        DestroyTask(taskId);
        gCasinoTableMode = FALSE;
        SetVBlankCallback(NULL);
        ResetSpriteData();
        FreeAllSpritePalettes();
        FreeAllWindowBuffers();
        Free(sTable);
        sTable = NULL;
        gFieldCallback = FieldCB_ContinueScriptHandleMusic;
        SetMainCallback2(CB2_ReturnToField);
    }
}

static void LeaveTable(u8 taskId)
{
    BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
    gTasks[taskId].func = Task_LeaveTable;
}

// ---------------------------------------------------------------------------- blackjack

enum
{
    BJ_BET_PROMPT,
    BJ_BET_INPUT,
    BJ_SYNC,
    BJ_ACTION_PROMPT,
    BJ_ACTION_INPUT,
    BJ_RESULT,
    BJ_WAIT_MESSAGE,
    BJ_WAIT_A,
};

static const u8 sText_BjBet[] = _("Place your bet. (B: leave the table)");
static const u8 sText_BjMove[] = _("Hit, stand or double down?");
static const u8 sText_BjMove2[] = _("Hit or stand?");

static void DrawBlackjackTop(void)
{
    u8 *end;
    u8 line2[48];

    end = StringCopy(gStringVar1, COMPOUND_STRING("BLACKJACK   COINS "));
    end = AppendNum(end, GetCoins());
    if (sTable->bjPlayerShown > 0)
    {
        end = StringCopy(end, COMPOUND_STRING("   BET "));
        AppendNum(end, gCasinoBlackjack.bet);
    }

    line2[0] = EOS;
    if (sTable->bjPlayerShown > 0)
    {
        u32 dealerCards = sTable->bjHoleHidden ? 1 : sTable->bjDealerShown;
        end = StringCopy(line2, COMPOUND_STRING("DEALER "));
        end = AppendNum(end, Casino_BlackjackValue(gCasinoBlackjack.dealer, dealerCards));
        end = StringCopy(end, COMPOUND_STRING("     YOU "));
        AppendNum(end, Casino_BlackjackValue(gCasinoBlackjack.player, sTable->bjPlayerShown));
    }
    PrintTop(gStringVar1, line2);
}

// Deals whatever the rules added since the last time, one card at a time. Returns TRUE when done.
static bool32 SyncBlackjackCards(void)
{
    struct Blackjack *bj = &gCasinoBlackjack;
    bool32 final = (sTable->bjResult != BJ_CONTINUE);

    if (CardsBusy())
        return FALSE;

    // first four cards: you, dealer, you, dealer (face down)
    if (sTable->bjDealerShown < 2 || sTable->bjPlayerShown < 2)
    {
        if (sTable->bjPlayerShown <= sTable->bjDealerShown)
        {
            DealCard(bj->player[sTable->bjPlayerShown], DECK_BJ_X, DECK_BJ_Y,
                     BJ_PLAYER_X + sTable->bjPlayerShown * BJ_STEP, BJ_PLAYER_Y, FALSE, 0);
            sTable->bjPlayerShown++;
        }
        else
        {
            bool32 hole = (sTable->bjDealerShown == 1);
            u8 spriteId = DealCard(bj->dealer[sTable->bjDealerShown], DECK_BJ_X, DECK_BJ_Y,
                                   BJ_DEALER_X + sTable->bjDealerShown * BJ_STEP, BJ_DEALER_Y, hole, 0);
            if (hole)
            {
                sTable->bjHoleSprite = spriteId;
                sTable->bjHoleHidden = TRUE;
            }
            sTable->bjDealerShown++;
        }
        DrawBlackjackTop();
        return FALSE;
    }
    // your extra cards
    if (sTable->bjPlayerShown < bj->playerCount)
    {
        DealCard(bj->player[sTable->bjPlayerShown], DECK_BJ_X, DECK_BJ_Y,
                 BJ_PLAYER_X + sTable->bjPlayerShown * BJ_STEP, BJ_PLAYER_Y, FALSE, 0);
        sTable->bjPlayerShown++;
        DrawBlackjackTop();
        return FALSE;
    }
    if (!final)
        return TRUE;
    // the hand is over: show the dealer's hidden card, then the dealer's extra cards
    if (sTable->bjHoleHidden)
    {
        FlipCardUp(sTable->bjHoleSprite, bj->dealer[1]);
        sTable->bjHoleHidden = FALSE;
        DrawBlackjackTop();
        return FALSE;
    }
    if (sTable->bjDealerShown < bj->dealerCount)
    {
        DealCard(bj->dealer[sTable->bjDealerShown], DECK_BJ_X, DECK_BJ_Y,
                 BJ_DEALER_X + sTable->bjDealerShown * BJ_STEP, BJ_DEALER_Y, FALSE, 8);
        sTable->bjDealerShown++;
        DrawBlackjackTop();
        return FALSE;
    }
    return TRUE;
}

static void Blackjack_Run(u8 taskId)
{
    u8 choice;

    switch (sTable->state)
    {
    case BJ_BET_PROMPT:
        DrawBlackjackTop();
        SetChoices(3, COMPOUND_STRING("10"), 10, COMPOUND_STRING("50"), 50, COMPOUND_STRING("100"), 100, NULL, 0);
        DrawChoices(sText_BjBet);
        sTable->state = BJ_BET_INPUT;
        break;
    case BJ_BET_INPUT:
        choice = HandleChoiceInput(sText_BjBet);
        if (choice == CHOICE_BACK)
        {
            LeaveTable(taskId);
        }
        else if (choice != CHOICE_NONE)
        {
            if (GetCoins() < choice)
            {
                PrintMessage(COMPOUND_STRING("You don't have enough coins."));
                sTable->state = BJ_WAIT_MESSAGE;
                break;
            }
            ClearCards();
            sTable->bjPlayerShown = 0;
            sTable->bjDealerShown = 0;
            sTable->bjHoleHidden = FALSE;
            gSpecialVar_0x8004 = choice;
            Blackjack_Deal();
            sTable->bjResult = gSpecialVar_Result;
            FillWindowPixelBuffer(WIN_MSG, PIXEL_FILL(15));
            CopyWindowToVram(WIN_MSG, COPYWIN_FULL);
            sTable->state = BJ_SYNC;
        }
        break;
    case BJ_SYNC:
        if (SyncBlackjackCards())
            sTable->state = (sTable->bjResult == BJ_CONTINUE) ? BJ_ACTION_PROMPT : BJ_RESULT;
        break;
    case BJ_ACTION_PROMPT:
        Blackjack_CanDouble();
        if (gSpecialVar_Result)
        {
            SetChoices(3, COMPOUND_STRING("HIT"), BJ_ACTION_HIT, COMPOUND_STRING("STAND"), BJ_ACTION_STAND,
                       COMPOUND_STRING("DOUBLE"), BJ_ACTION_DOUBLE, NULL, 0);
            DrawChoices(sText_BjMove);
        }
        else
        {
            SetChoices(2, COMPOUND_STRING("HIT"), BJ_ACTION_HIT, COMPOUND_STRING("STAND"), BJ_ACTION_STAND,
                       NULL, 0, NULL, 0);
            DrawChoices(sText_BjMove2);
        }
        sTable->state = BJ_ACTION_INPUT;
        break;
    case BJ_ACTION_INPUT:
        choice = HandleChoiceInput(sTable->numChoices == 3 ? sText_BjMove : sText_BjMove2);
        if (choice != CHOICE_NONE && choice != CHOICE_BACK)
        {
            gSpecialVar_0x8005 = choice;
            Blackjack_Act();
            sTable->bjResult = gSpecialVar_Result;
            FillWindowPixelBuffer(WIN_MSG, PIXEL_FILL(15));
            CopyWindowToVram(WIN_MSG, COPYWIN_FULL);
            sTable->state = BJ_SYNC;
        }
        break;
    case BJ_RESULT:
        DrawBlackjackTop();
        switch (sTable->bjResult)
        {
        case BJ_WIN:
            PlaySE(SE_RG_SHOP);
            PrintMessage(COMPOUND_STRING("You win! Your bet pays double."));
            break;
        case BJ_BLACKJACK:
            PlayFanfare(MUS_SLOTS_WIN);
            PrintMessage(COMPOUND_STRING("Blackjack! It pays 3 to 2!"));
            break;
        case BJ_PUSH:
            PrintMessage(COMPOUND_STRING("A tie! Your bet comes back."));
            break;
        default:
            PrintMessage(COMPOUND_STRING("The dealer wins this hand."));
            break;
        }
        sTable->state = BJ_WAIT_MESSAGE;
        break;
    case BJ_WAIT_MESSAGE:
        if (!IsTextPrinterActiveOnWindow(WIN_MSG))
            sTable->state = BJ_WAIT_A;
        break;
    case BJ_WAIT_A:
        if (JOY_NEW(A_BUTTON | B_BUTTON))
            sTable->state = BJ_BET_PROMPT;
        break;
    }
}

// ---------------------------------------------------------------------------- Hold'em

enum
{
    HE_OPP_PROMPT,
    HE_OPP_INPUT,
    HE_NEW_HAND,
    HE_DEAL_HOLE,
    HE_STEP,
    HE_SYNC,
    HE_SHOW_LOG,
    HE_WAIT_LOG,
    HE_ACTION_PROMPT,
    HE_ACTION_INPUT,
    HE_AGAIN_PROMPT,
    HE_AGAIN_INPUT,
    HE_WAIT_THEN_LEAVE,
};

static const u8 sText_HeOpp[] = _("TEXAS HOLD'EM. How many players?");
static const u8 sText_HeMove[] = _("Your move.");
static const u8 sText_HeAgain[] = _("Play another hand?");

static void DrawHoldemTop(void)
{
    struct Holdem *he = &gCasinoHoldem;
    u8 *end;
    u8 line2[64];
    u32 i, toCall = (he->currentBet > he->roundBet[0]) ? he->currentBet - he->roundBet[0] : 0;

    end = StringCopy(gStringVar1, COMPOUND_STRING("COINS "));
    end = AppendNum(end, GetCoins());
    end = StringCopy(end, COMPOUND_STRING("   POT "));
    end = AppendNum(end, he->pot);
    if (toCall > 0 && !he->handOver)
    {
        end = StringCopy(end, COMPOUND_STRING("   TO CALL "));
        AppendNum(end, toCall);
    }

    end = line2;
    *end = EOS;
    for (i = 1; i < he->numSeats; i++)
    {
        end = StringCopy(end, gCasinoSeatNames[i]);
        end = StringCopy(end, COMPOUND_STRING(" "));
        if (!he->seated[i])
            end = StringCopy(end, COMPOUND_STRING("OUT"));
        else if (he->folded[i] && !he->handOver)
            end = StringCopy(end, COMPOUND_STRING("FOLDED"));
        else
            end = AppendNum(end, he->stack[i]);
        end = StringCopy(end, COMPOUND_STRING("     "));
    }
    PrintTop(gStringVar1, line2);
}

static void HideSeatCards(u32 seat)
{
    if (sTable->holeShown[seat])
    {
        gSprites[sTable->holeSprites[seat][0]].invisible = TRUE;
        gSprites[sTable->holeSprites[seat][1]].invisible = TRUE;
        sTable->holeShown[seat] = FALSE;
    }
}

// Deals new board cards, hides folded hands and shows hands at the showdown. TRUE when done.
static bool32 SyncHoldemCards(void)
{
    struct Holdem *he = &gCasinoHoldem;
    u32 i;

    if (CardsBusy())
        return FALSE;

    for (i = 0; i < he->numSeats; i++)
    {
        if (he->folded[i] && sTable->holeShown[i])
            HideSeatCards(i);
    }
    if (sTable->boardShown < he->boardCount)
    {
        DealCard(he->board[sTable->boardShown], DECK_HE_X, DECK_HE_Y,
                 HE_BOARD_X + sTable->boardShown * HE_BOARD_STEP, HE_BOARD_Y, FALSE, 6);
        sTable->boardShown++;
        return FALSE;
    }
    // showdown: everyone still in shows their cards
    if (he->handOver)
    {
        u32 inHand = 0;
        for (i = 0; i < he->numSeats; i++)
        {
            if (he->seated[i] && !he->folded[i])
                inHand++;
        }
        if (inHand > 1)
        {
            for (i = 1; i < he->numSeats; i++)
            {
                if (sTable->holeShown[i] && !sTable->revealed[i])
                {
                    FlipCardUp(sTable->holeSprites[i][0], he->hole[i][0]);
                    FlipCardUp(sTable->holeSprites[i][1], he->hole[i][1]);
                    sTable->revealed[i] = TRUE;
                    return FALSE;
                }
            }
        }
    }
    return TRUE;
}

static void Holdem_Run(u8 taskId)
{
    struct Holdem *he = &gCasinoHoldem;
    u8 choice;
    u32 i;

    switch (sTable->state)
    {
    case HE_OPP_PROMPT:
        PrintTop(COMPOUND_STRING("TEXAS HOLD'EM   Ante 10, bets 10 / 20"), COMPOUND_STRING("You need 200 coins to sit down."));
        SetChoices(2, COMPOUND_STRING("1"), 1, COMPOUND_STRING("2"), 2, NULL, 0, NULL, 0);
        DrawChoices(sText_HeOpp);
        sTable->state = HE_OPP_INPUT;
        break;
    case HE_OPP_INPUT:
        choice = HandleChoiceInput(sText_HeOpp);
        if (choice == CHOICE_BACK)
        {
            LeaveTable(taskId);
        }
        else if (choice != CHOICE_NONE)
        {
            gSpecialVar_0x8004 = choice;
            Holdem_StartSession();
            sTable->state = HE_NEW_HAND;
        }
        break;
    case HE_NEW_HAND:
        ClearCards();
        Holdem_StartHand();
        sTable->heResult = gSpecialVar_Result;
        if (sTable->heResult == FALSE)
        {
            PrintMessage(COMPOUND_STRING("You need at least 200 coins\nto sit at this table."));
            sTable->state = HE_WAIT_THEN_LEAVE;
            break;
        }
        if (sTable->heResult == 2)
        {
            StringAppend(gStringVar4, COMPOUND_STRING("\pNobody is left to play against.\nYou cleaned out the table!"));
            PrintMessage(gStringVar4);
            sTable->state = HE_WAIT_THEN_LEAVE;
            break;
        }
        sTable->boardShown = 0;
        for (i = 0; i < 3; i++)
        {
            sTable->holeShown[i] = FALSE;
            sTable->revealed[i] = FALSE;
        }
        // two cards each, one round at a time
        {
            s16 delay = 0;
            u32 round;
            for (round = 0; round < 2; round++)
            {
                for (i = 0; i < he->numSeats; i++)
                {
                    if (!he->seated[i])
                        continue;
                    sTable->holeSprites[i][round] = DealCard(he->hole[i][round], DECK_HE_X, DECK_HE_Y,
                                                             sSeatPos[i][0] + round * HE_HOLE_STEP, sSeatPos[i][1],
                                                             i != 0, delay);
                    sTable->holeShown[i] = TRUE;
                    delay += 10;
                }
            }
        }
        DrawHoldemTop();
        sTable->state = HE_DEAL_HOLE;
        break;
    case HE_DEAL_HOLE:
        if (!CardsBusy())
            sTable->state = HE_STEP;
        break;
    case HE_STEP:
        Holdem_Step();
        sTable->heResult = gSpecialVar_Result;
        sTable->state = HE_SYNC;
        break;
    case HE_SYNC:
        if (SyncHoldemCards())
        {
            DrawHoldemTop();
            sTable->state = HE_SHOW_LOG;
        }
        break;
    case HE_SHOW_LOG:
        if (gStringVar4[0] != EOS)
        {
            if (sTable->heResult == HOLDEM_HAND_OVER)
                PlaySE(SE_RG_SHOP);
            PrintMessage(gStringVar4);
            sTable->state = HE_WAIT_LOG;
        }
        else
        {
            sTable->state = (sTable->heResult == HOLDEM_HAND_OVER) ? HE_AGAIN_PROMPT : HE_ACTION_PROMPT;
        }
        break;
    case HE_WAIT_LOG:
        if (!IsTextPrinterActiveOnWindow(WIN_MSG) && JOY_NEW(A_BUTTON | B_BUTTON))
            sTable->state = (sTable->heResult == HOLDEM_HAND_OVER) ? HE_AGAIN_PROMPT : HE_ACTION_PROMPT;
        break;
    case HE_ACTION_PROMPT:
        switch (sTable->heResult)
        {
        case HOLDEM_NEED_CHECK_OR_BET:
            SetChoices(3, COMPOUND_STRING("CHECK"), HOLDEM_ACTION_CHECK_CALL, COMPOUND_STRING("BET"), HOLDEM_ACTION_BET_RAISE,
                       COMPOUND_STRING("FOLD"), HOLDEM_ACTION_FOLD, NULL, 0);
            break;
        case HOLDEM_NEED_CALL_OR_RAISE:
            SetChoices(3, COMPOUND_STRING("CALL"), HOLDEM_ACTION_CHECK_CALL, COMPOUND_STRING("RAISE"), HOLDEM_ACTION_BET_RAISE,
                       COMPOUND_STRING("FOLD"), HOLDEM_ACTION_FOLD, NULL, 0);
            break;
        default:
            SetChoices(2, COMPOUND_STRING("CALL"), HOLDEM_ACTION_CHECK_CALL, COMPOUND_STRING("FOLD"), HOLDEM_ACTION_FOLD,
                       NULL, 0, NULL, 0);
            break;
        }
        DrawChoices(sText_HeMove);
        sTable->state = HE_ACTION_INPUT;
        break;
    case HE_ACTION_INPUT:
        choice = HandleChoiceInput(sText_HeMove);
        if (choice != CHOICE_NONE && choice != CHOICE_BACK)
        {
            gSpecialVar_0x8005 = choice;
            Holdem_PlayerAction();
            DrawHoldemTop();
            sTable->state = HE_STEP;
        }
        break;
    case HE_AGAIN_PROMPT:
        DrawHoldemTop();
        SetChoices(2, COMPOUND_STRING("YES"), 1, COMPOUND_STRING("NO"), 0, NULL, 0, NULL, 0);
        DrawChoices(sText_HeAgain);
        sTable->state = HE_AGAIN_INPUT;
        break;
    case HE_AGAIN_INPUT:
        choice = HandleChoiceInput(sText_HeAgain);
        if (choice == 1)
            sTable->state = HE_NEW_HAND;
        else if (choice == 0 || choice == CHOICE_BACK)
            LeaveTable(taskId);
        break;
    case HE_WAIT_THEN_LEAVE:
        if (!IsTextPrinterActiveOnWindow(WIN_MSG) && JOY_NEW(A_BUTTON | B_BUTTON))
            LeaveTable(taskId);
        break;
    }
}

// ---------------------------------------------------------------------------- main task

static void Task_CasinoTable(u8 taskId)
{
    if (gPaletteFade.active)
        return;
    if (sTable->game == GAME_BLACKJACK)
        Blackjack_Run(taskId);
    else
        Holdem_Run(taskId);
}
