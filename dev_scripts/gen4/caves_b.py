#!/usr/bin/env python3
"""Shining Helix dungeons, part B: Frostbite Cavern (3 floors), Snowmelt Grotto, Drake's Pass, Pyro Cave (2 floors), Magmaw Hideout (3 floors).
Run from the repo root, after the town/route scripts (maps_frisk.py and maps_drake.py make first versions of the grotto and the pass; this one replaces them).
Safe to run again.   python3 dev_scripts/gen4/caves_b.py [picture folder]"""
import json, os, re, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
from PIL import Image, ImageDraw
import shmap, g4data
from shmap import obj, sign, set_party, add_flag, mons, set_encounters, s_
from g4data import hidden, smash_rock, boulder, item_ball
import cave4_b
from cave4_b import Theme, Cave, grab, grab_map, draw, SOLID

OUT = sys.argv[1] if len(sys.argv) > 1 else None
HF = 'FLAG_HIDDEN_ITEM_'


# =============================================================================================== small helpers for people, items, text
def lines_ok(t):
    for l in re.split(r'[/|]', t): assert len(re.sub(r'\{[A-Z]+\}', 'PLAYERX', l)) <= 36, 'too long: %r' % l
    return t


class Floor(Cave):
    """A cave floor plus its map data."""
    def start(self, name, mapid, music, mapsec, group='gMapGroup_IndoorTidemark', after=None, keep=False):
        self.name, self.mapid, self.music, self.mapsec, self.group, self.after, self.keepold = name, mapid, music, mapsec, group, after, keep
        self.known = ''; self.text = []; g4data._n[0] = 0
        return self
    def lv(self, x, y): self._heights() if not hasattr(self, 'H') else None; return self._elev(x, y)
    def person(self, gfx, x, y, label, text=None, move='MOVEMENT_TYPE_FACE_DOWN', flag='0', script=None, **kw):
        self.objects.append(obj(gfx, x, y, '%s_EventScript_%s' % (self.name, label), move, flag=flag, elevation=self._elev(x, y), **kw))
        if text: self.text.append(shmap.npc_block(self.name, label, lines_ok(text)))
        if script: self.text.append(script)
    def fighter(self, gfx, x, y, label, tid, sight, move, intro=None, defeat=None, post=None, team=None, script=None):
        """a trainer; without intro the old script of the map is used"""
        self.objects.append(shmap.trainer(gfx, x, y, script or '%s_EventScript_%s' % (self.name, label), move, sight, elevation=self._elev(x, y)))
        if intro: self.text.append(shmap.trainer_block(self.name, label, 'TRAINER_' + tid, *(lines_ok(t) for t in (intro, defeat, post))))
        if team: set_party('TRAINER_' + tid, team)
    def ball(self, x, y, item, flag, label=None):
        label = label or 'Item' + ''.join(p.capitalize() for p in item.split('_'))
        self.objects.append(dict(item_ball(x, y, '%s_EventScript_%s' % (self.name, label), flag), elevation=self._elev(x, y)))
        if not (self.keepold and '%s_EventScript_%s::' % (self.name, label) in self.keepold): self.text.append('%s_EventScript_%s::\n\tfinditem ITEM_%s\n\tend\n\n' % (self.name, label, item))
    def secret(self, x, y, item, flag): self.signs.append(hidden(x, y, 'ITEM_' + item, HF + flag if not flag.startswith('FLAG') else flag, self._elev(x, y)))
    def note(self, x, y, label, text, *more):
        """something to read on a solid prop; more = further cells of the same prop"""
        for p in ((x, y),) + more: self.signs.append(sign(p[0], p[1], '%s_EventScript_%s' % (self.name, label)))
        self.text.append(shmap.npc_block(self.name, label, lines_ok(text), 'MSGBOX_SIGN'))
    def gate(self, kind, x, y): self.objects.append(dict({'rock': smash_rock, 'boulder': boulder}[kind](x, y), elevation=self._elev(x, y)))

    def finish(self, gates=(), border=0x691, encounters=None, alone=(), leaves=()):
        b, bad = self.build()
        if bad: print('  %s: %d pairs never seen in FRLG caves:' % (self.name, len(bad)), bad[:14])
        ok = self.check(self.name, gates, alone, leaves); n = self.name
        d = 'data/layouts/' + n; os.makedirs(d, exist_ok=True)
        b.astype('<u2').tofile(d + '/map.bin'); np.full((2, 2), border).astype('<u2').tofile(d + '/border.bin')
        lid = 'LAYOUT_' + self.mapid[4:]
        shmap.add_layout(lid, n + '_Layout', self.w, self.h, n, primary='gTileset_' + self.th.name, secondary='gTileset_%sRock' % self.th.name)
        body = ''.join(self.text)
        if self.keepold:                                   # existing map: header and story scripts stay
            m = json.load(open('data/maps/%s/map.json' % n)); s = self.keepold + '\n@ --- cave b additions ---\n' + body
        else:
            m = shmap.header(self.mapid, n, lid, self.music, 'MAP_TYPE_UNDERGROUND', mapsec=self.mapsec); s = n + '_MapScripts::\n\t.byte 0\n\n' + body
        m['object_events'], m['warp_events'], m['coord_events'], m['bg_events'] = self.objects, self.warps, [], self.signs
        for o in self.objects + self.signs:
            l = o.get('script', '0x0')
            assert l.startswith('EventScript_') or l == '0x0' or l + '::' in s or l + '::' in self.known, 'no script ' + l
        assert len(self.objects) <= 64
        shmap.save_map(n, m, s.rstrip('\n') + '\n')
        if not self.keepold or self.after: shmap.add_to_group(n, self.group); shmap.add_script_include(n, self.after)
        if encounters: set_encounters(self.mapid, *encounters[:1], **encounters[1])
        FLOORS.append(self); return ok
FLOORS = []


def old(name):
    """the scripts a map had before this script came along"""
    return open('data/maps/%s/scripts.inc' % name).read().split('@ --- cave b additions ---')[0].rstrip('\n') + '\n'


def land(rate, rows): return dict(land_mons={'encounter_rate': rate, 'mons': mons(rows)})
def wild(label, rate, rows, water=None):
    d = land(rate, rows)
    if water: d['water_mons'] = {'encounter_rate': 4, 'mons': mons(water)}
    return (label, d)


# =============================================================================================== props shared by the bases
def grey(c):
    """green floor showing through railings -> steel plate"""
    r, g, b = c
    return (136, 144, 152) if g > r and g > b + 8 else c


