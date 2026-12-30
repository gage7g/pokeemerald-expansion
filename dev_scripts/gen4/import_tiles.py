#!/usr/bin/env python3
"""Put the Gen 4 tile pack into the game as new tile sets (the FireRed ones stay as they are).
   gTileset_G4Main<Biome>  primary;   gTileset_G4<Set><Biome>  secondary.   Biome '' = normal colours.
Tiles: see dev_scripts/gen4/CREDITS.txt. Run from the repo root; safe to run again."""
import os, re, struct, sys
sys.path.insert(0, 'dev_scripts/gen4')
from PIL import Image
import refs, biomes, anims
from gen4map import CL
USED = [  # (secondary number, biome): keep in step with the maps
    (61, ''), (1, ''), (5, 'Marsh'), (58, 'Marsh'), (3, 'Canyon'), (61, 'Canyon'), (61, 'Ash'), (58, ''), (4, 'Snow'), (38, 'Snow'), (8, 'Desert'), (9, 'Desert'),
    (11, ''), (4, ''), (3, 'Highland'), (2, 'Autumn'), (10, 'Autumn'), (9, 'Ash'), (3, ''), (2, ''), (6, ''), (7, ''), (61, 'Autumn')]


def pal(path, cols):
    open(path, 'w', newline='\r\n').write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in cols))


