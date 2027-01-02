#include "fieldmap.h"

// Whether a palette has a night version, located at ((x + 9) % 16).pal
#define SWAP_PAL(x) ((x) < NUM_PALS_IN_PRIMARY ? 1 << (x) : 1 << ((x) - NUM_PALS_IN_PRIMARY))

const struct Tileset gTileset_SecretBase =
{
    .isCompressed = FALSE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_SecretBase,
    .palettes = gTilesetPalettes_SecretBase,
    .metatiles = gMetatiles_SecretBasePrimary,
    .metatileAttributes = gMetatileAttributes_SecretBasePrimary,
    .callback = NULL,
};

const struct Tileset gTileset_SecretBaseRedCave =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SecretBaseRedCave,
    .palettes = gTilesetPalettes_SecretBaseRedCave,
    .metatiles = gMetatiles_SecretBaseSecondary,
    .metatileAttributes = gMetatileAttributes_SecretBaseSecondary,
    .callback = NULL,
};

const struct Tileset *const gTilesetPointer_SecretBase = &gTileset_SecretBase;
const struct Tileset *const gTilesetPointer_SecretBaseRedCave = &gTileset_SecretBaseRedCave;

#if !IS_FRLG

const struct Tileset gTileset_General =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_General,
    .palettes = gTilesetPalettes_General,
    .metatiles = gMetatiles_General,
    .metatileAttributes = gMetatileAttributes_General,
    .callback = InitTilesetAnim_General,
};

const struct Tileset gTileset_Petalburg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Petalburg,
    .palettes = gTilesetPalettes_Petalburg,
    .metatiles = gMetatiles_Petalburg,
    .metatileAttributes = gMetatileAttributes_Petalburg,
    .callback = InitTilesetAnim_Petalburg,
};

const struct Tileset gTileset_Rustboro =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Rustboro,
    .palettes = gTilesetPalettes_Rustboro,
    .metatiles = gMetatiles_Rustboro,
    .metatileAttributes = gMetatileAttributes_Rustboro,
    .callback = InitTilesetAnim_Rustboro,
};

const struct Tileset gTileset_Dewford =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Dewford,
    .palettes = gTilesetPalettes_Dewford,
    .metatiles = gMetatiles_Dewford,
    .metatileAttributes = gMetatileAttributes_Dewford,
    .callback = InitTilesetAnim_Dewford,
};

const struct Tileset gTileset_Slateport =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Slateport,
    .palettes = gTilesetPalettes_Slateport,
    .metatiles = gMetatiles_Slateport,
    .metatileAttributes = gMetatileAttributes_Slateport,
    .callback = InitTilesetAnim_Slateport,
};

const struct Tileset gTileset_Mauville =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Mauville,
    .palettes = gTilesetPalettes_Mauville,
    .metatiles = gMetatiles_Mauville,
    .metatileAttributes = gMetatileAttributes_Mauville,
    .callback = InitTilesetAnim_Mauville,
};

const struct Tileset gTileset_Lavaridge =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Lavaridge,
    .palettes = gTilesetPalettes_Lavaridge,
    .metatiles = gMetatiles_Lavaridge,
    .metatileAttributes = gMetatileAttributes_Lavaridge,
    .callback = InitTilesetAnim_Lavaridge,
};

const struct Tileset gTileset_Fallarbor =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Fallarbor,
    .palettes = gTilesetPalettes_Fallarbor,
    .metatiles = gMetatiles_Fallarbor,
    .metatileAttributes = gMetatileAttributes_Fallarbor,
    .callback = InitTilesetAnim_Fallarbor,
};

const struct Tileset gTileset_Fortree =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Fortree,
    .palettes = gTilesetPalettes_Fortree,
    .metatiles = gMetatiles_Fortree,
    .metatileAttributes = gMetatileAttributes_Fortree,
    .callback = InitTilesetAnim_Fortree,
};

const struct Tileset gTileset_Lilycove =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Lilycove,
    .palettes = gTilesetPalettes_Lilycove,
    .metatiles = gMetatiles_Lilycove,
    .metatileAttributes = gMetatileAttributes_Lilycove,
    .callback = InitTilesetAnim_Lilycove,
};

const struct Tileset gTileset_Mossdeep =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Mossdeep,
    .palettes = gTilesetPalettes_Mossdeep,
    .metatiles = gMetatiles_Mossdeep,
    .metatileAttributes = gMetatileAttributes_Mossdeep,
    .callback = InitTilesetAnim_Mossdeep,
};

const struct Tileset gTileset_EverGrande =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_EverGrande,
    .palettes = gTilesetPalettes_EverGrande,
    .metatiles = gMetatiles_EverGrande,
    .metatileAttributes = gMetatileAttributes_EverGrande,
    .callback = InitTilesetAnim_EverGrande,
};

const struct Tileset gTileset_Pacifidlog =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Pacifidlog,
    .palettes = gTilesetPalettes_Pacifidlog,
    .metatiles = gMetatiles_Pacifidlog,
    .metatileAttributes = gMetatileAttributes_Pacifidlog,
    .callback = InitTilesetAnim_Pacifidlog,
};

const struct Tileset gTileset_Sootopolis =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Sootopolis,
    .palettes = gTilesetPalettes_Sootopolis,
    .metatiles = gMetatiles_Sootopolis,
    .metatileAttributes = gMetatileAttributes_Sootopolis,
    .callback = InitTilesetAnim_Sootopolis,
};

const struct Tileset gTileset_BattleFrontierOutsideWest =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleFrontierOutsideWest,
    .palettes = gTilesetPalettes_BattleFrontierOutsideWest,
    .metatiles = gMetatiles_BattleFrontierOutsideWest,
    .metatileAttributes = gMetatileAttributes_BattleFrontierOutsideWest,
    .callback = InitTilesetAnim_BattleFrontierOutsideWest,
};

const struct Tileset gTileset_BattleFrontierOutsideEast =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleFrontierOutsideEast,
    .palettes = gTilesetPalettes_BattleFrontierOutsideEast,
    .metatiles = gMetatiles_BattleFrontierOutsideEast,
    .metatileAttributes = gMetatileAttributes_BattleFrontierOutsideEast,
    .callback = InitTilesetAnim_BattleFrontierOutsideEast,
};

const struct Tileset gTileset_Building =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_InsideBuilding,
    .palettes = gTilesetPalettes_InsideBuilding,
    .metatiles = gMetatiles_InsideBuilding,
    .metatileAttributes = gMetatileAttributes_InsideBuilding,
    .callback = InitTilesetAnim_Building,
};

const struct Tileset gTileset_Shop =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Shop,
    .palettes = gTilesetPalettes_Shop,
    .metatiles = gMetatiles_Shop,
    .metatileAttributes = gMetatileAttributes_Shop,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonCenter =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonCenter,
    .palettes = gTilesetPalettes_PokemonCenter,
    .metatiles = gMetatiles_PokemonCenter,
    .metatileAttributes = gMetatileAttributes_PokemonCenter,
    .callback = NULL,
};

const struct Tileset gTileset_Cave =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Cave,
    .palettes = gTilesetPalettes_Cave,
    .metatiles = gMetatiles_Cave,
    .metatileAttributes = gMetatileAttributes_Cave,
    .callback = InitTilesetAnim_Cave,
};

const struct Tileset gTileset_PokemonSchool =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonSchool,
    .palettes = gTilesetPalettes_PokemonSchool,
    .metatiles = gMetatiles_PokemonSchool,
    .metatileAttributes = gMetatileAttributes_PokemonSchool,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonFanClub =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonFanClub,
    .palettes = gTilesetPalettes_PokemonFanClub,
    .metatiles = gMetatiles_PokemonFanClub,
    .metatileAttributes = gMetatileAttributes_PokemonFanClub,
    .callback = NULL,
};

const struct Tileset gTileset_Unused1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Unused1,
    .palettes = gTilesetPalettes_Unused1,
    .metatiles = gMetatiles_Unused1,
    .metatileAttributes = gMetatileAttributes_Unused1,
    .callback = NULL,
};

const struct Tileset gTileset_MeteorFalls =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MeteorFalls,
    .palettes = gTilesetPalettes_MeteorFalls,
    .metatiles = gMetatiles_MeteorFalls,
    .metatileAttributes = gMetatileAttributes_MeteorFalls,
    .callback = NULL,
};

const struct Tileset gTileset_OceanicMuseum =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_OceanicMuseum,
    .palettes = gTilesetPalettes_OceanicMuseum,
    .metatiles = gMetatiles_OceanicMuseum,
    .metatileAttributes = gMetatileAttributes_OceanicMuseum,
    .callback = NULL,
};

const struct Tileset gTileset_CableClub =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CableClub,
    .palettes = gTilesetPalettes_CableClub,
    .metatiles = gMetatiles_CableClub,
    .metatileAttributes = gMetatileAttributes_CableClub,
    .callback = NULL,
};

const struct Tileset gTileset_SeashoreHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SeashoreHouse,
    .palettes = gTilesetPalettes_SeashoreHouse,
    .metatiles = gMetatiles_SeashoreHouse,
    .metatileAttributes = gMetatileAttributes_SeashoreHouse,
    .callback = NULL,
};

const struct Tileset gTileset_PrettyPetalFlowerShop =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PrettyPetalFlowerShop,
    .palettes = gTilesetPalettes_PrettyPetalFlowerShop,
    .metatiles = gMetatiles_PrettyPetalFlowerShop,
    .metatileAttributes = gMetatileAttributes_PrettyPetalFlowerShop,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonDayCare =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonDayCare,
    .palettes = gTilesetPalettes_PokemonDayCare,
    .metatiles = gMetatiles_PokemonDayCare,
    .metatileAttributes = gMetatileAttributes_PokemonDayCare,
    .callback = NULL,
};

const struct Tileset gTileset_Facility =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Facility,
    .palettes = gTilesetPalettes_Facility,
    .metatiles = gMetatiles_Facility,
    .metatileAttributes = gMetatileAttributes_Facility,
    .callback = NULL,
};

const struct Tileset gTileset_BikeShop =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BikeShop,
    .palettes = gTilesetPalettes_BikeShop,
    .metatiles = gMetatiles_BikeShop,
    .metatileAttributes = gMetatileAttributes_BikeShop,
    .callback = InitTilesetAnim_BikeShop,
};

const struct Tileset gTileset_RusturfTunnel =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RusturfTunnel,
    .palettes = gTilesetPalettes_RusturfTunnel,
    .metatiles = gMetatiles_RusturfTunnel,
    .metatileAttributes = gMetatileAttributes_RusturfTunnel,
    .callback = NULL,
};

