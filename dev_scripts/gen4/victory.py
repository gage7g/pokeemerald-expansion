#!/usr/bin/env python3
"""Shining Helix: Old Victory Road (3 floors + the abandoned champion's room), the new Victory Road inside Magmaw (3 floors) and the MAREA League
(plaza, lobby with Center and shop, four Elite Four rooms, champion's hall, hall of fame).
Run from the repo root, after the town scripts. Safe to run again.   python3 dev_scripts/gen4/victory.py [picture folder]
Engine: victory_engine.py (copy of cave engine B + Hall), art: victory_art.py."""
import json, os, re, sys
sys.path.insert(0, 'dev_scripts/gen4'); sys.path.insert(0, 'dev_scripts/maps')
import numpy as np
from PIL import Image, ImageDraw
import shmap, g4data
from shmap import obj, sign, mons, set_encounters, s_
from g4data import hidden, smash_rock, boulder, item_ball
import victory_engine as ve
from victory_engine import Theme, Cave, grab, grab_map, SOLID
import victory_art as art
from victory_art import brazier
import victory_rooms as rooms

OUT = sys.argv[1] if len(sys.argv) > 1 else None
GROUP = 'gMapGroup_IndoorTidemark'
HF = 'FLAG_HIDDEN_ITEM_'
R, L, U, D = ('MOVEMENT_TYPE_FACE_' + k for k in ('RIGHT', 'LEFT', 'UP', 'DOWN'))
LOOK = 'MOVEMENT_TYPE_LOOK_AROUND'
CTM, CTF, PSY, BIRD, CHAN = ('OBJ_EVENT_GFX_' + k for k in ('COOLTRAINER_M', 'COOLTRAINER_F', 'PSYCHIC_M', 'ROCKER', 'CHANNELER'))


# =============================================================================================== small helpers
def lines_ok(t):
    for l in re.split(r'[/|]', t): assert len(re.sub(r'\{[A-Z_]+\}', 'PLAYERX', l)) <= 35, 'too long (%d): %r' % (len(l), l)
    return t


def outside_warp(town, dest):
    """number of the warp in a town that leads to dest; until the town has it: the next free number (run this script again once the warp is there)"""
    w = json.load(open('data/maps/%s/map.json' % town))['warp_events']
    return next((i for i, v in enumerate(w) if v['dest_map'] == dest), len(w))


def flags():
    """our own flags: one block in flags_frlg.h"""
    p = 'include/constants/flags_frlg.h'; t = open(p).read()
    body = '// Shining Helix oldvr\n' + ''.join('#define %-44s FLAG_0x%03X\n' % (n, 0x378 + i) for i, n in enumerate(FLAGS)) + '// end oldvr\n'
    t = re.sub(r'// Shining Helix oldvr\n.*?// end oldvr\n\n?', '', t, flags=re.S)
    i = t.rindex('#endif'); open(p, 'w').write(t[:i] + body + '\n' + t[i:])


FLAGS = ['FLAG_HIDE_OLD_VICTORY_GENESECT', 'FLAG_HIDE_OLD_VICTORY_HELIX', 'FLAG_OLD_VICTORY_SCENE_DONE', 'FLAG_ITEM_OLD_VICTORY_1', 'FLAG_ITEM_OLD_VICTORY_2',
         'FLAG_ITEM_OLD_VICTORY_3', 'FLAG_ITEM_NEW_VICTORY_1', 'FLAG_ITEM_NEW_VICTORY_2', 'FLAG_ITEM_NEW_VICTORY_3', 'FLAG_ITEM_NEW_VICTORY_4']


# --- trainers
def team(tid, rows, double=False):
    """rows: 'Species @ Item | level | Ability | Nature | HP/Atk/Def/SpA/SpD/Spe | Move, Move, Move, Move'"""
    p = 'src/data/trainers_frlg.party'; t = open(p).read()
    a = t.index('=== TRAINER_%s ===' % tid); b = t.index('\n=== ', a + 5)
    head = t[a:b].split('\n\n')[0]
    head = '\n'.join('AI: Check Bad Move / Try To Faint / Check Viability / Smart Switching / Smart Mon Choices' if l.startswith('AI:') else 'Items:' if False else l for l in head.split('\n') if not l.startswith('Items:'))
    out = []
    for r in rows:
        sp, lv, ab, na, ev, mv = [x.strip() for x in r.split('|')]
        evs = [int(x) for x in ev.split('/')]; assert sum(evs) <= 510 and len(evs) == 6, r
        ms = [m.strip() for m in mv.split(',')]; assert len(ms) == 4, r
        out.append('%s\nLevel: %s\nAbility: %s\nIVs: 25 HP / 25 Atk / 25 Def / 25 SpA / 25 SpD / 25 Spe\nEVs: %s\nNature: %s\n%s' % (
            sp, lv, ab, ' / '.join('%d %s' % (e, n) for e, n in zip(evs, ('HP', 'Atk', 'Def', 'SpA', 'SpD', 'Spe')) if e), na, '\n'.join('- ' + m for m in ms)))
    assert 1 <= len(out) <= 6
    open(p, 'w').write(t[:a] + head + '\n\n' + '\n\n'.join(out) + '\n' + t[b:])


def nook(self, x, y, item, flag):
    """a hidden find on an ordinary flag (the hidden-item flags of the game are all taken): looks and plays like one, only the ITEMFINDER stays silent"""
    n = self.name; k = 'Nook%d' % (1 + sum('Nook' in o.get('script', '') for o in self.signs)); self.signs.append(sign(x, y, '%s_EventScript_%s' % (n, k))); self.finds = getattr(self, 'finds', []) + [flag]
    if k == 'Nook1': self.text.append('%s_EventScript_NookEmpty::\n\treleaseall\n\tend\n\n%s_EventScript_NookFull::\n\tmsgbox %s_Text_NookFull\n\treleaseall\n\tend\n\n%s_Text_Nook:\n%s\n\n%s_Text_NookFull:\n%s\n\n' % (n, n, n, n, s_('Something glints in the dust!'), n, s_('Your BAG is full. You put it back.')))
    self.text.append('%s_EventScript_%s::\n\tlockall\n\tgoto_if_set %s, %s_EventScript_NookEmpty\n\tmsgbox %s_Text_Nook\n\tgiveitem ITEM_%s\n\tgoto_if_eq VAR_RESULT, FALSE, %s_EventScript_NookFull\n\tsetflag %s\n\treleaseall\n\tend\n\n' % (n, k, flag, n, n, item, n, flag))


class Floor(Cave):
    """A cave floor plus its map data."""
    def start(self, name, mapid, music, mapsec, after, scene='MAP_BATTLE_SCENE_NORMAL'):
        self.name, self.mapid, self.music, self.mapsec, self.after, self.scene = name, mapid, music, mapsec, after, scene
        self.text, self.triggers, self.gates_, self.load = [], [], [], ''; g4data._n[0] = 0
        return self
    def person(self, gfx, x, y, label, text=None, move=D, flag='0', script=None, **kw):
        self.objects.append(obj(gfx, x, y, '%s_EventScript_%s' % (self.name, label), move, flag=flag, elevation=self._elev(x, y), **kw))
        if text: self.text.append(shmap.npc_block(self.name, label, lines_ok(text)))
        if script: self.text.append(script)
    def fighter(self, gfx, x, y, label, tid, sight, move, intro, defeat, post, party):
        self.objects.append(shmap.trainer(gfx, x, y, '%s_EventScript_%s' % (self.name, label), move, sight, elevation=self._elev(x, y)))
        self.text.append(shmap.trainer_block(self.name, label, 'TRAINER_' + tid, *(lines_ok(t) for t in (intro, defeat, post)))); team(tid, party)
    def couple(self, a, b, tid, move, intro, defeat, post, few, party):
        """two trainers side by side who fight together: a, b = (gfx, x, y, label)"""
        n = self.name
        for gfx, x, y, label in (a, b):
            self.objects.append(shmap.trainer(gfx, x, y, '%s_EventScript_%s' % (n, label), move, 3, elevation=self._elev(x, y)))
            self.text.append('%s_EventScript_%s::\n\ttrainerbattle_double TRAINER_%s, %s_Text_%sIntro, %s_Text_%sDefeat, %s_Text_%sFew\n\tmsgbox %s_Text_%sPost, MSGBOX_AUTOCLOSE\n\tend\n\n' % ((n, label, tid) + (n, label) * 4))
        for (gfx, x, y, label), i in ((a, 0), (b, 1)):
            for k, t in (('Intro', intro), ('Defeat', defeat), ('Few', few), ('Post', post)): self.text.append('%s_Text_%s%s:\n%s\n\n' % (n, label, k, s_(lines_ok(t[i]))))
        team(tid, party)
    def ball(self, x, y, item, flag, label=None):
        label = label or 'Item' + ''.join(p.capitalize() for p in item.split('_'))
        self.objects.append(dict(item_ball(x, y, '%s_EventScript_%s' % (self.name, label), flag), elevation=self._elev(x, y)))
        self.text.append('%s_EventScript_%s::\n\tfinditem ITEM_%s\n\tend\n\n' % (self.name, label, item))
    def secret(self, x, y, item, flag): self.signs.append(hidden(x, y, 'ITEM_' + item, HF + flag, self._elev(x, y)))
    def note(self, x, y, label, text, *more):
        for p in ((x, y),) + more: self.signs.append(sign(p[0], p[1], '%s_EventScript_%s' % (self.name, label)))
        self.text.append(shmap.npc_block(self.name, label, lines_ok(text), 'MSGBOX_SIGN'))
    nook = nook
    def gate(self, kind, x, y): self.objects.append(dict({'rock': smash_rock, 'boulder': boulder}[kind](x, y), elevation=self._elev(x, y)))

    def switch(self, var, stone, plate, bars, prop='gate'):
        """push the boulder at `stone` onto the plate: the bars (list of top-left cells of a one-cell-wide, two-cell-high gate) open for good"""
        self.gate('boulder', *stone); self.put(*plate, 'markplate', False, attr=0x01000023)
        for x, y in bars: self.put(x, y, prop)
        self.gates_.append((var, stone, plate, bars)); self.keep = getattr(self, 'keep', set()) | {(plate[0] + i, plate[1] + j) for i in range(-1, 2) for j in range(-1, 2)}
    def push(self, stone, plate, start):
        """fewest pushes that bring the boulder onto the plate (walls, props, people and rocks stand still)"""
        b = self.b; ppl = self._people() - {stone}; heavy = {(o['x'], o['y']) for o in self.objects}
        free = lambda p: 0 <= p[0] < self.w and 0 <= p[1] < self.h and not b[p[1], p[0]] & 0xc00 and p not in heavy - {stone} and b[p[1], p[0]] >> 12 != 1
        flat = lambda p: free(p) and b[p[1], p[0]] >> 12 in (3, 4)
        def area(q, st):
            seen = {q}; todo = [q]
            while todo:
                x, y = todo.pop()
                for i, j in ve.N4:
                    p = (x + i, y + j)
                    if p not in seen and free(p) and p != st and (b[p[1], p[0]] >> 12 in (0, b[y, x] >> 12) or b[y, x] >> 12 == 0): seen.add(p); todo.append(p)
            return seen
        a0 = area(start, stone); todo = [(stone, a0, 0)]; seen = {(stone, min(a0))}
        for st, A, n in todo:
            if st == plate: return n
            for i, j in ve.N4:
                q = (st[0] - i, st[1] - j); z = (st[0] + i, st[1] + j)
                if q in A and flat(z):
                    B = area(st, z); k = (z, min(B))
                    if k not in seen: seen.add(k); todo.append((z, B, n + 1))
        return None

    def finish(self, gates=(), border=0x691, encounters=None, alone=(), leaves=(), opens=()):
        b, bad = self.build(); n = self.name
        if bad: print('  %s: %d pairs never seen in FRLG caves:' % (n, len(bad)), bad[:14])
        # scripts for the pressure plates
        load = trans = body = ''
        for i, (var, stone, plate, bars) in enumerate(self.gates_):
            w = self.warps[0]; k = self.push(stone, plate, next(p for p in ((w['x'], w['y']), (w['x'], w['y'] + 1)) if not b[p[1], p[0]] & 0xc00) if not opens else opens[i]); print('     plate %d: %s pushes' % (i, k)); assert k
            lab = '%s_EventScript_OpenGate%d' % (n, i + 1); load += '\tcall_if_eq %s, 100, %s\n' % (var, lab)
            body += lab + '::\n' + ''.join('\tsetmetatile %d, %d, 0x%x, 0\n' % (x, y + j, self.was[x, y + j] & 0x3ff) for x, y in bars for j in (0, 1)) + '\treturn\n\n'
            body += ('%s_EventScript_Plate%d::\n\tlockall\n\tgoto_if_eq %s, 100, %s_EventScript_PlateDone\n\tcall %s\n\tplayse SE_ICE_BREAK\n\tspecial DrawWholeMapView\n\twaitse\n\tsetvar %s, 100\n\treleaseall\n\tend\n\n' % (n, i + 1, var, n, lab, var))
            self.triggers.append({'type': 'trigger', 'x': plate[0], 'y': plate[1], 'elevation': self._elev(*plate), 'var': var, 'var_value': '99', 'script': '%s_EventScript_Plate%d' % (n, i + 1)})
        if load: body += '%s_EventScript_PlateDone::\n\treleaseall\n\tend\n\n' % n
        keep, self.b = b, b.copy()
        for var, stone, plate, bars in self.gates_:                          # check the map with the gates open
            for x, y in bars:
                for j in (0, 1): self.b[y + j, x] = self.was[x, y + j] & 0x3ff | self.lev[y + j, x] + 2 << 12
        ok = self.check(n, gates, alone, leaves)
        for i, (var, stone, plate, bars) in enumerate(self.gates_):
            for q in self.gates_:                                               # only this gate shut: the way must be closed
                for x, y in q[3]:
                    for j in (0, 1): self.b[y + j, x] = keep[y + j, x] if q[0] == var else self.was[x, y + j] & 0x3ff | self.lev[y + j, x] + 2 << 12
            W = self.walk((self.warps[0]['x'], self.warps[0]['y']), surf=True); x, y = bars[0]; far = [(x, y - 1), (x, y + 2)]
            assert sum(p in W for p in far) == 1, 'gate %d can be walked around' % (i + 1)
        self.b = b = keep
        d = 'data/layouts/' + n; os.makedirs(d, exist_ok=True)
        b.astype('<u2').tofile(d + '/map.bin'); np.full((2, 2), border).astype('<u2').tofile(d + '/border.bin')
        lid = 'LAYOUT_' + self.mapid[4:]
        shmap.add_layout(lid, n + '_Layout', self.w, self.h, n, primary='gTileset_' + self.th.name, secondary='gTileset_%sRock' % self.th.name)
        m = shmap.header(self.mapid, n, lid, self.music, 'MAP_TYPE_UNDERGROUND', show=True, mapsec=self.mapsec, scene=self.scene)
        s = n + '_MapScripts::\n' + ('\tmap_script MAP_SCRIPT_ON_LOAD, %s_OnLoad\n' % n if load else '') + '\t.byte 0\n\n' + ('%s_OnLoad:\n%s\tend\n\n' % (n, load) if load else '') + body + ''.join(self.text)
        m['object_events'], m['warp_events'], m['coord_events'], m['bg_events'] = self.objects, self.warps, self.triggers, self.signs
        write(n, m, s, self.after)
        if encounters: set_encounters(self.mapid, *encounters[:1], **encounters[1])
        FLOORS.append(self); return ok
