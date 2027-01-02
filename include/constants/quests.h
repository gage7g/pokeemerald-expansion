#ifndef GUARD_CONSTANTS_QUESTS_H
#define GUARD_CONSTANTS_QUESTS_H

// Shining Helix quest book. Side quest ids (up to 64; states live in VAR_QUEST_STATES_0..7, 2 bits each).
// Add new quests to the end and give them an entry in src/data/quests.h.
#define QUEST_PYUKUMUKU_RESCUE   0
#define QUEST_FIRST_ENTRIES      1
#define QUEST_SHELL_COLLECTOR    2
#define QUEST_TIDE_POOL_FISHING  3
#define QUEST_LOST_LETTER        4
#define QUEST_MOMS_PANTRY        5
#define QUEST_LIFEGUARD_DRILL    6
#define QUEST_LIGHTHOUSE_KEEPER  7
// Added with the Gen 4 style maps (scripts hooked by dev_scripts/gen4/quests.py)
#define QUEST_SHELL_HOUSE_PEARL  8
#define QUEST_WOODS_PAINTING     9
#define QUEST_FOG_TEA            10
#define QUEST_LUCKY_SHARD        11
#define QUEST_SILVER_BELL        12
#define QUEST_DIGGERS_LENS       13
#define QUEST_THIRSTY_TRAVELER   14
#define QUEST_LOST_LOCKET        15
#define QUEST_SHRINE_OFFERING    16
#define QUEST_ALTARIAS_BELL      17
#define QUEST_SCALE_CHARM        18
#define QUEST_DATA_LOG           19
#define QUEST_COUNT              20
#define QUEST_MAX                64

// Side quest states
#define QUEST_STATE_HIDDEN  0 // not started (not shown in the book)
#define QUEST_STATE_ACTIVE  1 // in progress
#define QUEST_STATE_READY   2 // objective done, go back for the reward
#define QUEST_STATE_DONE    3 // finished

// Main quest steps. The book works out the step from the story flags (the .done flags in src/data/quests.h),
// so nothing has to be set by hand up to gym 8. Later story scripts can push it on with setmainquest.
#define MAIN_QUEST_GET_STARTER      0
#define MAIN_QUEST_FIND_BROOKS      1
#define MAIN_QUEST_GYM_1            2
#define MAIN_QUEST_GLOAMREACH       3
#define MAIN_QUEST_HOLLOWED_CANYON  4
#define MAIN_QUEST_FRISKHOLD        5
#define MAIN_QUEST_FRISKHOLD_BASE   6
#define MAIN_QUEST_DUNE_SCAR        7
#define MAIN_QUEST_DUNE_SCAR_BASE   8
#define MAIN_QUEST_LUMARA           9
#define MAIN_QUEST_HELIX_TOWER      10
#define MAIN_QUEST_ESCAPE           11
#define MAIN_QUEST_GYM_6            12
#define MAIN_QUEST_GYM_7            13
#define MAIN_QUEST_TELL_PIKE        14
#define MAIN_QUEST_GYM_8            15
#define MAIN_QUEST_RAID             16
#define MAIN_QUEST_LEAGUE           17
#define MAIN_QUEST_DONE             18
#define MAIN_QUEST_OLD_ROAD         19 // after the League; when it is done the step goes back to MAIN_QUEST_DONE
#define MAIN_QUEST_COUNT            20

// Lore entries (bits of VAR_QUEST_LORE, up to 16)
#define LORE_SEA_GUARDIAN  0
#define LORE_COUNT         1

#endif // GUARD_CONSTANTS_QUESTS_H
