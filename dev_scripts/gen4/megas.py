#!/usr/bin/env python3
"""Mega Evolution in the story: the Mega Bracelet, the starters' stones, stones across the region and the stone carver's shop.
Run from the repo root, as often as you like, AFTER every map script, quests.py and starters.py:
    python3 dev_scripts/gen4/megas.py            patch everything, then check it
    python3 dev_scripts/gen4/megas.py --check    only check (can every stone be reached, and with which HM?)

Story: Apollo (gym 4) is the first person who Mega Evolves against you, so he gives you the bracelet right after his badge.
On your first arrival in Lumara, Almond waits on the pier with the stone of your starter (level cap there: 46, last form at 36).
The stones of the four prison partners only exist after the prison (VAR_SH_STORY >= SH_ST_DONE), at the stone carver.
Every line added to a map script ends in '@ megas'; a run takes those out and puts them back."""
import itertools, json, os, re, struct, sys
sys.path[:0] = ['dev_scripts/maps', 'dev_scripts/gen4']
import shmap

TAG = '\t@ megas'
problems = []

# map, item, x, y, flag number, the gate in front of it ('' = none)
BALLS = [
    ('GloamreachTunnel',     'EXCADRITE',     9, 10, 0x0C0, 'strength'),
    ('FrostbiteCavern',      'ABOMASITE',     5,  8, 0x0C1, 'strength'),
    ('FrostbiteCavern_B1F',  'FROSLASSITE',  39, 32, 0x0C2, 'smash'),
    ('AegisRuins',           'GOLURKITE',    44, 13, 0x0C3, 'strength'),
    ('HollowedCanyon',       'SKARMORITE',    6, 10, 0x0C4, 'smash'),
    ('TidemarkPoint',        'GYARADOSITE',  49, 43, 0x0C5, 'surf'),
    ('LumaraNorthRoad',      'STARAPTITE',   49, 35, 0x0C6, 'strength'),
    ('Drakeshire',           'SALAMENCITE',  47, 16, 0x0C7, 'strength'),
    ('DrakesPass',           'DRAGONINITE',  31, 16, 0x0C8, 'surf'),
    ('DuskRoad',             'ABSOLITE',      4, 16, 0x0C9, 'cut'),
    ('Magmaw',               'HOUNDOOMINITE', 35, 19, 0x0CA, 'strength'),
    ('NewVictoryRoad_2F',    'CHANDELURITE',  4, 17, 0x0CB, 'surf'),
    ('OldVictoryRoad_3F',    'METAGROSSITE', 40, 35, 0x0CC, ''),
]
FLAGS = {'FLAG_GOT_CAMERUPTITE': 0x0CD, 'FLAG_GOT_RAICHUNITE_Y': 0x0CE, 'FLAG_GOT_HAWLUCHANITE': 0x0CF,
         'FLAG_GOT_GARCHOMPITE_Z': 0x0D0, 'FLAG_GOT_STARTER_STONE': 0x0D1, 'FLAG_GOT_PARTNER_STONE': 0x0D2}
FLAGS.update({'FLAG_ITEM_%s' % i: f for _, i, _, _, f, _ in BALLS})

# gym leaders: map, label with the talk after the battle, line before the hook, helper
GYMS = [
    ('DuneScar_Gym', 'Apollo', 'goto_if_unset FLAG_GOT_TM_FROM_', 'MegaApollo'),
    ('DuneScar_Gym', 'GiveTM', 'msgbox DuneScar_Gym_Text_ExplainTM', 'MegaApollo'),
    ('LumaraCity_Gym', 'Leader', 'goto_if_unset FLAG_GOT_TM_FROM_', 'MegaRoyce'),
    ('LumaraCity_Gym', 'GiveTM', 'msgbox LumaraCity_Gym_Text_ExplainTM', 'MegaRoyce'),
    ('CloudRidge_Gym', 'Leader', 'goto_if_unset FLAG_GOT_TM_FROM_', 'MegaTobias'),
    ('CloudRidge_Gym', 'GiveTM', 'msgbox CloudRidge_Gym_Text_ExplainTM', 'MegaTobias'),
    ('Drakeshire_Gym', 'Leader', 'goto_if_unset FLAG_GOT_TM_FROM_', 'MegaVenessa'),
    ('Drakeshire_Gym', 'GiveTM', 'msgbox Drakeshire_Gym_Text_ExplainTM', 'MegaVenessa'),
]
SHOP = ['RAICHUNITE_X', 'CRABOMINITE']                                   # sold from the start
PARTNERS = ['AGGRONITE', 'LUCARIONITE', 'TYRANITARITE', 'MEDICHAMITE']   # VAR_SH_PARTNER 1-4, only after the prison
OTHER_GOODS = ['THUNDER_STONE', 'ICE_STONE', 'FIRE_STONE', 'WATER_STONE', 'LEAF_STONE']
PRICE = 15000
CARVER = ('CloudRidge_House1', 4, 2)
PIER_Y, ALMOND_X, PIER_X = 55, 48, (47, 48, 49, 50)                      # Lumara: he stands one tile above the trigger row

