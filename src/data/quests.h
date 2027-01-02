// Shining Helix quest book data. Text lines are kept short to fit the message box.

struct QuestInfo
{
    const u8 *name;      // shown in the quest list (keep it under 18 letters)
    const u8 *where;     // who gives it / where to go
    const u8 *objective;
    const u8 *reward;
};

static const struct QuestInfo sQuests[QUEST_COUNT] =
{
    [QUEST_PYUKUMUKU_RESCUE] =
    {
        .name = COMPOUND_STRING("Pyukumuku Rescue"),
        .where = COMPOUND_STRING("The fisherman on the beach\nin Tidemark."),
        .objective = COMPOUND_STRING("Stranded Pyukumuku want to\ngo back to the sea.\pToss back 3 on the town\nbeach and 3 in the cove on\pRoute 1. Then tell the\nfisherman."),
        .reward = COMPOUND_STRING("5 Super Potions"),
    },
    [QUEST_FIRST_ENTRIES] =
    {
        .name = COMPOUND_STRING("First Entries"),
        .where = COMPOUND_STRING("Professor Almond's lab,\nTidemark."),
        .objective = COMPOUND_STRING("Register 5 different kinds\nof Pokémon in your Pokédex."),
        .reward = COMPOUND_STRING("5 Poké Balls"),
    },
    [QUEST_SHELL_COLLECTOR] =
    {
        .name = COMPOUND_STRING("Shell Collector"),
        .where = COMPOUND_STRING("A girl on the beach in\nTidemark."),
        .objective = COMPOUND_STRING("Find 3 special shells for a\nsand castle.\pLook on the town beach, in\nthe cove on Route 1 and on\pthe west beach at Tidemark\nPoint."),
        .reward = COMPOUND_STRING("a Pearl"),
    },
    [QUEST_TIDE_POOL_FISHING] =
    {
        .name = COMPOUND_STRING("Tide Pool Fishing"),
        .where = COMPOUND_STRING("The fisherman on the west\nbeach, Tidemark Point."),
        .objective = COMPOUND_STRING("Catch 5 Pokémon with a\nfishing rod.\pNo rod? Ask the old man on\nthe south shore of the point."),
        .reward = COMPOUND_STRING("the Good Rod"),
    },
    [QUEST_LOST_LETTER] =
    {
        .name = COMPOUND_STRING("Lost Letter"),
        .where = COMPOUND_STRING("The house next to the lab\nin Tidemark."),
        .objective = COMPOUND_STRING("Carry a letter to the Shell\nHouse, the purple house on\pthe east side, below the\nstairs."),
        .reward = COMPOUND_STRING("3 Repels"),
    },
    [QUEST_MOMS_PANTRY] =
    {
        .name = COMPOUND_STRING("Mom's Pantry"),
        .where = COMPOUND_STRING("Your house, Tidemark."),
        .objective = COMPOUND_STRING("Bring Mom 4 Oran Berries\nfor dinner.\pThe Skwovet on Route 1 and\nin the woods know where\pto find them."),
        .reward = COMPOUND_STRING("a Soothe Bell"),
    },
    [QUEST_LIFEGUARD_DRILL] =
    {
        .name = COMPOUND_STRING("Lifeguard Drill"),
        .where = COMPOUND_STRING("Brooks, at the cove on\nRoute 1."),
        .objective = COMPOUND_STRING("Beat 3 lifeguards: 2 on the\ntown beach and 1 in the\pcove on Route 1. Then see\nBrooks at the Gym."),
        .reward = COMPOUND_STRING("a Mystic Water"),
    },
    [QUEST_LIGHTHOUSE_KEEPER] =
    {
        .name = COMPOUND_STRING("Lighthouse Keeper"),
        .where = COMPOUND_STRING("The old keeper by the beach\nin Tidemark."),
        .objective = COMPOUND_STRING("The lens of the old light\nbroke into 3 pieces.\pLook at the west end of the\ncove on Route 1, by the\pupper pond in the woods,\nand on the shore below the\plighthouse."),
        .reward = COMPOUND_STRING("a Rare Candy and a lore\nentry"),
    },
    [QUEST_SHELL_HOUSE_PEARL] =
    {
        .name = COMPOUND_STRING("A Real Pearl"),
        .where = COMPOUND_STRING("The Shell House, on the\neast side of Tidemark."),
        .objective = COMPOUND_STRING("The shell collector has\nnever found a Pearl.\pLook in the north cove on\nRoute 1 or by the shore at\pTidemark Point, and bring\nher one."),
        .reward = COMPOUND_STRING("a Shell Bell"),
    },
    [QUEST_WOODS_PAINTING] =
    {
        .name = COMPOUND_STRING("The Last Page"),
        .where = COMPOUND_STRING("A painter in Tidemark\nWoods."),
        .objective = COMPOUND_STRING("Catch a Cutiefly in the tall\ngrass of the woods.\pKeep it in your party and\nshow it to the painter."),
        .reward = COMPOUND_STRING("5 Net Balls"),
    },
    [QUEST_FOG_TEA] =
    {
        .name = COMPOUND_STRING("Fog Cough Tea"),
        .where = COMPOUND_STRING("The herbalist in Duskmurk."),
        .objective = COMPOUND_STRING("The tea needs a Tiny\nMushroom.\pLook under the red trees in\nDuskmurk Marsh."),
        .reward = COMPOUND_STRING("a Miracle Seed"),
    },
    [QUEST_LUCKY_SHARD] =
    {
        .name = COMPOUND_STRING("Lucky Shard"),
        .where = COMPOUND_STRING("The prospector in Hollowed\nCanyon."),
        .objective = COMPOUND_STRING("A lucky Red Shard is lost in\nthe dry river.\pSearch near three stones in\na row."),
        .reward = COMPOUND_STRING("a Hard Stone"),
    },
    [QUEST_SILVER_BELL] =
    {
        .name = COMPOUND_STRING("The Silver Bell"),
        .where = COMPOUND_STRING("An old woman in the south\nof Glacia City."),
        .objective = COMPOUND_STRING("Her sister lost a silver bell\non Frostbite Route.\pLook for something shiny in\nthe hollow with the stairs."),
        .reward = COMPOUND_STRING("a Shell Bell"),
    },
    [QUEST_DIGGERS_LENS] =
    {
        .name = COMPOUND_STRING("The Old Lens"),
        .where = COMPOUND_STRING("The old digger by the west\ncliff in Dune Scar."),
        .objective = COMPOUND_STRING("A sandstorm took the old\nlens up on the big mesa,\psouth of the desert road.\nThe stairs face the sea."),
        .reward = COMPOUND_STRING("an Expert Belt"),
    },
    [QUEST_THIRSTY_TRAVELER] =
    {
        .name = COMPOUND_STRING("Thirsty Traveler"),
        .where = COMPOUND_STRING("A traveler in the Dune Scar\nDesert."),
        .objective = COMPOUND_STRING("Bring one Fresh Water. The\nDune Scar market sells it."),
        .reward = COMPOUND_STRING("Safety Goggles"),
    },
    [QUEST_LOST_LOCKET] =
    {
        .name = COMPOUND_STRING("The Old Locket"),
        .where = COMPOUND_STRING("A fisherman on the beach\nin Lumara City."),
        .objective = COMPOUND_STRING("A locket was lost here. Look\nunder the rock at the west\pend of the beach."),
        .reward = COMPOUND_STRING("an Expert Belt"),
    },
    [QUEST_SHRINE_OFFERING] =
    {
        .name = COMPOUND_STRING("Shrine Offering"),
        .where = COMPOUND_STRING("The shrine keeper on top of\nCloud Ridge."),
        .objective = COMPOUND_STRING("Bring a Big Pearl for Lugia.\pLook in the sand on a beach\nor by a lake."),
        .reward = COMPOUND_STRING("a Mystic Water"),
    },
    [QUEST_ALTARIAS_BELL] =
    {
        .name = COMPOUND_STRING("Altaria's Bell"),
        .where = COMPOUND_STRING("A girl on Lumara East Road."),
        .objective = COMPOUND_STRING("Her Altaria dropped a bell\nin the grove by the north\pshore. Cut the small tree to\nget in."),
        .reward = COMPOUND_STRING("an Altarianite"),
    },
    [QUEST_SCALE_CHARM] =
    {
        .name = COMPOUND_STRING("The Scale Charm"),
        .where = COMPOUND_STRING("The charm carver in\nDrakeshire."),
        .objective = COMPOUND_STRING("The wind blew a charm into\nthe garden west of the hall.\pCut the small tree to get in."),
        .reward = COMPOUND_STRING("Leftovers"),
    },
    [QUEST_DATA_LOG] =
    {
        .name = COMPOUND_STRING("The Data Log"),
        .where = COMPOUND_STRING("A runaway Helix worker on\nMagmaw."),
        .objective = COMPOUND_STRING("A Data Log is lying on the\nisland in the crater.\pBring it back. It proves what\nHelix does."),
        .reward = COMPOUND_STRING("a Life Orb"),
    },
};

