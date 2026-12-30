#!/usr/bin/env python3
"""Shining Helix: the rooms of Noxlight (NightfallCity, gym 8 town): three houses, Mart, Pokemon Center, in dark colours with neon.
Run from the repo root AFTER maps_gym8.py (that one puts FireRed's rooms back) and BEFORE player_appearance/stylists.py; safe to run again.
   python3 dev_scripts/gen4/noxlight_rooms.py [picture folder]
Uses the kit of rooms.py (roomkit.py, roomprops.py, roomart.py) and the drawings of harbor_art.py."""
import json, os, re, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import rooms as R, roomkit as K, harbor_art, shmap
from roomkit import Room, hsv, TINTS
from shmap import obj, sign, npc_block, s_

P = 'NightfallCity'
GIFT = 'FLAG_0x0B4'                        # unused FireRed flag: the scope lens of house 3
TINTS['night'] = hsv(lambda h, s, v: (236, min(1, s * .35 + .30), v * .60))
TINTS['nightblue'] = hsv(lambda h, s, v: (214, min(1, s * .4 + .34), v * .66))
TINTS['nightplum'] = hsv(lambda h, s, v: (292, min(1, s * .4 + .26), v * .62))
R.SETS.clear(); R.MAPS.clear()


def neonline(r, name, y=0):
    """A light tube along the whole wall."""
    for (x, yy), row in sorted(r.wall.items()):
        if row == 0: r.add(name, x, yy, over=True)
    return r


# ================================================================ the houses
def house1():
    """Grandmother's flat: old, warm and full, with the boxes HELIX already sent."""
    r = Room('NIGHTFALL_HOUSE1', 'NightfallCity_House1', 'stripes', ['.' * 13] * 6 + ['   .......   '], tint={'wall': 'nightplum', 'floor': 'dusk'})
    r.add('sink', 0, 1).add('cupboard', 2, 0).add('nightwin2', 4, 0).add('pic', 6, 0).add('pic', 7, 0).add('nightwin2', 8, 0).add('bookcase', 10, 0).add('lampshade', 12, 1)
    r.rug('pink', 3, 3, 6, 4, 'wine')
    r.add('clothtable', 5, 4).add('ochairL', 4, 4).add('ochairR', 7, 4)
    r.add('movebox', 11, 6).add('box', 11, 5).add('sofaside', 12, 3).add('bushpot', 0, 6).add('tank', 0, 3)
    return R.house(P + '_House1', r, 6, {0: (5, 6)})


def house2():
    """The listener: his lamp is off, his ear is on the floor, his radio never sleeps."""
    r = Room('NIGHTFALL_HOUSE2', 'NightfallCity_House2', 'condo', ['.........   '] * 2 + ['............'] * 5 + ['  .....     '], tint={'wall': 'night', 'floor': 'night'})
    r.add('radio', 0, 0).add('nightwin2', 3, 0).add('neonwave', 5, 0).add('tv', 8, 0).add('whitecase', 9, 2).add('phone', 11, 2)
    r.rug('navy', 2, 4, 6, 4, 'violet')
    r.add('glasstable', 4, 5).add('bluecushion', 3, 5).add('bluecushion', 6, 6)
    r.add('console', 0, 4).add('cratestack', 11, 5).add('box', 10, 6).add('box', 11, 7).add('lampshade', 0, 7)
    return R.house(P + '_House2', r, 4, {0: (7, 4)})


def house3():
    """Two gym fans live here: dummies, mats, a neon moon."""
    r = Room('NIGHTFALL_HOUSE3', 'NightfallCity_House3', 'club', ['...............'] * 4 + ['.............  '] * 3 + ['     .....     '], tint={'wall': 'nightblue', 'floor': 'night'})
    r.add('nightwin', 0, 0).add('bluecab', 1, 0).add('drawers', 2, 0).add('nightwin2', 3, 0).add('neonmoon', 6, 0).add('neonball', 8, 0).add('nightwin2', 10, 0).add('drinks', 12, 0).add('nightwin', 14, 0)
    r.rug('mat', 5, 3, 7, 4, 'violet')
    r.add('dummy', 6, 3).add('dummy', 10, 3)
    r.add('sofa', 0, 3).add('clubtable', 0, 5)
    r.add('barrel', 14, 5).add('barrel', 13, 5).add('palm', 0, 7).add('plant', 12, 7)
    return R.house(P + '_House3', r, 7, {0: (3, 6)})


