/* Shining Helix, the ending (gym 8 to post-game): every made-up name used by data/scripts/helix_finale.inc, in one place.
   DRAFT VALUES, only there so the script can be test-assembled. "(new)" = does not exist yet.
   Going in for real: flags -> add_flag() (flags_helix.h), vars -> vars_frlg.h, local ids -> "local_id" in map.json.
   VAR_SH_LOST_SPECIES, FLAG_SH_ETERNAL_RAIN and FLAG_SH_HELIX_RULE belong to the capture/prison part (/tmp/story/placeholders.h):
   same names and same values here. */

/* ---- maps ---- */
#define PH_MAP_CORE              MAP_HELIX_OPENING_LAB            /* (new) round hall behind the red door, Deoxys chamber in the middle */
#define PH_MAP_CHAMPION_HALL     MAP_POKEMON_LEAGUE_CHAMPIONS_ROOM /* (new) hall of the new MAREA League (oldvr worker builds it) */
#define PH_MAP_HALL_OF_FAME      MAP_POKEMON_LEAGUE_HALL_OF_FAME  /* (new) */
#define PH_MAP_OLD_2F            MAP_VICTORY_ROAD_2F              /* (new) MAP_OLD_VICTORY_ROAD_2F: has the four old Elite Four rooms */
#define PH_MAP_OLD_CHAMPION      MAP_POKEMON_LEAGUE_LANCES_ROOM   /* (new) MAP_OLD_VICTORY_ROAD_CHAMPION */
#define PH_HEAL_MAGMAW           HEAL_LOCATION_CINNABAR_ISLAND    /* (new) healing place at the Magmaw pier; the prison part needs it, too */
/* existing maps used as they are: MAP_LUMARA_CITY, MAP_MAGMAW, MAP_PYRO_CAVE_B1F, MAP_MAGMAW_HIDEOUT, _B1F, _B2F, MAP_PALLET_TOWN_PLAYERS_HOUSE_1F */

/* ---- save data ---- */
#ifndef VAR_SH_LOST_SPECIES
#define VAR_SH_LOST_SPECIES      VAR_0x409F   /* from the prison part */
#endif
#ifndef FLAG_SH_ETERNAL_RAIN
#define FLAG_SH_ETERNAL_RAIN     FLAG_0x391   /* from the prison part */
#define FLAG_SH_HELIX_RULE       FLAG_0x394   /* from the prison part: Helix owns the towns */
#endif
#define VAR_SH_FINALE            VAR_0x40A1   /* stage of the ending, see SHF_ST_* */
#define FLAG_SHF_MET             FLAG_0x395   /* you already heard this enemy's speech (short version after a loss) */
#define FLAG_SHF_KNOWS_GRAVE     FLAG_0x396   /* Locus told you where the white stone is */
#define FLAG_SHF_VISITED_GRAVE   FLAG_0x397
#define FLAG_SH_RAID_DONE        FLAG_0x398   /* also the new step in the level cap list (caps.c) */
#define FLAG_SHF_OLD_GENE        FLAG_0x399   /* post-game rematches won */
#define FLAG_SHF_OLD_LOCUS       FLAG_0x39A
#define FLAG_SHF_OLD_VECTOR      FLAG_0x39B
#define FLAG_SHF_OLD_CODON       FLAG_0x39C
#define FLAG_SHF_DEOXYS_WAITS    FLAG_0x39D   /* party and PC were full: Almond keeps it for you */
#define FLAG_SHF_GENESECT_WAITS  FLAG_0x39E

/* ---- battle partners (new entries in include/constants/battle_partner.h, teams in trainers_draft.party) ---- */
#define PARTNER_MARLEY           2
#define PARTNER_GIDEON           3
#define PARTNER_APOLLO           4
#define PARTNER_TYLER            5            /* PARTNER_COUNT becomes 6 */

