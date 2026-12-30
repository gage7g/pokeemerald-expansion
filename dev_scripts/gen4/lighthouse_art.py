"""The lighthouse of Tidemark Point, drawn as pixels.

The model is the real lighthouse of the Hoenn port (its tiles are in this repo: data/tilesets/secondary/slateport): the same white stone with
lilac shade, the round lantern room with a ring of dark windows, the ball on top and the wide round foot. That one is only 2 x 4 tiles and has
no door, so this one is turned on a lathe from the same shapes: every height is a round disc, seen from above like all buildings.
tower() gives rows of colour numbers (0 = nothing), 80 x 176; PAL has the 16 colours; door_frames() the opening door."""
import math

W, H, CX, BASE = 80, 176, 39.5, 159.0        # size, middle, screen row of the middle of the foot
K = .36                                      # how flat the circles look
PAL = [(115, 197, 164), (255, 255, 255), (230, 230, 238), (205, 205, 222), (180, 172, 214), (131, 131, 172), (88, 90, 128), (41, 49, 90),
       (136, 192, 240), (72, 136, 216), (48, 88, 176), (40, 56, 120), (255, 248, 184), (248, 208, 88), (216, 144, 48), (96, 72, 72)]
WHITE, BLUE, GOLD, GLASS = (1, 2, 3, 4, 5), (8, 9, 9, 10, 11), (12, 13, 13, 14, 15), None
OUT = 7
#          from  to   radius from, radius to, material
PARTS = [(0, 5, 37, 37, 'plinth'), (5, 8, 35, 34, 'white'), (8, 14, 28, 25, 'white'),
         (14, 40, 24.5, 22, 'white'), (40, 56, 22, 20.8, 'blue'), (56, 74, 20.8, 19.4, 'white'), (74, 88, 19.4, 18.4, 'blue'), (88, 96, 18.4, 18, 'white'),
         (96, 99, 21, 25, 'white'), (99, 102, 27, 27, 'gold'), (102, 108, 26, 26, 'rail'),
         (107, 122, 16.5, 16.5, 'glass'), (122, 125, 20, 21.5, 'gold')]


def dome():
    for i in range(0, 34):
        h = 125 + i * .5
        r = 20.5 * math.sqrt(max(0, 1 - ((h - 125) / 17.2) ** 2))
        if r > 3.5: yield h, r, 'dome'
    for i in range(0, 17):
        h = 141 + i * .5
        yield h, 3.9 * math.sqrt(max(.03, 1 - ((h - 145) / 4.2) ** 2)), 'ball'
    for i in range(8): yield 149 + i * .5, 1, 'ball'


def shade(ramp, u, lift=0):
    """u: -1 left edge .. 1 right edge. Light comes from the upper left, like in the pack."""
    t = (u + .32) if u > -.32 else (-.32 - u) * 1.25
    t = t / 1.32 + lift
    k = 0 if t < .30 else 1 if t < .52 else 2 if t < .74 else 3 if t < .92 else 4
    return ramp[k]


SEAM = {16: 1, 40.5: 0, 56.5: 0, 74.5: 0, 88.5: 0}        # heights with a thin dark joint between two parts


