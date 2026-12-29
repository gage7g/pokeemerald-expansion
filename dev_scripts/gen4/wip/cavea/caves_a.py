#!/usr/bin/env python3
"""Shining Helix: Tidemark sea grotto, Gloamreach Tunnel, Hollowed Canyon dig site, Aegis Ruins, Whispering Hollow.
Run from the repo root AFTER maps_dune.py (and after the island scripts); safe to run again.
Tiles, drawing rules and prop art: cave4_a.py. With a folder as argument it also writes preview pictures there."""
import colorsys, json, os, sys
sys.path.insert(0, 'dev_scripts/gen4')
from cave4_a import *
from shmap import obj, trainer, warp, sign, npc_block, trainer_block, set_party, s_


def hsv(c):
    h, s, v = colorsys.rgb_to_hsv(*(q / 255 for q in c)); return h * 360, s, v
def rgb(h, s, v): return tuple(int(q * 255) for q in colorsys.hsv_to_rgb(h % 360 / 360, min(1, max(0, s)), min(1, max(0, v))))


def mixer(tab, v):
    """Colour from a light-to-dark list of (hue, saturation, brightness) picked by the old brightness v."""
    v = 1 - min(1, v); k = min(len(tab) - 1.001, max(0, v * (len(tab) - 1))); a, b = rgb(*tab[int(k)]), rgb(*tab[int(k) + 1]); t = k - int(k)
    return tuple(int(a[j] + (b[j] - a[j]) * t) for j in range(3))


def tint(floor, rock, other=lambda c, p, i: c, stairs=False, tones=4):
    """New colours for a FRLG cave set: its floor and its rock."""
    def go(c, p, i):
        v = max(c) / 255
        if c == (255, 0, 255) or max(c) < 10: return c
        if p in (8, 10, 11, 12) and i <= tones: return mixer(floor, v)
        if p == 8 or (p == 10 and i >= 9): return mixer(rock, v)
        if p == 10 and stairs: return mixer([(50, .28, 1.0), (45, .40, .90), (36, .48, .66), (28, .5, .42)], v)      # steps and daylight
        return other(c, p, i)
    return go


# ================================================================== tile sets
STONE = [(72, 56, 56), (112, 88, 72), (152, 128, 104), (184, 160, 128), (208, 192, 160), (240, 232, 208)]
WOOD = [(72, 48, 40), (112, 72, 48), (160, 104, 64), (192, 136, 80), (232, 184, 120)]
BONE = [(80, 56, 48), (152, 128, 104), (200, 176, 144), (232, 216, 184), (248, 240, 216)]
BLUE = [(48, 72, 128), (80, 120, 184), (168, 208, 240)]
FIRE = [(200, 72, 40), (240, 136, 48), (248, 200, 80), (248, 248, 192)]
STEEL = [(56, 56, 72), (96, 104, 120), (136, 144, 160), (176, 184, 200), (224, 232, 240)]
LAKE = [(48, 88, 176), (72, 128, 224), (120, 176, 240), (200, 232, 248)]                 # deep, mid, light, glint: near FRLG's water
SHADE = (56, 96, 192)


def ramp(t, n=6):
    """The rock colours of a set, dark to light."""
    c = sorted({v for v in t.pals[8][5:] if v != (248, 0, 248)}, key=sum); return [c[round(i * (len(c) - 1) / (n - 1))] for i in range(n)]


def common(t, sun, wood=WOOD, step=None):
    K = ramp(t, 5); fl = t.pic(FLOOR)
    t.props.update({'ladder': (ladder(wood), ['#', '.']), 'hole': (hole(K), ['#']), 'mouth': (mouth(K), ['#']), 'arch': (arch(K), ['#']), 'steps': (steps(step or ramp(t, 6)), ['####']), 'opening': (opening(fl, K, sun), solid(3, 2)), 'sign': (signpost(wood), ['#'])})
    t.props.update(rock_props(t.view)); return K


def moss_floor():
    """Quiet stone floor for the mossy tunnel: numbers 1-4, light to dark."""
    r = random.Random(4); g = [[2] * 16 for _ in range(16)]
    for x, y, w in ((1, 2, 5), (9, 6, 5), (3, 11, 4), (11, 14, 4)):
        for i in range(w): g[y][(x + i) % 16] = 3
        for i in range(w - 1): g[(y + 1) % 16][(x + i + 1) % 16] = 1
    for x, y in ((14, 2), (6, 7), (1, 14), (13, 10)): g[y][x] = 3
    return g


def sets():
    """One set per map (the two floors of a place share their look, not their tiles, so each has room for detail)."""
    for name in ('CaveTide', 'CaveTideRoom'): set_tide(name)
    for name in ('CaveGloam', 'CaveGloamLow'): set_gloam(name)
    for name in ('CaveDig', 'CaveDigLab'): set_dig(name)
    for name in ('CaveAegis', 'CaveAegisLow', 'CaveAegisShrine'): set_aegis(name)
    set_hollow('CaveHollow')


def set_tide(name):
    # -- Tidemark: warm sandy grotto, bright water
    rockt = [(28, .20, .92), (24, .32, .80), (16, .42, .62), (350, .40, .44), (320, .38, .30), (290, .4, .2)]
    t = CaveSet(name, 'gTileset_SeafoamIslands', tint([(46, .16, 1.0), (43, .28, .97), (36, .38, .80), (30, .40, .6)], rockt, stairs=True), {})
    K = common(t, [(255, 255, 224), (248, 240, 176), (240, 216, 136)])
    cor = [(120, 48, 72), (176, 64, 96), (224, 96, 120), (240, 144, 152), (255, 216, 208)]; yel = [(120, 72, 48), (176, 112, 56), (216, 152, 72), (240, 192, 104), (248, 232, 168)]
    earth = [K[0], K[1], (184, 152, 120), (208, 176, 136), (232, 208, 160)]
    weed = [(88, 120, 88), (120, 152, 96), (152, 184, 112), (184, 208, 136)]; t.bank = shore(earth, SHADE, (216, 240, 248)); t.ground = algae(weed)
    t.props.update({'pool*': [(tidepool(K, LAKE, earth, t.view, 1, s), ['#']) for s in (1, 4)], 'bigpool*': [(tidepool(K, LAKE, earth, t.view, 2, s, weed, cor), solid(2, 2)) for s in (2, 7)],
                    'coral*': [(coral(cor), ['#']), (coral(cor, 3), ['#']), (coral(cor, 2), ['#'])], 'coral2*': [(coral(yel, 1), ['#']), (coral(yel, 2), ['#']), (coral(yel), ['#'])],
                    'shell*': [(shell(cor), ['.']), (shell(yel, 1), ['.'])], 'boat': (rowboat(WOOD), solid(3, 2)), 'slab': (slab(STONE, 'wave'), ['#'])})


def set_gloam(name):
    # -- Gloamreach: mossy, dark, damp
    t = CaveSet(name, 'gTileset_CeruleanCave', tint([(225, .14, .70), (228, .17, .60), (230, .20, .51), (236, .25, .40)], [(110, .34, .66), (135, .36, .56), (155, .44, .44), (172, .54, .32), (195, .55, .22), (225, .5, .17)], tones=5), {}, floor=moss_floor(), stair=0x91, tones=5)
    gst = [(48, 48, 72), (80, 80, 104), (112, 112, 136), (144, 144, 168), (184, 184, 200), (216, 216, 224)]; K = common(t, [(248, 248, 216), (224, 232, 176), (168, 192, 144)], step=gst)
    cap = [(32, 64, 96), (40, 112, 144), (64, 168, 184), (112, 216, 216), (200, 248, 232)]; stem = [(72, 72, 96), (120, 128, 144), (176, 184, 184), (224, 224, 208)]
    earth = [(40, 56, 64), (56, 80, 80), (72, 104, 88), (96, 136, 96), (128, 168, 112)]
    t.bank = shore(earth, SHADE, (176, 216, 240)); t.ground = puddle([(64, 64, 88), (168, 176, 192)], [(56, 88, 128), (72, 112, 152), (96, 144, 176), (184, 216, 232)])
    W = [tuple(c) for c in WOOD] + [SHADE]
    t.props.update({'shroom*': [(mushrooms(cap, stem, 0), ['#']), (mushrooms(cap, stem, 3), ['#'])], 'shroom2*': [(mushrooms(cap, stem, 1), ['#']), (mushrooms(cap, stem, 0), ['#'])], 'shroom3*': [(mushrooms(cap, stem, 2), ['#']), (mushrooms(cap, stem, 3), ['#'])],
                    'bigshroom*': [(big_mushroom(cap, stem, 0), solid(2, 2)), (big_mushroom(cap, stem, 1), solid(2, 2))], 'spike*': [(spike(gst, 2, s), solid(1, 2)) for s in (0, 2)], 'deck': (deck(W), solid(2, 3)), 'deckl': (deck(W, 'l'), solid(1, 3)), 'deckr': (deck(W, 'r'), solid(1, 3)),
                    'post': (pillar(gst, 3).crop((0, 0, 16, 32)), solid(1, 2)), 'slab': (slab(gst, 'wave'), ['#']), 'trickle': (trickle(K, LAKE), ['##', '..'])})
    m = [(56, 88, 80), (72, 112, 88), (96, 144, 96)]
    for i in range(4): t.props['moss%d' % i] = (moss(m, i), ['.'])


def set_dig(name):
    # -- the dig site: red canyon earth, steel and wood. The lab below has its own set.
    red, soil = (200, 56, 48), [(80, 48, 40), (112, 64, 48), (144, 88, 56), (168, 112, 72), (232, 184, 120)]
    grime = soil
    if True:
        t = CaveSet(name, 'gTileset_Cave_Frlg', tint([(32, .30, .98), (27, .40, .84), (22, .48, .66), (18, .5, .5)], [(24, .30, .92), (18, .42, .82), (12, .54, .66), (4, .60, .44), (350, .52, .28), (330, .45, .18)]), {}, stack=True)
        K = common(t, [(255, 248, 208), (248, 224, 144), (240, 184, 104)]); t.ground = dirt(soil)
        glowc = (255, 232, 136)
        t.props.update({'heap*': [(heap(grime, k), ['##']) for k in (0, 1, 2)], 'bones*': [(bones(BONE), ['.']), (bones(BONE, 1), ['.'])], 'ammonite': (ammonite(BONE), ['.']), 'cart': (cart(STEEL, grime, WOOD), ['#']),
                        'crates*': [(crates(WOOD, k), solid(2, 2)) for k in (0, 1, 2, 3)], 'crate*': [(crates(WOOD, 1, 1), solid(1, 2)), (crates(WOOD, 0, 1), solid(1, 2))], 'railh': (rails(STEEL, WOOD), ['.']), 'raill': (rails(STEEL, WOOD, 'l'), ['#']), 'railr': (rails(STEEL, WOOD, 'r'), ['#']),
                        'lamp': (lamp(STEEL, FIRE[1:]), solid(1, 2)), 'console': (console(STEEL, [(40, 64, 80), (112, 216, 216)], [(88, 200, 104), red, FIRE[2]]), solid(3, 2)), 'banner': (banner(STEEL, red), ['#']), 'glow': {'lamp': (8, 29, 21, 12, glowc)}, 'noshadow': ('railh', 'crater', 'giant', 'gate')})
        if name == 'CaveDig':
            t.props.update({'giant': fitted(fossil(BONE, soil)), 'scaffold': (scaffold(WOOD, STEEL), solid(3, 3)), 'fence': (fence(WOOD), ['#']), 'fencel': (fence(WOOD, 'l'), ['#']), 'fencer': (fence(WOOD, 'r'), ['#']), 'fencev': (fence(WOOD, 'v'), ['#']),
                            'gate': (shutter(STEEL, FIRE[2]), solid(1, 2)), 'tent': (tent(BONE), solid(3, 2))})
        else: t.props.update({'crater': fitted(crater(soil, [(48, 128, 136), (128, 232, 224)])), 'tank': (tank(STEEL, [(48, 128, 160), (72, 168, 192), (120, 208, 216), (216, 248, 240)], BONE), solid(2, 3))})


