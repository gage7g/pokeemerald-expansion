"""Builds the seven gym rooms (gyms 1-7) in the Gen 4/5 look: tiles, layouts, people, puzzle scripts. Run from the repo root, as often as you like:

    python3 dev_scripts/gen4/gyms.py                 build all, then check
    python3 dev_scripts/gen4/gyms.py check           only check what is on disk
    python3 dev_scripts/gen4/gyms.py pictures DIR    pictures of the rooms from the game files

Rooms: gymroom1.py .. gymroom7.py (floor plan + painting). gymkit.py cuts the pictures into tiles, gymart.py holds surfaces and props.
Needs the Ikarus pack like the other gen4 scripts (IKARUS_DIR, default /tmp/ikarus).
In scripts.inc only two things are ours: the MAP_SCRIPT_ON_LOAD line and the block between the two '--- gym room' marks."""
import hashlib, json, os, re, struct, sys
from collections import defaultdict
sys.path[:0] = ['dev_scripts/gen4', 'dev_scripts/maps']
import numpy as np
import shmap, maptool
import gymkit as K

A, Z = '@ --- gym room (dev_scripts/gen4/gyms.py) ---', '@ --- end of gym room ---'
VARS = [1, 2, 4, 5, 6, 7, 8]                       # VAR_TEMP numbers for the parts of a puzzle (they empty themselves when you leave)
FACE = {'D': 'MOVEMENT_TYPE_FACE_DOWN', 'U': 'MOVEMENT_TYPE_FACE_UP', 'L': 'MOVEMENT_TYPE_FACE_LEFT', 'R': 'MOVEMENT_TYPE_FACE_RIGHT'}
DIRS = {'D': (0, 1), 'U': (0, -1), 'L': (-1, 0), 'R': (1, 0)}

# people: script name after _EventScript_ -> (x, y, facing, how far a trainer sees)
GYMS = [
    dict(map='TidemarkTown_Gym', ts='GymTidemark', room=1, leader='Brooks', badge=1, town='TIDEMARK', who='BROOKS', mat=(10, 26), statues=((7, 25), (15, 25)),
         at={'Brooks': (11, 5, 'D'), 'GymGuy': (9, 24, 'D'), 'Luis': (9, 16, 'U', 1), 'Diana': (12, 11, 'L', 2)}),
    dict(map='DuskmurkTown_Gym', ts='GymDuskmurk', room=2, leader='Marley', badge=2, town='DUSKMURK', who='MARLEY', mat=(10, 26), statues=((8, 25), (14, 25)),
         at={'Marley': (11, 4, 'D'), 'GymGuy': (9, 25, 'D'), 'Tina': (4, 22, 'L', 1), 'Kay': (18, 14, 'R', 2), 'Bridget': (10, 8, 'R', 2)}),
    dict(map='GlaciaCity_Gym', ts='GymGlacia', room=3, leader='Gideon', badge=3, town='GLACIA', who='GIDEON', mat=(11, 25), statues=((9, 25), (15, 25)),
         at={'Gideon': (12, 12, 'D'), 'GymGuy': (10, 24, 'D'), 'Tamia': (5, 8, 'R', 2), 'Franklin': (19, 12, 'L', 2), 'Lori': (13, 14, 'L', 3)}),
    dict(map='DuneScar_Gym', ts='GymDuneScar', room=4, leader='Apollo', badge=4, town='DUNE SCAR', who='APOLLO', mat=(10, 26), statues=((9, 24), (13, 24)),
         at={'Apollo': (11, 5, 'D'), 'GymGuy': (8, 25, 'D'), 'Wayne': (3, 19, 'R', 3), 'Baily': (19, 15, 'L', 3), 'Quinn': (16, 10, 'L', 3)}),
    dict(map='LumaraCity_Gym', ts='GymLumara', room=5, leader='Leader', badge=5, town='LUMARA', who='ROYCE', mat=(11, 25), statues=((10, 24), (14, 24)),
         at={'Leader': (12, 5, 'D'), 'GymGuy': (9, 25, 'D'), 'Dalton': (12, 12, 'D', 2), 'Braxton': (12, 15, 'D', 2)}),
    dict(map='CloudRidge_Gym', ts='GymCloudRidge', room=6, leader='Leader', badge=6, town='CLOUD RIDGE', who='TOBIAS', mat=(10, 28), statues=((9, 26), (13, 26)),
         at={'Leader': (11, 5, 'D'), 'GymGuy': (9, 24, 'D'), 'Luke': (7, 11, 'D', 2), 'Preston': (18, 9, 'D', 2)}),
    dict(map='Drakeshire_Gym', ts='GymDrakeshire', room=7, leader='Leader', badge=7, town='DRAKESHIRE', who='VENESSA', mat=(11, 26), statues=((10, 25), (14, 25)),
         at={'Leader': (12, 5, 'D'), 'GymGuy': (9, 25, 'D'), 'Phil': (2, 19, 'R', 3), 'Edgar': (22, 19, 'L', 3)}),
]
s_ = shmap.s_


