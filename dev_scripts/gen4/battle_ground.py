"""Battle backgrounds in the colours of the land you stand on: no green lawn in the snow or in the red canyon.
Makes graphics/battle_environment/<biome>/{plain,grass}.pal with the same colour rules as the map tiles (biomes.py) and
src/data/battle_ground_pals.h, the list battle_bg.c looks in. Safe to run twice."""
import os, re, sys
sys.path.insert(0, 'dev_scripts/gen4')
import biomes
D = 'graphics/battle_environment/'
SETS = ['Snow', 'Marsh', 'Canyon', 'Desert', 'Ash', 'Autumn', 'Night']


def soft(c, k):                  # keep the light, soft look battle backgrounds have
    return tuple(int(a + (255 - a) * k) for a in c)


def main():
    h = '// Made by dev_scripts/gen4/battle_ground.py\n'
    rows = ''
    for n in SETS:
        os.makedirs(D + n.lower(), exist_ok=True)
        for src, kind in (('plain', 'plain'), ('tall_grass', 'grass')):
            ls = open(D + src + '/palette.pal').read().split('\n')
            out = ls[:3]
            for i, l in enumerate(ls[3:]):
                if not l.strip(): continue
                c = tuple(map(int, l.split()))
                if c != (0, 0, 0): c = biomes.ALL[n](9, i % 16, c)
                if c != (0, 0, 0) and n in ('Canyon', 'Ash'): c = soft(c, .18)
                if c != (0, 0, 0) and n == 'Snow':     # else ground and platform are both plain white
                    o = tuple(map(int, l.split())); t = 1 - (.3 * o[0] + .59 * o[1] + .11 * o[2]) / 255
                    c = tuple(max(0, int(a - t * k)) for a, k in zip(c, (170, 110, 40)))
                out.append('%d %d %d' % tuple(c))
            open(D + n.lower() + '/' + kind + '.pal', 'w').write('\n'.join(out) + '\n')
            h += 'static const u16 sBattleGround_%s_%s[] = INCGFX_U16("%s%s/%s.pal", ".gbapal");\n' % (n, kind.capitalize(), D, n.lower(), kind)
        rows += '    {&gTileset_G4Main%s, sBattleGround_%s_Plain, sBattleGround_%s_Grass},\n' % (n, n, n)
    h += '\n' + ''.join('extern const struct Tileset gTileset_G4Main%s;\n' % n for n in SETS)
    h += '\nstatic const struct { const struct Tileset *tileset; const u16 *plain; const u16 *grass; } sBattleGrounds[] =\n{\n' + rows + '};\n'
    open('src/data/battle_ground_pals.h', 'w').write(h)


main()
