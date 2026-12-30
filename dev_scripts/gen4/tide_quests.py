"""Shining Helix: the seven side quests of Tidemark Isle (the ones quests.py only had book entries for).

Run it from the repo root AFTER the map scripts, the room scripts and quests.py. Run it again whenever one of those was run again:
    python3 dev_scripts/gen4/tide_quests.py            put everything in (safe to run again), then check it
    python3 dev_scripts/gen4/tide_quests.py --check    only check
    python3 dev_scripts/gen4/tide_quests.py --remove   take everything out again

How it works
- PLACES: people and things it adds. For each one it looks for a free, plain, walkable tile near the wanted spot, that you can
  walk to from your house without any HM and walk home from, and that does not block a way. If there is none it stops and
  changes nothing.
- HOOKS: one line in an old script, tagged '@ tide quests', that jumps to the quest. Taken out and put back on every run.
- Its own scripts are in one marked block at the end of each scripts.inc. All its labels start with TideQuest_.
- The six stranded Pyukumuku are the ones that are already on the maps. They only get a flag (= gone when it is set).
- Flags: FLAG_TIDE_* (0x382-0x38C in flags_frlg.h). The Pyukumuku use PYUKU_FLAGS, hidden item flags of maps that are not in this game.
- Rod catches are counted in src/quest_book.c (Quest_CountRodCatch).
"""
import copy, glob, json, os, re, sys
sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import shmap
from shmap import obj, s_

TAG = '\t@ tide quests'
START, END = '@ --- tide quests (made by dev_scripts/gen4/tide_quests.py) ---', '@ --- end of tide quests ---'
TOWN, ROUTE, WOODS, POINT = OUTDOOR = ['TidemarkTown', 'TidemarkRoute1', 'TidemarkWoods', 'TidemarkPoint']
SHELL, HOUSE, GYM, HOME = 'TidemarkTown_ShellHouse', 'TidemarkTown_House', 'TidemarkTown_Gym', 'PalletTown_PlayersHouse_1F_Frlg'
Q = 'TideQuest_EventScript_'

PYUKU_FLAGS = {TOWN: ['FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_7', 'FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_8', 'FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_9'],
               ROUTE: ['FLAG_HIDDEN_ITEM_SSANNE_EXTERIOR_LAVA_COOKIE', 'FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_10', 'FLAG_HIDDEN_ITEM_CELADON_CITY_GAME_CORNER_COINS_11']}

DOWN, UP, LEFT, RIGHT, LOOK = ('MOVEMENT_TYPE_' + k for k in ('FACE_DOWN', 'FACE_UP', 'FACE_LEFT', 'FACE_RIGHT', 'LOOK_AROUND'))
MON, THING = 'OBJ_EVENT_GFX_SPECIES(%s)', 'MOVEMENT_TYPE_FACE_DOWN'
# map, script label, graphics, wanted spot, movement, flag that hides it
PLACES = [
    (TOWN, 'ShellGirl', 'OBJ_EVENT_GFX_TUBER_F_FRLG', (29, 36), DOWN, '0'),
    (TOWN, 'ShellTown', 'OBJ_EVENT_GFX_FOSSIL_FRLG', (10, 42), DOWN, 'FLAG_TIDE_SHELL_TOWN'),
    (TOWN, 'Richard', 'OBJ_EVENT_GFX_SWIMMER_M_LAND', (16, 42), DOWN, '0'),
    (TOWN, 'Nora', 'OBJ_EVENT_GFX_SWIMMER_F_LAND', (39, 40), RIGHT, '0'),
    (ROUTE, 'Reece', 'OBJ_EVENT_GFX_SWIMMER_M_LAND', (27, 11), UP, '0'),
    (ROUTE, 'ShellCove', 'OBJ_EVENT_GFX_FOSSIL_FRLG', (38, 8), DOWN, 'FLAG_TIDE_SHELL_COVE'),
    (ROUTE, 'LensCove', 'OBJ_EVENT_GFX_SAPPHIRE', (8, 5), DOWN, 'FLAG_TIDE_LENS_COVE'),
    (ROUTE, 'SkwovetRoute', MON % 'SKWOVET', (11, 18), LOOK, '0'),
    (WOODS, 'SkwovetWoods', MON % 'SKWOVET', (33, 45), LOOK, '0'),
    (WOODS, 'Murkrow', MON % 'MURKROW', (39, 27), LOOK, 'FLAG_TIDE_LENS_WOODS'),
    (POINT, 'Clamperl', MON % 'CLAMPERL', (9, 27), DOWN, '0'),
    (POINT, 'LensShore', 'OBJ_EVENT_GFX_SAPPHIRE', (17, 44), DOWN, 'FLAG_TIDE_LENS_SHORE'),
]
FAR = 6         # how many tiles away from the wanted spot is still fine

# map, script label, line to look for in it ('' = the label itself), line to add after it
HOOKS = [
    (TOWN, TOWN + '_EventScript_Pyukumuku', '', 'goto ' + Q + 'Pyukumuku'),
    (ROUTE, ROUTE + '_EventScript_Pyukumuku', '', 'goto ' + Q + 'Pyukumuku'),
    (TOWN, TOWN + '_EventScript_Fisher', '', 'goto ' + Q + 'PyukuFisher'),
    (ROUTE, ROUTE + '_EventScript_Brooks', 'msgbox ' + ROUTE + '_Text_Brooks', 'call ' + Q + 'BrooksAsks'),
    (GYM, GYM + '_EventScript_Brooks', '', 'call ' + Q + 'BrooksReward'),
    (TOWN, TOWN + '_EventScript_LighthouseKeeper', '', 'goto ' + Q + 'Keeper'),
    (POINT, POINT + '_EventScript_Fisher', '', 'goto ' + Q + 'RodFisher'),
    (HOUSE, HOUSE + '_EventScript_Woman', '', 'goto ' + Q + 'LetterWoman'),
    (SHELL, SHELL + '_EventScript_Collector', 'faceplayer', 'call ' + Q + 'LetterArrives'),
    (HOME, 'PalletTown_PlayersHouse_1F_EventScript_MomHeal', 'msgbox PalletTown_PlayersHouse_1F_Text_LookingGreatTakeCare', 'call ' + Q + 'Mom'),
]
# Trainers for the Lifeguard Drill. They only battle when you talk to them.
PARTIES = [('TRAINER_SWIMMER_MALE_RICHARD', [('Wingull', 6), ('Shellos', 6)]), ('TRAINER_SWIMMER_FEMALE_NORA', [('Finneon', 7), ('Corphish', 7)]),
           ('TRAINER_SWIMMER_MALE_REECE', [('Shellder', 7), ('Staryu', 8)])]