# ================================================================ Center and Mart
def neon_colours(accent, dark):
    """Dark walls and floor, accent in the light parts of the trim."""
    go = hsv(lambda h, s, v: accent(h, s, v) if (h < 32 or h > 340) and s > .3 else dark(h, s, v) if 32 <= h <= 70 and s < .52 and v > .5 else (h, s, v))
    return lambda pk, cols: [go(*c) for c in cols] if pk[0] in ('PC', 'M') else cols


def center():
    r = R.center('Nightfall', ('navy', 13, 6, 6, 4, 'violet'),
                 [('neonwall5', 13, 3), ('pcglass', 15, 7), ('seatB', 14, 7), ('seatB', 14, 8), ('seatB', 17, 7), ('seatB', 17, 8), ('palm', 12, 9)],
                 [('neonwall3', 1, 0), ('lampshade', 0, 4), ('longsofa', 0, 6), ('palm', 5, 10), ('palm', 9, 10)])
    look = neon_colours(lambda h, s, v: (318, min(1, s * .95), v * .92), lambda h, s, v: (238, min(1, s * .5 + .26), v * .60))
    base = look
    def look(pk, cols):                    # the white half of the ball on the floor glows cyan here
        cols = [tuple(c) for c in cols]; out = base(pk, cols)
        return [(104, 200, 232) if pk[:2] == ('PC', 12) and tuple(cols[i]) == (255, 255, 255) else c for i, c in enumerate(out)]
    ts = R.tileset('CenterNightfall', 'center_nightfall', variants={'': look}, pin_pals={8: ('PC', 8, None)}, pin_tiles={i: ('PC', i) for i in (33, 2, 49, 18)})
    n = P + '_PokemonCenter_1F'
    R.put(n, r, ts, people={0: (7, 2)}, exits={0: (7, 11)})
    R.MAPS[n]['closed'] = {(x, 2) for x in range(4, 11)} | {(0, 10), (18, 10), (4, 11), (10, 11)}


def mart():
    r = Room('MART_NIGHTFALL', 'NightfallMart', 'mart', ['..............'] * 4 + ['    ..........'] * 3)
    r.add('mcornerL', 0, 0).add('mcornerR', 13, 0).add('register', 0, 1).add('shopnote', 1, 0).add('neonbolt', 4, 0).add('shopwin', 6, 0)
    r.add('cooler', 7, 0).add('cooler', 10, 0).add('rack', 7, 3).add('rack', 10, 3).add('vending2', 13, 5).add('cratestack', 4, 7)
    r.mat(9)
    look = R.shopcolours(lambda h, s, v: (246, s * .62, v * .60), lambda h, s, v: (314, min(1, s * 1.35), v * .95), lambda h, s, v: (240, min(1, s * .4 + .28), v * .66))
    ts = R.tileset('MartNightfall', 'mart_nightfall', variants={'': look})
    R.put(P + '_Mart', r, ts, exits={0: (9, 8)})
    R.MAPS[P + '_Mart']['closed'] = {(x, y) for x in range(4) for y in (2, 3)}


# ================================================================ people and lines
G, M = 'OBJ_EVENT_GFX_', 'MOVEMENT_TYPE_FACE_'
START = '@ --- noxlight rooms ---'


def people(name, objs, signs, script):
    n = P + '_' + name; p = 'data/maps/%s/map.json' % n; q = 'data/maps/%s/scripts.inc' % n
    m = json.load(open(p)); t = open(q).read().split(START)[0].rstrip('\n') + '\n'
    ours = lambda o: o.get('script', '').startswith(n + '_EventScript_Nox')
    m['object_events'] = [o for o in m['object_events'] if not ours(o)] + objs
    m['bg_events'] = [o for o in m['bg_events'] if not ours(o)] + signs
    shmap._dump(p, m); open(q, 'w').write(t + '\n' + START + '\n' + script.strip('\n') + '\n')