FULL = 'goto_if_eq VAR_RESULT, FALSE, SH_EventScript_MegaReturn'
s_ = shmap.s_


def gift(who, item, flag, text):
    return '''SH_EventScript_%(w)s::
	goto_if_set %(f)s, SH_EventScript_MegaReturn
	msgbox SH_Text_%(w)s
	giveitem ITEM_%(i)s
	%(full)s
	setflag %(f)s
	return

SH_Text_%(w)s:
%(t)s

''' % {'w': who, 'i': item, 'f': flag, 't': s_(text), 'full': FULL}


def helper_file():
    t = '''@ Made by dev_scripts/gen4/megas.py. Do not edit: change the script and run it.
@ Mega Bracelet, Mega Stones as gifts, and the stone carver's shop.
.if IS_FRLG
SH_EventScript_MegaReturn::
	return

@ After gym 4. Each part is only given once; talk to Apollo again if the BAG was full.
SH_EventScript_MegaApollo::
	checkitem ITEM_MEGA_RING
	goto_if_eq VAR_RESULT, TRUE, SH_EventScript_MegaApolloStone
	msgbox SH_Text_MegaRing
	giveitem ITEM_MEGA_RING
	msgbox SH_Text_MegaHow
SH_EventScript_MegaApolloStone::
	goto_if_set FLAG_GOT_CAMERUPTITE, SH_EventScript_MegaReturn
	msgbox SH_Text_MegaApolloStone
	giveitem ITEM_CAMERUPTITE
	''' + FULL + '''
	setflag FLAG_GOT_CAMERUPTITE
	return

SH_Text_MegaRing:
''' + s_("APOLLO: You saw my CAMERUPT change/in the middle of the battle.|That is MEGA EVOLUTION. I studied/it for years.|My bracelet and its stone answer/each other.|I made two bracelets. The second/one never had an owner. Until now.") + '''

SH_Text_MegaHow:
''' + s_("APOLLO: Let a POKéMON hold the/MEGA STONE made for its kind.|In battle, press START before you/pick a move. Once per battle.|It lasts until the battle ends.") + '''

SH_Text_MegaApolloStone:
''' + s_("APOLLO: And a stone to begin with./A NUMEL from HOLLOWED CANYON grows/into a fine CAMERUPT.") + '\n\n'
    t += gift('MegaRoyce', 'RAICHUNITE_Y', 'FLAG_GOT_RAICHUNITE_Y', "ROYCE: Hey, nice bracelet! Then/this is for you.|It zaps me every time I touch it./A RAICHU will love it!")
    t += gift('MegaTobias', 'HAWLUCHANITE', 'FLAG_GOT_HAWLUCHANITE', "TOBIAS: A HAWLUCHA left this stone/at my door. It lives on the road/below.|Mind, body, and wings. Take it.")
    t += gift('MegaVenessa', 'GARCHOMPITE_Z', 'FLAG_GOT_GARCHOMPITE_Z', "VENESSA: My family has two of these/stones. One is on my GARCHOMP.|The other is for a TRAINER the/dragons respect.|Raise a GIBLE with care.")
    # ---- Almond on the pier
    t += '''@ Lumara pier, the first time you walk up from the ferry.
SH_EventScript_PierAlmondTrigger::
	setvar VAR_TEMP_E, 1
	goto_if_set FLAG_GOT_STARTER_STONE, SH_EventScript_PierEnd
	goto_if_unset FLAG_BADGE04_GET, SH_EventScript_PierEnd
	lockall
	playse SE_PIN
	applymovement LOCALID_LUMARA_PIER_ALMOND, Common_Movement_ExclamationMark
	waitmovement 0
	getplayerxy VAR_TEMP_D, VAR_TEMP_F
	call_if_eq VAR_TEMP_D, 47, SH_EventScript_PierWalk47
	call_if_eq VAR_TEMP_D, 49, SH_EventScript_PierWalk49
	call_if_eq VAR_TEMP_D, 50, SH_EventScript_PierWalk50
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	goto SH_EventScript_PierGive

SH_EventScript_PierEnd::
	end

SH_EventScript_PierWalk47::
	applymovement LOCALID_LUMARA_PIER_ALMOND, SH_Movement_PierWalk47
	waitmovement 0
	return

SH_EventScript_PierWalk49::
	applymovement LOCALID_LUMARA_PIER_ALMOND, SH_Movement_PierWalk49
	waitmovement 0
	return

SH_EventScript_PierWalk50::
	applymovement LOCALID_LUMARA_PIER_ALMOND, SH_Movement_PierWalk50
	waitmovement 0
	return

SH_Movement_PierWalk47:
	walk_left
	walk_in_place_faster_down
	step_end

SH_Movement_PierWalk49:
	walk_right
	walk_in_place_faster_down
	step_end

SH_Movement_PierWalk50:
	walk_right
	walk_right
	walk_in_place_faster_down
	step_end

SH_EventScript_PierAlmond::
	lockall
	faceplayer
	goto SH_EventScript_PierGive

SH_EventScript_PierGive::
	call SH_EventScript_StarterStone
	bufferspeciesname STR_VAR_1, VAR_TEMP_F
	msgbox SH_Text_PierAlmond
	giveitem VAR_TEMP_D
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_PierFull
	setflag FLAG_GOT_STARTER_STONE
	call_if_unset FLAG_GOT_CAMERUPTITE, SH_EventScript_PierNoRing
	call SH_EventScript_StarterStone
	bufferspeciesname STR_VAR_1, VAR_TEMP_F
	msgbox SH_Text_PierAlmondBye
	closemessage
	fadescreenswapbuffers FADE_TO_BLACK
	removeobject LOCALID_LUMARA_PIER_ALMOND
	fadescreenswapbuffers FADE_FROM_BLACK
	releaseall
	end

SH_EventScript_PierFull::
	msgbox SH_Text_PierFull
	closemessage
	releaseall
	end

@ Only if you left Apollo without his gift (full BAG).
SH_EventScript_PierNoRing::
	msgbox SH_Text_PierNoRing
	return

@ -> VAR_TEMP_D = the stone, VAR_TEMP_F = the last form of your starter (include/constants/starters.h)
SH_EventScript_StarterStone::
	goto_if_eq VAR_STARTER_MON, 1, SH_EventScript_StarterStoneFire
	goto_if_eq VAR_STARTER_MON, 2, SH_EventScript_StarterStoneWater
	setvar VAR_TEMP_D, STARTER_GRASS_STONE
	setvar VAR_TEMP_F, STARTER_GRASS_FINAL
	return

SH_EventScript_StarterStoneFire::
	setvar VAR_TEMP_D, STARTER_FIRE_STONE
	setvar VAR_TEMP_F, STARTER_FIRE_FINAL
	return

SH_EventScript_StarterStoneWater::
	setvar VAR_TEMP_D, STARTER_WATER_STONE
	setvar VAR_TEMP_F, STARTER_WATER_FINAL
	return

SH_Text_PierAlmond:
''' + s_("ALMOND: {PLAYER}! Over here!|I took the early ferry. APOLLO told/me about your new bracelet.|So I opened my oldest drawer. This/stone was in it, warm as toast.|It belongs to {STR_VAR_1}.") + '''

SH_Text_PierAlmondBye:
''' + s_("ALMOND: The partner you chose in my/lab, and its own stone. Ha!|Let {STR_VAR_1} hold it, and/press START in battle.|Now, my ferry leaves. Eat something/green today!") + '''

SH_Text_PierNoRing:
''' + s_("ALMOND: No bracelet yet? Go back to/APOLLO. He has something for you.") + '''

SH_Text_PierFull:
''' + s_("ALMOND: Your BAG is full! Make some/room. I'll wait right here.") + '''

'''
    # ---- the stone carver
    t += '''@ The stone carver in Cloud Ridge: a small shop. After the prison he also has the stones of the four partners.
SH_EventScript_Carver::
	lock
	faceplayer
	goto_if_ge VAR_SH_STORY, SH_ST_DONE, SH_EventScript_CarverAfter
	message SH_Text_Carver
	waitmessage
	pokemart SH_Carver_Items
	msgbox SH_Text_CarverBye
	release
	end

SH_EventScript_CarverAfter::
	goto_if_set FLAG_GOT_PARTNER_STONE, SH_EventScript_CarverShop
	goto_if_eq VAR_SH_PARTNER, 0, SH_EventScript_CarverShop
	call SH_EventScript_PartnerStone
	bufferspeciesname STR_VAR_1, VAR_TEMP_F
	msgbox SH_Text_CarverPartner
	giveitem VAR_TEMP_D
	goto_if_eq VAR_RESULT, FALSE, SH_EventScript_CarverFull
	setflag FLAG_GOT_PARTNER_STONE
SH_EventScript_CarverShop::
	message SH_Text_CarverShop
	waitmessage
	pokemart SH_Carver_ItemsAfter
	msgbox SH_Text_CarverBye
	release
	end

SH_EventScript_CarverFull::
	msgbox SH_Text_CarverFull
	release
	end

SH_EventScript_PartnerStone::
	goto_if_eq VAR_SH_PARTNER, 2, SH_EventScript_PartnerStone2
	goto_if_eq VAR_SH_PARTNER, 3, SH_EventScript_PartnerStone3
	goto_if_eq VAR_SH_PARTNER, 4, SH_EventScript_PartnerStone4
	setvar VAR_TEMP_D, ITEM_AGGRONITE
	setvar VAR_TEMP_F, SPECIES_AGGRON
	return

SH_EventScript_PartnerStone2::
	setvar VAR_TEMP_D, ITEM_LUCARIONITE
	setvar VAR_TEMP_F, SPECIES_LUCARIO
	return

SH_EventScript_PartnerStone3::
	setvar VAR_TEMP_D, ITEM_TYRANITARITE
	setvar VAR_TEMP_F, SPECIES_TYRANITAR
	return

SH_EventScript_PartnerStone4::
	setvar VAR_TEMP_D, ITEM_MEDICHAMITE
	setvar VAR_TEMP_F, SPECIES_MEDICHAM
	return

	.align 2
SH_Carver_Items::
%s	.2byte ITEM_NONE
	release
	end

	.align 2
SH_Carver_ItemsAfter::
%s	.2byte ITEM_NONE
	release
	end

''' % tuple(''.join('\t.2byte ITEM_%s\n' % i for i in l) for l in (SHOP + OTHER_GOODS, SHOP + PARTNERS + OTHER_GOODS))
    t += '\n\n'.join('SH_Text_%s:\n%s' % (k, s_(v)) for k, v in (
        ('Carver', "I carve stones from the ridge./Some of them hum. Have a look."),
        ('CarverBye', "Listen to a stone before you/polish it."),
        ('CarverPartner', "You came back from that island./You and that quiet friend.|HELIX kept four of my stones locked/up. I took them home in the rain.|This one hums when you walk in. It/is for {STR_VAR_1}. No charge."),
        ('CarverShop', "HELIX's four stones are here too./Better in your BAG than in theirs."),
        ('CarverFull', "Your BAG is full. The stone can/wait. Stones are good at that."))) + '\n.endif @ IS_FRLG\n'
    write('data/scripts/megas.inc', t)
    es = open('data/event_scripts.s').read()
    line = '\t.include "data/scripts/megas.inc"\n'
    if line not in es:
        a = '\t.include "data/scripts/quest_book.inc"\n'
        assert a in es
        write('data/event_scripts.s', es.replace(a, a + line))