def stop(*why):
    print('tide_quests: STOPPED, nothing was changed.')
    for w in why: print('  !', w)
    sys.exit(1)


# ================================================================ scripts
SCRIPTS = {}

def script(m, label, body): SCRIPTS.setdefault(m, []).append('%s%s::\n%s\n' % (Q, label, '\n'.join('\t' + l.strip() for l in body.strip().split('\n'))))
def text(m, label, t): SCRIPTS.setdefault(m, []).append('TideQuest_Text_%s:\n%s\n' % (label, s_(t)))

def gift(m, label, quest, item, n, thanks, done, extra='', ret='release\nend', full=None):
    """thanks -> item -> done. A full bag leaves the quest on 'go claim your reward'."""
    script(m, label, 'msgbox TideQuest_Text_%sThanks\ngiveitem %s, %d\ngoto_if_eq VAR_RESULT, FALSE, %s%sFull\ncompletequest QUEST_%s\n%s\nmsgbox TideQuest_Text_%sDone\n%s'
           % (label, item, n, Q, label, quest, extra or 'closemessage', label, ret))
    script(m, label + 'Full', 'questready QUEST_%s\nmsgbox TideQuest_Text_%sFull\n%s' % (quest, label, ret))
    text(m, label + 'Thanks', thanks); text(m, label + 'Done', done)
    text(m, label + 'Full', full or 'Oh, your BAG is full.|Make some room and come back. I/will keep it safe for you.')


# ---------------------------------------------------------------- 1. Pyukumuku Rescue
script(TOWN, 'CountPyuku', 'setvar VAR_0x8009, 0\n' + '\n'.join('call_if_unset %s, %sAddOne' % (f, Q) for m in PYUKU_FLAGS for f in PYUKU_FLAGS[m]) +
       '\nbuffernumberstring STR_VAR_1, VAR_0x8009\nreturn')
script(TOWN, 'AddOne', 'addvar VAR_0x8009, 1\nreturn')
script(TOWN, 'Pyukumuku', """lock
    playmoncry SPECIES_PYUKUMUKU, CRY_MODE_NORMAL
    msgbox TideQuest_Text_PyukuStuck, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, TideQuest_EventScript_PyukuLater
    closemessage
    playse SE_BALL_THROW
    removeobject VAR_LAST_TALKED
    delay 24
    playse SE_PUDDLE
    delay 16
    startquest QUEST_PYUKUMUKU_RESCUE
    call TideQuest_EventScript_CountPyuku
    goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_PyukuLast
    msgbox TideQuest_Text_PyukuSplash
    release
    end""")
script(TOWN, 'PyukuLast', 'questready QUEST_PYUKUMUKU_RESCUE\nmsgbox TideQuest_Text_PyukuLast\nrelease\nend')
script(TOWN, 'PyukuLater', 'msgbox TideQuest_Text_PyukuLater\nrelease\nend')
text(TOWN, 'PyukuStuck', 'A PYUKUMUKU is stuck on the sand./Toss it back into the sea?')
text(TOWN, 'PyukuLater', 'PYUKUMUKU does not mind waiting./It does not seem to mind anything.')
text(TOWN, 'PyukuSplash', 'SPLASH!|A small white hand came out of the/water and gave a thumbs up.|...Was that its insides?|Still on the sand: {STR_VAR_1}')
text(TOWN, 'PyukuLast', 'SPLASH!|Six small white hands waved from/the water. That was the last one!|Go tell the FISHERMAN on the beach/in TIDEMARK TOWN.')
script(TOWN, 'PyukuFisher', """lock
    faceplayer
    getqueststate QUEST_PYUKUMUKU_RESCUE
    goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_PyukuFisherDone
    call TideQuest_EventScript_CountPyuku
    goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_PyukuReward
    getqueststate QUEST_PYUKUMUKU_RESCUE
    goto_if_ne VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_PyukuFisherWait
    startquest QUEST_PYUKUMUKU_RESCUE
    msgbox TideQuest_Text_PyukuFisherAsk
    release
    end""")
script(TOWN, 'PyukuFisherWait', 'msgbox TideQuest_Text_PyukuFisherWait\nrelease\nend')
script(TOWN, 'PyukuFisherDone', 'msgbox TideQuest_Text_PyukuRewardDone\nrelease\nend')
text(TOWN, 'PyukuFisherAsk', 'The tide brought in a bunch of/PYUKUMUKU again. Poor things.|They are too lazy to crawl back.|Would you toss them into the sea?/They love it. Really!|Three got stuck on this beach, and/three in the cove on ROUTE 1.')
text(TOWN, 'PyukuFisherWait', 'You toss them back? Good, good!|Still on the sand: {STR_VAR_1}|Look on this beach and in the cove/on ROUTE 1.')
gift(TOWN, 'PyukuReward', 'PYUKUMUKU_RESCUE', 'ITEM_SUPER_POTION', 5,
     'All six are back in the sea!/BROOKS could not do it faster!|Take these. My wife packs far too/many of them for me.',
     'I can hear them out there. Pyu!/Pyu! That means “thank you”.|They will be back on the sand in a/week. That is just how they are.')

# ---------------------------------------------------------------- 2. Lifeguard Drill (and Brooks sends you to the fisherman)
script(ROUTE, 'BrooksAsks', """getqueststate QUEST_PYUKUMUKU_RESCUE
    call_if_lt VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_BrooksAsksPyuku
    msgbox TideQuest_Text_BrooksDrill
    startquest QUEST_LIFEGUARD_DRILL
    call TideQuest_EventScript_DrillCheck
    msgbox TideQuest_Text_BrooksBye
    return""")
script(ROUTE, 'BrooksAsksPyuku', 'msgbox TideQuest_Text_BrooksPyuku\nstartquest QUEST_PYUKUMUKU_RESCUE\nreturn')
text(ROUTE, 'BrooksPyuku', 'Oh, and toss back any PYUKUMUKU/you see, okay?|The FISHERMAN on the town beach/keeps count of them.')
text(ROUTE, 'BrooksDrill', 'Want to warm up first? My three/lifeguards need a drill!|Two are on the town beach, and one/is right here in the cove.|Beat them all, and I will have a/prize for you at the GYM.')
text(ROUTE, 'BrooksBye', 'See you there, {PLAYER}!')
script(ROUTE, 'DrillCheck', """getqueststate QUEST_LIFEGUARD_DRILL
    goto_if_ne VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_Back
    goto_if_not_defeated TRAINER_SWIMMER_MALE_RICHARD, TideQuest_EventScript_Back
    goto_if_not_defeated TRAINER_SWIMMER_FEMALE_NORA, TideQuest_EventScript_Back
    goto_if_not_defeated TRAINER_SWIMMER_MALE_REECE, TideQuest_EventScript_Back
    questready QUEST_LIFEGUARD_DRILL
    msgbox TideQuest_Text_DrillAll
    return""")
