#!/usr/bin/env python3
"""Shining Helix: Ridge Hollow, the singing cave in Lumara North Road: main floor with a lake and a high road, and the crystal room below.
Run from the repo root AFTER maps_lumara.py (that one makes the old small cave); safe to run again.  python3 dev_scripts/gen4/ridge.py [picture folder]
Same engine as caves_a.py (cave4_a.py). Flags: FLAG_0x0B2, FLAG_0x0B3, FLAG_0x0B5 (unused FireRed flags) for the new items."""
import math, os, sys
sys.path.insert(0, 'dev_scripts/gen4')
import caves_a as A
from caves_a import *

A_ids = A.maptool_id
A.maptool_id = lambda n: {'RidgeHollow': 'RIDGE_HOLLOW', 'RidgeHollow_B1F': 'RIDGE_HOLLOW_B1F'}.get(n) or A_ids(n)
CRY = [(56, 48, 112), (88, 80, 176), (112, 136, 224), (152, 200, 248), (216, 240, 248), (248, 248, 248)]         # dark to light


# ================================================================ crystals
def shard(d, im, x, base, h, w, lean=0, R=CRY):
    """One six-sided crystal standing on (x, base)."""
    t = (x + lean, base - h); sh = base - h + w * .9
    L, M_, Q = (x - w + lean, sh), (x - w * .15 + lean, sh + w * .35), (x + w + lean, sh)
    b0, b1, b2 = (x - w * .8, base), (x - w * .1, base + 1), (x + w * .8, base)
    d.polygon([t, L, b0, b1, b2, Q], fill=R[2], outline=R[0])
    d.polygon([t, L, M_], fill=R[4]); d.polygon([t, M_, Q], fill=R[3]); d.polygon([L, M_, b1, b0], fill=R[3]); d.polygon([M_, Q, b2, b1], fill=R[1] if w > 2.5 else R[2])
    d.line([L, (x - w * .55 + lean * .3, base - 2)], fill=R[5]); d.line([t, M_, b1], fill=R[4]); d.line([t, L, b0], fill=R[0]); d.line([t, Q, b2], fill=R[0]); d.line([b0, b1, b2], fill=R[0])


def crystals(tw, th, items):
    im, d = canvas(tw, th)
    for i in sorted(items, key=lambda i: i[1]): shard(d, im, *i)
    return im


def set_ridge(name):
    """Slate blue rock, pale stone floor, violet and blue crystals."""
    t = CaveSet(name, 'gTileset_CeruleanCave', tint([(218, .10, .86), (220, .14, .76), (224, .20, .62), (230, .27, .46)], [(200, .22, .86), (206, .32, .74), (212, .42, .58), (220, .50, .42), (230, .55, .28), (240, .5, .18)], tones=5), {}, floor=moss_floor(), stair=0x91, tones=5)
    gst = [(48, 48, 72), (80, 88, 120), (112, 120, 152), (144, 160, 184), (184, 200, 216), (216, 232, 240)]
    K = common(t, [(255, 255, 224), (240, 240, 192), (192, 208, 184)], step=gst)
    earth = [(48, 56, 80), (72, 88, 120), (104, 120, 152), (136, 152, 176), (176, 192, 208)]
    t.bank = shore(earth, SHADE, (200, 232, 248)); t.ground = puddle([(72, 80, 112), (184, 200, 216)], [(64, 96, 160), (88, 128, 192), (120, 168, 216), (200, 232, 248)])
    W = [tuple(c) for c in WOOD] + [SHADE]; glow = (168, 208, 255)
    t.props.update({'cry*': [(crystals(1, 1, [(5, 13, 10, 3, -1), (11, 14, 7, 2.6, 1)]), ['#']), (crystals(1, 1, [(10, 13, 11, 3, 1), (4, 14, 6, 2.4, -1)]), ['#'])],
                    'cry2*': [(crystals(1, 2, [(8, 26, 22, 4, 0), (3, 29, 11, 2.6, -1), (13, 29, 9, 2.4, 1)]), solid(1, 2)), (crystals(1, 2, [(7, 27, 19, 3.8, 1), (12, 29, 12, 2.8, 2)]), solid(1, 2))],
                    'bigcry': (crystals(3, 3, [(24, 40, 38, 8, 0), (11, 42, 25, 5.5, -4), (37, 42, 27, 5.5, 4), (17, 45, 14, 4, -2), (31, 45, 12, 4, 2), (5, 44, 11, 3, -2), (43, 44, 12, 3, 2)]), ['###'] * 3),
                    'spike*': [(spike(gst, 2, s), solid(1, 2)) for s in (0, 2)], 'spikes*': [(spike(gst, 1, s), ['#']) for s in (1, 4)],
                    'deck': (deck(W), solid(2, 3)), 'deckl': (deck(W, 'l'), solid(1, 3)), 'deckr': (deck(W, 'r'), solid(1, 3)),
                    'post': (pillar(gst, 3).crop((0, 0, 16, 32)), solid(1, 2)), 'slab': (slab(gst, 'wing'), ['#']), 'trickle': (trickle(K, LAKE), ['##', '..']),
                    'glow': {'bigcry': (24, 40, 34, 20, glow)}, 'tent': (tent(BONE), solid(3, 2)), 'noshadow': ()})


