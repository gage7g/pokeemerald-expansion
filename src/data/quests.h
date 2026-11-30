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
        .where = COMPOUND_STRING("Tidemark Isle beaches."),
        .objective = COMPOUND_STRING("Stranded Pyukumuku need help\ngetting back to the sea.\pReturn them to the water\nall along the beaches."),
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
        .where = COMPOUND_STRING("A kid on Tidemark Isle."),
        .objective = COMPOUND_STRING("Find 3 rare shells on the\nbeaches for the kid."),
        .reward = COMPOUND_STRING("a Pearl"),
    },
    [QUEST_TIDE_POOL_FISHING] =
    {
        .name = COMPOUND_STRING("Tide Pool Fishing"),
        .where = COMPOUND_STRING("A fisherman by the tide\npools, Tidemark Isle."),
        .objective = COMPOUND_STRING("Catch 5 Pokémon with\na fishing rod."),
        .reward = COMPOUND_STRING("the Good Rod"),
    },
    [QUEST_LOST_LETTER] =
    {
        .name = COMPOUND_STRING("Lost Letter"),
        .where = COMPOUND_STRING("A house in Tidemark."),
        .objective = COMPOUND_STRING("Carry a letter to the other\nhouse it was meant for."),
        .reward = COMPOUND_STRING("3 Repels"),
    },
    [QUEST_MOMS_PANTRY] =
    {
        .name = COMPOUND_STRING("Mom's Pantry"),
        .where = COMPOUND_STRING("Your house, Tidemark."),
        .objective = COMPOUND_STRING("Bring Mom 4 Berries\nfor dinner."),
        .reward = COMPOUND_STRING("a Soothe Bell"),
    },
    [QUEST_LIFEGUARD_DRILL] =
    {
        .name = COMPOUND_STRING("Lifeguard Drill"),
        .where = COMPOUND_STRING("Brooks, at the beach on\nTidemark Isle."),
        .objective = COMPOUND_STRING("Beat the 3 swimmers on\nthe beach for Brooks."),
        .reward = COMPOUND_STRING("a Mystic Water"),
    },
    [QUEST_LIGHTHOUSE_KEEPER] =
    {
        .name = COMPOUND_STRING("Lighthouse Keeper"),
        .where = COMPOUND_STRING("The lighthouse,\nTidemark Isle."),
        .objective = COMPOUND_STRING("The old keeper lost 3 lens\npieces around the island.\pFind them and bring them\nback to him."),
        .reward = COMPOUND_STRING("a Rare Candy and a lore\nentry"),
    },
};

// Main quest: title and where to go for each step of the story
struct MainQuestStep
{
    const u8 *title;
    const u8 *where;
};

static const struct MainQuestStep sMainQuest[MAIN_QUEST_COUNT] =
{
    [MAIN_QUEST_GET_STARTER]     = { COMPOUND_STRING("A New Journey"),       COMPOUND_STRING("Visit Professor Almond's lab\nin Tidemark to get your\nfirst Pokémon.") },
    [MAIN_QUEST_GYM_1]           = { COMPOUND_STRING("The Tidemark Gym"),    COMPOUND_STRING("Challenge Brooks at the\nTidemark Isle Gym.") },
    [MAIN_QUEST_GLOAMREACH]      = { COMPOUND_STRING("Into the Wetland"),    COMPOUND_STRING("Sail to Gloamreach and find\nthe Gym in the Duskmurk\nwetland.") },
    [MAIN_QUEST_HOLLOWED_CANYON] = { COMPOUND_STRING("Hollowed Canyon"),     COMPOUND_STRING("Chief Pike wants to know\nwhat is really out in\nHollowed Canyon.") },
    [MAIN_QUEST_FRISKHOLD]       = { COMPOUND_STRING("The Frozen Island"),   COMPOUND_STRING("Sail to snowy Friskhold and\nchallenge its Gym.") },
    [MAIN_QUEST_FRISKHOLD_BASE]  = { COMPOUND_STRING("The Mountain Pass"),   COMPOUND_STRING("Helix is guarding the pass\non Friskhold. Find out why.") },
    [MAIN_QUEST_DUNE_SCAR]       = { COMPOUND_STRING("The Desert Island"),   COMPOUND_STRING("Sail to Dune Scar and\nchallenge Dr. Apollo at\nthe Gym.") },
    [MAIN_QUEST_DUNE_SCAR_BASE]  = { COMPOUND_STRING("Sand and Circuits"),   COMPOUND_STRING("Helix has a base in the\nDune Scar desert. Look\naround it.") },
    [MAIN_QUEST_LUMARA]          = { COMPOUND_STRING("The Mainland"),        COMPOUND_STRING("Travel to Lumara on the\nmainland and challenge the\ncasino Gym.") },
    [MAIN_QUEST_HELIX_TOWER]     = { COMPOUND_STRING("The Helix Tower"),     COMPOUND_STRING("Use the keycard in the\nelevator of the Helix tower\nin Lumara.") },
    [MAIN_QUEST_ESCAPE]          = { COMPOUND_STRING("Break Out"),           COMPOUND_STRING("Escape from Magmaw.") },
    [MAIN_QUEST_GYM_6]           = { COMPOUND_STRING("Cloud Ridge"),         COMPOUND_STRING("Climb to Cloud Ridge and\nchallenge Tobias at the\nmountain dojo.") },
    [MAIN_QUEST_GYM_7]           = { COMPOUND_STRING("The Dragon Clan"),     COMPOUND_STRING("Travel to Drakeshire and\nchallenge Venessa.") },
    [MAIN_QUEST_GYM_8]           = { COMPOUND_STRING("Neon Nights"),         COMPOUND_STRING("Find the Gym hidden in\nNoxlight.") },
    [MAIN_QUEST_RAID]            = { COMPOUND_STRING("The Raid"),            COMPOUND_STRING("Join the raid on Magmaw\nand stop Helix for good.") },
    [MAIN_QUEST_LEAGUE]          = { COMPOUND_STRING("Victory Road"),        COMPOUND_STRING("Climb the new Victory Road\non Magmaw and face the\nElite Four.") },
    [MAIN_QUEST_DONE]            = { COMPOUND_STRING("Champion"),            COMPOUND_STRING("You are the Champion of\nMarea! Check the side\nquests for more to do.") },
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
