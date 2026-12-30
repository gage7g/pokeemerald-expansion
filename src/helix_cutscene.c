#include "global.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_weather.h"
#include "gpu_regs.h"
#include "overworld.h"
#include "palette.h"
#include "random.h"
#include "script.h"
#include "sound.h"
#include "sprite.h"
#include "task.h"
#include "trig.h"
#include "constants/rgb.h"
#include "constants/songs.h"

// Shining Helix: small effects for the overworld cutscenes.

#define ALARM_RED       RGB(31, 2, 2)
#define ALARM_STRENGTH  8 // out of 16

#define tState      data[0]
#define tPulsesLeft data[1]
#define tTimer      data[2]

static void Task_AlarmPulses(u8 taskId)
{
    s16 *data = gTasks[taskId].data;

    switch (tState)
    {
    case 0: // to red
        if (BeginNormalPaletteFade(PALETTES_ALL, 1, 0, ALARM_STRENGTH, ALARM_RED))
        {
            PlaySE(SE_ARENA_TIMEUP1);
            tState++;
        }
        break;
    case 1: // back to normal
        if (!gPaletteFade.active && BeginNormalPaletteFade(PALETTES_ALL, 1, ALARM_STRENGTH, 0, ALARM_RED))
        {
            tTimer = 0;
            tState++;
        }
        break;
    case 2: // short pause, then the next pulse
        if (gPaletteFade.active || ++tTimer < 12)
            break;
        if (--tPulsesLeft > 0)
        {
            tState = 0;
        }
        else
        {
            DestroyTask(taskId);
            ScriptContext_Enable();
        }
        break;
    }
}

// Script native: the screen pulses red with an alarm sound, VAR_0x8004 times.
// Use with: callnative Script_AlarmPulses, waitstate=1 (no message box open).
void Script_AlarmPulses(void)
{
    u8 taskId = CreateTask(Task_AlarmPulses, 8);

    gTasks[taskId].tPulsesLeft = gSpecialVar_0x8004;
}

#undef tState
#undef tPulsesLeft
#undef tTimer

// The effects below are all called with: callnative Script_X, waitstate=1
// They read their VAR_0x8004-VAR_0x8006 values once at the start. If something is missing (object, sprite
// slot, tiles, palette) that part just doesn't show, and the script still goes on. Nothing is kept in RAM:
// everything is in task/sprite data, so loading a new map or coming back from a battle or menu clears it all.

#define TAG_FX_ENERGY   0x9C00 // palette, light: not dimmed at night or by weather (BLEND_IMMUNE_FLAG)
#define TAG_FX_SMOKE    0x1C00 // palette and tiles
#define TAG_FX_EMBER    0x9C01
#define TAG_FX_ARC_H    0x9C02
#define TAG_FX_ARC_V    0x9C03
#define TAG_FX_SPARKLE  0x9C04

static const u32 sMeteorGfx[] = INCGFX_U32("graphics/cutscene_fx/meteor.png", ".4bpp", "-mwidth 8 -mheight 8");
static const u32 sEmberGfx[] = INCGFX_U32("graphics/cutscene_fx/ember.png", ".4bpp");
static const u32 sSmokeGfx[] = INCGFX_U32("graphics/cutscene_fx/smoke.png", ".4bpp", "-mwidth 2 -mheight 2");
static const u32 sArcHGfx[] = INCGFX_U32("graphics/cutscene_fx/arc_h.png", ".4bpp", "-mwidth 2 -mheight 4");
static const u32 sArcVGfx[] = INCGFX_U32("graphics/cutscene_fx/arc_v.png", ".4bpp", "-mwidth 4 -mheight 2");
static const u32 sSparkleGfx[] = INCGFX_U32("graphics/cutscene_fx/sparkle.png", ".4bpp", "-mwidth 2 -mheight 2");
static const u16 sEnergyPal[] = INCGFX_U16("graphics/cutscene_fx/meteor.png", ".gbapal");
static const u16 sSmokePal[] = INCGFX_U16("graphics/cutscene_fx/smoke.png", ".gbapal");

static const struct SpritePalette sSpritePalette_Energy = {sEnergyPal, TAG_FX_ENERGY};
static const struct SpritePalette sSpritePalette_Smoke = {sSmokePal, TAG_FX_SMOKE};

static const struct SpriteSheet sSpriteSheet_Ember = {sEmberGfx, sizeof(sEmberGfx), TAG_FX_EMBER};
static const struct SpriteSheet sSpriteSheet_Smoke = {sSmokeGfx, sizeof(sSmokeGfx), TAG_FX_SMOKE};
static const struct SpriteSheet sSpriteSheet_ArcH = {sArcHGfx, sizeof(sArcHGfx), TAG_FX_ARC_H};
static const struct SpriteSheet sSpriteSheet_ArcV = {sArcVGfx, sizeof(sArcVGfx), TAG_FX_ARC_V};
static const struct SpriteSheet sSpriteSheet_Sparkle = {sSparkleGfx, sizeof(sSparkleGfx), TAG_FX_SPARKLE};