// Main quest: title, where to go, and the flag that ends the step. The book shows the first step whose flag is not set.
// .done = 0: no flag yet. The escape is skipped until it is in the game: when it is, give it
// its flag here. From the raid on, story scripts set the step with setmainquest.
struct MainQuestStep
{
    const u8 *title;
    const u8 *where;
    u16 done;
};

static const struct MainQuestStep sMainQuest[MAIN_QUEST_COUNT] =
{
    [MAIN_QUEST_GET_STARTER] =
    {
        .title = COMPOUND_STRING("A New Journey"),
        .where = COMPOUND_STRING("Visit Professor Almond's lab\nin Tidemark.\pYour first Pokémon is\nwaiting there!"),
        .done = FLAG_SYS_POKEMON_GET,
    },
    [MAIN_QUEST_FIND_BROOKS] =
    {
        .title = COMPOUND_STRING("The Missing Leader"),
        .where = COMPOUND_STRING("Gym Leader Brooks is out.\pGo north on Route 1 to the\ncove and talk to him."),
        .done = FLAG_TALKED_BROOKS_COVE,
    },
    [MAIN_QUEST_GYM_1] =
    {
        .title = COMPOUND_STRING("The Tidemark Gym"),
        .where = COMPOUND_STRING("Brooks is back. Challenge\nhim at the Gym in Tidemark."),
        .done = FLAG_BADGE01_GET,
    },
    [MAIN_QUEST_GLOAMREACH] =
    {
        .title = COMPOUND_STRING("Into the Wetland"),
        .where = COMPOUND_STRING("Take the ferry from the\nharbor to Gloamreach.\pChallenge Marley at the Gym\nin Duskmurk."),
        .done = FLAG_BADGE02_GET,
    },
    [MAIN_QUEST_HOLLOWED_CANYON] =
    {
        .title = COMPOUND_STRING("Hollowed Canyon"),
        .where = COMPOUND_STRING("Helix is digging in Hollowed\nCanyon. Stop Admin Gene!\pGo north through Duskmurk\nMarsh and take the tunnel."),
        .done = FLAG_HIDE_DIG_SITE_GENE,
    },
    [MAIN_QUEST_FRISKHOLD] =
    {
        .title = COMPOUND_STRING("The Frozen Island"),
        .where = COMPOUND_STRING("Take the ferry to snowy\nFriskhold.\pChallenge Gideon at the Gym\nin Glacia City."),
        .done = FLAG_BADGE03_GET,
    },
    [MAIN_QUEST_FRISKHOLD_BASE] =
    {
        .title = COMPOUND_STRING("Frostbite Cavern"),
        .where = COMPOUND_STRING("Helix took over a cavern.\nFind Admin Locus!\pGo north from Glacia City,\nup Frostbite Route."),
        .done = FLAG_HIDE_FROSTBITE_LOCUS,
    },
    [MAIN_QUEST_DUNE_SCAR] =
    {
        .title = COMPOUND_STRING("The Desert Island"),
        .where = COMPOUND_STRING("Take the ferry to Dune Scar.\pChallenge Apollo at the Gym\nin the big rock."),
        .done = FLAG_BADGE04_GET,
    },
    [MAIN_QUEST_DUNE_SCAR_BASE] =
    {
        .title = COMPOUND_STRING("The Aegis Ruins"),
        .where = COMPOUND_STRING("Helix is in the Aegis Ruins.\nFind Admin Vector!\pThey are in the north-east\nof Dune Scar Desert."),
        .done = FLAG_HIDE_AEGIS_VECTOR,
    },
    [MAIN_QUEST_LUMARA] =
    {
        .title = COMPOUND_STRING("The Mainland"),
        .where = COMPOUND_STRING("Take the ferry to Lumara\nCity on the mainland.\pChallenge Royce at the Gym\nthere."),
        .done = FLAG_BADGE05_GET,
    },
    [MAIN_QUEST_HELIX_TOWER] =
    {
        .title = COMPOUND_STRING("The Helix Tower"),
        .where = COMPOUND_STRING("Use the keycard in the\nelevator of the Helix tower\pin Lumara City."),
        .done = FLAG_HELIX_TOWER_CODON_BEATEN,
    },
    [MAIN_QUEST_ESCAPE] =
    {
        .title = COMPOUND_STRING("Break Out"),
        .where = COMPOUND_STRING("Get off Magmaw!\nThe hole behind your cell\pleads down to the shore.\nTyler waits at the pier."),
        .done = FLAG_SH_HELIX_RULE,
    },
    [MAIN_QUEST_GYM_6] =
    {
        .title = COMPOUND_STRING("Cloud Ridge"),
        .where = COMPOUND_STRING("Take the north road from\nLumara City to Cloud Ridge.\pChallenge Tobias at the\nmountain dojo."),
        .done = FLAG_BADGE06_GET,
    },
    [MAIN_QUEST_GYM_7] =
    {
        .title = COMPOUND_STRING("The Dragon Clan"),
        .where = COMPOUND_STRING("Take the east road from\nLumara City.\pGo through Drake's Pass to\nDrakeshire.\pChallenge Venessa at the\nGym."),
        .done = FLAG_BADGE07_GET,
    },
    [MAIN_QUEST_TELL_PIKE] =
    {
        .title = COMPOUND_STRING("One Drop"),
        .where = COMPOUND_STRING("Find Chief Pike in Lumara\nCity.\pTell the police everything\nabout Helix."),
        .done = FLAG_SH_TOLD_PIKE,
    },
    [MAIN_QUEST_GYM_8] =
    {
        .title = COMPOUND_STRING("Neon Nights"),
        .where = COMPOUND_STRING("Leave Drakeshire by the\nsouth gate. Dusk Road and\pthe Harbor Tunnel lead to\nNoxlight City.\pChallenge its secret Gym\nLeader."),
        .done = FLAG_BADGE08_GET,
    },
    [MAIN_QUEST_RAID] =
    {
        .title = COMPOUND_STRING("The Raid"),
        .where = COMPOUND_STRING("Meet everybody at the pier\nin Lumara City.\pSail to Magmaw and stop\nHelix for good."),
        .done = 0,
    },
    [MAIN_QUEST_LEAGUE] =
    {
        .title = COMPOUND_STRING("Victory Road"),
        .where = COMPOUND_STRING("Climb the new Victory Road\non Magmaw.\pThe Elite Four are waiting."),
        .done = 0,
    },
    [MAIN_QUEST_OLD_ROAD] =
    {
        .title = COMPOUND_STRING("The Old Victory Road"),
        .where = COMPOUND_STRING("Lights in the closed Victory\nRoad! Talk to the worker in\pthe north-west of Lumara\nCity.\pSearch the four old rooms,\nthen the champion's room."),
        .done = 0,
    },
    [MAIN_QUEST_DONE] =
    {
        .title = COMPOUND_STRING("Champion"),
        .where = COMPOUND_STRING("You are the Champion of\nMarea!\pCheck the side quests for\nmore to do."),
        .done = 0,
    },
};

// Lore entries unlocked by quests
struct LoreEntry
{
    const u8 *title;
    const u8 *text;
};

static const struct LoreEntry sLore[LORE_COUNT] =
{
    [LORE_SEA_GUARDIAN] =
    {
        .title = COMPOUND_STRING("The Sea's Guardian"),
        .text = COMPOUND_STRING(
            "Long ago, a darkness fell from\n"
            "the stars over the Azura Sea.\p"
            "A silver guardian rose from\n"
            "the deep and drove it back.\p"
            "It sealed the darkness away,\n"
            "and calmed the storms.\p"
            "The people of Marea still pray\n"
            "to the guardian of the sea."),
    },
};