def text(p, name, t): return '%s_Text_%s:\n%s\n' % (p, name, s_(t))


# =================================================================================================== puzzles
# puzzle(): signs [(x, y, script)], script text, and act(sign script, state) -> new state for the checker
class Puzzle:
    signs, parts, start = (), (), {}
    def script(self, p, v): return ''
    def tiles(self, st): return st                                   # puzzle state -> how the parts of the picture stand
    def act(self, name, st): return st


class Rafts(Puzzle):
    signs = ((7, 22, 'Crank1'), (17, 14, 'Crank2'))
    start = {'raft1': 0, 'raft2': 0}
    def act(self, n, st):
        if n == 'Crank1': return {**st, 'raft1': 1 - st['raft1']}
        if n == 'Crank2': return {**st, 'raft2': 1 - st['raft2']}
        return st
    def script(self, p, v):
        o = ''
        for i, a, b in ((1, 'The big raft floats to the east/bank!', 'The big raft floats to the west/bank!'), (2, 'Out on the water, the small raft/swings over to the pier!', 'The small raft comes back to this/side of the water.')):
            o += '''%(p)s_EventScript_Crank%(i)d::
	lockall
	playse SE_PIN
	goto_if_eq %(v)s, 1, %(p)s_EventScript_Crank%(i)dBack
	msgbox %(p)s_Text_Crank%(i)dOut, MSGBOX_DEFAULT
	closemessage
	setvar %(v)s, 1
	call %(p)s_EventScript_Set_raft%(i)d_1
	goto %(p)s_EventScript_RaftMoved
	end

%(p)s_EventScript_Crank%(i)dBack::
	msgbox %(p)s_Text_Crank%(i)dBack, MSGBOX_DEFAULT
	closemessage
	setvar %(v)s, 0
	call %(p)s_EventScript_Set_raft%(i)d_0
	goto %(p)s_EventScript_RaftMoved
	end

''' % dict(p=p, i=i, v=v['raft%d' % i]) + text(p, 'Crank%dOut' % i, 'You turn the wheel…|' + a) + '\n' + text(p, 'Crank%dBack' % i, 'You turn the wheel…|' + b) + '\n'
        return o + '''%(p)s_EventScript_RaftMoved::
	special DrawWholeMapView
	playse SE_PUDDLE
	waitse
	releaseall
	end
''' % dict(p=p)


class Lamps(Puzzle):
    signs = ((11, 17, 'Lamp1'), (4, 8, 'Lamp2'), (18, 8, 'Lamp3'))
    start = {'lamp1': 0, 'lamp2': 0, 'lamp3': 0}
    def act(self, n, st): return {**st, 'lamp' + n[-1]: 1} if n.startswith('Lamp') else st
    def script(self, p, v):
        o = ''
        for i, t in ((1, 'on the west side'), (2, 'on the east side'), (3, 'on the sand path')):
            o += '''%(p)s_EventScript_Lamp%(i)d::
	lockall
	goto_if_eq %(v)s, 1, %(p)s_EventScript_LampLit
	msgbox %(p)s_Text_LampDark, MSGBOX_DEFAULT
	closemessage
	setvar %(v)s, 1
	call %(p)s_EventScript_Set_lamp%(i)d_1
	special DrawWholeMapView
	playse SE_M_FLAME_WHEEL
	waitse
	msgbox %(p)s_Text_Lamp%(i)d, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

''' % dict(p=p, i=i, v=v['lamp%d' % i]) + text(p, 'Lamp%d' % i, 'Warm light spreads.|The brambles %s/shrink back!' % t) + '\n'
        return o + '''%(p)s_EventScript_LampLit::
	msgbox %(p)s_Text_LampLit, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

''' % dict(p=p) + text(p, 'LampDark', 'A cold garden lantern.|You light the wick…') + '\n' + text(p, 'LampLit', 'The lantern burns quietly.')


