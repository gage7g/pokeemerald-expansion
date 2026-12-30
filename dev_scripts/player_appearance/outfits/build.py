#!/usr/bin/env python3
"""Shining Helix: draws the six extra player outfits (all states) and their palettes.

    python3 dev_scripts/player_appearance/outfits/build.py            # PNGs and palettes only
    python3 dev_scripts/player_appearance/outfits/build.py --sheets /tmp/outfits   # plus preview sheets

Art: heads.py (hair and faces), bodies.py (poses), outfits.py (colours, clothing maps, details), art.py (assembly).
Nothing here touches the game's code; hook.py does that, and only with --hook.
"""
import argparse, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art
from outfits import OUTFITS, SLOT

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
PICS = 'graphics/object_events/pics/people'
PALS = 'graphics/object_events/palettes'

# file -> poses, in the order the game's animations expect (32x32 frames)
STATES = {
    'walk': 'S N W S1 S2 N1 N2 W1 W2',
    'run': 'RS0 RS1 RS2 RN0 RN1 RN2 RW0 RW1 RW2',
    'surf': 'SS SN SW',
    'item': 'I0 I1 I2 I3 I4 I5 I6 I7 I8',
    'fish': 'F0 F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11',
    'bike': 'BS0 BN0 BW0 BS1 BS2 BN1 BN2 BW1 BW2',
    'vs_seeker_bike': 'V0 V1 V2 V3 V4 V5',
}


def palette(outfit):
    """16 colours, rounded to what the GBA can show (5 bits per channel)."""
    pal = [(112, 200, 160)] + [None] * 15
    for role, c in OUTFITS[outfit]['colors'].items():
        pal[SLOT[role]] = tuple(min(248, (v + 4) // 8 * 8) for v in c)
    assert None not in pal
    return pal


def picture(outfit, pose):
    f = art.draw(outfit, pose)
    im = Image.new('P', (32, 32))
    im.putpalette(sum(map(list, palette(outfit)), []))
    im.putdata([SLOT[c] for r in f.px for c in r])
    return im


def build():
    for o in OUTFITS:
        d = os.path.join(ROOT, PICS, 'player_' + o)
        os.makedirs(d, exist_ok=True)
        for state, poses in STATES.items():
            poses = poses.split()
            sheet = Image.new('P', (32 * len(poses), 32))
            sheet.putpalette(sum(map(list, palette(o)), []))
            for i, p in enumerate(poses):
                sheet.paste(picture(o, p), (32 * i, 0))
            sheet.save(os.path.join(d, state + '.png'), bits=4)
        with open(os.path.join(ROOT, PALS, f'player_{o}.pal'), 'w', newline='') as f:
            f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in palette(o)))
    print('wrote', len(OUTFITS) * len(STATES), 'pictures and', len(OUTFITS), 'palettes')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--sheets', metavar='DIR')
    a = ap.parse_args()
    build()
    if a.sheets:
        import sheets
        sheets.write(a.sheets)
