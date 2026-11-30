// Shining Helix: the quest book (key item). Tracks the main quest, side quests and lore.
// The book itself is a script menu (data/scripts/quest_book.inc); this file holds the data and natives.
#include "global.h"
#include "event_data.h"
#include "list_menu.h"
#include "malloc.h"
#include "quest_book.h"
#include "script_menu.h"
#include "string_util.h"
#include "strings.h"
#include "constants/quests.h"
#include "constants/vars.h"

#include "data/quests.h"

#define QUESTS_PER_VAR 8

STATIC_ASSERT(QUEST_COUNT <= QUEST_MAX, QuestCountFitsInVars);
STATIC_ASSERT(LORE_COUNT <= 16, LoreCountFitsInVar);

static const u8 sText_StatusActive[] = _("In progress");
static const u8 sText_StatusReady[] = _("Go claim your reward!");
static const u8 sText_StatusDone[] = _("Complete");
static const u8 sText_Where[] = _("Where: ");
static const u8 sText_Reward[] = _("Reward: ");
static const u8 sText_Done[] = _("{COLOR GREEN}");
static const u8 sText_Ready[] = _("{COLOR RED}! ");
static const u8 sText_NewPage[] = _("\p");
static const u8 sText_NewLine[] = _("\n");
static const u8 sText_Dot[] = _(".");

u32 GetQuestState(u32 questId)
{
    if (questId >= QUEST_COUNT)
        return QUEST_STATE_HIDDEN;
    return (VarGet(VAR_QUEST_STATES_0 + questId / QUESTS_PER_VAR) >> ((questId % QUESTS_PER_VAR) * 2)) & 3;
}

void SetQuestState(u32 questId, u32 state)
{
    u32 var, shift, value;

    if (questId >= QUEST_COUNT)
        return;
    var = VAR_QUEST_STATES_0 + questId / QUESTS_PER_VAR;
    shift = (questId % QUESTS_PER_VAR) * 2;
    value = VarGet(var);
    value = (value & ~(3 << shift)) | ((state & 3) << shift);
    VarSet(var, value);
}

u32 GetCompletedQuestCount(void)
{
    u32 i, count = 0;
    for (i = 0; i < QUEST_COUNT; i++)
    {
        if (GetQuestState(i) == QUEST_STATE_DONE)
            count++;
    }
    return count;
}

// VAR_0x8004 = quest, VAR_0x8005 = state
void Quest_SetState(void)
{
    SetQuestState(gSpecialVar_0x8004, gSpecialVar_0x8005);
}

// VAR_0x8004 = quest; VAR_RESULT = its state
void Quest_GetState(void)
{
    gSpecialVar_Result = GetQuestState(gSpecialVar_0x8004);
}

// VAR_0x8004 = lore entry
void Quest_UnlockLore(void)
{
    if (gSpecialVar_0x8004 < LORE_COUNT)
        VarSet(VAR_QUEST_LORE, VarGet(VAR_QUEST_LORE) | (1 << gSpecialVar_0x8004));
}

// STR_VAR_1 = finished side quests
void QuestBook_BufferDoneCount(void)
{
    ConvertIntToDecimalStringN(gStringVar1, GetCompletedQuestCount(), STR_CONV_MODE_LEFT_ALIGN, 3);
}

// gStringVar4 = current main quest step
void QuestBook_BufferMainQuest(void)
{
    u32 step = VarGet(VAR_MAIN_QUEST);
    if (step >= MAIN_QUEST_COUNT)
        step = MAIN_QUEST_COUNT - 1;
    StringCopy(gStringVar4, sMainQuest[step].title);
    StringAppend(gStringVar4, sText_NewLine);
    StringAppend(gStringVar4, sMainQuest[step].where);
}

static void PushListItem(const u8 *prefix, const u8 *name, u32 id)
{
    struct ListMenuItem item;
    u8 *buffer = Alloc(100);
    u8 *end = buffer;

    *buffer = EOS;
    if (prefix != NULL)
        end = StringCopy(buffer, prefix);
    StringCopy(end, name);
    item.name = buffer;
    item.id = id;
    MultichoiceDynamic_PushElement(item);
}

// Pushes every started side quest onto the dynamic multichoice stack (for dynmultistack).
// Unfinished ones come first. VAR_RESULT = how many were pushed.
void QuestBook_PushSideQuests(void)
{
    u32 i, count = 0;

    for (i = 0; i < QUEST_COUNT; i++)
    {
        u32 state = GetQuestState(i);
        if (state == QUEST_STATE_ACTIVE)
            PushListItem(NULL, sQuests[i].name, i), count++;
        else if (state == QUEST_STATE_READY)
            PushListItem(sText_Ready, sQuests[i].name, i), count++;
    }
    for (i = 0; i < QUEST_COUNT; i++)
    {
        if (GetQuestState(i) == QUEST_STATE_DONE)
            PushListItem(sText_Done, sQuests[i].name, i), count++;
    }
    gSpecialVar_Result = count;
}

// VAR_RESULT = quest picked from the list; gStringVar4 = its page
void QuestBook_BufferQuestDetails(void)
{
    u32 questId = gSpecialVar_Result;
    const u8 *status;

    if (questId >= QUEST_COUNT)
    {
        gStringVar4[0] = EOS;
        return;
    }

    switch (GetQuestState(questId))
    {
    case QUEST_STATE_READY:
        status = sText_StatusReady;
        break;
    case QUEST_STATE_DONE:
        status = sText_StatusDone;
        break;
    default:
        status = sText_StatusActive;
        break;
    }

    StringCopy(gStringVar4, sQuests[questId].name);
    StringAppend(gStringVar4, sText_NewLine);
    StringAppend(gStringVar4, status);
    StringAppend(gStringVar4, sText_NewPage);
    StringAppend(gStringVar4, sText_Where);
    StringAppend(gStringVar4, sQuests[questId].where);
    StringAppend(gStringVar4, sText_NewPage);
    StringAppend(gStringVar4, sQuests[questId].objective);
    StringAppend(gStringVar4, sText_NewPage);
    StringAppend(gStringVar4, sText_Reward);
    StringAppend(gStringVar4, sQuests[questId].reward);
    StringAppend(gStringVar4, sText_Dot);
}

// Pushes every unlocked lore entry; VAR_RESULT = how many
void QuestBook_PushLore(void)
{
    u32 i, count = 0, unlocked = VarGet(VAR_QUEST_LORE);

    for (i = 0; i < LORE_COUNT; i++)
    {
        if (unlocked & (1 << i))
            PushListItem(NULL, sLore[i].title, i), count++;
    }
    gSpecialVar_Result = count;
}

// VAR_RESULT = lore entry picked; gStringVar4 = its text
void QuestBook_BufferLore(void)
{
    u32 id = gSpecialVar_Result;

    if (id >= LORE_COUNT)
    {
        gStringVar4[0] = EOS;
        return;
    }
    StringCopy(gStringVar4, sLore[id].title);
    StringAppend(gStringVar4, sText_NewPage);
    StringAppend(gStringVar4, sLore[id].text);
}