FLOORS = []


def write(n, m, s, after):
    for o in m['object_events'] + m['bg_events'] + m['coord_events']:
        l = o.get('script', '0x0'); assert l.startswith('EventScript_') or l == '0x0' or l + '::' in s, 'no script ' + l
    assert len(m['object_events']) <= 64
    labels = re.findall(r'^(\w+)::?$', s, re.M); assert len(labels) == len(set(labels)), 'label twice %s' % [l for l in labels if labels.count(l) > 1]
    shmap.save_map(n, m, s.rstrip('\n') + '\n'); shmap.add_to_group(n, GROUP); shmap.add_script_include(n, after)


def wild(label, rate, rows, water=None):
    d = dict(land_mons={'encounter_rate': rate, 'mons': mons(rows)})
    if water: d['water_mons'] = {'encounter_rate': 4, 'mons': mons(water)}
    return (label, d)


# =============================================================================================== themes
def lum(c): return sum(c) / 3
def recolour(im, fn):
    o = im.copy(); q = o.load()
    for y in range(o.height):
        for x in range(o.width):
            if q[x, y][3]: q[x, y] = (*(min(255, max(0, int(v))) for v in fn(q[x, y][:3])), 255)
    return o


def crystals(th, name, ids, keep, tint=lambda c: c):
    """the ore crystals of the Emerald caves, without the rock behind them"""
    for i, t in enumerate(ids):
        im = grab('e:Cave', [[t]]); px = im.load()
        for y in range(16):
            for x in range(16):
                if not keep(*px[x, y][:3]): px[x, y] = (0, 0, 0, 0)
        th.prop('%s%d' % (name, i), recolour(im, tint), None)


def ember(name, free, rock, floor, lava, dark, lit):
    """Mt. Ember rock in new colours. rock/floor/dark: colour functions; lava: colour function for the animated water or None; lit: 4 free colours of the rock palette"""
    isfloor = lambda c: abs(c[0] - c[1]) < 40 and c[1] >= c[2] - 8
    pal8 = lambda c: floor(c) if isfloor(c) else rock(c)
    hole = lambda c: pal8(c) if c[2] > c[0] * .62 and sum(c) > 200 and abs(c[0] - c[1]) < 30 else c
    door = lambda c: c if c[1] > c[2] + 50 else pal8((c[0], c[1] * .8, c[2] * .8))
    p1 = {4: lava, 6: lava} if lava else {}
    th = Theme(name, 'MtEmber', free, pals=p1, pals2={8: pal8, 9: hole, 10: door, 11: pal8, **{k: dark for k in (7, 12) if k not in free}}, sec7=7 in free)
    if 7 in free: th.free = [f for i, f in enumerate(th.free) if f not in th.free[:i]]
    p = th.pals[8]
    for i, c in zip((5, 6, 7, 8), lit): p[i] = ve.snap(c)
    th.bank = (p[13], p[12], p[11], p[5], p[6]) if lava else (p[13], p[12], p[10], None, None)
    th.bank_s = (p[13], p[12], p[10], None, None)
    th.step = (p[7], p[8], p[15]); th.shade = th.base_shade = p[15]
    th.foam = ((248, 232, 152), (248, 184, 80)) if lava else ((248, 248, 248), (176, 216, 240))
    return th


def to_lava(c):
    v = lum(c)
    return (248, min(248, max(56, (v - 96) * 1.45)), max(16, (v - 175) * 1.6))


def new_theme():
    """obsidian and lava"""
    def rock(c):
        v = lum(c); k = (v / 185) ** 1.25
        return (22 + 50 * k, 22 + 54 * k, 36 + 74 * k)
    def floor(c): v = lum(c); return (v * .60 + 12, v * .52 + 8, v * .52 + 12)
    def dark(c): return tuple(v * .5 for v in rock(c))
    th = ember('CaveVNew', [2, 3, 5, 12], rock, floor, to_lava, dark, ((168, 72, 40), (248, 176, 64), (152, 152, 184), (96, 96, 128)))
    spring(th, ((40, 112, 120), (56, 152, 152), (96, 200, 184), (184, 240, 216)))
    crystals(th, 'ruby', (0x326, 0x327), lambda r, g, b: r > g + 60 or r > 220 and g > 130 and r > g + 20)
    crystals(th, 'gem', (0x31e, 0x31f), lambda r, g, b: b > r + 24 or b > 200 and g > 150)
    ob = [(20, 18, 32), (176, 184, 224), (112, 116, 160), (72, 72, 108), (44, 42, 68)]
    th.prop('spike', spike(ob), None); th.prop('spike2', spike(ob, 2), None); th.prop('gate', gatebars(ob), None)
    stone = [(28, 24, 40), (200, 192, 204), (152, 144, 164), (108, 100, 124), (72, 66, 88)]
    th.prop('col', art.column(stone, 48, band=art.GOLD), None); th.prop('colb', art.column(stone, 32, True), None); th.prop('stump', art.stump(stone), None); th.prop('rub', art.debris(stone, 3), None)
    th.prop('fire', brazier(stone), None); th.prop('flag', art.banner(), None)
    wood = ((184, 132, 92), (136, 92, 72), (84, 56, 56))
    for n, h, st in (('bridge_v5', 5, None), ('bridge_v6', 6, None), ('bridge_v7', 7, None), ('bridge_v4', 4, None)): th.prop(n, art.bridge_v(h, stone, wood, st), None)
    for n, w in (('bridge_h5', 5), ('bridge_h7', 7), ('bridge_h9', 9)): th.prop(n, art.bridge_h(w, stone, wood), None)
    th.prop('sign', plaque(stone), None); th.prop('plate', art.slabs(stone, 4), None); th.slab = (stone[0], stone[1])
    th.prop('markplate', footplate((stone[1], stone[2], stone[0]), ((255, 248, 200), (248, 176, 64), (176, 96, 48))), None); glow(th, 'glow', 3, 3, (248, 160, 80), .30); th.prop('carpet', art.carpet(3, 9), None)
    return th


def spring(th, c):
    """still mineral water, 16 x 16"""
    im = Image.new('RGBA', (16, 16), (*c[1], 255)); d = ImageDraw.Draw(im)
    for x, y, n, k in ((1, 2, 5, 2), (2, 3, 3, 0), (9, 5, 4, 2), (8, 6, 6, 0), (4, 9, 4, 2), (3, 10, 3, 0), (11, 12, 4, 2), (12, 13, 2, 0), (6, 14, 3, 0), (13, 1, 2, 3)): d.line((x, y, x + n - 1, y), fill=(*c[k], 255))
    th.still = im


