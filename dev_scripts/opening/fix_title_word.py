"""Redraw the word POKéMON on the title logo (graphics/title_screen_helix/logo.png) with clear letters. Safe to re-run."""
import struct
from PIL import Image
G = {'P': '#######.|########|###..###|###..###|########|#######.|###.....|###.....|###.....|###.....',
     'O': '.######.|########|###..###|###..###|###..###|###..###|###..###|###..###|########|.######.',
     'K': '###..###|###.####|#######.|######..|#####...|#####...|######..|#######.|###.####|###..###',
     'E': '########|########|###.....|###.....|#######.|#######.|###.....|###.....|########|########',
     'M': '###....###|####..####|##########|##########|###.##.###|###.##.###|###....###|###....###|###....###|###....###',
     'N': '###...###|####..###|#####.###|#########|#########|###.#####|###..####|###...###|###...###|###...###'}
ACCENT = '...###|..###.|.###..'
P = 'graphics/title_screen_helix/logo.png'
B = 'graphics/title_screen_helix/logo.bin'
sheet = Image.open(P); pal = sheet.getpalette(); sp = sheet.load(); tw = sheet.width // 8
raw = struct.unpack('<1024H', open(B, 'rb').read())
im = Image.new('P', (256, 256)); px = im.load()          # the logo as it looks on screen
for i, v in enumerate(raw):
    t = v & 0x3ff
    for y in range(8):
        for x in range(8):
            px[i % 32 * 8 + x, i // 32 * 8 + y] = sp[t % tw * 8 + (7 - x if v & 0x400 else x), t // tw * 8 + (7 - y if v & 0x800 else y)] % 16
def idx(want):       # nearest palette entry
    return min(range(1, 16), key=lambda i: sum((pal[i * 3 + k] - want[k]) ** 2 for k in range(3)))
light = [idx(c) for c in ((236, 236, 252), (208, 208, 236), (176, 176, 220))]
dark, purple = idx((24, 16, 32)), idx((80, 24, 120))
TOP, LEFT, GAP = 15, 14, 2        # letters start under the accent
fill = {}
x = LEFT
for ch in 'POKEMON':
    rows = G[ch].split('|')
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c == '#': fill[(x + i, TOP + j)] = light[0 if j < 4 else 1 if j < 7 else 2]
    if ch == 'E':
        for j, r in enumerate(ACCENT.split('|')):
            for i, c in enumerate(r):
                if c == '#': fill[(x + 1 + i, TOP - 4 + j)] = light[0]
    x += len(rows[0]) + GAP
for y in range(0, 28):          # wipe the old word (SHINING starts lower)
    for q in range(256):
        px[q, y] = 0
H = 28
out = {(a + i, b + j) for a, b in fill for i in (-1, 0, 1) for j in (-1, 0, 1)} - set(fill)
sh = {(a + 2, b + 2) for a, b in fill} - set(fill) - out
for (a, b), c in list({p: purple for p in sh}.items()) + list({p: dark for p in out}.items()) + list(fill.items()):
    if 0 <= a < 256 and 0 <= b < H: px[a, b] = c
tiles, out = {bytes(64): 0}, []
for ty in range(32):
    for tx in range(32):
        t = bytes(px[tx * 8 + x, ty * 8 + y] for y in range(8) for x in range(8))
        out.append((0x1000 if any(t) else 0) | tiles.setdefault(t, len(tiles)))
assert len(tiles) <= 112, len(tiles)                      # LOGO_TILE_COUNT in src/title_screen_helix.c
new = Image.new('P', (128, 56)); new.putpalette(pal[:48]); n = new.load()
for t, k in tiles.items():
    for q in range(64):
        n[k % 16 * 8 + q % 8, k // 16 * 8 + q // 8] = t[q]
new.save(P, bits=4)
open(B, 'wb').write(struct.pack('<1024H', *out))
print(len(tiles), 'tiles'); show = im.copy(); show.putpalette(pal[:48]); show.crop((0, 0, 240, 90)).convert('RGB').resize((960, 360), 0).save('/tmp/title_word.png')
