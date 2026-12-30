#!/usr/bin/env python3
"""Shining Helix: the lighthouse of Tidemark Point and its three floors.
Run from the repo root AFTER maps_tidemark.py (and rooms.py) and BEFORE tide_quests.py; safe to run again.
   python3 dev_scripts/gen4/lighthouse.py [picture folder]
Outside: set 97 = the island's own set 61 with the tower (lighthouse_art.py) in places Tidemark Point does not use. The town and the woods
         next to it keep set 61: every tile that can be seen across the border keeps its number.
Inside:  the kit of rooms.py. The lamp is dark until the Lighthouse Keeper quest (tide_quests.py) is done; then MARINA lights it.
Flags:   FLAG_0x0AF lamp lit, FLAG_0x0B0 item on the second floor (unused FireRed flags)."""
import json, os, re, struct, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
import refs, g4data, gen4map, anims, import_tiles, lighthouse_art as LA, shmap, maps_tidemark
import rooms as R, roomkit as K, harbor_art
from roomkit import Room, hsv, TINTS
from shmap import obj, sign, warp, npc_block, s_

PT, X0, Y0 = 'TidemarkPoint', 26, 28                      # the tower's top left corner on the map: 5 x 11 tiles, door (28, 38)
DOOR = (X0 + 2, Y0 + 10)
LIT, BALL = 'FLAG_0x0AF', 'FLAG_0x0B0'
F1, F2, F3 = 'TidemarkLighthouse_1F', 'TidemarkLighthouse_2F', 'TidemarkLighthouse_3F'
MID = {F1: 'MAP_TIDEMARK_LIGHTHOUSE_1F', F2: 'MAP_TIDEMARK_LIGHTHOUSE_2F', F3: 'MAP_TIDEMARK_LIGHTHOUSE_3F'}
FOLDER, SYM, SLOT = 'g4_tidemarkpoint', 'G4TidemarkPoint', 12
START, END = '@ --- lighthouse (made by dev_scripts/gen4/lighthouse.py) ---', '@ --- end of lighthouse ---'


# ================================================================ outside
def blocks(name):
    l = next(l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if l.get('name') == name + '_Layout')
    return np.fromfile(l['blockdata_filepath'], dtype='<u2').reshape(l['height'], l['width']).astype(int)


