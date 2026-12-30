#include "global.h"
#include "bg.h"
#include "credits_frlg.h"
#include "decompress.h"
#include "event_data.h"
#include "event_object_movement.h"
#include "field_player_avatar.h"
#include "field_weather.h"
#include "gpu_regs.h"
#include "graphics.h"
#include "main.h"
#include "malloc.h"
#include "menu.h"
#include "overworld.h"
#include "pokemon.h"
#include "palette.h"
#include "sound.h"
#include "strings.h"
#include "task.h"
#include "trainer_pokemon_sprites.h"
#include "constants/event_object_movement.h"
#include "constants/event_objects.h"
#include "constants/field_weather.h"
#include "constants/maps.h"
#include "constants/rgb.h"
#include "constants/sound.h"

#if IS_FRLG

enum CreditsSceneIdx
{
    CREDITSSCENE_INIT_WIN0 = 0,
    CREDITSSCENE_SETUP_DARKEN_EFFECT,
    CREDITSSCENE_OPEN_WIN0,
    CREDITSSCENE_LOAD_PLAYER_SPRITE_AT_INDIGO,
    CREDITSSCENE_PRINT_TITLE_STAFF,
    CREDITSSCENE_WAIT_TITLE_STAFF,
    CREDITSSCENE_EXEC_CMD,
    CREDITSSCENE_PRINT_ADDPRINTER1,
    CREDITSSCENE_PRINT_ADDPRINTER2,
    CREDITSSCENE_PRINT_DELAY,
    CREDITSSCENE_MAPNEXT_DESTROYWINDOW,
    CREDITSSCENE_MAPNEXT_LOADMAP,
    CREDITSSCENE_MAP_LOADMAP_CREATESPRITES,
    CREDITSSCENE_MON_DESTROY_ASSETS,
    CREDITSSCENE_MON_SHOW,
    CREDITSSCENE_THEEND_DESTROY_ASSETS,
    CREDITSSCENE_THEEND_SHOW,
    CREDITSSCENE_WAITBUTTON,
    CREDITSSCENE_TERMINATE,
};

enum CreditsScrCmd
{
    CREDITSSCRCMD_PRINT = 0,
    CREDITSSCRCMD_MAPNEXT,
    CREDITSSCRCMD_MAP,
    CREDITSSCRCMD_MON,
    CREDITSSCRCMD_THEENDGFX,
    CREDITSSCRCMD_WAITBUTTON
};

enum CreditsMon
{
    CREDITSMON_PARTY_1 = 0,
    CREDITSMON_PARTY_2,
    CREDITSMON_PARTY_3,
    CREDITSMON_PARTY_4
};

enum CreditsClosingText
{
    CREDITSCLOSING_ALLRIGHTSRESERVED = 0,
    CREDITSCLOSING_THEEND
};

enum CreditsString
{
    CREDITS_STRING_GAME,
    CREDITS_STRING_BASED_ON,
    CREDITS_STRING_ENGINE,
    CREDITS_STRING_TILES,
    CREDITS_STRING_TILES_2,
    CREDITS_STRING_TILES_3,
    CREDITS_STRING_TILES_4,
    CREDITS_STRING_TILES_5,
    CREDITS_STRING_TILES_6,
    CREDITS_STRING_TILES_7,
    CREDITS_STRING_TILES_8,
    CREDITS_STRING_SPRITES,
    CREDITS_STRING_SPRITES_2,
    CREDITS_STRING_THANKS,
    CREDITS_STRING_CAST,
    CREDITS_STRING_PLAYER,
    CREDITS_STRING_END
};

enum CreditsMap
{
    CREDITS_MAP_TIDEMARK,
    CREDITS_MAP_WOODS,
    CREDITS_MAP_DUSKMURK,
    CREDITS_MAP_CANYON,
    CREDITS_MAP_GLACIA,
    CREDITS_MAP_DUNE_SCAR,
    CREDITS_MAP_LUMARA,
    CREDITS_MAP_CLOUD_RIDGE,
    CREDITS_MAP_DRAKESHIRE,
    CREDITS_MAP_MAGMAW,
    CREDITS_MAP_LEAGUE,
};

enum {
    GFXTAG_CHARACTER = 0x2000, // Player/Rival
    GFXTAG_GROUND,
};

struct CreditsResources
{
    u8 mainseqno;
    u8 subseqno;
    u8 taskId;
    u16 timer;
    u16 scrcmdidx;
    u8 canSpeedThrough;
    u8 whichMon;
    u8 windowId;
    bool8 windowIsActive;
    u16 creditsMonTimer;
    u16 unk_0E;
    u8 filler_10[12];
    u8 ovwldseqno;
    u8 unk_1D;
};

struct CreditsScrcmd
{
    u8 cmd;
    u8 param;
    u16 duration;
};

struct CreditsTextHeader
{
    const u8 * title;
    const u8 * names;
    bool8 unused;
};

struct CompressedGraphicsHeader
{
    const u8 * tiles;
    const u8 * map;
    const u16 * palette;
};

struct CreditsTaskData
{
    u8 spriteMoveCmd;
    u8 characterSpriteId; // Player or rival
    u16 characterTilesTag;
    u16 characterPalTag;
    u8 groundSpriteId;
    u16 groundTilesTag;
    u16 groundPalTag;
};

EWRAM_DATA bool8 gHasHallOfFameRecords = 0;
static EWRAM_DATA struct CreditsResources * sCreditsMgr = NULL;

static void CB2_Credits(void);
static s32 RollCredits(void);
static bool32 DoCreditsMonScene(void);
static bool32 DoCopyrightOrTheEndGfxScene(void);
static void DestroyPlayerOrRivalSprite(void);
static void LoadPlayerOrRivalSprite(u8 a0);

static const struct BgTemplate sBgTemplates_MonSceneOrTheEnd[] = {
    {
        .bg = 0,
        .charBaseIndex = 0,
        .mapBaseIndex = 15,
        .screenSize = 0,
        .paletteMode = FALSE,
        .priority = 0,
        .baseTile = 0x0
    }, {
        .bg = 1,
        .charBaseIndex = 2,
        .mapBaseIndex = 23,
        .screenSize = 0,
        .paletteMode = FALSE,
        .priority = 1,
        .baseTile = 0x0
    }, {
        .bg = 2,
        .charBaseIndex = 3,
        .mapBaseIndex = 31,
        .screenSize = 1,
        .paletteMode = TRUE,
        .priority = 2,
        .baseTile = 0x0
    }
};

static const struct WindowTemplate sWindowTemplates_Mon[] = {
    {
        .bg = 0,
        .tilemapLeft = 11,
        .tilemapTop = 6,
        .width = 8,
        .height = 8,
        .paletteNum = 10,
        .baseBlock = 0x0008
    }, DUMMY_WIN_TEMPLATE
};