def tiles(path, ts):
    n = len(ts.tiles)
    im = Image.new('P', (128, n // 16 * 8))
    im.putpalette(sum(([i * 17] * 3 for i in range(16)), []))
    px = im.load()
    for k, t in enumerate(ts.tiles):
        for y in range(8):
            for x in range(8):
                px[k % 16 * 8 + x, k // 16 * 8 + y] = t[y][x]
    im.save(path, bits=4)


# The pack uses FireRed behaviour numbers; the game (expansion) numbers these differently: strength button, ice, rock stairs, fast water, fall hole, signpost
MB = {0x20: 0x23, 0x23: 0x20, 0x2a: 'MB_ROCK_STAIRS', 0x11: 'MB_FAST_WATER', 0x66: 'MB_MT_PYRE_HOLE', 0x84: 'MB_SIGNPOST'}
DRIFT = set(range(0x2f3, 0x2f6)) | {0x2f8, 0x2f9, 0x2fb, 0x2fc, 0x2fd, 0x300, 0x301, 0x303, 0x304, 0x305}


def attributes(n):
    """Metatile attributes of set n with the game's behaviour numbers. Seafoam (38) is used outdoors: only its snowdrifts have wild Pokemon."""
    names = [l.split(',')[0].strip() for l in open('include/constants/metatile_behaviors.h') if l.startswith('    MB_')]
    out = []
    for i, a in enumerate((refs.sec(n) if n else refs.P).attr):
        b = MB.get(a & 0x1ff, a & 0x1ff)
        b = names.index(b) if isinstance(b, str) else b
        if not n and b == 0 and CL.get(i) in ('w', 'W'):      # the pack left ponds without water behaviour: no Surf
            b = names.index('MB_POND_WATER' if CL[i] == 'w' else 'MB_OCEAN_WATER')
        if n == 38 and b == 8 and i + 640 not in DRIFT: b = 0
        out.append(a & ~0x1ff | b)
    return out


def main():
    gfx, meta, hdr = (open('src/data/tilesets/%s.h' % f).read() for f in ('graphics', 'metatiles', 'headers'))
    def shared(kind, folder, sym, ts):
        nonlocal gfx, meta
        d = 'data/tilesets/%s/%s' % (kind, folder)
        os.makedirs(d, exist_ok=True)
        tiles(d + '/tiles.png', ts)
        open(d + '/metatiles.bin', 'wb').write(b''.join(struct.pack('<8H', *m) for m in ts.meta))
        open(d + '/metatile_attributes.bin', 'wb').write(struct.pack('<%dI' % ts.count, *attributes(int(ts is not refs.P) and next(k for k in refs.SECS if refs.sec(k) is ts))))
        if 'gTilesetTiles_%s[]' % sym not in gfx:
            gfx += TILE % (sym, d)
        if 'gMetatiles_%s[]' % sym not in meta:
            meta += META % (sym, d, sym, d)
    def one(kind, folder, sym, base, pals, second):
        nonlocal gfx, hdr
        d = 'data/tilesets/%s/%s/palettes' % (kind, folder)
        os.makedirs(d, exist_ok=True)
        for i in range(16):
            pal('%s/%02d.pal' % (d, i), pals[i] if i < 13 else [(0, 0, 0)] * 16)
        if 'gTilesetPalettes_%s[]' % sym not in gfx:
            gfx += '\nconst u16 ALIGNED(4) gTilesetPalettes_%s[][16] =\n{\n%s};\n' % (sym, ''.join(
                '    INCGFX_U16("%s/%02d.pal", ".gbapal"),\n' % (d, i) for i in range(16)))
        if 'gTileset_%s =' % sym not in hdr:
            hdr += HEAD % (sym, 'TRUE' if second else 'FALSE', base, sym, base, base, 'NULL' if second else CALLBACK)
    shared('primary', 'g4_main', 'G4Main', refs.P)
    for b in [''] + list(biomes.ALL):
        f = biomes.ALL.get(b, lambda p, i, c: c)
        one('primary', 'g4_main' + b.lower(), 'G4Main' + b, 'G4Main', [[f(p, i, c) for i, c in enumerate(r)] for p, r in enumerate(refs.P.pals)], False)
    for n, b in USED:
        name = refs.SECS[n]; f = biomes.ALL.get(b, lambda p, i, c: c); ts = refs.sec(n)
        shared('secondary', 'g4_' + name.lower(), 'G4' + name, ts)
        one('secondary', 'g4_' + name.lower() + b.lower(), 'G4' + name + b, 'G4' + name, [[f(p, i, c) for i, c in enumerate(r)] for p, r in enumerate(ts.pals)], True)
    # sets imported before the water moved: give them the callback too
    hdr = re.sub(r'(gTileset_G4Main\w* =\n\{[^}]*?\.callback = )\w+,', r'\g<1>%s,' % CALLBACK, hdr)
    anims.write()
    for f, s in (('graphics', gfx), ('metatiles', meta), ('headers', hdr)):
        open('src/data/tilesets/%s.h' % f, 'w').write(s)


g = open('src/data/tilesets/graphics.h').read()
m = open('src/data/tilesets/metatiles.h').read()
line = re.search(r'^const u32 (?:ALIGNED\(4\) )?gTilesetTiles_CeladonGym\[\].*$', g, re.M).group(0)
TILE = '\n' + line.replace('gTilesetTiles_CeladonGym', 'gTilesetTiles_%s').replace(re.search(r'"([^"]+)/tiles\.png"', line).group(1), '%s') + '\n'
a = re.search(r'^.*gMetatiles_General_Frlg\[\].*$', m, re.M).group(0)
b = re.search(r'^.*gMetatileAttributes_General_Frlg\[\].*$', m, re.M).group(0)
META = '\n' + a.replace('General_Frlg', '%s').replace('data/tilesets/primary/general_frlg', '%s') + '\n' + b.replace('General_Frlg', '%s').replace('data/tilesets/primary/general_frlg', '%s') + '\n'
HEAD = '''
const struct Tileset gTileset_%s =
{
    .isCompressed = TRUE,
    .isSecondary = %s,
    .tiles = gTilesetTiles_%s,
    .palettes = gTilesetPalettes_%s,
    .metatiles = gMetatiles_%s,
    .metatileAttributes = gMetatileAttributes_%s,
    .callback = %s,
};
'''
CALLBACK = 'InitTilesetAnim_G4Main'      # moving water, see anims.py and src/tileset_anims.c
if __name__ == '__main__':
    print(TILE, META); main()