def outside():
    s = refs.sec(61)
    b, _ = maps_tidemark.point().build()
    seen = set(b.ravel() & 1023) | set(blocks('TidemarkWoods')[-10:].ravel() & 1023) | set(blocks('TidemarkTown')[:, :11].ravel() & 1023)
    keep = {m for m in seen if m >= 640}
    keep |= {v & 1023 for row in maps_tidemark.SEA for v in row if v & 1023 >= 640}
    tiles, meta, attr = [[r[:] for r in t] for t in s.tiles], [list(m) for m in s.meta], import_tiles.attributes(61)
    used = {e & 1023 for m in keep for e in s.meta[m - 640]}
    free_t = [i for i in range(1, 384) if i + 640 not in used]
    free_m = [m for m in range(641, 1024) if m not in keep]
    names = [l.split(',')[0].strip() for l in open('include/constants/metatile_behaviors.h') if l.startswith('    MB_')]
    look = {}
    def tile(t):
        for h in (0, 1):
            for v in (0, 1):
                k = [r[::-1] if h else r for r in (t[::-1] if v else t)]
                if str(k) in look: return look[str(k)] | h << 10 | v << 11 | SLOT << 12
        i = free_t.pop(0); tiles[i] = [r[:] for r in t]; look[str(t)] = 640 + i
        return 640 + i | SLOT << 12
    done = {}
    out = {}
    for lit in (False, True):
        g = LA.tower(lit)
        for j in range(LA.H // 16):
            for i in range(LA.W // 16):
                x, y = X0 + i, Y0 + j; v = int(b[y, x])
                if v & 1023 == 0x32: v = 0x3000                           # a bush would grow through the wall
                q = [[r[i * 16 + a:i * 16 + a + 8] for r in g[j * 16 + c:j * 16 + c + 8]] for c in (0, 8) for a in (0, 8)]
                if not any(c for t in q for r in t for c in r): continue
                src = refs.P.meta[v & 1023] if v & 1023 < 640 else s.meta[(v & 1023) - 640]
                assert not any(e & 1023 for e in src[4:]) and not v >> 10 & 3, ('ground under the tower is not plain', x, y, hex(v))
                top = [tile(t) if any(c for r in t for c in r) else 0 for t in q]
                door = (x, y) == DOOR
                solid = j >= 7                                            # the upper part: people walk behind it
                key = tuple(src[:4]) + tuple(top) + (door,)
                if key not in done:
                    m = free_m.pop(0); done[key] = m
                    meta[m - 640] = list(src[:4]) + top
                    attr[m - 640] = names.index('MB_ANIMATED_DOOR') | 1 << 29 if door else 0
                out[lit, x, y] = done[key] | (0x400 if solid else v & 0xf000)
    # a door you can walk through has no collision bit problem: doors are solid, like all others
    for (lit, x, y), v in out.items():
        if not lit: b[y, x] = v
    change = [(x, y, v) for (lit, x, y), v in sorted(out.items()) if lit and out[False, x, y] != v]
    class TS: pass
    ts = TS(); ts.tiles, ts.meta, ts.attr, ts.count = tiles, meta, attr, 384
    ts.pals = [list(p) for p in s.pals[:SLOT]] + [LA.PAL]
    install(ts)
    b.astype('<u2').tofile('data/layouts/%s/map.bin' % PT)
    lj = json.load(open('data/layouts/layouts.json'))
    next(l for l in lj['layouts'] if l.get('id') == 'LAYOUT_TIDEMARK_POINT')['secondary_tileset'] = 'gTileset_' + SYM
    shmap._dump('data/layouts/layouts.json', lj)
    refs._s.pop(97, None); [refs._img.pop(k) for k in list(refs._img) if k[1] == 97]
    door_anim(next(v for (l, x, y), v in out.items() if (x, y) == DOOR) & 1023)
    print('  outside: %d tiles, %d blocks, %d change when the lamp is lit' % (len(look), len(done), len(change)))
    return b, change


def install(ts):
    d = 'data/tilesets/secondary/' + FOLDER
    os.makedirs(d + '/palettes', exist_ok=True)
    import_tiles.tiles(d + '/tiles.png', ts)
    open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in ts.meta))
    open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % ts.count, *ts.attr))
    for i in range(16): import_tiles.pal('%s/palettes/%02d.pal' % (d, i), [tuple(c) for c in ts.pals[i]] if i < 13 else [(0, 0, 0)] * 16)
    open(d + '/palettes/%02d.pla' % SLOT, 'w').write('12\n')      # colour 12 is the burning lamp: it keeps its light at night
    F = {f: open('src/data/tilesets/%s.h' % f).read() for f in ('graphics', 'metatiles', 'headers')}; old = dict(F)
    if 'gTilesetTiles_%s[]' % SYM not in F['graphics']: F['graphics'] += import_tiles.TILE % (SYM, d)
    if 'gTilesetPalettes_%s[]' % SYM not in F['graphics']:
        F['graphics'] += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (SYM, ''.join('    INCGFX_U16("%s/palettes/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16)))
    if 'gMetatiles_%s[]' % SYM not in F['metatiles']: F['metatiles'] += import_tiles.META % (SYM, d, SYM, d)
    if 'gTileset_%s =' % SYM not in F['headers']: F['headers'] += import_tiles.HEAD % (SYM, 'TRUE', SYM, SYM, SYM, SYM, 'NULL')
    h = open('include/tilesets.h').read(); a = 'extern const struct Tileset gTileset_G4SeviiIslands123;\n'      # field_door.c needs it
    if 'gTileset_%s;' % SYM not in h:
        assert a in h; open('include/tilesets.h', 'w').write(h.replace(a, a + a.replace('G4SeviiIslands123', SYM)))
    for f in F:
        if F[f] != old[f]: open('src/data/tilesets/%s.h' % f, 'w').write(F[f])


def door_anim(m):
    """The double door slides open: 3 frames, like the other Gen 4 doors."""
    anims.DOORS['Lighthouse'] = (97, m, 'slide', 1, 13, 2, 13, 7, 4)
    anims.png('graphics/door_anims/g4_lighthouse.png', sum(anims.door('Lighthouse'), []))
    p = 'src/field_door.c'; t = open(p).read(); o = t
    a = 'static const u8 sDoorAnimTiles_G4Hall8[] = INCGFX_U8("graphics/door_anims/g4_hall8.png", ".4bpp");\n'
    if 'sDoorAnimTiles_G4Lighthouse' not in t:
        assert a in t; t = t.replace(a, a + a.replace('G4Hall8', 'G4Lighthouse').replace('g4_hall8', 'g4_lighthouse'))
    row = '    {\n        .metatileNum = 0x%X, // Lighthouse\n        .tileset = &gTileset_%s,\n        .sound = DOOR_SOUND_NORMAL,\n        .size = DOOR_SIZE_G4,\n        .tiles = sDoorAnimTiles_G4Lighthouse,\n    },\n' % (m, SYM)
    t = re.sub(r'    \{\n        \.metatileNum = 0x\w+, // Lighthouse\n.*?\n    \},\n', '', t, flags=re.S)
    k = t.index('.tiles = sDoorAnimTiles_G4Hall8,'); k = t.index('    },\n', k) + len('    },\n')
    t = t[:k] + row + t[k:]
    if t != o: open(p, 'w').write(t)


# ================================================================ inside
TINTS['lime'] = hsv(lambda h, s, v: (210, s * .22, min(1, v * 1.04)))            # whitewashed wall
OCT = ['    .....    ', '  .........  ', ' ........... ', '.............', '.............', '.............', ' ........... ', '   .......   ']


def ladders(r, ts_cells):
    mb = [l.split(',')[0].strip() for l in open('include/constants/metatile_behaviors.h') if l.startswith('    MB_')]
    for x, y in ts_cells:
        c = r.cells[x, y]; c.attr = c.attr & ~0x1ff | mb.index('MB_LADDER'); c.block = False


def round_room(name, folder, plan, **kw):
    return Room('LIGHTHOUSE_' + name, folder, kw.pop('st', 'cabin'), plan, **kw)


def inside():
    R.SETS.clear(); R.MAPS.clear()
    a = round_room('1F', F1, OCT, tint={'wall': 'lime'})
    a.add('seamap', 4, 0).add('ladderup', 7, 0).add('porthole2', 3, 1).add('cupboard', 9, 1)
    a.rug('blue', 4, 4, 5, 4, 'sea')
    a.add('woodtable', 5, 5).add('ochairL', 4, 5).add('ochairR', 7, 6)
    a.add('ropes', 0, 5).add('barrel', 12, 5).add('barrel', 12, 6).add('barrel', 11, 5).add('box', 11, 8).add('plant', 1, 7)
    ladders(a, [(7, 2)]); a.mat(6)
    ts = R.tileset('Lighthouse1', 'lighthouse_1')
    R.put(F1, a, ts, exits={0: (6, 9)})
    b = round_room('2F', F2, OCT[:7] + ['    .....    '], tint={'wall': 'lime'})
    b.add('ladderup', 5, 0).add('hatch', 7, 2).add('bookcase', 2, 1).add('porthole2', 9, 1).add('drawers', 10, 1)
    b.add('shipbed', 10, 5)
    b.rug('blue', 3, 4, 5, 4, 'sea')
    b.add('woodtable', 5, 5).add('book', 5, 5, over=True).add('ochairL', 4, 5)
    b.add('cratestack', 0, 5)
    ladders(b, [(5, 2), (7, 2)])
    ts = R.tileset('Lighthouse2', 'lighthouse_2')
    R.put(F2, b, ts)
    plan = ['    .....    ', '  .........  ', ' ........... ', '.............', '.............', ' ........... ', '   .......   ']
    lamp = []
    for kind in ('lensdark', 'lenslit'):
        c = round_room('3F' if kind == 'lensdark' else '3F_LIT', F3, plan, st='gallery', tint={'floor': 'lime'})
        for (x, y), row in sorted(c.wall.items()):
            if row == 0:
                l, r_ = (x - 1, y) not in c.wall or c.wall[x - 1, y] != 0, (x + 1, y) not in c.wall or c.wall[x + 1, y] != 0
                c.add('seaglassL' if l else 'seaglassR' if r_ else 'seaglass', x, y)
        c.add(kind, 5, 3)
        c.add('hatch', 3, 7)
        ladders(c, [(3, 7)])
        lamp.append(c)
    ts = R.tileset('Lighthouse3', 'lighthouse_3')
    R.put(F3, lamp[0], ts); ts.rooms.append(lamp[1])
    return lamp


# ================================================================ people and scripts
G, M = 'OBJ_EVENT_GFX_', 'MOVEMENT_TYPE_FACE_'


def new(name, music='MUS_RG_SEVII_123'):
    h = shmap.header(MID[name], name, 'LAYOUT_ROOM_LIGHTHOUSE_' + name[-2:], music, 'MAP_TYPE_INDOOR', mapsec='MAPSEC_ROUTE_2')
    h.update(connections=None, object_events=[], warp_events=[], coord_events=[], bg_events=[])
    return h


def texts(n, **kw): return ''.join('%s_Text_%s:\n%s\n\n' % (n, k, s_(v)) for k, v in kw.items())


def write_maps():
    E = F1 + '_EventScript_'
    a = new(F1)
    a['object_events'] = [obj(G + 'FISHERMAN', 9, 6, E + 'Sailor', M + 'LEFT'), obj(G + 'SPECIES(WINGULL)', 3, 7, E + 'Wingull', 'MOVEMENT_TYPE_LOOK_AROUND')]
    a['warp_events'] = [warp(6, 9, 'MAP_TIDEMARK_POINT', 0), warp(7, 2, MID[F2], 0)]
    a['bg_events'] = [sign(4, 1, E + 'Chart'), sign(5, 1, E + 'Chart')]
    shmap.save_map(F1, a, F1 + '_MapScripts::\n\t.byte 0\n\n'
                   + """%(E)sSailor::
	lock
	faceplayer
	goto_if_set %(f)s, %(E)sSailorLit
	msgbox %(n)s_Text_Sailor
	release
	end

%(E)sSailorLit::
	msgbox %(n)s_Text_SailorLit
	release
	end

%(E)sWingull::
	lock
	faceplayer
	playmoncry SPECIES_WINGULL, CRY_MODE_NORMAL
	msgbox %(n)s_Text_Wingull
	waitmoncry
	release
	end

""" % dict(E=E, n=F1, f=LIT)
                   + texts(F1, Sailor='I sailed home by this light for/thirty years.|Last month I nearly hit the rocks./The lamp up there is still dark.|The keeper is on the top floor. She/could use some good news.',
                           SailorLit='Look at that! I saw the light from/the far side of the bay.|I put my boat back in the water/this morning.',
                           Wingull='WINGULL is guarding a sandwich./It\'s not its sandwich.')
                   + npc_block(F1, 'Chart', 'An old sea chart of MAREA.|Someone drew a great silver bird/over the deepest water, and wrote:/“It sleeps here.”', 'MSGBOX_SIGN'))
    E = F2 + '_EventScript_'
    b = new(F2)
    b['object_events'] = [g4data.item_ball(10, 7, E + 'ItemBall', BALL)]
    b['warp_events'] = [warp(7, 2, MID[F1], 1), warp(5, 2, MID[F3], 0)]
    b['bg_events'] = [sign(5, 6, E + 'Log'), sign(6, 6, E + 'Log'), sign(5, 5, E + 'Log'), sign(6, 5, E + 'Log')]
    shmap.save_map(F2, b, F2 + '_MapScripts::\n\t.byte 0\n\n' + E + 'ItemBall::\n\tfinditem ITEM_DIVE_BALL, 3\n\tend\n\n'
                   + npc_block(F2, 'Log', 'The LIGHT BOOK. One page is very/old, and the ink is almost gone.|“Third night of the storm. The sea/stood up like a wall.”|“The wind took our light. We were/sure it was the end.”|'
                               '“Then two silver wings opened over/the harbor, and the wave broke.”|“It looked up at the dark tower./I think it was looking for us.”|“From now on the light burns every/night, so it knows we remember.”', 'MSGBOX_SIGN'))
    c = new(F3)
    E = F3 + '_EventScript_'
    c['object_events'] = [obj(G + 'GIRL_3', 8, 6, E + 'Marina', M + 'LEFT')]
    c['warp_events'] = [warp(3, 7, MID[F2], 1)]
    c['bg_events'] = [sign(x, 6, E + 'Lamp') for x in (5, 6, 7)] + [sign(6, 1, E + 'Window'), sign(5, 1, E + 'Window'), sign(7, 1, E + 'Window')]
    shmap.save_map(F3, c, '')
    last = 'TidemarkTown_ShellHouse'
    for n in (F1, F2, F3):
        shmap.add_to_group(n, 'gMapGroup_IndoorTidemark'); shmap.add_script_include(n, last); last = n
    return c


def lamp_scripts(lamp):
    n, E = F3, F3 + '_EventScript_'
    dark, lit = lamp[0].blocks, lamp[1].blocks
    turn = ''.join('\tsetmetatile %d, %d, 0x%X, %d\n' % (x, y, v & 1023, v >> 10 & 3) for y, r in enumerate(lit) for x, v in enumerate(r) if v != dark[y][x])
    open('data/maps/%s/scripts.inc' % n, 'w').write("""%(n)s_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, %(E)sOnLoad
	.byte 0

%(E)sOnLoad::
	call_if_set %(f)s, %(E)sLight
	end

%(E)sLight::
%(turn)s	return

%(E)sMarina::
	lock
	faceplayer
	goto_if_set %(f)s, %(E)sMarinaLit
	getqueststate QUEST_LIGHTHOUSE_KEEPER
	goto_if_eq VAR_RESULT, QUEST_STATE_DONE, %(E)sMarinaLens
	msgbox %(n)s_Text_Marina
	release
	end

%(E)sMarinaLit::
	msgbox %(n)s_Text_MarinaLit
	release
	end

%(E)sMarinaLens::
	msgbox %(n)s_Text_MarinaLens
	checkitemspace ITEM_DAMP_ROCK
	goto_if_eq VAR_RESULT, FALSE, %(E)sMarinaFull
	closemessage
	fadescreen FADE_TO_BLACK
	playse SE_CLICK
	delay 40
	playse SE_CLICK
	delay 30
	setflag %(f)s
	call %(E)sLight
	special DrawWholeMapView
	fadescreen FADE_FROM_BLACK
	playse SE_SWITCH
	delay 40
	msgbox %(n)s_Text_MarinaTurn
	closemessage
	delay 30
	playmoncry SPECIES_LUGIA, CRY_MODE_NORMAL
	waitmoncry
	delay 20
	msgbox %(n)s_Text_MarinaHeard
	giveitem ITEM_DAMP_ROCK
	msgbox %(n)s_Text_MarinaGift
	release
	end

%(E)sMarinaFull::
	msgbox %(n)s_Text_MarinaFull
	release
	end

%(E)sLamp::
	lockall
	goto_if_set %(f)s, %(E)sLampLit
	msgbox %(n)s_Text_LampDark
	releaseall
	end

%(E)sLampLit::
	msgbox %(n)s_Text_LampLit
	releaseall
	end

""" % dict(n=n, E=E, f=LIT, turn=turn)
        + npc_block(n, 'Window', 'You can see all of TIDEMARK ISLE/from up here.|Far out, the water is so deep it/looks black.', 'MSGBOX_SIGN')
        + texts(n, Marina='Hi! I\'m MARINA. I keep the light./Or I would, if we had one.|The storm broke the lens in three./GRANDPA is looking for the pieces./He\'s down in TIDEMARK.|Could you help him? He won\'t say/it, but his knees are bad.',
                MarinaLens='GRANDPA sent the lens up! You found/all three pieces? You?|Nobody lights a lamp like this/alone. Come here. Hold that side.|Ready? One… two…',
                MarinaTurn='MARINA: It works! Look how far out/it goes…', MarinaHeard='…Did you hear that?|It came from under the water. It/sounded… happy.|GRANDPA always said something out/there watches for our light.|Here. This washed up on the night/of the storm. It never gets dry.',
                MarinaGift='If the sea ever sounds angry, come/up here and make sure the lamp is/still burning. Promise?', MarinaLit='Every night at sunset, I wind the/lamp and say good night to the sea.|Some nights it answers.',
                MarinaFull='Oh, wait, your BAG is full! I want/to give you something for this.|Make some room first. We\'ll light/it together.',
                LampDark='The great lamp. There is an empty/ring where the lens should be.', LampLit='The great lamp. It\'s warm, and it/hums a little.'))


def patch_point(change):
    p, q = 'data/maps/%s/map.json' % PT, 'data/maps/%s/scripts.inc' % PT
    m = json.load(open(p))
    m['warp_events'] = [warp(*DOOR, MID[F1], 0)]
    shmap._dump(p, m)
    t = open(q).read()
    t = re.sub(r'\n*' + re.escape(START) + r'.*?' + re.escape(END) + r'\n?', '\n', t, flags=re.S)
    E = PT + '_EventScript_Light'
    t = re.sub(r'^TidemarkPoint_MapScripts::\n(\tmap_script MAP_SCRIPT_ON_LOAD, %sOnLoad\n)?' % E, 'TidemarkPoint_MapScripts::\n\tmap_script MAP_SCRIPT_ON_LOAD, %sOnLoad\n' % E, t)
    for k, new_ in (('Builder', 'The big storm cracked our old/lighthouse from top to bottom.|We built it up again, stone by/stone. Isn\'t she pretty?|Go on in! The door is never/locked. That is the rule here.'),
                    ('BuildSign', 'TIDEMARK LIGHTHOUSE/“For the one below the waves.”')):
        t = re.sub(r'(TidemarkPoint_Text_%s:\n)(\t\.string .*\n)+' % k, lambda g: g.group(1) + s_(new_) + '\n', t)
    t = t.rstrip('\n') + '\n\n' + START + '\n%sOnLoad::\n\tcall_if_set %s, %sShine\n\tend\n\n%sShine::\n' % (E, LIT, E, E)
    t += ''.join('\tsetmetatile %d, %d, 0x%X, %d\n' % (x, y, v & 1023, v >> 10 & 3) for x, y, v in change) + '\treturn\n' + END + '\n'
    open(q, 'w').write(t)
    return m


def main():
    b, change = outside()
    m = patch_point(change)
    g4data.check(PT, b, m)
    lamp = inside()
    write_maps(); R.apply(); lamp_scripts(lamp)
    ok = R.check()
    print('  sizes:', ', '.join('%s %d/%d' % (n, len(t.tiles), len(t.meta)) for n, t in R.SETS.items()))
    if len(sys.argv) > 1:
        g4data.picture(PT, sys.argv[1] + '/TidemarkPoint.png', people=False)
        for n in R.MAPS: K.picture(n).convert('RGB').save('%s/%s.png' % (sys.argv[1], n))
    return ok


if __name__ == '__main__': sys.exit(0 if main() else 1)