#define FX_OAM(dimensions)                  \
{                                           \
    .shape = SPRITE_SHAPE(dimensions),      \
    .size = SPRITE_SIZE(dimensions),        \
    .priority = 1,                          \
}

static const struct OamData sOam_8x8 = FX_OAM(8x8);
static const struct OamData sOam_16x16 = FX_OAM(16x16);
static const struct OamData sOam_16x32 = FX_OAM(16x32);
static const struct OamData sOam_32x16 = FX_OAM(32x16);
static const struct OamData sOam_64x64 = FX_OAM(64x64);

static void FreeFxGfxIfUnused(const struct SpriteTemplate *template)
{
    u32 i;
    u32 palNum = IndexOfSpritePaletteTag(template->paletteTag);
    bool32 tilesUsed = FALSE, palUsed = FALSE;

    for (i = 0; i < MAX_SPRITES; i++)
    {
        if (!gSprites[i].inUse)
            continue;
        if (gSprites[i].template == template)
            tilesUsed = TRUE;
        if (gSprites[i].oam.paletteNum == palNum)
            palUsed = TRUE;
    }

    if (!tilesUsed && template->tileTag != TAG_NONE)
        FreeSpriteTilesByTag(template->tileTag);
    if (!palUsed)
        FreeSpritePaletteByTag(template->paletteTag);
}

// Creates an effect sprite and loads its tiles and palette if they aren't there yet.
// Returns MAX_SPRITES (with nothing left behind) if anything doesn't fit.
static u32 CreateFxSprite(const struct SpriteTemplate *template, const struct SpriteSheet *sheet, s32 x, s32 y)
{
    u32 spriteId = MAX_SPRITES;

    if (IndexOfSpritePaletteTag(template->paletteTag) == 0xFF)
    {
        u32 palNum = LoadSpritePalette(template->paletteTag == TAG_FX_SMOKE ? &sSpritePalette_Smoke : &sSpritePalette_Energy);

        if (palNum == 0xFF)
            return MAX_SPRITES;
        UpdateSpritePaletteWithWeather(palNum, FALSE);
    }

    if (sheet != NULL && GetSpriteTileStartByTag(sheet->tag) == TAG_NONE)
        LoadSpriteSheet(sheet);
    if (sheet == NULL || GetSpriteTileStartByTag(sheet->tag) != TAG_NONE)
        spriteId = CreateSpriteUnchecked(template, x, y, 0);
    if (spriteId == MAX_SPRITES)
        FreeFxGfxIfUnused(template);
    return spriteId;
}

static void DestroyFxSprite(struct Sprite *sprite)
{
    const struct SpriteTemplate *template = sprite->template;

    DestroySprite(sprite);
    FreeFxGfxIfUnused(template);
}

// Starts the task of an effect. If all task slots are taken, the effect is skipped: the script steps
// over the waitstate that follows the callnative, because nothing would ever wake it up again.
#define SCRIPT_CMD_WAITSTATE 0x27 // see data/script_cmd_table.inc

static u32 CreateFxTask(struct ScriptContext *ctx, TaskFunc func)
{
    u32 i;

    for (i = 0; i < NUM_TASKS; i++)
    {
        if (!gTasks[i].isActive)
            break;
    }
    if (i == NUM_TASKS)
    {
        if (*ctx->scriptPtr == SCRIPT_CMD_WAITSTATE)
            ctx->scriptPtr++;
        return TASK_NONE;
    }
    // After the weather task (80), so that the weather can't overwrite our palettes.
    return CreateTask(func, 90);
}

static void EndFxTask(u8 taskId)
{
    DestroyTask(taskId);
    ScriptContext_Enable();
}

static struct ObjectEvent *GetFxObject(u32 localId)
{
    u8 objectEventId;

    if (TryGetObjectEventIdByLocalIdAndMap(localId, gSaveBlock1Ptr->location.mapNum, gSaveBlock1Ptr->location.mapGroup, &objectEventId))
        return NULL;
    return &gObjectEvents[objectEventId];
}

// The middle of the object's sprite, for sprites with coordOffsetEnabled (they move along with the camera).
static bool32 GetFxObjectPos(u32 localId, s32 *x, s32 *y)
{
    struct ObjectEvent *objectEvent = GetFxObject(localId);
    struct Sprite *sprite;

    if (objectEvent == NULL || objectEvent->spriteId >= MAX_SPRITES)
        return FALSE;
    sprite = &gSprites[objectEvent->spriteId];
    *x = sprite->x + sprite->x2;
    *y = sprite->y + sprite->y2;
    return TRUE;
}

#define tFrames data[0]