static const u8 sCreditsTitle[] = _("Pokémon Shining Helix\nCredits");

static const u16 sCreditsMonCircle_Pal[] = INCGFX_U16("graphics/credits_frlg/white_circle.pal", ".gbapal");
static const u32 sCreditsMonCircle_Tiles[] = INCGFX_U32("graphics/credits_frlg/white_circle.png", ".8bpp.smol");
static const u32 sCreditsMonCircle_Tilemap[] = INCGFX_U32("graphics/credits_frlg/white_circle.bin", ".smolTM");

static const u32 sUnused = 0xF0;

static const u16 sTheEnd_Pal[] = INCGFX_U16("graphics/credits_frlg/the_end.png", ".gbapal");
static const u8 sTheEnd_Tiles[] = INCGFX_U8("graphics/credits_frlg/the_end.png", ".4bpp.smol");
static const u8 sTheEnd_Tilemap[] = INCBIN_U8("graphics/credits_frlg/the_end.bin.smolTM");

const u16 gCreditsCopyright_Pal[] = INCGFX_U16("graphics/credits_frlg/copyright.png", ".gbapal");
const u8 gCreditsCopyright_Tiles[] = INCGFX_U8("graphics/credits_frlg/copyright.png", ".4bpp.smol");
const u8 gCreditsCopyright_Tilemap[] = INCBIN_U8("graphics/credits_frlg/copyright.bin.smolTM");

const u16 gCreditsMonPokeball_Pals[][16] =
{
    INCGFX_U16("graphics/credits_frlg/pokeball_charizard.pal", ".gbapal"),
    INCGFX_U16("graphics/credits_frlg/pokeball_venusaur.pal", ".gbapal"),
    INCGFX_U16("graphics/credits_frlg/pokeball_blastoise.pal", ".gbapal"),
    INCGFX_U16("graphics/credits_frlg/pokeball_pikachu.pal", ".gbapal"),
};

const u32 gCreditsMonPokeball_Tiles[] = INCGFX_U32("graphics/credits_frlg/pokeball.png", ".4bpp.smol");
const u32 gCreditsMonPokeball_Tilemap[] = INCGFX_U32("graphics/credits_frlg/pokeball.bin", ".smolTM");

static const struct CompressedGraphicsHeader sCopyrightOrTheEndGfxHeaders[] = {
    {
        .tiles = gCreditsCopyright_Tiles,
        .map = gCreditsCopyright_Tilemap,
        .palette = gCreditsCopyright_Pal
    }, {
        .tiles = sTheEnd_Tiles,
        .map = sTheEnd_Tilemap,
        .palette = sTheEnd_Pal
    }
};

#define CREDITS_PRINT(text, duration) { CREDITSSCRCMD_PRINT, CREDITS_STRING_##text, duration }
#define CREDITS_MAPNEXT(map, duration) { CREDITSSCRCMD_MAPNEXT, CREDITS_MAP_##map, duration }
#define CREDITS_MAP(map, duration) { CREDITSSCRCMD_MAP, CREDITS_MAP_##map, duration }
#define CREDITS_MON(mon) { CREDITSSCRCMD_MON, CREDITSMON_##mon }
#define CREDITS_THEENDGFX(idx, duration) { CREDITSSCRCMD_THEENDGFX, CREDITSCLOSING_##idx, duration }
#define CREDITS_WAITBUTTON(time) { CREDITSSCRCMD_WAITBUTTON, .duration = time }

static const struct CreditsScrcmd sCreditsScript[] = {
    CREDITS_MAPNEXT(TIDEMARK, 16),
    CREDITS_PRINT(GAME, 230),
    CREDITS_PRINT(BASED_ON, 230),
    CREDITS_MAPNEXT(WOODS, 0),
    CREDITS_PRINT(ENGINE, 230),
    CREDITS_MAPNEXT(DUSKMURK, 0),
    CREDITS_PRINT(TILES, 230),
    CREDITS_PRINT(TILES_2, 230),
    CREDITS_MON(PARTY_1),
    CREDITS_MAP(CANYON, 16),
    CREDITS_PRINT(TILES_3, 230),
    CREDITS_MAPNEXT(GLACIA, 16),
    CREDITS_PRINT(TILES_4, 230),
    CREDITS_PRINT(TILES_5, 230),
    CREDITS_MAPNEXT(DUNE_SCAR, 16),
    CREDITS_PRINT(TILES_6, 230),
    CREDITS_MON(PARTY_2),
    CREDITS_MAP(LUMARA, 16),
    CREDITS_PRINT(TILES_7, 230),
    CREDITS_PRINT(TILES_8, 230),
    CREDITS_PRINT(SPRITES, 230),
    CREDITS_MAPNEXT(CLOUD_RIDGE, 16),
    CREDITS_PRINT(SPRITES_2, 230),
    CREDITS_MON(PARTY_3),
    CREDITS_MAP(DRAKESHIRE, 16),
    CREDITS_PRINT(THANKS, 230),
    CREDITS_MAPNEXT(MAGMAW, 16),
    CREDITS_PRINT(CAST, 230),
    CREDITS_MON(PARTY_4),
    CREDITS_MAP(LEAGUE, 16),
    CREDITS_PRINT(PLAYER, 230),
    CREDITS_PRINT(END, 52),
    CREDITS_THEENDGFX(ALLRIGHTSRESERVED, 224),
    CREDITS_THEENDGFX(THEEND, 240),
    CREDITS_WAITBUTTON(600)
};

static const ALIGNED(4) u8 sTextColor_Unused[3] = {0, 1, 2};
static const ALIGNED(4) u8 sTextColor_Header[3] = {0, 5, 2};
static const ALIGNED(4) u8 sTextColor_Regular[3] = {0, 1, 2};

static const struct WindowTemplate sCreditsWindowTemplate = {
    .bg = 0,
    .tilemapLeft = 0,
    .tilemapTop = 4,
    .width = 30,
    .height = 12,
    .paletteNum = 15,
    .baseBlock = 0x008
};

static const u16 sGround_Grass_Pal[]   = INCGFX_U16("graphics/credits_frlg/ground_grass.png", ".gbapal");
static const u32 sGround_Grass_Tiles[] = INCGFX_U32("graphics/credits_frlg/ground_grass.png", ".4bpp.smol");
static const u16 sGround_Dirt_Pal[]    = INCGFX_U16("graphics/credits_frlg/ground_dirt.png", ".gbapal");
static const u32 sGround_Dirt_Tiles[]  = INCGFX_U32("graphics/credits_frlg/ground_dirt.png", ".4bpp.smol");
static const u16 sGround_City_Pal[]    = INCGFX_U16("graphics/credits_frlg/ground_city.png", ".gbapal");
static const u32 sGround_City_Tiles[]  = INCGFX_U32("graphics/credits_frlg/ground_city.png", ".4bpp.smol");

