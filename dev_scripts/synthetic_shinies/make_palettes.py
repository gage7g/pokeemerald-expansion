#!/usr/bin/env python3
"""Shining Helix: generates the synthetic shiny palettes (Helix's lab-made shinies).

Run from the repo root:  python3 dev_scripts/synthetic_shinies/make_palettes.py
Writes synthetic.pal next to each species' normal.pal.

Recipes
  drift : the official shiny colors with every saturated color pushed to a "wrong" hue, and the
          whites and greys tinted violet (the Deoxys DNA signature every synthetic shiny shares).
  navy  : a deep navy body with icy cyan accents (Octavian's Mewtwo clones).
"""
import colorsys, os, sys

ROOT = 'graphics/pokemon'

# (folder relative to graphics/pokemon, species constants, recipe). Whole evolution lines are
# included so every stage of a Helix Pokemon can be synthetic.
SPECIES = [
    # Octavian's Mewtwo clones
    ('mewtwo', ['MEWTWO'], 'navy'), ('mewtwo/mega_x', ['MEWTWO_MEGA_X'], 'navy'), ('mewtwo/mega_y', ['MEWTWO_MEGA_Y'], 'navy'),
    # Octavian's team
    ('beldum', ['BELDUM'], 'drift'), ('metang', ['METANG'], 'drift'), ('metagross', ['METAGROSS'], 'drift'),
    ('metagross/mega', ['METAGROSS_MEGA'], 'drift'),
    ('minior', ['MINIOR_METEOR_' + c for c in ('RED', 'ORANGE', 'YELLOW', 'GREEN', 'BLUE', 'INDIGO', 'VIOLET')], 'drift'),
    ('minior/core/red', ['MINIOR_CORE_RED'], 'drift'),
    ('staryu', ['STARYU'], 'drift'), ('starmie', ['STARMIE'], 'drift'), ('starmie/mega', ['STARMIE_MEGA'], 'drift'),
    ('porygon', ['PORYGON'], 'drift'), ('porygon2', ['PORYGON2'], 'drift'), ('porygon_z', ['PORYGON_Z'], 'drift'),
    ('type_null', ['TYPE_NULL'], 'drift'), ('silvally', ['SILVALLY_NORMAL'], 'drift'), ] + [('silvally/' + t, ['SILVALLY_' + t.upper()], 'drift') for t in (
        'bug', 'dark', 'dragon', 'electric', 'fairy', 'fighting', 'fire', 'flying', 'ghost', 'grass',
        'ground', 'ice', 'poison', 'psychic', 'rock', 'steel', 'water')] + [
    # Gene
    ('zubat', ['ZUBAT'], 'drift'), ('golbat', ['GOLBAT'], 'drift'), ('crobat', ['CROBAT'], 'drift'),
    ('nidoran_m', ['NIDORAN_M'], 'drift'), ('nidorino', ['NIDORINO'], 'drift'), ('nidoking', ['NIDOKING'], 'drift'),
    ('weedle', ['WEEDLE'], 'drift'), ('kakuna', ['KAKUNA'], 'drift'), ('beedrill', ['BEEDRILL'], 'drift'),
    ('beedrill/mega', ['BEEDRILL_MEGA'], 'drift'),
    # Locus
    ('baltoy', ['BALTOY'], 'drift'), ('claydol', ['CLAYDOL'], 'drift'),
    ('silicobra', ['SILICOBRA'], 'drift'), ('sandaconda', ['SANDACONDA'], 'drift'),
    ('trapinch', ['TRAPINCH'], 'drift'), ('vibrava', ['VIBRAVA'], 'drift'), ('flygon', ['FLYGON'], 'drift'),
    ('golett', ['GOLETT'], 'drift'), ('golurk', ['GOLURK'], 'drift'), ('golurk/mega', ['GOLURK_MEGA'], 'drift'),
    # Vector
    ('grubbin', ['GRUBBIN'], 'drift'), ('charjabug', ['CHARJABUG'], 'drift'), ('vikavolt', ['VIKAVOLT'], 'drift'),
    ('rotom', ['ROTOM'], 'drift'), ('rotom/wash', ['ROTOM_WASH'], 'drift'),
    ('magnemite', ['MAGNEMITE'], 'drift'), ('magneton', ['MAGNETON'], 'drift'), ('magnezone', ['MAGNEZONE'], 'drift'),
    ('mareep', ['MAREEP'], 'drift'), ('flaaffy', ['FLAAFFY'], 'drift'), ('ampharos', ['AMPHAROS'], 'drift'),
    ('ampharos/mega', ['AMPHAROS_MEGA'], 'drift'),
    # Codon
    ('honedge', ['HONEDGE'], 'drift'), ('doublade', ['DOUBLADE'], 'drift'),
    ('aegislash', ['AEGISLASH_SHIELD'], 'drift'), ('aegislash/blade', ['AEGISLASH_BLADE'], 'drift'),
    ('mawile', ['MAWILE'], 'drift'), ('mawile/mega', ['MAWILE_MEGA'], 'drift'),
    # Prison-break partners
    ('aron', ['ARON'], 'drift'), ('lairon', ['LAIRON'], 'drift'), ('aggron', ['AGGRON'], 'drift'), ('aggron/mega', ['AGGRON_MEGA'], 'drift'),
    ('meditite', ['MEDITITE'], 'drift'), ('medicham', ['MEDICHAM'], 'drift'), ('medicham/mega', ['MEDICHAM_MEGA'], 'drift'),
    ('larvitar', ['LARVITAR'], 'drift'), ('pupitar', ['PUPITAR'], 'drift'), ('tyranitar', ['TYRANITAR'], 'drift'),
    ('tyranitar/mega', ['TYRANITAR_MEGA'], 'drift'),
    ('riolu', ['RIOLU'], 'drift'), ('lucario', ['LUCARIO'], 'drift'), ('lucario/mega', ['LUCARIO_MEGA'], 'drift'),
    # Post-game
    ('genesect', ['GENESECT'], 'drift'),
    # Grunt aces
    ('poochyena', ['POOCHYENA'], 'drift'), ('mightyena', ['MIGHTYENA'], 'drift'),
    ('koffing', ['KOFFING'], 'drift'), ('weezing', ['WEEZING'], 'drift'), ('weezing/galar', ['WEEZING_GALAR'], 'drift'),
    ('stunky', ['STUNKY'], 'drift'), ('skuntank', ['SKUNTANK'], 'drift'),
    ('scyther', ['SCYTHER'], 'drift'), ('scizor', ['SCIZOR'], 'drift'), ('scizor/mega', ['SCIZOR_MEGA'], 'drift'),
    ('kleavor', ['KLEAVOR'], 'drift'),
]