const struct Tileset gTileset_SecretBaseBrownCave =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SecretBaseBrownCave,
    .palettes = gTilesetPalettes_SecretBaseBrownCave,
    .metatiles = gMetatiles_SecretBaseSecondary,
    .metatileAttributes = gMetatileAttributes_SecretBaseSecondary,
    .callback = NULL,
};

const struct Tileset gTileset_SecretBaseTree =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SecretBaseTree,
    .palettes = gTilesetPalettes_SecretBaseTree,
    .metatiles = gMetatiles_SecretBaseSecondary,
    .metatileAttributes = gMetatileAttributes_SecretBaseSecondary,
    .callback = NULL,
};

const struct Tileset gTileset_SecretBaseShrub =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SecretBaseShrub,
    .palettes = gTilesetPalettes_SecretBaseShrub,
    .metatiles = gMetatiles_SecretBaseSecondary,
    .metatileAttributes = gMetatileAttributes_SecretBaseSecondary,
    .callback = NULL,
};

const struct Tileset gTileset_SecretBaseBlueCave =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SecretBaseBlueCave,
    .palettes = gTilesetPalettes_SecretBaseBlueCave,
    .metatiles = gMetatiles_SecretBaseSecondary,
    .metatileAttributes = gMetatileAttributes_SecretBaseSecondary,
    .callback = NULL,
};

const struct Tileset gTileset_SecretBaseYellowCave =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SecretBaseYellowCave,
    .palettes = gTilesetPalettes_SecretBaseYellowCave,
    .metatiles = gMetatiles_SecretBaseSecondary,
    .metatileAttributes = gMetatileAttributes_SecretBaseSecondary,
    .callback = NULL,
};

const struct Tileset gTileset_InsideOfTruck =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_InsideOfTruck,
    .palettes = gTilesetPalettes_InsideOfTruck,
    .metatiles = gMetatiles_InsideOfTruck,
    .metatileAttributes = gMetatileAttributes_InsideOfTruck,
    .callback = NULL,
};

const struct Tileset gTileset_Unused2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Unused2,
    .palettes = gTilesetPalettes_Unused2,
    .metatiles = gMetatiles_Unused2,
    .metatileAttributes = gMetatileAttributes_Unused2,
    .callback = NULL,
};

const struct Tileset gTileset_Contest =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Contest,
    .palettes = gTilesetPalettes_Contest,
    .metatiles = gMetatiles_Contest,
    .metatileAttributes = gMetatileAttributes_Contest,
    .callback = NULL,
};

const struct Tileset gTileset_LilycoveMuseum =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_LilycoveMuseum,
    .palettes = gTilesetPalettes_LilycoveMuseum,
    .metatiles = gMetatiles_LilycoveMuseum,
    .metatileAttributes = gMetatileAttributes_LilycoveMuseum,
    .callback = NULL,
};

const struct Tileset gTileset_BrendansMaysHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BrendansMaysHouse,
    .palettes = gTilesetPalettes_BrendansMaysHouse,
    .metatiles = gMetatiles_BrendansMaysHouse,
    .metatileAttributes = gMetatileAttributes_BrendansMaysHouse,
    .callback = NULL,
};

const struct Tileset gTileset_Lab =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Lab,
    .palettes = gTilesetPalettes_Lab,
    .metatiles = gMetatiles_Lab,
    .metatileAttributes = gMetatileAttributes_Lab,
    .callback = NULL,
};

const struct Tileset gTileset_Underwater =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Underwater,
    .palettes = gTilesetPalettes_Underwater,
    .metatiles = gMetatiles_Underwater,
    .metatileAttributes = gMetatileAttributes_Underwater,
    .callback = InitTilesetAnim_Underwater,
};

const struct Tileset gTileset_PetalburgGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PetalburgGym,
    .palettes = gTilesetPalettes_PetalburgGym,
    .metatiles = gMetatiles_PetalburgGym,
    .metatileAttributes = gMetatileAttributes_PetalburgGym,
    .callback = NULL,
};

const struct Tileset gTileset_SootopolisGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SootopolisGym,
    .palettes = gTilesetPalettes_SootopolisGym,
    .metatiles = gMetatiles_SootopolisGym,
    .metatileAttributes = gMetatileAttributes_SootopolisGym,
    .callback = InitTilesetAnim_SootopolisGym,
};

const struct Tileset gTileset_GenericBuilding =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GenericBuilding,
    .palettes = gTilesetPalettes_GenericBuilding,
    .metatiles = gMetatiles_GenericBuilding,
    .metatileAttributes = gMetatileAttributes_GenericBuilding,
    .callback = NULL,
};

const struct Tileset gTileset_MauvilleGameCorner =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MauvilleGameCorner,
    .palettes = gTilesetPalettes_MauvilleGameCorner,
    .metatiles = gMetatiles_MauvilleGameCorner,
    .metatileAttributes = gMetatileAttributes_MauvilleGameCorner,
    .callback = NULL,
};

const struct Tileset gTileset_RustboroGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RustboroGym,
    .palettes = gTilesetPalettes_RustboroGym,
    .metatiles = gMetatiles_RustboroGym,
    .metatileAttributes = gMetatileAttributes_RustboroGym,
    .callback = NULL,
};

const struct Tileset gTileset_DewfordGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_DewfordGym,
    .palettes = gTilesetPalettes_DewfordGym,
    .metatiles = gMetatiles_DewfordGym,
    .metatileAttributes = gMetatileAttributes_DewfordGym,
    .callback = NULL,
};

const struct Tileset gTileset_MauvilleGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MauvilleGym,
    .palettes = gTilesetPalettes_MauvilleGym,
    .metatiles = gMetatiles_MauvilleGym,
    .metatileAttributes = gMetatileAttributes_MauvilleGym,
    .callback = InitTilesetAnim_MauvilleGym,
};

const struct Tileset gTileset_LavaridgeGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_LavaridgeGym,
    .palettes = gTilesetPalettes_LavaridgeGym,
    .metatiles = gMetatiles_LavaridgeGym,
    .metatileAttributes = gMetatileAttributes_LavaridgeGym,
    .callback = NULL,
};

const struct Tileset gTileset_TrickHousePuzzle =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_TrickHousePuzzle,
    .palettes = gTilesetPalettes_TrickHousePuzzle,
    .metatiles = gMetatiles_TrickHousePuzzle,
    .metatileAttributes = gMetatileAttributes_TrickHousePuzzle,
    .callback = NULL,
};

const struct Tileset gTileset_FortreeGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_FortreeGym,
    .palettes = gTilesetPalettes_FortreeGym,
    .metatiles = gMetatiles_FortreeGym,
    .metatileAttributes = gMetatileAttributes_FortreeGym,
    .callback = NULL,
};

const struct Tileset gTileset_MossdeepGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MossdeepGym,
    .palettes = gTilesetPalettes_MossdeepGym,
    .metatiles = gMetatiles_MossdeepGym,
    .metatileAttributes = gMetatileAttributes_MossdeepGym,
    .callback = NULL,
};

const struct Tileset gTileset_InsideShip =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_InsideShip,
    .palettes = gTilesetPalettes_InsideShip,
    .metatiles = gMetatiles_InsideShip,
    .metatileAttributes = gMetatileAttributes_InsideShip,
    .callback = NULL,
};

const struct Tileset gTileset_EliteFour =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_EliteFour,
    .palettes = gTilesetPalettes_EliteFour,
    .metatiles = gMetatiles_EliteFour,
    .metatileAttributes = gMetatileAttributes_EliteFour,
    .callback = InitTilesetAnim_EliteFour,
};

const struct Tileset gTileset_BattleFrontier =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleFrontier,
    .palettes = gTilesetPalettes_BattleFrontier,
    .metatiles = gMetatiles_BattleFrontier,
    .metatileAttributes = gMetatileAttributes_BattleFrontier,
    .callback = NULL,
};

const struct Tileset gTileset_BattlePalace =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattlePalace,
    .palettes = gTilesetPalettes_BattlePalace,
    .metatiles = gMetatiles_BattlePalace,
    .metatileAttributes = gMetatileAttributes_BattlePalace,
    .callback = NULL,
};

const struct Tileset gTileset_BattleDome =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleDome,
    .palettes = gTilesetPalettes_BattleDome,
    .metatiles = gMetatiles_BattleDome,
    .metatileAttributes = gMetatileAttributes_BattleDome,
    .callback = InitTilesetAnim_BattleDome,
};

const struct Tileset gTileset_BattleFactory =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleFactory,
    .palettes = gTilesetPalettes_BattleFactory,
    .metatiles = gMetatiles_BattleFactory,
    .metatileAttributes = gMetatileAttributes_BattleFactory,
    .callback = NULL,
};

const struct Tileset gTileset_BattlePike =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattlePike,
    .palettes = gTilesetPalettes_BattlePike,
    .metatiles = gMetatiles_BattlePike,
    .metatileAttributes = gMetatileAttributes_BattlePike,
    .callback = NULL,
};

const struct Tileset gTileset_BattleArena =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleArena,
    .palettes = gTilesetPalettes_BattleArena,
    .metatiles = gMetatiles_BattleArena,
    .metatileAttributes = gMetatileAttributes_BattleArena,
    .callback = NULL,
};

const struct Tileset gTileset_BattlePyramid =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattlePyramid,
    .palettes = gTilesetPalettes_BattlePyramid,
    .metatiles = gMetatiles_BattlePyramid,
    .metatileAttributes = gMetatileAttributes_BattlePyramid,
    .callback = InitTilesetAnim_BattlePyramid,
};

const struct Tileset gTileset_MirageTower =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MirageTower,
    .palettes = gTilesetPalettes_MirageTower,
    .metatiles = gMetatiles_MirageTower,
    .metatileAttributes = gMetatileAttributes_MirageTower,
    .callback = NULL,
};

const struct Tileset gTileset_MossdeepGameCorner =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MossdeepGameCorner,
    .palettes = gTilesetPalettes_MossdeepGameCorner,
    .metatiles = gMetatiles_MossdeepGameCorner,
    .metatileAttributes = gMetatileAttributes_MossdeepGameCorner,
    .callback = NULL,
};

const struct Tileset gTileset_IslandHarbor =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_IslandHarbor,
    .palettes = gTilesetPalettes_IslandHarbor,
    .metatiles = gMetatiles_IslandHarbor,
    .metatileAttributes = gMetatileAttributes_IslandHarbor,
    .callback = NULL,
};