def fill():
    n = P + '_House1'; E = n + '_EventScript_Nox'
    people('House1', [obj(G + 'HELIX_GRUNT_F', 8, 5, E + 'Buyer', M + 'LEFT')], [sign(6, 1, E + 'Photo'), sign(7, 1, E + 'Photo'), sign(11, 7, E + 'Boxes')],
           npc_block(n, 'NoxBuyer', 'HELIX offers a fair price for/this flat. More than fair.|All she has to do is sign. I/have been here since breakfast.|…She keeps giving me soup./It\'s very good soup.')
           + npc_block(n, 'NoxPhoto', 'A photo of a boy in a dock/worker\'s cap.|“To GRANNY. Home by six!”/The dates stop two years ago.', 'MSGBOX_SIGN')
           + npc_block(n, 'NoxBoxes', 'Moving boxes with a HELIX logo.|Somebody has filled them with/soup cans and taped them shut.', 'MSGBOX_SIGN'))
    n = P + '_House2'; E = n + '_EventScript_Nox'
    people('House2', [obj(G + 'SPECIES(NOIBAT)', 9, 5, E + 'Noibat', 'MOVEMENT_TYPE_LOOK_AROUND')], [sign(x, 2, E + 'Radio') for x in (0, 1, 2)],
           """%(n)s_EventScript_NoxNoibat::
	lock
	faceplayer
	playmoncry SPECIES_NOIBAT, CRY_MODE_NORMAL
	msgbox %(n)s_Text_NoxNoibat
	waitmoncry
	release
	end

%(n)s_Text_NoxNoibat:
%(t)s

""" % dict(n=n, t=s_('NOIBAT turns both ears to the/floor and holds very still.'))
           + npc_block(n, 'NoxRadio', 'Static… static… then a voice.|“…the tide is coming in. Say/again, the tide is coming in…”|Static.', 'MSGBOX_SIGN'))
    n = P + '_House3'; E = n + '_EventScript_Nox'
    people('House3', [obj(G + 'NINJA_BOY', 11, 5, E + 'Brother', M + 'LEFT')], [sign(6, 4, E + 'Dummy'), sign(10, 4, E + 'Dummy'), sign(6, 1, E + 'Moon'), sign(7, 1, E + 'Moon')],
           """%(n)s_EventScript_NoxBrother::
	lock
	faceplayer
	goto_if_set %(f)s, %(n)s_EventScript_NoxBrotherAfter
	msgbox %(n)s_Text_NoxBrother
	giveitem ITEM_SCOPE_LENS
	goto_if_eq VAR_RESULT, FALSE, %(n)s_EventScript_NoxBrotherFull
	setflag %(f)s
	msgbox %(n)s_Text_NoxBrotherAfter
	release
	end

%(n)s_EventScript_NoxBrotherFull::
	msgbox %(n)s_Text_NoxBrotherFull
	release
	end

%(n)s_EventScript_NoxBrotherAfter::
	msgbox %(n)s_Text_NoxBrotherAfter
	release
	end

%(n)s_Text_NoxBrother:
%(a)s

%(n)s_Text_NoxBrotherFull:
%(b)s

%(n)s_Text_NoxBrotherAfter:
%(c)s

""" % dict(n=n, f=GIFT, a=s_('My sister trains with the lights/on. That\'s why she loses!|I train in the dark. I can find/a weak spot with my eyes shut.|You look like you need this more/than I do!'),
           b=s_('Your BAG is full. I\'ll keep it/warm for you.'), c=s_('Hit the weak spot, not the mask./Ninja rule number one!'))
           + npc_block(n, 'NoxDummy', 'A training dummy. Someone gave/it a name tag: “???”', 'MSGBOX_SIGN')
           + npc_block(n, 'NoxMoon', 'A neon moon buzzes on the wall./It\'s the brightest thing here.', 'MSGBOX_SIGN'))
    n = P + '_PokemonCenter_1F'; E = n + '_EventScript_Nox'
    people('PokemonCenter_1F', [obj(G + 'WORKER_M', 13, 7, E + 'Worker', M + 'RIGHT'), obj(G + 'REPORTER_F', 10, 7, E + 'Reporter', M + 'DOWN')], [],
           npc_block(n, 'NoxWorker', 'This is the only door in town/that HELIX never locks.|So I come here on my break. I/just sit and look at the light.')
           + npc_block(n, 'NoxReporter', 'I want to print the truth about/this town.|Every paper on the mainland/belongs to HELIX now.|So I write it on the backs of/receipts and leave them around.'))
    n = P + '_Mart'; E = n + '_EventScript_Nox'
    people('Mart', [obj(G + 'POKEFAN_M', 9, 5, E + 'Shopper', M + 'UP')], [],
           npc_block(n, 'NoxShopper', 'The neon hums all night. You/stop hearing it after a week.|DUSK BALLS sell best here. In/this town it\'s always dusk!'))


def main():
    house1(); house2(); house3(); center(); mart()
    R.apply(); fill()
    ok = R.check()
    if len(sys.argv) > 1:
        for n in R.MAPS: K.picture(n).convert('RGB').save('%s/%s.png' % (sys.argv[1], n))
    print('sizes:', ', '.join('%s %d/%d' % (n, len(t.tiles), len(t.meta)) for n, t in R.SETS.items()))
    return ok


if __name__ == '__main__': sys.exit(0 if main() else 1)
