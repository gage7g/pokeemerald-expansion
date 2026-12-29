"""Make the moving water and the opening doors for the Gen 4 tile sets from the pack's own tiles.
import_tiles.py calls write(). The C side is TilesetAnim_G4Main (src/tileset_anims.c) and the G4 rows in src/field_door.c.

Water: 8 frames that loop. Every frame is the still picture with only its water pixels moved, so tiles keep joining:
  sea 416-419 and pond 420-423 ripple (each pixel row sways, 16x16 repeat, 8 steps); in rocks and shores only the pixels
  that are that same sea/pond pattern ripple with it; beach foam (464-479, 512-543) washes 0-2 pixels up the sand; waterfall
  448-459 falls 2 pixels a frame. Ash uses the same tile numbers, so its lava moves too.
Doors: 3 frames of 2x2 tiles, same palette as the closed door, so they are right in every biome."""
import math, os
from PIL import Image
import refs
P = refs.P.tiles
N = 8
GROUPS = {'water': range(416, 448), 'waterfall': range(448, 460), 'shore': range(464, 480), 'beach': range(512, 544), 'pondrock': (160, 161, 176, 177)}


def join(rows):
    """Picture (rows of colour numbers) from a grid of tile numbers; None = nothing there."""
    return [[P[t][y][x] if t is not None else None for t in r for x in range(8)] for r in rows for y in range(8)]


SEA = join([[416, 417], [418, 419]])
POND = join([[420, 421], [422, 423]])


def sway(base, f):
    out = []
    for y in range(16):
        d = round(1.6 * math.sin(2 * math.pi * (y / 16 + f / N)) - 1.6 * math.sin(2 * math.pi * y / 16))
        out.append([base[y][(x - d) % 16] for x in range(16)])
    return out


def near(im, x, y, r, ok):
    return any(0 <= y + j < len(im) and 0 <= x + i < len(im[0]) and ok(x + i, y + j)
               for j in range(-r, r + 1) for i in range(-r, r + 1) if i * i + j * j <= r * r + 1)


def ripple(rows, base, frames, at=lambda x, y: (x, y)):
    """Frames of a rock/shore picture: pixels equal to the sea (or pond) pattern move with it, the outline stays.
    at: where on the 16x16 pattern the picture really lies on the maps."""
    im = join(rows)
    h, w = len(im), len(im[0])
    foam = {(x, y) for y in range(h) for x in range(w) if im[y][x] == 1 and base is SEA}
    r7 = {(x, y) for y in range(h) for x in range(w) if im[y][x] == 7 and near(im, x, y, 2, lambda i, j: (i, j) in foam)}
    r4 = {(x, y) for y in range(h) for x in range(w) if im[y][x] == 4 and near(im, x, y, 2, lambda i, j: (i, j) in r7)}
    wet = {(x, y) for y in range(h) for x in range(w)
           if im[y][x] == base[y % 16][x % 16] and (x, y) not in foam | r7 | r4}
    out = []
    for fr in frames:
        o = [r[:] for r in im]
        for x, y in wet:
            i, j = at(x, y)
            o[y][x] = fr[j % 16][i % 16]
        out.append(o)
    return out


def wash(rows, frames_im):
    """Beach: move the foam line up the sand by WASH pixels and back."""
    im = join(rows)
    h, w = len(im), len(im[0])
    sand = lambda c: c in (2, 8, 9, 10, 11)
    sea = lambda c: c in (1, 3, 4, 5, 6, 7)
    # the foam strip only (3 pixels either side of the 1/8 line)
    def dist(x, y, ok):
        return min([math.hypot(i, j) for j in range(-6, 7) for i in range(-6, 7)
                    if 0 <= y + j < h and 0 <= x + i < w and im[y + j][x + i] is not None and ok(im[y + j][x + i])] or [99])
    D = [[None if im[y][x] is None else dist(x, y, sea) if sand(im[y][x]) else -dist(x, y, sand) for x in range(w)] for y in range(h)]
    out = []
    for o, up in zip(frames_im, WASH):
        o = [r[:] for r in o]
        for y in range(h):
            for x in range(w):
                d, c = D[y][x], im[y][x]
                if d is None or not up: continue
                if 0 < d < up + .5: o[y][x] = 1
                elif c == 1 and d < -(2.5 - up) - .01: o[y][x] = 7
                elif c == 7 and -5 < d < -(4.6 - up) and up: o[y][x] = 4
        out.append(o)
    return out


WASH = (0, 0, 1, 2, 2, 1, 1, 0)


def cut(im, rows, store):
    for j, r in enumerate(rows):
        for i, t in enumerate(r):
            if t is not None:
                store[t] = [row[i * 8:i * 8 + 8] for row in im[j * 8:j * 8 + 8]]


def water():
    """[{tile number: 8x8 tile}] for the 8 frames."""
    sea, pond = [sway(SEA, f) for f in range(N)], [sway(POND, f) for f in range(N)]
    out = [{t: P[t] for g in GROUPS.values() for t in g} for _ in range(N)]
    def put(rows, ims):
        for f in range(N): cut(ims[f], rows, out[f])
    put([[416, 417], [418, 419]], sea)
    put([[420, 421], [422, 423]], pond)
    for r in ([[424, 425, 428, 429], [426, 427, 430, 431], [440, 441, 444, 445], [442, 443, 446, 447]],):
        put(r, ripple(r, SEA, sea))
    r = [[436, 437], [438, 439]]                    # the small rock lies half a block off the pattern on the maps
    put(r, ripple(r, SEA, sea, lambda x, y: (x + 8, y + 8)))
    r = [[None] * 4, [None, 160, 161, None], [None, 176, 177, None], [None] * 4]
    put(r, ripple_pond(r, pond))
    _ = None
    r = [[512, 513, 514, 515, 516, 517], [528, 529, 530, 531, 532, 533], [518, 519, _, _, 520, 521],
         [534, 535, _, _, 536, 537], [522, 523, 524, 525, 526, 527], [538, 539, 540, 541, 542, 543]]
    put(r, wash(r, ripple(r, SEA, sea)))
    r = [[464, 465, 468, 469], [466, 467, 470, 471], [472, 473, 476, 477], [474, 475, 478, 479]]
    put(r, wash(r, [join(r)] * N))
    fall(out)
    return out