class Reels(Puzzle):
    """each console turns its own reel; three bolts cut the current"""
    signs = ((21, 15, 'Reel1'), (3, 12, 'Reel2'), (21, 9, 'Reel3'), (10, 8, 'Coil'), (14, 8, 'Coil'), (11, 8, 'Coil'), (12, 8, 'Coil'), (13, 8, 'Coil'))
    start = {'reel1': 0, 'reel2': 0, 'reel3': 0, 'gate': 0}
    def act(self, n, st):
        if not n.startswith('Reel') or st['gate']: return st
        st = {**st, 'reel' + n[-1]: (st['reel' + n[-1]] + 1) % 3}
        if all(st['reel%d' % i] == 2 for i in (1, 2, 3)): st['gate'] = 1
        return st
    def script(self, p, v):
        o = ''; side = {1: 'left', 2: 'middle', 3: 'right'}
        for i in (1, 2, 3):
            d = dict(p=p, i=i, v=v['reel%d' % i], g=v['gate'])
            o += '''%(p)s_EventScript_Reel%(i)d::
	lockall
	goto_if_eq %(g)s, 1, %(p)s_EventScript_ReelsLocked
	msgbox %(p)s_Text_Reel%(i)d, MSGBOX_DEFAULT
	closemessage
	playse SE_CLICK
	addvar %(v)s, 1
	goto_if_eq %(v)s, 1, %(p)s_EventScript_Reel%(i)dCoin
	goto_if_eq %(v)s, 2, %(p)s_EventScript_Reel%(i)dBolt
	setvar %(v)s, 0
	call %(p)s_EventScript_Set_reel%(i)d_0
	special DrawWholeMapView
	msgbox %(p)s_Text_Star, MSGBOX_DEFAULT
	goto %(p)s_EventScript_ReelDone
	end

%(p)s_EventScript_Reel%(i)dCoin::
	call %(p)s_EventScript_Set_reel%(i)d_1
	special DrawWholeMapView
	msgbox %(p)s_Text_Coin, MSGBOX_DEFAULT
	goto %(p)s_EventScript_ReelDone
	end

%(p)s_EventScript_Reel%(i)dBolt::
	call %(p)s_EventScript_Set_reel%(i)d_2
	special DrawWholeMapView
	msgbox %(p)s_Text_Bolt, MSGBOX_DEFAULT
	goto %(p)s_EventScript_ReelDone
	end

''' % d + text(p, 'Reel%d' % i, 'This console turns the %s/reel above the stage.|You pull the lever…' % side[i]) + '\n'
        return o + '''%(p)s_EventScript_ReelDone::
	goto_if_ne %(a)s, 2, %(p)s_EventScript_ReelEnd
	goto_if_ne %(b)s, 2, %(p)s_EventScript_ReelEnd
	goto_if_ne %(c)s, 2, %(p)s_EventScript_ReelEnd
	closemessage
	setvar %(g)s, 1
	call %(p)s_EventScript_Set_gate_1
	special DrawWholeMapView
	playse SE_SUCCESS
	waitse
	msgbox %(p)s_Text_Jackpot, MSGBOX_DEFAULT
%(p)s_EventScript_ReelEnd::
	closemessage
	releaseall
	end

%(p)s_EventScript_ReelsLocked::
	msgbox %(p)s_Text_ReelsLocked, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

%(p)s_EventScript_Coil::
	goto_if_eq %(g)s, 1, %(p)s_EventScript_CoilOff
	msgbox %(p)s_Text_Coil, MSGBOX_SIGN
	end

%(p)s_EventScript_CoilOff::
	msgbox %(p)s_Text_CoilOff, MSGBOX_SIGN
	end

''' % dict(p=p, a=v['reel1'], b=v['reel2'], c=v['reel3'], g=v['gate']) + '\n'.join(text(p, n, t) for n, t in (
            ('Star', 'The reel stops on a STAR.'), ('Coin', 'The reel stops on a COIN.'), ('Bolt', 'The reel stops on a BOLT!'),
            ('Jackpot', 'BOLT, BOLT, BOLT!|The current at the stage steps/is off!'), ('ReelsLocked', 'Three BOLTS! The reels are/locked in place.'),
            ('Coil', 'Zzzt! The current blocks the way/to the stage.|A plate says: “Three BOLTS cut/the power.”'), ('CoilOff', 'The big coil is quiet now.')))


