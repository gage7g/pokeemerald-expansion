#!/usr/bin/env python3
"""Shining Helix: walking sprites for our own characters.

Turns the APPROVED overworld sheets in docs/character_designs into 32x32, 9-frame, 16-colour
object event sprites (graphics/object_events/pics/people/*.png + palettes/*.pal).
Safe to run again and again. Some sheets use the Eevee Expo overworld pack by Poltergeist /
Coffee Cup as a base (credit them).

  python3 dev_scripts/gen4/walkers.py            pictures + code entries (new sprites exist, nobody uses them)
  python3 dev_scripts/gen4/walkers.py --art      pictures only
  python3 dev_scripts/gen4/walkers.py --check    look for mistakes, change nothing
  python3 dev_scripts/gen4/walkers.py --place    also put them on our maps (only after the owner said yes)
  --root DIR   work on another copy of the project
"""
import argparse, json, os, re, sys
from collections import Counter
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHEETS = 'docs/character_designs/%s.png'
PIC = 'graphics/object_events/pics/people/%s.png'
PAL = 'graphics/object_events/palettes/%s.pal'
KEY = (115, 197, 164)                                   # colour 0 = see-through, same as our other sprites

# GBA frame order: stand down / up / left, then walk down 1+2, up 1+2, left 1+2 (right = left mirrored by the game)
FRAMES = ('S0', 'N0', 'W0', 'S1', 'S2', 'N1', 'N2', 'W1', 'W2')
# where each frame sits on a sheet: (row, column) or (row, column, 'm') = mirrored
GRID4 = dict(S0=(0, 0), S1=(0, 1), S2=(0, 3), W0=(1, 0), W1=(1, 1), W2=(1, 3), N0=(3, 0), N1=(3, 1), N2=(3, 3))
GRID3 = dict(N0=(0, 0), N1=(0, 1), N2=(0, 2), S0=(1, 0), S1=(1, 1), S2=(1, 2), W0=(2, 0), W1=(2, 1), W2=(2, 2))
GRID2 = dict(N0=(0, 0), N1=(0, 1), N2=(0, 1, 'm'), S0=(1, 0), S1=(1, 1), S2=(1, 1, 'm'), W0=(2, 0), W1=(2, 1), W2=(3, 0))
R32 = (0, 32, 64, 96)                                   # row starts that put the standing feet on line 30 ...
R64 = (-2, 62, 126, 190)                                # ... the same line as the player and the FireRed people


class C:
    def __init__(self, file, sheet, sym, grid, rows=R32, cell=32, phase=0, head=0, pins=(), fix=None, label=None):
        self.file, self.sheet, self.sym, self.grid, self.rows, self.cell, self.phase = file, sheet, sym, grid, rows, cell, phase
        self.head = head      # mirrored frames: lines above this one keep the unmirrored head
        self.pins, self.fix, self.label = pins, fix, label
        self.const = re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=\d)(?=[A-Z])', '_', sym).upper()


# ---- small repairs on the full-colour frames (the look stays the approved one) ----
BLACK = (0, 0, 0, 255)


def get(s, f, box=(0, 0, 32, 32)):
    x = FRAMES.index(f) * 32
    return s.crop((x + box[0], box[1], x + box[2], box[3]))


def put(s, f, im, at=(0, 0)):
    s.paste(im, (FRAMES.index(f) * 32 + at[0], at[1]))


def dot(s, f, y, xs, col):
    for x in xs:
        s.putpixel((FRAMES.index(f) * 32 + x, y), col)


def recolour(s, old, new):
    a = s.load()
    for y in range(s.height):
        for x in range(s.width):
            if a[x, y][3] and a[x, y][:3] in old:
                a[x, y] = new + (255,)


def lift(s, f, x0, x1, y):                             # side steps went one line too low: take one line out of that leg
    low = get(s, f, (x0, y + 1, x1, 32))
    put(s, f, low, (x0, y))
    put(s, f, Image.new('RGBA', (x1 - x0, 1)), (x0, 31))