static void Task_WaitForFx(u8 taskId)
{
    if (--gTasks[taskId].tFrames <= 0)
        EndFxTask(taskId);
}

// Lets the script wait while sprites that need no task play on their own.
static void WaitForFx(struct ScriptContext *ctx, u32 frames)
{
    u32 taskId = CreateFxTask(ctx, Task_WaitForFx);

    if (taskId != TASK_NONE)
        gTasks[taskId].tFrames = frames;
}

#undef tFrames

// ---- Film bars ----
// The overworld shows everything inside window 0, and only BG0 (message boxes, menus) outside of it on a
// black backdrop. Window 0 normally covers the whole screen, so making it less tall gives two black bars
// that text still draws over. The register itself remembers whether the bars are in, and every map load
// (and return from a battle or menu) puts it back to the full screen.

#define BAR_HEIGHT      18
#define BAR_FRAMES      16
#define WIN0V_NO_BARS   0xFF // as InitOverworldGraphicsRegisters sets it

#define tFrom   data[0]
#define tTo     data[1]
#define tTimer  data[2]

static u32 GetCutsceneBarHeight(void)
{
    u32 height = GetGpuReg(REG_OFFSET_WIN0V) >> 8;

    return height <= BAR_HEIGHT ? height : 0;
}

static void SetCutsceneBarHeight(u32 height)
{
    SetGpuReg(REG_OFFSET_WIN0V, height == 0 ? WIN0V_NO_BARS : WIN_RANGE(height, DISPLAY_HEIGHT - height));
}

static void Task_CutsceneBars(u8 taskId)
{
    s16 *data = gTasks[taskId].data;

    if (tFrom != tTo && tTimer < BAR_FRAMES)
    {
        tTimer++;
        SetCutsceneBarHeight(tFrom + (tTo - tFrom) * gSineTable[tTimer * 64 / BAR_FRAMES] / 256);
    }
    else
    {
        EndFxTask(taskId);
    }
}

static void StartCutsceneBars(struct ScriptContext *ctx, u32 height)
{
    u32 taskId = CreateFxTask(ctx, Task_CutsceneBars);

    if (taskId == TASK_NONE)
    {
        SetCutsceneBarHeight(height);
        return;
    }
    gTasks[taskId].tFrom = GetCutsceneBarHeight();
    gTasks[taskId].tTo = height;
}

// Script native: black film bars slide in at the top and bottom and stay until BarsOut or the next map.
void Script_CutsceneBarsIn(struct ScriptContext *ctx)
{
    StartCutsceneBars(ctx, BAR_HEIGHT);
}

// Script native: the film bars slide out again. Does nothing if there are none.
void Script_CutsceneBarsOut(struct ScriptContext *ctx)
{
    StartCutsceneBars(ctx, 0);
}

#undef tFrom
#undef tTo
#undef tTimer

// ---- Whole picture toward a color ----
// Unlike BeginNormalPaletteFade this keeps the night and weather colors of the map, an open message box
// stays readable, and the film bars stay black.

#define GLOW_FRAMES     40 // one pulse
#define FLASH_IN        4
#define FLASH_HOLD      6
#define FLASH_FRAMES    (FLASH_IN + FLASH_HOLD + 32)

#define tState          data[0]
#define tPulsesLeft     data[1]
#define tColor          data[2]
#define tStrength       data[3]
#define tTimer          data[4]
#define tCoeff          data[5]
#define tWeatherState   data[6]

static void TintPicture(u32 coeff, u32 color)
{
    u32 i;

    // Start again from the untinted picture.
    CpuFastCopy(gPlttBufferUnfaded, gPlttBufferFaded, PLTT_SIZE);
    ApplyWeatherColorMapToPals(0, 32);
    if (gWeatherPtr->currWeather == WEATHER_FOG_HORIZONTAL)
    {
        for (i = 0; i < gWeatherPtr->lightenedFogSpritePalsCount; i++)
        {
            u32 palNum = gWeatherPtr->lightenedFogSpritePals[i];

            if (palNum >= 16 && !IS_BLEND_IMMUNE_TAG(GetSpritePaletteTagByPaletteNum(palNum - 16)))
                BlendPalettesFine(1, &gPlttBufferFaded[PLTT_ID(palNum)], &gPlttBufferFaded[PLTT_ID(palNum)], min((gTimeOfDay + 1) * 4, 12), RGB(28, 31, 28));
        }
    }

    if (coeff != 0)
    {
        BlendPalettesFine(PALETTES_MAP | PALETTES_OBJECTS, gPlttBufferFaded, gPlttBufferFaded, coeff, color);
        if (GetCutsceneBarHeight() != 0)
            gPlttBufferFaded[0] = RGB_BLACK;
    }
}

