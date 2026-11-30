// Shining Helix intro (plays after the copyright screen, before the title screen; replaces the
// Game Freak logo and the Gengar vs Nidorino fight). Long ago, Deoxys falls from the stars and Lugia,
// the guardian of the sea, rises to meet it. They clash three times, then Lugia seals Deoxys away.
// Press A, B or START to skip to the title screen.
#include "global.h"
#include "bg.h"
#include "decompress.h"
#include "gpu_regs.h"
#include "intro.h"
#include "intro_frlg.h"
#include "m4a.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "palette.h"
#include "random.h"
#include "scanline_effect.h"
#include "sound.h"
#include "sprite.h"
#include "task.h"
#include "title_screen.h"
#include "trig.h"
#include "util.h"
#include "constants/rgb.h"
#include "constants/songs.h"
#include "constants/species.h"

#if IS_FRLG

#define TAG_LUGIA   0x4D60
#define TAG_DEOXYS  0x4D61

// Battle sprites (2 frames each), from the Pokemon graphics data
extern const u32 gMonFrontPic_Lugia[];
extern const u16 gMonPalette_Lugia[];
extern const u32 gMonFrontPic_DeoxysNormal[];
extern const u16 gMonPalette_DeoxysNormal[];

// The starry sky from the title screen
static const u16 sSky_Pal[]   = INCGFX_U16("graphics/title_screen_helix/sky.png", ".gbapal");
static const u8  sSky_Tiles[] = INCGFX_U8("graphics/title_screen_helix/sky.png", ".4bpp.smol");
static const u8  sSky_Map[]   = INCBIN_U8("graphics/title_screen_helix/sky.bin.smolTM");

// ---- Positions (sprite centers) ----
#define DEOXYS_HOME_X   70
#define DEOXYS_HOME_Y   72
#define LUGIA_HOME_X    170
#define LUGIA_HOME_Y    86
#define CLASH_REACH     34  // how far each one lunges toward the middle

#define SCALE_NORMAL    0x180 // 1.5x

// ---- Timeline (frames) ----
#define T_DEOXYS_FALL_END   70
#define T_LUGIA_RISE_START  60
#define T_LUGIA_RISE_END    140
#define T_FACE_OFF_END      190
#define CLASH_LENGTH        56
#define CLASH_HIT           14  // frame of the hit inside a clash
#define NUM_CLASHES         3
#define T_SEAL_START        (T_FACE_OFF_END + CLASH_LENGTH * NUM_CLASHES)
#define T_SEAL_FLASH        (T_SEAL_START + 70)
#define T_LUGIA_LEAVE       (T_SEAL_FLASH + 50)
#define T_END               (T_LUGIA_LEAVE + 80)

static void CB2_IntroHelix(void);
static void VBlankCB_IntroHelix(void);
static void Task_IntroHelix(u8 taskId);

static const struct BgTemplate sBgTemplates[] = {
    {
        .bg = 3,
        .charBaseIndex = 0,
        .mapBaseIndex = 28,
        .screenSize = 0,
        .paletteMode = 0,
        .priority = 3,
        .baseTile = 0
    },
};

static const struct OamData sOam_Mon = {
    .affineMode = ST_OAM_AFFINE_DOUBLE,
    .objMode = ST_OAM_OBJ_NORMAL,
    .shape = SPRITE_SHAPE(64x64),
    .size = SPRITE_SIZE(64x64),
    .priority = 1,
};

static const union AnimCmd sAnim_Frame0[] = { ANIMCMD_FRAME(0, 1), ANIMCMD_END };
static const union AnimCmd sAnim_Frame1[] = { ANIMCMD_FRAME(64, 1), ANIMCMD_END };
static const union AnimCmd *const sAnims_Mon[] = { sAnim_Frame0, sAnim_Frame1 };

static const union AffineAnimCmd sAffineAnim_None[] = { AFFINEANIMCMD_END };
static const union AffineAnimCmd *const sAffineAnims_Mon[] = { sAffineAnim_None };