def ripple_pond(r, pond):
    im = join(r)
    out = []
    for fr in pond:
        o = [q[:] for q in im]
        for y in range(8, 24):
            for x in range(8, 24):
                if im[y][x] in (12, 13, 1) and im[y][x] == POND[y % 16][x % 16]:
                    o[y][x] = fr[y % 16][x % 16]
        out.append(o)
    return out


def fall(out):
    mid = {0: (450, 452), 1: (451, 453), 2: (457, 458)}           # left edge, inner, middle column: 16 pixels high, repeats
    top = {0: 448, 1: 449, 2: 456}
    foot = {0: 454, 1: 455, 2: 459}
    for c, (a, b) in mid.items():
        col = P[a] + P[b]
        for f in range(N):
            m = [col[(y - 2 * f) % 16] for y in range(16)]
            out[f][a], out[f][b] = m[:8], m[8:]
            t = P[top[c]]
            out[f][top[c]] = [t[y] if y < 6 else m[8 + y] for y in range(8)]
            k = P[foot[c]]
            up = f // 2 % 2                                       # the spray jumps one pixel
            foam = [k[y + up] if 2 <= y < 6 else k[y] for y in range(8)]
            out[f][foot[c]] = [[m[y][x] if y < 4 and foam[y][x] in (3, 5, 6, 11) and m[y][x] in (3, 5, 6, 11) else foam[y][x]
                                for x in range(8)] for y in range(8)]


# ------------------------------------------------------------------ doors
# C name: (set, metatile, kind, rows and columns that open (inclusive), dark colour, floor colour). kind 'slide' = two halves, 'swing' = hinge right
DOORS = {
    'Center': (0, 0x1bb, 'slide', 1, 14, 1, 14, 9, 8),            # Pokemon Center and Mart
    'Mart': (0, 0x17b, 'slide', 0, 13, 1, 14, 9, 8),
    'Gym': (0, 0x1e9, 'slide', 0, 12, 1, 14, 9, 8),               # also the Lumara gym (same door on other ground)
    'House61': (61, 0x297, 'swing', 1, 12, 1, 14, 5, 3),
    'Lab': (61, 0x29b, 'slide', 0, 12, 1, 14, 9, 7),
    'House4': (4, 0x298, 'swing', 1, 12, 1, 14, 7, 5),
    'House5': (5, 0x2e7, 'swing', 0, 12, 0, 15, 8, 9),
    'House8': (8, 0x3b1, 'swing', 0, 12, 0, 15, 1, 3),
    'Hall8': (8, 0x2d2, 'slide', 0, 13, 1, 14, 1, 2),
}


def closed(n, t):
    """(layer 0/1 that holds the door, its 16x16 colour numbers, palette)."""
    s = refs.sec(n) if n else refs.P
    m = s.meta[t - 640 if t >= 640 else t]
    ly = 1 if any(v & 0x3ff for v in m[4:]) else 0
    q = m[ly * 4:ly * 4 + 4]
    assert len({v >> 12 for v in q}) == 1, 'door uses two palettes'
    get = lambda v: P[v & 0x3ff] if v & 0x3ff < 640 else refs.sec(n).tiles[(v & 0x3ff) - 640]
    return ly, [[get(q[y // 8 * 2 + x // 8])[7 - y % 8 if q[y // 8 * 2 + x // 8] >> 11 & 1 else y % 8]
                 [7 - x % 8 if q[y // 8 * 2 + x // 8] >> 10 & 1 else x % 8] for x in range(16)] for y in range(16)], q[0] >> 12


def door(name):
    """The 3 opening frames (16x16 each)."""
    n, t, kind, y0, y1, x0, x1, dark, floor = DOORS[name]
    im = closed(n, t)[1]
    out = []
    for f in range(3):
        o = [r[:] for r in im]
        for y in range(y0, y1 + 1):
            row = im[y]
            w = x1 - x0 + 1
            new = [floor if y > y1 - 2 else dark] * w
            if kind == 'slide':
                k = (2, 5, w // 2)[f]
                h = w // 2
                for x in range(h - k):
                    new[x] = row[x0 + x + k]
                    new[w - 1 - x] = row[x1 - x - k]
            else:
                k = (10, 5, 1)[f]
                for x in range(k):
                    new[w - k + x] = row[x0 + (x * w + w // 2) // k]
            o[y][x0:x1 + 1] = new
        out.append(o)
    return out


# ------------------------------------------------------------------ files
def png(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = Image.new('P', (len(rows[0]), len(rows)))
    im.putpalette(sum(([i * 17] * 3 for i in range(16)), []))
    im.putdata([c for r in rows for c in r])
    im.save(path, bits=4)


def write():
    for f, fr in enumerate(water()):
        for g, ts in GROUPS.items():
            w = 2 if g == 'pondrock' else 4
            ts = list(ts)
            png('data/tilesets/primary/g4_main/anim/%s/%d.png' % (g, f),
                [[c for t in ts[k:k + w] for c in fr[t][y]] for k in range(0, len(ts), w) for y in range(8)])
    for d in DOORS:
        png('graphics/door_anims/g4_%s.png' % d.lower(), sum(door(d), []))
