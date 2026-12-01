#!/usr/bin/env python3
"""Shining Helix: turns the approved overworld sheets in docs/character_designs (64x64 cells,
rows down/left/right/up) into GBA 32x32 object event sprites (9 frames) with 16-color palettes.
Some sheets use the Eevee Expo overworld pack by Poltergeist / Coffee Cup as a base (credit them).
Run from the repo root."""
from PIL import Image

CHARS = {
    'helix_octavian': '19_Boss_Octavian_Vireo',
    'helix_codon': '20_Admin_Codon',
    'helix_gene': '21_Admin_Gene',
    'helix_locus': '22_Admin_Locus',
    'prof_almond': '17_Professor_Almond',
    'rival_tyler': '08_Gym_8_Tyler',
}
# GBA frame order: face S, N, W, walk S1, S2, N1, N2, W1, W2  (sheet row, col, mirrored)
FRAMES = [(0, 0, 0), (3, 0, 0), (1, 0, 0), (0, 1, 0), (0, 3, 0), (3, 1, 0), (3, 3, 0), (1, 1, 0), (1, 3, 0)]
# Gym leader sheets: 32x32 cells, 2 per row: N, N walk / S, S walk / W, W walk / W walk 2
CHARS_GYM = {'helix_apollo': '04_Gym_4_Apollo_Jones'}
FRAMES_GYM = [(1, 0, 0), (0, 0, 0), (2, 0, 0), (1, 1, 0), (1, 1, 1), (0, 1, 0), (0, 1, 1), (2, 1, 0), (3, 0, 0)]

# 3-column gym leader sheets: rows N / S / W / E, columns stand, walk 1, walk 2
CHARS_GYM3 = {'leader_brooks_ow': '01_Gym_1_Brooks_Reyes'}
FRAMES_GYM3 = [(1, 0, 0), (0, 0, 0), (2, 0, 0), (1, 1, 0), (1, 2, 0), (0, 1, 0), (0, 2, 0), (2, 1, 0), (2, 2, 0)]

# loose sheets (sprites not on a fixed grid): rows down/left/right/up, found by their transparent gaps
CHARS_LOOSE = {'leader_marley_ow': '02_Gym_2_Marley_Thorne'}

def _runs(proj):
    out, start = [], None
    for i, v in enumerate(list(proj) + [0]):
        if v and start is None:
            start = i
        if not v and start is not None:
            out.append((start, i - 1))
            start = None
    return out

def loose_cells(sheet):
    im = Image.open('docs/character_designs/%s.png' % sheet).convert('RGBA')
    a = im.split()[3].load()
    W, H = im.size
    cols = _runs([any(a[x, y] for y in range(H)) for x in range(W)])
    rows = _runs([any(a[x, y] for x in range(W)) for y in range(H)])
    cells = {}
    for r, (y0, y1) in enumerate(rows):
        for c, (x0, x1) in enumerate(cols):
            spr = im.crop((x0, y0, x1 + 1, y1 + 1))
            cell = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
            cell.paste(spr, ((32 - spr.width) // 2, 32 - spr.height))
            cells[(r, c)] = cell
    return cells

jobs = [(n, s, 64, FRAMES) for n, s in CHARS.items()] + [(n, s, 32, FRAMES_GYM) for n, s in CHARS_GYM.items()] + \
       [(n, s, 32, FRAMES_GYM3) for n, s in CHARS_GYM3.items()]
jobs += [(n, s, 0, FRAMES) for n, s in CHARS_LOOSE.items()]
for name, sheet, size, frames in jobs:
    im = Image.open('docs/character_designs/%s.png' % sheet).convert('RGBA')
    strip = Image.new('RGBA', (32 * len(frames), 32), (0, 0, 0, 0))
    loose = loose_cells(sheet) if size == 0 else None
    for i, (r, c, flip) in enumerate(frames):
        if loose:
            cell = loose[(r, c)]
        else:
            cell = im.crop((c * size, r * size, c * size + size, r * size + size)).resize((32, 32), Image.NEAREST)
        if flip:
            cell = cell.transpose(Image.FLIP_LEFT_RIGHT)
        strip.paste(cell, (i * 32, 0))
    # 15 colors + transparent
    rgb = Image.new('RGB', strip.size, (0, 0, 0))
    rgb.paste(strip, mask=strip.split()[3])
    opaque = [p[:3] for p in strip.getdata() if p[3] >= 128]
    sample = Image.new('RGB', (len(opaque), 1))
    sample.putdata(opaque)
    q = sample.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    qpal = q.getpalette()[:45]
    cols = [(qpal[i * 3], qpal[i * 3 + 1], qpal[i * 3 + 2]) for i in range(15)]
    out = Image.new('P', strip.size, 0)
    op = out.load()
    sp = strip.load()
    for y in range(strip.height):
        for x in range(strip.width):
            r, g, b, a = sp[x, y]
            if a >= 128:
                op[x, y] = 1 + min(range(15), key=lambda k: (cols[k][0] - r) ** 2 + (cols[k][1] - g) ** 2 + (cols[k][2] - b) ** 2)
    pal = [(115, 197, 164)] + cols
    out.putpalette([v for c in pal for v in c] + [0] * (768 - 48))
    out.save('graphics/object_events/pics/people/%s.png' % name)
    with open('graphics/object_events/palettes/%s.pal' % name, 'w') as f:
        f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in pal))
    print('wrote', name)