const struct Tileset gTileset_TrainerHill =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_TrainerHill,
    .palettes = gTilesetPalettes_TrainerHill,
    .metatiles = gMetatiles_TrainerHill,
    .metatileAttributes = gMetatileAttributes_TrainerHill,
    .callback = NULL,
};

const struct Tileset gTileset_NavelRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_NavelRock,
    .palettes = gTilesetPalettes_NavelRock,
    .metatiles = gMetatiles_NavelRock,
    .metatileAttributes = gMetatileAttributes_NavelRock,
    .callback = NULL,
};

const struct Tileset gTileset_BattleFrontierRankingHall =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleFrontierRankingHall,
    .palettes = gTilesetPalettes_BattleFrontierRankingHall,
    .metatiles = gMetatiles_BattleFrontierRankingHall,
    .metatileAttributes = gMetatileAttributes_BattleFrontierRankingHall,
    .callback = NULL,
};

const struct Tileset gTileset_BattleTent =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BattleTent,
    .palettes = gTilesetPalettes_BattleTent,
    .metatiles = gMetatiles_BattleTent,
    .metatileAttributes = gMetatileAttributes_BattleTent,
    .callback = NULL,
};

const struct Tileset gTileset_MysteryEventsHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MysteryEventsHouse,
    .palettes = gTilesetPalettes_MysteryEventsHouse,
    .metatiles = gMetatiles_MysteryEventsHouse,
    .metatileAttributes = gMetatileAttributes_MysteryEventsHouse,
    .callback = NULL,
};

const struct Tileset gTileset_UnionRoom =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_UnionRoom,
    .palettes = gTilesetPalettes_UnionRoom,
    .metatiles = gMetatiles_UnionRoom,
    .metatileAttributes = gMetatileAttributes_UnionRoom,
    .callback = NULL,
};

#else

// FRLG tilesets
const struct Tileset gTileset_BuildingFrlg =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_Building_Frlg,
    .palettes = gTilesetPalettes_Building_Frlg,
    .metatiles = gMetatiles_Building_Frlg,
    .metatileAttributes = gMetatileAttributes_Building_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_General_Frlg =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_General_Frlg,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_PalletTown =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PalletTown,
    .palettes = gTilesetPalettes_PalletTown,
    .metatiles = gMetatiles_PalletTown,
    .metatileAttributes = gMetatileAttributes_PalletTown,
    .callback = NULL,
};

const struct Tileset gTileset_ViridianCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_ViridianCity,
    .palettes = gTilesetPalettes_ViridianCity,
    .metatiles = gMetatiles_ViridianCity,
    .metatileAttributes = gMetatileAttributes_ViridianCity,
    .callback = NULL,
};

const struct Tileset gTileset_PewterCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PewterCity,
    .palettes = gTilesetPalettes_PewterCity,
    .metatiles = gMetatiles_PewterCity,
    .metatileAttributes = gMetatileAttributes_PewterCity,
    .callback = NULL,
};

const struct Tileset gTileset_CeruleanCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeruleanCity,
    .palettes = gTilesetPalettes_CeruleanCity,
    .metatiles = gMetatiles_CeruleanCity,
    .metatileAttributes = gMetatileAttributes_CeruleanCity,
    .callback = NULL,
};

const struct Tileset gTileset_LavenderTown =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_LavenderTown,
    .palettes = gTilesetPalettes_LavenderTown,
    .metatiles = gMetatiles_LavenderTown,
    .metatileAttributes = gMetatileAttributes_LavenderTown,
    .callback = NULL,
};

const struct Tileset gTileset_VermilionCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VermilionCity,
    .palettes = gTilesetPalettes_VermilionCity,
    .metatiles = gMetatiles_VermilionCity,
    .metatileAttributes = gMetatileAttributes_VermilionCity,
    .callback = NULL,
};

const struct Tileset gTileset_CeladonCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeladonCity,
    .palettes = gTilesetPalettes_CeladonCity,
    .metatiles = gMetatiles_CeladonCity,
    .metatileAttributes = gMetatileAttributes_CeladonCity,
    .callback = InitTilesetAnim_CeladonCity,
};

const struct Tileset gTileset_FuchsiaCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_FuchsiaCity,
    .palettes = gTilesetPalettes_FuchsiaCity,
    .metatiles = gMetatiles_FuchsiaCity,
    .metatileAttributes = gMetatileAttributes_FuchsiaCity,
    .callback = NULL,
};

const struct Tileset gTileset_CinnabarIsland =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CinnabarIsland,
    .palettes = gTilesetPalettes_CinnabarIsland,
    .metatiles = gMetatiles_CinnabarIsland,
    .metatileAttributes = gMetatileAttributes_CinnabarIsland,
    .callback = NULL,
};

const struct Tileset gTileset_IndigoPlateau =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_IndigoPlateau,
    .palettes = gTilesetPalettes_IndigoPlateau,
    .metatiles = gMetatiles_IndigoPlateau,
    .metatileAttributes = gMetatileAttributes_IndigoPlateau,
    .callback = NULL,
};

const struct Tileset gTileset_SaffronCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SaffronCity,
    .palettes = gTilesetPalettes_SaffronCity,
    .metatiles = gMetatiles_SaffronCity,
    .metatileAttributes = gMetatileAttributes_SaffronCity,
    .callback = NULL,
};

const struct Tileset gTileset_Mart =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Mart,
    .palettes = gTilesetPalettes_Mart,
    .metatiles = gMetatiles_Mart,
    .metatileAttributes = gMetatileAttributes_Mart,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonCenterFrlg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonCenter_Frlg,
    .palettes = gTilesetPalettes_PokemonCenter_Frlg,
    .metatiles = gMetatiles_PokemonCenter_Frlg,
    .metatileAttributes = gMetatileAttributes_PokemonCenter_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_Cave_Frlg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Cave_Frlg,
    .palettes = gTilesetPalettes_Cave_Frlg,
    .metatiles = gMetatiles_Cave_Frlg,
    .metatileAttributes = gMetatileAttributes_Cave_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_Museum =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Museum,
    .palettes = gTilesetPalettes_Museum,
    .metatiles = gMetatiles_Museum,
    .metatileAttributes = gMetatileAttributes_Museum,
    .callback = NULL,
};

const struct Tileset gTileset_CableClub_Frlg =
{
    .isCompressed = FALSE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CableClub_Frlg,
    .palettes = gTilesetPalettes_CableClub_Frlg,
    .metatiles = gMetatiles_CableClub_Frlg,
    .metatileAttributes = gMetatileAttributes_CableClub_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_BikeShop_Frlg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BikeShop_Frlg,
    .palettes = gTilesetPalettes_BikeShop_Frlg,
    .metatiles = gMetatiles_BikeShop_Frlg,
    .metatileAttributes = gMetatileAttributes_BikeShop_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_GenericBuilding1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GenericBuilding1,
    .palettes = gTilesetPalettes_GenericBuilding1,
    .metatiles = gMetatiles_GenericBuilding1,
    .metatileAttributes = gMetatileAttributes_GenericBuilding1,
    .callback = NULL,
};

const struct Tileset gTileset_Lab_Frlg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Lab_Frlg,
    .palettes = gTilesetPalettes_Lab_Frlg,
    .metatiles = gMetatiles_Lab_Frlg,
    .metatileAttributes = gMetatileAttributes_Lab_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_FuchsiaGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_FuchsiaGym,
    .palettes = gTilesetPalettes_FuchsiaGym,
    .metatiles = gMetatiles_FuchsiaGym,
    .metatileAttributes = gMetatileAttributes_FuchsiaGym,
    .callback = NULL,
};

const struct Tileset gTileset_ViridianGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_ViridianGym,
    .palettes = gTilesetPalettes_ViridianGym,
    .metatiles = gMetatiles_ViridianGym,
    .metatileAttributes = gMetatileAttributes_ViridianGym,
    .callback = NULL,
};

const struct Tileset gTileset_HoennBuilding =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_HoennBuilding,
    .palettes = gTilesetPalettes_HoennBuilding,
    .metatiles = gMetatiles_HoennBuilding,
    .metatileAttributes = gMetatileAttributes_HoennBuilding,
    .callback = NULL,
};

const struct Tileset gTileset_GameCorner =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GameCorner,
    .palettes = gTilesetPalettes_GameCorner,
    .metatiles = gMetatiles_GameCorner,
    .metatileAttributes = gMetatileAttributes_GameCorner,
    .callback = NULL,
};

const struct Tileset gTileset_PewterGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PewterGym,
    .palettes = gTilesetPalettes_PewterGym,
    .metatiles = gMetatiles_PewterGym,
    .metatileAttributes = gMetatileAttributes_PewterGym,
    .callback = NULL,
};

const struct Tileset gTileset_CeruleanGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeruleanGym,
    .palettes = gTilesetPalettes_CeruleanGym,
    .metatiles = gMetatiles_CeruleanGym,
    .metatileAttributes = gMetatileAttributes_CeruleanGym,
    .callback = NULL,
};

const struct Tileset gTileset_VermilionGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VermilionGym,
    .palettes = gTilesetPalettes_VermilionGym,
    .metatiles = gMetatiles_VermilionGym,
    .metatileAttributes = gMetatileAttributes_VermilionGym,
    .callback = InitTilesetAnim_VermilionGym,
};

const struct Tileset gTileset_CeladonGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeladonGym,
    .palettes = gTilesetPalettes_CeladonGym,
    .metatiles = gMetatiles_CeladonGym,
    .metatileAttributes = gMetatileAttributes_CeladonGym,
    .callback = InitTilesetAnim_CeladonGym,
};

const struct Tileset gTileset_SaffronGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SaffronGym,
    .palettes = gTilesetPalettes_SaffronGym,
    .metatiles = gMetatiles_SaffronGym,
    .metatileAttributes = gMetatileAttributes_SaffronGym,
    .callback = NULL,
};

const struct Tileset gTileset_CinnabarGym =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CinnabarGym,
    .palettes = gTilesetPalettes_CinnabarGym,
    .metatiles = gMetatiles_CinnabarGym,
    .metatileAttributes = gMetatileAttributes_CinnabarGym,
    .callback = NULL,
};

const struct Tileset gTileset_SSAnne =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SSAnne,
    .palettes = gTilesetPalettes_SSAnne,
    .metatiles = gMetatiles_SSAnne,
    .metatileAttributes = gMetatileAttributes_SSAnne,
    .callback = NULL,
};