static const struct SpriteTemplate sSpriteTemplate_Lugia = {
    .tileTag = TAG_LUGIA,
    .paletteTag = TAG_LUGIA,
    .oam = &sOam_Mon,
    .anims = sAnims_Mon,
    .images = NULL,
    .affineAnims = sAffineAnims_Mon,
    .callback = SpriteCallbackDummy
};

static const struct SpriteTemplate sSpriteTemplate_Deoxys = {
    .tileTag = TAG_DEOXYS,
    .paletteTag = TAG_DEOXYS,
    .oam = &sOam_Mon,
    .anims = sAnims_Mon,
    .images = NULL,
    .affineAnims = sAffineAnims_Mon,
    .callback = SpriteCallbackDummy
};

static const struct CompressedSpriteSheet sSheet_Lugia  = {gMonFrontPic_Lugia, 64 * 64 * 2 / 2, TAG_LUGIA};
static const struct CompressedSpriteSheet sSheet_Deoxys = {gMonFrontPic_DeoxysNormal, 64 * 64 * 2 / 2, TAG_DEOXYS};
static const struct SpritePalette sPal_Lugia  = {gMonPalette_Lugia, TAG_LUGIA};
static const struct SpritePalette sPal_Deoxys = {gMonPalette_DeoxysNormal, TAG_DEOXYS};

// Scale is 8.8 fixed point (0x100 = normal size). flip mirrors it left to right.
static void SetSpriteScale(struct Sprite *sprite, s32 scale, bool32 flip)
{
    s32 m;
    if (scale < 8)
        scale = 8;
    m = 0x10000 / scale;
    SetOamMatrix(sprite->oam.matrixNum, flip ? -m : m, 0, 0, m);
}

// Moves smoothly from a to b as t goes 0 -> len
static s32 Ease(s32 a, s32 b, s32 t, s32 len)
{
    if (t <= 0)
        return a;
    if (t >= len)
        return b;
    // smoothstep
    return a + ((b - a) * (3 * t * t * 256 / (len * len) - 2 * t * t * t * 256 / (len * len * len))) / 256;
}

static void SetFlash(u32 amount) // 0-16, brightens the whole screen
{
    SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_ALL | BLDCNT_EFFECT_LIGHTEN);
    SetGpuReg(REG_OFFSET_BLDY, min(amount, 16));
}

void CB2_SetUpIntroHelix(void)
{
    switch (gMain.state)
    {
    default:
        gMain.state = 0;
        // fallthrough
    case 0:
        SetVBlankCallback(NULL);
        ScanlineEffect_Stop();
        InitHeap(gHeap, HEAP_SIZE);
        ResetTasks();
        ResetSpriteData();
        FreeAllSpritePalettes();
        ResetPaletteFade();
        SetGpuReg(REG_OFFSET_DISPCNT, 0);
        SetGpuReg(REG_OFFSET_BLDCNT, 0);
        SetGpuReg(REG_OFFSET_BLDALPHA, 0);
        SetGpuReg(REG_OFFSET_BLDY, 0);
        SetGpuReg(REG_OFFSET_BG3HOFS, 0);
        SetGpuReg(REG_OFFSET_BG3VOFS, 0);
        DmaFill16(3, 0, (void *)VRAM, VRAM_SIZE);
        DmaFill32(3, 0, (void *)OAM, OAM_SIZE);
        DmaFill16(3, 0, (void *)PLTT, PLTT_SIZE);
        ResetBgsAndClearDma3BusyFlags(FALSE);
        InitBgsFromTemplates(0, sBgTemplates, NELEMS(sBgTemplates));
        SetGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_OBJ_1D_MAP | DISPCNT_OBJ_ON);
        break;
    case 1:
        LoadPalette(sSky_Pal, BG_PLTT_ID(0), PLTT_SIZE_4BPP);
        DecompressAndCopyTileDataToVram(3, sSky_Tiles, 0, 0, 0);
        DecompressAndCopyTileDataToVram(3, sSky_Map, 0, 0, 1);
        LoadCompressedSpriteSheet(&sSheet_Lugia);
        LoadCompressedSpriteSheet(&sSheet_Deoxys);
        LoadSpritePalette(&sPal_Lugia);
        LoadSpritePalette(&sPal_Deoxys);
        break;
    case 2:
        if (!FreeTempTileDataBuffersIfPossible())
        {
            u8 taskId = CreateTask(Task_IntroHelix, 0);
            u8 lugia = CreateSprite(&sSpriteTemplate_Lugia, LUGIA_HOME_X, 230, 1);
            u8 deoxys = CreateSprite(&sSpriteTemplate_Deoxys, DEOXYS_HOME_X - 40, -60, 0);

            gSprites[lugia].affineAnimPaused = TRUE;
            gSprites[deoxys].affineAnimPaused = TRUE;
            SetSpriteScale(&gSprites[lugia], SCALE_NORMAL, FALSE);
            SetSpriteScale(&gSprites[deoxys], SCALE_NORMAL, TRUE); // face Lugia
            gTasks[taskId].data[1] = lugia;
            gTasks[taskId].data[2] = deoxys;

            ShowBg(3);
            BlendPalettes(PALETTES_ALL, 16, RGB_BLACK);
            BeginNormalPaletteFade(PALETTES_ALL, 2, 16, 0, RGB_BLACK);
            SetVBlankCallback(VBlankCB_IntroHelix);
            SetMainCallback2(CB2_IntroHelix);
            m4aSongNumStart(MUS_RG_INTRO_FIGHT);
        }
        return;
    }
    gMain.state++;
}