def paint(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': im.putpixel((x, y), (*pal[ch], 255))
    return im


FIRE = paint(['................', '.......r........', '......rr........', '......rar..r....', '.....raar.rr....', '....raayarar....', '....rayyyaar....', '...raayyyyar....',
              '...rayywwyaar...', '...rayywwyyar...', '....rayywyar....', '..bbraayyaarbb..', '.bnnbbraarbbnnb.', '..bbnnbbbbnnbb..', '.bnnbbnnnnbbnnb.', '..bb..bbbb..bb..'],
             dict(r=(216, 56, 32), a=(248, 136, 40), y=(248, 208, 72), w=(248, 248, 200), b=(72, 40, 32), n=(136, 80, 48)))


def rails(w, h, kind='full'):
    """steel fence round w x h cells, drawn from the pieces of the Facility set; the middle stays open"""
    f = lambda t: grab('e:Facility', [[t]], (0x228, 0x229, 0x22a, 0x202, 0x203), tint=grey)
    return f


def flip(im): return im.transpose(Image.FLIP_LEFT_RIGHT)
def recolour(im, fn):
    o = im.copy(); q = o.load()
    for y in range(o.height):
        for x in range(o.width):
            if q[x, y][3]: q[x, y] = (*(min(255, max(0, int(v))) for v in fn(q[x, y][:3])), 255)
    return o


def glow(th, name, w, h, warm, k=.45):
    """dithered pool of light on the floor, w x h cells"""
    im = Image.new('RGBA', (w * 16, h * 16)); fp = th.picture(0x281).load()
    for y in range(h * 16):
        for x in range(w * 16):
            d = ((x - w * 8 + .5) / (w * 8)) ** 2 + ((y - h * 8 + .5) / (h * 8)) ** 2
            if d < .5 or d < .9 and (x + y) % 2 == 0:
                q = min(.8, k * 1.5) if d < .16 or d < .26 and (x + y) % 2 == 0 else k; im.putpixel((x, y), (*(int(a * (1 - q) + b * q) for a, b in zip(fp[x % 16, y % 16], warm)), 255))
    th.prop(name, im, None)


def base_props(th):
    f = 'e:Facility'; F = (0x228, 0x229, 0x22a, 0x202, 0x203)
    p = th.prop
    pl = grab(f, [[0x2f1]]); m = np.array(pl)[..., :3].reshape(-1, 3).mean(0); calm = lambda c: [m[i] * .55 + (sum(c) / 3 if i != 2 else sum(c) / 3 + 8) * .45 for i in range(3)]
    p('plate', recolour(pl, calm), None)
    p('stripe', recolour(grab(f, [[0x2f2, 0x2f3]]), lambda c: c if c[0] > c[2] + 50 else calm(c)), None)
    p('reactor', grab_map('AQUA_HIDEOUT_B2F', 20, 0, 23, 5, F).crop((0, 0, 64, 96)), None)
    p('engine', grab_map('AQUA_HIDEOUT_B2F', 17, 6, 18, 8, F), None)
    p('server', grab_map('AQUA_HIDEOUT_B2F', 7, 11, 9, 12, F).crop((0, 0, 48, 24)), None)
    p('stack', grab_map('AQUA_HIDEOUT_B2F', 2, 6, 4, 8, F), None)
    p('desk', grab_map('AQUA_HIDEOUT_B2F', 11, 5, 12, 6, F), None)
    p('stool', grab_map('AQUA_HIDEOUT_B2F', 11, 7, 11, 7, F), None)
    p('bin', grab_map('AQUA_HIDEOUT_B2F', 13, 6, 13, 6, F), None)
    p('tank', grab_map('AQUA_HIDEOUT_B1F', 24, 18, 24, 19, F), None)
    t = th.props['tank']; blue = lambda c: c[2] > c[0] + 56 and c[1] > c[0] + 20
    p('tankG', flip(recolour(t, lambda c: (c[0], c[2] * .92, c[1] * .62) if blue(c) else c)), None)          # another cell line, seen from the other side
    p('tank0', recolour(t, lambda c: [v * .45 + 20 for v in (sum(c) / 3,) * 3] if blue(c) else c), None)      # empty and dark
    p('wood', grab_map('AQUA_HIDEOUT_B1F', 21, 1, 22, 3, F), None)
    p('glass', grab_map('AQUA_HIDEOUT_B1F', 15, 7, 16, 8, F).crop((0, 0, 32, 30)), None)
    p('board', grab_map('AQUA_HIDEOUT_B1F', 17, 15, 18, 16, F), None)
    p('cont', grab_map('ROCKET_HIDEOUT_B1F', 16, 21, 17, 23, (0x281, 0x282, 0x283, 0x287, 0x285)), None)
    p('ybox', grab_map('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, (0x281, 0x282, 0x283, 0x287, 0x285)), None)


def crystals(th, name, ids, keep):
    """the ore crystals of the Emerald caves, without the rock behind them"""
    for i, t in enumerate(ids):
        im = grab('e:Cave', [[t]]); px = im.load()
        for y in range(16):
            for x in range(16):
                if not keep(*px[x, y][:3]): px[x, y] = (0, 0, 0, 0)
        th.prop('%s%d' % (name, i), im, None)


def pad(im, w=None, h=None):
    """onto whole 16 x 16 cells"""
    W, H = w or -(-im.width // 16) * 16, h or -(-im.height // 16) * 16
    o = Image.new('RGBA', (W, H)); o.paste(im, (0, 0)); return o


def ice_theme():
    th = Theme('CaveBIce', 'SeafoamIslands', [2, 3, 5], sec7=True, pals={1: lambda c: (c[0] * .45 + 20, c[1] * .75 + 40, c[2] * .8 + 90)})
    th.bank = ((82, 98, 131), (98, 123, 172), (238, 238, 246), None, None); th.step = ((238, 238, 246), (189, 197, 230), (98, 123, 172)); th.shade = (98, 123, 172); th.shade_m = (96, 104, 120); th.base_shade = (172, 180, 213)
    base_props(th); glow(th, 'glow', 3, 3, (248, 176, 88))
    f = 'e:Facility'
    th.prop('wall', f, [[0x2e0], [0x221]]); th.prop('wallA', f, [[0x2e0], [0x222]]); th.prop('wallB', f, [[0x2e0], [0x223]]); th.prop('wallC', f, [[0x2e0], [0x224]])
    crystals(th, 'gem', (0x31e, 0x31f), lambda r, g, b: b > r + 24 or b > 200 and g > 150)
    th.prop('fire', FIRE, None)
    return th


def wall(c, x0, x1, y, extra=()):
    """steel wall, two rows, y = the lower one; extra = {x: 'wallA'...}"""
    if 'wallL' not in c.th.props:
        for n, px in (('wallL', (0, 1, 2, 3)), ('wallR', (15, 14, 13, 12))):
            im = c.th.props['wall'].copy()
            for v in range(3, 32):
                for u, col in zip(px, ((72, 72, 96), (232, 232, 240), (168, 176, 192), (104, 112, 136))): im.putpixel((u, v), (*col, 255))
            c.th.prop(n, im, None)
    for x in range(x0, x1 + 1): c.put(x, y - 1, dict(extra).get(x, 'wallL' if x == x0 else 'wallR' if x == x1 else 'wall'))


MUSIC = 'MUS_RG_ROCKET_HIDEOUT'
R, L, U, D = ('MOVEMENT_TYPE_FACE_' + k for k in ('RIGHT', 'LEFT', 'UP', 'DOWN'))
PEB = [[[0x2dd, 0x2de]], [[0x2d5, 0x2d6]]]


def gems(c, *pts, k='gem'):
    for i, (x, y) in enumerate(pts): c.put(x, y, k + str(i % 2))


def frostbite(th):
    P = 'FrostbiteCavern'; o = old(P)
    add_flag('FLAG_ITEM_FROSTBITE_CAVERN_NEVER_MELT_ICE', 'FLAG_UNUSED_0x4FA'); add_flag('FLAG_ITEM_FROSTBITE_CAVERN_WATER_STONE', 'FLAG_UNUSED_0x4FF')
    c = Floor(th, 52, 44, seed=7, ring=True).start(P, 'MAP_FROSTBITE_CAVERN', None, None, keep=o)
    c.blob(10, 36, 7, 4.5); c.rect(14, 34, 24, 38); c.tunnel([(10, 34), (9, 27), (13, 22)], 4)
    c.blob(25, 19, 14, 9.5, seed=4); c.rect(20, 5, 30, 12)
    c.tunnel([(36, 27), (47, 28)], 5); c.tunnel([(33, 23), (38, 27)], 5); c.blob(45, 29, 4.5, 4.5)
    c.blob(42, 15, 7, 7, 2, rough=.08); c.rect(37, 14, 47, 23, 2)
    c.tunnel([(12, 18), (7, 15)], 3); c.blob(7, 11, 4.5, 4)
    c.tunnel([(28, 27), (30, 33)], 3); c.blob(33, 36, 6, 3.5); c.blob(43, 37.5, 4, 2.8); c.tunnel([(38, 37), (41, 37)], 2)
    c.rock(24, 27, 26, 33); c.rock(12, 27, 16, 32); c.rock(15, 27, 24, 29); c.rect(18, 30, 22, 33)
    c.rect(21, 5, 29, 9, 1, 'w'); c.blob(25, 11, 6, 3, None, 'w'); c.blob(25, 19.5, 9.5, 5.2, None, 'i', rough=.1)
    for b in ((10, 37, 3, 2), (35, 36, 3, 1.6), (43, 19, 3, 2.4), (13, 23, 2.4, 1.6), (7, 11, 2.4, 1.8), (37, 25, 2.4, 1.6), (18, 36, 2.4, 1.4)): c.blob(*b, None, 'h')
    c.blob(45, 28, 3, 2, None, 'i')
    c.exit(9, 40, 'MAP_FROSTBITE_ROUTE', 0)
    c.ladder_down(45, 11, 'MAP_FROSTBITE_CAVERN_B1F', 0)
    c.ladder_up(20, 31, 'MAP_FROSTBITE_CAVERN_B2F', 1, wall=False)
    c.ledge(18, 22, 33)
    c.stairs(41, 42, 23)
    c.fall(24, 26, 0, 4)
    # HELIX crates on the shelf
    c.put(37, 15, 'stack'); c.put(41, 9, 'wood'); c.put(43, 9, 'ybox'); c.put(46, 16, 'cont'); c.put(46, 19, 'ybox'); c.put(38, 19, 'ybox')
    c.seep(7, 7)
    c.fighter('OBJ_EVENT_GFX_ROCKET_M', 8, 28, 'Grunt1', None, 4, R)
    c.fighter('OBJ_EVENT_GFX_ROCKET_F', 42, 17, 'Grunt2', None, 5, D)
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_M', 35, 35, 'Gilbert', 'COOLTRAINER_GILBERT', 4, L, 'My beard froze solid an hour ago.|A hot battle will thaw it!', 'Now my pride is frozen, too.',
              'HELIX carries boxes up and down/that ladder all night long.|The boxes hum. Boxes should/not hum.', [('Sealeo', 31), ('Beartic', 32), ('Sneasel', 32)])
    c.ball(6, 11, 'ULTRA_BALL', 'FLAG_ITEM_FROSTBITE_CAVERN_ULTRA_BALL'); c.plug(8, 14); c.gate('boulder', 8, 14)
    c.ball(44, 38, 'MAX_REVIVE', 'FLAG_ITEM_FROSTBITE_CAVERN_MAX_REVIVE'); c.plug(39, 37, False); c.gate('rock', 39, 37)
    c.ball(26, 19, 'NEVER_MELT_ICE', 'FLAG_ITEM_FROSTBITE_CAVERN_NEVER_MELT_ICE')
    c.secret(5, 12, 'PP_UP', 'ROCKET_HIDEOUT_B1F_PP_UP'); c.secret(48, 29, 'ICE_STONE', 'CERULEAN_CAVE_1F_ULTRA_BALL');
    c.note(37, 17, 'CrateNote', 'HELIX SAMPLE 12: ICE CORE/Keep below zero at all times.|Someone added: “So do we.”', (38, 17), (39, 17))
    gems(c, (5, 9), (9, 10), (40, 12), (48, 26), (36, 38), (22, 35), (33, 13), (13, 16))
    c.heap(26, keep=[(x, y) for x in range(8, 13) for y in range(20, 40)]); c.ice_puzzle((26, 19), 16, 3, (12, 12, 38, 26), 3); c.top([0x2cf], 60); c.speckle([[[0x2d5, 0x2d6], [0x2dd, 0x2de]]] + PEB, 26)
    return c


GRUNTM, GRUNTF, SCI = 'OBJ_EVENT_GFX_ROCKET_M', 'OBJ_EVENT_GFX_ROCKET_F', 'OBJ_EVENT_GFX_SCIENTIST'


def frostbite_b1(th):
    P = 'FrostbiteCavern_B1F'
    c = Floor(th, 48, 40, seed=11, ring=True).start(P, 'MAP_FROSTBITE_CAVERN_B1F', MUSIC, 'MAPSEC_ROCK_TUNNEL', after='FrostbiteCavern')
    c.blob(8, 12, 5.5, 4.5); c.tunnel([(11, 13), (18, 14)], 4)
    c.tunnel([(25, 20), (25, 25)], 5); c.blob(24, 29, 13, 6)
    c.rect(16, 9, 34, 19, 1, 'm')
    c.tunnel([(34, 28), (43, 26)], 5); c.blob(41, 14, 4.8, 6.5, 2, rough=.08); c.rect(38, 14, 44, 21, 2)
    c.blob(8, 29, 6.5, 5); c.tunnel([(9, 29), (15, 30)], 4); c.tunnel([(7, 18), (7, 23)], 3)
    c.blob(8, 28, 4.6, 3, None, 'w'); c.rect(4, 27, 13, 31, None, 'w'); c.rect(8, 28, 9, 29, None, 'f')
    c.blob(40, 34, 4, 2.6); c.tunnel([(39, 28), (40, 33)], 3); c.rock(30, 31, 38, 33)
    c.blob(25, 30, 5, 2.4, None, 'i'); c.blob(18, 28, 2.4, 1.6, None, 'h'); c.blob(41, 15, 2.6, 2.2, None, 'h'); c.blob(9, 12, 2.6, 1.6, None, 'h'); c.blob(32, 28, 2, 1.6, None, 'h')
    c.extra[4:7, 14:37] = -1
    c.ladder_up(7, 9, 'MAP_FROSTBITE_CAVERN', 1, wall=False)
    c.ladder_down(41, 10, 'MAP_FROSTBITE_CAVERN_B2F', 0)
    c.stairs(41, 42, 21)
    wall(c, 16, 34, 8, {22: 'wallB', 23: 'wallC', 27: 'wallA'})
    for x in range(16, 35, 2): c.put(x, 19, 'stripe', False, cells=[(0, 0)] if x == 34 else None)
    for x, a, b in ((18, 'tank', 'tankG'), (20, 'tankG', 'tank0'), (22, 'tank0', 'tank')): c.put(x, 10, a); c.put(x, 15, b)
    c.put(26, 14, 'desk'); c.put(26, 16, 'stool', False); c.put(29, 14, 'desk'); c.put(29, 16, 'stool', False)
    c.put(29, 9, 'engine'); c.put(31, 9, 'engine'); c.put(33, 9, 'server', cells=[(0, 0), (0, 1), (1, 0), (1, 1)])
    c.put(24, 9, 'glass'); c.put(16, 9, 'board'); c.put(33, 16, 'ybox'); c.put(16, 17, 'bin')
    c.put(15, 25, 'wood'); c.put(17, 25, 'ybox'); c.put(31, 24, 'stack'); c.put(19, 32, 'cont')
    c.fighter(SCI, 24, 12, 'Ivan', 'SCIENTIST_IVAN', 5, D, "Don't bump the glass! Those/cells are older than FRISKHOLD.", "You've ruined a whole week of/thawing!",
              'We wake up sleeping cells and/copy the shine out of them.|GENE calls it progress. I just/call it cold.', [('Vanilluxe', 32), ('Magneton', 32), ('Porygon2', 33)])
    c.fighter(GRUNTF, 30, 29, 'Grunt4', 'TEAM_ROCKET_GRUNT_26', 5, L, 'You again? I mean… who are you?', 'I should have worn mittens.', 'My boots froze to the floor on/my first day here.', [('Weavile', 32), ('Weezing', 32)])
    c.fighter(GRUNTM, 40, 18, 'Grunt5', 'TEAM_ROCKET_GRUNT_27', 4, D, 'The ladder is for HELIX staff!/Show me your card!', 'You could have just lied…', 'LOCUS is on the floor below, by/the big freezer.', [('Crobat', 32), ('Mamoswine', 33)])
    c.ball(8, 28, 'WATER_STONE', 'FLAG_ITEM_FROSTBITE_CAVERN_WATER_STONE'); c.ball(40, 35, 'ICE_HEAL', HF + 'ONE_ISLAND_TREASURE_BEACH_PEARL_2', 'ItemIceHealB1');
    c.secret(16, 28, 'NUGGET', 'TWO_ISLAND_CAPE_BRINK_RARE_CANDY');
    c.plug(40, 31); c.gate('rock', 40, 31)
    c.note(16, 10, 'Board', 'Cells to wake: 40. Awake: 31./Shiny so far: 31.|Below it: “Colors still wrong.”', (17, 10))
    c.note(33, 10, 'Terminal', 'SHIPPING LIST: 12 crates, DUNE/SCAR. 9 crates, MAGMAW.|Note: MAGMAW wants them alive.', (34, 10))
    gems(c, (4, 11), (12, 11), (37, 25), (44, 13), (38, 13), (22, 25), (29, 33), (5, 32), (43, 34))
    c.heap(20); c.top([0x2cf], 60); c.speckle([[[0x2d5, 0x2d6], [0x2dd, 0x2de]]] + PEB, 16)
    return c


def frostbite_b2(th):
    P = 'FrostbiteCavern_B2F'; Q = 'FrostbiteCavern_EventScript_'
    c = Floor(th, 44, 42, seed=5, ring=True).start(P, 'MAP_FROSTBITE_CAVERN_B2F', MUSIC, 'MAPSEC_ROCK_TUNNEL', after='FrostbiteCavern_B1F')
    c.known = old('FrostbiteCavern')
    c.blob(35, 32, 5, 4.5); c.tunnel([(33, 33), (25, 31)], 4); c.blob(20, 28, 13, 6.5)
    c.rect(9, 8, 33, 21, 2, 'f'); c.rect(12, 8, 30, 18, 2, 'm')
    c.blob(20, 28.5, 9.5, 4.8, None, 'i'); c.blob(8, 29, 2.4, 2, None, 'h'); c.blob(35, 32, 2.6, 1.8, None, 'h'); c.blob(28, 26, 2.6, 1.2, None, 'h')
    c.blob(9.5, 34, 4, 2.6); c.tunnel([(9, 31), (9, 34)], 3)
    c.extra[3:6, 8:35] = -1
    c.ladder_up(36, 30, 'MAP_FROSTBITE_CAVERN_B1F', 1, wall=False)
    c.ladder_up(10, 11, 'MAP_FROSTBITE_CAVERN', 2, wall=False)
    c.stairs(20, 22, 21)
    wall(c, 9, 33, 7, {15: 'wallB', 16: 'wallC', 27: 'wallC', 28: 'wallB', 25: 'wallA'})
    c.put(19, 6, 'reactor'); c.put(15, 8, 'engine'); c.put(17, 8, 'engine', cells=[(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]); c.put(24, 8, 'engine'); c.put(26, 8, 'server'); c.put(29, 9, 'desk')
    row = ['tank', 'tankG', 'tank', 'tank0', 'tankG', 'tank', 'tank0']
    for x in list(range(9, 20)) + list(range(23, 34)): c.put(x, 14, row[(x - 9 if x < 20 else x - 22) % 7])
    for x in (20, 22): c.put(x, 14, 'server', cells=[(0, 0), (0, 1)] if x == 20 else [(0, 0), (0, 1)])
    for x in range(12, 31, 2): c.put(x, 18, 'stripe', False, cells=None if x < 30 else [(0, 0)])
    c.person('OBJ_EVENT_GFX_HELIX_LOCUS', 21, 15, 'Locus', flag='FLAG_HIDE_FROSTBITE_LOCUS'); c.objects[-1]['script'] = Q + 'Locus'
    c.fighter(GRUNTM, 24, 23, 'Grunt3', None, 4, L, script=Q + 'Grunt3')
    c.ball(16, 28, 'DAWN_STONE', HF + 'MT_EMBER_EXTERIOR_ULTRA_BALL')
    c.ball(31, 10, 'RARE_CANDY', HF + 'FIVE_ISLAND_RESORT_GORGEOUS_NEST_BALL'); c.ball(8, 35, 'MAX_ETHER', HF + 'FIVE_ISLAND_RESORT_GORGEOUS_STARDUST')
    c.secret(32, 12, 'BIG_NUGGET', 'FIVE_ISLAND_RESORT_GORGEOUS_STAR_PIECE');
    c.note(29, 10, 'Diary', 'LOCUS: The sleeper under the ice/did not wake for us.|It only opened one eye and/looked straight at the sky.', (30, 10))
    c.note(20, 11, 'Freezer', 'A giant freezer. Hundreds of/tiny tubes shine behind the glass.', (21, 11))
    c.put(33, 27, 'ybox') if 0 else None
    gems(c, (10, 19), (32, 19), (12, 24), (30, 29), (16, 33), (6, 28), (38, 34), (31, 34), (11, 36))
    c.heap(20); c.ice_puzzle((16, 28), 14, 3, (8, 23, 33, 34)); c.top([0x2cf], 60); c.speckle([[[0x2d5, 0x2d6], [0x2dd, 0x2de]]] + PEB, 16)
    return c


def snowmelt(th):
    P = 'SnowmeltGrotto'
    add_flag('FLAG_ITEM_SNOWMELT_GROTTO_LEFTOVERS', 'FLAG_UNUSED_0x4DB')
    c = Floor(th, 44, 40, seed=23, ring=True).start(P, 'MAP_SNOWMELT_GROTTO', 'MUS_RG_MT_MOON', 'MAPSEC_ROUTE_5', after='FrostbiteCavern')
    c.blob(21, 32, 7, 4); c.tunnel([(20, 31), (19, 25)], 4)
    c.blob(21, 17, 11, 9, seed=2); c.rect(17, 5, 26, 12)                         # the pool hall
    c.tunnel([(12, 20), (7, 22)], 3); c.blob(7, 24, 4.6, 4.4)                      # the hermit's nook
    c.blob(35, 20, 6, 6.5, 2, rough=.08); c.tunnel([(24, 28), (29, 29)], 4); c.rect(28, 27, 38, 30); c.rect(32, 18, 38, 26, 2)   # ledge garden
    c.blob(36, 8, 5, 3.4, 2); c.tunnel([(36, 16), (36, 9)], 3, 2)                 # treasure room, up behind the garden
    c.blob(8, 9, 5, 3.6); c.tunnel([(9, 11), (13, 16)], 3)                        # crystal nook
    c.rect(18, 5, 25, 8, 1, 'w'); c.blob(21, 13.5, 8, 5.5, None, 'w'); c.rect(20, 13, 23, 15, None, 'f')
    for b in ((14, 23, 3, 2), (28, 21, 2.4, 2.6), (22, 34, 3, 1.4), (6, 25, 2.6, 2), (30, 13, 1.6, 2.4)): c.blob(*b, None, 'd')
    for b in ((35, 21, 3, 2.4), (18, 30, 2, 1.8), (8, 9, 2.6, 1.6), (36, 8, 2.6, 1.6), (33, 30, 2.4, 1.2)): c.blob(*b, None, 'h')
    c.exit(21, 35, 'MAP_FROSTBITE_ROUTE', 1)
    c.fall(20, 23, 0, 4); c.stairs(34, 35, 27)
    c.put(5, 22, 'glow', False); c.put(6, 23, 'fire'); c.put(4, 21, 'ybox'); c.put(9, 22, 'bin') if 0 else None
    c.person('OBJ_EVENT_GFX_OLD_MAN_2', 6, 22, 'Hermit')
    c.person('OBJ_EVENT_GFX_LITTLE_GIRL_FRLG', 27, 23, 'Pia', 'Grandpa says each crystal is a/drop of LUGIA\'s first song.|I counted ninety. Then I lost/count and started over.', 'MOVEMENT_TYPE_LOOK_AROUND')
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_F', 20, 27, 'Alexa', 'COOLTRAINER_ALEXA', 4, D, 'Not many people find the way/behind the ice fall. Impress me!', 'You climbed well. You battle/even better.',
              'The old man over there has lived/in this grotto for forty winters.|His fire is the warmest place/on all of FRISKHOLD.', [('Glaceon', 30), ('Mamoswine', 30), ('Weavile', 31)])
    c.plug(36, 13); c.gate('rock', 36, 13)
    c.ball(37, 8, 'LEFTOVERS', 'FLAG_ITEM_SNOWMELT_GROTTO_LEFTOVERS')
    c.ball(22, 14, 'MYSTIC_WATER', HF + 'FOUR_ISLAND_PEARL')
    c.plug(10, 13, False) if 0 else None
    c.secret(6, 9, 'BIG_PEARL', 'SEAFOAM_ISLANDS_B3F_NUGGET'); c.secret(38, 23, 'MAX_ETHER', 'ROUTE10_MAX_ETHER'); c.secret(26, 32, 'PEARL_STRING', 'FOUR_ISLAND_ULTRA_BALL')
    c.note(9, 26, 'Carving', 'Tiny letters are carved here:|“When the sea rose, it sang./When it sang, the sea lay down.”') if 0 else None
    gems(c, (5, 7), (7, 7), (10, 7), (11, 9), (5, 11), (9, 11), (33, 7), (39, 7), (39, 9), (34, 10), (31, 16), (38, 18), (28, 25), (25, 30), (9, 26), (15, 26))
    c.text.append("""%(p)s_EventScript_Hermit::
	lock
	faceplayer
	msgbox %(p)s_Text_Hermit
	closemessage
	fadescreen FADE_TO_BLACK
	playfanfare MUS_RG_HEAL
	waitfanfare
	special HealPlayerParty
	fadescreen FADE_FROM_BLACK
	msgbox %(p)s_Text_HermitAfter
	release
	end

%(p)s_Text_Hermit:
%(a)s

%(p)s_Text_HermitAfter:
%(b)s

""" % dict(p=P, a=s_('Oh! A visitor. Sit by my fire./You and your POKéMON look frozen.'),
           b=s_('There. Warm to the bones.|When the ice fall roars at night,/it sounds just like singing.|Folks say it is LUGIA. I say it/is LUGIA, too.')))
    c.heap(20, keep=[(6, 24), (7, 23), (7, 24), (5, 22), (7, 22), (6, 21)]); c.top([0x2cf], 50); c.speckle([[[0x2d5, 0x2d6], [0x2dd, 0x2de]]] + PEB, 18)
    return c


# =============================================================================================== Drake's Pass
def drake_theme():
    warm = lambda c: (c[0] * 1.02, c[1] * .93, c[2] * .76)
    th = Theme('CaveBDrake', 'NavelRock_Frlg', [2, 3, 5], sec7=True, pals={1: lambda c: (c[0] * .9 + 20, c[1] * .95 + 14, c[2] * .8)}, pals2={8: warm, 11: lambda c: (c[0], c[1] * .95, c[2] * .82), 9: warm, 10: warm})
    th.bank = ((96, 88, 64), (152, 144, 104), (248, 224, 176), None, None); th.step = ((248, 232, 192), (224, 200, 160), (152, 144, 104)); th.shade = (128, 136, 104); th.base_shade = (176, 176, 136)
    stone = lambda c: tuple(int(v * k) for v, k in zip((sum(c) / 3,) * 3, (1.12, 1.0, .84))) if not (c[0] > 150 and c[1] < 90) else c
    red = lambda im: im
    m = grab('b:PokemonMansion', [[0x34d], [0x31c]], (0x294, 0x295), tint=lambda c: c if c[0] > c[1] + 60 else stone(c)); th.prop('dragon', m, None)
    th.prop('beast', grab('b:VermilionGym', [[0x2b9], [0x2ba]], (0x281, 0x282, 0x283, 0x284), tint=stone), None)
    t = lambda *r: grab('g:TanobyRuins', [list(x) for x in r], (), tint=stone)
    th.prop('tablet', t((0x2a0, 0x2a1, 0x2a2), (0x2b0, 0x2b1, 0x2b2)), None)
    crystals(th, 'gem', (0x31e, 0x31f), lambda r, g, b: b > r + 24 or b > 200 and g > 150)
    crystals(th, 'ruby', (0x326, 0x327), lambda r, g, b: r > g + 60 or r > 220 and g > 130 and r > g + 20)
    # sunlight falling through the roof: a soft bright spot on the floor
    W, Hh = 7, 5; f = th.picture(0x281); im = Image.new('RGBA', (W * 16, Hh * 16)); px = im.load(); fp = f.load()
    for y in range(Hh * 16):
        for x in range(W * 16):
            d = ((x - W * 8 + .5) / (W * 8)) ** 2 + ((y - Hh * 8 + .5) / (Hh * 8)) ** 2
            if d < .72 or d < 1 and (x + y) % 2 == 0:
                r, g, b, _ = fp[x % 16, y % 16]; px[x, y] = (min(255, int(r * .55 + 124)), min(255, int(g * .55 + 118)), min(255, int(b * .5 + 78)), 255)
    th.prop('sun', im, None)
    th.th = None
    return th


def drake(th):
    P = 'DrakesPass'
    c = Floor(th, 58, 42, seed=14).start(P, 'MAP_DRAKES_PASS', 'MUS_RG_MT_MOON', 'MAPSEC_ROUTE_8', group='gMapGroup_TownsAndRoutes_Frlg', after='LumaraEastRoad')
    c.blob(9, 33, 6, 4.4); c.tunnel([(8, 31), (7, 22)], 4); c.blob(9, 19, 6, 4.6); c.tunnel([(12, 20), (18, 23)], 4)
    c.blob(28, 18, 15, 9.5, seed=3); c.rect(23, 5, 33, 12); c.rect(14, 22, 42, 27)
    c.tunnel([(40, 25), (49, 27)], 4); c.tunnel([(49, 27), (49, 33)], 4); c.blob(49, 33.5, 5.5, 4.2)
    c.blob(47, 14, 7.5, 6.5, 2, rough=.07); c.rect(43, 12, 51, 21, 2)
    c.tunnel([(46, 11), (47, 5)], 3, 2); c.blob(48, 5, 5, 2.6, 2)
    c.tunnel([(28, 27), (28, 33)], 3); c.blob(29, 35, 8.5, 3.6); c.blob(9, 8, 6, 3.6); c.tunnel([(9, 9), (9, 17)], 3)
    c.rect(24, 5, 32, 9, 1, 'w'); c.blob(28, 14, 11, 6, None, 'w'); c.rect(21, 16, 34, 20, None, 'w'); c.rect(25, 13, 31, 17, None, 'f')
    c.tunnel([(8, 37), (8, 20), (15, 19), (18, 24), (42, 24), (49, 28), (49, 36)], 3, None, 'd', only='f')
    c.rect(43, 14, 51, 16, None, 'd'); c.rect(46, 17, 48, 20, None, 'd')
    c.exit(8, 37, 'MAP_LUMARA_EAST_ROAD', 0); c.exit(49, 37, 'MAP_DRAKESHIRE', 4)
    c.tunnel([(8, 33), (8, 40)], 3, None, 'd', only='f'); c.tunnel([(49, 32), (49, 40)], 3, None, 'd', only='f')
    c.fall(27, 29, 0, 4); c.stairs(46, 48, 21)
    c.put(25, 13, 'sun', False)
    for x in (18, 23, 33, 38): c.put(x, 21, 'dragon' if x in (23, 33) else 'beast')
    for x in (18, 23, 33, 38): c.put(x, 26, 'beast' if x in (23, 33) else 'dragon')
    for x in (44, 50): c.put(x, 18, 'dragon'); c.put(x, 10, 'beast')
    c.put(46, 11, 'tablet'); c.put(5, 5, 'dragon'); c.put(12, 5, 'dragon')
    c.person('OBJ_EVENT_GFX_COOLTRAINER_M', 21, 23, 'Scout', "I watch this pass for the clan.|HELIX trucks can't fit through/here. That's why we like it.|The gold leaves start right at/the east exit.", 'MOVEMENT_TYPE_LOOK_AROUND')
    c.ball(30, 37, 'DRAGON_SCALE', 'FLAG_HIDDEN_ITEM_ROUTE25_ELIXIR')
    c.secret(8, 6, 'HARD_STONE', 'FLAG_HIDDEN_ITEM_ROUTE25_ETHER')
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_F', 45, 17, 'Naomi', 'COOLTRAINER_NAOMI', 4, R, 'Hush. You stand before the old/ones. Show respect, in battle!', 'The old ones approve of you.',
              "VENESSA's family carved every/statue in this pass by hand.|It took them a hundred years.", [('Dragonair', 50), ('Altaria', 51), ('Haxorus', 52)])
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_M', 27, 34, 'George', 'COOLTRAINER_GEORGE', 4, U, 'Echo… echo… echo!/Oh! A real person!', 'Lost… lost… lost…', 'Shout near the water and the/whole pass shouts back.', [('Noivern', 51), ('Drampa', 51)])
    c.ball(28, 15, 'DRAGON_FANG', HF + 'FIVE_ISLAND_MEMORIAL_PILLAR_BIG_PEARL'); c.ball(49, 5, 'DRACO_PLATE', HF + 'FIVE_ISLAND_MEMORIAL_PILLAR_RAZZ_BERRY'); c.ball(10, 7, 'MAX_REVIVE', HF + 'FIVE_ISLAND_MEMORIAL_PILLAR_SITRUS_BERRY')
    c.secret(35, 36, 'BIG_PEARL', 'FIVE_ISLAND_MEMORIAL_PILLAR_BLUK_BERRY'); c.secret(52, 13, 'PP_MAX', 'TWO_ISLAND_CAPE_BRINK_PP_MAX')
    c.note(46, 12, 'Tablet', '“The sea rose against MAREA.|The silver wings came down, and/the dragons knelt beside them.|So we keep the pass. So we keep/the promise.”', (47, 12), (48, 12))
    c.plug(47, 8); c.gate('boulder', 47, 8); c.plug(9, 13); c.gate('rock', 9, 13)
    gems(c, (25, 13), (31, 17), (45, 5), (52, 5), (22, 34), (35, 33)); gems(c, (6, 9), (12, 9), (43, 12), (51, 17), (5, 33), (53, 32), (24, 37), (13, 31), k='ruby')
    c.seep(26, 32) if 0 else None
    c.heap(26, keep=[(x, y) for x in range(14, 44) for y in range(23, 26)]); c.top([0x2cf], 50); c.speckle([[[0x2d5, 0x2d6], [0x2dd, 0x2de]]], 14)
    return c


# =============================================================================================== Pyro Cave
LAVA = [(88, 16, 16), (168, 32, 16), (208, 56, 16), (232, 88, 16), (248, 136, 32), (248, 192, 72), (248, 232, 152)]
def to_lava(c):
    """water blues -> glowing lava, by brightness"""
    v = (c[0] * .3 + c[1] * .5 + c[2] * .2) / 255
    t = min(5.99, max(0, (v - .18) * 8.4)); i = int(t); f = t - i
    return tuple(a + (b - a) * f for a, b in zip(LAVA[i], LAVA[i + 1]))
def basalt(c): v = sum(c) / 3; return (v * .62 + 16, v * .42 + 6, v * .44 + 10)


def ember_theme(name, free, rock, floor=None, **kw):
    pal8 = lambda c: rock(c); dark = lambda c: rock((c[0] * .86, min(c[1], c[0] * .5), min(c[2], c[0] * .5)))
    hole = lambda c: rock(c) if c[2] > c[0] * .62 and sum(c) > 200 and abs(c[0] - c[1]) < 30 else c      # ladders stay bright, the floor round them does not
    door = lambda c: c if c[1] > c[2] + 50 else rock((c[0], c[1] * .8, c[2] * .8))
    lit = {5: (168, 80, 40), 6: (248, 176, 64), 7: (184, 160, 152), 8: (144, 120, 120)}                      # free colours of the rock palette: glow beside the lava, stone steps
    th = Theme(name, 'MtEmber', free, pals={1: basalt, 4: to_lava, 6: to_lava}, pals2={8: pal8, 9: hole, 10: door, 11: lambda c: tuple(sum(c) / 3 * k for k in (.74, .68, .66)), **{k: dark for k in (7, 12) if k not in free}}, **kw)
    p = th.pals[8]
    for i, c in lit.items(): p[i] = cave4_b.snap(c)
    th.bank = (p[13], p[12], p[11], p[5], p[6]); th.step = (p[7], p[8], p[15]); th.shade = th.base_shade = p[15]; th.foam = ((248, 232, 152), (248, 184, 80))
    return th


def no_red(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if r > g + 40 and r > b + 40: px[x, y] = (0, 0, 0, 0)
    return im


def pyro_theme():
    def rock(c):
        r, g, b = c
        if abs(r - g) < 40 and g >= b - 8: return (r * .62 + 6, g * .55, b * .58 + 4)       # floor: charcoal
        return (r * .82, g * .56, b * .48)                                             # rock: burnt red
    th = ember_theme('CaveBPyro', [2, 3, 5], rock)
    crystals(th, 'ruby', (0x326, 0x327), lambda r, g, b: r > g + 60 or r > 220 and g > 130 and r > g + 20)
    crystals(th, 'rubx', (0x348, 0x349), lambda r, g, b: r > g + 60 or r > 220 and g > 130 and r > g + 20)
    stone = lambda c: tuple(int(sum(c) / 3 * k) for k in (.86, .74, .74)) if not (c[0] > 150 and c[1] < 90) else c
    th.prop('dragon', grab('b:PokemonMansion', [[0x34d], [0x31c]], (0x294, 0x295), tint=stone), None)
    F = (0x271, 0x3a2, 0x313, 0x274)
    th.prop('drill', no_red(grab_map('MAGMA_HIDEOUT_4F', 12, 2, 13, 3, F)), None); th.prop('cab', no_red(grab_map('MAGMA_HIDEOUT_4F', 7, 2, 8, 4, F)), None)
    th.prop('ybox', grab_map('ROCKET_HIDEOUT_B1F', 7, 13, 7, 14, (0x281, 0x282, 0x283, 0x287, 0x285)), None); th.prop('fire', FIRE, None)
    return th


def pyro(th):
    P = 'PyroCave'; o = old(P)
    c = Floor(th, 56, 46, seed=31).start(P, 'MAP_PYRO_CAVE', None, None, keep=o); c.dry_water = True
    c.blob(10, 37, 7, 4.5); c.tunnel([(13, 35), (20, 31)], 4)
    c.blob(27, 23, 14, 10, seed=2); c.rect(22, 9, 33, 15)
    c.blob(9, 17, 6.5, 8, 2, rough=.08); c.rect(5, 16, 13, 25, 2); c.rect(4, 26, 14, 30); c.tunnel([(12, 28), (19, 28)], 4)
    c.tunnel([(37, 20), (45, 18)], 4); c.blob(46, 17, 8, 9, seed=4); c.tunnel([(38, 27), (44, 33)], 4); c.blob(43, 37, 9, 4.5)
    c.tunnel([(23, 32), (25, 40)], 3); c.blob(25, 40, 4.5, 2.6)
    c.rect(22, 9, 32, 14, 1, 'w'); c.blob(27, 22, 10.5, 7, None, 'w'); c.rect(25, 15, 28, 32, None, 'f'); c.rect(16, 21, 38, 23, None, 'f'); c.blob(27, 22, 3.6, 2.6, None, 'f', rough=.05)
    c.rect(24, 13, 30, 15, None, 'w')
    c.chasm(46, 18, 5.4, 6)
    c.blob(9, 28, 3, 1.4, None, 'd'); c.blob(44, 38, 4, 1.8, None, 'd'); c.blob(9, 37, 3, 1.8, None, 'd'); c.blob(9, 17, 3, 2.6, None, 'd')
    c.exit(9, 41, 'MAP_MAGMAW', 0); c.fall(25, 28, 0, 8); c.stairs(8, 9, 25)
    c.ladder_down(46, 10, 'MAP_PYRO_CAVE_B1F', 0)
    c.fighter('OBJ_EVENT_GFX_HIKER', 34, 22, 'Trent', None, 4, L)
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_M', 11, 20, 'Leroy', 'COOLTRAINER_LEROY', 4, D, 'I come here to sweat. My team/comes here to win!', 'We ran out of steam.', 'Lava only looks slow.|The mountain has been growling/louder since HELIX moved in.', [('Magmortar', 57), ('Emboar', 57), ('Torkoal', 56)])
    c.person('OBJ_EVENT_GFX_WORKER_M', 43, 36, 'Digger', 'HELIX paid us to dig straight/down. Then we heard a voice in/the rock, and we quit.|It said just one word: “More.”', L)
    c.ball(8, 14, 'CHARCOAL', 'FLAG_ITEM_PYRO_CAVE_CHARCOAL'); c.ball(25, 41, 'MAGMARIZER', 'FLAG_ITEM_PYRO_CAVE_MAGMARIZER'); c.ball(27, 22, 'FIRE_STONE', HF + 'MT_EMBER_EXTERIOR_FIRE_STONE'); c.ball(49, 38, 'MAX_POTION', HF + 'THREE_ISLAND_PP_UP')
    c.plug(24, 36); c.gate('boulder', 24, 36)
    c.secret(5, 28, 'HEAT_ROCK', 'THREE_ISLAND_DUNSPARCE_TUNNEL_NUGGET'); c.secret(52, 14, 'NUGGET', 'THREE_ISLAND_BOND_BRIDGE_PEARL'); c.secret(39, 39, 'MAX_REPEL', 'THREE_ISLAND_BOND_BRIDGE_MAX_REPEL')
    c.put(39, 34, 'drill'); c.put(46, 34, 'cab'); c.put(48, 35, 'ybox'); c.put(41, 35, 'ybox')
    c.note(46, 36, 'Rig', 'A HELIX drilling rig. The meter/is stuck on 1200 metres.', (47, 36))
    gems(c, (6, 13), (12, 13), (12, 23), (18, 17), (36, 17), (52, 20), (22, 40), (28, 40), (41, 24), (15, 38), (19, 29), (36, 38), k='ruby')
    c.heap(30); c.top([0x2cf, 0x2cf, 0x328, [[0x2e8, 0x2e9], [0x2f0, 0x2f1]]], 70); c.speckle([0x321, 0x323, 0x321, [[0x2d5, 0x2d6], [0x2dd, 0x2de]]], 30)
    return c


def pyro_b1(th):
    P = 'PyroCave_B1F'
    c = Floor(th, 54, 44, seed=37).start(P, 'MAP_PYRO_CAVE_B1F', 'MUS_RG_MT_MOON', 'MAPSEC_SEAFOAM_ISLANDS', after='PyroCave'); c.dry_water = True
    c.blob(9, 11, 6, 4.5); c.blob(27, 22, 20, 13, seed=6)
    c.blob(27, 22, 18, 11, None, 'w'); c.rect(20, 6, 34, 14, 1, 'w')
    c.blob(9, 11, 6, 4.5, None, 'f')
    c.tunnel([(9, 14), (9, 24), (17, 24), (17, 31), (27, 31), (27, 24)], 3)
    c.rect(22, 17, 32, 25, None, 'f'); c.rect(21, 19, 33, 23, None, 'f'); c.tunnel([(32, 21), (41, 21), (41, 26)], 3); c.rect(40, 20, 46, 26)
    c.tunnel([(18, 30), (13, 34), (12, 37)], 3); c.blob(12, 38, 6, 2.8); c.tunnel([(42, 25), (43, 34)], 3); c.blob(43, 36, 6.5, 4)
    c.blob(44, 11, 7, 6, 2, rough=.07); c.rect(40, 9, 47, 18, 2)
    c.tunnel([(27, 31), (27, 36)], 3); c.blob(28, 38, 5, 2.6)
    c.blob(27, 21, 3.4, 2, None, 'd'); c.blob(44, 11, 3, 2, None, 'd'); c.blob(43, 36, 3, 1.8, None, 'd'); c.blob(9, 11, 3, 1.4, None, 'd')
    c.ladder_up(9, 9, 'MAP_PYRO_CAVE', 1, wall=False); c.fall(24, 25, 0, 5); c.fall(29, 31, 0, 5); c.stairs(42, 43, 18)
    for x in (23, 31): c.put(x, 18, 'dragon'); c.put(x, 22, 'dragon')
    c.put(27, 18, 'dragon')
    c.note(27, 19, 'Heart', '“Here beats the heart of MAGMAW.|Do not feed it. Do not wake it.|It is not alone down here.”')
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_F', 24, 31, 'Austina', 'COOLTRAINER_AUSTINA', 4, L, 'One slip here and you are toast!/Shall we?', 'I slipped up!', 'The statues were here long/before HELIX. Before anybody.', [('Chandelure', 57), ('Salazzle', 57), ('Volcarona', 58)])
    c.fighter('OBJ_EVENT_GFX_COOLTRAINER_M', 44, 14, 'Colby', 'COOLTRAINER_COLBY', 4, D, 'You crossed the lava sea?/Then you are worth my time!', 'Worth every second.', 'I found red stones up here that/feel warm, like a hand.', [('Coalossal', 58), ('Ceruledge', 58)])
    c.ball(27, 22, 'LIFE_ORB', HF + 'ONE_ISLAND_TREASURE_BEACH_ULTRA_BALL'); c.ball(46, 9, 'FLAME_PLATE', HF + 'ONE_ISLAND_TREASURE_BEACH_ULTRA_BALL_2'); c.ball(45, 37, 'MAX_ELIXIR', HF + 'ONE_ISLAND_TREASURE_BEACH_STAR_PIECE'); c.ball(9, 38, 'RARE_CANDY', HF + 'ONE_ISLAND_TREASURE_BEACH_BIG_PEARL')
    c.secret(30, 39, 'BIG_NUGGET', 'ONE_ISLAND_TREASURE_BEACH_STARDUST'); c.secret(6, 12, 'BURN_HEAL', 'ONE_ISLAND_TREASURE_BEACH_STARDUST_2'); c.secret(41, 11, 'STAR_PIECE', 'ONE_ISLAND_TREASURE_BEACH_PEARL')
    c.rock(16, 32, 23, 36); c.rock(34, 34, 36, 42); c.plug(43, 31); c.gate('rock', 43, 31); c.plug(14, 34); c.gate('boulder', 14, 34)
    gems(c, (22, 21), (32, 20), (25, 23), (40, 8), (47, 12), (39, 36), (47, 35), (14, 38), (25, 39), (5, 10), (13, 10), (45, 21), (45, 25), (11, 18), (16, 26), k='ruby')
    c.heap(24); c.top([0x2cf, 0x2cf, 0x328, [[0x2e8, 0x2e9], [0x2f0, 0x2f1]]], 60); c.speckle([0x321, 0x323, 0x321, [[0x2d5, 0x2d6], [0x2dd, 0x2de]]], 24)
    return c


# =============================================================================================== Magmaw Hideout
def magmaw_theme():
    def rock(c):
        r, g, b = c
        if abs(r - g) < 40 and g >= b - 8: return (r * .52 + 8, g * .5 + 4, b * .62 + 12)       # floor: slate
        return (r * .56 + 6, g * .5 + 4, b * .62 + 12)                                  # rock: black-violet basalt
    th = ember_theme('CaveBMagmaw', [0, 2, 3, 5, 12], rock, sec7=True)
    base_props(th)
    q = [th.pals[8][i] for i in (15, 4, 3, 2, 1)]; lum = [sum(c) for _, c in sorted(((sum(c), c[:3]) for _, c in th.props['plate'].getcolors(256)))]
    steel = lambda c: c if c[0] > c[2] + 50 else q[min(4, sum(sum(c) > t for t in np.linspace(lum[0], lum[-1], 5)[:-1] + 1))]      # the floor plates use the greys of the rock
    for n in ('plate', 'stripe'): th.prop(n, recolour(th.props[n], steel), None)
    th.shade_m = th.pals[8][15]
    for i in range(9): th.prop('pw%d' % i, grab_map('POWER_PLANT', 1 + i, 1, 1 + i, 2), None)
    th.prop('gen', 'b:PowerPlant', [[0x2f0, 0x2f1, 0x2f2], [0x2f8, 0x2f9, 0x2fa], [0x300, 0x301, 0x302]], (0x2c4, 0x2bb))
    im = th.props['gen']                                      # its body has the colour of the old floor: fill it in again
    for y in range(im.height):
        xs = [x for x in range(im.width) if im.getpixel((x, y))[3]]
        for x in range(min(xs, default=0), max(xs, default=-1) + 1):
            if not im.getpixel((x, y))[3]: im.putpixel((x, y), (104, 96, 112, 255))
    th.prop('drum', grab_map('POWER_PLANT', 34, 36, 34, 37, (0x29b, 0x29f, 0x29d)), None)
    th.prop('scrap', 'b:PowerPlant', [[0x2b6]], (0x29f, 0x29b, 0x29d))
    F = (0x271, 0x3a2, 0x313, 0x274)
    for n, a in (('drill', (12, 2, 13, 3)), ('cab', (7, 2, 8, 4)), ('dozer', (5, 7, 6, 8)), ('mach', (3, 4, 4, 6))): th.prop(n, no_red(grab_map('MAGMA_HIDEOUT_4F', *a, F)), None)
    th.prop('beam', 'b:VermilionGym', [[0x2c3, 0x2c4, 0x2c5, 0x2c6, 0x2c7]], (0x281, 0x282, 0x283, 0x284))
    th.prop('door', 'b:SilphCo', [[0x2a2, 0x2a3, 0x2a4], [0x2aa, 0x2ab, 0x2ac]])
    th.prop('bed', grab('b:SilphCo', [[0x39b, 0x39c], [0x3a3, 0x3a4]], (0x334, 0x335, 0x336, 0x33b)).crop((8, 0, 32, 32)).crop((0, 0, 32, 32)), None)
    white = lambda c: min(c) > 190
    th.prop('bedB', recolour(th.props['bed'], lambda c: (112, 128, 168) if min(c) > 240 else c), None); th.prop('bedR', recolour(th.props['bed'], lambda c: (160, 104, 104) if min(c) > 240 else c), None)
    th.prop('table', grab_map('ROCKET_HIDEOUT_B1F', 20, 14, 22, 17, (0x281, 0x282, 0x283)), None)
    f = 'e:Facility'
    th.prop('up', f, [[0x2b3, 0x2b4, 0x2b5], [0x2bb, 0x2bc, 0x2bd]]); th.prop('down', f, [[0x2c3, 0x2c4, 0x2c5], [0x2cb, 0x2cc, 0x2cd]])
    G = (0x228, 0x229, 0x22a, 0x202, 0x203)
    for i in range(3): th.prop('rail%d' % i, grab(f, [[0x268 + i]], G, tint=grey), None)
    crystals(th, 'ruby', (0x326, 0x327), lambda r, g, b: r > g + 60 or r > 220 and g > 130 and r > g + 20)
    return th


def dim(im, k):
    return Image.merge('RGBA', [b.point(lambda v: int(v * k)) for b in im.split()[:3]] + [im.split()[3]])


def mwall(c, x0, x1, y):
    """machine-hall wall with pillars and struts, two rows, y = the lower one"""
    n = x1 - x0 + 1; k = max(1, round((n - 1) / 9)); cut = [round(i * (n - 1) / k) for i in range(k + 1)]
    for i in range(n):
        a = max(p for p in cut if p <= i); b = min(p for p in cut if p >= i)
        t = 0 if i == 0 else 8 if a == b else 1 if i == a + 1 else 2 if i == a + 2 else 7 if i == b - 1 else 6 if i == b - 2 else 3 + i % 3
        c.put(x0 + i, y - 1, 'pw%d' % t)


def doorway(c, x, y, kind, dest, wid):
    """stairwell in a steel wall: x = the middle, y = the lower wall row"""
    c.warp(x, y, dest, wid)
    c.put(x - 1, y - 1, kind, solid=lambda i, j: not (i == 1 and j == 1), attr=0x60)


def rails(c, x0, x1, y):
    for x in range(x0, x1 + 1): c.put(x, y, 'rail%d' % (0 if x == x0 else 2 if x == x1 else 1))


def fill(c, *spots):
    for n, x, y in spots: c.put(x, y, n)


EMB = dict(tiles=[0x321, 0x323, 0x321, [[0x2d5, 0x2d6], [0x2dd, 0x2de]]])
TOPS_E = [0x2cf, 0x2cf, 0x328, [[0x2e8, 0x2e9], [0x2f0, 0x2f1]]]


def magmaw(th):
    P = 'Magmaw_Hideout'; o = old(P)
    c = Floor(th, 60, 46, seed=41).start(P, 'MAP_MAGMAW_HIDEOUT', None, None, keep=o); c.dry_water = True
    c.blob(32, 38, 9, 4); c.rect(10, 11, 50, 31); c.blob(30, 27, 25, 7, seed=3)
    c.blob(30, 27, 22, 5.6, None, 'w', rough=.06); c.rect(11, 11, 18, 27, None, 'w'); c.rect(42, 11, 49, 27, None, 'w'); c.rect(14, 18, 46, 26, None, 'w')
    c.tunnel([(30, 36), (30, 17)], 5, None, 'f'); c.rect(20, 11, 40, 17, 1, 'm'); c.tunnel([(30, 25), (8, 25)], 3, None, 'f'); c.tunnel([(30, 25), (54, 25)], 3, None, 'f')
    c.rect(26, 23, 34, 27, None, 'f'); c.blob(7, 26, 3.6, 4); c.blob(53, 26, 3.6, 4)
    c.rock(10, 32, 22, 45); c.rect(13, 35, 17, 39); c.rect(13, 40, 25, 41)
    c.blob(52, 38, 5.6, 4); c.tunnel([(52, 28), (52, 36)], 3)
    c.extra[7:10, 19:42] = -1
    c.exit(32, 41, 'MAP_MAGMAW', 1); c.rock(24, 42, 28, 44)
    c.ledge(13, 17, 39); c.ladder_up(15, 36, 'MAP_MAGMAW_HIDEOUT_B2F', 1, wall=False)
    c.fall(13, 15, 0, 10); c.fall(45, 47, 0, 10)
    mwall(c, 20, 40, 10); doorway(c, 30, 10, 'down', 'MAP_MAGMAW_HIDEOUT_B1F', 0)
    for x0, x1 in ((20, 27), (33, 40)): rails(c, x0, x1, 17)
    fill(c, ('cab', 21, 10), ('mach', 24, 10), ('mach', 35, 10), ('cab', 38, 10), ('drum', 23, 11), ('drum', 23, 13), ('stack', 21, 14), ('dozer', 36, 14), ('ybox', 40, 13), ('ybox', 24, 14),
         ('drill', 50, 35), ('cont', 55, 36), ('ybox', 54, 36), ('wood', 48, 38), ('drum', 27, 36), ('drum', 28, 36), ('scrap', 39, 38), ('scrap', 40, 38), ('scrap', 40, 37), ('scrap', 26, 13), ('scrap', 34, 15))
    c.fighter(GRUNTM, 28, 21, 'Grunt1', None, 4, R); c.fighter(GRUNTF, 32, 24, 'Grunt2', None, 4, L)
    c.fighter(GRUNTM, 52, 31, 'Grunt4', 'TEAM_ROCKET_GRUNT_28', 4, D, 'Nothing back here but broken/drills. So go away!', 'Fine! Look all you want!', 'We dig, the drills melt, we dig/again. The BOSS wants to reach/the heart of the mountain.', [('Drapion', 57), ('Seviper', 57)])
    c.note(24, 11, 'Panel', 'GATE CONTROL: Lava level normal./Visitors today: 1.|That must be you.', (24, 12), (25, 12)) if 0 else c.note(24, 12, 'Panel', 'GATE CONTROL: Lava level normal./Visitors today: 1.|That must be you.', (25, 12))
    c.note(35, 12, 'Orders', 'ORDERS: All staff to the lower/floors. Leave the gate to the/night guards.|Signed, CODON.', (36, 12))
    c.ball(7, 27, 'FULL_RESTORE', HF + 'FIVE_ISLAND_RESORT_GORGEOUS_STARDUST_2'); c.ball(54, 40, 'PP_MAX', HF + 'ROCKET_HIDEOUT_B4F_NET_BALL');
    c.secret(54, 24, 'RED_SHARD' if 0 else 'STAR_PIECE', 'FIVE_ISLAND_ROCKET_WAREHOUSE_NEST_BALL'); c.secret(16, 41, 'MAX_REVIVE', 'FIVE_ISLAND_ROCKET_WAREHOUSE_NET_BALL')
    c.plug(52, 34); c.gate('rock', 52, 34)
    gems(c, (5, 24), (5, 28), (55, 23), (56, 28), (36, 40), (49, 41), (38, 35), (28, 39), (20, 40), k='ruby')
    c.heap(24, keep=[(x, y) for x in range(27, 35) for y in range(18, 41)]); c.top(TOPS_E, 60); c.speckle(EMB['tiles'], 18)
    return c


def magmaw_b1(th):
    P = 'Magmaw_Hideout_B1F'
    c = Floor(th, 62, 48, seed=43).start(P, 'MAP_MAGMAW_HIDEOUT_B1F', MUSIC, 'MAPSEC_CINNABAR_ISLAND', after='Magmaw_Hideout'); c.dry_water = True
    c.tunnel([(33, 28), (33, 34)], 4)
    c.rect(4, 10, 15, 17, 1, 'm'); c.rect(15, 12, 20, 14, 1, 'm'); c.rect(20, 10, 46, 27, 1, 'm'); c.rect(46, 13, 50, 15, 1, 'm'); c.rect(50, 10, 58, 20, 1, 'm')
    c.rect(21, 17, 46, 20, None, 'w'); c.rect(26, 17, 28, 20, None, 'm'); c.rect(38, 17, 40, 20, None, 'm')
    c.blob(31, 38, 13, 5.5); c.tunnel([(22, 38), (10, 37)], 4)
    c.rect(4, 23, 14, 34, 2); c.blob(9, 26, 5.5, 4, 2, rough=.06); c.rect(3, 35, 15, 38); c.rock(1, 39, 7, 41); c.rock(11, 39, 17, 41); c.rect(8, 39, 10, 41); c.blob(8, 43, 5.5, 2.4)
    c.rect(48, 26, 58, 33, 1, 'm'); c.rect(46, 25, 48, 27, 1, 'm')
    c.rect(47, 38, 58, 43, 1, 'm'); c.tunnel([(42, 40), (47, 41)], 3)
    c.blob(28, 39, 5, 2.4, None, 'w'); c.blob(9, 27, 3, 2, None, 'd'); c.blob(37, 38, 2.6, 1.6, None, 'd')
    for a in ((7, 10, 3, 60),): c.extra[a[0]:a[1], a[2]:a[3]] = -1
    c.extra[23:26, 48:60] = -1; c.extra[35:38, 46:60] = -1
    for x0, x1, y in ((4, 15, 9), (20, 46, 9), (50, 58, 9), (48, 58, 25), (47, 58, 37)): mwall(c, x0, x1, y)
    doorway(c, 8, 9, 'up', 'MAP_MAGMAW_HIDEOUT', 2); doorway(c, 53, 37, 'down', 'MAP_MAGMAW_HIDEOUT_B2F', 0)
    c.stairs(8, 10, 34)
    # the machine hall
    for x in (22, 40): c.put(x, 8, 'reactor')
    fill(c, ('cab', 31, 10), ('mach', 33, 10))
    fill(c, ('engine', 27, 10), ('engine', 29, 10), ('engine', 36, 10), ('engine', 38, 10), ('server', 44, 10))
    for x in (21, 24, 30, 34, 41, 44): c.put(x, 22, 'gen')
    for x in (27, 28, 37, 38): c.put(x, 26, 'drum')
    fill(c, ('drum', 20, 25), ('drum', 21, 25), ('scrap', 46, 23), ('scrap', 20, 15), ('cab', 14, 15), ('stack', 4, 15), ('wood', 12, 10), ('ybox', 14, 10), ('desk', 5, 11), ('stool', 5, 13))
    # the lab
    for x, a, b in ((51, 'tank', 'tankG'), (53, 'tankG', 'tank'), (55, 'tank0', 'tank0'), (57, 'tankG', 'tank')): c.put(x, 17, a); c.put(x, 10, b)
    fill(c, ('desk', 56, 13), ('stool', 56, 15), ('board', 51, 13), ('bin', 58, 16))
    # bunks
    for x, n in ((49, 'bed'), (51, 'bedB'), (53, 'bedR'), (55, 'bed')): c.put(x, 26, n)
    fill(c, ('table', 52, 29), ('cab', 57, 29), ('stool', 51, 31), ('stool', 55, 31))
    fill(c, ('stack', 47, 41), ('cont', 57, 39), ('drum', 56, 40), ('drum', 48, 38), ('drum', 49, 38), ('drill', 22, 34), ('dozer', 13, 36), ('wood', 38, 40))
    c.fighter(SCI, 54, 14, 'Grunt3', None, 4, D, script='Magmaw_Hideout_EventScript_Grunt3')
    c.fighter(GRUNTF, 27, 15, 'Grunt5', 'TEAM_ROCKET_GRUNT_29', 3, D, 'The machines are so loud that/nobody will hear you scream!', 'WHAT? I SAID, I LOST!', 'These engines run on the heat of/the mountain, day and night.', [('Electivire', 57), ('Rotom', 57)])
    c.fighter(SCI, 39, 21, 'Gideon', 'SCIENTIST_GIDEON', 4, L, 'Careful! One spark and the whole/hall goes up!', 'Phew. No sparks.', 'The power all goes to one door on/the lowest floor. Not a lab. Not/a cell. One door.', [('Magnezone', 58), ('Electrode', 57), ('Porygon-Z', 58)])
    c.fighter(GRUNTM, 9, 28, 'Grunt6', 'TEAM_ROCKET_GRUNT_30', 5, D, 'I come up here to nap! Now look/what you did!', 'Back to sleep…', 'Nobody checks this ledge. That is/why I hide my snacks here.', [('Muk', 57), ('Snorlax', 58)])
    c.fighter(GRUNTF, 51, 40, 'Grunt7', 'TEAM_ROCKET_GRUNT_31', 2, L, 'Nobody goes down to the cells/without a pass from CODON!', 'I never saw you. Got it?', 'It is hot down there. And quiet./I hate the quiet.', [('Houndoom', 58), ('Arbok', 58), ('Gengar', 58)])
    c.known = o = old('Magmaw_Hideout')
    c.ball(6, 25, 'LEFTOVERS' if 0 else 'BLACK_SLUDGE', HF + 'THREE_ISLAND_BERRY_FOREST_RAZZ_BERRY'); c.ball(58, 12, 'METAL_COAT', HF + 'THREE_ISLAND_BERRY_FOREST_BLUK_BERRY'); c.ball(5, 43, 'MAX_ELIXIR', HF + 'THREE_ISLAND_BERRY_FOREST_NANAB_BERRY'); c.ball(45, 15, 'MAGNET', HF + 'THREE_ISLAND_BERRY_FOREST_WEPEAR_BERRY')
    c.secret(12, 24, 'BIG_NUGGET', 'THREE_ISLAND_BERRY_FOREST_ORAN_BERRY'); c.secret(24, 41, 'FULL_HEAL', 'THREE_ISLAND_BERRY_FOREST_CHERI_BERRY'); c.secret(58, 32, 'RARE_CANDY', 'THREE_ISLAND_BERRY_FOREST_CHESTO_BERRY')
    c.plug(9, 40); c.gate('boulder', 9, 40)
    c.note(51, 14, 'Board', 'SUBJECT D changes shape again./It copies every shine we feed it.|In red: WHO IS FEEDING WHOM?', (52, 14))
    c.note(56, 14, 'Computer', 'MAIL FROM: VECTOR|My old body could not finish the/work. This new one never sleeps.', (57, 14))
    c.note(44, 10, 'Meter', 'POWER USE: Lights 2, Lab 9,/LOWEST DOOR 89.', (45, 10), (46, 10))
    c.note(52, 32, 'Diary', 'A diary lies open.|“Day 212. The voice in the rock/said my name. I told the BOSS.|The BOSS said: I know. It says/mine, too.”', (53, 32), (54, 32))
    c.note(5, 12, 'Log', 'GUARD LOG: The ones in the cells/dig from six to six.|If one falls, wake another.', (6, 12))
    gems(c, (6, 23), (11, 28), (4, 31), (20, 40), (36, 43), (41, 37), (5, 39), (24, 35), (33, 42), k='ruby')
    c.heap(20, keep=[(x, y) for x in range(31, 36) for y in range(28, 37)] + [(9, 39), (9, 41)]); c.top(TOPS_E, 60); c.speckle(EMB['tiles'], 16)
    return c


def magmaw_b2(th):
    P = 'Magmaw_Hideout_B2F'
    add_flag('FLAG_MAGMAW_PRISONER_WATER', 'FLAG_UNUSED_0x4F9')
    c = Floor(th, 62, 48, seed=47).start(P, 'MAP_MAGMAW_HIDEOUT_B2F', MUSIC, 'MAPSEC_CINNABAR_ISLAND', after='Magmaw_Hideout_B1F'); c.dry_water = True
    c.rect(4, 10, 11, 15, 1, 'm'); c.rect(6, 15, 9, 20, 1, 'm'); c.rect(4, 20, 57, 23, 1, 'm')
    CELL = [15 + 7 * i for i in range(6)]
    for x in CELL: c.rect(x, 13, x + 4, 19)
    c.tunnel([(52, 15), (56, 13), (56, 8)], 2); c.blob(53, 7, 5, 2.8)                    # the way out somebody dug behind the last cell
    c.rect(5, 29, 17, 35, 1, 'm'); c.rect(10, 23, 12, 29, 1, 'm')
    c.tunnel([(29, 26), (29, 30)], 4); c.rect(27, 24, 30, 26); c.blob(29, 35, 10.5, 6); c.blob(26, 35, 5, 2.6, None, 'w')
    c.tunnel([(38, 37), (46, 39)], 4); c.rect(42, 34, 58, 43); c.rect(45, 34, 57, 40, 1, 'm'); c.rect(42, 34, 43, 36, 1, 'f')
    c.extra[7:10, 3:14] = -1; c.extra[26:29, 4:19] = -1; c.extra[31:34, 44:59] = -1
    for x0, x1, y in ((4, 11, 9), (5, 17, 28), (45, 57, 33)): mwall(c, x0, x1, y) if y != 28 else [mwall(c, 5, 9, 28), mwall(c, 13, 17, 28)]
    doorway(c, 7, 9, 'up', 'MAP_MAGMAW_HIDEOUT_B1F', 1)
    c.ladder_up(36, 32, 'MAP_MAGMAW_HIDEOUT', 1, wall=False)
    for i, x in enumerate(CELL):
        if i < 5: c.put(x, 19, 'beam', attr=0x80)
        c.put(x, 13, ('bed', 'bedR', 'bedB')[i % 3])
    # guard room, dig site, sealed door
    fill(c, ('table', 8, 31), ('stool', 7, 32), ('stool', 11, 32), ('cab', 5, 29), ('server', 13, 29), ('ybox', 17, 34), ('drum', 5, 34), ('bin', 16, 29), ('desk', 14, 33),
         ('drill', 32, 30), ('dozer', 20, 37), ('scrap', 31, 40), ('scrap', 32, 40), ('wood', 22, 30), ('ybox', 56, 21), ('drum', 4, 22), ('stack', 9, 10), ('drum', 46, 34), ('drum', 47, 34), ('drum', 55, 34), ('drum', 56, 34), ('mach', 48, 33), ('mach', 53, 33))
    c.put(50, 32, 'door')
    c.stripeat = [(x, 40) for x in range(45, 58)]
    for x, y in c.stripeat[::2]: c.put(x, y, 'stripe', False, cells=[(0, 0)] if x == 57 else None)
    for x in range(12, 57, 2): c.put(x, 23, 'stripe', False, cells=[(0, 0)] if x in (56,) else None) if x not in (28, 30) and x > 12 else None
    pr = [('OBJ_EVENT_GFX_CAPTAIN', 'Captain', None), ('OBJ_EVENT_GFX_WOMAN_2_FRLG', 'Keeper', 'They took my AMPHAROS because it/was shiny. The very next day it/had the wrong color.|That one is not my AMPHAROS.'),
          ('OBJ_EVENT_GFX_BLACK_BELT_FRLG', 'Fighter', 'We dig from six to six. The rock/is warm, like something breathing.|Keep your head down and your/friends close. That is how you/last in here.'),
          ('OBJ_EVENT_GFX_OLD_MAN_1', 'Scholar', 'LUGIA guarded MAREA from a star/that fell long ago.|HELIX dug that star up. Now it is/wide awake, behind the red door.'),
          ('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', 'Boy', 'I am not scared! My big sister/is a gym trainer in LUMARA.|She will come. Or you did. That/counts, too!')]
    for i, (gfx, n, t) in enumerate(pr): c.person(gfx, CELL[i] + 2, 18, n, t)
    c.text.append("""%(p)s_EventScript_Captain::
	lock
	faceplayer
	goto_if_set FLAG_MAGMAW_PRISONER_WATER, %(p)s_EventScript_CaptainAfter
	msgbox %(p)s_Text_CaptainAsk
	checkitem ITEM_FRESH_WATER
	goto_if_eq VAR_RESULT, FALSE, %(p)s_EventScript_CaptainEnd
	removeitem ITEM_FRESH_WATER
	msgbox %(p)s_Text_CaptainThanks
	giveitem ITEM_PP_MAX
	goto_if_eq VAR_RESULT, FALSE, %(p)s_EventScript_CaptainNoRoom
	setflag FLAG_MAGMAW_PRISONER_WATER
	goto %(p)s_EventScript_CaptainAfter

%(p)s_EventScript_CaptainNoRoom::
	additem ITEM_FRESH_WATER
	msgbox %(p)s_Text_CaptainNoRoom
	release
	end

%(p)s_EventScript_CaptainAfter::
	msgbox %(p)s_Text_CaptainAfter
%(p)s_EventScript_CaptainEnd::
	release
	end

%(p)s_Text_CaptainAsk:
%(a)s

%(p)s_Text_CaptainThanks:
%(b)s

%(p)s_Text_CaptainNoRoom:
%(d)s

%(p)s_Text_CaptainAfter:
%(c)s

""" % dict(p=P, a=s_(lines_ok('I sailed the ferry until HELIX/wanted my ship.|So hot in here… I would trade my/last treasure for one sip of/FRESH WATER.')), b=s_(lines_ok('Ahh! Cold as the open sea!/Here, I hid this in my boot.')),
           d=s_(lines_ok('Your BAG is full. Keep the water/until you have room.')), c=s_(lines_ok('Crates go out by ship, people come/in by ship.|Whoever owns the harbor owns/MAREA. Remember that.'))))
    c.fighter(GRUNTM, 27, 21, 'Grunt8', 'TEAM_ROCKET_GRUNT_32', 5, L, 'A visitor? Pick a cell. They are/all lovely this time of year!', 'You broke my good mood.', 'Cell six has a draft. We cannot/find out where it comes from.', [('Krookodile', 58), ('Bisharp', 58)])
    c.fighter(GRUNTF, 11, 34, 'Grunt9', 'TEAM_ROCKET_GRUNT_33', 4, U, 'Hey! This is a break room! I am/on a break!', 'Worst break ever.', 'The BOSS talks to the red door at/night. And then listens.', [('Weavile', 58), ('Toxicroak', 58), ('Honchkrow', 58)])
    c.fighter(SCI, 33, 37, 'Jerry', 'SCIENTIST_JERRY', 5, L, 'Deeper! The signal is right below/us! Do not interrupt!', 'The signal… it laughed.', 'It started as a rock from space./Now it asks for more shinies by/their names.', [('Metagross', 59), ('Clefable', 58), ('Reuniclus', 59)])
    c.person(GRUNTM, 51, 34, 'DoorGuard', 'The red door opens for the BOSS/and for nobody else.|You feel that hum in your teeth?/It feels you, too.')
    c.note(50, 33, 'Door', 'A heavy red door. No handle, no/lock, no keyhole.|Something hums on the other side./It almost sounds like a word.', (52, 33))
    c.note(8, 34, 'Plans', 'CELL PLAN: five full, one empty./Reserved for: “the troublemaker”.|There is a sketch. It looks a lot/like you.', (9, 34), (10, 34))
    c.note(14, 34, 'Mail', 'FROM GENE: Stop naming the ones/in the cells. They are numbers.|FROM LOCUS: They were people when/they came in.', (15, 34))
    c.ball(53, 6, 'BIG_NUGGET', HF + 'THREE_ISLAND_BERRY_FOREST_PECHA_BERRY'); c.ball(24, 39, 'HARD_STONE', HF + 'THREE_ISLAND_BERRY_FOREST_RAWST_BERRY'); c.ball(57, 42, 'MAX_POTION', HF + 'THREE_ISLAND_BERRY_FOREST_ASPEAR_BERRY'); c.ball(16, 31, 'FULL_RESTORE', HF + 'THREE_ISLAND_BERRY_FOREST_PERSIM_BERRY')
    c.secret(50, 7, 'PP_UP', 'THREE_ISLAND_BERRY_FOREST_PINAP_BERRY'); c.secret(36, 38, 'COMET_SHARD', 'THREE_ISLAND_BERRY_FOREST_LUM_BERRY'); c.secret(54, 18, 'ESCAPE_ROPE', 'THREE_ISLAND_BOND_BRIDGE_STARDUST')
    c.gate('rock', 55, 13)
    gems(c, (49, 6), (57, 8), (23, 33), (36, 36), (30, 41), (38, 34), (43, 42), (25, 39), (56, 42), (50, 42), k='ruby')
    c.heap(18, keep=[(x + i, y) for x in CELL for i in range(5) for y in range(13, 20)] + [(x, y) for x in range(51, 58) for y in range(10, 18)]); c.top(TOPS_E, 60); c.speckle(EMB['tiles'], 14)
    return c


# =============================================================================================== build everything
ICE_B1 = [('SNORUNT', 29, 31), ('SWINUB', 29, 31), ('BERGMITE', 29, 31), ('SNEASEL', 29, 31), ('CRYOGONAL', 30, 32), ('GOLBAT', 30, 32), ('CUBCHOO', 30, 32), ('PILOSWINE', 30, 32), ('JYNX', 31, 33), ('GLALIE', 31, 33), ('FROSLASS', 32, 34), ('BEARTIC', 32, 34)]
ICE_CAVE = [('ZUBAT', 28, 30), ('SNORUNT', 28, 30), ('BERGMITE', 28, 30), ('SWINUB', 28, 30), ('GOLBAT', 29, 31), ('SNEASEL', 29, 31), ('CRYOGONAL', 29, 31), ('SPHEAL', 29, 31), ('JYNX', 30, 32), ('PILOSWINE', 30, 32), ('FROSLASS', 31, 33), ('GLALIE', 31, 33)]
ICE_SEA = [('SPHEAL', 28, 32), ('SEEL', 28, 32), ('SHELLDER', 28, 32), ('DEWGONG', 32, 35), ('LAPRAS', 32, 35)]
MELT = [('SWINUB', 28, 30), ('SNORUNT', 28, 30), ('BERGMITE', 28, 30), ('SPHEAL', 28, 30), ('SMOOCHUM', 28, 30), ('CRYOGONAL', 29, 31), ('SNEASEL', 29, 31), ('SEALEO', 32, 32), ('FROSMOTH', 30, 32), ('JYNX', 30, 32), ('LAPRAS', 30, 32), ('LAPRAS', 31, 33)]
PASS = [('NOIBAT', 48, 50), ('GRAVELER', 48, 50), ('AXEW', 48, 50), ('BOLDORE', 48, 50), ('GABITE', 49, 51), ('GOLBAT', 49, 51), ('DEINO', 49, 51), ('SHELGON', 50, 52), ('GOLBAT', 50, 52), ('FRAXURE', 50, 52), ('NOIVERN', 52, 53), ('DRUDDIGON', 51, 53)]
PASS_SEA = [('MAGIKARP', 40, 48), ('GOLDEEN', 45, 50), ('DRATINI', 48, 50), ('DRAGONAIR', 50, 52), ('GYARADOS', 50, 53)]
PYRO = [('SLUGMA', 53, 55), ('MAGCARGO', 53, 55), ('GRAVELER', 53, 55), ('TORKOAL', 53, 55), ('MAGMAR', 54, 56), ('CARKOL', 54, 56), ('GOLBAT', 54, 56), ('DURANT', 54, 56), ('HEATMOR', 55, 57), ('SALAZZLE', 55, 57), ('MAGMORTAR', 56, 58), ('CENTISKORCH', 56, 58)]
PYRO_B1 = [('MAGCARGO', 55, 57), ('TORKOAL', 55, 57), ('CARKOL', 55, 57), ('MAGMAR', 55, 57), ('SALANDIT', 55, 57), ('LAMPENT', 55, 57), ('HEATMOR', 56, 58), ('COALOSSAL', 57, 59), ('SALAZZLE', 56, 58), ('LARVESTA', 56, 58), ('TURTONATOR', 57, 59), ('MAGMORTAR', 57, 59)]
BASE = [('MAGNETON', 55, 57), ('WEEZING', 55, 57), ('MUK', 55, 57), ('GOLBAT', 55, 57), ('MAGCARGO', 55, 57), ('CARKOL', 55, 57), ('ELECTRODE', 56, 58), ('CROBAT', 56, 58), ('KLANG', 56, 58), ('DURANT', 56, 58), ('MAGNEZONE', 57, 59), ('SALAZZLE', 57, 59)]


ZOOM = dict(FrostbiteCavern=(21, 2), FrostbiteCavern_B1F=(25, 7), FrostbiteCavern_B2F=(18, 6), SnowmeltGrotto=(3, 16), DrakesPass=(24, 12), PyroCave=(22, 14), PyroCave_B1F=(22, 15),
            Magmaw_Hideout=(20, 9), Magmaw_Hideout_B1F=(30, 9), Magmaw_Hideout_B2F=(45, 31))


def main():
    ok = True
    cells = [(17 + 7 * i, 18) for i in range(5)]
    for theme, floors in ((ice_theme, [
            (frostbite, dict(encounters=wild('sFrostbiteCavern', 7, ICE_CAVE, ICE_SEA), alone=[(20, 31)], gates=[('west grotto (Strength)', (6, 11), [(8, 14)]), ('south-east vault (Rock Smash)', (44, 38), [(39, 37)])])),
            (frostbite_b1, dict(encounters=wild('sFrostbiteCavernB1F', 6, ICE_B1, ICE_SEA), gates=[('cold store (Rock Smash)', (40, 35), [(40, 31)])])),
            (frostbite_b2, dict(encounters=wild('sFrostbiteCavernB2F', 5, ICE_B1), leaves=[(21, 15)], gates=[('ladder behind LOCUS', (10, 11), [(21, 15)])])),
            (snowmelt, dict(encounters=wild('sSnowmeltGrotto', 7, MELT, ICE_SEA), gates=[('treasure room (Rock Smash)', (37, 8), [(36, 13)])]))]),
        (drake_theme, [(drake, dict(encounters=wild('sDrakesPass', 7, PASS, PASS_SEA), gates=[('upper shrine (Strength)', (49, 5), [(47, 8)]), ('old camp (Rock Smash)', (10, 7), [(9, 13)])]))]),
        (pyro_theme, [
            (pyro, dict(encounters=wild('sPyroCave', 7, PYRO), gates=[('ash room (Strength)', (25, 41), [(24, 36)])])),
            (pyro_b1, dict(encounters=wild('sPyroCaveB1F', 7, PYRO_B1), gates=[('east den (Rock Smash)', (45, 37), [(43, 31)]), ('west den (Strength)', (9, 38), [(14, 34)])]))]),
        (magmaw_theme, [
            (magmaw, dict(encounters=wild('sMagmawHideout', 5, BASE), alone=[(15, 36)], gates=[('drill yard (Rock Smash)', (54, 40), [(52, 34)])])),
            (magmaw_b1, dict(encounters=wild('sMagmawHideoutB1F', 5, BASE), gates=[('hollow (Strength)', (5, 43), [(9, 40)])])),
            (magmaw_b2, dict(encounters=wild('sMagmawHideoutB2F', 5, BASE), alone=cells, gates=[('escape hole behind cell six (Rock Smash)', (53, 6), [(55, 13)])]))])):
        th = theme()
        for f, kw in floors:
            c = f(th); ok &= c.finish(**kw)
            if f is frostbite: c.slides((26, 19))
            if f is frostbite_b2: c.slides((16, 28))
        th.save()
    # every ladder and door leads back to where it came from
    at = {c.mapid: c for c in FLOORS}
    for c in FLOORS:
        for i, v in enumerate(c.warps):
            d = at.get(v['dest_map'])
            if d and (d.warps[int(v['dest_warp_id'])]['dest_map'], d.warps[int(v['dest_warp_id'])]['dest_warp_id']) != (c.mapid, str(i)):
                print('WARP %s %d does not lead back' % (c.name, i)); ok = False
    n = [o['flag'] for c in FLOORS for o in c.objects + c.signs if not o.get('flag', '0').startswith(('0', 'FLAG_TEMP'))]
    assert len(n) == len(set(n)), 'flag used twice: %s' % {f for f in n if n.count(f) > 1}
    if OUT:
        os.makedirs(OUT, exist_ok=True)
        for c in FLOORS:
            x, y = ZOOM[c.name]; cave4_b.disk(c, 4, marks=False).crop((x * 64, y * 64, x * 64 + 650, y * 64 + 650)).save('%s/zoom_%s.png' % (OUT, c.name))
        os.makedirs(OUT, exist_ok=True)
        for c in FLOORS: cave4_b.disk(c, 1).save('%s/final_%s.png' % (OUT, c.name)); cave4_b.disk(c, 2).save('%s/big_%s.png' % (OUT, c.name))
    print('ALL GOOD' if ok else 'PROBLEMS FOUND')


if __name__ == '__main__':
    main()