class Gong(Puzzle):
    signs = ((15, 9, 'Gong'), (16, 9, 'Gong'))
    start = {'gong': 0}
    def act(self, n, st): return {'gong': 1} if n == 'Gong' else st
    def script(self, p, v): return '''%(p)s_EventScript_Gong::
	lockall
	goto_if_eq %(v)s, 1, %(p)s_EventScript_GongAgain
	msgbox %(p)s_Text_Gong, MSGBOX_DEFAULT
	closemessage
	playse SE_M_HEAL_BELL
	waitse
	setvar %(v)s, 1
	call %(p)s_EventScript_Set_gong_1
	special DrawWholeMapView
	msgbox %(p)s_Text_GongRing, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

%(p)s_EventScript_GongAgain::
	msgbox %(p)s_Text_GongAgain, MSGBOX_DEFAULT
	closemessage
	releaseall
	end

''' % dict(p=p, v=v['gong']) + '\n'.join(text(p, n, t) for n, t in (('Gong', 'A bronze gong.|You strike it once…'), ('GongRing', 'The sound rolls over the clouds.|Below, four stones rise from the/mist and hang in the air!'), ('GongAgain', 'The gong still hums. The stones/are floating below.')))


COLOURS = {1: 'RED', 2: 'BLUE', 3: 'GREEN'}


class Orbs(Puzzle):
    """hand: orb you carry (0 none); orb1-3: 0 on its stand, 1 taken; head1-3: 1 orb in place"""
    signs = ((3, 18, 'Orb1'), (21, 18, 'Orb2'), (12, 20, 'Orb3')) + tuple((x + i, y, 'Head%d' % k) for k, (x, y) in {1: (18, 11), 2: (6, 11), 3: (12, 14)}.items() for i in (-1, 0, 1)) + tuple((x, 9, 'Claws') for x in (11, 12, 13))
    start = {'hand': 0, **{'%s%d' % (a, k): 0 for a in ('orb', 'head') for k in (1, 2, 3)}, 'gate': 0}
    parts = ('hand',)
    def act(self, n, st):
        k = int(n[-1]) if n[-1].isdigit() else 0; st = dict(st)
        if n.startswith('Orb'):
            if st['orb%d' % k] == 0 and st['hand'] == 0: st['orb%d' % k], st['hand'] = 1, k
            elif st['hand'] == k: st['orb%d' % k], st['hand'] = 0, 0
        if n.startswith('Head') and st['hand'] == k:
            st['head%d' % k], st['hand'] = 1, 0
            if all(st['head%d' % i] for i in (1, 2, 3)): st['gate'] = 1
        return st
    def script(self, p, v):
        o = ''; h = v['hand']
        for k, c in COLOURS.items():
            o += '''%(p)s_EventScript_Orb%(k)d::
	lockall
	goto_if_eq %(h)s, %(k)d, %(p)s_EventScript_Orb%(k)dReturn
	goto_if_eq %(o)s, 1, %(p)s_EventScript_StandEmpty
	goto_if_ne %(h)s, 0, %(p)s_EventScript_HandsFull
	setvar %(o)s, 1
	setvar %(h)s, %(k)d
	call %(p)s_EventScript_Set_orb%(k)d_1
	special DrawWholeMapView
	playse SE_PIN
	msgbox %(p)s_Text_Orb%(k)dTake, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

%(p)s_EventScript_Orb%(k)dReturn::
	setvar %(o)s, 0
	setvar %(h)s, 0
	call %(p)s_EventScript_Set_orb%(k)d_0
	special DrawWholeMapView
	msgbox %(p)s_Text_Orb%(k)dReturn, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

%(p)s_EventScript_Head%(k)d::
	lockall
	goto_if_eq %(d)s, 1, %(p)s_EventScript_HeadFull
	goto_if_eq %(h)s, 0, %(p)s_EventScript_Head%(k)dLook
	goto_if_ne %(h)s, %(k)d, %(p)s_EventScript_HeadWrong
	setvar %(d)s, 1
	setvar %(h)s, 0
	call %(p)s_EventScript_Set_head%(k)d_1
	special DrawWholeMapView
	playse SE_UNLOCK
	msgbox %(p)s_Text_Head%(k)dSet, MSGBOX_DEFAULT
	goto %(p)s_EventScript_HeadsCheck
	end

%(p)s_EventScript_Head%(k)dLook::
	msgbox %(p)s_Text_Head%(k)dLook, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

''' % dict(p=p, k=k, h=h, o=v['orb%d' % k], d=v['head%d' % k]) + '\n'.join((
                text(p, 'Orb%dTake' % k, 'You lift the %s ORB from its/stand. It is warm.|You can carry one at a time.' % c), text(p, 'Orb%dReturn' % k, 'You put the %s ORB back.' % c),
                text(p, 'Head%dSet' % k, 'You lay the %s ORB between/the stone jaws. The eyes light up!' % c), text(p, 'Head%dLook' % k, 'A stone dragon with open jaws.|A %s plate shines below it.' % c))) + '\n'
        return o + '''%(p)s_EventScript_HeadsCheck::
	goto_if_ne %(a)s, 1, %(p)s_EventScript_OrbEnd
	goto_if_ne %(b)s, 1, %(p)s_EventScript_OrbEnd
	goto_if_ne %(c)s, 1, %(p)s_EventScript_OrbEnd
	closemessage
	setvar %(g)s, 1
	call %(p)s_EventScript_Set_gate_1
	special DrawWholeMapView
	playse SE_TRUCK_DOOR
	waitse
	msgbox %(p)s_Text_ClawsOpen, MSGBOX_DEFAULT
%(p)s_EventScript_OrbEnd::
	closemessage
	releaseall
	end

%(p)s_EventScript_StandEmpty::
	msgbox %(p)s_Text_StandEmpty, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

%(p)s_EventScript_HandsFull::
	msgbox %(p)s_Text_HandsFull, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

%(p)s_EventScript_HeadFull::
	msgbox %(p)s_Text_HeadFull, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

%(p)s_EventScript_HeadWrong::
	msgbox %(p)s_Text_HeadWrong, MSGBOX_DEFAULT
	goto %(p)s_EventScript_OrbEnd
	end

%(p)s_EventScript_Claws::
	goto_if_eq %(g)s, 1, %(p)s_EventScript_ClawsDown
	msgbox %(p)s_Text_Claws, MSGBOX_SIGN
%(p)s_EventScript_ClawsDown::
	end

''' % dict(p=p, a=v['head1'], b=v['head2'], c=v['head3'], g=v['gate']) + '\n'.join(text(p, n, t) for n, t in (
            ('ClawsOpen', 'The floor shakes…|The stone claws sink into the/ground. The way is open!'), ('StandEmpty', 'The golden stand is empty.'),
            ('HandsFull', 'You already carry an ORB.|You can carry one at a time.'), ('HeadFull', 'The dragon guards its ORB./Its eyes glow softly.'),
            ('HeadWrong', 'The stone jaws do not take it.|The colour does not match the/plate below.'), ('Claws', 'Stone claws bar the way.|Words are cut into the floor:/“Give each dragon its own ORB.”')))