script(ROUTE, 'Back', 'return')
text(ROUTE, 'DrillAll', 'You beat all 3 lifeguards!/BROOKS has a prize at the GYM.')
def lifeguard(m, name, tid, intro, defeat, post):
    script(m, name, 'goto_if_unset FLAG_SYS_POKEMON_GET, TideQuest_EventScript_NoBattleYet\ntrainerbattle_single %s, TideQuest_Text_%sIntro, TideQuest_Text_%sDefeat, %s%sBeaten\nmsgbox TideQuest_Text_%sPost, MSGBOX_AUTOCLOSE\nend' % (tid, name, name, Q, name, name))
    script(m, name + 'Beaten', 'msgbox TideQuest_Text_%sPost\ncall %sDrillCheck\nrelease\nend' % (name, Q))
    text(m, name + 'Intro', intro); text(m, name + 'Defeat', defeat); text(m, name + 'Post', post)
# You can walk on the town beach before you have a Pokemon.
script(TOWN, 'NoBattleYet', 'msgbox TideQuest_Text_NoBattleYet, MSGBOX_NPC\nend')
text(TOWN, 'NoBattleYet', 'No POKéMON yet? Then no battle,/and no swimming past the rocks!')
lifeguard(TOWN, 'Richard', 'TRAINER_SWIMMER_MALE_RICHARD', 'Lifeguard on duty! No running, no/diving...|...but battles are always allowed!', 'I need a lifeguard!', 'NORA watches the other end of this/beach, past the pier.')
lifeguard(TOWN, 'Nora', 'TRAINER_SWIMMER_FEMALE_NORA', 'I have pulled nine people out of/the sea this summer.|Six of them were RICHARD!', 'You are no beginner!', 'REECE keeps watch over the cove on/ROUTE 1. He never blinks.')
lifeguard(ROUTE, 'Reece', 'TRAINER_SWIMMER_MALE_REECE', 'Shh. I am watching the waves./...|Fine. The waves can wait!', 'I blinked!', 'BROOKS trained all of us. We still/cannot beat him in a race.')
script(GYM, 'BrooksReward', """getqueststate QUEST_LIFEGUARD_DRILL
    goto_if_ne VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_BrooksRewardNo
    lock
    faceplayer
    goto TideQuest_EventScript_DrillReward""")
script(GYM, 'BrooksRewardNo', 'return')
gift(GYM, 'DrillReward', 'LIFEGUARD_DRILL', 'ITEM_MYSTIC_WATER', 1,
     'BROOKS: You beat all three of my/lifeguards? No way!|A promise is a promise, kid.', 'It makes WATER moves stronger. I/wore one when I was your size.', ret='closemessage\nreturn',
     full='BROOKS: Whoa, your BAG is full!/I will hold on to your prize.')

# ---------------------------------------------------------------- 3. Shell Collector
script(TOWN, 'ShellGirl', """lock
    faceplayer
    getqueststate QUEST_SHELL_COLLECTOR
    goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_ShellGirlDone
    goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_ShellReward
    goto_if_eq VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_ShellGirlWait
    msgbox TideQuest_Text_ShellGirlAsk
    startquest QUEST_SHELL_COLLECTOR
    call TideQuest_EventScript_ShellCount
    goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_ShellReward
    release
    end""")
script(TOWN, 'ShellGirlWait', """call_if_unset FLAG_TIDE_SHELL_TOWN, TideQuest_EventScript_ShellHintTown
    call_if_unset FLAG_TIDE_SHELL_COVE, TideQuest_EventScript_ShellHintCove
    call_if_unset FLAG_TIDE_SHELL_POINT, TideQuest_EventScript_ShellHintPoint
    release
    end""")
script(TOWN, 'ShellGirlDone', 'msgbox TideQuest_Text_ShellRewardDone\nrelease\nend')
for k, t in (('Town', 'One shell is right here on this/beach! I can almost smell it.'), ('Cove', 'One shell is in the cove, at the/north end of ROUTE 1.'),
             ('Point', 'One is on the beach at TIDEMARK/POINT. Go through the woods!')):
    script(TOWN, 'ShellHint' + k, 'msgbox TideQuest_Text_ShellHint%s\nreturn' % k); text(TOWN, 'ShellHint' + k, t)
text(TOWN, 'ShellGirlAsk', 'I am building the biggest sand/castle in all of MAREA!|It needs three special shells: a/king, a queen and a guard.|One is on this beach. One is in/the cove on ROUTE 1.|And one is at TIDEMARK POINT, but/that is too far for my legs.|Can you bring them to me? Please?')
gift(TOWN, 'ShellReward', 'SHELL_COLLECTOR', 'ITEM_PEARL', 1,
     'Those are the ones! A king, a/queen, and the guard looks grumpy!|You can have this one. It is just/round and white. So boring!',
     'My castle will stand forever! Or/until the tide comes in.|Do you know the SHELL HOUSE? She/likes boring round ones.')
# VAR_0x8009 = shells still missing
script(TOWN, 'ShellCount', 'setvar VAR_0x8009, 0\n' + '\n'.join('call_if_unset FLAG_TIDE_SHELL_%s, %sAddOne' % (k, Q) for k in ('TOWN', 'COVE', 'POINT')) + '\nreturn')
script(TOWN, 'ShellFound', """call TideQuest_EventScript_ShellCount
    getqueststate QUEST_SHELL_COLLECTOR
    goto_if_eq VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_ShellWhose
    goto_if_ne VAR_0x8009, 0, TideQuest_EventScript_Back
    questready QUEST_SHELL_COLLECTOR
    msgbox TideQuest_Text_ShellAll
    return""")