static u32 GetTintStrength(s16 *data)
{
    if (tPulsesLeft != 0) // glow: smooth cosine wave from 0 to full strength and back
        return tStrength * (256 - Cos(tTimer * 256 / GLOW_FRAMES, 256)) / 512;
    if (tTimer < FLASH_IN)
        return tTimer * 16 / FLASH_IN;
    if (tTimer < FLASH_IN + FLASH_HOLD)
        return 16;
    return (FLASH_FRAMES - tTimer) / 2;
}

static void Task_TintPicture(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    u32 coeff;

    switch (tState)
    {
    case 0: // let a running fade finish first
        if (gPaletteFade.active || !IsWeatherNotFadingIn())
            break;
        if (gWeatherPtr->palProcessingState == WEATHER_PAL_STATE_SCREEN_FADING_OUT)
        {
            // The screen is faded out: there is no picture to tint.
            EndFxTask(taskId);
            break;
        }
        // Keeps the weather and the clock from changing the palettes in the meantime.
        tWeatherState = gWeatherPtr->palProcessingState;
        gWeatherPtr->palProcessingState = WEATHER_PAL_STATE_SCREEN_FADING_OUT;
        tState++;
        // fallthrough
    case 1:
        if (++tTimer >= (tPulsesLeft != 0 ? GLOW_FRAMES : FLASH_FRAMES))
        {
            tTimer = 0;
            if (tPulsesLeft == 0 || --tPulsesLeft == 0)
            {
                TintPicture(0, 0);
                gWeatherPtr->palProcessingState = tWeatherState;
                EndFxTask(taskId);
                break;
            }
        }
        coeff = GetTintStrength(data);
        if (coeff != tCoeff)
        {
            TintPicture(coeff, tColor);
            tCoeff = coeff;
        }
        break;
    }
}

// Script native: the picture pulses toward color VAR_0x8005 (RGB), VAR_0x8004 times, strength VAR_0x8006 (0-16).
void Script_GlowPulse(struct ScriptContext *ctx)
{
    u32 pulses = gSpecialVar_0x8004;
    u32 taskId;

    if (pulses == 0 || gSpecialVar_0x8006 == 0)
    {
        WaitForFx(ctx, 1);
        return;
    }
    taskId = CreateFxTask(ctx, Task_TintPicture);
    if (taskId == TASK_NONE)
        return;
    gTasks[taskId].tPulsesLeft = min(pulses, 100);
    gTasks[taskId].tColor = gSpecialVar_0x8005 & RGB_WHITE;
    gTasks[taskId].tStrength = min(gSpecialVar_0x8006, 16);
}

// Turns a finished effect task into a white flash, which then lets the script go on.
static void StartWhiteFlash(u8 taskId)
{
    s16 *data = gTasks[taskId].data;

    memset(data, 0, sizeof(gTasks[taskId].data));
    tColor = RGB_WHITE;
    gTasks[taskId].func = Task_TintPicture;
}

#undef tState
#undef tPulsesLeft
#undef tColor
#undef tStrength
#undef tTimer
#undef tCoeff
#undef tWeatherState

// ---- Meteor ----

#define METEOR_FRAMES   48
#define METEOR_HEAD_X   18 // where the middle of the rock is in the 64x64 picture
#define METEOR_HEAD_Y   46

#define ANIM_METEOR(size)                       \
{                                               \
    ANIMCMD_FRAME((size) * 4 + 0, 3),           \
    ANIMCMD_FRAME((size) * 4 + 1, 3),           \
    ANIMCMD_FRAME((size) * 4 + 2, 3),           \
    ANIMCMD_FRAME((size) * 4 + 3, 3),           \
    ANIMCMD_JUMP(0),                            \
}

static const union AnimCmd sAnim_MeteorSmall[] = ANIM_METEOR(0);
static const union AnimCmd sAnim_MeteorMedium[] = ANIM_METEOR(1);
static const union AnimCmd sAnim_MeteorLarge[] = ANIM_METEOR(2);

static const union AnimCmd *const sAnims_Meteor[] =
{
    sAnim_MeteorSmall,
    sAnim_MeteorMedium,
    sAnim_MeteorLarge,
};

static const struct SpriteFrameImage sPicTable_Meteor[] =
{
    overworld_frame(sMeteorGfx, 8, 8, 0),
    overworld_frame(sMeteorGfx, 8, 8, 1),
    overworld_frame(sMeteorGfx, 8, 8, 2),
    overworld_frame(sMeteorGfx, 8, 8, 3),
    overworld_frame(sMeteorGfx, 8, 8, 4),
    overworld_frame(sMeteorGfx, 8, 8, 5),
    overworld_frame(sMeteorGfx, 8, 8, 6),
    overworld_frame(sMeteorGfx, 8, 8, 7),
    overworld_frame(sMeteorGfx, 8, 8, 8),
    overworld_frame(sMeteorGfx, 8, 8, 9),
    overworld_frame(sMeteorGfx, 8, 8, 10),
    overworld_frame(sMeteorGfx, 8, 8, 11),
};