def set_aegis(name):
    # -- Aegis: pale desert temple; the two lower floors share a set
    flag = [(120, 96, 80), (168, 144, 112), (200, 176, 144), (216, 200, 168), (232, 216, 184), (248, 240, 216)]
    if True:
        t = CaveSet(name, 'gTileset_NavelRock_Frlg', tint([(40, .27, .93), (36, .35, .82), (31, .42, .66), (26, .44, .5)], [(42, .20, .93), (38, .30, .84), (32, .42, .68), (24, .48, .48), (16, .48, .32), (5, .4, .2)], stairs=True), {})
        K = common(t, [(255, 255, 224), (248, 240, 184), (248, 216, 144)]); t.ground = flags(flag, flag[2])
        warm = (255, 200, 104)
        t.props.update({'pillar': (pillar(STONE), solid(1, 3)), 'broken*': [(pillar(STONE, 2, True, s), solid(1, 2)) for s in (1,)], 'stump': (pillar(STONE, 1, True, 4), ['#']), 'post': (pillar(STONE).crop((0, 0, 16, 32)), solid(1, 2)), 'guardian': (guardian(STONE, BLUE), solid(2, 3)),
                        'brazier': (brazier(STONE, FIRE), solid(1, 2)), 'altar': (altar(STONE, BLUE), solid(3, 2)), 'slab': (slab(STONE), ['#']), 'slab2': (slab(STONE, 'wing'), ['#']), 'slab3': (slab(STONE, 'wave'), ['#']),
                        'console': (console(STEEL, [(40, 64, 80), (112, 216, 216)], [(88, 200, 104), FIRE[0], FIRE[2]]), solid(3, 2)), 'crack*': [(crack([K[1], K[4]], s), ['.']) for s in (0, 1)],
                        'glow': {'brazier': (8, 27, 24, 15, warm)}, 'noshadow': ('crack', 'shieldfloor', 'door')})
        if name != 'CaveAegis': t.props.update({'door': (stone_door(STONE, BLUE), ['###']), 'shieldfloor': (shield_floor([(80, 64, 72), (216, 200, 168), (184, 160, 128), BLUE[1], BLUE[0], (224, 176, 80), (240, 232, 208), (184, 128, 64)]), ['.....'] * 5)})


def set_hollow(name):
    # -- Whispering Hollow: mauve rock, gold sand
    t = CaveSet(name, 'gTileset_RockTunnel', tint([(38, .28, .98), (34, .36, .84), (28, .42, .66), (22, .42, .5)], [(345, .18, .82), (335, .24, .72), (325, .30, .58), (310, .36, .42), (290, .42, .30), (275, .45, .2)], stairs=True), {})
    K = common(t, [(255, 248, 216), (248, 232, 160), (240, 200, 136)]); sto = [(64, 40, 72), (96, 64, 104), (136, 104, 136), (168, 136, 160), (200, 168, 184), (232, 208, 216)]
    gold = [(168, 120, 80), (208, 160, 96), (224, 184, 112), (232, 200, 128), (248, 224, 160)]; t.ground = sandy(gold)
    t.props.update({**{k: (stele(sto, 3, k, i), solid(1, 3)) for i, k in enumerate(('eye', 'wing', 'shield', 'wave'))}, 'stone*': [(stele(sto, 2, None, s), solid(1, 2)) for s in (6, 8)], 'spike*': [(spike(sto, 2, s), solid(1, 2)) for s in (0, 2)], 'spikes*': [(spike(sto, 1, s), ['#']) for s in (1, 4)],
                    'bones*': [(bones(BONE), ['.']), (bones(BONE, 1), ['.'])], 'wind': (ripples((gold[4], gold[0]), 3, 2, 3), ['...', '...']), 'wind2': (ripples((gold[4], gold[0]), 2, 1, 8), ['..']), 'gap': (rift(ramp(t, 5), (208, 232, 240)), ['#']), 'noshadow': ('wind', 'wind2')})


# ================================================================== floor plans
# Every plan returns the cave with its places in c.at (name -> x, y); hold() keeps rubble off them.
def spots(c, **at):
    c.at = at
    for x, y in at.values(): c.hold(x, y)


def tide_main():
    c = Cave(48, 35, CaveSet.ALL['CaveTide'], seed=11, tall=(1, 2))
    c.exit(13, 29)
    c.blob(13, 25, 9, 5); c.blob(27, 24, 9, 5); c.path([(13, 25), (28, 24)], 6)                # beach by the door
    c.blob(38, 18, 6, 6, rough=.15); c.path([(28, 24), (38, 20)], 5)                            # east shore
    c.blob(10, 15, 6, 6); c.path([(12, 24), (9, 15)], 5); c.blob(20, 10, 9, 4)                  # west and north
    c.path([(28, 9), (36, 13)], 4)
    c.blob(25, 16, 9, 5, 1); c.blob(26, 16, 8, 5, 0, rough=.16)                                 # the lagoon
    c.waterfall(24, 6, 3, 5)
    c.blob(27, 16, 3, 2, 1, rough=.25)                                                          # islet
    c.blob(10, 12, 7, 6, 2, rough=.15); c.blob(17, 8, 6, 3, 2, rough=.1); c.rect(4, 6, 21, 9, 2, only=(1,)); c.rect(28, 8, 31, 11, 1)   # the high ledge
    c.rect(37, 3, 43, 6, 1); c.narrow(40, 8, 10)                                                # behind the cracked rock
    c.rect(18, 27, 24, 30, 1); c.blob(19, 27, 2.6, 1.6, 9, rough=.1)
    c.door(31, 8)
    c.sand(12, 26, 4, 2.2); c.sand(35, 22, 3.5, 2.5); c.sand(9, 10, 3, 2)
    c.stairs(9, 18, 2); c.settle()
    spots(c, item=(7, 9), ledge=(21, 8), hiker=(30, 25), kid=(16, 21), islet=(27, 16), nook=(42, 4), rock=(40, 9), h1=(41, 20), h2=(6, 13), h3=(38, 14), sign=(11, 28), falls=(29, 11), shells=(22, 29))
    c.terraces(); c.draw()
    c.post(*c.at['sign']); c.prop('boat', 19, 23); c.prop('bigpool', 35, 23); c.prop('pool', 7, 26); c.prop('bigpool', 14, 23); c.prop('pool', 40, 16)
    for n, x, y in (('coral', 33, 23), ('coral2', 37, 22), ('coral', 15, 19), ('coral2', 9, 27), ('shell', 24, 23), ('shell', 11, 23), ('shell', 36, 16), ('coral', 24, 26), ('coral2', 14, 9), ('shell', 41, 5), ('coral', 32, 11), ('coral2', 13, 25)): c.prop(n, x, y)
    c.bits.append((['pebbles'], 9, 3))
    c.rubble(.5, extra={'coral': .06, 'coral2': .06})
    return c


def tide_secret():
    c = Cave(28, 24, CaveSet.ALL['CaveTideRoom'], seed=5, tall=(1, 2))
    c.exit(13, 18)
    c.blob(13, 12, 9, 6, 1, rough=.15); c.rect(11, 14, 15, 18, 1)
    c.blob(18, 10, 4, 3, 0, rough=.12); c.rect(16, 7, 20, 9, 0, only=(1, 9)); c.waterfall(17, 4, 2, 4)
    c.blob(8, 9, 4, 3.5, 2, rough=.1)
    c.sand(9, 14, 2.5, 1.6); c.stairs(8, 12, 1)
    c.settle()
    spots(c, item=(7, 9), slab=(12, 9), h1=(19, 14), boat=(9, 14), old=(14, 14))
    c.terraces(); c.draw()
    c.prop('boat', 6, 14); c.prop('slab', *c.at['slab']); c.prop('pool', 16, 15); c.prop('coral', 13, 9); c.prop('coral2', 13, 8); c.prop('shell', 12, 13); c.prop('coral', 5, 13); c.prop('coral2', 20, 13)
    c.rubble(.5, extra={'coral': .1, 'coral2': .1})
    return c


def gloam_main():
    c = Cave(56, 40, CaveSet.ALL['CaveGloam'], seed=21, tall=(1, 2))
    c.exit(8, 34); c.exit(47, 34)
    c.blob(9, 30, 6, 4); c.path([(9, 30), (8, 21), (13, 17)], 5); c.blob(9, 20, 5, 4)            # marsh side
    c.blob(18, 14, 8, 5); c.path([(18, 12), (28, 9)], 5); c.blob(43, 12, 8, 6)                    # north galleries
    c.path([(45, 15), (47, 28)], 5); c.blob(47, 29, 6, 5)                                       # canyon side
    c.path([(12, 22), (20, 23)], 5); c.path([(36, 24), (47, 25)], 5)                              # down to the pool
    c.blob(28, 24, 10, 7, 0, rough=.16); c.rect(18, 21, 20, 25, 1); c.rect(36, 22, 38, 26, 1)
    c.blob(29, 23, 2.4, 1.9, 1, rough=0); c.blob(26, 30, 3.4, 1.6, 1, rough=0)                       # islet, and a shore only SURF gets to
    c.blob(17, 12, 7, 5, 2, rough=.15); c.path([(18, 9), (31, 8)], 7, 2); c.blob(42, 10, 8, 5, 2, rough=.15); c.path([(31, 8), (42, 10)], 7, 2)   # the high road
    c.rect(3, 9, 8, 12, 1); c.narrow(6, 14, 17)                                                    # strength nook
    c.blob(23, 9, 1.8, 1.2, 9, rough=0); c.blob(35, 7, 2, 1.3, 9, rough=0)
    c.blob(49, 21, 2.2, 1.6, 9, rough=0); c.blob(10, 24.5, 1.8, 1.4, 9, rough=0)
    c.sand(7, 27, 3, 2); c.sand(15, 20, 3.5, 2); c.sand(46, 19, 2.5, 3); c.sand(41, 24, 3, 1.6); c.sand(47, 31, 3, 1.5); c.sand(28, 9, 3, 1.5)
    c.stairs(16, 17, 2); c.stairs(43, 15, 2); c.settle()
    spots(c, down=(47, 9), up2=(29, 23), hiker=(12, 30), rope=(5, 21), t1=(29, 7), t2=(45, 22), t3=(39, 23), nook=(4, 10), boulder=(6, 16), h1=(26, 30), h2=(12, 11), h3=(51, 29), item2=(25, 30), sign1=(10, 33), sign2=(45, 33), item3=(38, 9))
    c.downs += [c.at['down'], c.at['up2']]
    c.terraces(); c.draw()
    c.post(*c.at['sign1']); c.post(*c.at['sign2']); c.bridge([(x, 23) for x in range(18, 40) if c.lv[23][x] == 0])
    for n, x, y in (('bigshroom', 24, 6), ('bigshroom', 13, 22), ('bigshroom', 48, 23), ('spike', 20, 9), ('spike', 33, 10), ('spike', 39, 6), ('spike', 21, 10), ('spike', 51, 26), ('spike', 5, 28), ('shroom3', 26, 7), ('shroom', 15, 23), ('shroom2', 12, 23), ('shroom', 48, 25), ('shroom2', 51, 25), ('shroom3', 19, 21), ('shroom', 37, 26), ('shroom', 7, 10), ('shroom2', 27, 29), ('shroom3', 30, 24)): c.prop(n, x, y)
    c.on_walls('trickle', 5)
    c.bits.append((['moss0', 'moss1', 'moss2', 'moss3'], 34, 3))
    c.rubble(.6, extra={'shroom': .07, 'shroom2': .07, 'shroom3': .05})
    return c