def fix_royce(s):
    recolour(s, [(82, 64, 53)], (74, 74, 80))            # both eyes the same dark grey
    lift(s, 'W1', 19, 25, 28)
    lift(s, 'W2', 8, 16, 28)


def fix_tobias(s):
    lift(s, 'W1', 8, 18, 28)
    lift(s, 'W2', 16, 24, 28)


def fix_vector(s):
    dot(s, 'W1', 28, [20], (50, 32, 72, 255))           # one stray gold dot on the shoe


def fix_grunt_m(s):
    put(s, 'S1', get(s, 'S2', (0, 0, 32, 11)))           # hat tip was one line taller in one step


def fix_elite_a(s):                                     # the hanging scarf end stays on the same side in both steps
    put(s, 'S2', get(s, 'S1', (12, 19, 20, 23)), (12, 19))
    put(s, 'N2', get(s, 'N1', (13, 19, 19, 23)), (13, 19))
    recolour(s, [(150, 120, 60), (168, 144, 95)], (214, 170, 56))    # belt at the back stays gold


def fix_ren(s):                                         # shoe soles were missing from behind
    for f in ('N0', 'N1', 'N2'):
        a = get(s, f)
        y = a.getbbox()[3] - 1
        dot(s, f, y + 1, [x for x in range(32) if a.getpixel((x, y))[3]], (90, 90, 95, 255))