static const union AnimCmd sAnim_Ember[] =
{
    ANIMCMD_FRAME(0, 5),
    ANIMCMD_FRAME(1, 6),
    ANIMCMD_FRAME(2, 7),
    ANIMCMD_FRAME(3, 6),
    ANIMCMD_END,
};

static const union AnimCmd *const sAnims_Ember[] =
{
    sAnim_Ember,
};

#define sSpeedX     data[0] // in 1/16 pixels
#define sSpeedY     data[1]
#define sTimer      data[2]

static void SpriteCB_Ember(struct Sprite *sprite)
{
    sprite->sTimer++;
    sprite->x2 = sprite->sSpeedX * sprite->sTimer / 16;
    sprite->y2 = sprite->sSpeedY * sprite->sTimer / 16 + sprite->sTimer * sprite->sTimer / 64;
    if (sprite->animEnded)
        DestroyFxSprite(sprite);
}

static const struct SpriteTemplate sSpriteTemplate_Ember =
{
    .tileTag = TAG_FX_EMBER,
    .paletteTag = TAG_FX_ENERGY,
    .oam = &sOam_8x8,
    .anims = sAnims_Ember,
    .callback = SpriteCB_Ember,
};

static void CreateEmber(s32 x, s32 y)
{
    u32 spriteId = CreateFxSprite(&sSpriteTemplate_Ember, &sSpriteSheet_Ember, x, y);

    if (spriteId == MAX_SPRITES)
        return;
    gSprites[spriteId].subpriority = 1; // behind the meteor
    gSprites[spriteId].sSpeedX = Random() % 17 - 4;
    gSprites[spriteId].sSpeedY = -(Random() % 13);
}

#undef sSpeedX
#undef sSpeedY
#undef sTimer

#define sTargetX    data[0]
#define sTargetY    data[1]
#define sDistance   data[2]
#define sTimer      data[3]

static void SpriteCB_Meteor(struct Sprite *sprite)
{
    s32 t = min(sprite->sTimer + 1, METEOR_FRAMES);
    // Starts at half and ends at one and a half times the average speed.
    s32 left = sprite->sDistance - sprite->sDistance * t * (t + METEOR_FRAMES) / (2 * METEOR_FRAMES * METEOR_FRAMES);
    s32 headX = sprite->sTargetX + left;
    s32 headY = sprite->sTargetY - left;

    if (++sprite->sTimer > METEOR_FRAMES + FLASH_IN) // it stays at the target until the screen is white
    {
        DestroyFxSprite(sprite);
        return;
    }
    sprite->x = headX - METEOR_HEAD_X + 32;
    sprite->y = headY - METEOR_HEAD_Y + 32;
    StartSpriteAnimIfDifferent(sprite, (t - 1) * ARRAY_COUNT(sAnims_Meteor) / METEOR_FRAMES);
    if (t < METEOR_FRAMES && t % 4 == 0)
        CreateEmber(headX + 8 + Random() % 16, headY - 8 - Random() % 16);
}

static const struct SpriteTemplate sSpriteTemplate_Meteor =
{
    .tileTag = TAG_NONE, // only the current frame is in VRAM
    .paletteTag = TAG_FX_ENERGY,
    .oam = &sOam_64x64,
    .anims = sAnims_Meteor,
    .images = sPicTable_Meteor,
    .callback = SpriteCB_Meteor,
};

#define tTimer data[0]

static void Task_MeteorFall(u8 taskId)
{
    if (++gTasks[taskId].tTimer < METEOR_FRAMES)
        return;
    PlaySE(SE_M_SELF_DESTRUCT);
    StartWhiteFlash(taskId);
}

#undef tTimer

// Script native: a burning meteor flies from the upper right to the screen point VAR_0x8004, VAR_0x8005
// (in pixels, 0-239 and 0-159). The screen flashes white with a bang when it hits.
void Script_MeteorFall(struct ScriptContext *ctx)
{
    s32 x = min(gSpecialVar_0x8004, DISPLAY_WIDTH);
    s32 y = min(gSpecialVar_0x8005, DISPLAY_HEIGHT);
    // It starts just outside the nearest edge on its diagonal path.
    s32 distance = min(y, DISPLAY_WIDTH - x) + 12;
    u32 spriteId;

    if (CreateFxTask(ctx, Task_MeteorFall) == TASK_NONE)
        return;
    spriteId = CreateFxSprite(&sSpriteTemplate_Meteor, NULL, x + distance - METEOR_HEAD_X + 32, y - distance - METEOR_HEAD_Y + 32);
    if (spriteId == MAX_SPRITES)
        return;
    gSprites[spriteId].sTargetX = x;
    gSprites[spriteId].sTargetY = y;
    gSprites[spriteId].sDistance = distance;
}