script(TOWN, 'ShellWhose', 'msgbox TideQuest_Text_ShellWhose\nreturn')
text(TOWN, 'ShellAll', 'That makes three! Bring them to/the girl on the beach in TIDEMARK.')
text(TOWN, 'ShellWhose', 'Somebody on the town beach would/love to have this.')
for m, k, t in ((TOWN, 'ShellTown', '{PLAYER} found a pink shell with/tiny spikes, like a crown!'), (ROUTE, 'ShellCove', '{PLAYER} found a smooth shell that/shines like the evening sky!')):
    script(m, k, 'lock\nplayfanfare MUS_OBTAIN_ITEM\nmessage TideQuest_Text_%s\nwaitmessage\nwaitfanfare\nremoveobject VAR_LAST_TALKED\ncall %sShellFound\nrelease\nend' % (k, Q))
    text(m, k, t)
script(POINT, 'Clamperl', """lock
    faceplayer
    playmoncry SPECIES_CLAMPERL, CRY_MODE_NORMAL
    goto_if_set FLAG_TIDE_SHELL_POINT, TideQuest_EventScript_ClamperlAfter
    msgbox TideQuest_Text_Clamperl
    playfanfare MUS_OBTAIN_ITEM
    message TideQuest_Text_ClamperlShell
    waitmessage
    waitfanfare
    setflag FLAG_TIDE_SHELL_POINT
    call TideQuest_EventScript_ShellFound
    release
    end""")
script(POINT, 'ClamperlAfter', 'msgbox TideQuest_Text_ClamperlAfter\nwaitmoncry\nrelease\nend')
text(POINT, 'Clamperl', 'What a big shell! {PLAYER} picked/it up...|...It is a CLAMPERL! It looks very/grumpy. {PLAYER} put it back.|CLAMPERL thinks for a while, and/pushes an old shell over.')
text(POINT, 'ClamperlShell', '{PLAYER} got a big striped shell/from CLAMPERL!')
text(POINT, 'ClamperlAfter', 'CLAMPERL is blowing bubbles.|Please do not pick it up again.')

# ---------------------------------------------------------------- 4. Tide Pool Fishing
script(POINT, 'RodFisher', """lock
    faceplayer
    getqueststate QUEST_TIDE_POOL_FISHING
    goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_RodFisherDone
    goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_RodReward
    goto_if_eq VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_RodFisherWait
    msgbox TideQuest_Text_RodFisherAsk
    startquest QUEST_TIDE_POOL_FISHING
    call_if_unset FLAG_GOT_OLD_ROD, TideQuest_EventScript_RodFisherNoRod
    release
    end""")
script(POINT, 'RodFisherWait', """goto_if_unset FLAG_GOT_OLD_ROD, TideQuest_EventScript_RodFisherWaitNoRod
    callnative Quest_GetRodCatches
    buffernumberstring STR_VAR_1, VAR_RESULT
    msgbox TideQuest_Text_RodFisherWait
    release
    end""")
script(POINT, 'RodFisherWaitNoRod', 'call TideQuest_EventScript_RodFisherNoRod\nrelease\nend')
script(POINT, 'RodFisherNoRod', 'msgbox TideQuest_Text_RodFisherNoRod\nreturn')
script(POINT, 'RodFisherDone', 'msgbox TideQuest_Text_RodRewardDone\nrelease\nend')
text(POINT, 'RodFisherAsk', 'Shh! This is the best fishing spot/on the whole island.|Can you keep a secret? And can you/fish? Then show me!|Catch 5 POKéMON with a ROD from/now on, and my GOOD ROD is yours.')
text(POINT, 'RodFisherNoRod', 'What, no ROD? The old man on the/south shore has a spare one.|He is on the shore below the/LIGHTHOUSE, around the POINT.')
text(POINT, 'RodFisherWait', 'Caught with a ROD so far:/{STR_VAR_1} out of 5.|Any spot by the sea will do./When it bites, be quick!')
gift(POINT, 'RodReward', 'TIDE_POOL_FISHING', 'ITEM_GOOD_ROD', 1,
     'Five! And I only heard you fall in/once. You are a natural!|I am too old for the big ones./Take my GOOD ROD. Treat it well.',
     'Bigger POKéMON bite on that ROD,/so be careful with it.|And not a word about this spot!')

# ---------------------------------------------------------------- 5. Lost Letter
script(HOUSE, 'LetterWoman', """lock
    faceplayer
    getqueststate QUEST_LOST_LETTER
    goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_LetterWomanDone
    goto_if_ne VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_LetterWomanWait
    msgbox TideQuest_Text_LetterAsk, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, TideQuest_EventScript_LetterWomanNo
    startquest QUEST_LOST_LETTER
    playfanfare MUS_OBTAIN_ITEM
    message TideQuest_Text_LetterTook
    waitmessage
    waitfanfare
    msgbox TideQuest_Text_LetterWhere
    release
    end""")
script(HOUSE, 'LetterWomanWait', 'msgbox TideQuest_Text_LetterWhere\nrelease\nend')
script(HOUSE, 'LetterWomanNo', 'msgbox TideQuest_Text_LetterNo\nrelease\nend')
script(HOUSE, 'LetterWomanDone', 'msgbox TideQuest_Text_LetterThanks\nmsgbox TidemarkTown_House_Text_Woman\nrelease\nend')
text(HOUSE, 'LetterAsk', 'The mail came to the wrong house/again. This letter is not for me!|It only says “the purple house on/the east side”. We both are!|Would you take it to the right/house for me?')
text(HOUSE, 'LetterTook', '{PLAYER} took the letter./It smells a little like pond.')
text(HOUSE, 'LetterWhere', 'It is for the girl in the SHELL/HOUSE.|Go down the stairs on this side of/town. You cannot miss it.')
text(HOUSE, 'LetterNo', 'No? Then I will read it myself.../I am joking! Mostly.')
text(HOUSE, 'LetterThanks', 'She got her letter? Thank you!/Now I just want my own mail back.')
script(SHELL, 'LetterArrives', """getqueststate QUEST_LOST_LETTER
    goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_LetterReward
    goto_if_ne VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_LetterNone
    msgbox TideQuest_Text_LetterRead
    questready QUEST_LOST_LETTER
    goto TideQuest_EventScript_LetterReward""")
script(SHELL, 'LetterNone', 'return')
text(SHELL, 'LetterRead', 'A letter for me? Oh, this is from/GRANDPA! He lives by the pond.|“My dear, I am fine. The pond is/fine. Are you eating enough?”|He could just walk over here, but/he says letters last longer.')
gift(SHELL, 'LetterReward', 'LOST_LETTER', 'ITEM_REPEL', 3,
     'He puts REPELS in every letter./He worries about the tall grass.|I have a whole drawer full. Here,/these are for you.', 'Thank you for bringing it! I will/write back to him tonight.', ret='return',
     full='Your BAG is full! I will keep the/REPELS here for you.')