VIOLET = (150, 70, 210)


def read_pal(path):
    lines = open(path).read().split()
    n = int(lines[2])
    vals = list(map(int, lines[3:3 + n * 3]))
    return [tuple(vals[i:i + 3]) for i in range(0, n * 3, 3)]


def write_pal(path, cols):
    with open(path, 'w', newline='\r\n') as f:
        f.write('JASC-PAL\n0100\n16\n')
        for c in cols:
            f.write('%d %d %d\n' % c)


def hls(c):
    return colorsys.rgb_to_hls(*(v / 255 for v in c))


def rgb(h, l, s):
    return tuple(max(0, min(255, round(v * 255))) for v in colorsys.hls_to_rgb(h % 1.0, l, s))


def mix(a, b, t):
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def hue_dist(a, b):
    d = abs(a - b) % 1.0
    return min(d, 1 - d)


def drift(normal, shiny):
    out = [shiny[0]]
    for i in range(1, len(shiny)):
        c = shiny[i]
        h, l, s = hls(c)
        if l < 0.12:                       # outlines stay
            out.append(c)
        elif s < 0.18 or l > 0.92:          # whites and greys: violet DNA tint
            out.append(contrast(mix(c, VIOLET, 0.28 if l > 0.6 else 0.2), 1.0))
        else:                               # colors: pushed to a wrong hue
            nh = hls(normal[i])[0]
            new_h = h + 0.19
            if hue_dist(new_h, nh) < 0.1:
                new_h += 0.17
            out.append(contrast(rgb(new_h, l, min(1.0, s * 1.15)), 1.3))
    return out


def navy(normal, shiny):
    # light, unsaturated colors (the body) become a navy ramp by brightness;
    # saturated colors (tail, eyes, Mega accents) become icy cyan by brightness.
    # Pure whites (the eyes) stay bright, and red eyes (Mega Y) glow red.
    out = [normal[0]]
    for c in normal[1:]:
        h, l, s = hls(c)
        if l < 0.08:
            out.append(c)
        elif l >= 0.935:
            out.append((236, 248, 255))
        elif s > 0.5 and (h < 0.04 or h > 0.96):
            out.append(rgb(0.97, 0.45 + l * 0.25, 1.0))
        elif s < 0.35 or l > 0.85:
            out.append(rgb(0.625, 0.05 + l * 0.52, 0.72))
        else:
            out.append(rgb(0.52, 0.25 + l * 0.6, 0.95))
    return out


def contrast(c, sat_boost):
    # pushes lightness away from the middle and boosts saturation, so the colors read clearly
    h, l, s = hls(c)
    l = min(0.94, max(0.1, 0.5 + (l - 0.5) * 1.22))
    return rgb(h, l, min(1.0, s * sat_boost))


def main():
    os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
    decls, cases = [], []
    for folder, species, recipe in SPECIES:
        d = os.path.join(ROOT, folder)
        normal = read_pal(os.path.join(d, 'normal.pal'))
        shiny_path = os.path.join(d, 'shiny.pal')
        if not os.path.exists(shiny_path):  # Minior cores share one shiny palette
            shiny_path = os.path.join(os.path.dirname(d), 'shiny.pal')
        shiny = read_pal(shiny_path)
        cols = navy(normal, shiny) if recipe == 'navy' else drift(normal, shiny)
        write_pal(os.path.join(d, 'synthetic.pal'), cols)
        name = 'sSyntheticPal_' + ''.join(p.capitalize() for p in folder.replace('/', '_').split('_'))
        decls.append('static const u16 %s[] = INCGFX_U16("%s/synthetic.pal", ".gbapal");' % (name, d))
        cases.append(''.join('    case SPECIES_%s:\n' % sp for sp in species) + '        return %s;' % name)
    with open('src/data/synthetic_shinies.h', 'w') as f:
        f.write('// Generated by dev_scripts/synthetic_shinies/make_palettes.py. Do not edit by hand.\n\n')
        f.write('\n'.join(decls) + '\n\n')
        f.write('static const u16 *GetSyntheticShinyPaletteInternal(enum Species species)\n{\n    switch (species)\n    {\n')
        f.write('\n'.join(cases) + '\n    default:\n        return NULL;\n    }\n}\n')
    print('wrote', len(SPECIES), 'palettes')


if __name__ == '__main__':
    main()