def write(p, t):
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != t: open(p, 'w', encoding='utf-8').write(t)


def sp(m): return 'data/maps/%s/scripts.inc' % m
def read(m): return open(sp(m), encoding='utf-8').read()
def mj(m): return json.load(open('data/maps/%s/map.json' % m, encoding='utf-8'))
def put(m, j):
    if j != mj(m): shmap._dump('data/maps/%s/map.json' % m, j)


def hooks():
    for m in dict.fromkeys(g[0] for g in GYMS):
        L = [l for l in read(m).split('\n') if not l.endswith(TAG)]
        for _, label, after, call in [g for g in GYMS if g[0] == m]:
            i = L.index('%s_EventScript_%s::' % (m, label)) + 1
            while after not in L[i]:
                assert not re.match(r'\w+:', L[i]), (m, label, after); i += 1
            while L[i + 1].endswith('@ quest book'): i += 1          # the HM first
            L.insert(i + 1, '\tcall SH_EventScript_%s%s' % (call, TAG))
        write(sp(m), '\n'.join(L))


def ball_script(m, i): return '%s_EventScript_ItemMega%s' % (m, i.title().replace('_', ''))


def balls():
    for m, item, x, y, _, _ in BALLS:
        j, sc = mj(m), ball_script(m, item)
        new = shmap.obj('OBJ_EVENT_GFX_ITEM_BALL', x, y, sc, flag='FLAG_ITEM_' + item)
        old = [k for k, o in enumerate(j['object_events']) if o['script'] == sc]
        if old: j['object_events'][old[0]] = new
        else: j['object_events'].append(new)
        put(m, j)
        t = read(m)
        if sc + '::' not in t: write(sp(m), t.rstrip('\n') + '\n\n%s::\n\tfinditem ITEM_%s\n\tend\n' % (sc, item))