# ---------------------------------------------------------------- 6. Mom's Pantry
script(HOME, 'Mom', """getqueststate QUEST_MOMS_PANTRY
    goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_MomBack
    goto_if_ne VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_MomCheck
    msgbox TideQuest_Text_MomAsk
    startquest QUEST_MOMS_PANTRY
    checkitem ITEM_ORAN_BERRY, 4
    goto_if_eq VAR_RESULT, TRUE, TideQuest_EventScript_MomHave
    return""")
script(HOME, 'MomBack', 'return')
# Fewer than 4: if both Skwovet have given theirs, you used them up. Mom forgives you, so the quest can always be finished.
script(HOME, 'MomCheck', """checkitem ITEM_ORAN_BERRY, 4
    goto_if_eq VAR_RESULT, TRUE, TideQuest_EventScript_MomHave
    goto_if_unset FLAG_TIDE_SKWOVET_ROUTE1, TideQuest_EventScript_MomWait
    goto_if_unset FLAG_TIDE_SKWOVET_WOODS, TideQuest_EventScript_MomWait
    checkitemspace ITEM_SOOTHE_BELL
    goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_MomFull
    msgbox TideQuest_Text_MomAte
    goto TideQuest_EventScript_MomReward""")
script(HOME, 'MomWait', 'msgbox TideQuest_Text_MomWait\nreturn')
script(HOME, 'MomHave', """msgbox TideQuest_Text_MomHave, MSGBOX_YESNO
    goto_if_eq VAR_RESULT, NO, TideQuest_EventScript_MomNo
    checkitemspace ITEM_SOOTHE_BELL
    goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_MomFull
    removeitem ITEM_ORAN_BERRY, 4
    msgbox TideQuest_Text_MomThanks
    goto TideQuest_EventScript_MomReward""")
script(HOME, 'MomNo', 'msgbox TideQuest_Text_MomNo\nreturn')
script(HOME, 'MomFull', 'msgbox TideQuest_Text_MomFull\nreturn')
script(HOME, 'MomReward', """completequest QUEST_MOMS_PANTRY
    giveitem ITEM_SOOTHE_BELL
    msgbox TideQuest_Text_MomDone
    return""")
text(HOME, 'MomAsk', 'MOM: Oh, {PLAYER}, one more thing.|I want to cook something nice, but/the pantry is empty!|Could you bring me 4 ORAN BERRIES?|Look on ROUTE 1 and in the woods./The SKWOVET find them first.')
text(HOME, 'MomWait', 'MOM: I still need 4 ORAN BERRIES/for dinner.|Follow the SKWOVET on ROUTE 1 and/in the woods. Bring a napkin.')
text(HOME, 'MomHave', 'MOM: Oh, you have 4 ORAN BERRIES!/May I cook them?')
text(HOME, 'MomNo', 'MOM: Keep them for your POKéMON,/then. Dinner can wait.')
text(HOME, 'MomFull', 'MOM: I have a present for you, but/your BAG is full! Make some room.')
text(HOME, 'MomThanks', 'MOM: Thank you! Can you smell it?/It is almost done.|Eat first. The world can wait for/one more bowl.')
text(HOME, 'MomAte', 'MOM: Not enough berries left? You/ate them on the way, did you not?|Ha ha! You did that when you were/little, too. I will make noodles.')
text(HOME, 'MomDone', 'MOM: I wore that BELL on my own/journey. Now it is yours.|There is always a plate for you/here. Come home sometimes.')
for m, k, f in ((ROUTE, 'SkwovetRoute', 'FLAG_TIDE_SKWOVET_ROUTE1'), (WOODS, 'SkwovetWoods', 'FLAG_TIDE_SKWOVET_WOODS')):
    script(m, k, """lock
        faceplayer
        playmoncry SPECIES_SKWOVET, CRY_MODE_NORMAL
        goto_if_set %s, TideQuest_EventScript_SkwovetAfter
        msgbox TideQuest_Text_Skwovet
        giveitem ITEM_ORAN_BERRY, 2
        goto_if_eq VAR_RESULT, FALSE, TideQuest_EventScript_SkwovetFull
        setflag %s
        release
        end""" % (f, f))
script(ROUTE, 'SkwovetFull', 'msgbox TideQuest_Text_SkwovetFull\nrelease\nend')
script(ROUTE, 'SkwovetAfter', 'msgbox TideQuest_Text_SkwovetAfter\nwaitmoncry\nrelease\nend')
text(ROUTE, 'Skwovet', 'SKWOVET has its cheeks full. It/looks at {PLAYER}... and coughs.|Out come two berries. They are/only a little wet.')
text(ROUTE, 'SkwovetFull', 'There is no room in the BAG.|SKWOVET puts the berries back into/its cheeks. Yuck.')
text(ROUTE, 'SkwovetAfter', 'SKWOVET pats its round belly.')

# ---------------------------------------------------------------- 7. Lighthouse Keeper
script(TOWN, 'Keeper', """lock
    faceplayer
    getqueststate QUEST_LIGHTHOUSE_KEEPER
    goto_if_eq VAR_RESULT, QUEST_STATE_DONE, TideQuest_EventScript_KeeperDone
    goto_if_eq VAR_RESULT, QUEST_STATE_READY, TideQuest_EventScript_KeeperReward
    goto_if_eq VAR_RESULT, QUEST_STATE_ACTIVE, TideQuest_EventScript_KeeperHints
    msgbox TideQuest_Text_KeeperAsk
    startquest QUEST_LIGHTHOUSE_KEEPER
    call TideQuest_EventScript_LensCount
    goto_if_eq VAR_0x8009, 0, TideQuest_EventScript_KeeperReward
    goto TideQuest_EventScript_KeeperHints""")
script(TOWN, 'KeeperHints', """call_if_unset FLAG_TIDE_LENS_SHORE, TideQuest_EventScript_LensHintShore
    call_if_unset FLAG_TIDE_LENS_COVE, TideQuest_EventScript_LensHintCove
    call_if_unset FLAG_TIDE_LENS_WOODS, TideQuest_EventScript_LensHintWoods
    release
    end""")
script(TOWN, 'KeeperDone', 'msgbox TideQuest_Text_KeeperRewardDone\nrelease\nend')
for k, t in (('Shore', 'One piece fell down the cliff, to/the shore below the LIGHTHOUSE.'), ('Cove', 'The waves took one to the cove on/ROUTE 1. Look west, by the trees.'),
             ('Woods', 'And a MURKROW took one to the/upper pond in the woods. A thief!')):
    script(TOWN, 'LensHint' + k, 'msgbox TideQuest_Text_LensHint%s\nreturn' % k); text(TOWN, 'LensHint' + k, t)