def gloam_low():
    c = Cave(48, 38, CaveSet.ALL['CaveGloamLow'], seed=33, tall=(1, 2))
    c.blob(39, 10, 6, 4); c.path([(39, 10), (38, 21)], 5); c.blob(36, 23, 8, 6)
    c.blob(18, 22, 13, 9, 1, rough=.18); c.path([(36, 23), (21, 23)], 6)                          # the glowing garden
    c.blob(12, 9, 6, 4); c.path([(12, 9), (14, 17)], 4)
    c.path([(26, 27), (37, 31)], 4); c.blob(22, 24, 6.5, 5, 0, rough=.2); c.blob(22, 23.5, 2.4, 2.4, 1, rough=0); c.rect(23, 23, 29, 25, 1)
    c.blob(9, 20, 5, 4, 2, rough=.15); c.blob(38, 25, 6, 4, 2, rough=.12)
    c.up(39, 8); c.up(22, 24, free=True)
    c.rect(31, 4, 35, 12, 9); c.rect(26, 5, 30, 9, 1); c.narrowh(8, 20, 24); c.rect(16, 6, 18, 9, 1)
    c.blob(30, 18, 2.4, 1.6, 9, rough=0); c.blob(24, 16, 2.4, 1.4, 9, rough=0); c.blob(38, 16, 1.7, 1.3, 9, rough=0)
    c.sand(17, 15, 3, 2); c.sand(31, 23, 3, 2); c.sand(9, 28, 3, 1.6); c.sand(39, 11, 2.5, 1.5)
    c.stairs(9, 24, 2); c.stairs(37, 28, 2); c.settle()
    spots(c, rock=(22, 8), nook=(29, 7), t1=(36, 19), old=(15, 18), item1=(7, 19), item2=(41, 24), h1=(29, 28), h2=(9, 8), h3=(33, 29), slab=(12, 7))
    c.terraces(); c.draw()
    for n, x, y in (('bigshroom', 15, 13), ('bigshroom', 27, 18), ('bigshroom', 30, 21), ('bigshroom', 6, 25), ('bigshroom', 28, 5), ('bigshroom', 9, 17), ('spike', 42, 11), ('spike', 10, 10), ('spike', 38, 22), ('shroom3', 17, 14), ('shroom2', 28, 20), ('shroom3', 32, 22), ('shroom2', 8, 26), ('shroom3', 30, 6), ('shroom', 27, 6), ('shroom3', 16, 9), ('shroom', 8, 18), ('shroom2', 21, 24)): c.prop(n, x, y)
    c.ladder_post(*c.free[0]); c.prop('slab', *c.at['slab'])
    c.on_walls('trickle', 4)
    c.bits.append((['moss0', 'moss1', 'moss2', 'moss3'], 26, 3))
    c.rubble(.55, extra={'shroom': .14, 'shroom2': .14, 'shroom3': .1})
    return c


def dig_main():
    c = Cave(58, 42, CaveSet.ALL['CaveDig'], seed=41, tall=(1, 2))
    c.exit(28, 36)
    c.blob(28, 33, 8, 4, rough=.12); c.rect(13, 15, 43, 30, 1); c.blob(13, 22, 6, 8, rough=.15); c.blob(44, 22, 6, 8, rough=.15)      # the great pit
    c.blob(28, 14, 14, 5, rough=.12)
    c.blob(9, 14, 6, 7, 2, rough=.12); c.path([(9, 10), (20, 9)], 7, 2); c.blob(47, 15, 6, 7, 2, rough=.12); c.path([(47, 10), (34, 9)], 7, 2)  # work decks
    c.path([(19, 9), (35, 9)], 7, 2)
    c.rect(5, 33, 13, 36, 1); c.rect(14, 30, 19, 33, 9); c.rect(14, 36, 19, 38, 9); c.rect(14, 34, 20, 35, 1)      # locked store room by the door
    c.rect(47, 33, 53, 36, 1); c.narrow(50, 29, 31); c.path([(46, 26), (50, 27)], 3)                                 # smash corner
    c.blob(18, 9, 1.8, 1.2, 9, rough=0); c.blob(39, 8.5, 1.8, 1.2, 9, rough=0)
    c.sand(28, 22, 11.5, 5, rough=.12); c.sand(46, 13, 2.5, 2); c.sand(10, 26, 2.6, 1.6); c.sand(40, 32, 2, 1.2)
    c.stairs(11, 21, 2); c.stairs(44, 21, 2); c.stairs(27, 12, 3); c.settle()
    spots(c, down=(28, 7), down2=(8, 34), g1=(20, 30), g2=(36, 29), g4=(12, 24), g5=(44, 25), g6=(21, 10), g7=(36, 10), rev=(5, 15), nug=(51, 14), item3=(49, 34), h1=(49, 23), h2=(8, 24), h3=(11, 36), gate=(16, 34), sign=(30, 34), worker=(37, 20), rock=(50, 30), item4=(5, 34))
    c.downs += [c.at['down'], c.at['down2']]
    c.terraces(); c.draw()
    c.nop |= {(x, 30) for x in range(20, 27)} | {(x, 29) for x in range(30, 37)}; c.post(*c.at['sign']); c.prop('giant', 24, 19); c.prop('scaffold', 20, 14); c.prop('scaffold', 33, 14); c.prop('scaffold', 32, 24)
    for x in (18, 19, 20, 21, 22, 23, 24, 32, 33, 34, 35, 36, 37, 38): c.prop('fencel' if x in (18, 32) else 'fencer' if x in (24, 38) else 'fence', x, 28)
    for y in (19, 20, 21, 22, 23, 24): c.prop('fencev', 15, y); c.prop('fencev', 41, y)
    for x in range(22, 36): c.prop('raill' if x == 22 else 'railr' if x == 35 else 'railh', x, 31)
    c.prop('cart', 33, 31, force=True); c.prop('cart', 24, 31, force=True)
    for x in range(22, 34): c.prop('raill' if x in (22, 30) else 'railr' if x in (26, 33) else 'railh', x, 6) if x not in (27, 28, 29) else 0
    c.prop('cart', 25, 6, force=True)
    for n, x, y in (('lamp', 23, 18), ('lamp', 32, 18), ('lamp', 18, 24), ('lamp', 38, 24), ('lamp', 25, 33), ('lamp', 25, 10), ('lamp', 31, 10), ('heap', 17, 20), ('heap', 36, 21), ('heap', 28, 26), ('heap', 9, 26), ('heap', 47, 13), ('bones', 21, 24), ('bones', 35, 19), ('ammonite', 22, 21), ('ammonite', 34, 23), ('ammonite', 30, 18), ('ammonite', 46, 14), ('ammonite', 10, 25),
                    ('crates', 39, 17), ('crate', 38, 18), ('crate', 46, 23), ('crates', 8, 11), ('crates', 6, 11), ('crate', 10, 11), ('crates', 48, 10), ('crates', 32, 33), ('crate', 34, 33), ('tent', 9, 16), ('tent', 45, 17), ('banner', 26, 33), ('banner', 30, 12 - 2), ('crates', 11, 33), ('crates', 6, 35), ('crate', 5, 35), ('crates', 48, 35), ('bones', 52, 35), ('ammonite', 52, 33), ('gate', 16, 34), ('desk', 34, 7)):
        if n == 'desk': n = 'console'
        c.prop(n, x, y)
    c.bits.append((['pebbles'], 16, 3))
    c.rubble(.4)
    return c


def dig_low():
    c = Cave(50, 42, CaveSet.ALL['CaveDigLab'], seed=52, tall=(1, 2))
    c.rect(19, 31, 32, 36, 1); c.up(26, 32)                                                      # landing
    c.rect(4, 23, 18, 32, 1); c.rect(32, 23, 46, 32, 1); c.path([(19, 34), (12, 30)], 4); c.path([(32, 34), (39, 30)], 4)     # labs left and right
    c.rect(6, 15, 44, 21, 1); c.rect(9, 21, 13, 24, 1); c.rect(37, 21, 41, 24, 1); c.rect(17, 6, 34, 16, 1)
    c.rect(15, 21, 35, 30, 9); c.rect(22, 21, 29, 26, 1)                                          # store hall in the middle
    c.blob(25, 9, 11, 6, 2, rough=.08); c.rect(33, 7, 45, 11, 2); c.rect(37, 6, 45, 11, 2); c.up(42, 7, lv=2)   # Gene's hall and private ladder
    c.rect(4, 6, 11, 10, 1); c.narrow(8, 12, 14)
    c.sand(25, 8, 5, 2.4, rough=.1); c.sand(11, 30, 3, 1.4)
    c.stairs(24, 13, 3); c.settle()
    spots(c, g3=(25, 17), gene=(25, 11), g8=(11, 19), g9=(39, 19), sci=(38, 28), panel=(38, 9), rock=(8, 13), nook=(6, 8), item2=(5, 30), h1=(45, 30), h2=(20, 35), h3=(33, 9), notes=(12, 28), notes2=(42, 28), sci2=(9, 28), g10=(25, 24))
    c.terraces(); c.draw()
    c.prop('crater', 23, 7)
    for n, x, y in (('tank', 5, 23), ('tank', 7, 23), ('tank', 12, 22), ('console', 11, 27), ('console', 5, 27), ('tank', 36, 22), ('tank', 41, 23), ('tank', 43, 23), ('console', 41, 27), ('crates', 37, 30), ('crates', 39, 30), ('crate', 41, 30),
                    ('crates', 22, 22), ('crates', 24, 21), ('crates', 28, 22), ('crates', 22, 24), ('crate', 27, 21), ('crate', 29, 24), ('crates', 7, 16), ('crates', 9, 16), ('crate', 43, 16), ('crates', 41, 16), ('console', 18, 7), ('console', 29, 7), ('tank', 16, 9), ('lamp', 21, 9), ('lamp', 28, 9), ('lamp', 22, 16), ('lamp', 28, 16),
                    ('banner', 23, 32), ('banner', 28, 32), ('banner', 22, 18), ('banner', 28, 18), ('console', 38, 8), ('heap', 21, 6), ('bones', 28, 7), ('ammonite', 10, 30), ('ammonite', 5, 7), ('bones', 9, 8), ('cart', 31, 33), ('railh', 30, 33), ('raill', 29, 33), ('crates', 16, 17), ('crates', 33, 17), ('lamp', 14, 16), ('lamp', 36, 16)):
        c.prop(n, x, y)
    c.bits.append((['pebbles'], 12, 3))
    c.rubble(.35)
    return c


