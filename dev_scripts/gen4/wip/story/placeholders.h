/* Shining Helix, central story part: every made-up name used by scenes.inc, in one place.
   DRAFT VALUES. Maps marked (new) do not exist yet: the values here only let the script be test-assembled.
   When it goes in for real: flags -> add_flag() (flags_helix.h), vars -> vars_frlg.h, local ids -> "local_id" in map.json,
   and only the "coordinates" and "stages" blocks need to stay. */

/* ---- maps ---- */
#define PH_MAP_TOWER_LAB         MAP_HELIX_OPENING_LAB   /* (new) hidden lab, floor -7 of the Lumara tower */
#define PH_MAP_CELLS             MAP_MAGMAW_HIDEOUT      /* (new) prison version of the drafted Magmaw_Hideout_B2F: same layout, own objects, NO wild encounters */
#define PH_MAP_LUGIA_FLASHBACK   MAP_HELIX_OPENING_LAB   /* (new) small Helix lab with the Deoxys chamber, player hidden */
/* existing maps used as they are: MAP_MAGMAW, MAP_CLOUD_RIDGE, MAP_LUMARA_CITY */

/* ---- save data: suggested names, numbers are for the owner of the ranges to give out ---- */
#define VAR_SH_STORY             VAR_0x4097   /* stage of this whole part, see SH_ST_* */
#define VAR_SH_TIME              VAR_0x4098   /* visits left this evening */
#define VAR_SH_BOND_1            VAR_0x4099   /* Aron / Lairon */
#define VAR_SH_BOND_2            VAR_0x409A   /* Riolu / Lucario */
#define VAR_SH_BOND_3            VAR_0x409B   /* Larvitar / Pupitar */
#define VAR_SH_BOND_4            VAR_0x409C   /* Meditite / Medicham */
#define VAR_SH_BOND_LAST         VAR_0x409D   /* who you sat with last (breaks ties) */
#define VAR_SH_PARTNER           VAR_0x409E   /* 1-4: who comes with you */
#define VAR_SH_LOST_SPECIES      VAR_0x409F   /* species of the Pokemon you lost */
#define VAR_SH_LOST_ITEM         VAR_0x40A0   /* its held item, handed back in the guard room */

#define FLAG_SH_PRISON           FLAG_0x390   /* locked up: no BAG, no registered item, no eggs hatching */
#define FLAG_SH_ETERNAL_RAIN     FLAG_0x391   /* rain outdoors */
#define FLAG_SH_CAUGHT_LUGIA     FLAG_0x392   /* Shadow Lugia beaten and caught */
#define FLAG_SH_LUGIA_WAITS      FLAG_0x393   /* party and PC were both full: hand Lugia over at the shrine later */
#define FLAG_SH_HELIX_RULE       FLAG_0x394   /* two years later: Helix owns the towns */

/* ---- items / trainers ---- */
#define PH_ITEM_KEYCARD          ITEM_CARD_KEY
#define PH_TRAINER_CELL_GUARD_1  TRAINER_TEAM_ROCKET_GRUNT_34   /* unused id; its team still has to be written */
#define PH_TRAINER_CELL_GUARD_2  TRAINER_TEAM_ROCKET_GRUNT_35   /* unused id; its team still has to be written */

/* ---- local ids (order in map.json) ---- */
#define PH_LOCALID_LAB_CODON     1
#define PH_LOCALID_LAB_LOCUS     2
#define PH_LOCALID_LAB_GENE      3
#define PH_LOCALID_LAB_VECTOR    4
#define PH_LOCALID_LAB_CHOSEN    5

#define PH_LOCALID_WORKER_1      1
#define PH_LOCALID_WORKER_2      2
#define PH_LOCALID_WORKER_3      3
#define PH_LOCALID_WORKER_4      4
#define PH_LOCALID_CELL_OLD_MAN  5
#define PH_LOCALID_CELL_GUARD    6
#define PH_LOCALID_CELL_LOCUS    7
#define PH_LOCALID_CELL_TYLER    8
#define PH_LOCALID_CELL_OCTAVIAN 9
#define PH_LOCALID_CELL_VECTOR   10
#define PH_LOCALID_CELL_ROCK     11
#define PH_LOCALID_CELL_GRUNT_1  12
#define PH_LOCALID_CELL_GRUNT_2  13

#define PH_LOCALID_RIDGE_KEEPER  6    /* existing shrine keeper, 6th in CloudRidge/map.json */

#define PH_LOCALID_FLASH_OCTAVIAN 1
#define PH_LOCALID_FLASH_CODON    2
#define PH_LOCALID_FLASH_VECTOR   3
#define PH_LOCALID_FLASH_LUGIA    4
#define PH_LOCALID_FLASH_SHADOW   5

#define PH_LOCALID_MAGMAW_DESERTER 3  /* existing */
#define PH_LOCALID_MAGMAW_BOATMAN  4  /* existing */
#define PH_LOCALID_MAGMAW_TYLER    16 /* new, add at the end */
#define PH_LOCALID_MAGMAW_CODON    17
#define PH_LOCALID_MAGMAW_LUGIA    18

#define PH_LOCALID_LUMARA_TYLER    40 /* new, add at the end */

/* ---- coordinates (cells: read from the drafted Magmaw_Hideout_B2F, 62 x 48) ---- */
#define PH_LAB_IN_X        7     /* elevator tile; the lab scene is laid out from here, going up */
#define PH_LAB_IN_Y        12
#define PH_CELL_X          52    /* your place in cell six */
#define PH_CELL_Y          16
#define PH_DOOR_X          46    /* behind the drums by the red door */
#define PH_DOOR_Y          35
#define PH_BELT_MON_X      15    /* where your partner stands in the guard room */
#define PH_BELT_MON_Y      30
#define PH_FLASH_X         7     /* hidden player = the camera */
#define PH_FLASH_Y         7
#define PH_RIDGE_X         45    /* hidden player = the camera, in front of the shrine */
#define PH_RIDGE_Y         5
#define PH_MAGMAW_IN_X     32    /* on the path to the pier */
#define PH_MAGMAW_IN_Y     50
#define PH_MAGMAW_PIER_Y   54    /* where you stand when Lugia lands */
#define PH_LUMARA_X        49    /* on the ferry pier */
#define PH_LUMARA_Y        59

/* ---- stages of VAR_SH_STORY ---- */
#define SH_ST_BEFORE       0
#define SH_ST_LAB          1     /* went down the elevator: Codon is waiting (also after losing to Codon) */
#define SH_ST_CODON_BEATEN 2
#define SH_ST_FIRST_DAY    3
#define SH_ST_EVENING_1    4
#define SH_ST_EVENING_2    5
#define SH_ST_RED_DOOR     6
#define SH_ST_RAIN_SHOT    7
#define SH_ST_EVENING_3    8
#define SH_ST_ALARM        9
#define SH_ST_GET_BELT     10
#define SH_ST_RUN          11
#define SH_ST_PIER         12
#define SH_ST_FLASHBACK    13
#define SH_ST_LUGIA        14
#define SH_ST_LUGIA_RETRY  15    /* lost to Lugia once: short version */
#define SH_ST_HOME         16
#define SH_ST_DONE         17

#define SH_EVENING_VISITS  3