def tower(lit=True):
    """lit=False: the lamp room is dark (before the keeper gets her lens back)."""
    lamp = (12, 13, 14) if lit else (4, 5, 6)
    g = [[0] * W for _ in range(H)]
    owner = [[None] * W for _ in range(H)]
    steps = []
    for a, b, r0, r1, m in PARTS:
        n = int((b - a) * 2)
        steps += [(a + (b - a) * i / n, r0 + (r1 - r0) * i / n, m) for i in range(n + 1)]
    steps += list(dome())
    for h, r, m in steps:
        cy = BASE - h
        for y in range(max(0, int(cy - r * K) - 1), min(H, int(cy + r * K) + 2)):
            for x in range(W):
                u, v = (x - CX) / r, (y - cy) / (r * K)
                d = u * u + v * v
                if d > 1: continue
                a = math.asin(max(-1, min(1, u)))
                top = d < .82 and v < .78
                c = None
                if m == 'white': c = shade(WHITE, u)
                elif m == 'plinth': c = shade((3, 4, 4, 5, 6), u)
                elif m == 'blue': c = shade(BLUE, u)
                elif m == 'gold': c = shade(GOLD, u)
                elif m == 'ball': c = 12 if u < 0 and h > 142 else 13 if u < .45 and h > 141 else 14
                elif m == 'dome':
                    z = (h - 125) / 17.2                     # a real ball: light from the upper left
                    k = z * .62 - u * (1 - z) ** .5 * .55 + .28 * math.sqrt(max(0, 1 - u * u)) * (1 - z)
                    c = 8 if k > .62 else 9 if k > .2 else 10 if k > -.12 else 11
                    if h < 127: c = 11 if u > .2 else 10
                elif m == 'rail':
                    c = (2 if h > 107 else 6) if h > 106 else 6 if (x - 40) % 5 == 0 or (39 - x) % 5 == 0 and x < 40 else None
                    if d < .9 or v < -.2: c = None
                elif m == 'glass':
                    seg = (a + math.pi / 2) / math.pi * 6
                    c = (6 if lit else 7) if abs(seg - round(seg)) < .1 else lamp[0] if abs(u) < .5 else lamp[1] if abs(u) < .86 else lamp[2]
                    if h < 109: c = 6
                    if h > 119.5 and c != 6: c = lamp[2]
                if top and m == 'white': c = 1 if u < -.1 else 2 if u < .55 else 3
                if top and m == 'plinth': c = 2 if u < .1 else 3 if u < .6 else 4
                if m == 'gold' and h < 110 and d < .9: c = 4 if v < -.1 or u > .5 else 3
                if c is not None: g[y][x] = c; owner[y][x] = (m, h, u)
    G = [r[:] for r in g]
    for y in range(1, H):                                    # joints: where a nearer part starts in front of the one behind it
        for x in range(1, W - 1):
            o, q = owner[y][x], owner[y - 1][x]
            if not o or not q or o[0] == q[0] == 'rail': continue
            mo, mq = o[0], q[0]
            if (mq, mo) == ('dome', 'glass') or (mq, mo) == ('gold', 'glass'): G[y][x] = OUT          # shade under the roof
            elif (mq, mo) in (('ball', 'dome'),): G[y][x] = 11
            elif mq == 'gold' and mo == 'white': G[y][x] = OUT
            elif mq == 'white' and mo == 'gold': G[y][x] = 14
            elif {mq, mo} == {'white', 'blue'}: G[y][x] = 11 if mo == 'blue' else 5
            elif mq == 'white' and mo == 'plinth': G[y][x] = 5
            elif mq == mo == 'white' and q[1] - o[1] > 2.4 and o[1] < 20: G[y][x] = 5                 # foot of the shaft on the ring
    # shade that the gallery throws on the shaft
    for x in range(W):
        ys = [y for y in range(H) if owner[y][x] and owner[y][x][0] in ('white', 'blue') and 60 < owner[y][x][1] < 99]
        for y in ys[1:6]:
            if G[y][x] in WHITE: G[y][x] = min(5, G[y][x] + 2) if y < ys[0] + 5 else min(5, G[y][x] + 1)
    for h in (30, 65): window(G, 36, round(BASE - h + 20 * K) - 9)
    outline(G)
    porch(G)
    return G


def paint(g, x, y, rows):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != '.': g[y + j][x + i] = int(c, 16)


def window(g, x, y):
    paint(g, x, y, ['..7777..', '.7ab997.', '7ab99887', '7b9988a7', '7b988aa7', '7b98aab7', '77777777', '41111114', '.555555.'])


def outline(g):
    src = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if not src[y][x]: continue
            n = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
            if any(not (0 <= i < W and 0 <= j < H) or not src[j][i] for i, j in n): g[y][x] = OUT


DOORX, DOORY = 32, 160                        # the door tile (16 x 16) in the picture


def porch(g):
    """The way in: a small front house of the same stone with a blue roof, standing on the foot ring."""
    paint(g, 28, 145, [
        '...........77...........',
        '.........77dd77.........',
        '.......778899ab77.......',
        '.....7788999aaabb77.....',
        '...7788999aaaaabbbb77...',
        '.77889999aaaaaabbbbbb77.',
        '78899999aaaaaaabbbbbbbb7',
        '77777777777777777777777 '.strip() + '7',
        '.7ddddddddeeeeeeeeeee7f7'[:23] + '.',
        '..77777777777777777777..',
        '..71111122222222233347..',
        '..71111122222222233347..',
        '..71122222222222233347..',
        '..71122222222222233347..',
        '..71122222222222233347..',
        '..71227777777777773347..',
        ])
    for y in range(161, 176):
        paint(g, 30, y, ['7' + '1' + '.' * 16 + '34'[:1] + '7'])
    paint(g, DOORX, DOORY, DOOR)


DOOR = ['2777777777777773', '1799999aa9999972', '1798888ab8888972'.replace('8', '9'), '179aaaaabaaaa972'.replace('179a', '179a'),
        '179a99aab99aa972', '179a89aab89aa972', '179a89aab89aa972', '179aaaaabaaaa972', '179aaaaabaaaa972', '179aaaddbdaaa972',
        '179aaaddbdaaa972', '179aaaaabaaaa972', '179aaaaabaaaa972', '17bbbbbbbbbbbb72', '1544444444444452', '7777777777777777']


if __name__ == '__main__':
    import sys
    from PIL import Image
    t = tower(); im = Image.new('RGB', (W + 40, H + 16), PAL[0])
    for y, r in enumerate(t):
        for x, c in enumerate(r):
            if c: im.putpixel((x + 20, y + 8), PAL[c])
    im.resize((im.width * 4, im.height * 4), 0).save(sys.argv[1])
