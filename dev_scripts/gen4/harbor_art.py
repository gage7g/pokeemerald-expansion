"""Hand-drawn furniture for the lighthouse of Tidemark Point (lighthouse.py) and the night city Noxlight (noxlight_rooms.py)."""
import math
from PIL import Image, ImageDraw
from roomkit import art
from roomart import new, INK

DARK = (40, 40, 64)
STEEL = [(232, 232, 240), (184, 184, 208), (136, 136, 168), (96, 96, 128)]
WOOD = [(240, 208, 152), (208, 160, 104), (152, 104, 72), (104, 72, 64)]
CYAN, PINK, VIOLET, SUN = (104, 240, 248), (248, 104, 184), (152, 96, 232), (248, 224, 120)


# ================================================================ lighthouse
def seaglass(left=False, right=False):
    """One tile of the big window round the lamp: sky, far clouds, sea; steel posts. 16 x 32, stands on the two wall rows."""
    im, d = new(16, 32)
    d.rectangle((0, 0, 15, 31), fill=STEEL[1])
    d.line((0, 0, 15, 0), fill=INK); d.line((0, 1, 15, 1), fill=STEEL[0]); d.line((0, 3, 15, 3), fill=STEEL[2])
    d.rectangle((0, 4, 15, 25), fill=(152, 208, 248))
    d.rectangle((0, 4, 15, 8), fill=(112, 176, 240))
    d.rectangle((0, 17, 15, 25), fill=(56, 120, 208)); d.line((0, 17, 15, 17), fill=(200, 232, 248))
    for x, y in ((2, 20), (9, 19), (6, 23), (12, 22)): d.line((x, y, x + 2, y), fill=(112, 176, 240))
    d.line((3, 13, 9, 13), fill=(240, 248, 248)); d.line((5, 12, 8, 12), fill=(240, 248, 248)); d.line((11, 15, 14, 15), fill=(240, 248, 248))
    d.line((0, 26, 15, 26), fill=INK); d.rectangle((0, 27, 15, 30), fill=STEEL[1]); d.line((0, 27, 15, 27), fill=STEEL[0]); d.line((0, 30, 15, 30), fill=STEEL[2]); d.line((0, 31, 15, 31), fill=INK)
    d.line((0, 2, 0, 28), fill=STEEL[3]); d.line((15, 2, 15, 28), fill=STEEL[0])
    if left: d.line((0, 0, 0, 31), fill=INK); d.rectangle((1, 1, 2, 30), fill=STEEL[1])
    if right: d.line((15, 0, 15, 31), fill=INK); d.rectangle((13, 1, 14, 30), fill=STEEL[2])
    return im