const struct Tileset gTileset_ViridianForest =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_ViridianForest,
    .palettes = gTilesetPalettes_ViridianForest,
    .metatiles = gMetatiles_ViridianForest,
    .metatileAttributes = gMetatileAttributes_ViridianForest,
    .callback = NULL,
};

const struct Tileset gTileset_UnusedGatehouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_UnusedGatehouse1,
    .palettes = gTilesetPalettes_UnusedGatehouse1,
    .metatiles = gMetatiles_UnusedGatehouse1,
    .metatileAttributes = gMetatileAttributes_UnusedGatehouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RockTunnel =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RockTunnel,
    .palettes = gTilesetPalettes_RockTunnel,
    .metatiles = gMetatiles_RockTunnel,
    .metatileAttributes = gMetatileAttributes_RockTunnel,
    .callback = NULL,
};

const struct Tileset gTileset_DiglettsCave =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_DiglettsCave,
    .palettes = gTilesetPalettes_DiglettsCave,
    .metatiles = gMetatiles_DiglettsCave,
    .metatileAttributes = gMetatileAttributes_DiglettsCave,
    .callback = NULL,
};

const struct Tileset gTileset_SeafoamIslands =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SeafoamIslands,
    .palettes = gTilesetPalettes_SeafoamIslands,
    .metatiles = gMetatiles_SeafoamIslands,
    .metatileAttributes = gMetatileAttributes_SeafoamIslands,
    .callback = NULL,
};

const struct Tileset gTileset_UnusedGatehouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_UnusedGatehouse2,
    .palettes = gTilesetPalettes_UnusedGatehouse2,
    .metatiles = gMetatiles_UnusedGatehouse2,
    .metatileAttributes = gMetatileAttributes_UnusedGatehouse2,
    .callback = NULL,
};

const struct Tileset gTileset_CeruleanCave =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeruleanCave,
    .palettes = gTilesetPalettes_CeruleanCave,
    .metatiles = gMetatiles_CeruleanCave,
    .metatileAttributes = gMetatileAttributes_CeruleanCave,
    .callback = NULL,
};

const struct Tileset gTileset_DepartmentStore =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_DepartmentStore,
    .palettes = gTilesetPalettes_DepartmentStore,
    .metatiles = gMetatiles_DepartmentStore,
    .metatileAttributes = gMetatileAttributes_DepartmentStore,
    .callback = NULL,
};

const struct Tileset gTileset_GenericBuilding2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GenericBuilding2,
    .palettes = gTilesetPalettes_GenericBuilding2,
    .metatiles = gMetatiles_GenericBuilding2,
    .metatileAttributes = gMetatileAttributes_GenericBuilding2,
    .callback = NULL,
};

const struct Tileset gTileset_PowerPlant =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PowerPlant,
    .palettes = gTilesetPalettes_PowerPlant,
    .metatiles = gMetatiles_PowerPlant,
    .metatileAttributes = gMetatileAttributes_PowerPlant,
    .callback = NULL,
};

const struct Tileset gTileset_SeaCottage =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SeaCottage,
    .palettes = gTilesetPalettes_SeaCottage,
    .metatiles = gMetatiles_SeaCottage,
    .metatileAttributes = gMetatileAttributes_SeaCottage,
    .callback = NULL,
};

const struct Tileset gTileset_SilphCo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Condominiums,
    .palettes = gTilesetPalettes_Condominiums,
    .metatiles = gMetatiles_SilphCo,
    .metatileAttributes = gMetatileAttributes_SilphCo,
    .callback = InitTilesetAnim_SilphCo,
};

const struct Tileset gTileset_UndergroundPath =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_UndergroundPath,
    .palettes = gTilesetPalettes_UndergroundPath,
    .metatiles = gMetatiles_UndergroundPath,
    .metatileAttributes = gMetatileAttributes_UndergroundPath,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonTower =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonTower,
    .palettes = gTilesetPalettes_PokemonTower,
    .metatiles = gMetatiles_PokemonTower,
    .metatileAttributes = gMetatileAttributes_PokemonTower,
    .callback = NULL,
};

const struct Tileset gTileset_SafariZoneBuilding =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SafariZoneBuilding,
    .palettes = gTilesetPalettes_SafariZoneBuilding,
    .metatiles = gMetatiles_SafariZoneBuilding,
    .metatileAttributes = gMetatileAttributes_SafariZoneBuilding,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonMansion =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonMansion,
    .palettes = gTilesetPalettes_PokemonMansion,
    .metatiles = gMetatiles_PokemonMansion,
    .metatileAttributes = gMetatileAttributes_PokemonMansion,
    .callback = NULL,
};

const struct Tileset gTileset_RestaurantHotel =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RestaurantHotel,
    .palettes = gTilesetPalettes_RestaurantHotel,
    .metatiles = gMetatiles_RestaurantHotel,
    .metatileAttributes = gMetatileAttributes_RestaurantHotel,
    .callback = NULL,
};

const struct Tileset gTileset_School =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_School,
    .palettes = gTilesetPalettes_School,
    .metatiles = gMetatiles_School,
    .metatileAttributes = gMetatileAttributes_School,
    .callback = NULL,
};

const struct Tileset gTileset_FanClubDaycare =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_FanClubDaycare,
    .palettes = gTilesetPalettes_FanClubDaycare,
    .metatiles = gMetatiles_FanClubDaycare,
    .metatileAttributes = gMetatileAttributes_FanClubDaycare,
    .callback = NULL,
};

const struct Tileset gTileset_Condominiums =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_Condominiums,
    .palettes = gTilesetPalettes_Condominiums,
    .metatiles = gMetatiles_Condominiums,
    .metatileAttributes = gMetatileAttributes_Condominiums,
    .callback = NULL,
};

const struct Tileset gTileset_BurgledHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BurgledHouse,
    .palettes = gTilesetPalettes_BurgledHouse,
    .metatiles = gMetatiles_BurgledHouse,
    .metatileAttributes = gMetatileAttributes_BurgledHouse,
    .callback = NULL,
};

const struct Tileset gTileset_MtEmber =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_MtEmber,
    .palettes = gTilesetPalettes_MtEmber,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_BerryForest =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_BerryForest,
    .palettes = gTilesetPalettes_BerryForest,
    .metatiles = gMetatiles_BerryForest,
    .metatileAttributes = gMetatileAttributes_BerryForest,
    .callback = NULL,
};

const struct Tileset gTileset_NavelRock_Frlg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_NavelRock_Frlg,
    .palettes = gTilesetPalettes_NavelRock_Frlg,
    .metatiles = gMetatiles_NavelRock_Frlg,
    .metatileAttributes = gMetatileAttributes_NavelRock_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_TanobyRuins =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_TanobyRuins,
    .palettes = gTilesetPalettes_TanobyRuins,
    .metatiles = gMetatiles_TanobyRuins,
    .metatileAttributes = gMetatileAttributes_TanobyRuins,
    .callback = NULL,
};

const struct Tileset gTileset_SeviiIslands123 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SeviiIslands123,
    .palettes = gTilesetPalettes_SeviiIslands123,
    .metatiles = gMetatiles_SeviiIslands123,
    .metatileAttributes = gMetatileAttributes_SeviiIslands123,
    .callback = NULL,
};

const struct Tileset gTileset_SeviiIslands45 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SeviiIslands45,
    .palettes = gTilesetPalettes_SeviiIslands45,
    .metatiles = gMetatiles_SeviiIslands45,
    .metatileAttributes = gMetatileAttributes_SeviiIslands45,
    .callback = NULL,
};

const struct Tileset gTileset_SeviiIslands67 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_SeviiIslands67,
    .palettes = gTilesetPalettes_SeviiIslands67,
    .metatiles = gMetatiles_SeviiIslands67,
    .metatileAttributes = gMetatileAttributes_SeviiIslands67,
    .callback = NULL,
};

const struct Tileset gTileset_TrainerTower =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_TrainerTower,
    .palettes = gTilesetPalettes_TrainerTower,
    .metatiles = gMetatiles_TrainerTower,
    .metatileAttributes = gMetatileAttributes_TrainerTower,
    .callback = NULL,
};

const struct Tileset gTileset_IslandHarbor_Frlg =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_IslandHarbor_Frlg,
    .palettes = gTilesetPalettes_IslandHarbor_Frlg,
    .metatiles = gMetatiles_IslandHarbor_Frlg,
    .metatileAttributes = gMetatileAttributes_IslandHarbor_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_PokemonLeague =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_PokemonLeague,
    .palettes = gTilesetPalettes_PokemonLeague,
    .metatiles = gMetatiles_PokemonLeague,
    .metatileAttributes = gMetatileAttributes_PokemonLeague,
    .callback = NULL,
};

const struct Tileset gTileset_HallOfFame =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_HallOfFame,
    .palettes = gTilesetPalettes_HallOfFame,
    .metatiles = gMetatiles_HallOfFame,
    .metatileAttributes = gMetatileAttributes_HallOfFame,
    .callback = NULL,
};

#endif // IS_FRLG

const struct Tileset gTileset_GeneralSnow =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_General_Frlg,
    .palettes = gTilesetPalettes_GeneralSnow,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_GeneralCanyon =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_General_Frlg,
    .palettes = gTilesetPalettes_GeneralCanyon,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_GeneralDesert =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_General_Frlg,
    .palettes = gTilesetPalettes_GeneralDesert,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CeladonGymIce =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeladonGym,
    .palettes = gTilesetPalettes_CeladonGymIce,
    .metatiles = gMetatiles_CeladonGym,
    .metatileAttributes = gMetatileAttributes_CeladonGym,
    .callback = InitTilesetAnim_CeladonGym,
};

const struct Tileset gTileset_CeladonGymDesert =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeladonGym,
    .palettes = gTilesetPalettes_CeladonGymDesert,
    .metatiles = gMetatiles_CeladonGym,
    .metatileAttributes = gMetatileAttributes_CeladonGym,
    .callback = InitTilesetAnim_CeladonGym,
};

const struct Tileset gTileset_RockTunnelIce =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RockTunnel,
    .palettes = gTilesetPalettes_RockTunnelIce,
    .metatiles = gMetatiles_RockTunnel,
    .metatileAttributes = gMetatileAttributes_RockTunnel,
    .callback = NULL,
};