PUZZLES = {1: Rafts(), 2: Lamps(), 3: Puzzle(), 4: Puzzle(), 5: Reels(), 6: Gong(), 7: Orbs()}


# =================================================================================================== build
def rooms():
    import importlib
    for g in GYMS:
        m = importlib.import_module('gymroom%d' % g['room']); r = K.Room(g['map'], g['ts'], m.W, m.H, m.draw, getattr(m, 'PARTS', {})); t = K.TileSet(r); print(t.stats, flush=True)
        yield g, r, t


def names(g):
    z = PUZZLES[g['room']]; return dict(zip([k for k in z.start], ('VAR_TEMP_%X' % i for i in VARS_FOR(z))))


def VARS_FOR(z): return VARS[:len(z.start)] if len(z.start) <= len(VARS) else VARS + [9, 10, 11][:len(z.start) - len(VARS)]


def split(t):
    """scripts.inc -> (everything that is not ours)"""
    if A in t:
        a, b = t.split(A, 1); b = b.split(Z, 1)[1] if Z in b else ''; t = a.rstrip('\n') + '\n' + b.lstrip('\n')
    return re.sub(r'\tmap_script MAP_SCRIPT_ON_LOAD, \w+_Gym_OnLoad\t@ gym room\n', '', t)


def write_scripts(g, r, t):
    p = g['map']; f = 'data/maps/%s/scripts.inc' % p; old = open(f).read(); base = split(old).rstrip('\n') + '\n'
    z = PUZZLES[g['room']]; v = names(g); out = []
    if r.parts:
        o = '%s_OnLoad:\n' % p
        for k, n in r.parts.items():
            for i in range(1, n): o += '\tcall_if_eq %s, %d, %s_EventScript_Set_%s_%d\n' % (v[k], i, p, k, i)
        out.append(o + '\tend\n')
        for k, n in r.parts.items():
            for i in range(n):
                o = '%s_EventScript_Set_%s_%d::\n' % (p, k, i)
                for x, y in r.change[k]: b = t.block({k: i}, x, y); o += '\tsetmetatile %d, %d, 0x%03X, %d\n' % (x, y, b & 0x3ff, b >> 10 & 1)
                out.append(o + '\treturn\n')
        out.append(z.script(p, v))
    if '%s_EventScript_Statue:' % p not in base:
        d = dict(p=p, n=g['badge'], t=g['town'], w=g['who'])
        out.append('''%(p)s_EventScript_Statue::
	goto_if_set FLAG_BADGE0%(n)d_GET, %(p)s_EventScript_StatueWon
	msgbox %(p)s_Text_Statue, MSGBOX_SIGN
	end

%(p)s_EventScript_StatueWon::
	msgbox %(p)s_Text_StatueWon, MSGBOX_SIGN
	end

%(p)s_Text_Statue:
	.string "%(t)s POKéMON GYM\\n"
	.string "LEADER: %(w)s$"

%(p)s_Text_StatueWon:
	.string "%(t)s POKéMON GYM\\n"
	.string "LEADER: %(w)s\\p"
	.string "WINNING TRAINERS: {PLAYER}$"
''' % d)
    if r.parts:
        h = '%s_MapScripts::\n' % p; assert h in base and 'MAP_SCRIPT_ON_LOAD' not in base, p
        base = base.replace(h, h + '\tmap_script MAP_SCRIPT_ON_LOAD, %s_OnLoad\t@ gym room\n' % p)
    new = base + ('\n' + A + '\n' + '\n'.join(x.rstrip('\n') + '\n' for x in out) + Z + '\n' if out else '')
    if new != old: open(f, 'w').write(new)