def fix_kairi(s):
    # the sheet has the back and side views two lines lower, with the black hem line cut off or in the next cell
    hem = get(s, 'S0', (0, 0, 32, 1))
    put(s, 'S0', Image.new('RGBA', (32, 1)))
    foot = get(s, 'S1', (0, 30, 32, 32))
    for f in ('N0', 'N1', 'W0', 'W1', 'W2'):
        up = Image.new('RGBA', (32, 32))
        up.paste(get(s, f, (0, 2, 32, 32)), (0, 0))
        put(s, f, up)
    put(s, 'N0', hem, (0, 30))
    put(s, 'N1', foot, (0, 30))
    back = get(s, 'N1')
    put(s, 'N2', back.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
    put(s, 'N2', back.crop((9, 1, 23, 15)), (9, 1))      # the braid stays on the same side
    dot(s, 'W0', 30, range(11, 18), BLACK)
    for f in ('W1', 'W2'):
        dot(s, f, 29, range(11, 18), BLACK)
        dot(s, f, 30, (12, 15), BLACK)
        dot(s, f, 30, (13, 14), get(s, 'S1').getpixel((14, 30)))


CHARS = [
    C('leader_gideon_ow', '03_Gym_3_Gideon_Borus', 'LeaderGideon', GRID4, label='Gideon', pins=((119, 63, 63), (134, 88, 56), (24, 50, 112), (247, 207, 183), (16, 32, 58), (207, 240, 228))),
    C('leader_royce_ow', '05_Gym_5_Royce_Valentine', 'LeaderRoyce', GRID3, (5, 37, 69, 101), fix=fix_royce, label='Royce'),
    C('leader_tobias_ow', '06_Gym_6_Tobias_Ward', 'LeaderTobias', GRID3, fix=fix_tobias, label='Tobias', pins=((42, 47, 74), (46, 46, 60), (47, 46, 47))),
    C('leader_venessa_ow', '07_Gym_7_Venessa_Ryoko', 'LeaderVenessa', GRID3, label='Venessa'),
    C('helix_vector', '23_Admin_Vector', 'HelixVector', GRID4, R64, 64, fix=fix_vector, label='Vector',
      pins=((68, 44, 96), (50, 32, 72), (32, 20, 48), (9, 8, 11), (24, 22, 30), (48, 44, 58), (72, 68, 88))),
    C('helix_grunt_m', '24_Grunt_Male', 'HelixGruntM', GRID4, R64, 64, 1, fix=fix_grunt_m, label='Grunt (male)',
      pins=((68, 44, 96), (45, 27, 65), (72, 68, 88), (48, 44, 58), (24, 22, 30), (150, 110, 30), (75, 75, 75))),
    C('helix_grunt_f', '25_Grunt_Female', 'HelixGruntF', GRID4, R64, 64, label='Grunt (female)',
      pins=((50, 32, 72), (48, 44, 58), (24, 22, 30), (9, 8, 11), (214, 170, 56), (246, 214, 110))),
    C('elite_four_a_ow', '09_Elite_Four_A_Miner', 'HelixEliteA', GRID2, fix=fix_elite_a, label='Elite Four A',
      pins=((255, 250, 220), (252, 222, 110), (214, 170, 56), (247, 207, 182), (207, 150, 111), (40, 140, 150), (110, 210, 206),
            (22, 88, 100), (10, 40, 46), (36, 38, 50), (214, 96, 56), (170, 68, 40), (100, 62, 40), (13, 14, 19), (66, 70, 90))),
    C('elite_four_b_ow', '10_Elite_Four_B', 'HelixEliteB', GRID3, label='Elite Four B', pins=((176, 178, 200), (224, 226, 240), (85, 85, 91))),
    C('elite_four_c_ow', '11_Elite_Four_C', 'HelixEliteC', GRID3, label='Elite Four C',
      pins=((238, 238, 247), (122, 226, 226), (36, 168, 182), (18, 98, 112), (6, 37, 42), (60, 126, 137), (247, 207, 182),
            (207, 150, 111), (113, 72, 45), (228, 62, 162), (120, 28, 88), (60, 56, 76), (99, 93, 123), (22, 20, 28), (13, 63, 69))),
    C('elite_four_d_ow', '12_Elite_Four_D', 'HelixEliteD', GRID2, label='Elite Four D'),
    C('champion_kairi_ow', '13_Champion_Kairi_Marlowe', 'ChampionKairi', GRID2, fix=fix_kairi, label='Kairi'),
    C('oscar_keef_ow', '14_Ex_Champion_Oscar_Keef', 'OscarKeef', GRID2, label='Oscar Keef', pins=((238, 238, 247), (35, 81, 13), (240, 230, 206))),
    C('chief_pike_ow', '15_Chief_Pike', 'ChiefPike', GRID2, label='Chief Pike'),
    C('rookie_officer_ow', '16_Rookie_Officer', 'RookieOfficer', GRID4, R64, 64, label='Rookie Officer'),
    C('ren_okada_ow', '18_Ren_Okada', 'RenOkada', GRID4, R64, 64, fix=fix_ren, label='Ren Okada'),
]


# ---------------------------------------------------------------- pictures
def shrink(im):
    """64x64 cell drawn at double size -> 32x32. Takes the colour most of each 2x2 block has."""
    a, o = im.load(), Image.new('RGBA', (im.width // 2, im.height // 2))
    for y in range(o.height):
        for x in range(o.width):
            q = [a[2 * x + i, 2 * y + j] for j in (0, 1) for i in (0, 1)]
            q = [p if p[3] > 127 else (0, 0, 0, 0) for p in q]
            n = Counter(q)
            o.putpixel((x, y), max(q, key=lambda p: n[p]))
    return o


def source_strip(root, c):
    """The approved sheet, cut into the 9 frames, all its colours, nothing touched."""
    im = Image.open(os.path.join(root, SHEETS % c.sheet)).convert('RGBA')
    out = Image.new('RGBA', (288, 32))
    for i, f in enumerate(FRAMES):
        r, col, *m = c.grid[f]
        x, y = col * c.cell + c.phase, c.rows[r]
        cell = im.crop((x, y, x + c.cell, y + c.cell))
        if c.cell == 64:
            cell = shrink(cell)
        if m:
            flip = cell.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            if c.head:
                flip.paste(cell.crop((0, 0, 32, c.head)), (0, 0))
            cell = flip
        out.paste(cell, (i * 32, 0))
    return out


def lin(c):
    y = .3 * c[0] + .59 * c[1] + .11 * c[2]
    return y * 1.5, (c[0] - y) * 1.4, (c[2] - y) * 1.1


def dist(a, b):
    a, b = lin(a), lin(b)
    return sum((x - y) ** 2 for x, y in zip(a, b))


def reduce_colours(cnt, pins, n=15):
    """Merge the two closest colours until n are left (pinned colours never move), then settle."""
    cl = [[k, w ** .75, k in pins] for k, w in cnt.items()]
    cl += [[p, 1, True] for p in pins if p not in cnt]
    while len(cl) > n:
        best = None
        for i in range(len(cl)):
            for j in range(i + 1, len(cl)):
                if cl[i][2] and cl[j][2]:
                    continue
                e = dist(cl[i][0], cl[j][0]) * cl[i][1] * cl[j][1] / (cl[i][1] + cl[j][1])
                if best is None or e < best[0]:
                    best = e, i, j
        _, i, j = best
        a, b = cl[i], cl[j]
        k = a[0] if a[2] else b[0] if b[2] else tuple((a[0][t] * a[1] + b[0][t] * b[1]) / (a[1] + b[1]) for t in range(3))
        cl[i] = [k, a[1] + b[1], a[2] or b[2]]
        del cl[j]
    cols, pin = [c[0] for c in cl], [c[2] for c in cl]
    for _ in range(20):
        g = [[] for _ in cols]
        for k, w in cnt.items():
            g[min(range(len(cols)), key=lambda q: dist(cols[q], k))].append((k, w ** .75))
        for q in range(len(cols)):
            if not pin[q] and g[q]:
                t = sum(w for _, w in g[q])
                cols[q] = tuple(sum(k[i] * w for k, w in g[q]) / t for i in range(3))
    cols = [tuple(min(248, int(v / 8 + .5) * 8) for v in k) for k in cols]
    return sorted(set(cols), key=sum, reverse=True)


def build(root, c):
    s = source_strip(root, c)
    if c.fix:
        c.fix(s)
    a = s.load()
    cnt = Counter(a[x, y][:3] for y in range(32) for x in range(288) if a[x, y][3] > 127)
    cols = reduce_colours(cnt, c.pins)
    look = {k: 1 + min(range(len(cols)), key=lambda q: dist(cols[q], k)) for k in cnt}
    o = Image.new('P', s.size, 0)
    p = o.load()
    for y in range(32):
        for x in range(288):
            if a[x, y][3] > 127:
                p[x, y] = look[a[x, y][:3]]
    pal = [KEY] + cols + [(0, 0, 0)] * (15 - len(cols))
    o.putpalette([v for k in pal for v in k] + [0] * (768 - 48))
    return o, pal


def write_if_new(path, data):
    old = open(path, 'rb').read() if os.path.exists(path) else None
    if old != data:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'wb').write(data)
        print('wrote', path)


def art(root):
    import io
    for c in CHARS:
        im, pal = build(root, c)
        b = io.BytesIO()
        im.save(b, 'PNG', bits=8)
        write_if_new(os.path.join(root, PIC % c.file), b.getvalue())
        write_if_new(os.path.join(root, PAL % c.file),
                     ('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % k for k in pal)).encode())


# ---------------------------------------------------------------- code entries
CONSTS = 'include/constants/event_objects.h'
OBJ = 'src/data/object_events/object_event_'
MOVE = 'src/event_object_movement.c'

INFO = """const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s = {
    .tileTag = TAG_NONE,
    .paletteTag = OBJ_EVENT_PAL_TAG_%s,
    .reflectionPaletteTag = OBJ_EVENT_PAL_TAG_NONE,
    .size = 512,
    .width = 32,
    .height = 32,
    .paletteSlot = PALSLOT_NPC_SPECIAL,
    .shadowSize = SHADOW_SIZE_M,
    .inanimate = FALSE,
    .compressed = FALSE,
    .tracks = TRACKS_FOOT,
    .oam = &gObjectEventBaseOam_32x32,
    .subspriteTables = sOamTables_32x32,
    .anims = sAnimTable_Standard,
    .images = sPicTable_%s,
};

"""


def edit(root, path, anchor, items):
    """items = [(regex that proves it is already there, text)]. Missing ones go right before the anchor line."""
    full = os.path.join(root, path)
    s = open(full, encoding='utf-8', newline='').read()
    new = ''.join(text for have, text in items if not re.search(have, s, re.M))
    if not new:
        return
    m = re.search(anchor, s, re.M)
    if not m:
        sys.exit('%s: place to insert not found (%s)' % (path, anchor))
    s = s[:m.start()] + new + s[m.start():]
    open(full, 'w', encoding='utf-8', newline='').write(s)
    print('added %d entries to %s' % (sum(not re.search(h, s[:m.start()] + s[m.start() + len(new):], re.M) for h, _ in items), path))


def palette_tags(root):
    """Give every new character a free palette number; if a merge brought in the same number twice, move ours."""
    path = os.path.join(root, CONSTS)
    s = open(path, encoding='utf-8', newline='').read()
    find = lambda: {n: int(v, 16) for n, v in re.findall(r'^#define (OBJ_EVENT_PAL_TAG_\w+)\s+(0x[0-9A-Fa-f]+)\b', s, re.M)}
    before = s
    for c in CHARS:
        name, tags = 'OBJ_EVENT_PAL_TAG_' + c.const, find()
        others = {v for n, v in tags.items() if n != name}
        if name in tags and tags[name] not in others:
            continue
        free = next(v for v in range(0x1176, 0x11FF) if v not in others)
        if name in tags:
            s = re.sub(r'^(#define %s\s+)0x[0-9A-Fa-f]+' % name, lambda m: m[1] + '0x%04X' % free, s, flags=re.M)
        else:
            m = re.search(r'^// Used as a placeholder follower graphic|^#define OBJ_EVENT_PAL_TAG_SUBSTITUTE\b', s, re.M)
            s = s[:m.start()] + '%-49s 0x%04X\n' % ('#define ' + name, free) + s[m.start():]
    if s != before:
        open(path, 'w', encoding='utf-8', newline='').write(s)
        print('palette numbers set in', CONSTS)


def code(root):
    palette_tags(root)
    edit(root, CONSTS, r'^\s*NUM_OBJ_EVENT_GFX,',
         [(r'^\s*OBJ_EVENT_GFX_%s,' % c.const, '    OBJ_EVENT_GFX_%s,\n' % c.const) for c in CHARS])
    edit(root, OBJ + 'graphics.h', r'^const u16 gObjectEventPal_DeoxysChamber\[\]',
         [(r'\bgObjectEventPic_%s\[\]' % c.sym,
           'const u16 gObjectEventPal_%s[] = INCGFX_U16("%s", ".gbapal");\n'
           'const u32 gObjectEventPic_%s[] = INCGFX_U32("%s", ".4bpp", "-mwidth 4 -mheight 4");\n'
           % (c.sym, PAL % c.file, c.sym, PIC % c.file)) for c in CHARS])
    edit(root, OBJ + 'pic_tables.h', r'^static const struct SpriteFrameImage sPicTable_HelixOctavian\[\]',
         [(r'\bsPicTable_%s\[\]' % c.sym,
           'static const struct SpriteFrameImage sPicTable_%s[] = {\n' % c.sym +
           ''.join('    overworld_frame(gObjectEventPic_%s, 4, 4, %d),\n' % (c.sym, i) for i in range(9)) + '};\n\n')
          for c in CHARS])
    edit(root, OBJ + 'graphics_info.h', r'^const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HelixOctavian\b',
         [(r'\bgObjectEventGraphicsInfo_%s\b' % c.sym, INFO % (c.sym, c.const, c.sym)) for c in CHARS])
    ptr = OBJ + 'graphics_info_pointers.h'
    edit(root, ptr, r'^extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_HelixOctavian;',
         [(r'^extern .*\bgObjectEventGraphicsInfo_%s;' % c.sym,
           'extern const struct ObjectEventGraphicsInfo gObjectEventGraphicsInfo_%s;\n' % c.sym) for c in CHARS])
    edit(root, ptr, r'^\s*\[OBJ_EVENT_GFX_HELIX_OCTAVIAN\]',
         [(r'^\s*\[OBJ_EVENT_GFX_%s\]' % c.const,
           '    [OBJ_EVENT_GFX_%s] = &gObjectEventGraphicsInfo_%s,\n' % (c.const, c.sym)) for c in CHARS])
    edit(root, MOVE, r'^\s*\{gObjectEventPal_HelixOctavian\b',
         [(r'\{gObjectEventPal_%s\b' % c.sym,
           '    {gObjectEventPal_%s, OBJ_EVENT_PAL_TAG_%s},\n' % (c.sym, c.const)) for c in CHARS])


# ---------------------------------------------------------------- on the maps (only with --place)
LEADERS = {('GlaciaCity_Gym', 'GlaciaCity_Gym_EventScript_Gideon'): 'LEADER_GIDEON',
           ('LumaraCity_Gym', 'LumaraCity_Gym_EventScript_Leader'): 'LEADER_ROYCE',
           ('CloudRidge_Gym', 'CloudRidge_Gym_EventScript_Leader'): 'LEADER_TOBIAS',
           ('Drakeshire_Gym', 'Drakeshire_Gym_EventScript_Leader'): 'LEADER_VENESSA'}
GRUNTS = {'OBJ_EVENT_GFX_ROCKET_M': 'HELIX_GRUNT_M', 'OBJ_EVENT_GFX_ROCKET_F': 'HELIX_GRUNT_F'}


def new_look(name, gfx, script):
    if (name, script) in LEADERS:
        return LEADERS[name, script]
    if name.startswith('AegisRuins') and re.search(r'_EventScript_Vector$', script):
        return 'HELIX_VECTOR'
    return GRUNTS.get(gfx)                               # every ROCKET man/woman outside the old FireRed maps is a Helix grunt


def our_maps(root):
    d = os.path.join(root, 'data/maps')
    for name in sorted(os.listdir(d)):
        p = os.path.join(d, name, 'map.json')
        if not name.endswith('_Frlg') and os.path.exists(p):
            yield name, p


def place(root):
    for name, path in our_maps(root):
        s = open(path, encoding='utf-8', newline='').read()

        def one(m):
            b = m[0]
            g, sc = re.search(r'"graphics_id": "(\w+)"', b), re.search(r'"script": "(\w+)"', b)
            if not g or not sc:
                return b
            look = new_look(name, g[1], sc[1])
            if not look or g[1] == 'OBJ_EVENT_GFX_' + look:
                return b
            print('  %-24s %-48s %s -> %s' % (name, sc[1], g[1][14:], look))
            return b.replace(g[0], '"graphics_id": "OBJ_EVENT_GFX_%s"' % look)
        t = re.sub(r'\{[^{}]*\}', one, s)
        if t != s:
            json.loads(t)
            open(path, 'w', encoding='utf-8', newline='').write(t)


# ---------------------------------------------------------------- checks
OLD_MAPS = ('SecretBase', 'ContestHall', 'BattleFrontier', 'Littleroot', 'UnionRoom', 'Route1', 'Inside')   # Emerald leftovers


def check(root):
    read = lambda p: open(os.path.join(root, p), encoding='utf-8').read()
    s, bad = read(CONSTS), []
    tags = re.findall(r'^#define (OBJ_EVENT_PAL_TAG_\w+)\s+(0x[0-9A-Fa-f]+)\b', s, re.M)
    seen = {}
    for n, v in tags:
        seen.setdefault(int(v, 16), []).append(n)
    ours = {'OBJ_EVENT_PAL_TAG_' + c.const for c in CHARS}
    bad += ['palette number used twice: %s' % n for n in seen.values() if len(n) > 1 and ours & set(n)]
    table = re.search(r'sObjectEventSpritePalettes\[\] = \{(.*?)^\};', read(MOVE), re.S | re.M)[1]
    rows = len(re.findall(r'^\s*\{g', table, re.M))
    if rows > 254:
        bad.append('palette table has %d rows, the game can only search 254' % rows)
    for c in CHARS:
        im = Image.open(os.path.join(root, PIC % c.file))
        a = im.load()
        if im.size != (288, 32) or im.mode != 'P' or max(im.get_flattened_data()) > 15:
            bad.append(c.file + ': wrong size or too many colours')
        pal = [tuple(map(int, l.split())) for l in read(PAL % c.file).split('\n')[3:19]]
        if [v for k in pal for v in k] != im.getpalette()[:48]:
            bad.append(c.file + ': .pal and .png differ')
        for i, f in enumerate(FRAMES):
            px = {(x, y) for x in range(32) for y in range(32) if a[i * 32 + x, y]}
            low = max(y for _, y in px)
            want = 31 if f[0] in 'SN' and f[1] != '0' else 30
            if low != want:
                bad.append('%s %s: feet on line %d, not %d' % (c.file, f, low, want))
            groups = []
            while px:
                todo, g = [px.pop()], 1
                while todo:
                    x, y = todo.pop()
                    for q in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                        if q in px:
                            px.remove(q)
                            todo.append(q)
                            g += 1
                groups.append(g)
            if len(groups) > 1:
                bad.append('%s %s: loose dots %s' % (c.file, f, sorted(groups)))
    ptr, info = read(OBJ + 'graphics_info_pointers.h'), read(OBJ + 'graphics_info.h')
    pal_of = dict(re.findall(r'gObjectEventGraphicsInfo_(\w+) = \{.*?\.paletteTag = (\w+)', info, re.S))
    gfx = {g: pal_of.get(i, i) for g, i in re.findall(r'\[(OBJ_EVENT_GFX_\w+)\]\s*=\s*&gObjectEventGraphicsInfo_(\w+)', ptr)}
    print('colour sets needed at once (people loaded around the player; 16 fit, the player and effects need up to 5):')
    for name, path in our_maps(root):
        ev = json.load(open(path)).get('object_events') or []
        best = (0, None, ())
        for px in {o['x'] + d for o in ev for d in (-10, 9)}:       # the game loads x-9..x+10, y-7..y+9
            for py in {o['y'] + d for o in ev for d in (-9, 7)}:
                near = [o for o in ev if px - 9 <= o['x'] <= px + 10 and py - 7 <= o['y'] <= py + 9]
                t = {gfx.get(o['graphics_id'], o['graphics_id']) for o in near}
                if len(t) > best[0]:
                    best = len(t), (px, py), sorted(t)
        if name.startswith(OLD_MAPS):
            continue
        if best[0] >= 6 or any(new_look(name, o['graphics_id'], o['script']) or 'HELIX' in o['graphics_id'] for o in ev):
            print('  %-26s %2d people sets%s' % (name, best[0], '   <-- TOO MANY' if best[0] > 11 else '   tight' if best[0] > 9 else ''))
    n = len(re.findall(r'^\s*OBJ_EVENT_GFX_\w+,', s, re.M))
    print('palette table rows: %d of 254; walking sprite ids: about %d (ids are 16-bit, limit 65519)' % (rows, n))
    print('\n'.join('PROBLEM ' + b for b in bad) or 'checks passed')
    return not bad


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--art', action='store_true', help='pictures only')
    ap.add_argument('--place', action='store_true', help='also put the new sprites on our maps')
    ap.add_argument('--check', action='store_true', help='only look, change nothing')
    ap.add_argument('--root', default=HERE)
    o = ap.parse_args()
    if not o.check:
        art(o.root)
        if not o.art:
            code(o.root)
        if o.place:
            place(o.root)
    if not o.art:
        sys.exit(not check(o.root))