const struct Tileset gTileset_RockTunnelDesert =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RockTunnel,
    .palettes = gTilesetPalettes_RockTunnelDesert,
    .metatiles = gMetatiles_RockTunnel,
    .metatileAttributes = gMetatileAttributes_RockTunnel,
    .callback = NULL,
};

const struct Tileset gTileset_RockTunnelLava =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RockTunnel,
    .palettes = gTilesetPalettes_RockTunnelLava,
    .metatiles = gMetatiles_RockTunnel,
    .metatileAttributes = gMetatileAttributes_RockTunnel,
    .callback = NULL,
};

const struct Tileset gTileset_CeladonGymSteel =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeladonGym,
    .palettes = gTilesetPalettes_CeladonGymSteel,
    .metatiles = gMetatiles_CeladonGym,
    .metatileAttributes = gMetatileAttributes_CeladonGym,
    .callback = InitTilesetAnim_CeladonGym,
};

const struct Tileset gTileset_CeruleanGymPsychic =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeruleanGym,
    .palettes = gTilesetPalettes_CeruleanGymPsychic,
    .metatiles = gMetatiles_CeruleanGym,
    .metatileAttributes = gMetatileAttributes_CeruleanGym,
    .callback = NULL,
};

const struct Tileset gTileset_CeladonGymEmber =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CeladonGym,
    .palettes = gTilesetPalettes_CeladonGymEmber,
    .metatiles = gMetatiles_CeladonGym,
    .metatileAttributes = gMetatileAttributes_CeladonGym,
    .callback = InitTilesetAnim_CeladonGym,
};

const struct Tileset gTileset_G4Main =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4Main,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainSnow =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainSnow,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainMarsh =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainMarsh,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainCanyon =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainCanyon,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainDesert =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainDesert,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainAsh =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainAsh,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainHighland =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainHighland,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4MainAutumn =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainAutumn,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4SeviiIslands123 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4SeviiIslands123,
    .palettes = gTilesetPalettes_G4SeviiIslands123,
    .metatiles = gMetatiles_G4SeviiIslands123,
    .metatileAttributes = gMetatileAttributes_G4SeviiIslands123,
    .callback = NULL,
};

const struct Tileset gTileset_G4PalletTown =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4PalletTown,
    .palettes = gTilesetPalettes_G4PalletTown,
    .metatiles = gMetatiles_G4PalletTown,
    .metatileAttributes = gMetatileAttributes_G4PalletTown,
    .callback = NULL,
};

const struct Tileset gTileset_G4LavenderTownMarsh =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4LavenderTown,
    .palettes = gTilesetPalettes_G4LavenderTownMarsh,
    .metatiles = gMetatiles_G4LavenderTown,
    .metatileAttributes = gMetatileAttributes_G4LavenderTown,
    .callback = NULL,
};

const struct Tileset gTileset_G4BerryForestMarsh =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4BerryForest,
    .palettes = gTilesetPalettes_G4BerryForestMarsh,
    .metatiles = gMetatiles_G4BerryForest,
    .metatileAttributes = gMetatileAttributes_G4BerryForest,
    .callback = NULL,
};

const struct Tileset gTileset_G4PewterCityCanyon =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4PewterCity,
    .palettes = gTilesetPalettes_G4PewterCityCanyon,
    .metatiles = gMetatiles_G4PewterCity,
    .metatileAttributes = gMetatileAttributes_G4PewterCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4CeruleanCitySnow =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4CeruleanCity,
    .palettes = gTilesetPalettes_G4CeruleanCitySnow,
    .metatiles = gMetatiles_G4CeruleanCity,
    .metatileAttributes = gMetatileAttributes_G4CeruleanCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4SeafoamIslandsSnow =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4SeafoamIslands,
    .palettes = gTilesetPalettes_G4SeafoamIslandsSnow,
    .metatiles = gMetatiles_G4SeafoamIslands,
    .metatileAttributes = gMetatileAttributes_G4SeafoamIslands,
    .callback = NULL,
};

const struct Tileset gTileset_G4FuchsiaCityDesert =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4FuchsiaCity,
    .palettes = gTilesetPalettes_G4FuchsiaCityDesert,
    .metatiles = gMetatiles_G4FuchsiaCity,
    .metatileAttributes = gMetatileAttributes_G4FuchsiaCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4CinnabarIslandDesert =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4CinnabarIsland,
    .palettes = gTilesetPalettes_G4CinnabarIslandDesert,
    .metatiles = gMetatiles_G4CinnabarIsland,
    .metatileAttributes = gMetatileAttributes_G4CinnabarIsland,
    .callback = NULL,
};

const struct Tileset gTileset_G4SaffronCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4SaffronCity,
    .palettes = gTilesetPalettes_G4SaffronCity,
    .metatiles = gMetatiles_G4SaffronCity,
    .metatileAttributes = gMetatileAttributes_G4SaffronCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4CeruleanCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4CeruleanCity,
    .palettes = gTilesetPalettes_G4CeruleanCity,
    .metatiles = gMetatiles_G4CeruleanCity,
    .metatileAttributes = gMetatileAttributes_G4CeruleanCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4PewterCityHighland =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4PewterCity,
    .palettes = gTilesetPalettes_G4PewterCityHighland,
    .metatiles = gMetatiles_G4PewterCity,
    .metatileAttributes = gMetatileAttributes_G4PewterCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4ViridianCityAutumn =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4ViridianCity,
    .palettes = gTilesetPalettes_G4ViridianCityAutumn,
    .metatiles = gMetatiles_G4ViridianCity,
    .metatileAttributes = gMetatileAttributes_G4ViridianCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4IndigoPlateauAutumn =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4IndigoPlateau,
    .palettes = gTilesetPalettes_G4IndigoPlateauAutumn,
    .metatiles = gMetatiles_G4IndigoPlateau,
    .metatileAttributes = gMetatileAttributes_G4IndigoPlateau,
    .callback = NULL,
};

const struct Tileset gTileset_G4CinnabarIslandAsh =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4CinnabarIsland,
    .palettes = gTilesetPalettes_G4CinnabarIslandAsh,
    .metatiles = gMetatiles_G4CinnabarIsland,
    .metatileAttributes = gMetatileAttributes_G4CinnabarIsland,
    .callback = NULL,
};

const struct Tileset gTileset_G4PewterCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4PewterCity,
    .palettes = gTilesetPalettes_G4PewterCity,
    .metatiles = gMetatiles_G4PewterCity,
    .metatileAttributes = gMetatileAttributes_G4PewterCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4ViridianCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4ViridianCity,
    .palettes = gTilesetPalettes_G4ViridianCity,
    .metatiles = gMetatiles_G4ViridianCity,
    .metatileAttributes = gMetatileAttributes_G4ViridianCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4VermilionCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4VermilionCity,
    .palettes = gTilesetPalettes_G4VermilionCity,
    .metatiles = gMetatiles_G4VermilionCity,
    .metatileAttributes = gMetatileAttributes_G4VermilionCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4CeladonCity =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4CeladonCity,
    .palettes = gTilesetPalettes_G4CeladonCity,
    .metatiles = gMetatiles_G4CeladonCity,
    .metatileAttributes = gMetatileAttributes_G4CeladonCity,
    .callback = NULL,
};

const struct Tileset gTileset_G4SeviiIslands123Canyon =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4SeviiIslands123,
    .palettes = gTilesetPalettes_G4SeviiIslands123Canyon,
    .metatiles = gMetatiles_G4SeviiIslands123,
    .metatileAttributes = gMetatileAttributes_G4SeviiIslands123,
    .callback = NULL,
};

const struct Tileset gTileset_G4SeviiIslands123Ash =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4SeviiIslands123,
    .palettes = gTilesetPalettes_G4SeviiIslands123Ash,
    .metatiles = gMetatiles_G4SeviiIslands123,
    .metatileAttributes = gMetatileAttributes_G4SeviiIslands123,
    .callback = NULL,
};

const struct Tileset gTileset_G4BerryForest =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4BerryForest,
    .palettes = gTilesetPalettes_G4BerryForest,
    .metatiles = gMetatiles_G4BerryForest,
    .metatileAttributes = gMetatileAttributes_G4BerryForest,
    .callback = NULL,
};

const struct Tileset gTileset_CaveTideMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveTideMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveTide =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveTide,
    .palettes = gTilesetPalettes_CaveTide,
    .metatiles = gMetatiles_CaveTide,
    .metatileAttributes = gMetatileAttributes_CaveTide,
    .callback = NULL,
};

const struct Tileset gTileset_CaveTideRoom =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveTideRoom,
    .palettes = gTilesetPalettes_CaveTideRoom,
    .metatiles = gMetatiles_CaveTideRoom,
    .metatileAttributes = gMetatileAttributes_CaveTideRoom,
    .callback = NULL,
};

const struct Tileset gTileset_CaveGloamMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveGloamMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveGloam =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveGloam,
    .palettes = gTilesetPalettes_CaveGloam,
    .metatiles = gMetatiles_CaveGloam,
    .metatileAttributes = gMetatileAttributes_CaveGloam,
    .callback = NULL,
};

const struct Tileset gTileset_CaveGloamLow =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveGloamLow,
    .palettes = gTilesetPalettes_CaveGloamLow,
    .metatiles = gMetatiles_CaveGloamLow,
    .metatileAttributes = gMetatileAttributes_CaveGloamLow,
    .callback = NULL,
};

const struct Tileset gTileset_CaveDigMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveDigMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveDig =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveDig,
    .palettes = gTilesetPalettes_CaveDig,
    .metatiles = gMetatiles_CaveDig,
    .metatileAttributes = gMetatileAttributes_CaveDig,
    .callback = NULL,
};

const struct Tileset gTileset_CaveDigLabMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveDigLabMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveDigLab =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveDigLab,
    .palettes = gTilesetPalettes_CaveDigLab,
    .metatiles = gMetatiles_CaveDigLab,
    .metatileAttributes = gMetatileAttributes_CaveDigLab,
    .callback = NULL,
};

const struct Tileset gTileset_CaveAegisMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveAegisMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveAegis =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveAegis,
    .palettes = gTilesetPalettes_CaveAegis,
    .metatiles = gMetatiles_CaveAegis,
    .metatileAttributes = gMetatileAttributes_CaveAegis,
    .callback = NULL,
};

const struct Tileset gTileset_CaveAegisLowMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveAegisLowMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveAegisLow =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveAegisLow,
    .palettes = gTilesetPalettes_CaveAegisLow,
    .metatiles = gMetatiles_CaveAegisLow,
    .metatileAttributes = gMetatileAttributes_CaveAegisLow,
    .callback = NULL,
};