# ================================================================ floor plans
def main_floor():
    c = Cave(54, 44, CaveSet.ALL['CaveRidge'], seed=57, tall=(1, 2))
    c.exit(9, 38); c.exit(45, 38)
    c.blob(9, 34, 6, 4); c.path([(9, 34), (9, 24)], 5); c.blob(10, 23, 6, 5)                       # west side
    c.blob(45, 34, 6, 4); c.path([(45, 34), (45, 24)], 5); c.blob(44, 22, 6, 6)                    # east side
    c.path([(12, 31), (27, 32), (43, 32)], 5)                                                    # the low road, south of the lake
    c.path([(12, 22), (18, 22)], 5); c.path([(36, 22), (44, 22)], 5); c.path([(17, 25), (18, 31)], 4); c.path([(37, 25), (37, 31)], 4)
    c.blob(27, 22, 10, 7, 0, rough=.12); c.blob(27.5, 21.5, 4, 3.8, 1, rough=0); c.rect(16, 20, 18, 24, 1); c.rect(36, 20, 38, 24, 1)      # lake with the crystal island
    c.blob(13, 13, 8, 5, 2, rough=.14); c.path([(14, 11), (40, 10)], 7, 2); c.blob(41, 12, 8, 5, 2, rough=.14)                      # the high road
    c.blob(27, 9, 5, 4, 2, rough=.1)
    c.blob(20, 11.5, 1.8, 1.2, 9, rough=0); c.blob(34, 9, 1.8, 1.2, 9, rough=0)
    c.rect(24, 37, 32, 40, 1); c.narrow(28, 34, 36)                                               # side room behind the cracked rock
    c.blob(48, 28, 4, 3, 2, rough=.1); c.blob(5.5, 28.5, 3, 2.6, 2, rough=.1); c.blob(22, 33, 1.8, 1.3, 9, rough=0); c.blob(34, 34.5, 1.8, 1.2, 9, rough=0); c.blob(14, 27, 1.8, 1.3, 9, rough=0)
    c.sand(10, 32, 2.6, 1.8); c.sand(41, 27, 2.4, 2); c.sand(28, 31.5, 3.4, 1.4); c.sand(12, 21, 3, 1.6); c.sand(30, 9.5, 2.6, 1.3); c.sand(39, 13, 2.6, 1.4)
    c.stairs(12, 18, 2); c.stairs(43, 17, 2); c.stairs(47, 30, 2); c.settle()
    spots(c, koichi=(31, 11), hiker=(30, 23), rock=(28, 35), gem=(26, 39), iron=(48, 11), h1=(7, 11), h2=(30, 39), t2=(39, 31), t3=(46, 21), down=(27, 7), down2=(6, 21), spoon=(49, 26), sign=(11, 36), sign2=(43, 36), camp=(20, 32))
    c.downs += [c.at['down'], c.at['down2']]
    c.terraces(); c.draw()
    c.post(*c.at['sign']); c.post(*c.at['sign2'])
    c.bridge([(x, 22) for x in range(14, 26) if c.lv[22][x] == 0])
    c.prop('bigcry', 26, 19)
    for n, x, y in (('cry2', 24, 7), ('cry2', 31, 7), ('cry', 30, 7), ('cry', 10, 12), ('cry2', 15, 9), ('cry2', 45, 10), ('cry', 37, 13), ('cry', 42, 9), ('cry2', 7, 25), ('cry2', 4, 27), ('cry', 47, 27), ('cry', 14, 24), ('cry2', 48, 21), ('cry', 41, 20), ('cry', 25, 37), ('cry2', 31, 36 + 1), ('cry', 24, 39),
                    ('spike', 5, 32), ('spike', 13, 33), ('spike', 49, 31), ('spike', 41, 33), ('spike', 20, 29), ('spike', 35, 32), ('spike', 17, 12), ('spikes', 6, 34), ('spikes', 48, 33), ('spikes', 34, 30), ('spikes', 11, 27)): c.prop(n, x, y)
    c.on_walls('trickle', 5)
    c.bits.append((['pebbles'], 14, 3))
    c.rubble(.5, extra={'spikes': .08, 'cry': .06})
    return c


