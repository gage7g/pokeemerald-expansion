#include "global.h"
#include "event_data.h"
#include "palette.h"
#include "script.h"
#include "sound.h"
#include "task.h"
#include "constants/rgb.h"
#include "constants/songs.h"

// Shining Helix: small effects for the overworld cutscenes.

#define ALARM_RED       RGB(31, 2, 2)
#define ALARM_STRENGTH  8 // out of 16

#define tState      data[0]
#define tPulsesLeft data[1]
#define tTimer      data[2]

static void Task_AlarmPulses(u8 taskId)
{
    s16 *data = gTasks[taskId].data;

    switch (tState)
    {
    case 0: // to red
        if (BeginNormalPaletteFade(PALETTES_ALL, 1, 0, ALARM_STRENGTH, ALARM_RED))
        {
            PlaySE(SE_ARENA_TIMEUP1);
            tState++;
        }
        break;
    case 1: // back to normal
        if (!gPaletteFade.active && BeginNormalPaletteFade(PALETTES_ALL, 1, ALARM_STRENGTH, 0, ALARM_RED))
        {
            tTimer = 0;
            tState++;
        }
        break;
    case 2: // short pause, then the next pulse
        if (gPaletteFade.active || ++tTimer < 12)
            break;
        if (--tPulsesLeft > 0)
        {
            tState = 0;
        }
        else
        {
            DestroyTask(taskId);
            ScriptContext_Enable();
        }
        break;
    }
}

// Script native: the screen pulses red with an alarm sound, VAR_0x8004 times.
// Use with: callnative Script_AlarmPulses, waitstate=1 (no message box open).
void Script_AlarmPulses(void)
{
    u8 taskId = CreateTask(Task_AlarmPulses, 8);

    gTasks[taskId].tPulsesLeft = gSpecialVar_0x8004;
}

#undef tState
#undef tPulsesLeft
#undef tTimer