def lens(lit):
    """The great lamp: a glass beehive of ring lenses on an iron foot, 48 x 64."""
    im, d = new(48, 64)
    g = [(248, 248, 232), (248, 240, 152), (248, 208, 80), (224, 152, 40)] if lit else [(216, 232, 240), (160, 192, 216), (112, 144, 184), (80, 104, 152)]
    b = [(240, 208, 112), (208, 152, 64), (144, 96, 56)]
    # foot
    d.ellipse((6, 48, 41, 63), fill=STEEL[3], outline=INK); d.ellipse((6, 45, 41, 59), fill=STEEL[2], outline=INK); d.ellipse((10, 47, 37, 56), fill=STEEL[1])
    d.rectangle((17, 38, 30, 51), fill=STEEL[2], outline=INK); d.line((18, 39, 18, 50), fill=STEEL[0]); d.rectangle((26, 39, 29, 50), fill=STEEL[3])
    d.ellipse((17, 48, 30, 53), fill=STEEL[2]); d.arc((17, 48, 30, 53), 0, 180, fill=INK)
    # brass ring under and above the glass
    d.ellipse((8, 33, 39, 44), fill=b[1], outline=INK); d.arc((9, 34, 38, 43), 90, 200, fill=b[0])
    # the glass body, turned like a barrel
    for y in range(9, 40):
        t = (y - 23) / 17
        r = 14.5 * math.sqrt(max(0, 1 - t * t * .82))
        for x in range(48):
            u = (x - 23.5) / r
            if abs(u) > 1: continue
            k = 0 if -.5 < u < -.12 else 1 if u < .32 and u > -.75 else 2 if u < .75 else 3
            yy = y + 2.2 * (1 - u * u)
            if int(yy) % 5 == 0: k = min(3, k + 1)
            if (u ** 2 * 2.2 + (t * 1.6) ** 2) < .16: k = 0
            im.putpixel((x, y), g[k] + (255,))
        im.putpixel((int(23.5 - r), y), INK + (255,)); im.putpixel((int(24.5 + r) - 0, y), INK + (255,))
    d.arc((9, 34, 38, 43), 0, 180, fill=INK); d.arc((10, 33, 37, 41), 10, 170, fill=b[2])
    # cap
    d.ellipse((11, 4, 36, 14), fill=b[1], outline=INK); d.arc((12, 5, 35, 13), 180, 270, fill=b[0]); d.ellipse((19, 1, 28, 8), fill=b[1], outline=INK); d.line((21, 3, 23, 3), fill=b[0])
    if lit:
        for a in range(0, 360, 30):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            for q in range(17, 23):
                x, y = int(23.5 + c * q), int(23 + s * q)
                if 0 <= x < 48 and 0 <= y < 64 and not im.getpixel((x, y))[3] and q % 2: im.putpixel((x, y), g[1] + (255,))
    return im


def ladder_up():
    """A ladder on the wall: two wall rows and the floor tile you step on."""
    im, d = new(16, 48)
    d.rectangle((1, 0, 14, 5), fill=DARK); d.line((1, 6, 14, 6), fill=INK)
    for x in (3, 11): d.rectangle((x - 1, 0, x + 1, 41), fill=WOOD[1], outline=WOOD[3])
    for y in range(3, 41, 5): d.rectangle((3, y, 11, y + 1), fill=WOOD[0]); d.line((3, y + 2, 11, y + 2), fill=WOOD[3])
    for x in (3, 11): d.line((x, 0, x, 40), fill=WOOD[1])
    d.line((2, 42, 13, 42), fill=INK)
    return im


def hatch():
    """The way down: a hole in the floor with the top of a ladder."""
    im, d = new(16, 16)
    d.rectangle((0, 0, 15, 15), fill=WOOD[2], outline=INK); d.rectangle((2, 2, 13, 13), fill=DARK, outline=WOOD[3]); d.line((1, 1, 14, 1), fill=WOOD[0])
    for x in (5, 10): d.line((x, 2, x, 12), fill=WOOD[1])
    for y in (4, 7, 10): d.line((5, y, 10, y), fill=WOOD[0])
    return im


def seamap():
    """A framed sea chart with a silver bird drawn over the deep water."""
    im, d = new(32, 32)
    d.rectangle((1, 6, 30, 27), fill=WOOD[1], outline=INK); d.rectangle((3, 8, 28, 25), fill=(144, 200, 232)); d.line((2, 7, 29, 7), fill=WOOD[0])
    for x, y, w, h in ((5, 18, 5, 4), (20, 19, 6, 4), (22, 10, 4, 3)): d.ellipse((x, y, x + w, y + h), fill=(136, 192, 112))
    s = (240, 240, 248)
    d.line((14, 11, 14, 16), fill=s); d.line((13, 14, 7, 11), fill=s); d.line((15, 14, 20, 11), fill=s); d.line((13, 13, 9, 11), fill=s); d.line((15, 13, 19, 11), fill=s); d.point((15, 10), fill=s); d.line((14, 17, 13, 19), fill=s)
    d.line((5, 16, 9, 16), fill=(88, 144, 208)); d.line((17, 23, 21, 23), fill=(88, 144, 208)); d.line((11, 22, 14, 22), fill=(88, 144, 208))
    return im