def low_floor():
    """The crystal room: straight below the high road."""
    c = Cave(42, 34, CaveSet.ALL['CaveRidgeLow'], seed=64, tall=(1, 2))
    c.blob(29, 10, 7, 4); c.path([(29, 10), (29, 19)], 5); c.blob(27, 20, 9, 5)
    c.blob(20, 24, 13, 5, 1, rough=.15); c.blob(9, 17, 5, 5)
    c.path([(9, 17), (11, 24)], 5)
    c.blob(19, 14, 4.4, 2.6, 0, rough=.12); c.path([(12, 17), (27, 18)], 4); c.waterfall(18, 8, 3, 4)
    c.blob(33, 23, 5, 4, 2, rough=.12)
    c.up(29, 8); c.up(9, 14)
    c.blob(20, 21.5, 1.8, 1.3, 9, rough=0)
    c.sand(28, 15, 2.4, 2); c.sand(16, 26, 4, 1.5); c.sand(9, 19, 2.4, 1.6)
    c.stairs(31, 26, 2); c.settle()
    spots(c, laura=(24, 19), stone=(14, 22), rare=(35, 23), h=(7, 26), slab=(13, 14))
    c.terraces(); c.draw()
    c.prop('bigcry', 24, 23); c.prop('bigcry', 8, 20); c.prop('slab', *c.at['slab'])
    for n, x, y in (('cry2', 26, 8), ('cry', 25, 10), ('cry2', 33, 8), ('cry', 32, 15 - 1), ('cry2', 24, 14), ('cry', 23, 26), ('cry2', 27, 25), ('cry', 19, 24), ('cry2', 12, 26), ('cry', 6, 18), ('cry2', 12, 20), ('cry', 36, 22), ('cry2', 31, 20), ('cry', 17, 27), ('spike', 12, 18), ('spike', 5, 15), ('spike', 21, 25)): c.prop(n, x, y)
    c.on_walls('trickle', 2)
    c.bits.append((['pebbles'], 10, 3))
    c.rubble(.5, extra={'cry': .16, 'spikes': .08})
    return c