text(TOWN, 'KeeperAsk', 'Long ago, a guardian rose from the/sea and saved these islands.|I kept the light at TIDEMARK POINT/burning for it, every night.|Then a storm hit the tower, and/the lens broke into three pieces.|The stones are up again, but the/lamp is still dark.|I am too old to climb around./Would you look for them, please?')
gift(TOWN, 'KeeperReward', 'LIGHTHOUSE_KEEPER', 'ITEM_RARE_CANDY', 1,
     'All three! Look, they still fit.|Hold the lens up to the sun. Can/you see the old carving?|Two wide wings, over the waves. My/grandmother cut it into the glass.|She used to say: “Never let the/light die. It is not for ships.”',
     'MARINA is waiting for this in the/LIGHTHOUSE. I will send it up now./Go and see her light the lamp!|On stormy nights I hear something/sing, far out below the waves.|It is not the wind./I know the wind.',
     extra='unlocklore LORE_SEA_GUARDIAN\nplayfanfare MUS_OBTAIN_ITEM\nmessage TideQuest_Text_LorePage\nwaitmessage\nwaitfanfare')
text(TOWN, 'LorePage', 'The QUEST BOOK has a new page/under “Lore”!')
script(TOWN, 'LensCount', 'setvar VAR_0x8009, 0\n' + '\n'.join('call_if_unset FLAG_TIDE_LENS_%s, %sAddOne' % (k, Q) for k in ('SHORE', 'COVE', 'WOODS')) + '\nreturn')
script(TOWN, 'LensFound', """playfanfare MUS_OBTAIN_ITEM
    message TideQuest_Text_LensGot
    waitmessage
    waitfanfare
    removeobject VAR_LAST_TALKED
    call TideQuest_EventScript_LensCount
    getqueststate QUEST_LIGHTHOUSE_KEEPER
    goto_if_eq VAR_RESULT, QUEST_STATE_HIDDEN, TideQuest_EventScript_LensWhose
    goto_if_ne VAR_0x8009, 0, TideQuest_EventScript_LensEnd
    questready QUEST_LIGHTHOUSE_KEEPER
    msgbox TideQuest_Text_LensAll
    release
    end""")
script(TOWN, 'LensWhose', 'msgbox TideQuest_Text_LensWhose\nrelease\nend')
script(TOWN, 'LensEnd', 'closemessage\nrelease\nend')
text(TOWN, 'LensGot', '{PLAYER} found a piece of thick,/curved glass!')
text(TOWN, 'LensWhose', 'It must be from a very big lamp./Does somebody in TIDEMARK miss it?')
text(TOWN, 'LensAll', 'All 3 pieces of the lens! Bring/them to the old man in TIDEMARK.')
for m, k in ((ROUTE, 'LensCove'), (POINT, 'LensShore')): script(m, k, 'lock\ngoto %sLensFound' % Q)
script(WOODS, 'Murkrow', """lock
    faceplayer
    playmoncry SPECIES_MURKROW, CRY_MODE_NORMAL
    msgbox TideQuest_Text_Murkrow
    waitmoncry
    closemessage
    playse SE_FALL
    removeobject VAR_LAST_TALKED
    goto TideQuest_EventScript_LensFound""")
text(WOODS, 'Murkrow', 'MURKROW sits on something shiny.|{PLAYER} asks for it, politely.|MURKROW is so surprised that it/drops it and flies away!')


# ================================================================ files
def mjson(m): return 'data/maps/%s/map.json' % m
def sinc(m): return 'data/maps/%s/scripts.inc' % m
def read(p): return open(p, encoding='utf-8').read()
def ours(o): return str(o.get('script', '')).startswith(Q)

def clean_script(t):
    t = re.sub(r'\n*' + re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '\n', t, flags=re.S)
    return ''.join(l for l in t.splitlines(True) if not l.rstrip('\n').endswith(TAG)).rstrip('\n') + '\n'

def add_hooks(m, t, bad):
    L = t.split('\n')
    for mm, label, after, add in HOOKS:
        if mm != m: continue
        at = [i for i, l in enumerate(L) if re.match(re.escape(label) + r'::?(\s|$)', l)]
        if len(at) != 1: bad.append('%s: no script %s' % (m, label)); continue
        i = at[0]
        if after:
            i += 1
            while i < len(L) and not L[i].strip().startswith(after) and not re.match(r'\w+:', L[i]): i += 1
            if i >= len(L) or not L[i].strip().startswith(after): bad.append('%s: %s has no line "%s"' % (m, label, after)); continue
        L.insert(i + 1, '\t' + add + TAG)
    return '\n'.join(L)

def block(m): return '\n%s\n%s\n%s\n' % (START, '\n'.join(SCRIPTS[m]), END)