static const u16 sPlayerRivalSpriteParams[][3] = {
    { 0, 3, 1 },
    { 0, 2, 0 },
    { 0, 3, 0 },
    { 1, 1, 2 },
    { 0, 0, 3 }
};

static const struct OamData sOamData_Ground = {
    .affineMode = ST_OAM_AFFINE_OFF,
    .mosaic = FALSE,
    .objMode = ST_OAM_OBJ_NORMAL,
    .bpp = ST_OAM_4BPP,
    .shape = ST_OAM_H_RECTANGLE,
    .size = ST_OAM_SIZE_3,
    .tileNum = 0x000,
    .priority = 0,
    .paletteNum = 14
};

const union AnimCmd sAnimCmds_GroundRunning[] = {
    ANIMCMD_FRAME(0x00, 8),
    ANIMCMD_FRAME(0x20, 8),
    ANIMCMD_FRAME(0x40, 8),
    ANIMCMD_FRAME(0x60, 8),
    ANIMCMD_FRAME(0x80, 8),
    ANIMCMD_FRAME(0xA0, 8),
    ANIMCMD_FRAME(0xC0, 8),
    ANIMCMD_FRAME(0xE0, 8),
    ANIMCMD_JUMP(0)
};

const union AnimCmd sAnimCmds_GroundStatic[] = {
    ANIMCMD_FRAME(0x00, 8),
    ANIMCMD_JUMP(0)
};

const union AnimCmd *const sAnimCmdTable_GroundRunning[] = {
    sAnimCmds_GroundRunning
};

const union AnimCmd *const sAnimCmdTable_GroundStatic[] = {
    sAnimCmds_GroundStatic
};

static const struct SpriteTemplate sGroundSpriteTemplate_Running = {
    .oam = &sOamData_Ground,
    .anims = sAnimCmdTable_GroundRunning,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy
};

static const struct SpriteTemplate sGroundSpriteTemplate_Static = {
    .oam = &sOamData_Ground,
    .anims = sAnimCmdTable_GroundStatic,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy
};