def write_map(g):
    p = g['map']; f = 'data/maps/%s/map.json' % p; m = json.load(open(f)); old = json.dumps(m); seen = set()
    for o in m['object_events']:
        n = o['script'].split('_EventScript_')[-1]
        if n in g['at']:
            a = g['at'][n]; o.update(x=a[0], y=a[1], elevation=3, movement_type=FACE[a[2]]); seen.add(n)
            if len(a) > 3: o['trainer_sight_or_berry_tree_id'] = str(a[3])
    assert seen == set(g['at']), (p, set(g['at']) ^ seen)
    assert len(m['warp_events']) == 3
    for i, w in enumerate(m['warp_events']): w.update(x=g['mat'][0] + i, y=g['mat'][1])
    ours = {p + '_EventScript_' + s[2] for s in PUZZLES[g['room']].signs} | {p + '_EventScript_Statue'}
    m['bg_events'] = [s for s in m['bg_events'] if s.get('script') not in ours]
    m['bg_events'] += [shmap.sign(x, y, p + '_EventScript_Statue') for x, y in g['statues']] + [shmap.sign(x, y, p + '_EventScript_' + n) for x, y, n in PUZZLES[g['room']].signs]
    if json.dumps(m) != old: shmap._dump(f, m)


def build(made):
    for g, r, t in made:
        t.write(); K.add_layout(json.load(open('data/maps/%s/map.json' % g['map']))['layout'], r.w, r.h, g['map'], 'gTileset_' + g['ts'], 'gTileset_%sTwo' % g['ts'])
        write_map(g); write_scripts(g, r, t)


