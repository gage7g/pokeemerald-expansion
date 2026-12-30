"""Preview sheets for the owner. Everything is read back from the PNG files that the game would use."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
import build
from outfits import OUTFITS
sys.path.insert(0, os.path.join(build.ROOT, 'dev_scripts', 'player_appearance'))
import make_tables

GRASS, PANEL, INK = (124, 176, 116), (244, 244, 238), (40, 40, 52)
SKIN, HAIR, MAIN, ACCENT = (1, 2, 3), (4, 5, 6), (7, 8, 9), (10, 11)
TONES = {t: make_tables.SKIN_TONES[t] for t in range(1, 4)}
COLORS = {c[0]: c[1:] for c in make_tables.COLORS}
# three choices for each outfit: (main, accent, skin tone or None)
CHOICES = {
    'islander_m': [('Red', 'Blue', 1), ('Purple', 'Yellow', 3), ('Black', 'Red', 2)],
    'islander_f': [('Blue', 'Pink', 2), ('Green', 'Orange', 1), ('Purple', 'Blue', 3)],
    'explorer_m': [('Red', 'Blue', 2), ('Green', 'Orange', 1), ('Black', 'Red', 3)],
    'explorer_f': [('Purple', 'Pink', 1), ('Blue', 'Yellow', 3), ('Black', 'Green', 2)],
    'runner_m': [('Red', 'Yellow', 3), ('Black', 'Green', 2), ('Blue', 'Orange', 1)],
    'runner_f': [('Blue', 'Pink', 2), ('Black', 'Red', 1), ('Green', 'Yellow', 3)],
}


def font(size):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def frame(outfit, state, i, choice=None):
    im = Image.open(os.path.join(build.ROOT, build.PICS, 'player_' + outfit, state + '.png'))
    pal = [tuple(im.getpalette()[k * 3:k * 3 + 3]) for k in range(16)]
    if choice:
        for slots, name in ((MAIN, choice[0]), (ACCENT, choice[1])):
            for s in slots:
                pal[s] = make_tables.recolor(pal[s], *COLORS[name])
        if choice[2]:
            for s, c in zip(SKIN, TONES[choice[2]][-3:]):
                pal[s] = c
    out = Image.new('RGBA', (32, 32))
    px = im.crop((i * 32, 0, i * 32 + 32, 32)).load()
    for y in range(32):
        for x in range(32):
            if px[x, y]:
                out.putpixel((x, y), pal[px[x, y]] + (255,))
    return out


def write(folder):
    big, small = 5, 4
    cw, ch, sw = 26 * big, 30 * big, 26 * small
    colw = 3 * cw + 40
    rowh = 34 + ch + 30 + 30 * small + 24
    im = Image.new('RGB', (2 * colw + 60, 3 * rowh + 84), PANEL)
    d = ImageDraw.Draw(im)
    d.text((24, 18), 'New player outfits', fill=INK, font=font(30))
    d.text((im.width - 24, 28), 'front / side / back, then 3 colour choices', fill=INK, font=font(15), anchor='ra')
    for n, o in enumerate(OUTFITS):
        x, y = 20 + (n % 2) * (colw + 20), 70 + (n // 2) * rowh
        d.text((x + 4, y), f"{n // 2 + 3}. {OUTFITS[o]['title']} ({'boy' if n % 2 == 0 else 'girl'})", fill=INK, font=font(19))
        y += 28
        d.rounded_rectangle((x, y, x + colw - 1, y + ch + 30 * small + 22), 10, fill=GRASS)
        for k, i in enumerate((0, 2, 1)):
            p = frame(o, 'walk', i).crop((3, 2, 29, 32)).resize((cw, ch), 0)
            im.paste(p, (x + 20 + k * cw, y + 4), p)
        for k, c in enumerate(CHOICES[o]):
            p = frame(o, 'walk', 0, c).crop((3, 2, 29, 32)).resize((sw, 30 * small), 0)
            im.paste(p, (x + 20 + k * cw + (cw - sw) // 2, y + ch + 14), p)
    os.makedirs(folder, exist_ok=True)
    im.save(os.path.join(folder, 'outfits.png'))

    s, gap = 3, 26
    order = [(st, len(p.split())) for st, p in build.STATES.items()]
    rows = [[('walk', 9)], [('run', 9)], [('surf', 3), ('vs_seeker_bike', 6)], [('item', 9)], [('fish', 12)], [('bike', 9)]]
    bw = 12 * 32 * s
    bh = len(rows) * (32 * s + 4) + gap
    im = Image.new('RGB', (110 + bw * 2 + 40, bh * 3 + 20), PANEL)
    d = ImageDraw.Draw(im)
    for n, o in enumerate(OUTFITS):
        x, y = 110 + (n % 2) * (bw + 20), 8 + (n // 2) * bh
        d.text((x, y), f"{OUTFITS[o]['title']} ({'boy' if n % 2 == 0 else 'girl'})", fill=INK, font=font(16))
        for r in rows:
            fx = x
            if n % 2 == 0:
                d.text((6, y + gap + 30), '\n+ '.join({'vs_seeker_bike': 'VS bike', 'item': 'item / VS'}.get(a, a) for a, _ in r), fill=INK, font=font(15))
            for st, cnt in r:
                for i in range(cnt):
                    d.rectangle((fx, y + gap, fx + 32 * s - 2, y + gap + 32 * s - 2), fill=GRASS)
                    p = frame(o, st, i).resize((32 * s, 32 * s), 0)
                    im.paste(p, (fx, y + gap), p)
                    fx += 32 * s
            y += 32 * s + 4
    im.save(os.path.join(folder, 'all_frames.png'))
    print('wrote outfits.png and all_frames.png in', folder)