def spike(p, k=1):
    """obsidian needle, 16 x 32"""
    im = Image.new('RGBA', (16, 32)); d = ImageDraw.Draw(im)
    sh = (((8, 2), (3, 28), (8, 30)), ((8, 2), (8, 30), (13, 27))) if k == 1 else (((6, 8), (2, 28), (6, 30)), ((6, 8), (6, 30), (10, 28)), ((11, 14), (8, 29), (11, 30)), ((11, 14), (11, 30), (14, 28)))
    for i, t in enumerate(sh): d.polygon(t, fill=(*p[2 + i % 2], 255))
    for t in sh[::2]: d.line((t[0], ((t[0][0] + t[1][0]) // 2, (t[0][1] + t[1][1]) // 2)), fill=(*p[1], 255)); d.line((t[0][0], t[0][1] + 2, t[0][0], t[0][1] + 8), fill=(*p[1], 255))
    for t in sh[1::2]: d.line((t[2][0] - 1, t[2][1] - 6, t[2][0] - 1, t[2][1]), fill=(*p[4], 255))
    return art.outline(im, p[0])


def gatebars(p):
    """one cell of a gate, 16 x 32: iron-dark posts with a glowing rune"""
    im = Image.new('RGBA', (16, 32)); d = ImageDraw.Draw(im)
    d.rectangle((0, 6, 15, 30), fill=(*p[3], 255)); d.rectangle((0, 6, 15, 8), fill=(*p[1], 255)); d.rectangle((0, 9, 15, 10), fill=(*p[2], 255)); d.line((0, 11, 15, 11), fill=(*p[0], 255))
    for x in (0, 8): d.line((x, 12, x, 28), fill=(*p[2], 255)); d.line((x + 7, 12, x + 7, 28), fill=(*p[4], 255)); d.polygon([(x + 1, 6), (x + 3, 0), (x + 4, 0), (x + 6, 6)], fill=(*p[2], 255)); d.line((x + 3, 1, x + 2, 5), fill=(*p[1], 255)); d.line((x + 4, 0, x + 7, 6), fill=(*p[0], 255)); d.line((x + 3, 0, x, 6), fill=(*p[0], 255))
    d.rectangle((4, 16, 11, 23), fill=(*p[0], 255)); d.polygon([(7, 17), (10, 20), (7, 23), (5, 20)], fill=(248, 176, 64, 255)); d.rectangle((7, 19, 8, 20), fill=(255, 248, 200, 255))
    d.rectangle((0, 29, 15, 30), fill=(*p[4], 255)); d.line((0, 31, 15, 31), fill=(*p[0], 255))
    return im


def plaque(p):
    """stone with writing, 16 x 16"""
    im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im)
    d.rectangle((2, 2, 13, 13), fill=(*p[2], 255)); d.line((2, 2, 13, 2), fill=(*p[1], 255)); d.line((2, 2, 2, 12), fill=(*p[1], 255)); d.rectangle((2, 12, 13, 14), fill=(*p[4], 255))
    for y, a, b in ((5, 4, 11), (7, 4, 9), (9, 4, 10)): d.line((a, y, b, y), fill=(*p[0], 255))
    return art.outline(im, p[0])


def glow(th, name, w, h, warm, k=.45):
    """dithered pool of light on the floor, w x h cells"""
    im = Image.new('RGBA', (w * 16, h * 16)); fp = th.picture(0x281).load()
    for y in range(h * 16):
        for x in range(w * 16):
            d = ((x - w * 8 + .5) / (w * 8)) ** 2 + ((y - h * 8 + .5) / (h * 8)) ** 2
            if d < .42 or d < .9 and (x + y) % 2 == 0: im.putpixel((x, y), (*(int(a * (1 - k) + b * k) for a, b in zip(fp[x % 16, y % 16], warm)), 255))
    th.prop(name, im, None)


PEB = [[[0x2dd, 0x2de]], [[0x2d5, 0x2d6]]]
CRATER = [[0x2d5, 0x2d6], [0x2dd, 0x2de]]
TOPS_E = [0x2cf, 0x2cf, 0x2df]
def footplate(rim, face):
    """round pressure plate for a boulder, 16 x 16"""
    im = Image.new('RGBA', (16, 16)); d = ImageDraw.Draw(im); a, b, k = rim; e, f, g = face
    d.ellipse((1, 2, 14, 14), fill=(*k, 255)); d.ellipse((1, 1, 14, 13), fill=(*b, 255), outline=(*k, 255)); d.arc((2, 2, 13, 12), 160, 300, fill=(*a, 255)); d.ellipse((4, 3, 11, 10), fill=(*f, 255), outline=(*k, 255)); d.arc((5, 4, 10, 9), 170, 290, fill=(*e, 255)); d.line((6, 9, 9, 9), fill=(*g, 255))
    return im


def scatter(c, k, *pts):
    for i, (x, y) in enumerate(pts): c.put(x, y, k + str(i % 2))
def props(c, *spots):
    for n, x, y in spots: c.put(x, y, n)


# =============================================================================================== New Victory Road
VR = 'MUS_RG_VICTORY_ROAD'; SEC = 'MAPSEC_KANTO_VICTORY_ROAD'
MV = 'NewVictoryRoad'


def mons_new():
    """teams of the new Victory Road, levels 66 to 74"""
    T = {}
    T['SAMUEL'] = ['Aggron @ Aggronite | 66 | Rock Head | Adamant | 252/252/4/0/0/0 | Heavy Slam, Head Smash, Earthquake, Stealth Rock', 'Arcanine @ Sitrus Berry | 66 | Intimidate | Jolly | 0/252/0/0/4/252 | Flare Blitz, Extreme Speed, Wild Charge, Will-O-Wisp',
                   'Rhyperior @ Leftovers | 66 | Solid Rock | Adamant | 252/252/0/0/4/0 | Earthquake, Rock Slide, Megahorn, Ice Punch', 'Gyarados @ Wacan Berry | 67 | Intimidate | Jolly | 0/252/0/0/4/252 | Waterfall, Dragon Dance, Crunch, Ice Fang', 'Electivire @ Expert Belt | 67 | Motor Drive | Jolly | 0/252/0/4/0/252 | Wild Charge, Ice Punch, Cross Chop, Earthquake']
    T['SHANNON'] = ['Mienshao @ Life Orb | 66 | Regenerator | Jolly | 0/252/0/0/4/252 | High Jump Kick, U-turn, Stone Edge, Fake Out', 'Roserade @ Focus Sash | 66 | Natural Cure | Timid | 0/0/0/252/4/252 | Sludge Bomb, Giga Drain, Sleep Powder, Spikes',
                    'Starmie @ Expert Belt | 67 | Natural Cure | Timid | 0/0/0/252/4/252 | Hydro Pump, Ice Beam, Thunderbolt, Psychic', 'Mamoswine @ Never-Melt Ice | 67 | Thick Fat | Adamant | 0/252/0/0/4/252 | Icicle Crash, Earthquake, Ice Shard, Rock Slide', 'Altaria @ Altarianite | 67 | Natural Cure | Jolly | 0/252/0/0/4/252 | Dragon Dance, Return, Earthquake, Roost']
    T['PSYCHIC_JOHAN'] = ['Bronzong @ Leftovers | 67 | Levitate | Sassy | 252/0/4/0/252/0 | Trick Room, Gyro Ball, Hypnosis, Earthquake', 'Reuniclus @ Life Orb | 67 | Magic Guard | Quiet | 252/0/4/252/0/0 | Psychic, Focus Blast, Shadow Ball, Recover',
                          'Slowking @ Sitrus Berry | 67 | Regenerator | Quiet | 252/0/4/252/0/0 | Scald, Psychic, Nasty Plot, Slack Off', 'Hatterene @ Babiri Berry | 68 | Magic Bounce | Quiet | 252/0/4/252/0/0 | Dazzling Gleam, Psychic, Mystical Fire, Calm Mind', 'Gallade @ Galladite | 68 | Steadfast | Adamant | 0/252/4/0/0/252 | Close Combat, Zen Headbutt, Leaf Blade, Swords Dance']
    T['BIRD_KEEPER_PERRY'] = ['Pelipper @ Damp Rock | 68 | Drizzle | Modest | 252/0/0/252/4/0 | Scald, Hurricane, U-turn, Roost', 'Swellow @ Choice Band | 68 | Guts | Jolly | 0/252/0/0/4/252 | Brave Bird, U-turn, Facade, Quick Attack', 'Staraptor @ Choice Scarf | 68 | Intimidate | Adamant | 0/252/0/0/4/252 | Brave Bird, Close Combat, U-turn, Double-Edge',
                              'Crobat @ Black Sludge | 69 | Infiltrator | Jolly | 0/252/0/0/4/252 | Brave Bird, Cross Poison, Taunt, Roost', 'Pidgeot @ Pidgeotite | 69 | Keen Eye | Timid | 0/0/0/252/4/252 | Hurricane, Heat Wave, U-turn, Roost']
    T['CAROLINE'] = ['Ludicolo @ Life Orb | 68 | Swift Swim | Modest | 0/0/0/252/4/252 | Hydro Pump, Giga Drain, Ice Beam, Rain Dance', 'Lanturn @ Leftovers | 68 | Volt Absorb | Calm | 252/0/4/0/252/0 | Scald, Thunderbolt, Ice Beam, Thunder Wave', 'Golduck @ Mystic Water | 68 | Cloud Nine | Timid | 0/0/0/252/4/252 | Hydro Pump, Ice Beam, Psychic, Calm Mind',
                     'Walrein @ Sitrus Berry | 69 | Thick Fat | Bold | 252/0/252/0/4/0 | Surf, Ice Beam, Toxic, Protect', 'Swampert @ Swampertite | 69 | Torrent | Adamant | 0/252/0/0/4/252 | Waterfall, Earthquake, Ice Punch, Rain Dance']
    T['ROLANDO'] = ['Tyrantrum @ Choice Band | 69 | Rock Head | Adamant | 0/252/0/0/4/252 | Head Smash, Outrage, Earthquake, Crunch', 'Magnezone @ Leftovers | 69 | Magnet Pull | Modest | 252/0/0/252/4/0 | Flash Cannon, Thunderbolt, Volt Switch, Body Press', 'Hydreigon @ Life Orb | 69 | Levitate | Timid | 0/0/0/252/4/252 | Dark Pulse, Draco Meteor, Flamethrower, U-turn',
                    'Breloom @ Focus Sash | 69 | Technician | Jolly | 0/252/0/0/4/252 | Spore, Mach Punch, Bullet Seed, Rock Tomb', 'Heracross @ Heracronite | 70 | Moxie | Adamant | 0/252/4/0/0/252 | Close Combat, Pin Missile, Rock Blast, Swords Dance']
    T['OWEN'] = ['Torkoal @ Heat Rock | 70 | Drought | Bold | 252/0/252/0/4/0 | Lava Plume, Stealth Rock, Yawn, Rapid Spin', 'Venusaur @ Life Orb | 70 | Chlorophyll | Modest | 0/0/0/252/4/252 | Sludge Bomb, Giga Drain, Earth Power, Growth', 'Dugtrio @ Focus Sash | 70 | Arena Trap | Jolly | 0/252/0/0/4/252 | Earthquake, Stone Edge, Sucker Punch, Stealth Rock',
                 'Lucario @ Expert Belt | 70 | Inner Focus | Timid | 0/0/0/252/4/252 | Aura Sphere, Flash Cannon, Vacuum Wave, Nasty Plot', 'Snorlax @ Leftovers | 71 | Thick Fat | Careful | 252/4/0/0/252/0 | Body Slam, Curse, Rest, Crunch', 'Charizard @ Charizardite Y | 71 | Blaze | Timid | 0/0/0/252/4/252 | Flamethrower, Solar Beam, Air Slash, Focus Blast']
    T['BROOKE'] = ['Alakazam @ Focus Sash | 71 | Magic Guard | Timid | 0/0/0/252/4/252 | Psychic, Focus Blast, Shadow Ball, Nasty Plot', 'Azumarill @ Sitrus Berry | 71 | Huge Power | Adamant | 252/252/0/0/4/0 | Aqua Jet, Play Rough, Belly Drum, Knock Off', 'Ferrothorn @ Leftovers | 71 | Iron Barbs | Relaxed | 252/0/252/0/4/0 | Power Whip, Gyro Ball, Leech Seed, Spikes',
                   'Chandelure @ Choice Scarf | 71 | Flash Fire | Modest | 0/0/0/252/4/252 | Shadow Ball, Fire Blast, Energy Ball, Trick', 'Garchomp @ Rocky Helmet | 72 | Rough Skin | Jolly | 0/252/0/0/4/252 | Earthquake, Dragon Claw, Swords Dance, Stone Edge', 'Lopunny @ Lopunnite | 72 | Limber | Jolly | 0/252/0/0/4/252 | High Jump Kick, Return, Fake Out, Ice Punch']
    T['PSYCHIC_JACLYN'] = ['Espeon @ Light Clay | 72 | Magic Bounce | Timid | 252/0/0/4/0/252 | Reflect, Light Screen, Psychic, Dazzling Gleam', 'Metagross @ Assault Vest | 72 | Clear Body | Adamant | 252/252/0/0/4/0 | Meteor Mash, Zen Headbutt, Bullet Punch, Earthquake', 'Gengar @ Black Sludge | 72 | Cursed Body | Timid | 0/0/0/252/4/252 | Shadow Ball, Sludge Wave, Focus Blast, Nasty Plot',
                           'Mimikyu @ Life Orb | 72 | Disguise | Jolly | 0/252/0/0/4/252 | Play Rough, Shadow Claw, Shadow Sneak, Swords Dance', 'Slowbro @ Leftovers | 72 | Regenerator | Bold | 252/0/252/0/4/0 | Scald, Psychic, Calm Mind, Slack Off', 'Gardevoir @ Gardevoirite | 73 | Trace | Timid | 0/0/0/252/4/252 | Hyper Voice, Psychic, Focus Blast, Calm Mind']
    T['COOL_COUPLE_RAY_TYRA'] = ['Nidoking @ Life Orb | 73 | Sheer Force | Timid | 0/0/0/252/4/252 | Earth Power, Sludge Wave, Ice Beam, Thunderbolt', 'Nidoqueen @ Black Sludge | 73 | Sheer Force | Modest | 252/0/0/252/4/0 | Earth Power, Sludge Wave, Ice Beam, Flamethrower', 'Whimsicott @ Focus Sash | 73 | Prankster | Timid | 4/0/0/252/0/252 | Tailwind, Moonblast, Helping Hand, Encore',
                                 'Dragonite @ Weakness Policy | 74 | Multiscale | Adamant | 0/252/0/0/4/252 | Dragon Claw, Extreme Speed, Fire Punch, Dragon Dance', 'Tyranitar @ Tyranitarite | 74 | Sand Stream | Adamant | 252/252/0/0/4/0 | Rock Slide, Crunch, Low Kick, Dragon Dance']
    T['YUJI'] = ['Gliscor @ Toxic Orb | 73 | Poison Heal | Impish | 252/0/252/0/4/0 | Earthquake, Knock Off, Toxic, Protect', 'Rotom-Wash @ Leftovers | 73 | Levitate | Bold | 252/0/252/0/4/0 | Hydro Pump, Volt Switch, Will-O-Wisp, Pain Split', 'Bisharp @ Black Glasses | 73 | Defiant | Adamant | 0/252/0/0/4/252 | Knock Off, Iron Head, Sucker Punch, Swords Dance',
                 'Clefable @ Life Orb | 73 | Magic Guard | Calm | 252/0/4/0/252/0 | Moonblast, Flamethrower, Calm Mind, Soft-Boiled', 'Infernape @ Expert Belt | 74 | Blaze | Jolly | 0/252/0/0/4/252 | Close Combat, Flare Blitz, Mach Punch, U-turn', 'Sceptile @ Sceptilite | 74 | Overgrow | Timid | 0/0/0/252/4/252 | Leaf Storm, Dragon Pulse, Focus Blast, Substitute']
    return T
NEW = mons_new()


def mons_old():
    """post-game trainers in the ruins, levels 75 to 78"""
    T = {}
    T['PAUL'] = ['Aerodactyl @ Focus Sash | 75 | Unnerve | Jolly | 0/252/0/0/4/252 | Stealth Rock, Stone Edge, Earthquake, Taunt', 'Excadrill @ Life Orb | 75 | Mold Breaker | Jolly | 0/252/0/0/4/252 | Earthquake, Iron Head, Rock Slide, Swords Dance', 'Gigalith @ Leftovers | 75 | Sand Stream | Adamant | 252/252/0/0/4/0 | Stone Edge, Earthquake, Body Press, Stealth Rock',
                 'Weavile @ Choice Band | 75 | Pressure | Jolly | 0/252/0/0/4/252 | Knock Off, Icicle Crash, Ice Shard, Low Kick', 'Krookodile @ Black Glasses | 76 | Intimidate | Jolly | 0/252/0/0/4/252 | Earthquake, Knock Off, Close Combat, Gunk Shot', 'Sableye @ Sablenite | 76 | Prankster | Calm | 252/0/4/0/252/0 | Foul Play, Will-O-Wisp, Recover, Calm Mind']
    T['PSYCHIC_RODETTE'] = ['Claydol @ Leftovers | 76 | Levitate | Bold | 252/0/252/0/4/0 | Earth Power, Psychic, Rapid Spin, Stealth Rock', 'Froslass @ Focus Sash | 76 | Cursed Body | Timid | 0/0/0/252/4/252 | Spikes, Shadow Ball, Ice Beam, Destiny Bond', 'Sigilyph @ Flame Orb | 76 | Magic Guard | Timid | 252/0/0/4/0/252 | Stored Power, Cosmic Power, Roost, Heat Wave',
                            'Cofagrigus @ Rocky Helmet | 76 | Mummy | Bold | 252/0/252/0/4/0 | Shadow Ball, Will-O-Wisp, Nasty Plot, Body Press', 'Gothitelle @ Choice Scarf | 77 | Shadow Tag | Modest | 0/0/0/252/4/252 | Psychic, Thunderbolt, Shadow Ball, Trick', 'Banette @ Banettite | 77 | Frisk | Adamant | 252/252/0/0/4/0 | Shadow Claw, Knock Off, Destiny Bond, Will-O-Wisp']
    T['MARY'] = ['Ribombee @ Focus Sash | 76 | Shield Dust | Timid | 0/0/0/252/4/252 | Sticky Web, Moonblast, Bug Buzz, Stun Spore', 'Dracovish @ Choice Band | 76 | Strong Jaw | Adamant | 0/252/0/0/4/252 | Fishious Rend, Outrage, Crunch, Psychic Fangs', 'Haxorus @ Life Orb | 76 | Mold Breaker | Adamant | 0/252/0/0/4/252 | Dragon Claw, Earthquake, Close Combat, Dragon Dance',
                 'Vileplume @ Black Sludge | 76 | Effect Spore | Bold | 252/0/252/0/4/0 | Giga Drain, Sludge Bomb, Strength Sap, Sleep Powder', 'Kingambit @ Leftovers | 77 | Defiant | Adamant | 252/252/0/0/4/0 | Kowtow Cleave, Iron Head, Sucker Punch, Swords Dance', 'Manectric @ Manectite | 77 | Lightning Rod | Timid | 0/0/0/252/4/252 | Thunderbolt, Flamethrower, Volt Switch, Overheat']
    T['MICHELLE'] = ['Skeledirge @ Leftovers | 77 | Unaware | Modest | 252/0/0/252/4/0 | Torch Song, Shadow Ball, Slack Off, Will-O-Wisp', 'Baxcalibur @ Loaded Dice | 77 | Thermal Exchange | Adamant | 0/252/0/0/4/252 | Icicle Spear, Dragon Claw, Earthquake, Dragon Dance', 'Meowscarada @ Expert Belt | 77 | Protean | Jolly | 0/252/0/0/4/252 | Flower Trick, Knock Off, Play Rough, U-turn',
                     'Garganacl @ Leftovers | 77 | Purifying Salt | Careful | 252/0/4/0/252/0 | Salt Cure, Recover, Protect, Body Press', 'Dondozo @ Chesto Berry | 77 | Unaware | Impish | 252/4/252/0/0/0 | Wave Crash, Curse, Rest, Body Press', 'Absol @ Absolite | 78 | Super Luck | Jolly | 0/252/0/0/4/252 | Knock Off, Play Rough, Sucker Punch, Swords Dance']
    return T
OLD = mons_old()


def new1(th):
    c = Floor(th, 56, 48, seed=61).start(MV + '_1F', 'MAP_NEW_VICTORY_ROAD_1F', VR, SEC, 'LumaraCity'); c.dry_water = True
    c.blob(28, 40, 9, 4.5)                                                        # way in
    c.tunnel([(21, 40), (12, 38)], 4); c.rect(5, 32, 14, 39); c.blob(9.5, 35.5, 7, 5.8)                      # boulder yard
    c.tunnel([(9, 31), (9, 22)], 4); c.blob(10, 17, 7, 6)                         # west hall
    c.tunnel([(35, 40), (46, 37)], 4); c.blob(47, 35, 6.5, 4.6)                   # east hollow
    c.blob(28, 22, 15, 9, seed=5); c.tunnel([(14, 20), (20, 21)], 4)              # lava hall
    c.blob(47, 18, 6.5, 6, 2, rough=.07); c.rect(43, 17, 50, 24, 2); c.rect(44, 25, 49, 27); c.tunnel([(47, 32), (47, 26)], 3)      # east shelf
    c.rect(23, 5, 33, 10); c.rect(27, 10, 29, 15)                                 # gate hall
    c.blob(28, 22, 13, 7.4, None, 'w'); c.rect(35, 15, 39, 17, None, 'w'); c.rect(41, 13, 44, 23, None, 'f')
    c.rect(27, 13, 29, 32, None, 'f'); c.blob(28, 22, 4.6, 3.4, None, 'f', rough=.05); c.tunnel([(12, 21), (28, 21)], 3, None, 'f')
    c.rock(20, 31, 38, 34); c.rect(25, 28, 32, 30)
    c.blob(46, 35, 3, 1.8, None, 'd'); c.blob(27, 40, 4, 1.8, None, 'd'); c.blob(9, 17, 3, 2.4, None, 'd'); c.blob(47, 18, 3, 2.4, None, 'd')
    c.exit(28, 44, 'MAP_MAGMAW', outside_warp('Magmaw', 'MAP_NEW_VICTORY_ROAD_1F'))
    c.ladder_up(28, 7, 'MAP_NEW_VICTORY_ROAD_2F', 0, wall=False)
    c.ladder_up(47, 15, 'MAP_NEW_VICTORY_ROAD_2F', 2, wall=False)
    c.stairs(46, 47, 24); c.fall(36, 38, 0, 14)
    props(c, ('spike', 24, 5), ('spike2', 32, 5), ('col', 25, 13) if 0 else ('fire', 26, 8), ('fire', 30, 8), ('sign', 31, 38), ('fire', 25, 36), ('fire', 31, 36), ('spike', 13, 12), ('spike2', 5, 13), ('spike2', 51, 31), ('spike', 43, 33), ('spike2', 52, 14), ('spike', 42, 15), ('spike2', 32, 29))
    c.note(31, 38, 'Stone', 'VICTORY ROAD, opened by the MAREA/LEAGUE after HELIX fell.|The fire of MAGMAW tests all who/climb to the LEAGUE.')
    c.switch('VAR_MAP_SCENE_VICTORY_ROAD_1F', (11, 36), (6, 34), [(27, 11), (28, 11), (29, 11)])
    c.boulders((8, 36), (13, 34)); c.rubble((7, 33), (10, 33), (9, 38), (5, 37), (13, 37), (12, 39))
    c.fighter(CTM, 22, 40, 'Samuel', 'COOLTRAINER_SAMUEL', 5, R, 'You made it past the crater?/Then you want what I want!', 'My climb ends at the bottom.', 'See that boulder yard? A boulder/on the plate opens the north gate.', NEW['SAMUEL'])
    c.fighter(CTF, 11, 23, 'Shannon', 'COOLTRAINER_SHANNON', 4, D, "It's a hundred degrees in here./I haven't even warmed up!", 'Okay. Now I am warmed up.', 'HELIX dug half of these tunnels./Now only TRAINERS use them.', NEW['SHANNON'])
    c.fighter(PSY, 47, 34, 'Johan', 'PSYCHIC_JOHAN', 4, L, 'I felt you coming. The mountain/hums when a strong one enters.', 'I did not feel that coming.', 'There used to be another voice in/this rock. It is quiet now.', NEW['PSYCHIC_JOHAN'])
    c.gate('rock', 47, 29); c.plug(47, 29)
    c.ball(30, 29, 'MAX_REVIVE', 'FLAG_ITEM_NEW_VICTORY_1'); c.ball(49, 20, 'FULL_RESTORE', 'FLAG_ITEM_NEW_VICTORY_2')
    c.secret(5, 16, 'NUGGET', 'CELADON_CITY_GAME_CORNER_COINS_12'); c.nook(51, 36, 'MAX_ELIXIR', 'FLAG_HIDE_SILPH_CO_8F_IRON')
    scatter(c, 'ruby', (23, 8), (33, 9), (4, 18), (15, 15), (43, 36), (51, 19), (44, 21), (21, 43), (34, 42), (14, 31))
    c.heap(26, keep=[(x, y) for x in range(4, 16) for y in range(31, 41)] + [(x, y) for x in range(26, 31) for y in range(9, 31)]); c.top(TOPS_E, 40); c.speckle([CRATER] + PEB, 20)
    return c


def new2(th):
    c = Floor(th, 60, 48, seed=67).start(MV + '_2F', 'MAP_NEW_VICTORY_ROAD_2F', VR, SEC, MV + '_1F'); c.dry_water = True
    c.blob(29, 40, 8, 4)                                                          # arrival
    c.tunnel([(22, 40), (11, 36)], 4); c.blob(10, 33, 6.5, 6)                     # south-west camp
    c.tunnel([(9, 28), (9, 19)], 3); c.blob(10, 15, 7, 6)                         # west shore
    c.blob(29, 22, 16, 9.5, seed=3); c.tunnel([(14, 17), (18, 19)], 4)            # the spring
    c.rect(21, 5, 37, 12); c.blob(29, 9, 9, 4.4)                                  # north shore
    c.tunnel([(36, 40), (47, 37)], 4); c.blob(48, 36, 7, 5)                       # lava garden
    c.blob(49, 17, 7.5, 7.5, 2, rough=.06); c.rect(44, 17, 54, 26, 2); c.rect(45, 27, 53, 30); c.tunnel([(49, 32), (49, 28)], 4)     # high ledge
    c.blob(29, 20, 14, 9.5, None, 's', rough=.10); c.rect(25, 8, 33, 13, None, 's'); c.rock(18, 12, 23, 13); c.rock(35, 12, 40, 14)
    c.blob(28, 21.5, 4, 3, None, 'f', rough=.04); c.rect(20, 5, 24, 11, None, 'f'); c.rect(34, 5, 38, 11, None, 'f'); c.rect(20, 5, 38, 8, None, 'f'); c.rect(14, 28, 44, 31, None, 'f')
    c.rock(15, 31, 43, 35); c.rect(12, 17, 16, 21, None, 'f'); c.rock(15, 4, 19, 13)
    c.blob(51, 37, 4, 2.4, None, 'w'); c.blob(10, 33, 3, 2, None, 'd'); c.blob(9, 14, 3, 2, None, 'd'); c.blob(49, 17, 3.4, 2.6, None, 'd'); c.blob(28, 40, 3, 1.6, None, 'd')
    c.ladder_down(29, 41, 'MAP_NEW_VICTORY_ROAD_1F', 1); c.ladder_up(29, 6, 'MAP_NEW_VICTORY_ROAD_3F', 0, wall=False); c.ladder_down(51, 13, 'MAP_NEW_VICTORY_ROAD_1F', 2)
    c.stairs(48, 50, 26)
    props(c, ('spike', 23, 37), ('spike2', 35, 37), ('fire', 26, 5), ('fire', 32, 5), ('spike2', 6, 11), ('spike', 14, 10), ('spike', 44, 13), ('spike2', 54, 12), ('spike', 45, 34), ('spike', 21, 7), ('spike2', 37, 7), ('col', 26, 20), ('colb', 30, 20), ('sign', 28, 20), ('stump', 6, 30))
    c.note(28, 20, 'Islet', 'Words are cut into the stone:|“Fire below and fire above. Here/the sea keeps one promise cool.”')
    c.note(31, 38, 'Hint', 'WARM SPRING. Safe to swim./The LEAGUE is on the far shore.') ; c.put(31, 38, 'sign')
    c.fighter(BIRD, 10, 20, 'Perry', 'BIRD_KEEPER_PERRY', 4, D, 'My birds love the hot air here!/Up, up, up they go!', 'And down they come.', 'Cross the spring to the north./You need a POKéMON that can SURF.', NEW['BIRD_KEEPER_PERRY'])
    c.fighter(CTF, 23, 29, 'Caroline', 'COOLTRAINER_CAROLINE', 5, R, 'A warm spring inside a volcano!/Swim with me, or fight me!', 'All washed up…', 'The water here never boils. The/old people thank LUGIA for that.', NEW['CAROLINE'])
    c.fighter(CTM, 48, 21, 'Rolando', 'COOLTRAINER_ROLANDO', 5, D, 'From up here I saw every step/you took. I am ready for you!', 'You saw right through me.', 'The ladder behind me goes down to/a shelf with something good on it.', NEW['ROLANDO'])
    c.gate('rock', 9, 25); c.plug(9, 25); c.gate('rock', 49, 32); c.plug(49, 32)
    c.ball(28, 22, 'SPLASH_PLATE', 'FLAG_ITEM_NEW_VICTORY_3'); c.ball(46, 12, 'RARE_CANDY', 'FLAG_HIDE_VICTORY_ROAD_1F_RARE_CANDY')
    c.ball(7, 13, 'PP_MAX', 'FLAG_HIDE_VICTORY_ROAD_2F_GUARD_SPEC')
    c.nook(6, 35, 'FULL_HEAL', 'FLAG_HIDE_POKEMON_TOWER_5F_CLEANSE_TAG'); c.nook(23, 9, 'BIG_PEARL', 'FLAG_HIDE_ROUTE11_AWAKENING'); c.nook(39, 29, 'FIRE_STONE', 'FLAG_HIDE_ROUTE11_GREAT_BALL')
    scatter(c, 'gem', (22, 10), (36, 10), (24, 6), (5, 17), (13, 12), (27, 23), (15, 29), (41, 28), (4, 33), (14, 34)); scatter(c, 'ruby', (44, 36), (47, 40), (53, 34), (45, 19), (53, 20), (34, 42), (23, 42))
    c.heap(24, keep=[(x, y) for x in range(26, 33) for y in range(4, 9)]); c.top(TOPS_E, 40); c.speckle([CRATER] + PEB, 20)
    return c


def new3(th):
    c = Floor(th, 60, 54, seed=71).start(MV + '_3F', 'MAP_NEW_VICTORY_ROAD_3F', VR, SEC, MV + '_2F'); c.dry_water = True
    c.blob(9, 44, 6, 4.5); c.tunnel([(13, 44), (22, 45)], 4); c.rect(21, 39, 34, 47); c.blob(27.5, 43, 9.6, 6.4)            # arrival, lower yard (first plate)
    c.tunnel([(8, 41), (8, 32)], 3); c.blob(9, 27, 6.5, 6)                                     # west cave
    c.blob(34, 26, 17, 9, seed=9)                                                               # lava sea
    c.rect(26, 33, 29, 39)                                                                      # gate one
    c.tunnel([(48, 28), (53, 34)], 4); c.rect(44, 36, 55, 45); c.blob(49.5, 40.5, 8, 6.6)                                   # east yard (second plate)
    c.blob(10, 11, 7, 6, 2, rough=.07); c.rect(6, 11, 14, 19, 2); c.tunnel([(10, 24), (10, 20)], 4)   # west balcony
    c.blob(34, 26, 15.5, 7.6, None, 'w'); c.rect(20, 29, 25, 32, None, 'w'); c.rect(18, 26, 50, 28, None, 'f'); c.rect(26, 26, 29, 36, None, 'f')
    c.rock(30, 33, 34, 37); c.rect(26, 33, 29, 39, None, 'f')
    c.rect(20, 5, 44, 14, 1, 'm'); c.rock(18, 15, 46, 17); c.rect(31, 13, 33, 27, None, 'f'); c.rect(31, 15, 33, 18)      # last hall
    c.rect(24, 4, 40, 6, 1, 'm')
    c.blob(9, 44, 3, 1.8, None, 'd'); c.blob(9, 27, 3, 2.4, None, 'd'); c.blob(10, 11, 3, 2.2, None, 'd')
    c.extra[1:4, 18:47] = -1
    c.ladder_down(8, 45, 'MAP_NEW_VICTORY_ROAD_2F', 1)
    c.stairs(9, 11, 19); c.fall(24, 25, 0, 16) if 0 else None
    c._heights(); top = next(y for y in range(2, 9) if c.at(32, y) != '#')
    c.mouth(32, top - 1); c.warp(32, top - 1, 'MAP_MAREA_LEAGUE_PLAZA', 0)
    for x in (23, 41): c.put(x, 5, 'col'); c.put(x, 10, 'col')
    for x in (27, 37): c.put(x, 5, 'col'); c.put(x, 10, 'col')
    for x in (30, 34): c.put(x, 5, 'fire')
    c.put(31, 5, 'carpet', False)
    for x in (25, 39): c.put(x, 6, 'fire')
    c.switch('VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER1', (31, 42), (23, 46), [(26, 35), (27, 35), (28, 35), (29, 35)])
    c.boulders((25, 41), (32, 45), (28, 44)); c.rubble((22, 42), (25, 47), (30, 40), (33, 41), (21, 47), (27, 47))
    c.switch('VAR_MAP_SCENE_VICTORY_ROAD_2F_BOULDER2', (48, 40), (54, 44), [(31, 16), (32, 16), (33, 16)])
    c.boulders((50, 38), (46, 42), (51, 43)); c.rubble((53, 40), (48, 44), (45, 37), (55, 42), (52, 45), (50, 41))
    props(c, ('spike', 5, 43), ('spike2', 11, 41), ('spike', 14, 22), ('spike2', 5, 23), ('spike2', 5, 7), ('spike', 15, 7), ('spike2', 48, 27), ('sign', 24, 39))
    c.note(24, 39, 'Hint', 'One stone opens the way in./One stone opens the way up.')
    c.fighter(CTM, 9, 34, 'Owen', 'COOLTRAINER_OWEN', 4, U, 'The sun never shines in here. So/I brought my own!', 'Lights out.', 'My CHARIZARD melted my lunch. It/said sorry. I think.', NEW['OWEN']) if 0 else c.fighter(CTM, 9, 25, 'Owen', 'COOLTRAINER_OWEN', 4, D, 'The sun never shines in here. So/I brought my own!', 'Lights out.', 'There is a balcony up the stairs./Best view of the lava sea.', NEW['OWEN'])
    c.fighter(CTF, 40, 27, 'Brooke', 'COOLTRAINER_BROOKE', 5, L, 'Mind the edge! Lava on the left,/lava on the right!', 'I am the one who fell.', 'I lost to HANK three times. His/sandstorm gets in everything.', NEW['BROOKE'])
    c.fighter(CHAN, 46, 36, 'Jaclyn', 'PSYCHIC_JACLYN', 4, R, 'I dreamed of this battle. You had/the same shoes on.', 'In my dream, I won.', 'LUCIEN of the ELITE FOUR taught me/to read dreams. He is kind, for/somebody so pale.', NEW['PSYCHIC_JACLYN'])
    c.couple((CTM, 31, 10, 'Ray'), (CTF, 32, 10, 'Tyra'), 'COOL_COUPLE_RAY_TYRA', D,
             ('RAY: Two of us, one last hall!', 'TYRA: Nobody gets by us both!'), ('RAY: We needed a third…', 'TYRA: You split us up!'),
             ('RAY: Go on. KAIRI is waiting. She/never skips a challenger.', 'TYRA: We met on this road. Good/memories. Mostly lava.'),
             ('RAY: We fight as a pair. Bring at/least two POKéMON.', 'TYRA: You need two POKéMON to/face us!'), NEW['COOL_COUPLE_RAY_TYRA'])
    c.fighter(CTM, 10, 15, 'Yuji', 'COOLTRAINER_YUJI', 4, D, 'I beat this whole road. I just/like the view too much to leave.', 'Now you have the best view.', 'Three times I stood at the door of/the LEAGUE. Three times I turned/around. Do not be like me.', NEW['YUJI'])
    c.ball(10, 8, 'CHOICE_BAND', 'FLAG_ITEM_NEW_VICTORY_4'); c.ball(5, 27, 'MAX_POTION', 'FLAG_HIDE_VICTORY_ROAD_2F_FULL_HEAL'); c.ball(55, 37, 'FULL_RESTORE', 'FLAG_HIDE_VICTORY_ROAD_3F_MAX_REVIVE')
    c.nook(13, 11, 'STAR_PIECE', 'FLAG_HIDE_VIRIDIAN_CITY_POTION'); c.nook(12, 46, 'MAX_REVIVE', 'FLAG_HIDE_POKEMON_MANSION_2F_HP_UP'); c.nook(43, 13, 'BIG_NUGGET', 'FLAG_HIDE_POKEMON_MANSION_2F_ZINC')
    scatter(c, 'ruby', (14, 46), (5, 29), (13, 28), (6, 14), (14, 13), (22, 28), (49, 29), (55, 35), (43, 45), (34, 47), (5, 46))
    yards = [(x, y) for x in range(19, 37) for y in range(37, 49)] + [(x, y) for x in range(42, 58) for y in range(34, 47)]
    c.heap(20, keep=yards + [(x, y) for x in range(25, 35) for y in range(12, 38)]); c.top(TOPS_E, 40); c.speckle([CRATER] + PEB, 18)
    return c


OPTS = dict(new1={}, new2=dict(gates=[]), new3=dict(opens=[(22, 45), (52, 36)]))


# =============================================================================================== Old Victory Road
OV = 'OldVictoryRoad'; OLDSEC = 'MAPSEC_INDIGO_PLATEAU'; OLDMUS = 'MUS_RG_POKE_TOWER'
WALL = ((176, 132, 116), (148, 104, 96), (108, 72, 76), (60, 44, 56)); TRIM = ((236, 228, 206), (204, 194, 172), (146, 134, 128), art.INK)
LAMP = ((150, 146, 140), (108, 104, 108))


def old_theme(name='CaveVOld'):
    """dusty blue-grey rock and what is left of the first League"""
    def rock(c): v = lum(c); return (v * .66 + 12, v * .71 + 13, v * .79 + 20)
    def floor(c): v = lum(c); return (v * .92 + 6, v * .86 + 4, v * .80 + 4)
    def dark(c): return tuple(v * .52 for v in rock(c))
    th = ember(name, [0, 2, 3, 5], rock, floor, None, dark, ((112, 120, 136), (80, 88, 108), (224, 224, 224), (176, 180, 190)))
    th.cracks = .30; M = art.MARBLE; th.slab = (art.INK, M[1])
    p = th.prop
    p('plate', art.slabs(M, 4), None); p('markplate', footplate((M[1], M[2], M[0]), ((255, 248, 200), (240, 176, 72), (168, 104, 56))), None); p('col', art.column(M, 48, band=art.GOLD), None); p('col2', art.column(M, 48), None); p('colb', art.column(M, 32, True, seed=1), None); p('colc', art.column(M, 32, True, seed=6), None); p('stump', art.stump(M), None); p('fallen', art.fallen(M), None)
    p('rub0', art.debris(M, 1), None); p('rub1', art.debris(M, 3, 5), None); p('rubw', art.debris(M, 4, 9, 32), None)
    p('flag', art.banner(), None); p('flagt', art.banner(torn=True), None); p('box', art.crate(), None); p('fence', art.barrier(), None); p('lamp', art.lantern(), None); p('lampx', art.lantern(False), None); p('sign', plaque(M), None); p('fire', brazier(M), None)
    st = grab_map('INDIGO_PLATEAU_EXTERIOR', 8, 6, 8, 7, (1, 8, 0xd, 0)); gr = lambda c: tuple(v * k for v, k in zip((lum(c),) * 3, (1.06, 1.0, .94)))
    p('statue', recolour(st, gr), None)
    b = recolour(st, gr); q = b.load(); r = art.random.Random(4)
    for x in range(16):
        for y in range(14 + int(3 * abs(((x * 5) % 7) / 3 - 1))): q[x, y] = (0, 0, 0, 0)
    p('statub', b, None)
    for k, (shape, col) in enumerate((('box', (176, 120, 72)), ('oct', (88, 128, 168)), ('dia', (120, 128, 72)), ('round', (128, 88, 144)))): p('mark%d' % (k + 1), art.lines(5, 5, col, shape, .24, k + 1), None)
    for n, a in (('carpet4', (3, 4, 8)), ('carpet6', (3, 6, 9)), ('carpet8', (3, 8, 10)), ('carpet5', (3, 5, 3))): p(n, art.carpet(a[0], a[1], torn=True, seed=a[2]), None)
    p('carpet4f', th.props['carpet4'].transpose(Image.ROTATE_180), None)
    p('bridge_va', art.bridge_v(6, M, stop=(0, 46)), None); p('bridge_vb', art.bridge_v(3, M, stop=(12, 48)), None); p('bridge_h9', art.bridge_h(9, M), None); p('bridge_h7', art.bridge_h(7, M), None); p('bridge_v8', art.bridge_v(11, M), None); p('gate', gatebars(M), None); p('bridge_ha', art.bridge_h(4, M, stop=(0, 52)), None)
    F = (0x228, 0x229, 0x22a, 0x202, 0x203); p('server', grab_map('AQUA_HIDEOUT_B2F', 7, 11, 9, 12, F).crop((0, 0, 48, 32)), None); p('tank0', recolour(grab_map('AQUA_HIDEOUT_B1F', 24, 18, 24, 19, F), lambda c: [v * .45 + 20 for v in (lum(c),) * 3] if c[2] > c[0] + 24 else c), None)
    p('facade', facade(), None)
    crystals(th, 'gem', (0x31e, 0x31f), lambda r, g, b: b > r + 24 or b > 200 and g > 150)
    spring(th, ((40, 72, 112), (56, 96, 144), (88, 136, 184), (176, 208, 232)))
    return th


def facade():
    """front of the first League building, half fallen, 11 x 6 cells; the door is the middle cell of the lowest row"""
    im = grab_map('INDIGO_PLATEAU_EXTERIOR', 6, 1, 16, 6, (1, 8, 0xd)); q = im.load()
    for y in range(im.height):                                                  # no trees, no grass
        for x in range(im.width):
            r, g, b, a = q[x, y]
            if a and g > r + 16 and g > b + 4 and max(r, b) < 200: q[x, y] = (*WALL[2 if (x // 4 + y // 4) % 2 else 1], 255)
    def f(c):
        r, g, b = c
        if r > b + 60: return tuple(int(p * .30 + w * .70) for p, w in zip(c, (144, 100, 94)))
        if b > r + 40: return (52, 48, 64)
        v = lum(c); return (v * .92 + 4, v * .88 + 4, v * .84 + 8)
    im = recolour(im, f); d = ImageDraw.Draw(im); d.rectangle((81, 80, 94, 95), fill=(24, 20, 32, 255)); d.rectangle((83, 76, 92, 80), fill=(24, 20, 32, 255))
    for k, (x, y) in enumerate(((8, 6), (30, 20), (58, 10), (104, 16), (140, 4), (160, 24))): im.alpha_composite(art.crack(16, 30, 50 + k, (64, 58, 70), (216, 210, 200)), (x, y))
    for cx, cy, rx, ry in ((38, 40, 11, 8), (126, 30, 14, 10)): 
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=(36, 32, 44, 255), outline=(150, 142, 140, 255)); d.line((cx - rx + 3, cy, cx - 2, cy + 3), fill=(120, 84, 64, 255)); d.line((cx + 2, cy - 3, cx + rx - 3, cy + 1), fill=(120, 84, 64, 255))
    im = art.crumble(im, 7, 9); half = im.crop((0, 0, 72, im.height)).transpose(Image.FLIP_LEFT_RIGHT); im.paste(half, (im.width - 72, 0)); return im      # wings are mirror images: saves tiles


def ruinwall(c, x0, x1, y, seed=1, lamp=True, flags_=(), whole=False, flip=False):
    """what is left of a League wall, three rows, y = the lowest; flags_ = cells with a banner"""
    n = 'wall%d_%d' % (x1 - x0 + 1, seed)
    im = art.hallwall(x1 - x0 + 1, WALL, TRIM, LAMP if lamp else None)
    r = art.random.Random(seed)
    for k in range((x1 - x0 + 1) // 3): im.alpha_composite(art.crack(16, 26, seed * 10 + k, (60, 44, 56), (196, 152, 132)), (r.randint(0, x1 - x0) * 16, 12))
    for f in flags_: im.alpha_composite(art.banner(torn=((f - x0) // 2 + seed) % 2 == 0), ((f - x0) * 16, 8))
    im = im if whole else art.crumble(im, seed)
    if flip: n += 'f'; im = im.transpose(Image.FLIP_LEFT_RIGHT)                       # the same tiles, mirrored
    c.th.prop(n, im, None); c.put(x0, y - 2, n)


def old1(th):
    c = Floor(th, 58, 52, seed=83).start(OV + '_1F', 'MAP_OLD_VICTORY_ROAD_1F', OLDMUS, OLDSEC, MV + '_3F')
    c.rect(20, 9, 38, 45, 1, 'f'); c.blob(29, 44, 11, 4); c.rect(21, 34, 37, 44, 1, 'm'); c.rect(21, 9, 37, 22, 1, 'm')        # the grand approach
    c.tunnel([(20, 41), (10, 40)], 4); c.blob(10, 37, 6.5, 5.5)                      # worker camp
    c.tunnel([(9, 32), (9, 26)], 3); c.blob(9, 21, 6.5, 6, 2, rough=.07); c.rect(6, 22, 12, 28, 2)   # west stair hall
    c.tunnel([(38, 41), (47, 40)], 4); c.blob(48, 38, 7, 5.5)                        # sunken chamber
    c.tunnel([(49, 34), (49, 26)], 3); c.blob(48, 20, 7, 6.5); c.tunnel([(42, 18), (38, 18)], 3)     # back way (rock smash) to the north side
    c.chasm(29, 28, 13, 5.6)
    c.blob(49, 39, 4, 2.4, None, 's'); c.blob(10, 37, 3, 2, None, 'd'); c.blob(48, 20, 3, 2.4, None, 'd'); c.blob(9, 21, 3, 2.2, None, 'd')
    c.extra[4:8, 18:41] = -1
    c.exit(29, 47, 'MAP_LUMARA_CITY', outside_warp('LumaraCity', 'MAP_OLD_VICTORY_ROAD_1F'))
    c.ladder_up(9, 18, 'MAP_OLD_VICTORY_ROAD_2F', 0, wall=False); c.ladder_up(35, 11, 'MAP_OLD_VICTORY_ROAD_2F', 1, wall=False)
    c.stairs(8, 10, 28)
    ruinwall(c, 21, 37, 8, 2, flags_=(23, 27, 31, 35))
    c.put(28, 35, 'carpet8', False); c.put(28, 10, 'carpet6', False); c.put(28, 16, 'carpet5', False)
    c.bridge(28, 20, 'bridge_va'); c.bridge(28, 32, 'bridge_vb')
    props(c, ('col', 25, 34), ('colb', 33, 35), ('col2', 25, 39), ('col', 33, 39), ('statue', 26, 12), ('statub', 32, 12), ('col', 23, 10), ('colc', 23, 15), ('stump', 33, 17), ('fallen', 32, 20), ('colb', 25, 19),
          ('rub0', 27, 9), ('rub1', 28, 9), ('rubw', 29, 9), ('rub0', 31, 9), ('rubw', 28, 10), ('rub1', 30, 10), ('rub1', 24, 37), ('rubw', 34, 42), ('rub0', 22, 35), ('rub0', 36, 14), ('rub1', 24, 21),
          ('fence', 25, 45), ('fence', 32, 45), ('lamp', 27, 45), ('box', 6, 35), ('box', 7, 35), ('box', 6, 36), ('lamp', 12, 36), ('fence', 9, 41), ('lampx', 8, 34), ('box', 14, 38), ('col2', 46, 33), ('colb', 52, 35), ('fallen', 45, 42), ('stump', 53, 36), ('stump', 44, 18), ('colc', 52, 17), ('sign', 31, 36), ('rub0', 4, 20), ('stump', 13, 19))
    c.note(31, 36, 'Plaque', 'MAREA LEAGUE, FIRST HALL.|“Whoever walks this carpet walks/it alone.”/Half of the letters are gone.')
    c.note(30, 10, 'Rubble', 'The great north door is buried./No way through here.', (28, 10), (29, 10))
    c.note(26, 13, 'Statue', 'WINNERS OF THE OLD LEAGUE:/OSCAR KEEF. The rest is dust.')
    c.note(32, 13, 'StatueBroken', 'Only the paws are left. The name/plate says: KAIRI MARLOWE.')
    c.person('OBJ_EVENT_GFX_WORKER_M', 11, 38, 'Digger', 'Boss lets me keep the lamps lit./Three more floors like this one,/if they have not fallen in.|Watch the bridges. The old ones/are only half there.', L)
    c.fighter(CTM, 48, 24, 'Paul', 'COOLTRAINER_PAUL', 4, D, 'I came for treasure. You came for/trouble. Deal!', 'Trouble wins.', 'Somebody else is in here. Lab/boots. Fresh tracks, going up.', OLD['PAUL'])
    c.gate('rock', 49, 31); c.plug(49, 31)
    c.ball(49, 38, 'DUSK_STONE', 'FLAG_ITEM_OLD_VICTORY_1') if 0 else None
    c.ball(52, 20, 'RELIC_CROWN', 'FLAG_ITEM_OLD_VICTORY_1'); c.ball(6, 34, 'MAX_POTION', 'FLAG_HIDE_VICTORY_ROAD_1F_TM02') if 0 else c.ball(8, 36, 'MAX_POTION', 'FLAG_HIDE_VICTORY_ROAD_1F_TM02')
    c.secret(24, 12, 'RELIC_GOLD', 'VIRIDIAN_CITY_GYM_MACHO_BRACE'); c.secret(5, 23, 'MAX_ETHER', 'INDIGO_1') if 0 else None
    scatter(c, 'gem', (43, 37), (53, 41), (45, 25), (52, 23), (5, 25), (14, 23), (47, 15))
    c.heap(26, keep=[(x, y) for x in range(27, 32) for y in range(33, 48)] + [(x, y) for x in range(39, 43) for y in range(16, 21)]); c.top([0x2cf, 0x2cf, 0x2df], 40); c.speckle([CRATER] + PEB, 20)
    return c
OPTS.update(old1={})


def chamber(c, x, y, mark, seed, flags_=(), flip=False):
    """one of the four old Elite Four rooms: marble 9 x 9 cells with field lines, a broken wall behind; (x, y) = top left floor cell"""
    c.rect(x, y, x + 8, y + 8, 1, 'm'); ruinwall(c, x, x + 8, y - 1, seed, flags_=flags_, flip=flip); c.put(x + 2, y + 2, 'mark%d' % mark, False)


def old2(th):
    c = Floor(th, 64, 54, seed=89).start(OV + '_2F', 'MAP_OLD_VICTORY_ROAD_2F', OLDMUS, OLDSEC, OV + '_1F')
    c.blob(10, 44, 6.5, 5); c.tunnel([(14, 44), (24, 43)], 4)                         # arrival from the west stair hall
    c.blob(32, 27, 12, 10); c.rect(29, 34, 34, 42); c.tunnel([(24, 43), (32, 43)], 4)   # round hall round the pit
    chamber(c, 9, 27, 1, 11, (11, 15)); c.tunnel([(18, 32), (24, 34), (31, 36)], 3)      # first room (west)
    c.tunnel([(9, 32), (5, 32), (5, 14), (13, 14)], 3); chamber(c, 13, 9, 2, 11, (15, 19), True); c.tunnel([(17, 18), (17, 20), (25, 20)], 3)       # second room (north-west)
    chamber(c, 42, 9, 3, 11, (44, 48)); c.tunnel([(46, 18), (46, 20), (39, 20)], 3)      # third room (north-east)
    chamber(c, 46, 27, 4, 11, (48, 52), True); c.tunnel([(46, 32), (40, 34), (33, 36)], 3); c.tunnel([(54, 32), (59, 32), (59, 14), (50, 14)], 3)   # fourth room (east)
    c.chasm(32, 27, 12.4, 6.6)
    c.tunnel([(34, 43), (46, 45)], 4); c.blob(51, 45, 7, 4.8)                          # south-east cellar
    c.blob(32, 10, 7, 5, 2, rough=.06); c.rect(29, 9, 35, 16, 2)                       # ledge above the round hall
    for b in ((10, 44, 3, 2), (51, 45, 3, 2), (32, 10, 2.6, 1.8)): c.blob(*b, None, 'd')
    c.ladder_down(8, 42, 'MAP_OLD_VICTORY_ROAD_1F', 1); c.ladder_down(53, 43, 'MAP_OLD_VICTORY_ROAD_1F', 2)
    c.ladder_up(32, 9, 'MAP_OLD_VICTORY_ROAD_3F', 0, wall=False); c.stairs(31, 33, 16)
    c.bridge(31, 32, 'bridge_vb')
    props(c, ('col', 9, 27), ('colb', 17, 28), ('stump', 9, 35), ('rubw', 15, 35), ('col2', 13, 9), ('colc', 21, 10), ('fallen', 18, 16), ('rub0', 13, 16), ('colb', 42, 10), ('col', 50, 9), ('rub1', 42, 15), ('rubw', 48, 17), ('col', 46, 27), ('col', 54, 27), ('stump', 54, 35), ('rub0', 53, 35),
          ('statue', 29, 38), ('statub', 34, 38), ('fence', 29, 34), ('flagt', 27, 5) if 0 else ('lampx', 34, 34), ('box', 56, 45), ('box', 56, 46), ('box', 55, 47), ('server', 48, 42), ('tank0', 52, 41) if 0 else ('tank0', 47, 45), ('sign', 13, 41), ('stump', 6, 47), ('rub0', 27, 12), ('rub1', 37, 11), ('col2', 28, 9), ('colc', 36, 8))
    c.note(13, 41, 'Sign', 'TO THE FOUR ROOMS. An old rule is/cut below:|“One loss, and you start again./No tears on the marble.”')
    c.note(48, 43, 'Machine', 'A HELIX machine, still warm./Somebody carried it down here not/long ago.', (49, 43), (50, 43))
    c.note(47, 46, 'Tank', 'An empty tank. The label reads:/G-3. The glass broke from inside.')
    c.note(29, 39, 'Statue', 'A stone guard. Dust covers it, but/not the floor. Someone swept.')
    c.fighter(CHAN, 13, 33, 'Rodette', 'PSYCHIC_RODETTE', 4, D, 'Shh. The old ELITE FOUR still/battle here. Can you hear them?', 'They are clapping for you.', 'One voice does not belong here. It/sounds like metal. It counts.', OLD['PSYCHIC_RODETTE'])
    c.fighter(CTF, 46, 15, 'Mary', 'COOLTRAINER_MARY', 4, D, 'This was the third room. My mom/lost here. I will not!', 'Runs in the family.', 'Some people in lab coats ran past/me. They dropped a lot of boxes.', OLD['MARY'])
    c.gate('boulder', 5, 24); c.plug(5, 24); c.gate('rock', 59, 24); c.plug(59, 24)
    c.ball(52, 29, 'REAPER_CLOTH', 'FLAG_ITEM_OLD_VICTORY_2'); c.ball(15, 11, 'MAX_ELIXIR', 'FLAG_HIDE_VICTORY_ROAD_2F_TM07'); c.ball(36, 14, 'ESCAPE_ROPE', 'FLAG_HIDE_VICTORY_ROAD_2F_TM37') if 0 else None
    c.nook(20, 12, 'RELIC_VASE', 'FLAG_HIDE_ROCK_TUNNEL_1F_ESCAPE_ROPE')
    scatter(c, 'gem', (5, 44), (14, 47), (5, 19), (58, 18), (28, 13), (37, 13), (45, 47), (25, 36), (39, 36))
    c.heap(26, keep=[(x, y) for x in range(29, 36) for y in range(33, 45)]); c.top([0x2cf, 0x2cf, 0x2df], 40); c.speckle([CRATER] + PEB, 18)
    return c


def old3(th):
    c = Floor(th, 58, 54, seed=97).start(OV + '_3F', 'MAP_OLD_VICTORY_ROAD_3F', OLDMUS, OLDSEC, OV + '_2F')
    c.blob(9, 42, 6, 5); c.tunnel([(13, 42), (24, 42)], 4); c.blob(29, 41, 11, 5.4)       # arrival, foot of the grand stairs
    c.rect(24, 36, 34, 42, 1, 'm'); c.tunnel([(38, 41), (44, 43)], 4); c.blob(48, 44, 8, 5.6)   # east landing with the plate
    c.rect(8, 9, 50, 23); c.blob(29, 16, 23, 9); c.rect(15, 9, 43, 22, 1, 'm')            # the court of the old League
    c.chasm(29, 29, 25, 5.6); c.rect(14, 35, 40, 35, 1, 'f'); c.rock(41, 34, 55, 38); c.rect(46, 34, 48, 40)
    c.blob(10, 15, 4.4, 7.6, None, 's'); c.rect(8, 9, 12, 20, None, 's'); c.rock(1, 8, 6, 11); c.rock(1, 18, 6, 24); c.rect(3, 12, 6, 17); c.rock(8, 21, 13, 24)
    c.blob(9, 42, 3, 2, None, 'd'); c.blob(49, 45, 3, 1.8, None, 'd'); c.blob(48, 15, 2.6, 2.4, None, 'd')
    c.extra[1:8, 16:43] = -1
    c.ladder_down(8, 40, 'MAP_OLD_VICTORY_ROAD_2F', 2)
    c.bridge(28, 32, 'bridge_vb'); c.bridge(28, 21, 'bridge_va'); c.bridge(46, 24, 'bridge_v8')
    c.warp(29, 8, 'MAP_OLD_VICTORY_ROAD_CHAMPION', 0); c.put(24, 3, 'facade', solid=lambda i, j: not (i == 5 and j == 5), attr=0x60)
    c.put(28, 9, 'carpet4', False); c.put(28, 13, 'carpet4f', False); c.put(28, 17, 'carpet4', False); c.put(28, 36, 'carpet4f', False)
    ruinwall(c, 15, 23, 8, 21, flags_=(17, 21)); ruinwall(c, 35, 43, 8, 21, flags_=(37, 41), flip=True)
    props(c, ('statue', 26, 10), ('statue', 32, 10), ('statub', 26, 14), ('statue', 32, 14), ('statue', 26, 18), ('statub', 32, 18), ('col', 17, 9), ('col', 22, 9), ('colb', 36, 10), ('col', 41, 9), ('col2', 17, 15), ('fallen', 20, 17), ('colc', 23, 13), ('stump', 36, 17), ('col', 41, 15), ('fallen', 37, 20),
          ('rubw', 19, 11), ('rub0', 24, 20), ('rub1', 30, 19), ('rubw', 38, 13), ('rub0', 34, 12), ('rub1', 16, 20), ('col', 24, 36), ('col2', 34, 36), ('colb', 24, 41), ('fence', 25, 35) if 0 else ('rub0', 32, 40), ('box', 48, 11), ('box', 49, 11), ('server', 45, 10), ('tank0', 50, 12), ('lamp', 47, 13), ('sign', 45, 41), ('stump', 6, 45))
    c.switch('VAR_MAP_SCENE_VICTORY_ROAD_3F', (50, 43), (43, 45), [(46, 36), (47, 36), (48, 36)])
    c.boulders((52, 45), (46, 47), (44, 42)); c.rubble((47, 44), (51, 41), (49, 47), (54, 43), (45, 44))
    c.note(45, 41, 'Hint', 'BRIDGE GATE. Weight on the plate/lifts the bars.|Under it, scratched in: “Gate is/for keeping something IN.”')
    c.note(26, 11, 'Row', 'A row of stone guards. They all/look at the door, not at you.'); c.note(32, 11, 'Row2', 'The dust on this one is wiped off.')
    c.note(45, 11, 'Machine', 'HELIX field set. The screen says:/G-649 SIGNAL: STRONG. DISTANCE: 0.', (46, 11), (47, 11))
    c.fighter(CTF, 38, 16, 'Michelle', 'COOLTRAINER_MICHELLE', 4, L, 'I guard this court now. Beat me/or go home. That door is no joke.', 'Then you go in. Not me.', 'They carried it in there. Purple,/like a beetle made of steel.|It looked at me. It looked sad.', OLD['MICHELLE'])
    c.ball(4, 14, 'MASTER_BALL', 'FLAG_ITEM_OLD_VICTORY_3') if 0 else c.ball(4, 14, 'METAL_COAT', 'FLAG_ITEM_OLD_VICTORY_3'); c.ball(49, 20, 'FULL_RESTORE', 'FLAG_HIDE_VICTORY_ROAD_2F_TM37'); c.ball(35, 40, 'MAX_REVIVE', 'FLAG_HIDE_VICTORY_ROAD_3F_TM50')
    c.nook(42, 21, 'RELIC_STATUE', 'FLAG_HIDE_ROUTE9_BURN_HEAL')
    scatter(c, 'gem', (4, 16), (51, 17), (46, 19), (5, 40), (13, 45), (21, 44), (38, 39), (54, 47), (14, 11))
    yard = [(x, y) for x in range(40, 57) for y in range(38, 51)]
    c.heap(24, keep=yard + [(x, y) for x in range(27, 32) for y in range(8, 24)] + [(x, y) for x in range(45, 50) for y in range(20, 42)]); c.top([0x2cf, 0x2cf, 0x2df], 40); c.speckle([CRATER] + PEB, 16)
    return c
OPTS.update(old2={}, old3=dict(opens=[(41, 43)]))


# =============================================================================================== rooms drawn as one picture
class Room:
    """map data and checks for a Hall"""
    def __init__(self, hall, name, mapid, music, mtype, mapsec, after, scene='MAP_BATTLE_SCENE_NORMAL', show=False):
        self.h, self.name, self.mapid, self.music, self.mtype, self.mapsec, self.after, self.scene, self.show = hall, name, mapid, music, mtype, mapsec, after, scene, show
        self.objects, self.warps, self.signs, self.triggers, self.text = [], [], [], [], []; hall.compile()
    def person(self, gfx, x, y, label, text=None, move=D, flag='0', script=None, **kw):
        self.objects.append(obj(gfx, x, y, '%s_EventScript_%s' % (self.name, label) if label else '0x0', move, flag=flag, **kw))
        if text: self.text.append(shmap.npc_block(self.name, label, lines_ok(text)))
        if script: self.text.append(script)
    def warp(self, x, y, dest, wid): self.warps.append(shmap.warp(x, y, dest, wid, 0))
    def note(self, x, y, label, text, *more):
        for q in ((x, y),) + more: self.signs.append(sign(q[0], q[1], '%s_EventScript_%s' % (self.name, label)))
        self.text.append(shmap.npc_block(self.name, label, lines_ok(text), 'MSGBOX_SIGN'))
    def secret(self, x, y, item, flag): self.signs.append(hidden(x, y, 'ITEM_' + item, HF + flag))
    nook = nook
    def walk(self, start, solid, ppl=()):
        seen = {start}; todo = [start]
        while todo:
            x, y = todo.pop()
            for i, j in ve.N4:
                q = (x + i, y + j)
                if q not in seen and 0 <= q[0] < self.h.w and 0 <= q[1] < self.h.h and not solid[q[1], q[0]] and q not in ppl: seen.add(q); todo.append(q)
        return seen
    def finish(self, scripts='\t.byte 0\n', body='', opened=(), through=()):
        """opened: swaps that are on when everything must be reachable; through: people behind counters"""
        h, n = self.h, self.name; err = []
        sol = h.solid.copy()
        for l in opened: a = h.alts[l]; x, y = a.at; sol[y:y + a.h, x:x + a.w] = a.solid
        ppl = {(o['x'], o['y']) for o in self.objects}; w = self.warps[0]; S = self.walk((w['x'], w['y']), sol, ppl); near = lambda q: q in S or any((q[0] + i, q[1] + j) in S for i, j in ve.N4)
        for o in self.objects:
            q = (o['x'], o['y'])
            if sol[q[1], q[0]]: err.append('%s stands on a blocked tile %s' % (o['script'], q))
            if not near(q) and not (h.attr[min(q[1] + 1, h.h - 1), q[0]] == 0x80 and near((q[0], q[1] + 1))): err.append('cannot reach %s %s' % (o['script'], q))
        for o in self.warps + self.signs + self.triggers:
            if not near((o['x'], o['y'])): err.append('cannot reach %s' % o)
        for i, o in enumerate(self.warps):
            a = int(h.attr[o['y'], o['x']]); a = a or next((int(v.attr[o['y'] - v.at[1], o['x'] - v.at[0]]) for v in h.alts.values() if hasattr(v, 'at') and 0 <= o['y'] - v.at[1] < v.h and 0 <= o['x'] - v.at[0] < v.w), 0)
            if a not in (0x60, 0x65): err.append('warp %d has no warp tile (%x)' % (i, a))
        h.save(); d = 'data/layouts/' + n; os.makedirs(d, exist_ok=True); h.b.astype('<u2').tofile(d + '/map.bin'); np.full((2, 2), int(h.b[0, 0]) & 0x3ff | 0x400 if n.endswith('Plaza') else 0x405 if n.endswith('KaitoRoom') else 0x400).astype('<u2').tofile(d + '/border.bin')
        lid = 'LAYOUT_' + self.mapid[4:]; shmap.add_layout(lid, n + '_Layout', h.w, h.h, n, primary='gTileset_V' + h.name, secondary='gTileset_V%sTwo' % h.name)
        m = shmap.header(self.mapid, n, lid, self.music, self.mtype, show=self.show, mapsec=self.mapsec, scene=self.scene); m['allow_escaping'] = False
        if self.mtype == 'MAP_TYPE_INDOOR': m['allow_running'] = True
        m['object_events'], m['warp_events'], m['coord_events'], m['bg_events'] = self.objects, self.warps, self.triggers, self.signs
        write(n, m, n + '_MapScripts::\n' + scripts + '\n' + body + ''.join(self.text), self.after)
        print('%-26s %dx%d %s' % (n, h.w, h.h, 'OK' if not err else 'PROBLEMS')); [print('    ', e) for e in err]
        FLOORS.append(self); return not err


LG = 'MareaLeague'; LSEC = 'MAPSEC_POKEMON_LEAGUE'
def sprite(name, stand_in):
    """a character's own walking sprite once it is in the game, a stand-in until then"""
    name = {'HANK': 'HELIX_ELITE_A', 'KAITO': 'HELIX_ELITE_B', 'MIRA': 'HELIX_ELITE_C', 'LUCIEN': 'HELIX_ELITE_D', 'KAIRI': 'CHAMPION_KAIRI'}.get(name, name)
    return 'OBJ_EVENT_GFX_' + name if re.search(r'OBJ_EVENT_GFX_%s\b' % name, open('include/constants/event_objects.h').read()) else 'OBJ_EVENT_GFX_' + stand_in


# who, room, trainer id, stock flag, League scene number, music, sprite, texts (intro, after a first win as champion, defeat, afterwards)
ELITE = [
    ('Hank', 'forge', 'ELITE_FOUR_HANK', 'FLAG_DEFEATED_LORELEI', 'HIKER_FRLG', 'BRUNO',
     'HANK: Mind the anvils, kid.|I am HANK GRANGER. I dug half the/tunnels under MAREA by hand.|Sand gets in your eyes. Steel gets/in your way. Ready to dig?',
     'HANK: Back again? Good. My sand/missed you.|Grab a shovel. We go deeper!', 'Hah! You cracked the bedrock!',
     'HANK: Solid work. The door is open./Do not look down in the next room.'),
    ('Kaito', 'sky', 'ELITE_FOUR_KAITO', 'FLAG_DEFEATED_BRUNO', 'BLACK_BELT_FRLG', 'LORELEI',
     'KAITO: Feel that wind? It has blown/around the whole AZURA SEA.|I am KAITO TATSUMAKI. My birds/never land before the match ends.|Up you go!',
     'KAITO: The wind told me you were/on your way back.|Let us fly higher this time!', 'The wind has turned…',
     'KAITO: You kept your feet on the/ground. Smart. Go on, follow the/wind.'),
    ('Mira', 'garden', 'ELITE_FOUR_MIRA', 'FLAG_DEFEATED_AGATHA', 'WOMAN_1_FRLG', 'LANCE',
     'MIRA: Please do not smell the pink/ones. Or the purple ones.|I am MIRA HEMLOCK. A little poison/keeps a garden honest.|Now hold still.',
     'MIRA: You came back to my garden!/The flowers grew. So did their/thorns.', 'Oh. You pulled me up by the roots.',
     'MIRA: Every poison has a cure. You/seem to be mine. Go ahead.'),
    ('Lucien', 'library', 'ELITE_FOUR_LUCIEN', 'FLAG_DEFEATED_LANCE', 'MAN', 'AGATHA',
     'LUCIEN: Hush. They are reading.|I am LUCIEN HOLLOW. My ghosts know/how every story ends.|Shall we see the last page of/yours?',
     'LUCIEN: A second volume. How/lovely.|My ghosts have saved you a seat.', 'A twist ending… I like it.',
     'LUCIEN: The last door leads to/KAIRI. She has been watching you/since your very first badge.')]


def swaps(n, h):
    return '%s_EventScript_SetDoorOpen:\n%s\treturn\n\n%s_EventScript_CloseEntry:\n%s\treturn\n\n' % (n, h.swap('open'), n, h.swap('shut'))


def turn(n):
    """arrive looking up"""
    return '%(n)s_OnWarp:\n\tmap_script_2 VAR_TEMP_1, 0, %(n)s_EventScript_TurnNorth\n\t.2byte 0\n\n%(n)s_EventScript_TurnNorth::\n\tturnobject LOCALID_PLAYER, DIR_NORTH\n\tend\n\n' % dict(n=n)


def say(n, k, t): return '%s_Text_%s:\n%s\n\n' % (n, k, s_(lines_ok(t)))


def elite(i):
    """one Elite Four room: walk in, the way back closes, battle, the next door opens (the stock League pattern)"""
    who, art_, tid, flag, gfx, scene, intro, again, lost, after = ELITE[i]; h = getattr(rooms, art_)(); n = '%s_%sRoom' % (LG, who); mid = 'MAP_MAREA_LEAGUE_%s_ROOM' % who.upper()
    prev = ('MAP_MAREA_LEAGUE_LOBBY', 1) if i == 0 else ('MAP_MAREA_LEAGUE_%s_ROOM' % ELITE[i - 1][0].upper(), 1); nxt = 'MAP_MAREA_LEAGUE_%s_ROOM' % ELITE[i + 1][0].upper() if i < 3 else 'MAP_MAREA_LEAGUE_CHAMPION_HALL'
    c = Room(h, n, mid, 'MUS_RG_GYM', 'MAP_TYPE_INDOOR', LSEC, LG + '_Lobby' if i == 0 else '%s_%sRoom' % (LG, ELITE[i - 1][0]), 'MAP_BATTLE_SCENE_' + scene); x = h.boss[0]
    c.warp(x, h.h - 1, *prev); c.warp(x, 2, nxt, 0); c.person(sprite(who.upper(), gfx), h.boss[0], h.boss[1], who)
    v = dict(n=n, i=i, j=i + 1, flag=flag, tid=tid, who=who, ups='\twalk_up\n' * h.steps)
    body = turn(n) + swaps(n, h) + """%(n)s_OnLoad:
	call_if_set %(flag)s, %(n)s_EventScript_SetDoorOpen
	call_if_eq VAR_MAP_SCENE_POKEMON_LEAGUE, %(j)d, %(n)s_EventScript_CloseEntry
	end

%(n)s_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, %(i)d, %(n)s_EventScript_EnterRoom
	.2byte 0

%(n)s_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, %(n)s_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call %(n)s_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, %(j)d
	releaseall
	end

%(n)s_Movement_Enter:
%(ups)s	step_end

%(n)s_EventScript_%(who)s::
	lock
	faceplayer
	goto_if_set %(flag)s, %(n)s_EventScript_After
	call_if_unset FLAG_IS_CHAMPION, %(n)s_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, %(n)s_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_%(tid)s, %(n)s_Text_Defeat
	setflag %(flag)s
	delay 20
	playse SE_DOOR
	call %(n)s_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
%(n)s_EventScript_After::
	msgbox %(n)s_Text_After
	release
	end

%(n)s_EventScript_Intro::
	msgbox %(n)s_Text_Intro
	return

%(n)s_EventScript_IntroAgain::
	msgbox %(n)s_Text_IntroAgain
	return

""" % v + say(n, 'Intro', intro).replace('$"', '{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"') + say(n, 'IntroAgain', again).replace('$"', '{PLAY_BGM}{MUS_RG_ENCOUNTER_GYM_LEADER}$"') + say(n, 'Defeat', lost) + say(n, 'After', after)
    ms = ''.join('\tmap_script MAP_SCRIPT_ON_%s, %s_%s\n' % (a, n, b) for a, b in (('LOAD', 'OnLoad'), ('WARP_INTO_MAP_TABLE', 'OnWarp'), ('FRAME_TABLE', 'OnFrame'))) + '\t.byte 0\n'
    ok = c.finish(ms, body, opened=('open',)); shut = h.solid.copy(); a = h.alts['shut']; x0, y0 = a.at; shut[y0:y0 + a.h, x0:x0 + a.w] = a.solid
    S = c.walk((x, h.h - 1 - h.steps), shut); assert all(q[1] > 2 and q not in ((x, h.h - 1),) for q in S), n + ': a closed door leaks'
    assert not h.solid[h.h - 1 - h.steps:, x].any(), n + ': the walk in is blocked'
    return ok


def champion_hall():
    h = rooms.champion(); n = LG + '_ChampionHall'; c = Room(h, n, 'MAP_MAREA_LEAGUE_CHAMPION_HALL', 'MUS_RG_VICTORY_ROAD', 'MAP_TYPE_INDOOR', LSEC, LG + '_LucienRoom'); x, y = h.boss
    c.warp(x, h.h - 1, 'MAP_MAREA_LEAGUE_LUCIEN_ROOM', 1); c.warp(x, 2, 'MAP_MAREA_LEAGUE_HALL_OF_FAME', 0)
    c.person(sprite('KAIRI', 'LASS_FRLG'), x, y, None, local_id='LOCALID_LEAGUE_KAIRI'); k = h.h - 1 - y - 1; assert not h.solid[y + 1:, x].any() and not h.solid[3:y, x].any()
    v = dict(n=n, one='\twalk_up\n' * 4, two='\twalk_up\n' * (k - 4), kairi='\twalk_up\n' * (y - 2), me='\twalk_up\n' * (y + 1 - 2))
    body = turn(n) + swaps(n, h) + """%(n)s_OnFrame:
	map_script_2 VAR_MAP_SCENE_POKEMON_LEAGUE, 4, %(n)s_EventScript_EnterRoom
	.2byte 0

%(n)s_EventScript_EnterRoom::
	lockall
	setvar VAR_MAP_SCENE_POKEMON_LEAGUE, 5
	applymovement LOCALID_PLAYER, %(n)s_Movement_Enter
	waitmovement 0
	playse SE_UNLOCK
	call %(n)s_EventScript_CloseEntry
	special DrawWholeMapView
	waitse
	applymovement LOCALID_PLAYER, %(n)s_Movement_ToStage
	waitmovement 0
	delay 20
	call_if_unset FLAG_IS_CHAMPION, %(n)s_EventScript_Intro
	call_if_set FLAG_IS_CHAMPION, %(n)s_EventScript_IntroAgain
	trainerbattle_no_intro TRAINER_CHAMPION_KAIRI, %(n)s_Text_Defeat
	setflag FLAG_DEFEATED_CHAMP
	msgbox %(n)s_Text_After
	closemessage
	delay 20
	playse SE_DOOR
	call %(n)s_EventScript_SetDoorOpen
	special DrawWholeMapView
	waitse
	msgbox %(n)s_Text_Come
	closemessage
	applymovement LOCALID_LEAGUE_KAIRI, %(n)s_Movement_KairiLeaves
	applymovement LOCALID_PLAYER, %(n)s_Movement_Follow
	waitmovement 0
	warp MAP_MAREA_LEAGUE_HALL_OF_FAME, 7, 14
	waitstate
	releaseall
	end

%(n)s_EventScript_Intro::
	msgbox %(n)s_Text_Intro
	return

%(n)s_EventScript_IntroAgain::
	msgbox %(n)s_Text_IntroAgain
	return

%(n)s_Movement_Enter:
%(one)s	step_end

%(n)s_Movement_ToStage:
%(two)s	step_end

%(n)s_Movement_KairiLeaves:
%(kairi)s	set_invisible
	step_end

%(n)s_Movement_Follow:
	delay_16
	delay_16
%(me)s	set_invisible
	step_end

""" % v + say(n, 'Intro', "KAIRI: There you are, {PLAYER}!|I kept this stage warm for you.|You freed the people on MAGMAW. You/brought back the sun.|But up here, none of that counts./Up here, there is only us.|I am KAIRI MARLOWE, champion of/MAREA. Show me everything!") \
      + say(n, 'IntroAgain', 'KAIRI: {PLAYER}! I practiced every/single day.|This time I want my crown back!') + say(n, 'Defeat', 'What a show… What a show!') \
      + say(n, 'After', 'KAIRI: I lost. And I am smiling./How strange is that?|MAREA has a new champion. It is/you, {PLAYER}!') + say(n, 'Come', 'KAIRI: Come with me. There is a/room only champions ever see.')
    ms = '\tmap_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, %s_OnWarp\n\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, %s_OnFrame\n\t.byte 0\n' % (n, n)
    return c.finish(ms, body, opened=('open',))


def hall_of_fame():
    h = rooms.fame(); n = LG + '_HallOfFame'; c = Room(h, n, 'MAP_MAREA_LEAGUE_HALL_OF_FAME', 'MUS_RG_HALL_OF_FAME', 'MAP_TYPE_INDOOR', LSEC, LG + '_ChampionHall'); x = h.boss[0] - 1
    c.warp(x, h.h - 1, 'MAP_MAREA_LEAGUE_CHAMPION_HALL', 1); c.person(sprite('KAIRI', 'LASS_FRLG'), *h.boss, None, local_id='LOCALID_FAME_KAIRI'); assert h.h - 1 - h.steps == 4 and not h.solid[4:, x].any()
    body = turn(n) + """%(n)s_OnFrame:
	map_script_2 VAR_TEMP_1, 0, %(n)s_EventScript_EnterRoom
	.2byte 0

%(n)s_EventScript_EnterRoom::
	lockall
	applymovement LOCALID_PLAYER, %(n)s_Movement_Enter
	waitmovement 0
	applymovement LOCALID_FAME_KAIRI, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	delay 18
	msgbox %(n)s_Text_Kairi
	closemessage
	applymovement LOCALID_FAME_KAIRI, Common_Movement_WalkInPlaceFasterUp
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	delay 20
	dofieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG
	waitfieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG
	delay 40
	setvar VAR_TEMP_1, 1
	setflag FLAG_IS_CHAMPION
	call EventScript_SetDefeatedEliteFourFlagsVars
	setrespawn HEAL_LOCATION_PALLET_TOWN
	fadescreenspeed FADE_TO_BLACK, 24
	special EnterHallOfFame
	waitstate
	releaseall
	end

%(n)s_Movement_Enter:
%(ups)s	step_end

""" % dict(n=n, ups='\twalk_up\n' * h.steps) + say(n, 'Kairi', 'KAIRI: This is the HALL OF FAME.|Every champion of MAREA stood right/here with their POKéMON. OSCAR did./So did I.|The machine will remember all of/you. Even if the walls fall down/one day, like the old ones did.|Go on, {PLAYER}. Your friends have/earned it, too!')
    ms = '\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, %s_OnFrame\n\tmap_script MAP_SCRIPT_ON_WARP_INTO_MAP_TABLE, %s_OnWarp\n\t.byte 0\n' % (n, n)
    return c.finish(ms, body)


def plaza():
    h = rooms.plaza(); n = LG + '_Plaza'; c = Room(h, n, 'MAP_MAREA_LEAGUE_PLAZA', VR, 'MAP_TYPE_ROUTE', LSEC, MV + '_3F', show=True); m = 18
    c.warp(m, h.h - 1, 'MAP_NEW_VICTORY_ROAD_3F', 1); c.warp(m, 9, 'MAP_MAREA_LEAGUE_LOBBY', 0)
    for k in (-1, 1): c.warp(m + k, h.h - 1, 'MAP_NEW_VICTORY_ROAD_3F', 1)
    c.person('OBJ_EVENT_GFX_HIKER_FRLG', 11, 22, 'Hiker', 'Phew! What a climb. You can see all/five islands from up here.|That dark spot by LUMARA? The old/VICTORY ROAD. It fell in on itself/years ago.', LOOK)
    c.person('OBJ_EVENT_GFX_LITTLE_BOY_FRLG', 24, 19, 'Boy', 'I threw a coin in the pool and/wished to be champion.|Then I threw in one for you.', L)
    c.person(CTF, 23, 30, 'Challenger', 'Four battles in a row, then KAIRI,/and no going back in between!|Buy more potions than you think/you need. Trust me.', LOOK)
    c.person('OBJ_EVENT_GFX_OLD_WOMAN_FRLG', 12, 32, 'Mother', 'My son dug in these tunnels for/HELIX. Not because he wanted to.|Now people come here to be happy./You did that, dear.')
    c.note(15, 30, 'Sign', 'MAREA LEAGUE/“Four doors and one crown.”'); c.note(12, 15, 'Bird', 'A stone sea bird. The plate says:|“It sang, and the sea lay down.”', (24, 15), (12, 26), (24, 26))
    c.nook(9, 31, 'MAX_REVIVE', 'FLAG_HIDE_POKEMON_MANSION_1F_PROTEIN'); c.nook(28, 17, 'BIG_NUGGET', 'FLAG_HIDE_SILPH_CO_11F_ZINC')
    return c.finish()


def lobby():
    h = rooms.lobby(); n = LG + '_Lobby'; c = Room(h, n, 'MAP_MAREA_LEAGUE_LOBBY', 'MUS_RG_POKE_CENTER', 'MAP_TYPE_INDOOR', LSEC, LG + '_Plaza'); m = 12
    c.warp(m, 16, 'MAP_MAREA_LEAGUE_PLAZA', 1); c.warp(m, 2, 'MAP_MAREA_LEAGUE_HANK_ROOM', 0)
    for k in (-1, 1): c.warp(m + k, 16, 'MAP_MAREA_LEAGUE_PLAZA', 1)
    c.person('OBJ_EVENT_GFX_NURSE_FRLG', 5, 2, 'Nurse'); c.person('OBJ_EVENT_GFX_CLERK', *h.shop, 'Clerk')
    c.person('OBJ_EVENT_GFX_POLICEMAN', 13, 5, 'Guard', 'Beyond this door wait the ELITE/FOUR: HANK, KAITO, MIRA, LUCIEN.|Each door shuts behind you. Rest/and save first. Good luck!')
    c.person('OBJ_EVENT_GFX_GYM_GUY', 8, 8, 'Guide', 'Yo, champ in the making!|HANK: sand and steel. KAITO: birds./MIRA: poison. LUCIEN: ghosts.|And KAIRI? She has one of each. No/single trick beats her!', R)
    c.person('OBJ_EVENT_GFX_GENTLEMAN_FRLG', 20, 13, 'Fan', 'I saw OSCAR KEEF lose his crown to/a girl of fifteen. KAIRI cried more/than he did.|He lives on CLOUD RIDGE now. They/say he still trains every day.', LOOK)
    body = """%(n)s_OnTransition:
	setrespawn HEAL_LOCATION_INDIGO_PLATEAU
	call EventScript_ResetEliteFour
	cleartrainerflag TRAINER_ELITE_FOUR_HANK
	cleartrainerflag TRAINER_ELITE_FOUR_KAITO
	cleartrainerflag TRAINER_ELITE_FOUR_MIRA
	cleartrainerflag TRAINER_ELITE_FOUR_LUCIEN
	cleartrainerflag TRAINER_CHAMPION_KAIRI
	end

%(n)s_EventScript_Nurse::
	lock
	faceplayer
	call EventScript_PkmnCenterNurse_Frlg
	release
	end

%(n)s_EventScript_Clerk::
	lock
	faceplayer
	message gText_HowMayIServeYou
	waitmessage
	pokemart %(n)s_Items
	msgbox gText_PleaseComeAgain
	release
	end

	.align 2
%(n)s_Items::
%(items)s	.2byte ITEM_NONE
	release
	end

""" % dict(n=n, items=''.join('\t.2byte ITEM_%s\n' % i for i in ('ULTRA_BALL', 'FULL_RESTORE', 'MAX_POTION', 'HYPER_POTION', 'REVIVE', 'FULL_HEAL', 'MAX_REPEL', 'X_ATTACK', 'X_SPEED')))
    shmap.set_heal('HEAL_LOCATION_INDIGO_PLATEAU', 'MAP_MAREA_LEAGUE_PLAZA', 18, 11, 'MAP_MAREA_LEAGUE_LOBBY')
    return c.finish('\tmap_script MAP_SCRIPT_ON_TRANSITION, %s_OnTransition\n\t.byte 0\n' % n, body)


def old_champion():
    """the abandoned champion's room: only marked hooks, the fights belong to the finale"""
    h = rooms.abandoned(); n = OV + '_Champion'; c = Room(h, n, 'MAP_OLD_VICTORY_ROAD_CHAMPION', OLDMUS, 'MAP_TYPE_UNDERGROUND', OLDSEC, OV + '_3F', show=False); m = h.boss[0]
    c.warp(m, h.h - 1, 'MAP_OLD_VICTORY_ROAD_3F', 1)
    for k in (-1, 1): c.warp(m + k, h.h - 1, 'MAP_OLD_VICTORY_ROAD_3F', 1)
    c.note(m, 5, 'Throne', 'The seat of the first champions./The dust on it is thick.')
    c.note(18, 12, 'Pod', 'The pod is open. The glass broke/from the inside.', (17, 12), (19, 12)); c.note(18, 4, 'Machine', 'PROJECT G-649. Paint: finished./Mind: it still says no.', (19, 4), (20, 4))
    for x in (m - 1, m, m + 1): c.triggers.append({'type': 'trigger', 'x': x, 'y': 17, 'elevation': 3, 'var': 'VAR_TEMP_1', 'var_value': '0', 'script': n + '_EventScript_HookEnter'})
    body = """@ ===== HOOKS (not scripted yet): the HELIX remnants and the synthetic shiny Genesect =====
@ Room for people: admins at (7, 12) (9, 11) (13, 11) (15, 12), the BOSS at (%(m)d, 10), Genesect at (%(m)d, 7).
@ Flags kept for it: FLAG_HIDE_OLD_VICTORY_HELIX, FLAG_HIDE_OLD_VICTORY_GENESECT, FLAG_OLD_VICTORY_SCENE_DONE.
@ Hide flags are not set anywhere yet: set them in the scene that needs them.

%(n)s_EventScript_HookEnter:: @ HOOK: runs once per visit when the player steps on row 17
	setvar VAR_TEMP_1, 1
	@ TODO finale: goto_if_set FLAG_OLD_VICTORY_SCENE_DONE, ... then the HELIX scene
	end

%(n)s_EventScript_HookHelixRemnants:: @ HOOK: Codon, Gene, Locus, Vector, then Octavian (double battles)
	end

%(n)s_EventScript_HookGenesect:: @ HOOK: synthetic shiny Genesect (faints, then is caught)
	end

""" % dict(n=n, m=m)
    for q in ((7, 12), (9, 11), (13, 11), (15, 12), (m, 10), (m, 7)): assert not h.solid[q[1], q[0]], q
    return c.finish('\t.byte 0\n', body)


# =============================================================================================== build everything
NEW1 = [('MAGCARGO', 62, 64), ('TORKOAL', 62, 64), ('CARKOL', 62, 64), ('MAGMAR', 62, 64), ('GRAVELER', 62, 64), ('LAMPENT', 62, 64), ('HEATMOR', 63, 65), ('SALAZZLE', 63, 65), ('DURANT', 63, 65), ('COALOSSAL', 64, 66), ('LARVESTA', 64, 66), ('TURTONATOR', 64, 66)]
NEW2 = [('CROBAT', 63, 65), ('MAGCARGO', 63, 65), ('MEDICHAM', 63, 65), ('CARBINK', 63, 65), ('TORKOAL', 63, 65), ('LAMPENT', 63, 65), ('HARIYAMA', 64, 66), ('BRONZONG', 64, 66), ('SALAZZLE', 64, 66), ('DRUDDIGON', 65, 67), ('RHYDON', 65, 67), ('MAWILE', 65, 67)]
SPRING = [('GOLDUCK', 62, 66), ('SLOWBRO', 62, 66), ('SWANNA', 62, 66), ('MILOTIC', 65, 67), ('GYARADOS', 65, 67)]
NEW3 = [('MAGCARGO', 64, 66), ('CROBAT', 64, 66), ('COALOSSAL', 64, 66), ('RHYDON', 64, 66), ('MAGMORTAR', 64, 66), ('CHANDELURE', 64, 66), ('LAIRON', 65, 67), ('DRUDDIGON', 65, 67), ('TURTONATOR', 65, 67), ('AGGRON', 66, 68), ('VOLCARONA', 66, 68), ('DEINO', 60, 64)]
OLD1 = [('GOLBAT', 70, 72), ('GRAVELER', 70, 72), ('BOLDORE', 70, 72), ('DUSCLOPS', 70, 72), ('NOSEPASS', 70, 72), ('MISDREAVUS', 70, 72), ('CARBINK', 71, 73), ('CROBAT', 71, 73), ('GOLURK', 72, 74), ('BRONZONG', 72, 74), ('MAWILE', 72, 74), ('SABLEYE', 72, 74)]
OLD2 = [('HAUNTER', 71, 73), ('DUSCLOPS', 71, 73), ('BANETTE', 71, 73), ('CROBAT', 71, 73), ('CLAYDOL', 71, 73), ('CHANDELURE', 72, 74), ('GOLURK', 72, 74), ('COFAGRIGUS', 72, 74), ('AEGISLASH', 73, 75), ('MISMAGIUS', 73, 75), ('PORYGON2', 73, 75), ('PORYGON2', 73, 75)]
OLD3 = [('CROBAT', 72, 74), ('GOLURK', 72, 74), ('MAGNETON', 72, 74), ('KLINKLANG', 72, 74), ('PORYGON2', 72, 74), ('DUSKNOIR', 73, 75), ('AEGISLASH', 73, 75), ('MAGNEZONE', 74, 76), ('METANG', 73, 75), ('DURANT', 73, 75), ('PORYGON_Z', 74, 76), ('METAGROSS', 75, 77)]
DEEP = [('GOLDEEN', 65, 70), ('BASCULIN', 68, 72), ('WHISCASH', 70, 74), ('LUMINEON', 70, 74), ('LANTURN', 72, 75)]


def main():
    flags(); ok = True
    shmap.rename_mapsec('MAPSEC_INDIGO_PLATEAU', 'OLD VICTORY RD.'); shmap.rename_mapsec('MAPSEC_POKEMON_LEAGUE', 'MAREA LEAGUE')      # names shown when you walk in
    for theme, floors in ((new_theme, [(new1, dict(encounters=wild('sNewVictoryRoad1F', 7, NEW1), gates=[('high shelf (Rock Smash)', (49, 20), [(47, 29)])])),
                                       (new2, dict(encounters=wild('sNewVictoryRoad2F', 7, NEW2, SPRING), gates=[('west shore (Rock Smash)', (7, 13), [(9, 25)]), ('high ledge (Rock Smash)', (46, 12), [(49, 32)])])),
                                       (new3, dict(encounters=wild('sNewVictoryRoad3F', 7, NEW3), **OPTS['new3']))]),
                          (old_theme, [(old1, dict(encounters=wild('sOldVictoryRoad1F', 6, OLD1, DEEP), gates=[('hall behind the pit (Rock Smash)', (52, 20), [(49, 31)])]))]),
                          (lambda: old_theme('CaveVOldB'), [(old2, dict(encounters=wild('sOldVictoryRoad2F', 6, OLD2), gates=[('upper rooms (Strength or Rock Smash)', (15, 11), [(5, 24), (59, 24)])]))]),
                          (lambda: old_theme('CaveVOldC'), [(old3, dict(encounters=wild('sOldVictoryRoad3F', 6, OLD3, DEEP), **OPTS['old3']))])):
        th = theme()
        for f, kw in floors: ok &= f(th).finish(**kw)
        th.save()
    ok &= old_champion(); ok &= plaza(); ok &= lobby()
    for i in range(4): ok &= elite(i)
    ok &= champion_hall(); ok &= hall_of_fame()
    # every way leads back to where it came from (League rooms: checked as pairs of doors)
    at = {c.mapid: c for c in FLOORS}
    for c in FLOORS:
        for i, v in enumerate(c.warps):
            d = at.get(v['dest_map'])
            if not d:
                print('  outside link: %s warp %d at (%d, %d) <-> %s warp %s' % (c.name, i, v['x'], v['y'], v['dest_map'], v['dest_warp_id'])); continue
            assert int(v['dest_warp_id']) < len(d.warps), (c.name, i); b = d.warps[int(v['dest_warp_id'])]
            if b['dest_map'] != c.mapid: print('WARP %s %d does not lead back' % (c.name, i)); ok = False
            elif c.warps[int(b['dest_warp_id'])]['dest_map'] != d.mapid or (c.warps[int(b['dest_warp_id'])]['y'], ) != (v['y'], ): print('WARP %s %d comes back elsewhere' % (c.name, i)); ok = False
    n = [o['flag'] for c in FLOORS for o in c.objects + c.signs if not o.get('flag', '0').startswith(('0', 'FLAG_TEMP'))] + [f for c in FLOORS for f in getattr(c, 'finds', [])]
    assert len(n) == len(set(n)), 'flag used twice: %s' % {f for f in n if n.count(f) > 1}
    for c in FLOORS: ok &= same(c)
    if OUT:
        os.makedirs(OUT, exist_ok=True)
        for c in FLOORS: picture(c, '%s/final_%s.png' % (OUT, c.name))
    print('ALL GOOD' if ok else 'PROBLEMS FOUND')


def same(c):
    """the map as planned against the map as written: cells that look clearly different"""
    a = c.h.picture() if isinstance(c, Room) else ve.draw(c, 1, marks=False); b = picture(c, None, 1, False)
    q = np.abs(np.array(a.convert('RGB')).astype(int) - np.array(b.convert('RGB')).astype(int)).max(2) > 56
    bad = [(x, y) for y in range(q.shape[0] // 16) for x in range(q.shape[1] // 16) if q[y * 16:y * 16 + 16, x * 16:x * 16 + 16].mean() > .12]
    if bad: print('  %s: looks different in the game at' % c.name, bad[:12], len(bad))
    return not bad


def picture(c, path, scale=2, marks=True):
    """from the files that go into the game, with people (red), items (yellow), rocks and boulders (green), hidden items (purple), signs (blue), warps (white)"""
    l = json.load(open('data/layouts/layouts.json'))['layouts']; l = next(x for x in l if x.get('id') == 'LAYOUT_' + c.mapid[4:]); p, s = l['primary_tileset'][9:], l['secondary_tileset'][9:]
    P = ve.Pair(p, s); b = np.fromfile(l['blockdata_filepath'], '<u2').reshape(l['height'], l['width']); im = Image.new('RGBA', (l['width'] * 16, l['height'] * 16), (0, 0, 0, 255)); seen = {}
    for (y, x), v in np.ndenumerate(b & 0x3ff):
        if v not in seen: seen[v] = P.image(int(v))
        im.alpha_composite(seen[v], (x * 16, y * 16))
    if not marks: return im
    im = im.resize((im.width * scale, im.height * scale), 0); d = ImageDraw.Draw(im); k = 16 * scale
    m = json.load(open('data/maps/%s/map.json' % c.name))
    dot = lambda o, col: d.ellipse([o['x'] * k + k * .28, o['y'] * k + k * .28, o['x'] * k + k * .72, o['y'] * k + k * .72], fill=col, outline='black')
    for o in m['object_events']: dot(o, 'yellow' if 'ITEM_BALL' in o['graphics_id'] else 'lime' if o['script'].startswith('EventScript_') else 'red')
    for o in m['warp_events']: dot(o, 'white')
    for o in m['bg_events']: dot(o, 'purple' if o['type'] == 'hidden_item' or 'Nook' in o['script'] else 'cyan')
    im.convert('RGB').save(path)


if __name__ == '__main__':
    main()