#undef sTargetX
#undef sTargetY
#undef sDistance
#undef sTimer

// ---- Smoke ----

#define SMOKE_INTERVAL  8  // frames between two puffs

static const union AnimCmd sAnim_Smoke[] =
{
    ANIMCMD_FRAME(4 * 0, 6),
    ANIMCMD_FRAME(4 * 1, 9),
    ANIMCMD_FRAME(4 * 2, 10),
    ANIMCMD_FRAME(4 * 3, 9),
    ANIMCMD_FRAME(4 * 4, 8),
    ANIMCMD_END,
};

static const union AnimCmd *const sAnims_Smoke[] =
{
    sAnim_Smoke,
};

#define sTimer      data[0]
#define sPhase      data[1]

static void SpriteCB_Smoke(struct Sprite *sprite)
{
    s32 t = ++sprite->sTimer;

    sprite->y2 = -t + t * t / 128; // slows down while it rises, about 29 pixels in all
    sprite->x2 = Sin((sprite->sPhase + t * 3) & 0xFF, 3);
    if (sprite->animEnded)
        DestroyFxSprite(sprite);
}

static const struct SpriteTemplate sSpriteTemplate_Smoke =
{
    .tileTag = TAG_FX_SMOKE,
    .paletteTag = TAG_FX_SMOKE,
    .oam = &sOam_16x16,
    .anims = sAnims_Smoke,
    .callback = SpriteCB_Smoke,
};

#define tLocalId    data[0]
#define tFrames     data[1] // unsigned
#define tTimer      data[2]
#define tBackground data[3]

static void Task_SmokePuffs(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    s32 x = 0, y = 0;

    // In the background: the script goes on right after the waitstate.
    if (tBackground == 1)
    {
        tBackground = 2;
        ScriptContext_Enable();
    }

    if ((u16)tFrames == 0 || !GetFxObjectPos(tLocalId, &x, &y)) // done, or the object is gone
    {
        if (tBackground)
            DestroyTask(taskId);
        else
            EndFxTask(taskId);
        return;
    }
    tFrames--;

    if (tTimer == 0)
    {
        u32 spriteId = CreateFxSprite(&sSpriteTemplate_Smoke, &sSpriteSheet_Smoke, x + Random() % 11 - 5, y - 2 - Random() % 5);

        if (spriteId != MAX_SPRITES)
        {
            gSprites[spriteId].coordOffsetEnabled = TRUE;
            gSprites[spriteId].hFlip = Random() & 1;
            gSprites[spriteId].sPhase = Random() & 0xFF;
        }
        tTimer = SMOKE_INTERVAL;
    }
    tTimer--;
}

// Script native: small smoke puffs rise from object VAR_0x8004 for VAR_0x8005 frames.
// If VAR_0x8006 is 0 the script goes on at once and the smoke runs in the background.
void Script_SmokePuffs(struct ScriptContext *ctx)
{
    u32 taskId = CreateFxTask(ctx, Task_SmokePuffs);

    if (taskId == TASK_NONE)
        return;
    gTasks[taskId].tLocalId = gSpecialVar_0x8004;
    gTasks[taskId].tFrames = gSpecialVar_0x8005;
    gTasks[taskId].tBackground = (gSpecialVar_0x8006 == 0);
}

#undef sTimer
#undef sPhase
#undef tLocalId
#undef tFrames
#undef tTimer
#undef tBackground

// ---- Sparkles ----

#define SPARKLE_FRAMES      36
#define SPARKLE_DELAY       8  // of the inner ring
#define NUM_SPARKLES_OUTER  12
#define NUM_SPARKLES_INNER  6

#define ANIM_SPARKLE(color)                     \
{                                               \
    ANIMCMD_FRAME(4 * ((color) * 5 + 0), 3),    \
    ANIMCMD_FRAME(4 * ((color) * 5 + 1), 5),    \
    ANIMCMD_FRAME(4 * ((color) * 5 + 2), 10),   \
    ANIMCMD_FRAME(4 * ((color) * 5 + 3), 9),    \
    ANIMCMD_FRAME(4 * ((color) * 5 + 4), 9),    \
    ANIMCMD_END,                                \
}

static const union AnimCmd sAnim_SparkleViolet[] = ANIM_SPARKLE(0);
static const union AnimCmd sAnim_SparkleGold[] = ANIM_SPARKLE(1);

static const union AnimCmd sAnim_Spark[] =
{
    ANIMCMD_FRAME(4 * 0, 2),
    ANIMCMD_FRAME(4 * 2, 3),
    ANIMCMD_FRAME(4 * 3, 2),
    ANIMCMD_FRAME(4 * 4, 2),
    ANIMCMD_END,
};

static const union AnimCmd *const sAnims_Sparkle[] =
{
    sAnim_SparkleViolet,
    sAnim_SparkleGold,
    sAnim_Spark,
};