const struct Tileset gTileset_CaveAegisShrineMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveAegisShrineMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveAegisShrine =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveAegisShrine,
    .palettes = gTilesetPalettes_CaveAegisShrine,
    .metatiles = gMetatiles_CaveAegisShrine,
    .metatileAttributes = gMetatileAttributes_CaveAegisShrine,
    .callback = NULL,
};

const struct Tileset gTileset_CaveHollow =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveHollow,
    .palettes = gTilesetPalettes_CaveHollow,
    .metatiles = gMetatiles_CaveHollow,
    .metatileAttributes = gMetatileAttributes_CaveHollow,
    .callback = NULL,
};

const struct Tileset gTileset_RoomTidemarkTownHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomTidemarkTownHouse,
    .palettes = gTilesetPalettes_RoomTidemarkTownHouse,
    .metatiles = gMetatiles_RoomTidemarkTownHouse,
    .metatileAttributes = gMetatileAttributes_RoomTidemarkTownHouse,
    .callback = NULL,
};

const struct Tileset gTileset_RoomTidemarkTownShellHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomTidemarkTownShellHouse,
    .palettes = gTilesetPalettes_RoomTidemarkTownShellHouse,
    .metatiles = gMetatiles_RoomTidemarkTownShellHouse,
    .metatileAttributes = gMetatileAttributes_RoomTidemarkTownShellHouse,
    .callback = NULL,
};

const struct Tileset gTileset_RoomDuskmurkTownHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomDuskmurkTownHouse1,
    .palettes = gTilesetPalettes_RoomDuskmurkTownHouse1,
    .metatiles = gMetatiles_RoomDuskmurkTownHouse1,
    .metatileAttributes = gMetatileAttributes_RoomDuskmurkTownHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomDuskmurkTownHouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomDuskmurkTownHouse2,
    .palettes = gTilesetPalettes_RoomDuskmurkTownHouse2,
    .metatiles = gMetatiles_RoomDuskmurkTownHouse2,
    .metatileAttributes = gMetatileAttributes_RoomDuskmurkTownHouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomGlaciaCityHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomGlaciaCityHouse1,
    .palettes = gTilesetPalettes_RoomGlaciaCityHouse1,
    .metatiles = gMetatiles_RoomGlaciaCityHouse1,
    .metatileAttributes = gMetatileAttributes_RoomGlaciaCityHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomGlaciaCityHouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomGlaciaCityHouse2,
    .palettes = gTilesetPalettes_RoomGlaciaCityHouse2,
    .metatiles = gMetatiles_RoomGlaciaCityHouse2,
    .metatileAttributes = gMetatileAttributes_RoomGlaciaCityHouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomGlaciaCityHouse3 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomGlaciaCityHouse3,
    .palettes = gTilesetPalettes_RoomGlaciaCityHouse3,
    .metatiles = gMetatiles_RoomGlaciaCityHouse3,
    .metatileAttributes = gMetatileAttributes_RoomGlaciaCityHouse3,
    .callback = NULL,
};

const struct Tileset gTileset_RoomDuneScarHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomDuneScarHouse1,
    .palettes = gTilesetPalettes_RoomDuneScarHouse1,
    .metatiles = gMetatiles_RoomDuneScarHouse1,
    .metatileAttributes = gMetatileAttributes_RoomDuneScarHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomDuneScarHouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomDuneScarHouse2,
    .palettes = gTilesetPalettes_RoomDuneScarHouse2,
    .metatiles = gMetatiles_RoomDuneScarHouse2,
    .metatileAttributes = gMetatileAttributes_RoomDuneScarHouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomLumaraCityHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomLumaraCityHouse1,
    .palettes = gTilesetPalettes_RoomLumaraCityHouse1,
    .metatiles = gMetatiles_RoomLumaraCityHouse1,
    .metatileAttributes = gMetatileAttributes_RoomLumaraCityHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomLumaraCityHouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomLumaraCityHouse2,
    .palettes = gTilesetPalettes_RoomLumaraCityHouse2,
    .metatiles = gMetatiles_RoomLumaraCityHouse2,
    .metatileAttributes = gMetatileAttributes_RoomLumaraCityHouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCloudRidgeHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCloudRidgeHouse1,
    .palettes = gTilesetPalettes_RoomCloudRidgeHouse1,
    .metatiles = gMetatiles_RoomCloudRidgeHouse1,
    .metatileAttributes = gMetatileAttributes_RoomCloudRidgeHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCloudRidgeHouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCloudRidgeHouse2,
    .palettes = gTilesetPalettes_RoomCloudRidgeHouse2,
    .metatiles = gMetatiles_RoomCloudRidgeHouse2,
    .metatileAttributes = gMetatileAttributes_RoomCloudRidgeHouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomDrakeshireHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomDrakeshireHouse1,
    .palettes = gTilesetPalettes_RoomDrakeshireHouse1,
    .metatiles = gMetatiles_RoomDrakeshireHouse1,
    .metatileAttributes = gMetatileAttributes_RoomDrakeshireHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomPlayersHouse =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomPlayersHouse,
    .palettes = gTilesetPalettes_RoomPlayersHouse,
    .metatiles = gMetatiles_RoomPlayersHouse,
    .metatileAttributes = gMetatileAttributes_RoomPlayersHouse,
    .callback = NULL,
};

const struct Tileset gTileset_RoomAlmondsLab =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomAlmondsLab,
    .palettes = gTilesetPalettes_RoomAlmondsLab,
    .metatiles = gMetatiles_RoomAlmondsLab,
    .metatileAttributes = gMetatileAttributes_RoomAlmondsLab,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterTidemark =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterTidemark,
    .palettes = gTilesetPalettes_RoomCenterTidemark,
    .metatiles = gMetatiles_RoomCenterTidemark,
    .metatileAttributes = gMetatileAttributes_RoomCenterTidemark,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterDuskmurk =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterDuskmurk,
    .palettes = gTilesetPalettes_RoomCenterDuskmurk,
    .metatiles = gMetatiles_RoomCenterDuskmurk,
    .metatileAttributes = gMetatileAttributes_RoomCenterDuskmurk,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterGlacia =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterGlacia,
    .palettes = gTilesetPalettes_RoomCenterGlacia,
    .metatiles = gMetatiles_RoomCenterGlacia,
    .metatileAttributes = gMetatileAttributes_RoomCenterGlacia,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterDuneScar =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterDuneScar,
    .palettes = gTilesetPalettes_RoomCenterDuneScar,
    .metatiles = gMetatiles_RoomCenterDuneScar,
    .metatileAttributes = gMetatileAttributes_RoomCenterDuneScar,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterLumara =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterLumara,
    .palettes = gTilesetPalettes_RoomCenterLumara,
    .metatiles = gMetatiles_RoomCenterLumara,
    .metatileAttributes = gMetatileAttributes_RoomCenterLumara,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterCloudRidge =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterCloudRidge,
    .palettes = gTilesetPalettes_RoomCenterCloudRidge,
    .metatiles = gMetatiles_RoomCenterCloudRidge,
    .metatileAttributes = gMetatileAttributes_RoomCenterCloudRidge,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterDrakeshire =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterDrakeshire,
    .palettes = gTilesetPalettes_RoomCenterDrakeshire,
    .metatiles = gMetatiles_RoomCenterDrakeshire,
    .metatileAttributes = gMetatileAttributes_RoomCenterDrakeshire,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartTidemark =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartTidemark,
    .palettes = gTilesetPalettes_RoomMartTidemark,
    .metatiles = gMetatiles_RoomMartTidemark,
    .metatileAttributes = gMetatileAttributes_RoomMartTidemark,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartDuskmurk =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartDuskmurk,
    .palettes = gTilesetPalettes_RoomMartDuskmurk,
    .metatiles = gMetatiles_RoomMartDuskmurk,
    .metatileAttributes = gMetatileAttributes_RoomMartDuskmurk,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartGlacia =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartGlacia,
    .palettes = gTilesetPalettes_RoomMartGlacia,
    .metatiles = gMetatiles_RoomMartGlacia,
    .metatileAttributes = gMetatileAttributes_RoomMartGlacia,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartDuneScar =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartDuneScar,
    .palettes = gTilesetPalettes_RoomMartDuneScar,
    .metatiles = gMetatiles_RoomMartDuneScar,
    .metatileAttributes = gMetatileAttributes_RoomMartDuneScar,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartLumara =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartLumara,
    .palettes = gTilesetPalettes_RoomMartLumara,
    .metatiles = gMetatiles_RoomMartLumara,
    .metatileAttributes = gMetatileAttributes_RoomMartLumara,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartCloudRidge =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartCloudRidge,
    .palettes = gTilesetPalettes_RoomMartCloudRidge,
    .metatiles = gMetatiles_RoomMartCloudRidge,
    .metatileAttributes = gMetatileAttributes_RoomMartCloudRidge,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartDrakeshire =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartDrakeshire,
    .palettes = gTilesetPalettes_RoomMartDrakeshire,
    .metatiles = gMetatiles_RoomMartDrakeshire,
    .metatileAttributes = gMetatileAttributes_RoomMartDrakeshire,
    .callback = NULL,
};

const struct Tileset gTileset_RoomHarborTidemark =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomHarborTidemark,
    .palettes = gTilesetPalettes_RoomHarborTidemark,
    .metatiles = gMetatiles_RoomHarborTidemark,
    .metatileAttributes = gMetatileAttributes_RoomHarborTidemark,
    .callback = NULL,
};

const struct Tileset gTileset_RoomHarborDuskmurk =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomHarborDuskmurk,
    .palettes = gTilesetPalettes_RoomHarborDuskmurk,
    .metatiles = gMetatiles_RoomHarborDuskmurk,
    .metatileAttributes = gMetatileAttributes_RoomHarborDuskmurk,
    .callback = NULL,
};

const struct Tileset gTileset_RoomHarborGlacia =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomHarborGlacia,
    .palettes = gTilesetPalettes_RoomHarborGlacia,
    .metatiles = gMetatiles_RoomHarborGlacia,
    .metatileAttributes = gMetatileAttributes_RoomHarborGlacia,
    .callback = NULL,
};

const struct Tileset gTileset_RoomHarborDuneScar =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomHarborDuneScar,
    .palettes = gTilesetPalettes_RoomHarborDuneScar,
    .metatiles = gMetatiles_RoomHarborDuneScar,
    .metatileAttributes = gMetatileAttributes_RoomHarborDuneScar,
    .callback = NULL,
};