# ================================================================ finding a free tile
MB = {}
class Land:
    """The four outdoor maps joined together, with everything that stands on them."""
    def __init__(self, maps):
        en = re.findall(r'^\s+(MB_\w+),', read('include/constants/metatile_behaviors.h'), re.M)
        MB.update({n: i for i, n in enumerate(en)})
        lay = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if l.get('id')}
        self.maps, self.col, self.lvl, self.beh = maps, {}, {}, {}
        for m in OUTDOOR:
            l = lay[maps[m]['layout']]; w, h = l['width'], l['height']
            b = np.fromfile(l['blockdata_filepath'], '<u2').reshape(h, w).astype(int)
            att = np.concatenate([np.resize(self.attr(l['primary_tileset']), 640), self.attr(l['secondary_tileset'])])
            self.col[m], self.lvl[m], self.beh[m] = b >> 10 & 3, b >> 12, att[np.minimum(b & 0x3ff, len(att) - 1)] & 0x1ff
        self.jump = {MB['MB_JUMP_SOUTH']: (0, 1), MB['MB_JUMP_NORTH']: (0, -1), MB['MB_JUMP_EAST']: (1, 0), MB['MB_JUMP_WEST']: (-1, 0)}
        self.solid = {(m, o['x'], o['y']) for m in OUTDOOR for o in maps[m]['object_events']}     # trees, rocks and items count as walls
        self.doors = {(m, v['x'], v['y']) for m in OUTDOOR for v in maps[m]['warp_events']}
        ids = {maps[m]['id']: m for m in OUTDOOR}
        self.conn = {m: {c['direction']: (ids[c['map']], int(c['offset'])) for c in maps[m]['connections'] or [] if c['map'] in ids} for m in OUTDOOR}

    @staticmethod
    def attr(ts):
        r = re.search(r'gMetatileAttributes_%s\[\] = INCBIN_U(?:16|32)\("([^"]+)"' % ts.replace('gTileset_', ''), read('src/data/tilesets/metatiles.h'))
        h = re.search(r'%s =\s*\{(.*?)\};' % ts, read('src/data/tilesets/headers.h'), re.S)[1]
        name = re.search(r'\.metatileAttributes = (\w+)', h)[1]
        r = re.search(re.escape(name) + r'\[\] = INCBIN_U(?:16|32)\("([^"]+)"', read('src/data/tilesets/metatiles.h'))
        return np.fromfile(r[1], '<u4').astype(int)

    def at(self, m, x, y):
        """Follow a map connection when (x, y) is off the map."""
        h, w = self.col[m].shape
        d = 'up' if y < 0 else 'down' if y >= h else 'left' if x < 0 else 'right' if x >= w else None
        if d is None: return m, x, y
        if d not in self.conn[m]: return None
        n, off = self.conn[m][d]; H, W = self.col[n].shape
        q = (n, x - off, H - 1) if d == 'up' else (n, x - off, 0) if d == 'down' else (n, W - 1, y - off) if d == 'left' else (n, 0, y - off)
        return q if 0 <= q[1] < W and 0 <= q[2] < H else None

    def steps(self, q, wall=()):
        m, x, y, e = q
        for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            p = self.at(m, x + i, y + j)
            if p is None: continue
            M, X, Y = p
            if self.jump.get(int(self.beh[M][Y][X])) == (i, j):
                p = self.at(M, X + i, Y + j)
                if p and not self.col[p[0]][p[2]][p[1]] and p not in self.solid and p not in wall: yield (*p, int(self.lvl[p[0]][p[2]][p[1]]) or e)
                continue
            t = int(self.lvl[M][Y][X])
            if self.col[M][Y][X] or p in self.solid or p in wall or p in self.doors or t == 1: continue           # level 1 = water
            if e and t not in (0, 15) and t != e: continue
            yield (*p, e if t == 15 else t)

    def reach(self, start, wall=()):
        seen, todo = {start}, [start]
        while todo:
            for p in self.steps(todo.pop(), wall):
                if p not in seen: seen.add(p); todo.append(p)
        return seen

    def explore(self, wall=()):
        """All tiles you can walk to from your front door AND walk home from."""
        v = self.maps[TOWN]['warp_events'][0]
        s = (TOWN, v['x'], v['y'] + 1, int(self.lvl[TOWN][v['y'] + 1][v['x']]))
        go = self.reach(s, wall)
        back = {}
        for q in go:
            for p in self.steps(q, wall): back.setdefault(p, []).append(q)
        home, todo = {s}, [s]
        while todo:
            for p in back.get(todo.pop(), ()):
                if p not in home: home.add(p); todo.append(p)
        return {q[:3] for q in home}


def find(land, m, want, taken, open_):
    """Nearest good tile to 'want'; taken = things already standing somewhere on map m."""
    h, w = land.col[m].shape
    j = land.maps[m]
    trig = {(c['x'], c['y']) for c in j['coord_events']}
    signs = [(s['x'], s['y']) for s in j['bg_events']]
    sight = set()
    for o in j['object_events']:
        if o['trainer_type'] != 'TRAINER_TYPE_NONE':
            n = int(o['trainer_sight_or_berry_tree_id']) + 1
            sight |= {(o['x'] + i * a, o['y'] + k * a) for a in range(n + 1) for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    good = lambda x, y: 0 <= x < w and 0 <= y < h and (m, x, y) in open_
    for d, x, y in sorted((abs(x - want[0]) + abs(y - want[1]), x, y) for y in range(1, h - 1) for x in range(1, w - 1)):
        if d > FAR: return None
        if not good(x, y) or land.beh[m][y][x] not in (MB['MB_NORMAL'], MB['MB_SAND']) or land.lvl[m][y][x] in (0, 1, 15): continue
        if (x, y) in trig or (x, y) in sight: continue
        if any(max(abs(x - a) - rx, abs(y - b) - ry) < 2 for a, b, rx, ry in taken): continue
        if any(max(abs(x - a), abs(y - b)) < 2 for a, b in signs): continue
        if any(abs(x - v['x']) < 2 and -1 <= y - v['y'] <= 3 for v in j['warp_events']): continue
        # the free tiles around it must stay connected without it, so it never closes a path
        ring = {(x + i, y + k) for i in (-1, 0, 1) for k in (-1, 0, 1) if (i or k) and good(x + i, y + k)}
        side = [q for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in ring]
        if not side: continue
        seen, todo = {side[0]}, [side[0]]
        while todo:
            a, b = todo.pop()
            for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if q in ring and q not in seen: seen.add(q); todo.append(q)
        if all(q in seen for q in side): return x, y
    return None


def crowd(j):
    """Most people that can be on the screen at the same time (the game can show 15 besides the player)."""
    o = [(a['x'], a['y']) for a in j['object_events']]
    return max(sum(x - 2 <= a <= x + 16 and y - 2 <= b <= y + 15 for a, b in o) for x in {a for a, _ in o} | {a - 14 for a, _ in o} for y in {b for _, b in o} | {b - 13 for _, b in o})


def place(maps):
    """Adds our people to maps (in memory). Returns a list of problems."""
    bad = []
    for m in OUTDOOR: maps[m]['object_events'] = [o for o in maps[m]['object_events'] if not ours(o)]
    for m, fl in PYUKU_FLAGS.items():
        p = [o for o in maps[m]['object_events'] if o['script'] == m + '_EventScript_Pyukumuku']
        if len(p) != len(fl): bad.append('%s has %d stranded Pyukumuku, the quest needs %d' % (m, len(p), len(fl))); continue
        for o, f in zip(p, fl): o['flag'] = f
    for m, label, _, _ in HOOKS:
        if m in OUTDOOR and not any(o['script'] == label for o in maps[m]['object_events']): bad.append('%s: nobody uses %s any more' % (m, label))
    if bad: return bad
    land = Land(maps)
    open_ = land.explore()
    for m, label, _, _ in HOOKS:
        for o in maps[m]['object_events'] if m in OUTDOOR else []:
            if o['script'] == label and not any((m, o['x'] + i, o['y'] + k) in open_ for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                bad.append('%s: you cannot walk to %s at (%d, %d)' % (m, label, o['x'], o['y']))
    new = []
    for m, label, gfx, want, move, flag in PLACES:
        taken = [(o['x'], o['y'], int(o['movement_range_x']) if 'WANDER' in o['movement_type'] else 0, int(o['movement_range_y']) if 'WANDER' in o['movement_type'] else 0)
                 for o in maps[m]['object_events']]
        p = find(land, m, want, taken, open_)
        if p is None: bad.append('%s: no free tile you can walk to within %d steps of %s for %s. Pick a new spot in PLACES.' % (m, FAR, want, label)); continue
        maps[m]['object_events'].append(obj(gfx, p[0], p[1], Q + label, move, flag=flag, elevation=int(land.lvl[m][p[1]][p[0]])))
        land.solid.add((m, *p)); new.append((m, *p)); open_ -= {(m, *p)}
        print('  %-15s %-13s at (%d, %d)' % (m, label, *p))
    after = land.explore()
    lost = {q for q in open_ - after}
    if lost: bad.append('the new people close off %d tiles, for example %s' % (len(lost), sorted(lost)[:3]))
    for q in new:
        if not any((q[0], q[1] + i, q[2] + k) in after for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))): bad.append('cannot stand next to %s' % (q,))
    for m in OUTDOOR:
        if crowd(maps[m]) > 14: bad.append('%s: %d people on one screen, the game can show 15' % (m, crowd(maps[m])))
        if len(maps[m]['object_events']) > 64: bad.append('%s: more than 64 people' % m)
    return bad