def aegis_main():
    c = Cave(49, 44, CaveSet.ALL['CaveAegis'], seed=61, tall=(1, 2)); m = 24
    c.exit(m, 39)
    c.rect(m - 6, 33, m + 6, 39, 1); c.rect(m - 9, 14, m + 9, 34, 1)                                # nave
    c.rect(m - 9, 7, m + 9, 17, 2)                                                                # dais
    for s in (-1, 1):
        R = lambda a, y0, b, y1, k: c.rect(*(min(m + s * a, m + s * b), y0, max(m + s * a, m + s * b), y1, k))
        R(13, 20, 20, 32, 1); R(9, 25, 14, 28, 1); R(13, 7, 20, 13, 1); c.narrow(m + s * 17, 15, 18)             # side halls, back rooms
        R(15, 28, 20, 32, 2); 
    c.stairs(m - 18, 30, 1) if 0 else None
    c.patch |= {(x, y) for y in range(19, 38) for x in range(m - 2, m + 3)} | {(x, y) for y in range(26, 28) for x in range(m - 14, m + 15)} | {(x, y) for y in range(9, 15) for x in range(m - 3, m + 4)}
    for s in (-1, 1): c.rect(min(m + s * 13, m + s * 20), 28, max(m + s * 13, m + s * 20), 32, 1)
    c.stairs(m - 1, 17, 3); c.settle()
    spots(c, down=(m, 10), g1=(m - 12, 26), g2=(m + 12, 26), rare=(m - 19, 31), star=(m + 19, 31), g4=(m, 22), rockw=(m - 17, 17), rocke=(m + 17, 16), nookw=(m - 19, 12), nooke=(m + 18, 9), h1=(m - 20, 21), h2=(m + 20, 21), h3=(m - 5, 38), maniac=(m + 6, 33), s1=(m - 7, 19), s2=(m + 7, 19))
    c.downs.append(c.at['down'])
    c.terraces(); c.draw()
    for s in (-1, 1):
        for i, y in enumerate((20, 24, 30, 35)):
            n = 'broken' if (s, y) in ((-1, 30), (1, 24)) else 'pillar'
            c.prop(n, m + s * 4, y - 1 if n == 'pillar' else y)
        c.prop('guardian', m + s * 7 - (1 if s < 0 else 0), 21); c.prop('guardian', m + s * 5 - (1 if s < 0 else 0), 9)
        c.prop('brazier', m + s * 3, 15 - 3); c.prop('brazier', m + s * 8, 8); c.prop('brazier', m + s * 3, 18)
        c.prop('brazier', m + s * 14, 20); c.prop('brazier', m + s * 19, 20); c.prop('pillar', m + s * 7, 10); c.prop('slab' if s < 0 else 'slab2', m + s * 7, 19)
        c.prop('pillar', m + s * 14, 22); c.prop('broken' if s < 0 else 'pillar', m + s * 19, 24); c.prop('stump', m + s * 14, 30); c.prop('stump', m + s * 8, 31)
        c.prop('pillar', m + s * 14, 8); c.prop('broken', m + s * 20, 11)
    for n, x, y in (('console', m + 15, 29), ('crack', m - 5, 29), ('crack', m + 3, 23), ('crack', m - 16, 28), ('crack', m + 6, 27), ('crack', m - 1, 33), ('crack', m + 2, 13), ('altar', m - 19, 8), ('stump', m - 7, 34)): c.prop(n, x, y)
    c.rubble(.35)
    return c


def aegis_low():
    c = Cave(47, 45, CaveSet.ALL['CaveAegisLow'], seed=71, tall=(1, 2)); m = 23
    c.rect(m - 6, 27, m + 6, 32, 1); c.up(m + 8, 24)
    c.rect(m - 18, 24, m + 18, 28, 1); c.rect(m - 18, 6, m - 14, 25, 1); c.rect(m + 14, 6, m + 18, 25, 1); c.rect(m - 18, 6, m + 18, 9, 1)   # square gallery
    c.rect(m - 9, 13, m + 9, 20, 1); c.rect(m - 9, 13, m + 9, 16, 2); c.rect(m - 1, 20, m + 1, 24, 1)                                         # the inner hall
    c.rect(m - 4, 36, m + 4, 40, 1); c.narrow(m, 33, 35)
    c.patch |= {(x, y) for y in range(25, 27) for x in range(m - 17, m + 18)} | {(x, y) for y in range(7, 9) for x in range(m - 17, m + 18)} | {(x, y) for y in range(7, 27) for x in (m - 17, m - 16, m - 15, m + 15, m + 16, m + 17)}
    c.stairs(m - 1, 16, 3); c.settle()
    spots(c, down=(m, 14), g5=(m - 16, 16), g6=(m + 16, 16), sci=(m + 10, 27), t1=(m - 10, 6), t2=(m + 10, 6), t3=(m - 18, 20), t4=(m + 18, 12), h1=(m - 18, 9), h2=(m + 18, 24), h3=(m - 9, 19), rock=(m, 34), nook=(m - 3, 38), nook2=(m + 3, 38), keeper=(m - 3, 25), door=(m, 22), hall=(m + 8, 19))
    c.downs.append(c.at['down'])
    c.terraces(); c.draw()
    for s in (-1, 1):
        c.prop('guardian', m + s * 3 - (1 if s < 0 else 0), 24); c.prop('brazier', m + s * 5, 24); c.prop('brazier', m + s * 6, 13); c.prop('brazier', m + s * 6, 18)
        for x in (10, 13): c.prop('pillar', m + s * x, 23) if 0 else None
        c.prop('pillar', m + s * 3, 12 + 1); c.prop('stump', m + s * 3, 18); c.prop('brazier', m + s * 6, 6); c.prop('guardian', m + s * 3 - (1 if s < 0 else 0), 6)
        c.prop('stump', m + s * 14, 12); c.prop('stump', m + s * 14, 20); c.prop('broken' if s > 0 else 'stump', m + s * 18, 14 if s > 0 else 14); c.prop('pillar', m + s * 14, 6); c.prop('brazier', m + s * 5, 30 - 2)
    for n, k in (('slab', 't1'), ('slab2', 't2'), ('slab3', 't3'), ('slab', 't4')): c.prop(n, *c.at[k])
    for n, x, y in (('door', m - 1, 22), ('console', m + 11, 23 + 1), ('crack', m - 5, 26), ('crack', m + 12, 8), ('crack', m - 16, 19), ('crack', m + 4, 19), ('altar', m - 1, 39)): c.prop(n, x, y)
    c.rubble(.3)
    return c


def aegis_shrine():
    c = Cave(37, 37, CaveSet.ALL['CaveAegisShrine'], seed=81, tall=(1, 2)); m = 18
    c.rect(m - 7, 24, m + 7, 31, 1); c.rect(m - 11, 18, m + 11, 25, 1); c.rect(m - 11, 8, m + 11, 19, 2); c.rect(m - 7, 5, m + 7, 9, 2); c.rect(m - 7, 24, m + 7, 31, 1)
    c.up(m - 5, 28, free=True)
    c.patch |= {(x, y) for y in range(21, 31) for x in range(m - 1, m + 2)}
    c.stairs(m - 1, 19, 3); c.settle()
    spots(c, vector=(m, 9), g3=(m, 24), h1=(m + 10, 10), g9=(m + 6, 28), stone=(m, 8), h2=(m - 11, 24))
    c.terraces(); c.draw()
    c.ladder_post(*c.free[0]); c.prop('altar', m - 1, 6); c.prop('shieldfloor', m - 2, 10)
    for s in (-1, 1):
        c.prop('guardian', m + s * 5 - (1 if s < 0 else 0), 6); c.prop('brazier', m + s * 3, 6); c.prop('pillar', m + s * 9, 9); c.prop('pillar', m + s * 9, 14); c.prop('pillar', m + s * 5, 14); c.prop('brazier', m + s * 3, 17)
        c.prop('brazier', m + s * 3, 21); c.prop('guardian', m + s * 6 - (1 if s < 0 else 0), 21); c.prop('broken' if s < 0 else 'pillar', m + s * 10, 22); c.prop('stump', m + s * 3, 27); c.prop('stump', m + s * 3, 30)
    for n, x, y in (('console', m + 6, 11), ('crack', m - 6, 12), ('crack', m + 3, 25), ('crack', m - 9, 18 - 1)): c.prop(n, x, y)
    c.rubble(.25)
    return c


def hollow():
    c = Cave(50, 45, CaveSet.ALL['CaveHollow'], seed=91, tall=(1, 2))
    c.exit(15, 39)
    c.blob(15, 35, 7, 4); c.path([(15, 35), (13, 27), (20, 22)], 5)
    c.blob(23, 21, 11, 8, rough=.12)                                                             # the ring of stones
    c.blob(40, 25, 6, 7); c.path([(27, 23), (40, 25)], 5)                                        # Foster's side
    c.blob(39, 22, 5, 5, 2, rough=.15); c.blob(8, 18, 5, 7, 2, rough=.12); c.rect(7, 19, 12, 22, 2)
    c.blob(24, 6, 6, 3, 1, rough=.1); c.narrow(24, 9, 12)                                          # the stuffed way north
    c.blob(32, 35, 5, 3); c.path([(39, 30), (33, 34)], 3)
    c.rect(42, 34, 46, 38, 1); c.narrowh(35, 38, 40); c.rect(35, 34, 36, 36, 1)
    c.blob(33, 28.5, 1.8, 1.4, 9, rough=0)
    c.sand(23, 21, 7, 4.5, rough=.12); c.sand(32, 35, 3.5, 2); c.sand(14, 32, 3.5, 2.5); c.sand(24, 5, 3, 1.4)
    c.stairs(38, 27, 2); c.stairs(9, 25, 2); c.settle()
    spots(c, foster=(31, 24), old=(17, 26), orb=(24, 4), boulder=(24, 12), nug=(27, 6), hard=(6, 14), rope=(43, 28), man2=(39, 20), item=(44, 36), rock=(39, 35), item2=(9, 16), h4=(29, 36), h5=(44, 35))
    c.hold(24, 8, 1); c.hold(24, 7, 1)
    c.terraces(); c.draw()
    for n, x, y in (('eye', 18, 15), ('wing', 28, 15), ('shield', 18, 21), ('wave', 28, 21), ('stone', 23, 14), ('stone', 23, 25), ('stone', 9, 13), ('stone', 14, 35 - 2), ('stone', 19, 34), ('stone', 32, 32)): c.prop(n, x, y)
    c.prop('wind', 20, 20); c.prop('wind2', 25, 18); c.prop('wind2', 24, 23); c.prop('wind', 13, 31); c.prop('wind2', 31, 35); c.prop('bones', 16, 18); c.prop('bones', 36, 20); c.prop('bones', 28, 33); c.prop('bones', 45, 37)
    for n, x, y in (('spike', 13, 28), ('spike', 33, 23), ('spike', 21, 5), ('spike', 41, 30), ('spikes', 14, 29), ('spikes', 32, 25), ('spike', 9, 34)): c.prop(n, x, y)
    c.at['gap'] = (c.on_walls('gap', 1, (17, 9, 23, 15)) or [(0, 0)])[0]; c.on_walls('gap', 3, seed=2)
    c.bits.append((['pebbles'], 14, 3))
    c.rubble(.5, extra={'spikes': .12})
    return c


PLANS = {'TidemarkWoods_Cave': tide_main, 'TidemarkWoods_CaveSecret': tide_secret, 'GloamreachTunnel': gloam_main, 'GloamreachTunnel_B1F': gloam_low,
         'HollowedCanyon_DigSite': dig_main, 'HollowedCanyon_DigSite_B1F': dig_low, 'AegisRuins': aegis_main, 'AegisRuins_B1F': aegis_low, 'AegisRuins_Shrine': aegis_shrine, 'WhisperingHollow': hollow}


