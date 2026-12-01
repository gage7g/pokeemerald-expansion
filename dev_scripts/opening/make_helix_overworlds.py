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
}
# GBA frame order: face S, N, W, walk S1, S2, N1, N2, W1, W2  (sheet row, col)
FRAMES = [(0, 0), (3, 0), (1, 0), (0, 1), (0, 3), (3, 1), (3, 3), (1, 1), (1, 3)]

for name, sheet in CHARS.items():
    im = Image.open('docs/character_designs/%s.png' % sheet).convert('RGBA')
    strip = Image.new('RGBA', (32 * len(FRAMES), 32), (0, 0, 0, 0))
    for i, (r, c) in enumerate(FRAMES):
        cell = im.crop((c * 64, r * 64, c * 64 + 64, r * 64 + 64)).resize((32, 32), Image.NEAREST)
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
