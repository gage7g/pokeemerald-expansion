// Made by dev_scripts/gen4/battle_ground.py
static const u16 sBattleGround_Snow_Plain[] = INCGFX_U16("graphics/battle_environment/snow/plain.pal", ".gbapal");
static const u16 sBattleGround_Snow_Grass[] = INCGFX_U16("graphics/battle_environment/snow/grass.pal", ".gbapal");
static const u16 sBattleGround_Marsh_Plain[] = INCGFX_U16("graphics/battle_environment/marsh/plain.pal", ".gbapal");
static const u16 sBattleGround_Marsh_Grass[] = INCGFX_U16("graphics/battle_environment/marsh/grass.pal", ".gbapal");
static const u16 sBattleGround_Canyon_Plain[] = INCGFX_U16("graphics/battle_environment/canyon/plain.pal", ".gbapal");
static const u16 sBattleGround_Canyon_Grass[] = INCGFX_U16("graphics/battle_environment/canyon/grass.pal", ".gbapal");
static const u16 sBattleGround_Desert_Plain[] = INCGFX_U16("graphics/battle_environment/desert/plain.pal", ".gbapal");
static const u16 sBattleGround_Desert_Grass[] = INCGFX_U16("graphics/battle_environment/desert/grass.pal", ".gbapal");
static const u16 sBattleGround_Ash_Plain[] = INCGFX_U16("graphics/battle_environment/ash/plain.pal", ".gbapal");
static const u16 sBattleGround_Ash_Grass[] = INCGFX_U16("graphics/battle_environment/ash/grass.pal", ".gbapal");
static const u16 sBattleGround_Autumn_Plain[] = INCGFX_U16("graphics/battle_environment/autumn/plain.pal", ".gbapal");
static const u16 sBattleGround_Autumn_Grass[] = INCGFX_U16("graphics/battle_environment/autumn/grass.pal", ".gbapal");
static const u16 sBattleGround_Night_Plain[] = INCGFX_U16("graphics/battle_environment/night/plain.pal", ".gbapal");
static const u16 sBattleGround_Night_Grass[] = INCGFX_U16("graphics/battle_environment/night/grass.pal", ".gbapal");

extern const struct Tileset gTileset_G4MainSnow;
extern const struct Tileset gTileset_G4MainMarsh;
extern const struct Tileset gTileset_G4MainCanyon;
extern const struct Tileset gTileset_G4MainDesert;
extern const struct Tileset gTileset_G4MainAsh;
extern const struct Tileset gTileset_G4MainAutumn;
extern const struct Tileset gTileset_G4MainNight;

static const struct { const struct Tileset *tileset; const u16 *plain; const u16 *grass; } sBattleGrounds[] =
{
    {&gTileset_G4MainSnow, sBattleGround_Snow_Plain, sBattleGround_Snow_Grass},
    {&gTileset_G4MainMarsh, sBattleGround_Marsh_Plain, sBattleGround_Marsh_Grass},
    {&gTileset_G4MainCanyon, sBattleGround_Canyon_Plain, sBattleGround_Canyon_Grass},
    {&gTileset_G4MainDesert, sBattleGround_Desert_Plain, sBattleGround_Desert_Grass},
    {&gTileset_G4MainAsh, sBattleGround_Ash_Plain, sBattleGround_Ash_Grass},
    {&gTileset_G4MainAutumn, sBattleGround_Autumn_Plain, sBattleGround_Autumn_Grass},
    {&gTileset_G4MainNight, sBattleGround_Night_Plain, sBattleGround_Night_Grass},
};