# ================================================================== people, items, words
H, I = 'FLAG_HIDDEN_ITEM_', 'FLAG_HIDE_'
INDOOR = 'gMapGroup_IndoorTidemark'


def ball(p, label, item): return '%s_EventScript_%s::\n\tfinditem %s\n\tend\n\n' % (p, label, item)
def item(x, y, p, label, flag): return obj('OBJ_EVENT_GFX_ITEM_BALL', x, y, '%s_EventScript_%s' % (p, label), flag=flag)
def hid(x, y, it, flag): return {'type': 'hidden_item', 'x': x, 'y': y, 'elevation': 3, 'item': it, 'flag': flag, 'quantity': 1, 'underfoot': False}
def read(p, label, text): return npc_block(p, label, text, 'MSGBOX_SIGN')
def around(c, prop, script):
    """Read a big thing from every side you can stand on."""
    return [sign(x, y, script) for (x, y), n in sorted(c.over.items()) if n == prop and c.col[y][x] and any(c.walk(x + i, y + j) for i, j in W4)]
def gate_obj(kind, x, y, n):
    g, s = {'rock': ('OBJ_EVENT_GFX_BREAKABLE_ROCK_FRLG', 'EventScript_RockSmash'), 'boulder': ('OBJ_EVENT_GFX_PUSHABLE_BOULDER_FRLG', 'EventScript_StrengthBoulder')}[kind]
    return obj(g, x, y, s, 'MOVEMENT_TYPE_LOOK_AROUND', flag='FLAG_TEMP_%X' % (0x10 + n))


MARK = '@ --- caves_a additions ---'
BAD = []


def place(name, c, at=None, warps=(), people=(), signs=(), script='', onload='', parent=None, gates=(), surf=(), enc=None, moved=(), opens=(), **head):
    """Write one map: at = {old script name: (x, y[, movement])}; gates = [((x, y) of the gate, [places behind it])]."""
    f = 'data/maps/%s/' % name; lid = 'LAYOUT_' + maptool_id(name)
    if parent:
        q = json.load(open('data/maps/%s/map.json' % parent))
        m = dict(q, id='MAP_' + maptool_id(name), name=name, layout=lid, object_events=[], warp_events=[], coord_events=[], bg_events=[]); old = name + '_MapScripts::\n\t.byte 0\n'
    else:
        m = json.load(open(f + 'map.json')); old = open(f + 'scripts.inc').read()
        if MARK in old:                                               # take out what we added last time
            old, mine = old.split(MARK); m['object_events'] = [o for o in m['object_events'] if o['script'] + '::' not in mine]
        old = old.rstrip('\n') + '\n'
        m['object_events'] = [o for o in m['object_events'] if not o['script'].startswith('EventScript_')]
        m['object_events'] = [o for o in m['object_events'] if o['script'] not in moved]      # these people now live on another floor
        names = {o['script'] for o in m['object_events']}
        assert names == set(at or {}), (name, names ^ set(at or {}))
        for o in m['object_events']:
            v = at[o['script']]; o['x'], o['y'] = v[:2]
            if len(v) > 2: o['movement_type'] = v[2]
    m.update(head)
    if onload:
        body = '\t.byte 0\n'; k = name + '_MapScripts::\n'
        ins = '\tmap_script MAP_SCRIPT_ON_LOAD, %s_OnLoad\n' % name
        if ins not in old: assert k + body in old, name; old = old.replace(k + body, k + ins + body, 1)
        script = '%s_OnLoad:\n%s\tend\n\n' % (name, onload) + script
    m['object_events'] += list(people)
    m['bg_events'] = list(signs)
    if parent: m['warp_events'] = []
    ws = list(warps)
    m['warp_events'] = m['warp_events'][:0 if parent else sum(1 for w in ws if len(w) == 2)]
    for i, w in enumerate(ws):
        x, y = w[:2]
        if len(w) == 2: m['warp_events'][i].update(x=x, y=y)
        else: m['warp_events'].append(warp(x, y, w[2], w[3]))
    for w in m['warp_events']: w['elevation'] = c.el[w['y']][w['x']]
    for o in m['object_events'] + [b for b in m['bg_events'] if b['type'] == 'hidden_item']: o['elevation'] = c.el[o['y']][o['x']]
    d = 'data/layouts/' + name; os.makedirs(d, exist_ok=True)
    maptool.write_blocks(d + '/map.bin', c.blocks()); maptool.write_blocks(d + '/border.bin', [[0x291 | 0x400] * 2] * 2)
    shmap.add_layout(lid, name + '_Layout', c.w, c.h, name, primary=c.ts.primary, secondary=c.ts.sym)
    shmap.save_map(name, m, old + ('\n' + MARK + '\n' + script.strip('\n') + '\n' if script else ''))
    if parent: shmap.add_to_group(name, INDOOR); shmap.add_script_include(name, parent)
    if enc: shmap.set_encounters('MAP_' + maptool_id(name), 's' + name.replace('_', ''), **enc)
    check(name, c, m, gates, surf, opens)


def maptool_id(name):
    import re
    return {'TidemarkWoods_Cave': 'TIDEMARK_WOODS_CAVE', 'TidemarkWoods_CaveSecret': 'TIDEMARK_WOODS_CAVE_SECRET', 'GloamreachTunnel': 'GLOAMREACH_TUNNEL', 'GloamreachTunnel_B1F': 'GLOAMREACH_TUNNEL_B1F',
            'HollowedCanyon_DigSite': 'HOLLOWED_CANYON_DIG_SITE', 'HollowedCanyon_DigSite_B1F': 'HOLLOWED_CANYON_DIG_SITE_B1F', 'AegisRuins': 'AEGIS_RUINS', 'AegisRuins_B1F': 'AEGIS_RUINS_B1F', 'AegisRuins_Shrine': 'AEGIS_RUINS_SHRINE', 'WhisperingHollow': 'WHISPERING_HOLLOW'}[name]


def check(name, c, m, gates, surf, opens=()):
    err = ['drawing: ' + e for e in c.log]
    spot = {}
    for o in m['object_events'] + m['warp_events']:
        p = (o['x'], o['y'])
        if p in spot: err.append('two things on %s' % (p,))
        spot[p] = o
        if not c.walk(*p): err.append('%s on a blocked tile %s' % (o.get('script') or 'warp', p))
        if 'movement_range_x' in o and o['movement_type'] == 'MOVEMENT_TYPE_WANDER_AROUND': pass
    for b in m['bg_events']:
        if b['type'] == 'hidden_item' and (not c.walk(b['x'], b['y']) or c.el[b['y']][b['x']] == 1): err.append('hidden item on a blocked tile or in water %s' % ((b['x'], b['y']),))
        if b['type'] == 'sign' and c.walk(b['x'], b['y']): err.append('sign on open floor %s' % ((b['x'], b['y']),))
    ppl = {(o['x'], o['y']) for o in m['object_events'] if not o['script'].startswith('EventScript_')}
    shut = {g for g, _ in gates if g}; behind = {tuple(p) for _, l in gates for p in l} | {tuple(p) for p in surf}
    start = (m['warp_events'][0]['x'], m['warp_events'][0]['y'])
    near = lambda seen, p: p in seen or any((p[0] + i, p[1] + j) in seen for i, j in W4)
    things = [(o['x'], o['y']) for k in ('object_events', 'warp_events', 'bg_events') for o in m[k]]
    now = reach(c, start, ppl | shut)
    for x, y in opens: c.col[y][x] = 0
    later = reach(c, start, ppl, surf=True)
    for x, y in opens: c.col[y][x] = 1
    for w in m['warp_events']:
        p = (w['x'], w['y'])
        if p not in now and p not in behind: err.append('way out %s cannot be reached without a field move' % (p,))
    for p in things:
        if p in shut: continue
        if p in behind and near(now, p): err.append('gate does not close off %s' % (p,))
        if p not in behind and not near(now, p): err.append('cannot reach %s' % (p,))
        if not near(later, p): err.append('never reachable %s' % (p,))
    for t in m['object_events']:                                      # trainers must see along free floor
        if t['trainer_type'] != 'TRAINER_TYPE_NORMAL': continue
        i, j = {'UP': (0, -1), 'DOWN': (0, 1), 'LEFT': (-1, 0), 'RIGHT': (1, 0)}[t['movement_type'].split('_')[-1]]
        for k in range(1, int(t['trainer_sight_or_berry_tree_id']) + 1):
            if not c.walk(t['x'] + i * k, t['y'] + j * k): err.append('%s looks at a wall' % t['script']); break
    import re
    for l in re.findall(r'\.string "(.*?)"', open('data/maps/%s/scripts.inc' % name).read()):
        l = re.sub(r'\\[nlp]|\$', '', l).replace('{PLAYER}', 'PLAYERS')
        if len(l) > 37: err.append('long line: ' + l)
    print('%-28s %dx%d  %s' % (name, c.w, c.h, 'OK' if not err else 'PROBLEMS')); [print('     ', e) for e in err]
    BAD.extend(err)


def mons(rate, *rows): return {'land_mons': {'encounter_rate': rate, 'mons': shmap.mons(rows)}}
U, D, L, R = ('MOVEMENT_TYPE_FACE_' + k for k in ('UP', 'DOWN', 'LEFT', 'RIGHT'))


def water(mapid, *rows):
    """Wild POKéMON on the water, added to the ones on land."""
    f = 'src/data/wild_encounters.json'; w = json.load(open(f))
    for e in w['wild_encounter_groups'][0]['encounters']:
        if e['map'] == 'MAP_' + mapid: e['water_mons'] = {'encounter_rate': 2, 'mons': shmap.mons(rows)}
    shmap._dump(f, w)