#define sAngle      data[0]
#define sRadius     data[1]
#define sDelay      data[2]
#define sTimer      data[3]

static void SpriteCB_Sparkle(struct Sprite *sprite)
{
    s32 left, radius;

    if (sprite->sDelay != 0)
    {
        sprite->sDelay--;
        sprite->animBeginning = TRUE; // holds the animation at its start
        return;
    }
    sprite->invisible = FALSE;

    // Fast at first, then slower, with a slight swirl.
    sprite->sTimer++;
    left = max(SPARKLE_FRAMES - sprite->sTimer, 0);
    radius = sprite->sRadius - sprite->sRadius * left * left / (SPARKLE_FRAMES * SPARKLE_FRAMES);
    sprite->x2 = Cos((sprite->sAngle + sprite->sTimer / 2) & 0xFF, radius);
    sprite->y2 = Sin((sprite->sAngle + sprite->sTimer / 2) & 0xFF, radius);
    if (sprite->animEnded)
        DestroyFxSprite(sprite);
}

static const struct SpriteTemplate sSpriteTemplate_Sparkle =
{
    .tileTag = TAG_FX_SPARKLE,
    .paletteTag = TAG_FX_ENERGY,
    .oam = &sOam_16x16,
    .anims = sAnims_Sparkle,
    .callback = SpriteCB_Sparkle,
};

static void CreateSparkle(s32 x, s32 y, u32 animNum, u32 angle, u32 radius, u32 delay)
{
    u32 spriteId = CreateFxSprite(&sSpriteTemplate_Sparkle, &sSpriteSheet_Sparkle, x, y);
    struct Sprite *sprite = &gSprites[spriteId];

    if (spriteId == MAX_SPRITES)
        return;
    sprite->coordOffsetEnabled = TRUE;
    sprite->sAngle = angle;
    sprite->sRadius = radius;
    sprite->sDelay = delay;
    sprite->invisible = TRUE;
    StartSpriteAnim(sprite, animNum);
}

#undef sAngle
#undef sRadius
#undef sDelay
#undef sTimer

// Script native: a ring of violet and gold sparkles bursts out of object VAR_0x8004.
void Script_SparkleBurst(struct ScriptContext *ctx)
{
    s32 x = 0, y = 0;
    u32 i;

    if (!GetFxObjectPos(gSpecialVar_0x8004, &x, &y))
    {
        WaitForFx(ctx, 1);
        return;
    }
    for (i = 0; i < NUM_SPARKLES_OUTER; i++)
        CreateSparkle(x, y, i % 2, i * 256 / NUM_SPARKLES_OUTER, 40, 0);
    for (i = 0; i < NUM_SPARKLES_INNER; i++)
        CreateSparkle(x, y, (i + 1) % 2, i * 256 / NUM_SPARKLES_INNER + 10, 22, SPARKLE_DELAY);
    WaitForFx(ctx, SPARKLE_FRAMES + SPARKLE_DELAY + 2);
}

// ---- Lightning ----
// A bolt is a chain of 16 pixel long pieces along the longer axis. Each piece has two shapes for every
// sideways step of 0, 4, 8, 12 or 16 pixels; flipping them gives the other directions.

#define ARC_FRAMES      5  // how long one bolt shape stays
#define ARC_MAX_PIECES  15
#define ARC_STEP        4  // pixels
#define ARC_MAX_STEPS   4  // sideways per piece

#define ANIM_ARC(n)                 \
{                                   \
    ANIMCMD_FRAME((n) * 8, 1),      \
    ANIMCMD_END,                    \
}

static const union AnimCmd sAnim_Arc0[] = ANIM_ARC(0);
static const union AnimCmd sAnim_Arc1[] = ANIM_ARC(1);
static const union AnimCmd sAnim_Arc2[] = ANIM_ARC(2);
static const union AnimCmd sAnim_Arc3[] = ANIM_ARC(3);
static const union AnimCmd sAnim_Arc4[] = ANIM_ARC(4);
static const union AnimCmd sAnim_Arc5[] = ANIM_ARC(5);
static const union AnimCmd sAnim_Arc6[] = ANIM_ARC(6);
static const union AnimCmd sAnim_Arc7[] = ANIM_ARC(7);
static const union AnimCmd sAnim_Arc8[] = ANIM_ARC(8);
static const union AnimCmd sAnim_Arc9[] = ANIM_ARC(9);

static const union AnimCmd *const sAnims_Arc[] =
{
    sAnim_Arc0,
    sAnim_Arc1,
    sAnim_Arc2,
    sAnim_Arc3,
    sAnim_Arc4,
    sAnim_Arc5,
    sAnim_Arc6,
    sAnim_Arc7,
    sAnim_Arc8,
    sAnim_Arc9,
};

#define sTimer      data[0]