# ================================================================ people, items, words
def main():
    set_ridge('CaveRidge'); set_ridge('CaveRidgeLow')
    C = {'RidgeHollow': main_floor(), 'RidgeHollow_B1F': low_floor()}
    for t in CaveSet.ALL.values(): t.finish([c for c in C.values() if c.ts is t]); BAD.extend(t.log); t.write()
    p, c = 'RidgeHollow', C['RidgeHollow']; a = c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Daryl', 'TRAINER_HIKER_DARYL', 'I came for the rocks and stayed/for the song!', 'That was off key…', 'The big crystal in the lake/starts it. All the small ones/sing along.')
    s += trainer_block(p, 'Tanya', 'TRAINER_CRUSH_GIRL_TANYA', 'KOICHI trains in the dark. I/train on wet stone!', 'I slipped! That\'s my excuse!', 'KOICHI is up on the high road./There\'s a ladder right behind/him, if you can get past.')
    s += ball(p, 'ItemSpoon', 'ITEM_TWISTED_SPOON')
    s += read(p, 'Sign', 'RIDGE HOLLOW|High road: ladder to the CRYSTAL/ROOM. Low road: way through.')
    s += read(p, 'Sign2', 'RIDGE HOLLOW|Please don\'t shout.|Something might answer.')
    s += """%(e)sCrystal::
	lockall
	playse SE_GLASS_FLUTE
	waitse
	msgbox %(p)s_Text_Crystal
	releaseall
	end

%(p)s_Text_Crystal:
%(t)s

""" % dict(e=e, p=p, t=s_('You tap the great crystal.|A long, clear note rolls over the/lake. The small crystals hum back.|For a moment it sounds like wings.'))
    place(p, c, {e + 'Koichi': (*a['koichi'], L), e + 'Hiker': (*a['hiker'], L), e + 'ItemGem': a['gem'], e + 'ItemIron': a['iron']},
          [c.exits[0], c.exits[1], (*a['down'], 'MAP_RIDGE_HOLLOW_B1F', 0), (*a['down2'], 'MAP_RIDGE_HOLLOW_B1F', 1)],
          [trainer('OBJ_EVENT_GFX_HIKER', *a['t2'], e + 'Daryl', L, 4), trainer('OBJ_EVENT_GFX_CRUSH_GIRL', *a['t3'], e + 'Tanya', L, 3), item(*a['spoon'], p, 'ItemSpoon', 'FLAG_0x0B5'), gate_obj('rock', *a['rock'], 1)],
          [sign(*a['sign'], e + 'Sign'), sign(*a['sign2'], e + 'Sign2')] + around(c, 'bigcry', e + 'Crystal') +
          [hid(*a['h1'], 'ITEM_HARD_STONE', H + 'NAVEL_ROCK_SUMMIT_SACRED_ASH'), hid(*a['h2'], 'ITEM_MAX_REVIVE', H + 'FUCHSIA_CITY_MAX_REVIVE')],
          s, gates=[(a['rock'], [a['gem'], a['h2']])])
    p, c = 'RidgeHollow_B1F', C['RidgeHollow_B1F']; a = c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Laura', 'TRAINER_PSYCHIC_LAURA', 'Shh. The stones remember a song./Let me play it for you!', 'You broke my rhythm.', 'It\'s a lullaby. Someone sang it/to the sea, a long time ago.')
    s += read(p, 'Slab', 'Two wings are cut into the stone.|“When it flew over the ridge, the/mountain rang like a bell.|It has not stopped since.”')
    s += ball(p, 'ItemStone', 'ITEM_SHINY_STONE') + ball(p, 'ItemRare', 'ITEM_RARE_CANDY')
    place(p, c, warps=[(*c.ups[0], 'MAP_RIDGE_HOLLOW', 2), (*c.ups[1], 'MAP_RIDGE_HOLLOW', 3)],
          people=[trainer('OBJ_EVENT_GFX_HEX_MANIAC', *a['laura'], e + 'Laura', R, 3), item(*a['stone'], p, 'ItemStone', 'FLAG_0x0B2'), item(*a['rare'], p, 'ItemRare', 'FLAG_0x0B3')],
          signs=[sign(*a['slab'], e + 'Slab')], script=s, parent='RidgeHollow',
          enc=mons(7, ('BOLDORE', 42, 44), ('SWOOBAT', 42, 44), ('CARBINK', 42, 44), ('GOLBAT', 42, 44), ('CARBINK', 43, 45), ('BRONZONG', 43, 45), ('LAIRON', 43, 45), ('BOLDORE', 43, 45), ('LUNATONE', 44, 46), ('SOLROCK', 44, 46), ('CHIMECHO', 45, 47), ('NOIBAT', 45, 47)))
    for i in ('RIDGE_HOLLOW', 'RIDGE_HOLLOW_B1F'): water(i, ('GOLDUCK', 42, 45), ('SEAKING', 42, 45), ('LANTURN', 42, 45), ('WHISCASH', 43, 46), ('MILOTIC', 45, 46))
    for t, m in {'HIKER_DARYL': [('Gigalith', 45), ('Lairon', 45), ('Graveler', 46)], 'CRUSH_GIRL_TANYA': [('Medicham', 45), ('Hitmontop', 46)], 'PSYCHIC_LAURA': [('Chimecho', 45), ('Bronzong', 46), ('Kadabra', 46)]}.items(): set_party('TRAINER_' + t, m)
    if len(sys.argv) > 1:
        for n in C: picture(n, '%s/%s.png' % (sys.argv[1], n), 1)
        for n in C: picture(n, '%s/clean_%s.png' % (sys.argv[1], n), 1, people=False)


if __name__ == '__main__':
    main(); sys.exit(1 if BAD else 0)
