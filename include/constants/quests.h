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
#define QUEST_COUNT              8
#define QUEST_MAX                64

// Side quest states
#define QUEST_STATE_HIDDEN  0 // not started (not shown in the book)
#define QUEST_STATE_ACTIVE  1 // in progress
#define QUEST_STATE_READY   2 // objective done, go back for the reward
#define QUEST_STATE_DONE    3 // finished

// Main quest steps (VAR_MAIN_QUEST). The book shows the current step.
#define MAIN_QUEST_GET_STARTER      0
#define MAIN_QUEST_GYM_1            1
#define MAIN_QUEST_GLOAMREACH       2
#define MAIN_QUEST_HOLLOWED_CANYON  3
#define MAIN_QUEST_FRISKHOLD        4
#define MAIN_QUEST_FRISKHOLD_BASE   5
#define MAIN_QUEST_DUNE_SCAR        6
#define MAIN_QUEST_DUNE_SCAR_BASE   7
#define MAIN_QUEST_LUMARA           8
#define MAIN_QUEST_HELIX_TOWER      9
#define MAIN_QUEST_ESCAPE           10
#define MAIN_QUEST_GYM_6            11
#define MAIN_QUEST_GYM_7            12
#define MAIN_QUEST_GYM_8            13
#define MAIN_QUEST_RAID             14
#define MAIN_QUEST_LEAGUE           15
#define MAIN_QUEST_DONE             16
#define MAIN_QUEST_COUNT            17

// Lore entries (bits of VAR_QUEST_LORE, up to 16)
#define LORE_SEA_GUARDIAN  0
#define LORE_COUNT         1

#endif // GUARD_CONSTANTS_QUESTS_H