// The next bolt is created in the frame in which this one goes away, so the tiles stay loaded.
static void SpriteCB_Arc(struct Sprite *sprite)
{
    if (++sprite->sTimer > ARC_FRAMES)
        DestroyFxSprite(sprite);
}

#undef sTimer

static const struct SpriteTemplate sSpriteTemplate_ArcH =
{
    .tileTag = TAG_FX_ARC_H,
    .paletteTag = TAG_FX_ENERGY,
    .oam = &sOam_16x32,
    .anims = sAnims_Arc,
    .callback = SpriteCB_Arc,
};

static const struct SpriteTemplate sSpriteTemplate_ArcV =
{
    .tileTag = TAG_FX_ARC_V,
    .paletteTag = TAG_FX_ENERGY,
    .oam = &sOam_32x16,
    .anims = sAnims_Arc,
    .callback = SpriteCB_Arc,
};

static void CreateArcPiece(bool32 vertical, s32 along, s32 across, s32 steps, bool32 backward)
{
    u32 spriteId;
    struct Sprite *sprite;

    if (vertical)
        spriteId = CreateFxSprite(&sSpriteTemplate_ArcV, &sSpriteSheet_ArcV, across, along);
    else
        spriteId = CreateFxSprite(&sSpriteTemplate_ArcH, &sSpriteSheet_ArcH, along, across);
    if (spriteId == MAX_SPRITES)
        return;

    sprite = &gSprites[spriteId];
    sprite->coordOffsetEnabled = TRUE;
    sprite->hFlip = vertical ? (steps < 0) : backward;
    sprite->vFlip = vertical ? backward : (steps < 0);
    StartSpriteAnim(sprite, abs(steps) * 2 + Random() % 2);
}

static void CreateBolt(s32 x0, s32 y0, s32 x1, s32 y1)
{
    bool32 vertical = abs(y1 - y0) > abs(x1 - x0);
    s32 along = vertical ? y0 : x0;
    s32 across = vertical ? x0 : y0;
    s32 length = vertical ? y1 - y0 : x1 - x0;
    s32 stepsLeft = (vertical ? x1 - x0 : y1 - y0) / ARC_STEP;
    s32 direction = length < 0 ? -1 : 1;
    s32 pieces;

    length = abs(length);
    pieces = min((length + 8) / 16, ARC_MAX_PIECES);
    along += direction * ((length - pieces * 16) / 2 + 8);
    stepsLeft = min(max(stepsLeft, -ARC_MAX_STEPS * pieces), ARC_MAX_STEPS * pieces);

    for (; pieces > 0; pieces--)
    {
        // A random step, but never so far off that the other pieces can't make up for it.
        s32 reach = ARC_MAX_STEPS * (pieces - 1);
        s32 steps = stepsLeft / pieces + Random() % 5 - 2;

        steps = max(steps, max(-ARC_MAX_STEPS, stepsLeft - reach));
        steps = min(steps, min(ARC_MAX_STEPS, stepsLeft + reach));
        CreateArcPiece(vertical, along, across + steps * ARC_STEP / 2, steps, direction < 0);
        along += direction * 16;
        across += steps * ARC_STEP;
        stepsLeft -= steps;
    }
}

#define tLocalIdA   data[0]
#define tLocalIdB   data[1]
#define tFrames     data[2] // unsigned
#define tTimer      data[3]

static void Task_EnergyArcs(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    s32 x0 = 0, y0 = 0, x1 = 0, y1 = 0;

    if ((u16)tFrames == 0 || !GetFxObjectPos(tLocalIdA, &x0, &y0) || !GetFxObjectPos(tLocalIdB, &x1, &y1))
    {
        EndFxTask(taskId);
        return;
    }
    tFrames--;

    if (tTimer == 0)
    {
        CreateBolt(x0, y0, x1, y1);
        if (Random() % 2) // the second bolt comes and goes
            CreateBolt(x0, y0, x1, y1);
        CreateSparkle(x0 + Random() % 13 - 6, y0 + Random() % 13 - 6, 2, 0, 0, 0);
        CreateSparkle(x1 + Random() % 13 - 6, y1 + Random() % 13 - 6, 2, 0, 0, 0);
        tTimer = ARC_FRAMES;
    }
    tTimer--;
}

// Script native: lightning flickers from object VAR_0x8004 to object VAR_0x8005 for VAR_0x8006 frames.
void Script_EnergyArcs(struct ScriptContext *ctx)
{
    u32 taskId = CreateFxTask(ctx, Task_EnergyArcs);

    if (taskId == TASK_NONE)
        return;
    gTasks[taskId].tLocalIdA = gSpecialVar_0x8004;
    gTasks[taskId].tLocalIdB = gSpecialVar_0x8005;
    gTasks[taskId].tFrames = gSpecialVar_0x8006;
}

#undef tLocalIdA
#undef tLocalIdB
#undef tFrames
#undef tTimer