const struct Tileset gTileset_HelixBuilding =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_Building_Frlg,
    .palettes = gTilesetPalettes_HelixBuilding,
    .metatiles = gMetatiles_Building_Frlg,
    .metatileAttributes = gMetatileAttributes_Building_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_HelixTower =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_HelixTower,
    .palettes = gTilesetPalettes_HelixTower,
    .metatiles = gMetatiles_HelixTower,
    .metatileAttributes = gMetatileAttributes_HelixTower,
    .callback = InitTilesetAnim_SilphCo,
};

const struct Tileset gTileset_HelixOffice =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_HelixOffice,
    .palettes = gTilesetPalettes_HelixOffice,
    .metatiles = gMetatiles_HelixOffice,
    .metatileAttributes = gMetatileAttributes_HelixOffice,
    .callback = NULL,
};

const struct Tileset gTileset_HelixLab =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_HelixLab,
    .palettes = gTilesetPalettes_HelixLab,
    .metatiles = gMetatiles_HelixLab,
    .metatileAttributes = gMetatileAttributes_HelixLab,
    .callback = NULL,
};

const struct Tileset gTileset_G4MainNight =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_G4Main,
    .palettes = gTilesetPalettes_G4MainNight,
    .metatiles = gMetatiles_G4Main,
    .metatileAttributes = gMetatileAttributes_G4Main,
    .callback = InitTilesetAnim_G4Main,
};

const struct Tileset gTileset_G4NightfallNight =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4Nightfall,
    .palettes = gTilesetPalettes_G4NightfallNight,
    .metatiles = gMetatiles_G4Nightfall,
    .metatileAttributes = gMetatileAttributes_G4Nightfall,
    .callback = NULL,
};

const struct Tileset gTileset_G4NightRooms =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4NightRooms,
    .palettes = gTilesetPalettes_G4NightRooms,
    .metatiles = gMetatiles_G4NightRooms,
    .metatileAttributes = gMetatileAttributes_G4NightRooms,
    .callback = NULL,
};

const struct Tileset gTileset_GymTidemark =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymTidemark,
    .palettes = gTilesetPalettes_GymTidemark,
    .metatiles = gMetatiles_GymTidemark,
    .metatileAttributes = gMetatileAttributes_GymTidemark,
    .callback = NULL,
};

const struct Tileset gTileset_GymTidemarkTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymTidemarkTwo,
    .palettes = gTilesetPalettes_GymTidemarkTwo,
    .metatiles = gMetatiles_GymTidemarkTwo,
    .metatileAttributes = gMetatileAttributes_GymTidemarkTwo,
    .callback = NULL,
};

const struct Tileset gTileset_GymDuskmurk =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymDuskmurk,
    .palettes = gTilesetPalettes_GymDuskmurk,
    .metatiles = gMetatiles_GymDuskmurk,
    .metatileAttributes = gMetatileAttributes_GymDuskmurk,
    .callback = NULL,
};

const struct Tileset gTileset_GymDuskmurkTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymDuskmurkTwo,
    .palettes = gTilesetPalettes_GymDuskmurkTwo,
    .metatiles = gMetatiles_GymDuskmurkTwo,
    .metatileAttributes = gMetatileAttributes_GymDuskmurkTwo,
    .callback = NULL,
};

const struct Tileset gTileset_GymGlacia =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymGlacia,
    .palettes = gTilesetPalettes_GymGlacia,
    .metatiles = gMetatiles_GymGlacia,
    .metatileAttributes = gMetatileAttributes_GymGlacia,
    .callback = NULL,
};

const struct Tileset gTileset_GymGlaciaTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymGlaciaTwo,
    .palettes = gTilesetPalettes_GymGlaciaTwo,
    .metatiles = gMetatiles_GymGlaciaTwo,
    .metatileAttributes = gMetatileAttributes_GymGlaciaTwo,
    .callback = NULL,
};

const struct Tileset gTileset_GymDuneScar =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymDuneScar,
    .palettes = gTilesetPalettes_GymDuneScar,
    .metatiles = gMetatiles_GymDuneScar,
    .metatileAttributes = gMetatileAttributes_GymDuneScar,
    .callback = NULL,
};

const struct Tileset gTileset_GymDuneScarTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymDuneScarTwo,
    .palettes = gTilesetPalettes_GymDuneScarTwo,
    .metatiles = gMetatiles_GymDuneScarTwo,
    .metatileAttributes = gMetatileAttributes_GymDuneScarTwo,
    .callback = NULL,
};

const struct Tileset gTileset_GymLumara =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymLumara,
    .palettes = gTilesetPalettes_GymLumara,
    .metatiles = gMetatiles_GymLumara,
    .metatileAttributes = gMetatileAttributes_GymLumara,
    .callback = NULL,
};

const struct Tileset gTileset_GymLumaraTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymLumaraTwo,
    .palettes = gTilesetPalettes_GymLumaraTwo,
    .metatiles = gMetatiles_GymLumaraTwo,
    .metatileAttributes = gMetatileAttributes_GymLumaraTwo,
    .callback = NULL,
};

const struct Tileset gTileset_GymCloudRidge =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymCloudRidge,
    .palettes = gTilesetPalettes_GymCloudRidge,
    .metatiles = gMetatiles_GymCloudRidge,
    .metatileAttributes = gMetatileAttributes_GymCloudRidge,
    .callback = NULL,
};

const struct Tileset gTileset_GymCloudRidgeTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymCloudRidgeTwo,
    .palettes = gTilesetPalettes_GymCloudRidgeTwo,
    .metatiles = gMetatiles_GymCloudRidgeTwo,
    .metatileAttributes = gMetatileAttributes_GymCloudRidgeTwo,
    .callback = NULL,
};

const struct Tileset gTileset_GymDrakeshire =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_GymDrakeshire,
    .palettes = gTilesetPalettes_GymDrakeshire,
    .metatiles = gMetatiles_GymDrakeshire,
    .metatileAttributes = gMetatileAttributes_GymDrakeshire,
    .callback = NULL,
};

const struct Tileset gTileset_GymDrakeshireTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_GymDrakeshireTwo,
    .palettes = gTilesetPalettes_GymDrakeshireTwo,
    .metatiles = gMetatiles_GymDrakeshireTwo,
    .metatileAttributes = gMetatileAttributes_GymDrakeshireTwo,
    .callback = NULL,
};

const struct Tileset gTileset_CaveBIce =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveBIce,
    .palettes = gTilesetPalettes_CaveBIce,
    .metatiles = gMetatiles_CaveBIce,
    .metatileAttributes = gMetatileAttributes_CaveBIce,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveBIceRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveBIceRock,
    .palettes = gTilesetPalettes_CaveBIceRock,
    .metatiles = gMetatiles_SeafoamIslands,
    .metatileAttributes = gMetatileAttributes_SeafoamIslands,
    .callback = NULL,
};

const struct Tileset gTileset_CaveBDrake =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveBDrake,
    .palettes = gTilesetPalettes_CaveBDrake,
    .metatiles = gMetatiles_CaveBDrake,
    .metatileAttributes = gMetatileAttributes_CaveBDrake,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveBDrakeRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveBDrakeRock,
    .palettes = gTilesetPalettes_CaveBDrakeRock,
    .metatiles = gMetatiles_NavelRock_Frlg,
    .metatileAttributes = gMetatileAttributes_NavelRock_Frlg,
    .callback = NULL,
};

const struct Tileset gTileset_CaveBPyro =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveBPyro,
    .palettes = gTilesetPalettes_CaveBPyro,
    .metatiles = gMetatiles_CaveBPyro,
    .metatileAttributes = gMetatileAttributes_CaveBPyro,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveBPyroRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveBPyroRock,
    .palettes = gTilesetPalettes_CaveBPyroRock,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_CaveBMagmaw =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveBMagmaw,
    .palettes = gTilesetPalettes_CaveBMagmaw,
    .metatiles = gMetatiles_CaveBMagmaw,
    .metatileAttributes = gMetatileAttributes_CaveBMagmaw,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveBMagmawRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveBMagmawRock,
    .palettes = gTilesetPalettes_CaveBMagmawRock,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_VOldChampion =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VOldChampion,
    .palettes = gTilesetPalettes_VOldChampion,
    .metatiles = gMetatiles_VOldChampion,
    .metatileAttributes = gMetatileAttributes_VOldChampion,
    .callback = NULL,
};

const struct Tileset gTileset_VOldChampionTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VOldChampionTwo,
    .palettes = gTilesetPalettes_VOldChampionTwo,
    .metatiles = gMetatiles_VOldChampionTwo,
    .metatileAttributes = gMetatileAttributes_VOldChampionTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeaguePlaza =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeaguePlaza,
    .palettes = gTilesetPalettes_VLeaguePlaza,
    .metatiles = gMetatiles_VLeaguePlaza,
    .metatileAttributes = gMetatileAttributes_VLeaguePlaza,
    .callback = NULL,
};