# =================================================================================================== checks, from the files on disk
def check():
    bad = 0
    lay = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
    hdr, inc, gfx, met = (open(f).read() for f in ('src/data/tilesets/headers.h', 'include/tilesets.h', 'src/data/tilesets/graphics.h', 'src/data/tilesets/metatiles.h'))
    every = ''.join(open(os.path.join(d, f)).read() for d, _, fs in os.walk('data') for f in fs if f.endswith(('.inc', '.s')))
    maptool.TILESET_DIRS.clear()
    for g in GYMS:
        p = g['map']; err = []; m = json.load(open('data/maps/%s/map.json' % p)); l = lay[m['layout']]; z = PUZZLES[g['room']]; s = open('data/maps/%s/scripts.inc' % p).read()
        w, h = l['width'], l['height']; b = np.array(maptool.read_blocks(l))
        if (w + 15) * (h + 14) > 10240: err.append('map too big')
        P, S = maptool.Tileset(l['primary_tileset']), maptool.Tileset(l['secondary_tileset'])
        for T, nt, nm, k in ((P, 640, 640, l['primary_tileset']), (S, 384, 384, l['secondary_tileset'])):
            if T.ntiles > nt or len(T.metatiles) > nm or len(T.metatiles) != len(T.attrs): err.append('tile set too big ' + k)
            if any(e >> 12 > 12 for q in T.metatiles for e in q): err.append('palette above 12')
            for x, txt in (('const struct Tileset %s =' % k, hdr), ('extern const struct Tileset %s;' % k, inc), ('gTilesetTiles_%s[]' % k[9:], gfx), ('gTilesetPalettes_%s[]' % k[9:], gfx), ('gMetatiles_%s[]' % k[9:], met)):
                if txt.count(x) != 1: err.append('%s: %d times' % (x, txt.count(x)))
        att = lambda i: P.attrs[i] if i < 640 else S.attrs[i - 640]
        if int((b & 0x3ff).max()) >= 640 + len(S.metatiles): err.append('unknown metatile')
        for lab in set(re.findall(r'\b(%s_\w+)' % p, s)) | {o['script'] for o in m['object_events'] + m['bg_events']}:
            if len(re.findall(r'^%s::?' % lab, every, re.M)) != 1: err.append('label %s defined %d times' % (lab, len(re.findall(r'^%s::?' % lab, every, re.M))))
        for line in re.findall(r'\.string "(.*?)"', s):
            if len(re.sub(r'\\[nlp]|\$|\{PLAYER\}', '', line)) > 37: err.append('long line: ' + line)
        # tiles of every position of every part, read back from the script
        sets = {(k, int(i)): {(int(x), int(y)): (int(t, 16), int(c)) for x, y, t, c in re.findall(r'setmetatile (\d+), (\d+), (0x\w+), (\d)', body)}
                for k, i, body in re.findall(r'^%s_EventScript_Set_(\w+?)_(\d)::\n(.*?)\treturn' % p, s, re.M | re.S)}
        for (k, i), q in sets.items():
            if i == 0 and any(int(b[y, x]) & 0x7ff != t | c << 10 for (x, y), (t, c) in q.items()): err.append('%s 0 is not the starting picture' % k)
        def grid(st):
            c = b.copy()
            for k, i in st.items():
                for (x, y), (t, k2) in sets.get((k, i), {}).items(): c[y, x] = t | k2 << 10 | 0x3000
            return (c >> 10 & 1).tolist(), [[att(int(v) & 0x3ff) & 0x1ff for v in r] for r in c]
        cache = {}
        def look(st):
            k = tuple(sorted(st.items()))
            if k not in cache: cache[k] = grid(st)
            return cache[k]
        ppl = {(o['x'], o['y']): o for o in m['object_events']}; signs = defaultdict(list)
        for x, y, n in z.signs: signs[x, y].append(n)
        warps = {(q['x'], q['y']) for q in m['warp_events']}
        so, be = look(z.start)
        for (x, y), o in ppl.items():
            if so[y][x] and 'SWIMMER' not in o['graphics_id']: err.append('%s stands on a blocked tile' % o['script'])
        for x, y in warps:
            if so[y][x] or be[y][x] != 0x65: err.append('warp %s is not a mat' % ((x, y),))
        if [(q['dest_map'], q['dest_warp_id']) for q in m['warp_events']] != [(m['warp_events'][0]['dest_map'], m['warp_events'][0]['dest_warp_id'])] * 3: err.append('warps changed')
        # walk through every position of you and the puzzle
        F = {0x40: 'R', 0x41: 'L', 0x42: 'U', 0x43: 'D'}
        def step(pos, d, so, be, gone=()):
            """where one step ends (ice, flowing sand and ledges included); None if blocked"""
            blocked = lambda x, y: not (0 <= x < w and 0 <= y < h) or so[y][x] or (x, y) in ppl
            x, y = pos; path = []
            for _ in range(200):
                n = (x + DIRS[d][0], y + DIRS[d][1])
                if 0 <= n[1] < h and be[n[1]][n[0]] == 0x3b:
                    if d != 'D': break
                    q = (n[0], n[1] + 1)
                    if blocked(*q): err.append('ledge %s ends on something' % (n,)); break
                    path += [q]; x, y = q; break
                if blocked(*n): break
                x, y = n; path.append(n); t = be[y][x]
                if t in F: d = F[t]
                elif t != 0x20: break
            else: err.append('endless slide from %s' % (pos,))
            return path
        def explore(closed=frozenset(), goals=False):
            a = (sorted(warps)[1], tuple(sorted(z.start.items()))); todo = [a]; prev = {a: None}; E = defaultdict(list); adj = set()
            while todo:
                s0 = todo.pop(); pos, st = s0; std = dict(st); so, be = look(std)
                for d, (i, j) in DIRS.items():
                    f = (pos[0] + i, pos[1] + j)
                    for q in ((f, s0),): 
                        if f in ppl: adj.add((f, s0))
                    nxt = [(pos, tuple(sorted(z.act(n, std).items()))) for n in signs.get(f, ())]
                    path = step(pos, d, so, be)
                    if path and not any(c in closed for c in path): nxt.append((path[-1], st))
                    for t in nxt:
                        E[t].append(s0)
                        if t not in prev: prev[t] = s0; todo.append(t)
            return prev, E, adj
        prev, E, adj = explore(); met_ = {f for f, _ in adj}
        for f, o in ppl.items():
            if f not in met_: err.append('cannot reach %s' % o['script'])
        def back(goal):
            seen = set(goal); todo = list(goal)
            while todo:
                for q in E[todo.pop()]:
                    if q not in seen: seen.add(q); todo.append(q)
            return seen
        lead = next(f for f, o in ppl.items() if o['script'].endswith('_' + g['leader'])); near = [s0 for f, s0 in adj if f == lead]; out = [s0 for s0 in prev if s0[0] in warps]
        if set(prev) - back(near): err.append('the leader can become unreachable: %s' % (list(set(prev) - back(near))[:2],))
        if set(prev) - back(out): err.append('you can get stuck: %s' % (list(set(prev) - back(out))[:2],))
        reach = {s0[0] for s0 in prev}
        for x, y, n in [(q['x'], q['y'], q['script']) for q in m['bg_events']]:
            if not any((x + i, y + j) in reach for i, j in DIRS.values()) and 'Coil' not in n: err.append('cannot read %s %s' % (n, (x, y)))
        # which trainers cannot be walked past
        notes = []
        for f, o in ppl.items():
            if o['trainer_type'] == 'TRAINER_TYPE_NONE': continue
            i, j = DIRS[{v: k for k, v in FACE.items()}[o['movement_type']]]; see = set()
            for n in range(1, int(o['trainer_sight_or_berry_tree_id']) + 1):
                c = (f[0] + i * n, f[1] + j * n)
                if so[c[1]][c[0]] and not any(c in q and not q[c][1] for q in sets.values()): break
                see.add(c)
            if not see: err.append('%s sees nothing' % o['script'])
            pr2, _, a2 = explore(frozenset(see)); notes.append('%s %s' % (o['script'].split('_')[-1], 'must be fought' if lead not in {q for q, _ in a2} else 'can be passed'))
        for r in ('FLAG_BADGE0%d_GET' % g['badge'], 'giveitem ITEM_TM_', 'trainerbattle_single TRAINER_LEADER_' + g['who']):
            if r not in s: err.append('missing ' + r)
        print('%-18s %dx%d, %d places x puzzle states, %s: %s' % (p, w, h, len(prev), ', '.join(notes), 'OK' if not err else 'PROBLEMS'))
        for e in dict.fromkeys(err): print('    ', e)
        bad += len(err)
    return not bad


