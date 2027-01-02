#ifndef GUARD_CONSTANTS_HELIX_STORY_H
#define GUARD_CONSTANTS_HELIX_STORY_H

// Shining Helix: save data of the main story after gym 5. Used by C and by scripts: only #defines here.
// Free for more story flags: FLAG_0x3A0-FLAG_0x3BF. Free vars: VAR_0x40A3-VAR_0x40A9.

// ---- the capture, the prison, Shadow Lugia ----
#define VAR_SH_STORY             VAR_0x4097   // stage of this whole part, see SH_ST_*
#define VAR_SH_TIME              VAR_0x4098   // visits left this evening
#define VAR_SH_BOND_1            VAR_0x4099   // Aron / Lairon
#define VAR_SH_BOND_2            VAR_0x409A   // Riolu / Lucario
#define VAR_SH_BOND_3            VAR_0x409B   // Larvitar / Pupitar
#define VAR_SH_BOND_4            VAR_0x409C   // Meditite / Medicham
#define VAR_SH_BOND_LAST         VAR_0x409D   // who you sat with last (breaks ties)
#define VAR_SH_PARTNER           VAR_0x409E   // 1-4: who comes with you
#define VAR_SH_LOST_SPECIES      VAR_0x409F   // species of the Pokemon you lost
#define VAR_SH_LOST_ITEM         VAR_0x40A0   // its held item, handed back in the guard room
#define VAR_SH_LOSSES            VAR_0x40A2   // losses in the breakout, then against Shadow Lugia (nobody can train or shop there)
#define FLAG_SH_PRISON           FLAG_0x390   // locked up: no BAG, no registered item, no eggs hatching
#define FLAG_SH_ETERNAL_RAIN     FLAG_0x391   // rain outdoors
#define FLAG_SH_CAUGHT_LUGIA     FLAG_0x392   // Shadow Lugia beaten and caught
#define FLAG_SH_LUGIA_WAITS      FLAG_0x393   // party and PC were both full: hand Lugia over at the shrine later
#define FLAG_SH_HELIX_RULE       FLAG_0x394   // two years later: Helix owns the towns
#define SH_ST_BEFORE       0
#define SH_ST_LAB          1     // went down the elevator: Codon is waiting (also after losing to Codon)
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
#define SH_ST_LUGIA_RETRY  15    // lost to Lugia once: short version
#define SH_ST_HOME         16
#define SH_ST_DONE         17
#define SH_EVENING_VISITS  3

// ---- the raid, the ending, after the ending ----
#define VAR_SH_FINALE            VAR_0x40A1   // stage of the ending, see SHF_ST_*
#define FLAG_SHF_MET             FLAG_0x395   // you already heard this enemy's speech (short version after a loss)
#define FLAG_SHF_KNOWS_GRAVE     FLAG_0x396   // Locus told you where the white stone is
#define FLAG_SHF_VISITED_GRAVE   FLAG_0x397
#define FLAG_SH_RAID_DONE        FLAG_0x398   // also the new step in the level cap list (caps.c)
#define FLAG_SHF_OLD_GENE        FLAG_0x399   // post-game rematches won
#define FLAG_SHF_OLD_LOCUS       FLAG_0x39A
#define FLAG_SHF_OLD_VECTOR      FLAG_0x39B
#define FLAG_SHF_OLD_CODON       FLAG_0x39C
#define FLAG_SHF_DEOXYS_WAITS    FLAG_0x39D   // party and PC were full: Almond keeps it for you
#define FLAG_SHF_GENESECT_WAITS  FLAG_0x39E
#define FLAG_SH_TOLD_PIKE        FLAG_0x3A8   // Chief Pike and Kairi know everything: gym 8 opens
// The camp at the Magmaw pier: where you wake up during the raid. The slot of the unused Cinnabar Island.
#define HEAL_LOCATION_MAGMAW_CAMP HEAL_LOCATION_CINNABAR_ISLAND
#define SHF_ST_BEFORE     0
#define SHF_ST_PIKE       1    // badge 7: Pike waits in Lumara
#define SHF_ST_GYM8       2    // everybody knows; the eighth leader is missing
#define SHF_ST_PIER       3    // badge 8: meet at the pier
#define SHF_ST_CAMP       4    // landing on Magmaw
#define SHF_ST_GENE       5
#define SHF_ST_LOCUS      6
#define SHF_ST_VECTOR     7
#define SHF_ST_CODON      8
#define SHF_ST_BOSS       9
#define SHF_ST_SHUTDOWN   10
#define SHF_ST_APEX       11   // also after losing to Apex Deoxys
#define SHF_ST_DAWN       12
#define SHF_ST_HOME       13   // one year later
#define SHF_ST_LEAGUE     14   // sail to the new Victory Road
#define SHF_ST_ROAD       15   // gate opened
#define SHF_ST_CHAMPION   16   // you won: Old Victory Road can start
#define SHF_ST_OLD_ROAD   17
#define SHF_ST_GENESECT   18   // Octavian beaten, Genesect is loose
#define SHF_ST_END        19

// ---- one year later and after (data/scripts/helix_after.inc)
#define FLAG_SHA_ARRESTED        FLAG_0x3B0   // Octavian and the four admins are in jail: hides them in the old Victory Road
#define FLAG_SHA_POD_OPEN        FLAG_0x3B1   // G-649 broke its pod
#define FLAG_SHA_YEAR_LATER      FLAG_0x3B2   // the year has passed: hides the HELIX people who have no flag of their own
#define VAR_SHA_CALL             VAR_0x40A6   // 1: Pike will call the new champion, 2: he did

#endif // GUARD_CONSTANTS_HELIX_STORY_H