def main():
    shmap.add_flag('FLAG_DIG_SITE_GATE_OPEN', 'FLAG_UNUSED_0x4EE'); shmap.add_flag('FLAG_AEGIS_DOOR_OPEN', 'FLAG_UNUSED_0x4EF')
    sets(); C = {n: f() for n, f in PLANS.items()}
    for t in CaveSet.ALL.values(): t.finish([c for c in C.values() if c.ts is t]); BAD.extend(t.log); t.write()

    # -------------------------------------------------------------- Tidemark: the sea grotto
    p, c = 'TidemarkWoods_Cave', C['TidemarkWoods_Cave']; a = c.at; e = p + '_EventScript_'
    s = npc_block(p, 'Kid', 'A WOOBAT flew into the dark hole/next to the waterfall!|It did not come back out. I think/there is another room back there.')
    s += read(p, 'Sign', 'TIDEMARK GROTTO|“Low tide: play here./High tide: run!”')
    s += ball(p, 'ItemPotion', 'ITEM_POTION') + ball(p, 'ItemMysticWater', 'ITEM_MYSTIC_WATER') + ball(p, 'ItemEther', 'ITEM_ETHER')
    place(p, c, {e + 'ItemHardStone': a['item'], e + 'Hiker': a['hiker']}, [c.exits[0], (*c.doors[0], 'MAP_TIDEMARK_WOODS_CAVE_SECRET', 0)],
          [obj('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', *a['kid'], e + 'Kid', R), item(*a['ledge'], p, 'ItemPotion', I + 'MT_MOON_1F_PARALYZE_HEAL'), item(*a['islet'], p, 'ItemMysticWater', I + 'ROCK_TUNNEL_1F_PEARL'),
           item(*a['nook'], p, 'ItemEther', I + 'ROCK_TUNNEL_B1F_MAX_ETHER'), gate_obj('rock', *a['rock'], 1)],
          [sign(*a['sign'], e + 'Sign'), hid(*a['h2'], 'ITEM_ORAN_BERRY', H + 'SIX_ISLAND_WATER_PATH_ORAN_BERRY'), hid(*a['h3'], 'ITEM_PEARL', H + 'SEVEN_ISLAND_TRAINER_TOWER_PEARL')],
          s, gates=[(a['rock'], [a['nook']])], surf=[a['islet']])
    p, c = 'TidemarkWoods_CaveSecret', C['TidemarkWoods_CaveSecret']; a = c.at; e = p + '_EventScript_'
    s = read(p, 'Slab', 'Old words, cut into the stone…|“The sea stood up, black and tall./We had no wall and no shield.”|“Then white wings came down/between the waves and us.”')
    s += npc_block(p, 'Fisher', 'Oh! You found my secret spot./Listen to that water…|This boat carried my grandma to/the isle. Now it only sleeps.|She said LUGIA sings under the/AZURA SEA when a storm is near.')
    s += ball(p, 'ItemSeaIncense', 'ITEM_SEA_INCENSE')
    place(p, c, warps=[(*c.exits[0], 'MAP_TIDEMARK_WOODS_CAVE', 1)], people=[obj('OBJ_EVENT_GFX_FISHER', *a['old'], e + 'Fisher', U), item(*a['item'], p, 'ItemSeaIncense', I + 'SIX_ISLAND_WATER_PATH_DRAGON_SCALE')],
          signs=[sign(*a['slab'], e + 'Slab'), hid(*a['h1'], 'ITEM_HEART_SCALE', H + 'SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE')], script=s, parent='TidemarkWoods_Cave',
          enc=mons(10, ('ROGGENROLA', 5, 7), ('WOOBAT', 5, 7), ('WOOBAT', 5, 7), ('DWEBBLE', 5, 7), ('NOIBAT', 6, 8), ('ROLYCOLY', 6, 8), ('DWEBBLE', 6, 8), ('WOOBAT', 6, 8), ('NOSEPASS', 6, 8), ('DWEBBLE', 6, 8), ('CARBINK', 7, 8), ('CARBINK', 7, 8)))

    # -------------------------------------------------------------- Gloamreach: the mossy tunnel
    p, c = 'GloamreachTunnel', C['GloamreachTunnel']; a = c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Lenny', 'TRAINER_HIKER_LENNY', 'The high road has the best view!/And the best battles!', 'What a tumble!', 'There is a ladder at the east end/of this ledge.|It goes down to the glowing/garden. You have to see it!')
    s += trainer_block(p, 'Lucas', 'TRAINER_HIKER_LUCAS', 'Red sand on my boots, moss on my/hat. I love this tunnel!', 'Now there is mud on my face…', 'The canyon is just ahead. Watch/out for men in white coats.')
    s += trainer_block(p, 'Oliver', 'TRAINER_HIKER_OLIVER', 'Careful on the bridge! I built it/myself. Want to test it?', 'Creak… crack!', 'See the little shore south of the/bridge? I dropped something there.|You would need to SURF to reach it.')
    s += read(p, 'Sign1', 'GLOAMREACH TUNNEL|South: DUSKMURK MARSH/East: HOLLOWED CANYON') + read(p, 'Sign2', 'GLOAMREACH TUNNEL|South: HOLLOWED CANYON/West: DUSKMURK MARSH')
    s += ball(p, 'ItemSuperPotion', 'ITEM_SUPER_POTION') + ball(p, 'ItemDampRock', 'ITEM_DAMP_ROCK') + ball(p, 'ItemRareCandy', 'ITEM_RARE_CANDY')
    place(p, c, {e + 'Hiker': a['hiker'], e + 'ItemEscapeRope': a['rope']}, [c.exits[0], c.exits[1], (*a['down'], 'MAP_GLOAMREACH_TUNNEL_B1F', 0), (*a['up2'], 'MAP_GLOAMREACH_TUNNEL_B1F', 1)],
          [trainer('OBJ_EVENT_GFX_HIKER', *a['t1'], e + 'Lenny', D, 4), trainer('OBJ_EVENT_GFX_HIKER', *a['t2'], e + 'Lucas', D, 3), trainer('OBJ_EVENT_GFX_HIKER', *a['t3'], e + 'Oliver', L, 4),
           item(*a['item3'], p, 'ItemSuperPotion', I + 'MT_MOON_1F_POTION'), item(*a['item2'], p, 'ItemDampRock', I + 'MT_MOON_1F_MOON_STONE'), item(*a['nook'], p, 'ItemRareCandy', I + 'MT_MOON_1F_RARE_CANDY'), gate_obj('boulder', *a['boulder'], 1)],
          [sign(*a['sign1'], e + 'Sign1'), sign(*a['sign2'], e + 'Sign2'), hid(*a['h1'], 'ITEM_BIG_PEARL', H + 'SEVEN_ISLAND_TRAINER_TOWER_BIG_PEARL'), hid(*a['h2'], 'ITEM_MOON_STONE', H + 'MT_MOON_B2F_MOON_STONE')],
          s, gates=[(a['boulder'], [a['nook']])], surf=[a['item2'], a['h1']])
    p, c = 'GloamreachTunnel_B1F', C['GloamreachTunnel_B1F']; a = c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Jeremy', 'TRAINER_HIKER_JEREMY', 'Shh… the mushrooms are sleeping./Battle me quietly!', 'I lost quietly.', 'They glow brighter when someone/walks past. Try it!')
    s += npc_block(p, 'Gardener', 'Every spring I come down here to/count the glowing caps.|This year there are fewer. HELIX/drills shake the whole hill.|If the hill falls, the garden goes/dark. Somebody has to stop them.')
    s += read(p, 'Slab', 'Someone scratched a note into the/stone:|“Lost? Follow the light. The caps/grow thick by the ladders.”')
    s += ball(p, 'ItemBigMushroom', 'ITEM_BIG_MUSHROOM') + ball(p, 'ItemSuperRepel', 'ITEM_SUPER_REPEL') + ball(p, 'ItemBigRoot', 'ITEM_BIG_ROOT')
    place(p, c, warps=[(*c.ups[0], 'MAP_GLOAMREACH_TUNNEL', 2), (*c.free[0], 'MAP_GLOAMREACH_TUNNEL', 3)],
          people=[trainer('OBJ_EVENT_GFX_HIKER', *a['t1'], e + 'Jeremy', L, 3), obj('OBJ_EVENT_GFX_OLD_MAN_2', *a['old'], e + 'Gardener', U), item(*a['item1'], p, 'ItemBigMushroom', I + 'MT_MOON_1F_ESCAPE_ROPE'), item(*a['item2'], p, 'ItemSuperRepel', I + 'ROCK_TUNNEL_1F_REPEL'),
                  item(*a['nook'], p, 'ItemBigRoot', I + 'SIX_ISLAND_WATER_PATH_ELIXIR'), gate_obj('rock', *a['rock'], 1)],
          signs=[sign(*a['slab'], e + 'Slab'), hid(*a['h1'], 'ITEM_ETHER', H + 'POWER_PLANT_MAX_ELIXIR'), hid(*a['h2'], 'ITEM_BALM_MUSHROOM', H + 'SIX_ISLAND_LEPPA_BERRY')],
          script=s, parent='GloamreachTunnel', gates=[(a['rock'], [a['nook']])],
          enc=mons(7, ('ZUBAT', 17, 19), ('PARAS', 17, 19), ('MORELULL', 17, 19), ('WOOBAT', 17, 19), ('SHROOMISH', 17, 19), ('FOONGUS', 18, 20), ('PARAS', 18, 20), ('MORELULL', 18, 20), ('WOOPER', 18, 20), ('CARBINK', 18, 20), ('SHIINOTIC', 20, 21), ('GOOMY', 20, 21)))

    # -------------------------------------------------------------- the dig site
    G = lambda n: 'TRAINER_TEAM_ROCKET_GRUNT_%d' % n
    M, F = 'OBJ_EVENT_GFX_ROCKET_M', 'OBJ_EVENT_GFX_ROCKET_F'
    p, c = 'HollowedCanyon_DigSite', C['HollowedCanyon_DigSite']; a = c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Grunt4', G(13), 'Break time is over! Finally,/something fun to do!', 'Back to digging…', 'That big skeleton? Found it on/day three.|ADMIN GENE only wanted one tooth.')
    s += trainer_block(p, 'Grunt5', G(14), 'Who let you up on the deck? Hard/hats only!', 'My hat! My pride!', 'The lab is down the ladder. The/tanks down there give me chills.')
    s += trainer_block(p, 'Grunt6', G(15), 'The lab is off limits! Turn/around, kid!', 'You turned ME around!', 'There is a second way out of the/lab. A steel gate shuts it off.|You can only open it from below.')
    s += npc_block(p, 'Worker', 'I am just a digger. HELIX pays/double, so I do not ask much.|But why bury a dig this big under/guards? It is only old bones…')
    s += read(p, 'Sign', 'HELIX CORPORATION|“Shining a light on the past!”|Somebody wrote under it:/“Then why do we dig in the dark?”')
    s += read(p, 'Bones', 'A giant sea POKéMON, turned to/stone. The canyon was an ocean once.|One tooth has been sawed off.')
    s += read(p, 'Rota', 'SHIFT PLAN|“Night team: carry the crater box/to the boat. No lights. No talk.”')
    s += read(p, 'Gate', 'A steel gate with HELIX stripes./There is no handle on this side.')
    s += ball(p, 'ItemOldAmber', 'ITEM_OLD_AMBER') + ball(p, 'ItemRareBone', 'ITEM_RARE_BONE')
    gx, gy = a['gate']; opened = ''.join('\tsetmetatile %d, %d, 0x%x, FALSE\n' % (gx, gy + k, FLOOR) for k in (0, 1))
    s += '%s_EventScript_OpenGate::\n%s\treturn\n\n' % (p, opened)
    behind = [a['h3'], a['item4'], a['down2']]
    place(p, c, {e + 'Grunt1': (*a['g1'], R), e + 'Grunt2': (*a['g2'], L), e + 'ItemRevive': a['rev'], e + 'ItemNugget': a['nug']},
          [c.exits[0], (*a['down'], 'MAP_HOLLOWED_CANYON_DIG_SITE_B1F', 0), (*a['down2'], 'MAP_HOLLOWED_CANYON_DIG_SITE_B1F', 1)],
          [trainer(M, *a['g4'], e + 'Grunt4', R, 2), trainer(F, *a['g6'], e + 'Grunt5', R, 3), trainer(M, *a['g7'], e + 'Grunt6', L, 3), obj('OBJ_EVENT_GFX_WORKER_M', *a['worker'], e + 'Worker', L),
           item(*a['item3'], p, 'ItemOldAmber', I + 'MT_MOON_B2F_STAR_PIECE'), item(*a['item4'], p, 'ItemRareBone', I + 'MT_MOON_B2F_REVIVE'), gate_obj('rock', *a['rock'], 1)],
          [sign(*a['sign'], e + 'Sign'), *around(c, 'giant', e + 'Bones'), *[sign(x, 8, e + 'Rota') for x in range(34, 37)], sign(gx, gy, e + 'Gate'), sign(gx, gy + 1, e + 'Gate'), hid(*a['h1'], 'ITEM_STAR_PIECE', H + 'SIX_ISLAND_OUTCAST_ISLAND_STAR_PIECE'), hid(*a['h2'], 'ITEM_THUNDER_STONE', H + 'POWER_PLANT_THUNDER_STONE')],
          s, onload='\tcall_if_set FLAG_DIG_SITE_GATE_OPEN, %s_EventScript_OpenGate\n' % p, gates=[(a['rock'], [a['item3']]), (None, behind)], opens=[(gx, gy), (gx, gy + 1)], moved=[e + 'Grunt3', e + 'Gene'])
    q, p, c = p, 'HollowedCanyon_DigSite_B1F', C['HollowedCanyon_DigSite_B1F']; b, a = a, c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Grunt7', G(16), 'You broke a tank? No? Well, I am/going to say you did!', 'Now I have to clean this up…', 'The tanks wash the fossils. Then/the white coats take the DNA out.')
    s += trainer_block(p, 'Grunt8', G(17), 'Intruder in the lab! I always/wanted to shout that!', 'Can I shout it again?', 'ADMIN GENE is up the steps. She/found something in the crater.')
    s += trainer_block(p, 'Scientist1', G(18), 'Do not touch the samples! They/are older than the islands!', 'My samples!', 'Old DNA does not fight back. That/is why we test the shinies on it.')
    s += npc_block(p, 'Scientist2', 'These fossils? A cover story./The real prize was in the crater.|A stone that is not from here. It/hums. It has a pulse!|ADMIN GENE sent it away by boat/this morning. I am glad it is gone.')
    s += read(p, 'Notes1', 'LAB LOG 12|“Fossil DNA joined to sample D./Colour changed. Heart stopped.”|LAB LOG 19|“Colour changed. Heart beating./ADMIN GENE smiled today.”')
    s += read(p, 'Notes2', 'SHIPPING LIST|18 fossils: LUMARA tower/1 crater stone: MAGMAW, by night|“Do not write MAGMAW down!”/Too late, somebody did.')
    s += read(p, 'Crater', 'A round hole, burned smooth like/glass. Whatever fell here is gone.')
    s += """%(e)sPanel::
	lockall
	goto_if_set FLAG_DIG_SITE_GATE_OPEN, %(e)sPanelDone
	msgbox %(p)s_Text_Panel, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(e)sPanelNo
	playse SE_SWITCH
	setflag FLAG_DIG_SITE_GATE_OPEN
	msgbox %(p)s_Text_PanelOpened
	releaseall
	end

%(e)sPanelNo::
	releaseall
	end

%(e)sPanelDone::
	msgbox %(p)s_Text_PanelDone
	releaseall
	end

""" % {'e': e, 'p': p} + words(p, 'Panel', 'GATE CONTROL: STORE ROOM/Status: SHUT|Open the steel gate?') + words(p, 'PanelOpened', 'Clunk! Far above, a steel gate/slid open.') + words(p, 'PanelDone', 'GATE CONTROL: STORE ROOM/Status: OPEN')
    s += ball(p, 'ItemThickClub', 'ITEM_THICK_CLUB') + ball(p, 'ItemSuperPotion', 'ITEM_SUPER_POTION')
    place(p, c, warps=[(*c.ups[0], 'MAP_HOLLOWED_CANYON_DIG_SITE', 1), (*c.ups[1], 'MAP_HOLLOWED_CANYON_DIG_SITE', 2)],
          people=[trainer(M, *a['g3'], q + '_EventScript_Grunt3', D, 3), obj('OBJ_EVENT_GFX_HELIX_GENE', *a['gene'], q + '_EventScript_Gene', flag='FLAG_HIDE_DIG_SITE_GENE'),
                  trainer(M, *a['g8'], e + 'Grunt7', R, 4), trainer(F, *a['g9'], e + 'Grunt8', L, 4), trainer('OBJ_EVENT_GFX_SCIENTIST', *a['sci'], e + 'Scientist1', R, 2), obj('OBJ_EVENT_GFX_SCIENTIST', *a['sci2'], e + 'Scientist2'),
                  item(*a['nook'], p, 'ItemThickClub', I + 'MT_MOON_B2F_ANTIDOTE'), item(*a['item2'], p, 'ItemSuperPotion', I + 'ROCK_TUNNEL_B1F_REVIVE'), gate_obj('rock', *a['rock'], 1)],
          signs=[sign(x, y, e + n) for n, x0, y, w in (('Notes1', 11, 28, 3), ('Notes1', 5, 28, 3), ('Notes2', 41, 28, 3), ('Panel', 38, 9, 3), ('Notes1', 29, 8, 3), ('Notes2', 18, 8, 3)) for x in range(x0, x0 + w)] +
                around(c, 'crater', e + 'Crater') + [hid(*a['h1'], 'ITEM_NUGGET', H + 'SIX_ISLAND_OUTCAST_ISLAND_NET_BALL'), hid(*a['h2'], 'ITEM_IRON', H + 'SIX_ISLAND_GREEN_PATH_ULTRA_BALL')],
          script=s, parent=q, gates=[(a['rock'], [a['nook']])],
          enc=mons(5, ('SANDSHREW', 19, 21), ('RHYHORN', 19, 21), ('ZUBAT', 19, 21), ('KOFFING', 19, 21), ('GRIMER', 20, 22), ('CUBONE', 20, 22), ('SANDILE', 20, 22), ('KOFFING', 20, 22), ('ONIX', 21, 23), ('CUBONE', 21, 23), ('TYRUNT', 21, 22), ('AMAURA', 21, 22)))

    # -------------------------------------------------------------- Aegis Ruins
    S = 'OBJ_EVENT_GFX_SCIENTIST'
    p, c = 'AegisRuins', C['AegisRuins']; a = c.at; e = p + '_EventScript_'; m = 24
    s = trainer_block(p, 'Grunt4', G(19), 'Stop right there! This hall has/been closed for a thousand years!', 'And it is still too open…', 'VECTOR is two floors down, in the/shrine. It never sleeps.')
    s += trainer_block(p, 'Larry', 'TRAINER_RUIN_MANIAC_LARRY', 'HELIX nails cables into these/walls! Are you one of them?', 'You fight too fair to be HELIX.', 'Read the stones, all of them. The/keeper below will ask you things.')
    s += read(p, 'Stone1', '“AEGIS is our word for shield./Walk softly. It is sleeping.”') + read(p, 'Stone2', '“Stone keeps the door. Wings keep/the sea. You keep the promise.”')
    s += read(p, 'Guardian', 'A stone keeper with a round shield./The eyes seem to follow you.') + read(p, 'Console', 'HELIX FIELD COMPUTER|“Hall mapped. Keepers: no power/source found. They still turn.”') + read(p, 'Altar', 'A blue glass orb. Something moves/inside, slow as a tide.')
    s += ball(p, 'ItemKingsRock', 'ITEM_KINGS_ROCK') + ball(p, 'ItemProtector', 'ITEM_PROTECTOR')
    place(p, c, {e + 'Grunt1': (*a['g1'], R), e + 'Grunt2': (*a['g2'], L), e + 'ItemRareCandy': a['rare'], e + 'ItemStarPiece': a['star']}, [c.exits[0], (*a['down'], 'MAP_AEGIS_RUINS_B1F', 0)],
          [trainer(M, *a['g4'], e + 'Grunt4', D, 4), trainer('OBJ_EVENT_GFX_HIKER', *a['maniac'], e + 'Larry', L, 3), item(*a['nookw'], p, 'ItemKingsRock', I + 'SEVEN_ISLAND_SEVAULT_CANYON_KINGS_ROCK'), item(*a['nooke'], p, 'ItemProtector', I + 'SIX_ISLAND_RUIN_VALLEY_HP_UP'),
           gate_obj('rock', *a['rockw'], 1), gate_obj('boulder', *a['rocke'], 2)],
          [sign(m - 7, 19, e + 'Stone1'), sign(m + 7, 19, e + 'Stone2')] + [sign(x, 23, e + 'Guardian') for x in (m - 8, m - 7, m + 7, m + 8)] + [sign(x, 11, e + 'Guardian') for x in (m - 6, m - 5, m + 5, m + 6)] + [sign(x, 30, e + 'Console') for x in range(m + 15, m + 18)] + [sign(x, 9, e + 'Altar') for x in range(m - 19, m - 16)] +
          [hid(*a['h1'], 'ITEM_RELIC_SILVER', H + 'SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE_2'), hid(*a['h3'], 'ITEM_REVIVE', H + 'SEVEN_ISLAND_SEVAULT_CANYON_CHERI_BERRY')],
          s, gates=[(a['rockw'], [a['nookw'], *[(x, 9) for x in range(m - 19, m - 16)]]), (a['rocke'], [a['nooke']])], moved=[e + 'Grunt3', e + 'Vector'])

    q, p, c = p, 'AegisRuins_B1F', C['AegisRuins_B1F']; a = c.at; e = p + '_EventScript_'; m = 23
    s = trainer_block(p, 'Grunt5', G(20), 'I walked this square ten times. I/am not lost! You are lost!', 'We are both lost…', 'The big door in the south wall? It/only listens to the stone keepers.')
    s += trainer_block(p, 'Grunt6', G(21), 'The scientists get the shrine. I/get the dark. Not fair!', 'This is not my day.', 'There are carved stones in every/gallery. I cannot read them.')
    s += trainer_block(p, 'Scientist1', G(22), 'Drills, lasers, acid… The door/laughs at us all. Will you, too?', 'Even you laugh at me!', 'In the end VECTOR just answered/the questions. Then the door shut.')
    s += read(p, 'Stone1', 'The first stone:/“Our first shield was made of rock./It stood for a hundred nights.”') + read(p, 'Stone2', 'The second stone:/“On the last night it broke in/two. Then the dark came in.”')
    s += read(p, 'Stone3', 'The third stone:/“White wings closed over us./LUGIA was our second shield.”') + read(p, 'Stone4', 'The fourth stone:/“We laid the two halves to sleep./Never wake them. Promise.”')
    s += read(p, 'Console', 'HELIX FIELD COMPUTER|“Drill head melted. Again./Four carved stones: ask VECTOR.”') + read(p, 'Altar', 'Three blue marks: a wave, a wing/and a shield.') + read(p, 'Guardian', 'A stone keeper. It looks north.')
    door = ''.join('\tsetmetatile %d, 22, 0x%x, FALSE\n' % (x, FLOOR) for x in (m - 1, m, m + 1))
    s += """%(e)sOpenDoor::
%(door)s	return

%(e)sDoor::
	lockall
	msgbox %(p)s_Text_Door
	releaseall
	end

%(e)sKeeper::
	lockall
	goto_if_set FLAG_AEGIS_DOOR_OPEN, %(e)sKeeperDone
	msgbox %(p)s_Text_KeeperStart, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(e)sKeeperLeave
	msgbox %(p)s_Text_Question1, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, %(e)sKeeperWrong
	msgbox %(p)s_Text_Question2, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, %(e)sKeeperWrong
	msgbox %(p)s_Text_Question3, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, YES, %(e)sKeeperWrong
	msgbox %(p)s_Text_KeeperRight
	closemessage
	playse SE_UNLOCK
	setflag FLAG_AEGIS_DOOR_OPEN
	call %(e)sOpenDoor
	special DrawWholeMapView
	releaseall
	end

%(e)sKeeperWrong::
	msgbox %(p)s_Text_KeeperWrong
	releaseall
	end

%(e)sKeeperLeave::
	releaseall
	end

%(e)sKeeperDone::
	msgbox %(p)s_Text_KeeperDone
	releaseall
	end

""" % {'e': e, 'p': p, 'door': door}
    s += words(p, 'Door', 'Two halves of a shield are cut into/the door. It has no lock.|Maybe the stone keepers on both/sides know how to open it.') + words(p, 'KeeperStart', 'The stone eyes light up!|“Three questions. One promise./Are you ready?”')
    s += words(p, 'Question1', '“Our first shield. Was it/made of iron?”') + words(p, 'Question2', '“The last night. Did the/shield break?”') + words(p, 'Question3', '“The two halves sleep. Shall/we wake them?”')
    s += words(p, 'KeeperRight', '“You read the stones. You may pass./Keep the promise.”') + words(p, 'KeeperWrong', 'The light in the eyes goes out.|“Read the four stones of the/gallery. Then come back.”') + words(p, 'KeeperDone', '“Keep the promise.”')
    s += ball(p, 'ItemShinyStone', 'ITEM_SHINY_STONE') + ball(p, 'ItemMaxRevive', 'ITEM_MAX_REVIVE') + ball(p, 'ItemHyperPotion', 'ITEM_HYPER_POTION')
    place(p, c, warps=[(*c.ups[0], 'MAP_AEGIS_RUINS', 1), (*a['down'], 'MAP_AEGIS_RUINS_SHRINE', 0)],
          people=[trainer(M, *a['g5'], e + 'Grunt5', U, 4), trainer(F, *a['g6'], e + 'Grunt6', D, 4), trainer(S, *a['sci'], e + 'Scientist1', L, 3), item(*a['nook'], p, 'ItemShinyStone', I + 'SIX_ISLAND_RUIN_VALLEY_SUN_STONE'), item(*a['nook2'], p, 'ItemMaxRevive', I + 'SIX_ISLAND_RUIN_VALLEY_FULL_RESTORE'),
                  item(*a['hall'], p, 'ItemHyperPotion', I + 'POWER_PLANT_MAX_POTION'), gate_obj('rock', *a['rock'], 1)],
          signs=[sign(*a['t%d' % i], e + 'Stone%d' % i) for i in (1, 2, 3, 4)] + [sign(x, 26, e + 'Keeper') for x in (m - 4, m - 3, m + 3, m + 4)] + [sign(x, 22, e + 'Door') for x in (m - 1, m, m + 1)] + [sign(x, 25, e + 'Console') for x in range(m + 11, m + 14)] + [sign(x, 39, e + 'Altar') for x in (m - 1, m, m + 1)] + [sign(x, 8, e + 'Guardian') for x in (m - 4, m - 3, m + 3, m + 4)] +
                [hid(*a['h1'], 'ITEM_RELIC_GOLD', H + 'SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE_3'), hid(*a['h2'], 'ITEM_FULL_HEAL', H + 'SEVEN_ISLAND_SEVAULT_CANYON_ENTRANCE_RAWST_BERRY')],
          script=s, onload='\tcall_if_set FLAG_AEGIS_DOOR_OPEN, %sOpenDoor\n' % e, parent=q, gates=[(a['rock'], [a['nook'], a['nook2'], (m - 1, 39), (m, 39), (m + 1, 39)]), (None, [a['hall'], a['down']])], opens=[(m - 1, 22), (m, 22), (m + 1, 22)],
          enc=mons(6, ('BALTOY', 33, 35), ('YAMASK', 33, 35), ('BRONZOR', 33, 35), ('GOLETT', 33, 35), ('SIGILYPH', 33, 35), ('NOSEPASS', 33, 35), ('GOLETT', 34, 36), ('YAMASK', 34, 36), ('HONEDGE', 34, 36), ('BRONZONG', 35, 37), ('RUNERIGUS', 35, 37), ('GOLURK', 35, 37)))

    p, c = 'AegisRuins_Shrine', C['AegisRuins_Shrine']; a = c.at; e = p + '_EventScript_'; m = 18
    s = trainer_block(p, 'Grunt7', G(23), 'You got past the stone keepers?/They would not even look at me!', 'Fine. Go and meet VECTOR.', 'When the floor hums, my teeth hurt./I want a normal job.')
    s += read(p, 'Altar', '“AEGIS, the shield of MAREA, lies/broken under the desert.|“LUGIA stood where the wall had/stood, and the dark turned back.|“If the dark comes again, do not/look for the shield. Be one.”')
    s += read(p, 'Console', 'UPLOAD TO LUMARA TOWER: 100%|“Shrine pattern matches sample D./Fear response in sample D: HIGH.”') + read(p, 'Guardian', 'The tallest keeper. Its shield is/worn smooth by a thousand hands.')
    place(p, c, warps=[(*c.free[0], 'MAP_AEGIS_RUINS_B1F', 1)],
          people=[trainer(S, *a['g3'], q + '_EventScript_Grunt3', D, 3), obj(S, *a['vector'], q + '_EventScript_Vector', flag='FLAG_HIDE_AEGIS_VECTOR'), trainer(F, *a['g9'], e + 'Grunt7', L, 4)],
          signs=[sign(x, 7, e + 'Altar') for x in (m - 1, m, m + 1)] + [sign(x, 12, e + 'Console') for x in range(m + 6, m + 9)] + [sign(x, y, e + 'Guardian') for x, y in ((m - 6, 8), (m - 5, 8), (m + 5, 8), (m + 6, 8), (m - 7, 23), (m - 6, 23), (m + 6, 23), (m + 7, 23))] + [hid(*a['h1'], 'ITEM_PP_UP', H + 'SEVEN_ISLAND_TANOBY_RUINS_HEART_SCALE_4')],
          script=s, parent=q, enc=mons(4, ('BRONZOR', 34, 36), ('SIGILYPH', 34, 36), ('HONEDGE', 34, 36), ('GOLETT', 34, 36), ('HONEDGE', 34, 36), ('BRONZONG', 35, 37), ('SIGILYPH', 35, 37), ('CLAYDOL', 35, 37), ('GOLURK', 35, 37), ('RUNERIGUS', 35, 37), ('DOUBLADE', 36, 38), ('DOUBLADE', 36, 38)))

    # -------------------------------------------------------------- Whispering Hollow
    p, c = 'WhisperingHollow', C['WhisperingHollow']; a = c.at; e = p + '_EventScript_'
    s = trainer_block(p, 'Lawson', 'TRAINER_RUIN_MANIAC_LAWSON', 'I came to measure the whisper. It/keeps saying MY name!', 'It said I would lose. Hmph!', 'Four carved stones, one circle./Stand in the middle and hold still.')
    s += read(p, 'Eye', 'An eye is cut into the stone./“…I saw it fall…”') + read(p, 'Wing', 'A wing is cut into the stone./“…she came from the sea…”') + read(p, 'Shield', 'A shield is cut into the stone./“…two halves, under the hall…”') + read(p, 'Wave', 'A wave is cut into the stone./“…black water, tall as hills…”')
    s += read(p, 'Gap', 'Cold air comes out of a thin crack./“…keep the shield sleeping…”')
    s += ball(p, 'ItemDuskStone', 'ITEM_DUSK_STONE') + ball(p, 'ItemMaxPotion', 'ITEM_MAX_POTION')
    place(p, c, {e + 'Foster': (*a['foster'], L), e + 'Listener': (*a['old'], U), e + 'ItemLifeOrb': a['orb']}, [c.exits[0]],
          [trainer('OBJ_EVENT_GFX_HIKER', *a['man2'], e + 'Lawson', D, 4), item(*a['item'], p, 'ItemDuskStone', I + 'SEVEN_ISLAND_SEVAULT_CANYON_NUGGET'), item(*a['item2'], p, 'ItemMaxPotion', I + 'SEVEN_ISLAND_SEVAULT_CANYON_MAX_ELIXIR'), gate_obj('boulder', *a['boulder'], 1), gate_obj('rock', *a['rock'], 2)],
          [sign(x, y + 2, e + n) for n, x, y in (('Eye', 18, 15), ('Wing', 28, 15), ('Shield', 18, 21), ('Wave', 28, 21))] + [sign(*a['gap'], e + 'Gap')] +
          [hid(*a['nug'], 'ITEM_NUGGET', H + 'CELADON_CITY_GAME_CORNER_COINS_5'), hid(*a['hard'], 'ITEM_HARD_STONE', H + 'CELADON_CITY_GAME_CORNER_COINS_6'), hid(*a['rope'], 'ITEM_ESCAPE_ROPE', H + 'SEVEN_ISLAND_TRAINER_TOWER_NANAB_BERRY'),
           hid(*a['h4'], 'ITEM_RELIC_SILVER', H + 'SIX_ISLAND_WATER_PATH_ASPEAR_BERRY'), hid(*a['h5'], 'ITEM_RARE_BONE', H + 'SIX_ISLAND_WATER_PATH_PINAP_BERRY')],
          s, gates=[(a['boulder'], [a['orb'], a['nug']]), (a['rock'], [a['item'], a['h5']])])
    for i in ('TIDEMARK_WOODS_CAVE', 'TIDEMARK_WOODS_CAVE_SECRET'): water(i, ('TENTACOOL', 25, 30), ('FINNEON', 25, 30), ('CORSOLA', 25, 30), ('MANTYKE', 28, 32), ('LAPRAS', 30, 32))
    for i in ('GLOAMREACH_TUNNEL', 'GLOAMREACH_TUNNEL_B1F'): water(i, ('TYMPOLE', 25, 30), ('BARBOACH', 25, 30), ('LOTAD', 25, 30), ('PALPITOAD', 28, 32), ('WHISCASH', 30, 32))
    parties()


