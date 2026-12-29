#ifndef GUARD_QUEST_BOOK_H
#define GUARD_QUEST_BOOK_H

#include "constants/quests.h"

u32 GetQuestState(u32 questId);
void SetQuestState(u32 questId, u32 state);
u32 GetCompletedQuestCount(void);
void Quest_CountRodCatch(void);

// Script natives (see the quest macros in asm/macros/event.inc)
void Quest_SetState(void);
void Quest_GetState(void);
void Quest_UnlockLore(void);
void Quest_GetRodCatches(void);
void QuestBook_BufferDoneCount(void);
void QuestBook_BufferMainQuest(void);
void QuestBook_PushSideQuests(void);
void QuestBook_BufferQuestDetails(void);
void QuestBook_PushLore(void);
void QuestBook_BufferLore(void);

#endif // GUARD_QUEST_BOOK_H
