"""Hand-drawn furniture for rooms.py (the pieces FireRed has no tiles for). Drawn by code, 16 colours at most."""
import math
from PIL import Image, ImageDraw
from roomkit import art

INK = (72, 72, 104)          # FireRed's furniture outline


def new(w, h):
    im = Image.new('RGBA', (w, h))
    return im, ImageDraw.Draw(im)


def fireplace():
    im, d = new(48, 48)
    s = [(232, 224, 208), (200, 184, 168), (160, 144, 136), (120, 104, 112)]
    wood = [(216, 160, 88), (168, 112, 64)]
    d.rectangle((10, 0, 37, 12), fill=s[1], outline=INK)                      # chimney
    for y in range(1, 12, 4):
        d.line((11, y + 3, 36, y + 3), fill=s[2])
        for x in range(14 + (y // 4 % 2) * 4, 37, 8): d.line((x, y, x, y + 2), fill=s[2])
    d.line((11, 1, 11, 11), fill=s[0])
    d.rectangle((3, 17, 44, 45), fill=s[1], outline=INK)                      # surround
    for j, y in enumerate(range(18, 45, 5)):
        d.line((4, y + 4, 43, y + 4), fill=s[2])
        for x in range(8 + j % 2 * 4, 44, 8): d.line((x, y, x, y + 3), fill=s[2])
        d.line((4, y, 43, y), fill=s[0])
    d.rectangle((1, 12, 46, 17), fill=wood[0], outline=INK)                   # mantel
    d.line((2, 13, 45, 13), fill=(240, 200, 128))
    d.line((2, 16, 45, 16), fill=wood[1])
    d.rectangle((11, 23, 36, 43), fill=(48, 40, 56), outline=INK)             # opening, rounded at the top
    d.rectangle((12, 24, 35, 42), fill=(48, 40, 56))
    for x in (11, 36): im.putpixel((x, 23), s[2] + (255,))
    d.rectangle((13, 25, 34, 42), fill=(80, 48, 56))
    d.rectangle((14, 38, 33, 41), fill=wood[1], outline=INK)                  # logs
    d.line((15, 39, 32, 39), fill=wood[0])
    for col, k in (((224, 80, 40), 1.0), ((248, 144, 48), .72), ((248, 216, 96), .42)):
        for cx, h, w in ((19, 9, 4), (24, 14, 5), (29, 8, 4)):
            h, w = h * k, w * k
            for y in range(int(h) + 1):
                r = w * math.sin(math.pi * min(1, (h - y + 1) / (h + 1)) * .62) if h else 0
                r = w * (1 - y / (h + 1)) ** .6
                off = math.sin(y * .7 + cx) * .8
                d.line((cx - r + off, 38 - y, cx + r + off, 38 - y), fill=col)
    d.rectangle((3, 43, 44, 46), fill=s[2], outline=INK)                      # hearth stone
    d.line((4, 44, 43, 44), fill=s[0])
    return im


def tub():
    """A round wooden tub with water: 3 tiles wide, 2 high; its middle front tile is free for a Pokemon."""
    im, d = new(48, 32)
    d.ellipse((2, 8, 45, 31), fill=(168, 112, 64), outline=INK)
    d.ellipse((2, 4, 45, 27), fill=(216, 160, 88), outline=INK)
    for x in range(5, 45, 6):
        y0 = 16 + int(11 * math.sqrt(max(0, 1 - ((x - 23.5) / 21.5) ** 2)))
        d.line((x, y0, x, min(30, y0 + 3)), fill=(120, 80, 56))
    d.ellipse((6, 7, 41, 24), fill=(72, 144, 216), outline=INK)
    d.ellipse((8, 10, 39, 23), fill=(112, 192, 240))
    for box in ((12, 13, 19, 16), (28, 17, 36, 20)): d.arc(box, 180, 350, fill=(216, 240, 248))
    d.arc((14, 11, 33, 21), 200, 330, fill=(168, 224, 248))
    return im


def shells():
    """Open shelf with rows of shells, starfish and sea glass; hangs on the wall and ends on the floor."""
    im, d = new(32, 48)
    w = [(240, 208, 152), (208, 160, 104), (152, 104, 72)]
    d.rectangle((1, 8, 30, 44), fill=w[1], outline=INK)
    d.rectangle((3, 10, 28, 42), fill=(120, 88, 80))
    d.line((2, 9, 29, 9), fill=w[0])
    pink, cream, blue, coral = (240, 152, 168), (248, 240, 216), (128, 208, 224), (240, 112, 88)
    def scallop(x, y, c):
        d.pieslice((x, y, x + 7, y + 7), 180, 360, fill=c); d.rectangle((x + 2, y + 4, x + 5, y + 5), fill=c)
        for k in (2, 5): d.line((x + k, y + 1, x + k, y + 3), fill=cream if c != cream else w[0])
    def conch(x, y, c):
        d.polygon([(x, y + 5), (x + 3, y), (x + 7, y + 3), (x + 4, y + 6)], fill=c); d.point((x + 3, y + 2), fill=cream); d.point((x + 5, y + 3), fill=cream)
    def star(x, y, c):
        d.line((x + 3, y, x + 3, y + 5), fill=c); d.line((x, y + 2, x + 6, y + 2), fill=c); d.line((x + 1, y + 5, x + 3, y + 2), fill=c); d.line((x + 5, y + 5, x + 3, y + 2), fill=c)
    for j, row in enumerate((((scallop, pink), (star, coral), (scallop, cream)), ((conch, cream), (scallop, blue), (conch, pink)), ((star, coral), (conch, blue), (scallop, pink)))):
        y = 13 + j * 10
        for i, (f, c) in enumerate(row): f(4 + i * 8, y, c)
        d.rectangle((3, y + 6, 28, y + 8), fill=w[1]); d.line((3, y + 6, 28, y + 6), fill=w[0]); d.line((3, y + 8, 28, y + 8), fill=w[2])
    return im


def bell():
    """The silver bell on its stand."""
    im, d = new(32, 32)
    wd = [(216, 136, 96), (160, 88, 72)]
    d.rectangle((3, 6, 5, 29), fill=wd[0], outline=INK); d.rectangle((26, 6, 28, 29), fill=wd[0], outline=INK)
    d.rectangle((1, 3, 30, 7), fill=wd[0], outline=INK); d.line((2, 6, 29, 6), fill=wd[1])
    d.rectangle((1, 27, 30, 31), fill=wd[1], outline=INK); d.line((2, 28, 29, 28), fill=wd[0])
    s = [(248, 248, 248), (208, 216, 232), (152, 160, 192)]
    d.line((15, 8, 16, 8), fill=(232, 192, 88))
    d.polygon([(13, 9), (18, 9), (20, 13), (20, 18), (23, 22), (8, 22), (11, 18), (11, 13)], fill=s[1], outline=INK)
    d.line((13, 11, 13, 18), fill=s[0]); d.line((12, 18, 11, 20), fill=s[0]); d.line((18, 12, 18, 18), fill=s[2]); d.line((19, 18, 20, 20), fill=s[2])
    d.line((9, 21, 22, 21), fill=s[2]); d.rectangle((15, 23, 16, 24), fill=(232, 192, 88), outline=None)
    return im


def shields():
    """Two old bronze shields with a winged pattern, for a wall."""
    im, d = new(32, 32)
    for x, y in ((1, 5), (17, 5)):
        d.polygon([(x, y), (x + 13, y), (x + 13, y + 10), (x + 7, y + 18), (x + 6, y + 18), (x, y + 10)], fill=(192, 136, 72), outline=INK)
        d.line((x + 1, y + 1, x + 12, y + 1), fill=(240, 200, 120)); d.line((x + 1, y + 1, x + 1, y + 9), fill=(240, 200, 120))
        d.line((x + 12, y + 2, x + 12, y + 9), fill=(136, 88, 56))
        c = (248, 232, 184)
        d.line((x + 6, y + 5, x + 6, y + 13), fill=c); d.line((x + 7, y + 5, x + 7, y + 13), fill=c)
        for k in range(3):
            d.line((x + 2 + k, y + 4 + k * 2, x + 5, y + 7 + k * 2), fill=c); d.line((x + 11 - k, y + 4 + k * 2, x + 8, y + 7 + k * 2), fill=c)
    return im


def banner():
    """The dragon clan's banner: a flame over water."""
    im, d = new(16, 32)
    d.rectangle((1, 3, 14, 5), fill=(216, 176, 80), outline=INK)
    d.polygon([(2, 6), (13, 6), (13, 25), (8, 30), (7, 30), (2, 25)], fill=(176, 48, 56), outline=INK)
    d.line((3, 7, 3, 25), fill=(224, 96, 80)); d.line((12, 7, 12, 25), fill=(128, 32, 56))
    g = (240, 200, 96)
    d.polygon([(8, 8), (11, 14), (10, 18), (7, 20), (5, 17), (5, 14), (7, 12)], fill=g); d.polygon([(8, 14), (9, 16), (7, 18), (7, 16)], fill=(176, 48, 56))
    d.line((4, 24, 6, 22), fill=g); d.line((6, 22, 8, 24), fill=g); d.line((8, 24, 10, 22), fill=g); d.point((11, 23), fill=g)
    return im


def herbs():
    """Bundles of herbs drying on a line under the ceiling."""
    im, d = new(48, 16)
    d.line((0, 2, 47, 2), fill=(152, 104, 72)); d.line((0, 3, 47, 3), fill=INK)
    for i, (a, b) in enumerate((((112, 176, 88), (72, 128, 72)), ((184, 144, 208), (136, 96, 168)), ((216, 184, 96), (168, 128, 64)), ((112, 176, 88), (72, 128, 72)), ((224, 128, 112), (176, 80, 88)))):
        x = 4 + i * 9
        d.rectangle((x + 1, 3, x + 3, 5), fill=(216, 200, 160), outline=None)
        d.polygon([(x + 2, 5), (x + 5, 11), (x + 4, 14), (x + 2, 15), (x, 14), (x - 1, 11)], fill=a)
        d.line((x + 2, 7, x + 2, 14), fill=b); d.line((x + 4, 9, x + 4, 13), fill=b); d.line((x, 10, x, 13), fill=b)
    return im


def reeds():
    """Cut reeds, tied up and leaning together."""
    im, d = new(32, 32)
    d.ellipse((3, 25, 29, 31), fill=(120, 104, 112))
    for x0, lean in ((9, -1), (21, 1)):
        for k in range(-4, 5):
            c = (((200, 184, 104), (168, 152, 80), (224, 208, 136)))[k % 3]
            d.line((x0 + k * .8, 29 - abs(k) * .4, x0 + k * 1.25 + lean * 1.5, 5 + (k * k) % 5), fill=c)
            if k % 2 == 0: d.line((x0 + k * 1.25 + lean * 1.5, 4 + (k * k) % 5, x0 + k * 1.2 + lean * 1.5, 8 + (k * k) % 5), fill=(144, 88, 64))
        d.rectangle((x0 - 4, 18, x0 + 4, 20), fill=(184, 80, 72), outline=INK)
    return im


def edge(right):
    """End of a wall that sticks out into the room."""
    im, d = new(16, 16)
    for i, c in enumerate((INK, (232, 232, 240), (168, 168, 184))):
        x = 15 - i if right else i
        d.line((x, 0, x, 15), fill=c)
    return im


def draw_all():
    art('edgeL', edge(False))
    art('edgeR', edge(True))
    art('fireplace', fireplace())
    art('tub', tub(), solid={(0, 0), (1, 0), (2, 0), (0, 1), (2, 1)})
    art('shells', shells())
    art('bell', bell())
    art('shields', shields())
    art('banner', banner())
    art('herbs', herbs())
    art('reeds', reeds())


draw_all()
if __name__ == '__main__':
    import sys
    sheet = Image.new('RGBA', (320, 48), (168, 184, 176, 255))
    x = 0
    for f in (fireplace, tub, shells, bell, shields, banner, herbs, reeds):
        i = f(); sheet.alpha_composite(i, (x, 0)); x += i.width + 2
    sheet.resize((1280, 192), 0).save(sys.argv[1])