def fingerprint():
    fs = ['src/data/tilesets/' + f for f in ('graphics.h', 'metatiles.h', 'headers.h')] + ['include/tilesets.h', 'data/layouts/layouts.json']
    for g in GYMS:
        fs += ['data/maps/%s/%s' % (g['map'], f) for f in ('map.json', 'scripts.inc')] + ['data/layouts/%s/%s' % (g['map'], f) for f in ('map.bin', 'border.bin')]
        n = re.sub(r'(?<!^)(?=[A-Z])', '_', g['ts']).lower()
        for d in ('data/tilesets/primary/' + n, 'data/tilesets/secondary/' + n + '_two'): fs += sorted(os.path.join(a, f) for a, _, b in os.walk(d) for f in b)
    return {f: hashlib.md5(open(f, 'rb').read()).hexdigest() for f in fs}


if __name__ == '__main__':
    todo = sys.argv[1] if len(sys.argv) > 1 else 'build'
    if todo == 'pictures':
        d = sys.argv[2]; os.makedirs(d, exist_ok=True); from PIL import Image
        ims = []
        for g in GYMS: im = K.picture(g['map']); im.save('%s/final_%s.png' % (d, g['map'])); ims.append(im)
        rows = (ims[:4], ims[4:]); W = max(sum(i.width + 12 for i in r) for r in rows) + 12; H = sum(max(i.height for i in r) + 12 for r in rows) + 12
        sheet = Image.new('RGB', (W, H), (16, 16, 32)); y = 12
        for r in rows:
            x = 12 + (W - 12 - sum(i.width + 12 for i in r)) // 2
            for i in r: sheet.paste(i, (x, y)); x += i.width + 12
            y += max(i.height for i in r) + 12
        sheet.save(d + '/all.png')
    else:
        if todo == 'build':
            made = list(rooms()); build(made); a = fingerprint(); build(made); c = fingerprint(); same = a == c; print('second run changes nothing:', 'OK' if same else [f for f in c if a.get(f) != c[f]])
        else: same = True
        sys.exit(not (check() and same))