def words(p, label, text): return '%s_Text_%s:\n%s\n\n' % (p, label, s_(text))


def parties():
    for t, m in {'HIKER_LENNY': [('Geodude', 18), ('Roggenrola', 19)], 'HIKER_LUCAS': [('Rhyhorn', 19), ('Machop', 19)], 'HIKER_OLIVER': [('Tympole', 18), ('Geodude', 18), ('Nosepass', 19)], 'HIKER_JEREMY': [('Shroomish', 19), ('Paras', 19), ('Morelull', 20)],
                 'RUIN_MANIAC_LARRY': [('Sandslash', 34), ('Cofagrigus', 35)], 'RUIN_MANIAC_LAWSON': [('Sigilyph', 34), ('Golett', 34), ('Claydol', 36)]}.items(): set_party('TRAINER_' + t, m)
    for n, m in {13: [('Rattata', 22), ('Rhyhorn', 23)], 14: [('Zubat', 23), ('Koffing', 23)], 15: [('Cubone', 23), ('Grimer', 24)], 16: [('Drilbur', 24), ('Koffing', 24)], 17: [('Golbat', 24), ('Krokorok', 25)], 18: [('Magnemite', 24), ('Porygon', 25)],
                 19: [('Golbat', 34), ('Weezing', 35)], 20: [('Krokorok', 34), ('Muk', 35)], 21: [('Houndoom', 35), ('Golbat', 35)], 22: [('Magneton', 35), ('Porygon2', 36)], 23: [('Klang', 35), ('Krokorok', 36)]}.items():
        set_party('TRAINER_TEAM_ROCKET_GRUNT_%d' % n, m, 'Helix Grunt')


if __name__ == '__main__':
    main()
    if len(sys.argv) > 1:
        for n in PLANS: picture(n, '%s/final_%s.png' % (sys.argv[1], n), 2)
    sys.exit(1 if BAD else 0)