def add_obj(m, new, script):
    j = mj(m); o = j['object_events']
    old = [k for k, v in enumerate(o) if v['script'] == script]
    if old: o[old[0]] = new
    else: o.append(new)
    put(m, j)


def people():
    add_obj('LumaraCity', shmap.obj('OBJ_EVENT_GFX_PROF_ALMOND', ALMOND_X, PIER_Y - 1, 'SH_EventScript_PierAlmond', local_id='LOCALID_LUMARA_PIER_ALMOND', flag='FLAG_GOT_STARTER_STONE'), 'SH_EventScript_PierAlmond')
    j = mj('LumaraCity'); sc = 'SH_EventScript_PierAlmondTrigger'
    j['coord_events'] = [c for c in j['coord_events'] if c.get('script') != sc] + [
        {'type': 'trigger', 'x': x, 'y': PIER_Y, 'elevation': 3, 'var': 'VAR_TEMP_E', 'var_value': '0', 'script': sc} for x in PIER_X]
    put('LumaraCity', j)
    add_obj(CARVER[0], shmap.obj('OBJ_EVENT_GFX_OLD_MAN_1', CARVER[1], CARVER[2], 'SH_EventScript_Carver'), 'SH_EventScript_Carver')


def altaria_bell():
    """The reward was a second Soothe Bell (Mom gives one too). The girl's ALTARIA finds a stone instead."""
    m = 'LumaraEastRoad'; t = read(m)
    t = t.replace('\tgiveitem ITEM_SOOTHE_BELL\n', '\tgiveitem ITEM_ALTARIANITE\n')
    t = re.sub(r'(LumaraEastRoad_Text_GirlThanks:\n)(?:\t\.string "[^\n]*"\n)+',
               lambda r: r[1] + s_("The silver bell! ALTARIA will/be so happy!|She keeps this blue stone in her/feathers. She wants you to have it!") + '\n', t)
    write(sp(m), t)
    q = open('src/data/quests.h', encoding='utf-8').read(); a = q.index('[QUEST_ALTARIAS_BELL]')
    write('src/data/quests.h', q[:a] + q[a:].replace('"a Soothe Bell"', '"an Altarianite"', 1))