static void CB2_IntroHelix(void)
{
    RunTasks();
    AnimateSprites();
    BuildOamBuffer();
    UpdatePaletteFade();
}

static void VBlankCB_IntroHelix(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

// task data
#define tTimer      data[0]
#define tLugia      data[1]
#define tDeoxys     data[2]
#define tShake      data[3]
#define tFlash      data[4]
#define tLeaving    data[5]

static void LeaveIntro(u8 taskId)
{
    DestroyTask(taskId);
    SetGpuReg(REG_OFFSET_BLDCNT, 0);
    SetGpuReg(REG_OFFSET_BLDY, 0);
    SetVBlankCallback(NULL);
    SetMainCallback2(CB2_InitTitleScreen);
}

static void Task_IntroHelix(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    struct Sprite *lugia = &gSprites[tLugia];
    struct Sprite *deoxys = &gSprites[tDeoxys];
    s32 t = tTimer;
    s32 shakeX = 0, shakeY = 0;
    u32 lugiaGlow = 0, deoxysGlow = 0;

    // Leaving: wait for the fade, then go to the title screen
    if (tLeaving)
    {
        if (!gPaletteFade.active)
            LeaveIntro(taskId);
        return;
    }

    // Skip
    if (t > 10 && JOY_NEW(A_BUTTON | B_BUTTON | START_BUTTON))
    {
        SetFlash(0);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
        FadeOutBGM(4);
        tLeaving = TRUE;
        return;
    }

    // ---- Deoxys falls from the stars ----
    if (t <= T_FACE_OFF_END + 1)
    {
        deoxys->x = Ease(DEOXYS_HOME_X - 40, DEOXYS_HOME_X, t, T_DEOXYS_FALL_END);
        deoxys->y = Ease(-60, DEOXYS_HOME_Y, t, T_DEOXYS_FALL_END);
        lugia->y = Ease(230, LUGIA_HOME_Y, t - T_LUGIA_RISE_START, T_LUGIA_RISE_END - T_LUGIA_RISE_START);
        lugia->x = LUGIA_HOME_X;
    }
    if (t == T_DEOXYS_FALL_END)
    {
        PlaySE(SE_RG_DEOXYS_MOVE);
        tShake = 10;
    }
    if (t == T_DEOXYS_FALL_END + 10)
        PlayCry_Normal(SPECIES_DEOXYS, 0);
    if (t == T_LUGIA_RISE_END)
        PlayCry_Normal(SPECIES_LUGIA, 0);

    // ---- Three clashes ----
    if (t >= T_FACE_OFF_END && t < T_SEAL_START)
    {
        s32 c = (t - T_FACE_OFF_END) % CLASH_LENGTH;
        s32 reach;
        if (c < CLASH_HIT)
            reach = Ease(0, CLASH_REACH, c, CLASH_HIT);
        else
            reach = Ease(CLASH_REACH, 0, c - CLASH_HIT, CLASH_LENGTH - CLASH_HIT - 10);
        deoxys->x = DEOXYS_HOME_X + reach;
        lugia->x = LUGIA_HOME_X - reach;
        deoxys->y = DEOXYS_HOME_Y + reach / 4;
        lugia->y = LUGIA_HOME_Y - reach / 4;
        if (c == CLASH_HIT)
        {
            PlaySE((t - T_FACE_OFF_END) / CLASH_LENGTH == NUM_CLASHES - 1 ? SE_M_EXPLOSION : SE_M_MEGA_KICK);
            tFlash = 16;
            tShake = 16;
            if ((t - T_FACE_OFF_END) / CLASH_LENGTH == 1)
                PlayCry_Normal(SPECIES_LUGIA, 0);
        }
    }

    // ---- Lugia seals Deoxys ----
    if (t >= T_SEAL_START && t < T_SEAL_FLASH)
    {
        s32 s = t - T_SEAL_START;
        lugiaGlow = s * 12 / (T_SEAL_FLASH - T_SEAL_START);
        deoxysGlow = s * 16 / (T_SEAL_FLASH - T_SEAL_START);
        SetSpriteScale(deoxys, Ease(SCALE_NORMAL, 0x20, s, T_SEAL_FLASH - T_SEAL_START), TRUE);
        deoxys->y = DEOXYS_HOME_Y + s / 4;
        if (s == 0)
        {
            PlayCry_Normal(SPECIES_LUGIA, 0);
            PlaySE(SE_RG_DEOXYS_MOVE);
        }
        if (s == 30)
            PlayCry_ByMode(SPECIES_DEOXYS, 0, CRY_MODE_WEAK);
    }
    if (t == T_SEAL_FLASH)
    {
        deoxys->invisible = TRUE;
        PlaySE(SE_M_EXPLOSION);
        tFlash = 16;
        tShake = 20;
    }

    // ---- Lugia rises away ----
    if (t >= T_LUGIA_LEAVE)
    {
        s32 s = t - T_LUGIA_LEAVE;
        lugia->y = Ease(LUGIA_HOME_Y, -70, s, 60);
        if (s == 0)
            PlayCry_Normal(SPECIES_LUGIA, 0);
    }
    if (t == T_END)
    {
        BeginNormalPaletteFade(PALETTES_ALL, 2, 0, 16, RGB_WHITE);
        FadeOutBGM(4);
        tLeaving = TRUE;
    }

    // Hide them while they are far off screen (big sprites would wrap around the screen edges)
    lugia->invisible = (lugia->y > 180 || lugia->y < -20);
    if (t < T_SEAL_FLASH)
        deoxys->invisible = (deoxys->y < -20);

    // ---- Every frame: wings, floating, shaking, flashes, glows ----
    StartSpriteAnimIfDifferent(lugia, (t / 12) % 2);
    StartSpriteAnimIfDifferent(deoxys, (t / 20) % 2);
    lugia->y2 = Sin((t * 4) & 0xFF, 3);
    deoxys->y2 = Sin((t * 3 + 64) & 0xFF, 2);

    if (tShake > 0)
    {
        shakeX = (tShake % 2) ? tShake / 3 : -tShake / 3;
        shakeY = (Random() % 3) - 1;
        tShake--;
    }
    SetGpuReg(REG_OFFSET_BG3HOFS, shakeX);
    SetGpuReg(REG_OFFSET_BG3VOFS, shakeY);
    lugia->x2 = -shakeX;
    deoxys->x2 = -shakeX;

    if (!gPaletteFade.active)
    {
        SetFlash(tFlash);
        if (tFlash > 0)
            tFlash -= 2;
        BlendPalette(OBJ_PLTT_ID(IndexOfSpritePaletteTag(TAG_LUGIA)), 16, lugiaGlow, RGB(31, 31, 31));
        BlendPalette(OBJ_PLTT_ID(IndexOfSpritePaletteTag(TAG_DEOXYS)), 16, deoxysGlow, RGB(26, 16, 31));
    }

    tTimer++;
}

#undef tTimer
#undef tLugia
#undef tDeoxys
#undef tShake
#undef tFlash
#undef tLeaving

#endif // IS_FRLG