/* ---- quest book: new main steps (they need an entry in quests.h) ---- */
#define PH_QUEST_TELL_PIKE       MAIN_QUEST_GYM_8   /* (new) "Find Chief Pike in Lumara City." between gym 7 and gym 8 */
#define PH_QUEST_OLD_ROAD        MAIN_QUEST_DONE    /* (new) "Old Victory Road" after the champion */

/* ---- people: local ids (put new objects at the END of each map's list) ---- */
/* Lumara City */
#define PH_LID_LUM_PIKE          41   /* (18,40), between Center and Mart, facing down. FLAG_TEMP_3 */
#define PH_LID_LUM_ROOKIE        42   /* (19,40) facing down.   FLAG_TEMP_3 */
#define PH_LID_LUM_EEVEE         43   /* (20,40) facing down.   FLAG_TEMP_3 */
#define PH_LID_LUM_KAIRI         44   /* (23,41) facing left.   FLAG_TEMP_4 */
#define PH_LID_PIER_KAIRI        45   /* (48,59) facing up.     FLAG_TEMP_5 */
#define PH_LID_PIER_PIKE         46   /* (47,59) facing up.     FLAG_TEMP_5 */
#define PH_LID_PIER_TYLER        47   /* (50,59) facing left.   FLAG_TEMP_5 */
#define PH_LID_ROAD_WORKER       2    /* existing: (12,12), the Victory Road guard */
#define PH_LID_ROAD_PIKE         48   /* (13,16) facing up.     FLAG_TEMP_6 */
/* Magmaw */
#define PH_LID_CAMP_KAIRI        19   /* (32,51) facing down.   FLAG_TEMP_5 */
#define PH_LID_CAMP_VENESSA      20   /* (33,51) facing down.   FLAG_TEMP_5 */
#define PH_LID_CAMP_APOLLO       21   /* (31,52) facing right.  FLAG_TEMP_5 */
#define PH_LID_CAMP_GIDEON       22   /* (30,53) facing right.  FLAG_TEMP_5 */
#define PH_LID_CAMP_TYLER        23   /* (33,53) facing down.   FLAG_TEMP_5 */
#define PH_LID_CAMP_ALMOND       24   /* (35,54) facing down.   FLAG_TEMP_6: healer during the raid */
#define PH_LID_CAMP_LAPTOP       25   /* (36,54), script EventScript_PC. FLAG_TEMP_6 */
#define PH_LID_GATE_GUARD        1    /* existing: (43,21) in front of the gate; its flag becomes FLAG_TEMP_7 */
#define PH_LID_GATE_TOBIAS       26   /* (44,22) facing left.   FLAG_TEMP_8 */
#define PH_LID_DAWN_PIKE         27   /* (31,54) facing right.  FLAG_TEMP_9 */
#define PH_LID_DAWN_ROOKIE       28   /* (30,54) facing right.  FLAG_TEMP_9 */
#define PH_LID_DAWN_KAIRI        29   /* (33,54) facing left.   FLAG_TEMP_9 */
#define PH_LID_DAWN_TYLER        30   /* (32,56) facing up.     FLAG_TEMP_9 */
/* Pyro Cave B1F, Hideout 1F, B1F, B2F: the admin and the leader who joins you */
#define PH_LID_GENE              9    /* (27,20) facing up, under the Heart statue. FLAG_TEMP_2 */
#define PH_LID_MARLEY            10   /* (28,25). FLAG_TEMP_3 */
#define PH_LID_LOCUS             7    /* (30,11) facing up, in front of the ladder. FLAG_TEMP_2 */
#define PH_LID_GIDEON            8    /* (31,16). FLAG_TEMP_3 */
#define PH_LID_VECTOR            11   /* (53,38) facing down, in front of the ladder. FLAG_TEMP_2 */
#define PH_LID_APOLLO            12   /* (54,43). FLAG_TEMP_3 */
#define PH_LID_ROYCE             13   /* (36,25) facing up. FLAG_TEMP_4 */
#define PH_LID_DOOR_GUARD        9    /* existing: (51,34); its flag becomes FLAG_TEMP_5 */
#define PH_LID_CODON             15   /* (51,34) facing down, in front of the red door. FLAG_TEMP_2 */
#define PH_LID_TYLER             16   /* (52,39). FLAG_TEMP_3 */
#define PH_LID_BROOKS            17   /* (18,20) facing down, first cell. FLAG_TEMP_4 */
/* the core (new map) */
#define PH_LID_CORE_OCTAVIAN     1    /* (X,  Y-7) facing up */
#define PH_LID_CORE_CHAMBER      2    /* (X,  Y-9) OBJ_EVENT_GFX_DEOXYS_CHAMBER */
#define PH_LID_CORE_SHAPE        3    /* (X+1,Y-6) OBJ_EVENT_GFX_VAR_0, FLAG_TEMP_2 */
#define PH_LID_CORE_DEOXYS       4    /* (X,  Y-8) Deoxys, FLAG_TEMP_3 */
#define PH_LID_CORE_KAIRI        5    /* (X+1,Y)   FLAG_TEMP_4 */
/* home, league, old road */
#define PH_LID_HOME_MOM          1    /* existing (8,4) */
#define PH_LID_HOME_TYLER        2    /* (5,7) facing right. FLAG_TEMP_2 */
#define PH_LID_CHAMP_KAIRI       1    /* (X, Y-6) facing down */
#define PH_LID_OLD_GENE          1    /* room 1 (13,28) */
#define PH_LID_OLD_LOCUS         2    /* room 2 (17,10) */
#define PH_LID_OLD_VECTOR        3    /* room 3 (46,10) */
#define PH_LID_OLD_CODON         4    /* room 4 (50,28) */
#define PH_LID_OLDC_OCTAVIAN     1    /* (X,  Y-6) facing up */
#define PH_LID_OLDC_CAPSULE      2    /* (X,  Y-8) glass capsule */
#define PH_LID_OLDC_GENESECT     3    /* (X,  Y-7) FLAG_TEMP_2 */
#define PH_LID_OLDC_PIKE         4    /* (X+1,Y)   FLAG_TEMP_3 */