def prices():
    t = open('src/data/items.h', encoding='utf-8').read()
    for i in SHOP + PARTNERS:
        t, n = re.subn(r'(\[ITEM_%s\] =\n    \{\n        \.name = [^\n]*\n        \.price = )\d+,' % i, r'\g<1>%d,' % PRICE, t)
        assert n == 1, i
    write('src/data/items.h', t)


# ---------------------------------------------------------------- check: walk every map with stones on it
def reach(m, allow):
    from g4data import LEDGE
    j = mj(m); l = LAY[j['layout']]; w, h = l['width'], l['height']
    d = struct.unpack('<%dH' % (w * h), open(l['blockdata_filepath'], 'rb').read())
    gate = lambda g: next((v for k, v in (('CUTTABLE', 'cut'), ('PUSHABLE', 'strength'), ('BREAKABLE', 'smash')) if k in g), 'solid')
    obs = {(o['x'], o['y']): gate(o['graphics_id']) for o in j['object_events']}
    warps = {(v['x'], v['y']) for v in j['warp_events']}
    todo = [(x, y, 3) for x, y in warps]
    if j.get('connections'):
        todo += [(x, y, d[y * w + x] >> 12) for y in range(h) for x in range(w)
                 if (x in (0, w - 1) or y in (0, h - 1)) and not d[y * w + x] >> 10 & 3 and d[y * w + x] >> 12 != 1]
    seen = set(todo)
    while todo:
        x, y, e = todo.pop()
        for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = x + i, y + k
            if not (0 <= a < w and 0 <= b < h): continue
            t = d[b * w + a]; el = t >> 12
            if t >> 10 & 3 and (a, b) not in warps:
                if k == 1 and b + 1 < h and t & 0x3ff in LEDGE and not d[(b + 1) * w + a] >> 10 & 3 and (a, b + 1) not in obs: b += 1; el = d[b * w + a] >> 12 or e
                else: continue
            elif obs.get((a, b), 'free') not in allow + ('free',): continue
            elif el == 1 and e != 1 and 'surf' not in allow: continue
            elif el not in (0, 1, 15, e) and e != 0 and not (e == 1 and el == 3): continue
            s = (a, b, e if el in (0, 15) else el)
            if s not in seen: seen.add(s); todo.append(s)
    return {(x, y) for x, y, _ in seen}


