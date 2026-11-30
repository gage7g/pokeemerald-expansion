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

# folder (relative to graphics/pokemon) -> recipe
SPECIES = {
    # Octavian's clones
    'mewtwo': 'navy', 'mewtwo/mega_x': 'navy', 'mewtwo/mega_y': 'navy',
    # Octavian's team
    'metagross': 'drift', 'minior': 'drift', 'minior/core/red': 'drift', 'starmie': 'drift',
    'porygon_z': 'drift', 'silvally/fairy': 'drift',
    # Gene
    'golbat': 'drift', 'nidorino': 'drift', 'crobat': 'drift', 'nidoking': 'drift',
    'beedrill': 'drift', 'beedrill/mega': 'drift',
    # Locus
    'claydol': 'drift', 'sandaconda': 'drift', 'flygon': 'drift', 'golurk': 'drift', 'golurk/mega': 'drift',
    # Vector
    'charjabug': 'drift', 'rotom': 'drift', 'rotom/wash': 'drift', 'magnezone': 'drift',
    'ampharos': 'drift', 'ampharos/mega': 'drift',
    # Codon
    'doublade': 'drift', 'aegislash': 'drift', 'aegislash/blade': 'drift', 'mawile': 'drift', 'mawile/mega': 'drift',
    # Prison-break partners
    'aggron': 'drift', 'aggron/mega': 'drift', 'medicham': 'drift', 'medicham/mega': 'drift',
    'tyranitar': 'drift', 'tyranitar/mega': 'drift', 'lucario': 'drift', 'lucario/mega': 'drift',
    # Post-game
    'genesect': 'drift',
    # Grunt aces
    'mightyena': 'drift', 'weezing': 'drift', 'skuntank': 'drift', 'scizor': 'drift',
}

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
            out.append(mix(c, VIOLET, 0.22 if l > 0.6 else 0.15))
        else:                               # colors: pushed to a wrong hue
            nh = hls(normal[i])[0]
            new_h = h + 0.19
            if hue_dist(new_h, nh) < 0.1:
                new_h += 0.17
            out.append(rgb(new_h, l, min(1.0, s * 1.15)))
    return out


def navy(normal, shiny):
    # light, unsaturated colors (the body) become a navy ramp by brightness;
    # saturated colors (tail, eyes, Mega accents) become icy cyan by brightness.
    out = [normal[0]]
    for c in normal[1:]:
        h, l, s = hls(c)
        if l < 0.08:
            out.append(c)
        elif s < 0.35 or l > 0.85:
            out.append(rgb(0.625, 0.08 + l * 0.42, 0.62))
        else:
            out.append(rgb(0.52, 0.22 + l * 0.55, 0.85))
    return out


def main():
    os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
    for folder, recipe in SPECIES.items():
        d = os.path.join(ROOT, folder)
        normal = read_pal(os.path.join(d, 'normal.pal'))
        shiny_path = os.path.join(d, 'shiny.pal')
        if not os.path.exists(shiny_path):  # Minior cores share one shiny palette
            shiny_path = os.path.join(os.path.dirname(d), 'shiny.pal')
        shiny = read_pal(shiny_path)
        cols = navy(normal, shiny) if recipe == 'navy' else drift(normal, shiny)
        write_pal(os.path.join(d, 'synthetic.pal'), cols)
        print('wrote', os.path.join(d, 'synthetic.pal'))


if __name__ == '__main__':
    main()