# ================================================================ checks
def check():
    bad = []
    names = set()
    for p in glob.glob('include/constants/*.h'): names |= set(re.findall(r'^\s*(?:#define\s+)?([A-Z][A-Z0-9]*_\w+)', read(p), re.M))
    everything = ''.join(read(sinc(m)) if os.path.exists(sinc(m)) else '' for m in [*OUTDOOR, SHELL, HOUSE, GYM, HOME])
    labels = re.findall(r'^(\w+)::?', everything, re.M)
    for l in {l for l in labels if l.startswith('TideQuest_') and labels.count(l) > 1}: bad.append('label %s is there twice' % l)
    for m, bl in SCRIPTS.items():
        t = read(sinc(m))
        if block(m).strip() not in t: bad.append('%s: the block with the quest scripts is missing or old' % m); continue
        for r in re.finditer(r'(TideQuest_Text_\w+):\n((?:\t\.string "[^\n]*"\n?)+)', block(m)):
            s = ''.join(re.findall(r'\.string "(.*)"', r[2]))
            for l in re.split(r'\\[nlp]', s.rstrip('$')):
                if len(l.replace('{PLAYER}', 'PLAYERX').replace('{STR_VAR_1}', '0')) > 34: bad.append('%s: line too long: %s' % (r[1], l))
            for w in ('RED', 'BLUE', 'OAK', 'KANTO'):
                if re.search(r'\b%s\b' % w, s): bad.append('%s says %s' % (r[1], w))
        code = re.sub(r'"[^"\n]*"', '', block(m))
        for n in set(re.findall(r'\bTideQuest_\w+|\bTidemark\w+_(?:Text|EventScript)_\w+', code)):
            if n not in labels: bad.append('%s: nothing is called %s' % (m, n))
        for n in set(re.findall(r'\b(?:FLAG|ITEM|SPECIES|QUEST|LORE|TRAINER|MUS|SE|VAR)_\w+', code)):
            if n not in names: bad.append('%s: %s is not defined' % (m, n))
    for n in set(re.findall(r'TideQuest_Text_\w+(?=:)', everything)):
        if len(re.findall(n + r'\b', everything)) < 2: bad.append('%s is never shown' % n)
    for m, label, after, add in HOOKS:
        if '\t' + add + TAG not in read(sinc(m)): bad.append('%s: hook "%s" is missing' % (m, add))
    use = {}
    for p in glob.glob('data/maps/*/map.json'):
        d = p.split('/')[2]
        if '_Frlg' in d: continue
        j = json.load(open(p))
        for o in (j.get('object_events') or []) + (j.get('bg_events') or []): use.setdefault(str(o.get('flag')), []).append(d)
    for f in [f for l in PYUKU_FLAGS.values() for f in l] + [p[5] for p in PLACES if p[5] != '0']:
        if len(use.get(f, [])) != 1: bad.append('%s is used by %s' % (f, use.get(f, 'nobody')))
        if f not in names: bad.append('%s is not defined' % f)
    for m, label, gfx, *_ in PLACES:
        n = [o for o in json.load(open(mjson(m)))['object_events'] if o['script'] == Q + label]
        if len(n) != 1: bad.append('%s: %d times on the map: %s' % (m, len(n), label))
        g = re.sub(r'OBJ_EVENT_GFX_SPECIES\((\w+)\)', r'SPECIES_\1', gfx)
        if g not in names: bad.append('%s is not defined' % g)
    return bad


def main():
    remove = '--remove' in sys.argv
    if '--check' not in sys.argv:
        files = {}
        maps = {m: json.load(open(mjson(m), encoding='utf-8')) for m in OUTDOOR}
        for m in [*OUTDOOR, SHELL, HOUSE, GYM, HOME]:
            if not os.path.exists(sinc(m)): stop('no file ' + sinc(m))
        bad = []
        if remove:
            for m in OUTDOOR:
                maps[m]['object_events'] = [o for o in maps[m]['object_events'] if not ours(o)]
                for o in maps[m]['object_events']:
                    if o['flag'] in sum(PYUKU_FLAGS.values(), []): o['flag'] = '0'
        else: bad = place(maps)
        for m in [*OUTDOOR, SHELL, HOUSE, GYM, HOME]:
            t = clean_script(read(sinc(m)))
            files[sinc(m)] = t if remove else add_hooks(m, t, bad).rstrip('\n') + '\n' + block(m)
        if bad: stop(*bad)
        for m in OUTDOOR: files[mjson(m)] = json.dumps(maps[m], indent=2) + '\n'
        for p, t in files.items():
            if read(p) != t: open(p, 'w', encoding='utf-8').write(t); print('wrote', p)
        if remove: return
        for tid, team in PARTIES: shmap.set_party(tid, team)
    bad = check()
    print('tide_quests:', 'all good' if not bad else '%d PROBLEMS' % len(bad))
    for b in bad: print('  !', b)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