def check():
    global LAY
    LAY = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
    for m, item, x, y, _, want in BALLS:
        got = next((c for n in range(5) for c in itertools.combinations(('cut', 'strength', 'surf', 'smash'), n)
                    if {(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)} & reach(m, c)), None)
        if got != ((want,) if want else ()): problems.append('%s in %s: needs %s, not %s' % (item, m, got, want or 'nothing'))
        spot = [o for o in mj(m)['object_events'] + mj(m)['bg_events'] + mj(m)['warp_events'] if (o['x'], o['y']) == (x, y)]
        if len(spot) != 1: problems.append('%s in %s: something else stands there' % (item, m))
    for r in re.finditer(r'\.string "([^"]*)"', open('data/scripts/megas.inc', encoding='utf-8').read()):
        for l in re.split(r'\\[nlp]', r[1]):
            if len(l.replace('{STR_VAR_1}', 'CHESNAUGHT').replace('{PLAYER}', 'PLAYERX')) > 36: problems.append('long line: ' + l)
    for m in dict.fromkeys(g[0] for g in GYMS):
        if read(m).count(TAG) != 2: problems.append('%s: hooks missing' % m)


if __name__ == '__main__':
    if '--check' not in sys.argv:
        for f, n in FLAGS.items(): shmap.add_flag(f, 'FLAG_0x%03X' % n)
        helper_file(); hooks(); balls(); people(); altaria_bell(); prices()
    check()
    print('megas: %d stones in the region, %s' % (len(BALLS) + 5 + len(SHOP + PARTNERS), 'all good' if not problems else 'PROBLEMS'))
    for p in problems: print('  !', p)
    sys.exit(1 if problems else 0)