const struct Tileset gTileset_VLeaguePlazaTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeaguePlazaTwo,
    .palettes = gTilesetPalettes_VLeaguePlazaTwo,
    .metatiles = gMetatiles_VLeaguePlazaTwo,
    .metatileAttributes = gMetatileAttributes_VLeaguePlazaTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueLobby =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueLobby,
    .palettes = gTilesetPalettes_VLeagueLobby,
    .metatiles = gMetatiles_VLeagueLobby,
    .metatileAttributes = gMetatileAttributes_VLeagueLobby,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueLobbyTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueLobbyTwo,
    .palettes = gTilesetPalettes_VLeagueLobbyTwo,
    .metatiles = gMetatiles_VLeagueLobbyTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueLobbyTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueForge =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueForge,
    .palettes = gTilesetPalettes_VLeagueForge,
    .metatiles = gMetatiles_VLeagueForge,
    .metatileAttributes = gMetatileAttributes_VLeagueForge,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueForgeTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueForgeTwo,
    .palettes = gTilesetPalettes_VLeagueForgeTwo,
    .metatiles = gMetatiles_VLeagueForgeTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueForgeTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueSky =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueSky,
    .palettes = gTilesetPalettes_VLeagueSky,
    .metatiles = gMetatiles_VLeagueSky,
    .metatileAttributes = gMetatileAttributes_VLeagueSky,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueSkyTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueSkyTwo,
    .palettes = gTilesetPalettes_VLeagueSkyTwo,
    .metatiles = gMetatiles_VLeagueSkyTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueSkyTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueGarden =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueGarden,
    .palettes = gTilesetPalettes_VLeagueGarden,
    .metatiles = gMetatiles_VLeagueGarden,
    .metatileAttributes = gMetatileAttributes_VLeagueGarden,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueGardenTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueGardenTwo,
    .palettes = gTilesetPalettes_VLeagueGardenTwo,
    .metatiles = gMetatiles_VLeagueGardenTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueGardenTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueLibrary =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueLibrary,
    .palettes = gTilesetPalettes_VLeagueLibrary,
    .metatiles = gMetatiles_VLeagueLibrary,
    .metatileAttributes = gMetatileAttributes_VLeagueLibrary,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueLibraryTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueLibraryTwo,
    .palettes = gTilesetPalettes_VLeagueLibraryTwo,
    .metatiles = gMetatiles_VLeagueLibraryTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueLibraryTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueChampion =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueChampion,
    .palettes = gTilesetPalettes_VLeagueChampion,
    .metatiles = gMetatiles_VLeagueChampion,
    .metatileAttributes = gMetatileAttributes_VLeagueChampion,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueChampionTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueChampionTwo,
    .palettes = gTilesetPalettes_VLeagueChampionTwo,
    .metatiles = gMetatiles_VLeagueChampionTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueChampionTwo,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueFame =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_VLeagueFame,
    .palettes = gTilesetPalettes_VLeagueFame,
    .metatiles = gMetatiles_VLeagueFame,
    .metatileAttributes = gMetatileAttributes_VLeagueFame,
    .callback = NULL,
};

const struct Tileset gTileset_VLeagueFameTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_VLeagueFameTwo,
    .palettes = gTilesetPalettes_VLeagueFameTwo,
    .metatiles = gMetatiles_VLeagueFameTwo,
    .metatileAttributes = gMetatileAttributes_VLeagueFameTwo,
    .callback = NULL,
};

const struct Tileset gTileset_CaveVNew =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveVNew,
    .palettes = gTilesetPalettes_CaveVNew,
    .metatiles = gMetatiles_CaveVNew,
    .metatileAttributes = gMetatileAttributes_CaveVNew,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveVNewRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveVNewRock,
    .palettes = gTilesetPalettes_CaveVNewRock,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_CaveVOld =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveVOld,
    .palettes = gTilesetPalettes_CaveVOld,
    .metatiles = gMetatiles_CaveVOld,
    .metatileAttributes = gMetatileAttributes_CaveVOld,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveVOldRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveVOldRock,
    .palettes = gTilesetPalettes_CaveVOldRock,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_CaveVOldB =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveVOldB,
    .palettes = gTilesetPalettes_CaveVOldB,
    .metatiles = gMetatiles_CaveVOldB,
    .metatileAttributes = gMetatileAttributes_CaveVOldB,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveVOldBRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveVOldBRock,
    .palettes = gTilesetPalettes_CaveVOldBRock,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_CaveVOldC =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveVOldC,
    .palettes = gTilesetPalettes_CaveVOldC,
    .metatiles = gMetatiles_CaveVOldC,
    .metatileAttributes = gMetatileAttributes_CaveVOldC,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveVOldCRock =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveVOldCRock,
    .palettes = gTilesetPalettes_CaveVOldCRock,
    .metatiles = gMetatiles_MtEmber,
    .metatileAttributes = gMetatileAttributes_MtEmber,
    .callback = InitTilesetAnim_MtEmber,
};

const struct Tileset gTileset_G4SeviiIslands123Autumn =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4SeviiIslands123,
    .palettes = gTilesetPalettes_G4SeviiIslands123Autumn,
    .metatiles = gMetatiles_G4SeviiIslands123,
    .metatileAttributes = gMetatileAttributes_G4SeviiIslands123,
    .callback = NULL,
};

const struct Tileset gTileset_OpeningSea =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_OpeningSea,
    .palettes = gTilesetPalettes_OpeningSea,
    .metatiles = gMetatiles_OpeningSea,
    .metatileAttributes = gMetatileAttributes_OpeningSea,
    .callback = InitTilesetAnim_OpeningSea,
};

const struct Tileset gTileset_OpeningSeaTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_OpeningSeaTwo,
    .palettes = gTilesetPalettes_OpeningSeaTwo,
    .metatiles = gMetatiles_OpeningSeaTwo,
    .metatileAttributes = gMetatileAttributes_OpeningSeaTwo,
    .callback = NULL,
};

const struct Tileset gTileset_OpeningCrater =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_OpeningCrater,
    .palettes = gTilesetPalettes_OpeningCrater,
    .metatiles = gMetatiles_OpeningCrater,
    .metatileAttributes = gMetatileAttributes_OpeningCrater,
    .callback = InitTilesetAnim_OpeningCrater,
};

const struct Tileset gTileset_OpeningCraterTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_OpeningCraterTwo,
    .palettes = gTilesetPalettes_OpeningCraterTwo,
    .metatiles = gMetatiles_OpeningCraterTwo,
    .metatileAttributes = gMetatileAttributes_OpeningCraterTwo,
    .callback = NULL,
};

const struct Tileset gTileset_OpeningLab =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_OpeningLab,
    .palettes = gTilesetPalettes_OpeningLab,
    .metatiles = gMetatiles_OpeningLab,
    .metatileAttributes = gMetatileAttributes_OpeningLab,
    .callback = InitTilesetAnim_OpeningLab,
};

const struct Tileset gTileset_OpeningLabTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_OpeningLabTwo,
    .palettes = gTilesetPalettes_OpeningLabTwo,
    .metatiles = gMetatiles_OpeningLabTwo,
    .metatileAttributes = gMetatileAttributes_OpeningLabTwo,
    .callback = NULL,
};

const struct Tileset gTileset_RoomNightfallCityHouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomNightfallCityHouse1,
    .palettes = gTilesetPalettes_RoomNightfallCityHouse1,
    .metatiles = gMetatiles_RoomNightfallCityHouse1,
    .metatileAttributes = gMetatileAttributes_RoomNightfallCityHouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomNightfallCityHouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomNightfallCityHouse2,
    .palettes = gTilesetPalettes_RoomNightfallCityHouse2,
    .metatiles = gMetatiles_RoomNightfallCityHouse2,
    .metatileAttributes = gMetatileAttributes_RoomNightfallCityHouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomNightfallCityHouse3 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomNightfallCityHouse3,
    .palettes = gTilesetPalettes_RoomNightfallCityHouse3,
    .metatiles = gMetatiles_RoomNightfallCityHouse3,
    .metatileAttributes = gMetatileAttributes_RoomNightfallCityHouse3,
    .callback = NULL,
};

const struct Tileset gTileset_RoomCenterNightfall =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomCenterNightfall,
    .palettes = gTilesetPalettes_RoomCenterNightfall,
    .metatiles = gMetatiles_RoomCenterNightfall,
    .metatileAttributes = gMetatileAttributes_RoomCenterNightfall,
    .callback = NULL,
};

const struct Tileset gTileset_RoomMartNightfall =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomMartNightfall,
    .palettes = gTilesetPalettes_RoomMartNightfall,
    .metatiles = gMetatiles_RoomMartNightfall,
    .metatileAttributes = gMetatileAttributes_RoomMartNightfall,
    .callback = NULL,
};

const struct Tileset gTileset_G4TidemarkPoint =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_G4TidemarkPoint,
    .palettes = gTilesetPalettes_G4TidemarkPoint,
    .metatiles = gMetatiles_G4TidemarkPoint,
    .metatileAttributes = gMetatileAttributes_G4TidemarkPoint,
    .callback = NULL,
};

const struct Tileset gTileset_RoomLighthouse1 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomLighthouse1,
    .palettes = gTilesetPalettes_RoomLighthouse1,
    .metatiles = gMetatiles_RoomLighthouse1,
    .metatileAttributes = gMetatileAttributes_RoomLighthouse1,
    .callback = NULL,
};

const struct Tileset gTileset_RoomLighthouse2 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomLighthouse2,
    .palettes = gTilesetPalettes_RoomLighthouse2,
    .metatiles = gMetatiles_RoomLighthouse2,
    .metatileAttributes = gMetatileAttributes_RoomLighthouse2,
    .callback = NULL,
};

const struct Tileset gTileset_RoomLighthouse3 =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_RoomLighthouse3,
    .palettes = gTilesetPalettes_RoomLighthouse3,
    .metatiles = gMetatiles_RoomLighthouse3,
    .metatileAttributes = gMetatileAttributes_RoomLighthouse3,
    .callback = NULL,
};

const struct Tileset gTileset_CaveRidgeMain =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_CaveRidgeMain,
    .palettes = gTilesetPalettes_General_Frlg,
    .metatiles = gMetatiles_General_Frlg,
    .metatileAttributes = gMetatileAttributes_General_Frlg,
    .callback = InitTilesetAnim_General_Frlg,
};

const struct Tileset gTileset_CaveRidge =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveRidge,
    .palettes = gTilesetPalettes_CaveRidge,
    .metatiles = gMetatiles_CaveRidge,
    .metatileAttributes = gMetatileAttributes_CaveRidge,
    .callback = NULL,
};

const struct Tileset gTileset_CaveRidgeLow =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_CaveRidgeLow,
    .palettes = gTilesetPalettes_CaveRidgeLow,
    .metatiles = gMetatiles_CaveRidgeLow,
    .metatileAttributes = gMetatileAttributes_CaveRidgeLow,
    .callback = NULL,
};

const struct Tileset gTileset_HelixCore =
{
    .isCompressed = TRUE,
    .isSecondary = FALSE,
    .tiles = gTilesetTiles_HelixCore,
    .palettes = gTilesetPalettes_HelixCore,
    .metatiles = gMetatiles_HelixCore,
    .metatileAttributes = gMetatileAttributes_HelixCore,
    .callback = InitTilesetAnim_HelixCore,
};

const struct Tileset gTileset_HelixCoreTwo =
{
    .isCompressed = TRUE,
    .isSecondary = TRUE,
    .tiles = gTilesetTiles_HelixCoreTwo,
    .palettes = gTilesetPalettes_HelixCoreTwo,
    .metatiles = gMetatiles_HelixCoreTwo,
    .metatileAttributes = gMetatileAttributes_HelixCoreTwo,
    .callback = NULL,
};