static const struct CreditsOverworldCmd sOverworldCmd_TidemarkTown[] = {
    CREDITSOVWLDLOADMAP(MAP_TIDEMARK_TOWN, 22, 34, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_TidemarkWoods[] = {
    CREDITSOVWLDLOADMAP(MAP_TIDEMARK_WOODS, 18, 30, 1),
    CREDITSOVWLDSCROLL(1, 0, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_Duskmurk[] = {
    CREDITSOVWLDLOADMAP(MAP_DUSKMURK_TOWN, 30, 42, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_Canyon[] = {
    CREDITSOVWLDLOADMAP(MAP_HOLLOWED_CANYON, 22, 40, 1),
    CREDITSOVWLDSCROLL(1, 0, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_Glacia[] = {
    CREDITSOVWLDLOADMAP(MAP_GLACIA_CITY, 30, 56, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_DuneScar[] = {
    CREDITSOVWLDLOADMAP(MAP_DUNE_SCAR, 28, 40, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_Lumara[] = {
    CREDITSOVWLDLOADMAP(MAP_LUMARA_CITY, 12, 42, 1),
    CREDITSOVWLDSCROLL(1, 0, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_CloudRidge[] = {
    CREDITSOVWLDLOADMAP(MAP_CLOUD_RIDGE, 24, 42, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_Drakeshire[] = {
    CREDITSOVWLDLOADMAP(MAP_DRAKESHIRE, 28, 44, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_Magmaw[] = {
    CREDITSOVWLDLOADMAP(MAP_MAGMAW, 30, 52, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd sOverworldCmd_League[] = {
    CREDITSOVWLDLOADMAP(MAP_MAREA_LEAGUE_PLAZA, 18, 28, 1),
    CREDITSOVWLDSCROLL(0, -1, 0x0500),
    CREDITSOVWLDEND
};

static const struct CreditsOverworldCmd *const sOverworldMapScenes[] = {
    [CREDITS_MAP_TIDEMARK] = sOverworldCmd_TidemarkTown,
    [CREDITS_MAP_WOODS] = sOverworldCmd_TidemarkWoods,
    [CREDITS_MAP_DUSKMURK] = sOverworldCmd_Duskmurk,
    [CREDITS_MAP_CANYON] = sOverworldCmd_Canyon,
    [CREDITS_MAP_GLACIA] = sOverworldCmd_Glacia,
    [CREDITS_MAP_DUNE_SCAR] = sOverworldCmd_DuneScar,
    [CREDITS_MAP_LUMARA] = sOverworldCmd_Lumara,
    [CREDITS_MAP_CLOUD_RIDGE] = sOverworldCmd_CloudRidge,
    [CREDITS_MAP_DRAKESHIRE] = sOverworldCmd_Drakeshire,
    [CREDITS_MAP_MAGMAW] = sOverworldCmd_Magmaw,
    [CREDITS_MAP_LEAGUE] = sOverworldCmd_League,
};

static const struct CreditsTextHeader sCreditsTexts[] = {
    [CREDITS_STRING_GAME] = { COMPOUND_STRING("Pokémon Shining Helix"), COMPOUND_STRING("\nA fan game set in MAREA\nWorld, story and ideas:\nthe creator of this game\nBuilt together with Claude"), FALSE },
    [CREDITS_STRING_BASED_ON] = { COMPOUND_STRING("Based on"), COMPOUND_STRING("\nPokémon FireRed Version\nby GAME FREAK, Nintendo and\nCreatures\nPokémon belongs to them."), FALSE },
    [CREDITS_STRING_ENGINE] = { COMPOUND_STRING("Game engine"), COMPOUND_STRING("\npokeemerald-expansion\nby RHH (Rom Hacking Hideout)\npokeemerald and pokefirered\nby pret"), FALSE },
    [CREDITS_STRING_TILES] = { COMPOUND_STRING("Outdoor tiles"), COMPOUND_STRING("\nIkarus Tileset Patch FR V3.2\nIkarus Lost Property v2.4\nby Ikarus\nBug fixes: LibertyTwins"), FALSE },
    [CREDITS_STRING_TILES_2] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nAlucus\nChaoticCherryCake\nCilerba\nTheEnglishKiwi"), FALSE },
    [CREDITS_STRING_TILES_3] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nFalsefate\nGallanty\nGigatom\nJesse (TB pro)"), FALSE },
    [CREDITS_STRING_TILES_4] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nKlnothincomin\nKyledove\nLightbulb15\nMagicscarf"), FALSE },
    [CREDITS_STRING_TILES_5] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nMidnitez-REMIX\nNewtiteuf\nNickC\nPrince Legendario"), FALSE },
    [CREDITS_STRING_TILES_6] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nRayquazadot\nScarex3wer\nSpaceemotion\nSpeeddialga"), FALSE },
    [CREDITS_STRING_TILES_7] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nSylver1984\nThunderdove\nWilliam GF\nWesleyFG"), FALSE },
    [CREDITS_STRING_TILES_8] = { COMPOUND_STRING("Tile graphics"), COMPOUND_STRING("\nZetavares852\n674521\nHeavy-Metal-Lover"), FALSE },
    [CREDITS_STRING_SPRITES] = { COMPOUND_STRING("Pokémon sprites"), COMPOUND_STRING("\nSugimori palettes and sprites\nDS-style Gen VI sprites\nGen VII and beyond sprites\n(PokéCommunity) and RHH"), FALSE },
    [CREDITS_STRING_SPRITES_2] = { COMPOUND_STRING("Mega Evolution walking sprites"), COMPOUND_STRING("\nprincess-phoenix\nlarryturbo\nkidkatt"), FALSE },
    [CREDITS_STRING_THANKS] = { COMPOUND_STRING("Special thanks"), COMPOUND_STRING("\nSkeli789 and the Complete\nFireRed Upgrade\nEveryone who tested the game\nThe people who made Pokémon"), FALSE },
    [CREDITS_STRING_CAST] = { COMPOUND_STRING("The people of MAREA"), COMPOUND_STRING("\nBROOKS  MARLEY  GIDEON\nAPOLLO  ROYCE  TOBIAS\nVENESSA  TYLER\nHANK  KAITO  MIRA  LUCIEN\nKAIRI  PROF. ALMOND  MOM"), FALSE },
    [CREDITS_STRING_PLAYER] = { COMPOUND_STRING("And the CHAMPION"), COMPOUND_STRING("\nYou.\n\nThank you for playing!"), FALSE },
    [CREDITS_STRING_END] = { gText_EmptyString2, gText_EmptyString2, FALSE }
};

void CB2_StartCreditsSequence(void)
{
    sCreditsMgr = AllocZeroed(sizeof(*sCreditsMgr));
    ResetTasks();
    sCreditsMgr->taskId = TASK_NONE;
    sCreditsMgr->unk_1D = 0;
    ResetSpriteData();
    SetMainCallback2(CB2_Credits);
}

static void CB2_Credits(void)
{
    switch (RollCredits())
    {
    case 0:
        RunTasks();
        AnimateSprites();
        BuildOamBuffer();
        UpdatePaletteFade();
        break;
    case 1:
        if (sCreditsMgr->unk_1D & 1)
        {
            Overworld_CreditsMainCB();
        }
        else
        {
            RunTasks();
            AnimateSprites();
            BuildOamBuffer();
            UpdatePaletteFade();
        }
        sCreditsMgr->unk_1D++;
        break;
    case 2:
        FlagClear(FLAG_HIDE_MAP_NAME_POPUP);
        gDisableMapMusicChangeOnMapLoad = MUSIC_DISABLE_OFF;
        Free(sCreditsMgr);
        SoftReset(RESET_ALL);
        // noreturn
    }
}

static void SwitchWin1OffWin0On(void)
{
    ClearGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_WIN1_ON);
    SetGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON);
    SetGpuReg(REG_OFFSET_WININ, 0x1F3F);
    SetGpuReg(REG_OFFSET_WINOUT, 0x000E);
}

static void InitBgDarkenEffect(void)
{
    SetGpuReg(REG_OFFSET_BLDCNT, BLDCNT_TGT1_BG1 | BLDCNT_TGT1_BG2 | BLDCNT_TGT1_BG3 | BLDCNT_EFFECT_DARKEN);
    SetGpuReg(REG_OFFSET_BLDALPHA, BLDALPHA_BLEND(16, 4));
    SetGpuReg(REG_OFFSET_BLDY, 10);
}

static void CreateCreditsWindow(void)
{
    sCreditsMgr->windowId = AddWindow(&sCreditsWindowTemplate);
    FillWindowPixelBuffer(sCreditsMgr->windowId, PIXEL_FILL(0));
    PutWindowTilemap(sCreditsMgr->windowId);
    CopyWindowToVram(sCreditsMgr->windowId, COPYWIN_FULL);
    sCreditsMgr->windowIsActive = TRUE;
}

static void DestroyCreditsWindow(void)
{
    if (sCreditsMgr->windowIsActive)
    {
        RemoveWindow(sCreditsMgr->windowId);
        CleanupOverworldWindowsAndTilemaps();
        sCreditsMgr->windowIsActive = FALSE;
    }
}

static bool32 DoOverworldMapScrollScene(u8 whichMon)
{
    switch (sCreditsMgr->subseqno)
    {
    case 0:
        FlagSet(FLAG_HIDE_MAP_NAME_POPUP);
        gDisableMapMusicChangeOnMapLoad = MUSIC_DISABLE_KEEP;
        sCreditsMgr->ovwldseqno = 0;
        sCreditsMgr->subseqno++;
        // fallthrough
    case 1:
        if (!Overworld_DoScrollSceneForCredits(&sCreditsMgr->ovwldseqno, sOverworldMapScenes[sCreditsMgr->whichMon]))
            return FALSE;
        CreateCreditsWindow();
        SetGpuReg(REG_OFFSET_WIN0H, WIN_RANGE(0, DISPLAY_WIDTH));
        SetGpuReg(REG_OFFSET_WIN0V, WIN_RANGE(36, DISPLAY_HEIGHT - 36));
        SwitchWin1OffWin0On();
        InitBgDarkenEffect();
        Menu_LoadStdPalAt(BG_PLTT_ID(15));
        gPlttBufferUnfaded[BG_PLTT_ID(15) + 15] = RGB_BLACK;
        gPlttBufferFaded[BG_PLTT_ID(15) + 15] = RGB_BLACK;
        return TRUE;
    default:
        return FALSE;
    }
}

static s32 RollCredits(void)
{
    u16 win0v[8];

    switch (sCreditsMgr->mainseqno)
    {
    case CREDITSSCENE_INIT_WIN0:
        SwitchWin1OffWin0On();
        SetGpuReg(REG_OFFSET_WIN0H, WIN_RANGE(0, DISPLAY_WIDTH));
        SetGpuReg(REG_OFFSET_WIN0V, WIN_RANGE(DISPLAY_HEIGHT / 2 - 1, DISPLAY_HEIGHT / 2 + 1));
        sCreditsMgr->mainseqno = CREDITSSCENE_SETUP_DARKEN_EFFECT;
        return 0;
    case CREDITSSCENE_SETUP_DARKEN_EFFECT:
        InitBgDarkenEffect();
        CreateCreditsWindow();
        Menu_LoadStdPalAt(BG_PLTT_ID(15));
        gPlttBufferUnfaded[BG_PLTT_ID(15) + 15] = RGB_BLACK;
        gPlttBufferFaded[BG_PLTT_ID(15) + 15] = RGB_BLACK;
        sCreditsMgr->mainseqno = CREDITSSCENE_OPEN_WIN0;
        return 0;
    case CREDITSSCENE_OPEN_WIN0:
        win0v[0] = GetGpuReg(REG_OFFSET_WIN0V) >> 8;
        win0v[1] = GetGpuReg(REG_OFFSET_WIN0V) & 0xFF;
        if (win0v[0] == 0x24)
        {
            sCreditsMgr->timer = 0;
            sCreditsMgr->mainseqno = CREDITSSCENE_LOAD_PLAYER_SPRITE_AT_INDIGO;
        }
        else
        {
            win0v[0]--;
            win0v[1]++;
            SetGpuReg(REG_OFFSET_WIN0V, (win0v[0] << 8) + win0v[1]);
        }
        return 0;
    case CREDITSSCENE_LOAD_PLAYER_SPRITE_AT_INDIGO:
        if (sCreditsMgr->timer)
        {
            sCreditsMgr->timer--;
            return 0;
        }
        LoadPlayerOrRivalSprite(0);
        sCreditsMgr->timer = 100;
        sCreditsMgr->mainseqno = CREDITSSCENE_PRINT_TITLE_STAFF;
        return 0;
    case CREDITSSCENE_PRINT_TITLE_STAFF:
        if (sCreditsMgr->timer)
        {
            sCreditsMgr->timer--;
            return 0;
            
        }
        sCreditsMgr->timer = 360;
        AddTextPrinterParameterized4(sCreditsMgr->windowId, FONT_NORMAL, 0x08, 0x29, 1, 2, sTextColor_Header, 0, sCreditsTitle);
        sCreditsMgr->mainseqno = CREDITSSCENE_WAIT_TITLE_STAFF;
        return 0;
    case CREDITSSCENE_WAIT_TITLE_STAFF:
        if (sCreditsMgr->timer)
        {
            sCreditsMgr->timer--;
            return 0;
        }
        DestroyCreditsWindow();
        sCreditsMgr->mainseqno = CREDITSSCENE_EXEC_CMD;
        sCreditsMgr->timer = 0;
        sCreditsMgr->scrcmdidx = 0;
        return 0;
    case CREDITSSCENE_EXEC_CMD:
        if (sCreditsMgr->timer != 0)
        {
            sCreditsMgr->timer--;
            return sCreditsMgr->canSpeedThrough;
        }
        switch (sCreditsScript[sCreditsMgr->scrcmdidx].cmd)
        {
        case CREDITSSCRCMD_PRINT:
            BeginNormalPaletteFade(0x00008000, 0, 0, 16, RGB_BLACK);
            sCreditsMgr->mainseqno = CREDITSSCENE_PRINT_ADDPRINTER1;
            FillWindowPixelBuffer(sCreditsMgr->windowId, PIXEL_FILL(0));
            return sCreditsMgr->canSpeedThrough;
        case CREDITSSCRCMD_MAPNEXT:
            sCreditsMgr->mainseqno = CREDITSSCENE_MAPNEXT_DESTROYWINDOW;
            sCreditsMgr->whichMon = sCreditsScript[sCreditsMgr->scrcmdidx].param;
            FadeSelectedPals(1, 0, 0x3FFFFFFF);
            break;
        case CREDITSSCRCMD_MAP:
            sCreditsMgr->mainseqno = CREDITSSCENE_MAP_LOADMAP_CREATESPRITES;
            sCreditsMgr->whichMon = sCreditsScript[sCreditsMgr->scrcmdidx].param;
            break;
        case CREDITSSCRCMD_MON:
            sCreditsMgr->mainseqno = CREDITSSCENE_MON_DESTROY_ASSETS;
            sCreditsMgr->whichMon = sCreditsScript[sCreditsMgr->scrcmdidx].param;
            FadeScreen(FADE_TO_BLACK, 0);
            break;
        case CREDITSSCRCMD_THEENDGFX:
            sCreditsMgr->mainseqno = CREDITSSCENE_THEEND_DESTROY_ASSETS;
            sCreditsMgr->whichMon = sCreditsScript[sCreditsMgr->scrcmdidx].param;
            BeginNormalPaletteFade(PALETTES_ALL, 4, 0, 16, RGB_BLACK);
            break;
        case CREDITSSCRCMD_WAITBUTTON:
            sCreditsMgr->mainseqno = CREDITSSCENE_WAITBUTTON;
            break;
        }
        sCreditsMgr->timer = sCreditsScript[sCreditsMgr->scrcmdidx].duration;
        sCreditsMgr->scrcmdidx++;
        return 0;
    case CREDITSSCENE_PRINT_ADDPRINTER1:
        if (gPaletteFade.active)
            return sCreditsMgr->canSpeedThrough;
        win0v[0] = sCreditsTexts[sCreditsScript[sCreditsMgr->scrcmdidx].param].unused;
        AddTextPrinterParameterized4(sCreditsMgr->windowId, FONT_NORMAL, 2, 6, 0, 0, sTextColor_Header, -1, sCreditsTexts[sCreditsScript[sCreditsMgr->scrcmdidx].param].title);
        sCreditsMgr->mainseqno = CREDITSSCENE_PRINT_ADDPRINTER2;
        return sCreditsMgr->canSpeedThrough;
    case CREDITSSCENE_PRINT_ADDPRINTER2:
        win0v[0] = sCreditsTexts[sCreditsScript[sCreditsMgr->scrcmdidx].param].unused;
        AddTextPrinterParameterized4(sCreditsMgr->windowId, FONT_NORMAL, 8, 6, 0, 0, sTextColor_Regular, -1, sCreditsTexts[sCreditsScript[sCreditsMgr->scrcmdidx].param].names);
        sCreditsMgr->mainseqno = CREDITSSCENE_PRINT_DELAY;
        return sCreditsMgr->canSpeedThrough;
    case CREDITSSCENE_PRINT_DELAY:
        CopyWindowToVram(sCreditsMgr->windowId, COPYWIN_GFX);
        sCreditsMgr->timer = sCreditsScript[sCreditsMgr->scrcmdidx].duration;
        sCreditsMgr->scrcmdidx++;
        BeginNormalPaletteFade(0x00008000, 0, 16, 0, RGB_BLACK);
        sCreditsMgr->mainseqno = CREDITSSCENE_EXEC_CMD;
        return sCreditsMgr->canSpeedThrough;
    case CREDITSSCENE_MAPNEXT_DESTROYWINDOW:
        if (!gPaletteFade.active)
        {
            DestroyCreditsWindow();
            sCreditsMgr->subseqno = 0;
            sCreditsMgr->mainseqno = CREDITSSCENE_MAPNEXT_LOADMAP;
        }
        return 0;
    case CREDITSSCENE_MAPNEXT_LOADMAP:
        if (DoOverworldMapScrollScene(sCreditsMgr->whichMon))
        {
            sCreditsMgr->canSpeedThrough = 1;
            sCreditsMgr->mainseqno = CREDITSSCENE_EXEC_CMD;
        }
        return 0;
    case CREDITSSCENE_MAP_LOADMAP_CREATESPRITES:
        if (!gPaletteFade.active)
        {
            DestroyCreditsWindow();
            sCreditsMgr->subseqno = 0;
            while (!DoOverworldMapScrollScene(sCreditsMgr->whichMon))
            {}
            switch (sCreditsMgr->whichMon)
            {
            case CREDITS_MAP_CANYON:
            default:
                win0v[0] = 1;
                break;
            case CREDITS_MAP_LUMARA:
                win0v[0] = 2;
                break;
            case CREDITS_MAP_DRAKESHIRE:
                win0v[0] = 3;
                break;
            case CREDITS_MAP_LEAGUE:
                win0v[0] = 4;
                break;
            }
            LoadPlayerOrRivalSprite(win0v[0]);
            sCreditsMgr->canSpeedThrough = 1;
            sCreditsMgr->mainseqno = CREDITSSCENE_EXEC_CMD;
        }
        return 0;
    case CREDITSSCENE_MON_DESTROY_ASSETS:
        if (!gPaletteFade.active)
        {
            DestroyPlayerOrRivalSprite();
            DestroyCreditsWindow();
            sCreditsMgr->subseqno = 0;
            sCreditsMgr->canSpeedThrough = 0;
            sCreditsMgr->mainseqno = CREDITSSCENE_MON_SHOW;
        }
        return 0;
    case CREDITSSCENE_MON_SHOW:
        if (DoCreditsMonScene())
        {
            sCreditsMgr->mainseqno = CREDITSSCENE_EXEC_CMD;
        }
        return 0;
    case CREDITSSCENE_THEEND_DESTROY_ASSETS:
        if (!gPaletteFade.active)
        {
            DestroyCreditsWindow();
            sCreditsMgr->subseqno = 0;
            sCreditsMgr->canSpeedThrough = 0;
            sCreditsMgr->mainseqno = CREDITSSCENE_THEEND_SHOW;
        }
        return 0;
    case CREDITSSCENE_THEEND_SHOW:
        if (DoCopyrightOrTheEndGfxScene())
        {
            sCreditsMgr->mainseqno = CREDITSSCENE_EXEC_CMD;
        }
        return 0;
    case CREDITSSCENE_WAITBUTTON:
        if (JOY_NEW(A_BUTTON))
        {
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_WHITE);
            sCreditsMgr->mainseqno = CREDITSSCENE_TERMINATE;
            return 0;
        }
        if (sCreditsMgr->timer)
        {
            sCreditsMgr->timer--;
        }
        else
        {
            sCreditsMgr->mainseqno = CREDITSSCENE_TERMINATE;
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_WHITE);
        }
        return 0;
    case CREDITSSCENE_TERMINATE:
        if (!gPaletteFade.active)
            DestroyCreditsWindow();
        break;
    }
    return 2;
}

static void VBlankCB(void)
{
    LoadOam();
    ProcessSpriteCopyRequests();
    TransferPlttBuffer();
}

// Shining Helix: the Pokemon that won. Fewer than four of them: the last ones are shown again.
static struct Pokemon *GetCreditsMon(u8 whichMon)
{
    u32 i, n = 0;
    struct Pokemon *mon, *first = NULL;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        mon = &gParties[B_TRAINER_PLAYER][i];
        if (GetMonData(mon, MON_DATA_SPECIES_OR_EGG) == SPECIES_NONE || GetMonData(mon, MON_DATA_IS_EGG))
            continue;
        if (first == NULL)
            first = mon;
        if (n++ == whichMon)
            return mon;
    }
    return first;
}

static void LoadCreditsMonPic(u8 whichMon)
{
    struct Pokemon *mon = GetCreditsMon(whichMon);
    enum Species species = SPECIES_LUGIA;
    u32 personality = 0;
    bool32 isShiny = FALSE;

    if (mon != NULL)
    {
        species = GetMonData(mon, MON_DATA_SPECIES);
        personality = GetMonData(mon, MON_DATA_PERSONALITY);
        isShiny = IsMonShiny(mon);
    }
    InitWindows(sWindowTemplates_Mon);
    FillWindowPixelBuffer(0, PIXEL_FILL(0));
    CreateTrainerCardMonIconSprite(species, isShiny, personality, TRUE, 0, 0, 10, 0);
    if (mon != NULL)
        LoadPalette(GetMonFrontSpritePal(mon), BG_PLTT_ID(10), PLTT_SIZE_4BPP); // synthetic colors, too
    CopyWindowToVram(0, COPYWIN_GFX);
}

static enum Species GetCreditsMonSpecies(u8 whichMon)
{
    struct Pokemon *mon = GetCreditsMon(whichMon);

    return mon != NULL ? GetMonData(mon, MON_DATA_SPECIES) : SPECIES_LUGIA;
}

static bool32 DoCreditsMonScene(void)
{
    switch (sCreditsMgr->subseqno)
    {
    case 0:
        SetVBlankCallback(NULL);
        SetHBlankCallback(NULL);
        ClearGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON | DISPCNT_WIN1_ON);
        SetGpuReg(REG_OFFSET_WININ, 0);
        SetGpuReg(REG_OFFSET_WINOUT, 0);
        SetGpuReg(REG_OFFSET_BLDCNT, 0);
        SetGpuReg(REG_OFFSET_BLDALPHA, 0);
        SetGpuReg(REG_OFFSET_BLDY, 0);
        ResetPaletteFade();
        ResetSpriteData();
        ResetTasks();
        ResetBgsAndClearDma3BusyFlags(1);
        InitBgsFromTemplates(1, sBgTemplates_MonSceneOrTheEnd, NELEMS(sBgTemplates_MonSceneOrTheEnd));
        SetBgTilemapBuffer(0, Alloc(BG_SCREEN_SIZE));
        ChangeBgX(0, 0, BG_COORD_SET);
        ChangeBgY(0, 0, BG_COORD_SET);
        ChangeBgX(1, 0, BG_COORD_SET);
        ChangeBgY(1, 0, BG_COORD_SET);
        sCreditsMgr->creditsMonTimer = 0;
        sCreditsMgr->unk_0E = 0;
        SetBgAffine(2, 0x8000, 0x8000, 0x78, 0x50, sCreditsMgr->creditsMonTimer, sCreditsMgr->creditsMonTimer, 0);
        DecompressAndLoadBgGfxUsingHeap(1, gCreditsMonPokeball_Tiles, 0x2000, 0, 0);
        DecompressAndLoadBgGfxUsingHeap(2, sCreditsMonCircle_Tiles, 0x2000, 0, 0);
        DecompressAndLoadBgGfxUsingHeap(1, gCreditsMonPokeball_Tilemap, 0x500, 0, 1);
        DecompressAndLoadBgGfxUsingHeap(2, sCreditsMonCircle_Tilemap, 0x400, 0, 1);
        LoadPalette(gCreditsMonPokeball_Pals[sCreditsMgr->whichMon], BG_PLTT_ID(0), PLTT_SIZE_4BPP);
        LoadPalette(sCreditsMonCircle_Pal, BG_PLTT_ID(15), sizeof(sCreditsMonCircle_Pal));
        LoadCreditsMonPic(sCreditsMgr->whichMon);
        SetVBlankCallback(VBlankCB);
        EnableInterrupts(INTR_FLAG_VBLANK);
        sCreditsMgr->subseqno++;
        break;
    case 1:
        FillBgTilemapBufferRect(0, 0, 0, 0, 32, 32, 17);
        PutWindowTilemap(0);
        CopyBgTilemapBufferToVram(2);
        CopyBgTilemapBufferToVram(1);
        CopyBgTilemapBufferToVram(0);
        sCreditsMgr->subseqno++;
        break;
    case 2:
        ShowBg(2);
        ShowBg(0);
        BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        sCreditsMgr->creditsMonTimer = 40;
        sCreditsMgr->subseqno++;
        break;
    case 3:
        if (sCreditsMgr->creditsMonTimer != 0)
            sCreditsMgr->creditsMonTimer--;
        else
            sCreditsMgr->subseqno++;
        break;
    case 4:
        if (!gPaletteFade.active)
        {
            sCreditsMgr->creditsMonTimer = 8;
            sCreditsMgr->unk_0E = 1;
            sCreditsMgr->subseqno++;
        }
        break;
    case 5:
        if (sCreditsMgr->creditsMonTimer != 0)
            sCreditsMgr->creditsMonTimer--;
        else
        {
            if (sCreditsMgr->unk_0E < 1)
            {
                PutWindowTilemap(sCreditsMgr->unk_0E);
                CopyBgTilemapBufferToVram(0);
                sCreditsMgr->creditsMonTimer = 4;
                sCreditsMgr->unk_0E++;
            }
            else
                sCreditsMgr->subseqno++;
        }
        break;
    case 6:
        if (sCreditsMgr->creditsMonTimer < 256)
        {
            sCreditsMgr->creditsMonTimer += 16;
            SetBgAffine(2, 0x8000, 0x8000, 0x78, 0x50, sCreditsMgr->creditsMonTimer, sCreditsMgr->creditsMonTimer, 0);
        }
        else
        {
            SetBgAffine(2, 0x8000, 0x8000, 0x78, 0x50, 0x100, 0x100, 0);
            sCreditsMgr->creditsMonTimer = 32;
            sCreditsMgr->subseqno++;
        }
        break;
    case 7:
        if (sCreditsMgr->creditsMonTimer != 0)
            sCreditsMgr->creditsMonTimer--;
        else
        {
            HideBg(2);
            ShowBg(1);
            PlayCry_NormalNoDucking(GetCreditsMonSpecies(sCreditsMgr->whichMon), 0, CRY_VOLUME_RS, CRY_PRIORITY_NORMAL);
            sCreditsMgr->creditsMonTimer = 128;
            sCreditsMgr->subseqno++;
        }
        break;
    case 8:
        if (sCreditsMgr->creditsMonTimer != 0)
            sCreditsMgr->creditsMonTimer--;
        else
        {
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 16, RGB_BLACK);
            sCreditsMgr->subseqno++;
        }
        break;
    case 9:
        if (!gPaletteFade.active)
        {
            FreeAllWindowBuffers();
            Free(GetBgTilemapBuffer(0));
            sCreditsMgr->subseqno = 0;
            return TRUE;
        }
        break;
    }
    return FALSE;
}

static bool32 DoCopyrightOrTheEndGfxScene(void)
{
    switch (sCreditsMgr->subseqno)
    {
    case 0:
        SetVBlankCallback(NULL);
        SetHBlankCallback(NULL);
        ClearGpuRegBits(REG_OFFSET_DISPCNT, DISPCNT_WIN0_ON | DISPCNT_WIN1_ON);
        SetGpuReg(REG_OFFSET_WININ, 0);
        SetGpuReg(REG_OFFSET_WINOUT, 0);
        SetGpuReg(REG_OFFSET_BLDCNT, 0);
        SetGpuReg(REG_OFFSET_BLDALPHA, 0);
        SetGpuReg(REG_OFFSET_BLDY, 0);
        ResetPaletteFade();
        ResetSpriteData();
        ResetTasks();
        ResetBgsAndClearDma3BusyFlags(1);
        InitBgsFromTemplates(0, sBgTemplates_MonSceneOrTheEnd, 1);
        ChangeBgX(0, 0, BG_COORD_SET);
        ChangeBgY(0, 0, BG_COORD_SET);
        DecompressAndLoadBgGfxUsingHeap(0, sCopyrightOrTheEndGfxHeaders[sCreditsMgr->whichMon].tiles, 0x2000, 0, 0);
        DecompressAndLoadBgGfxUsingHeap(0, sCopyrightOrTheEndGfxHeaders[sCreditsMgr->whichMon].map, 0x800, 0, 1);
        LoadPalette(sCopyrightOrTheEndGfxHeaders[sCreditsMgr->whichMon].palette, BG_PLTT_ID(0), 16 * PLTT_SIZE_4BPP);
        SetVBlankCallback(VBlankCB);
        EnableInterrupts(INTR_FLAG_VBLANK);
        sCreditsMgr->subseqno++;
        break;
    case 1:
        CopyBgTilemapBufferToVram(0);
        sCreditsMgr->subseqno++;
        break;
    case 2:
        ShowBg(0);
        if (sCreditsMgr->whichMon != 0)
            BeginNormalPaletteFade(PALETTES_ALL, 0, 0, 0, RGB_BLACK);
        else
            BeginNormalPaletteFade(PALETTES_ALL, 0, 16, 0, RGB_BLACK);
        sCreditsMgr->subseqno++;
        break;
    case 3:
        if (!gPaletteFade.active)
        {
            sCreditsMgr->subseqno = 0;
            return TRUE;
        }
        break;
    }
    return FALSE;
}

static void Task_MovePlayerAndGroundSprites(u8 taskId)
{
    struct CreditsTaskData * data = (void *)gTasks[taskId].data;
    switch (data->spriteMoveCmd)
    {
    case 0:
        break;
    case 1:
        if (gSprites[data->characterSpriteId].x != 0xD0)
        {
            gSprites[data->characterSpriteId].x--;
            gSprites[data->groundSpriteId].x--;
        }
        else
        {
            data->spriteMoveCmd = 0;
        }
        break;
    case 2:
        if (sCreditsMgr->unk_1D & 1)
        {
            if (gSprites[data->groundSpriteId].y != DISPLAY_HEIGHT / 2 + 38)
            {
                gSprites[data->characterSpriteId].y--;
                gSprites[data->groundSpriteId].y--;
            }
            else
            {
                data->spriteMoveCmd = 0;
            }
        }
        break;
    case 3:
        if (sCreditsMgr->mainseqno == 15)
        {
            gSprites[data->characterSpriteId].x--;
            gSprites[data->groundSpriteId].x--;
        }
        break;
    }
}

static void DestroyPlayerOrRivalSprite(void)
{
    if (sCreditsMgr->taskId != TASK_NONE)
    {
        struct CreditsTaskData * data = (void *)gTasks[sCreditsMgr->taskId].data;
        DestroySprite(&gSprites[data->characterSpriteId]);
        FreeSpriteTilesByTag(data->groundTilesTag);
        DestroySprite(&gSprites[data->groundSpriteId]);
        DestroyTask(sCreditsMgr->taskId);
        sCreditsMgr->taskId = TASK_NONE;
    }
}

static void LoadPlayerOrRivalSprite(u8 whichScene)
{
    u8 taskId;
    struct CreditsTaskData * data;
    s32 x, y;
    struct SpriteTemplate sprTemplate;
    struct CompressedSpriteSheet sprSheet;

    if (sCreditsMgr->taskId == TASK_NONE)
    {
        taskId = CreateTask(Task_MovePlayerAndGroundSprites, 0);
        data = (void *)gTasks[taskId].data;
        sCreditsMgr->taskId = taskId;
        switch (sPlayerRivalSpriteParams[whichScene][2])
        {
        default:
        case 0:
            x = DISPLAY_WIDTH - 32;
            y = DISPLAY_HEIGHT / 2;
            break;
        case 1:
            x = DISPLAY_WIDTH + 32;
            y = DISPLAY_HEIGHT / 2;
            break;
        case 2:
            x = DISPLAY_WIDTH - 32;
            y = DISPLAY_HEIGHT;
            break;
        }
        data->spriteMoveCmd = sPlayerRivalSpriteParams[whichScene][2];
        data->characterTilesTag = GFXTAG_CHARACTER;
        data->characterPalTag = TAG_NONE;
        // Shining Helix: walking sprites (0 = the player in the chosen clothes, 1 = Tyler)
        u32 gfxId = sPlayerRivalSpriteParams[whichScene][0] == 0 ? GetPlayerAvatarGraphicsIdByStateId(PLAYER_AVATAR_STATE_NORMAL) : OBJ_EVENT_GFX_RIVAL_TYLER;
        const struct ObjectEventGraphicsInfo *info = GetObjectEventGraphicsInfo(gfxId);
        const struct SubspriteTable *subsprites;

        CopyObjectGraphicsInfoToSpriteTemplate(gfxId, SpriteCallbackDummy, &sprTemplate, &subsprites);
        sprTemplate.tileTag = TAG_NONE;
        sprTemplate.paletteTag = TAG_NONE;
        PatchObjectPalette(info->paletteTag, 15);
        data->characterSpriteId = CreateSprite(&sprTemplate, x, y + 26 - info->height / 2, 0);
        gSprites[data->characterSpriteId].oam.paletteNum = 15;
        gSprites[data->characterSpriteId].oam.priority = 0;
        gSprites[data->characterSpriteId].subpriority = 0;
        StartSpriteAnim(&gSprites[data->characterSpriteId], sPlayerRivalSpriteParams[whichScene][0] == 0 ? ANIM_RUN_WEST : ANIM_STD_FACE_SOUTH);

        data->groundTilesTag = GFXTAG_GROUND;
        data->groundPalTag = TAG_NONE;
        switch (sPlayerRivalSpriteParams[whichScene][1])
        {
        case 0:
            sprSheet.data = sGround_Grass_Tiles;
            sprSheet.size = 0x3000;
            sprSheet.tag = data->groundTilesTag;
            LoadCompressedSpriteSheet(&sprSheet);
            LoadPalette(sGround_Grass_Pal, OBJ_PLTT_ID(14), sizeof(sGround_Grass_Pal));
            sprTemplate = sGroundSpriteTemplate_Running;
            break;
        case 1:
            sprSheet.data = sGround_Grass_Tiles;
            sprSheet.size = 0x3000;
            sprSheet.tag = data->groundTilesTag;
            LoadCompressedSpriteSheet(&sprSheet);
            LoadPalette(sGround_Grass_Pal, OBJ_PLTT_ID(14), sizeof(sGround_Grass_Pal));
            sprTemplate = sGroundSpriteTemplate_Static;
            break;
        case 2:
            sprSheet.data = sGround_Dirt_Tiles;
            sprSheet.size = 0x3000;
            sprSheet.tag = data->groundTilesTag;
            LoadCompressedSpriteSheet(&sprSheet);
            LoadPalette(sGround_Dirt_Pal, OBJ_PLTT_ID(14), sizeof(sGround_Dirt_Pal));
            sprTemplate = sGroundSpriteTemplate_Running;
            break;
        case 3:
            sprSheet.data = sGround_City_Tiles;
            sprSheet.size = 0x3000;
            sprSheet.tag = data->groundTilesTag;
            LoadCompressedSpriteSheet(&sprSheet);
            LoadPalette(sGround_City_Pal, OBJ_PLTT_ID(14), sizeof(sGround_City_Pal));
            sprTemplate = sGroundSpriteTemplate_Running;
            break;
        }
        sprTemplate.tileTag = data->groundTilesTag;
        data->groundSpriteId = CreateSprite(&sprTemplate, x, y + 38, 0);
        gSprites[data->groundSpriteId].oam.paletteNum = 14;
        gSprites[data->groundSpriteId].subpriority = 1;
    }
}

#endif // IS_FRLG