def ropes():
    """Rope coil and a lifebuoy against the wall, 32 x 32."""
    im, d = new(32, 32)
    d.ellipse((1, 14, 16, 30), fill=(240, 240, 248), outline=INK); d.ellipse((5, 18, 12, 26), fill=(0, 0, 0, 0), outline=INK)
    for a in (45, 135, 225, 315):
        x, y = 8.5 + 6 * math.cos(math.radians(a)), 22 + 6 * math.sin(math.radians(a)); d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(224, 80, 72))
    for k in range(4):
        d.ellipse((17, 24 - k * 3, 30, 31 - k * 3), fill=WOOD[1], outline=WOOD[3]); d.arc((18, 24 - k * 3, 29, 30 - k * 3), 90, 220, fill=WOOD[0])
    d.ellipse((21, 16, 26, 19), fill=WOOD[3])
    return im


# ================================================================ Noxlight
def nightwin(w=16):
    """Window on the dark harbor: lit towers, a bit of neon."""
    im, d = new(w, 32)
    d.rectangle((1, 5, w - 2, 28), fill=STEEL[2], outline=INK); d.rectangle((3, 7, w - 4, 25), fill=(32, 32, 72))
    d.rectangle((3, 7, w - 4, 12), fill=(48, 48, 104))
    k = 0
    for x in range(3, w - 4, 5):
        h = (9, 13, 7, 11, 14, 8)[k % 6]; k += 1
        d.rectangle((x, 26 - h, min(w - 4, x + 3), 25), fill=(24, 24, 48))
        for y in range(27 - h, 25, 3):
            if (x * 3 + y) % 4: d.point((x + 1, y), fill=SUN)
            if (x + y) % 3 == 0 and x + 2 <= w - 4: d.point((x + 2, y), fill=CYAN)
    d.line((3, 24, w - 4, 24), fill=PINK)
    d.line((2, 6, w - 3, 6), fill=STEEL[0]); d.line((1, 28, w - 2, 28), fill=INK); d.line((2, 27, w - 3, 27), fill=STEEL[0])
    if w > 16: d.line((w // 2 - 1, 7, w // 2 - 1, 25), fill=STEEL[2]); d.line((w // 2, 7, w // 2, 25), fill=STEEL[1])
    return im


def tube(d, pts, c, glow):
    d.line(pts, fill=glow, width=3); d.line(pts, fill=c, width=1)


def neon(kind):
    """Neon signs for a wall, 32 x 32."""
    im, d = new(32, 32)
    d.rectangle((1, 5, 30, 27), fill=(40, 32, 64), outline=INK); d.rectangle((3, 7, 28, 25), outline=VIOLET)
    if kind == 'moon':
        gl = (152, 120, 56)
        d.ellipse((7, 8, 23, 24), fill=SUN); d.ellipse((11, 7, 26, 21), fill=(40, 32, 64)); d.point([(23, 10), (22, 11), (24, 11), (23, 12)], fill=PINK); d.point([(18, 13), (17, 14), (19, 14), (18, 15)], fill=CYAN)
    elif kind == 'wave':
        g = (48, 104, 152)
        for y, c, gg in ((11, CYAN, g), (16, PINK, (136, 56, 128)), (21, CYAN, g)):
            pts = [(x, y + round(1.6 * math.sin(x * .75 + y))) for x in range(6, 27)]
            tube(d, pts, c, gg)
    elif kind == 'ball':
        g = (136, 56, 128)
        d.ellipse((8, 8, 23, 23), outline=g, width=2); d.ellipse((9, 9, 22, 22), outline=PINK); d.line((10, 16, 21, 16), fill=CYAN); d.ellipse((13, 13, 18, 18), fill=(40, 32, 64), outline=CYAN)
    elif kind == 'bolt':
        pts = [(18, 8), (12, 16), (17, 16), (13, 24)]
        tube(d, pts, SUN, (152, 120, 56)); d.line((6, 12, 9, 12), fill=CYAN); d.line((22, 20, 25, 20), fill=CYAN); d.line((23, 11, 25, 11), fill=PINK); d.line((6, 21, 8, 21), fill=PINK)
    return im


def neonwall(w, sign=None):
    """A whole wall in one piece: night windows between dark panels, light tubes above and below. No holes, so it costs one palette."""
    im, d = new(w, 32); sky, city, panel = (48, 48, 104), (24, 24, 48), (40, 32, 64)
    d.rectangle((0, 0, w - 1, 31), fill=panel)
    for y, c in ((1, CYAN), (28, PINK)): d.line((0, y, w - 1, y), fill=c); d.line((0, y + 1, w - 1, y + 1), fill=c)
    d.line((0, 31, w - 1, 31), fill=INK)
    for X in range(0, w, 16):
        if sign and sign <= X < sign + 32: continue
        d.rectangle((X + 1, 5, X + 14, 25), fill=STEEL[2]); d.rectangle((X + 2, 6, X + 13, 24), fill=sky)
        for i, h in enumerate((8, 13, 6) if X % 32 else (12, 7, 15)):
            x = X + 2 + i * 4; d.rectangle((x, 25 - h, x + 3, 24), fill=city)
            for y in range(27 - h, 24, 3): d.point((x + 1, y), fill=SUN if (x + y) % 3 else CYAN)
    if sign:
        d.rectangle((sign + 1, 5, sign + 30, 25), fill=city, outline=VIOLET); x = sign + 8
        d.ellipse((x, 8, x + 15, 23), outline=PINK); d.ellipse((x + 1, 9, x + 14, 22), outline=PINK); d.line((x + 2, 15, x + 13, 15), fill=CYAN); d.line((x + 2, 16, x + 13, 16), fill=CYAN); d.ellipse((x + 5, 13, x + 10, 18), fill=city, outline=CYAN)
    return im


def strip(c, glow):
    """A light tube along the top of a wall, one tile; put side by side."""
    im, d = new(16, 16)
    d.line((0, 1, 15, 1), fill=DARK); d.line((0, 2, 15, 2), fill=c); d.line((0, 3, 15, 3), fill=(248, 248, 248)); d.line((0, 4, 15, 4), fill=c); d.line((0, 5, 15, 5), fill=glow)
    return im


def radio():
    """A work bench with a big receiver, a speaker and a glowing dial. 48 x 48, stands against the wall."""
    im, d = new(48, 48)
    d.rectangle((1, 26, 46, 44), fill=WOOD[1], outline=INK); d.rectangle((1, 23, 46, 30), fill=WOOD[0], outline=INK); d.line((3, 38, 44, 38), fill=WOOD[2])
    d.rectangle((4, 32, 14, 42), fill=WOOD[2], outline=INK); d.rectangle((33, 32, 43, 42), fill=WOOD[2], outline=INK); d.rectangle((17, 31, 30, 44), fill=WOOD[3])
    d.rectangle((3, 7, 27, 26), fill=STEEL[2], outline=INK); d.line((4, 8, 26, 8), fill=STEEL[0]); d.rectangle((6, 11, 17, 16), fill=(24, 48, 64), outline=INK); d.line((7, 14, 16, 14), fill=CYAN); d.line((12, 12, 12, 15), fill=PINK)
    for x in (7, 12, 17): d.ellipse((x - 1, 19, x + 2, 22), fill=STEEL[0], outline=INK)
    d.ellipse((19, 10, 25, 16), fill=SUN, outline=INK); d.rectangle((21, 19, 24, 22), fill=PINK)
    d.rectangle((30, 10, 44, 26), fill=STEEL[3], outline=INK); d.ellipse((32, 12, 42, 22), fill=DARK, outline=INK); d.ellipse((35, 15, 39, 19), fill=STEEL[2])
    d.line((24, 7, 29, 0), fill=STEEL[1]); d.line((38, 10, 40, 1), fill=STEEL[1])
    return im


def lampshade():
    """Floor lamp with violet light."""
    im, d = new(16, 32)
    d.ellipse((3, 26, 12, 31), fill=STEEL[3], outline=INK); d.line((7, 12, 7, 28), fill=STEEL[1]); d.line((8, 12, 8, 28), fill=STEEL[3])
    d.polygon([(4, 3), (11, 3), (14, 13), (1, 13)], fill=(200, 136, 248), outline=INK); d.line((5, 5, 3, 11), fill=(240, 216, 248)); d.line((6, 5, 5, 11), fill=(240, 216, 248)); d.line((2, 14, 13, 14), fill=(248, 232, 248))
    return im


def boxes():
    """Moving boxes, taped shut, one open. 32 x 32."""
    im, d = new(32, 32)
    c = [(232, 192, 136), (200, 152, 96), (152, 104, 72)]
    d.rectangle((1, 13, 17, 30), fill=c[1], outline=INK); d.rectangle((1, 9, 17, 15), fill=c[0], outline=INK); d.line((9, 9, 9, 21), fill=(240, 232, 208)); d.line((2, 29, 16, 29), fill=c[2])
    d.rectangle((17, 17, 30, 30), fill=c[1], outline=INK); d.rectangle((18, 13, 29, 18), fill=c[2], outline=INK); d.polygon([(17, 17), (14, 21), (19, 22), (21, 18)], fill=c[0], outline=INK)
    d.rectangle((21, 9, 23, 15), fill=(120, 168, 224), outline=INK); d.ellipse((24, 10, 28, 15), fill=(240, 152, 168), outline=INK)
    return im


def dummy():
    """Training dummy."""
    im, d = new(16, 32)
    d.ellipse((2, 25, 13, 31), fill=STEEL[3], outline=INK); d.rectangle((7, 18, 8, 28), fill=WOOD[2])
    d.ellipse((3, 9, 12, 22), fill=(184, 80, 104), outline=INK); d.ellipse((4, 2, 11, 10), fill=(232, 200, 168), outline=INK); d.line((1, 13, 14, 13), fill=INK); d.line((1, 14, 14, 14), fill=WOOD[1])
    d.ellipse((5, 13, 10, 18), fill=(248, 240, 224)); d.point((7, 15), fill=(224, 80, 72)); d.point((8, 15), fill=(224, 80, 72)); d.point((6, 6), fill=INK); d.point((9, 6), fill=INK)
    return im


ALL = {'seaglass': seaglass(), 'seaglassL': seaglass(left=True), 'seaglassR': seaglass(right=True), 'ladderup': ladder_up(), 'hatch': hatch(), 'seamap': seamap(), 'ropes': ropes(),
       'nightwin': nightwin(), 'nightwin2': nightwin(32), 'neonmoon': neon('moon'), 'neonwave': neon('wave'), 'neonball': neon('ball'), 'neonbolt': neon('bolt'),
       'neonwall3': neonwall(48), 'neonwall5': neonwall(80, 32), 'stripC': strip(CYAN, (56, 128, 168)), 'stripP': strip(PINK, (144, 56, 128)), 'radio': radio(), 'lampshade': lampshade(), 'movebox': boxes(), 'dummy': dummy()}
for k, v in ALL.items(): art(k, v, solid={(0, 0), (0, 1)} if k == 'ladderup' else set() if k == 'hatch' else None)
for k, v in (('lensdark', lens(False)), ('lenslit', lens(True))): art(k, v); ALL[k] = v

if __name__ == '__main__':
    import sys
    out = Image.new('RGBA', (400, 150), (120, 128, 152, 255)); x = y = 2
    for k, v in ALL.items():
        if x + v.width > 398: x, y = 2, y + 66
        out.alpha_composite(v, (x, y)); x += v.width + 4
    out.resize((1600, 600), 0).save(sys.argv[1])