/* ---- coordinates ---- */
#define PH_CAMP_X                32   /* Magmaw pier */
#define PH_CAMP_Y                58
#define PH_CORE_X                7    /* entrance tile of the core; everything is laid out from here, going up */
#define PH_CORE_Y                12
#define PH_CONSOLE_X             10   /* (X+3,Y-6), below the console */
#define PH_CONSOLE_Y             6
#define PH_DAWN_Y                54
#define PH_LUM_PIER_X            48
#define PH_LUM_PIER_Y            57
#define PH_HOME_X                8
#define PH_HOME_Y                5
#define PH_HALL_X                5    /* hall of fame entrance */
#define PH_HALL_Y                12

/* ---- stages of VAR_SH_FINALE ---- */
#define SHF_ST_BEFORE     0
#define SHF_ST_PIKE       1    /* badge 7: Pike waits in Lumara */
#define SHF_ST_GYM8       2    /* everybody knows; the eighth leader is missing */
#define SHF_ST_PIER       3    /* badge 8: meet at the pier */
#define SHF_ST_CAMP       4    /* landing on Magmaw */
#define SHF_ST_GENE       5
#define SHF_ST_LOCUS      6
#define SHF_ST_VECTOR     7
#define SHF_ST_CODON      8
#define SHF_ST_BOSS       9
#define SHF_ST_SHUTDOWN   10
#define SHF_ST_APEX       11   /* also after losing to Apex Deoxys */
#define SHF_ST_DAWN       12
#define SHF_ST_HOME       13   /* one year later */
#define SHF_ST_LEAGUE     14   /* sail to the new Victory Road */
#define SHF_ST_ROAD       15   /* gate opened */
#define SHF_ST_CHAMPION   16   /* you won: Old Victory Road can start */
#define SHF_ST_OLD_ROAD   17
#define SHF_ST_GENESECT   18   /* Octavian beaten, Genesect is loose */
#define SHF_ST_END        19
