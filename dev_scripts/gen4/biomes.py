"""Colour versions of the Gen 4 tiles. Each function: (palette number, colour index, (r,g,b)) -> (r,g,b)."""
import colorsys


def _f(fn):
    def go(p, i, c):
        h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c))
        if s > .72 and v > .68 and (h * 360 < 32 or h * 360 > 345) and fn.__name__ != 'Ash':
            return tuple(c)                 # signal colours (Pokemon Center roofs, gyms) stay
        h, s, v = fn(h * 360, s, v)
        r = colorsys.hsv_to_rgb((h % 360) / 360, min(1, max(0, s)), min(1, max(0, v)))
        return tuple(int(x * 255) // 8 * 8 for x in r)
    go.__name__ = fn.__name__
    return go


@_f
def Snow(h, s, v):                         # Friskhold
    if 60 <= h <= 184:                      # grass and leaves: frost, dark parts stay pine green
        return (205, s * .22, min(1, v * 1.12 + .10)) if v > .55 else (170, s * .55, v * 1.05)
    if 20 <= h < 60 and s > .15:            # sand and rock: cold stone
        return 212, s * .35, min(1, v * 1.04)
    return h, s, v


@_f
def Marsh(h, s, v):                        # Duskmurk: murky, dim
    if 60 <= h <= 184:
        return h - 22, s * .80, v * .78
    if 185 <= h <= 245:
        return 178, s * .62, v * .66
    return h, s * .85, v * .84


@_f
def Canyon(h, s, v):                       # Hollowed Canyon: red rock, dry scrub
    if 60 <= h <= 184:
        return (24, s * .85, min(1, v * 1.02)) if v > .62 else (48, s * .75, v * .95)
    if 5 <= h < 60:
        return h * .55 + 2, min(1, s * 1.35), v * .95
    return h, s, v


@_f
def Desert(h, s, v):                       # Dune Scar: pale sand, olive palms
    if 60 <= h <= 184:
        return (44, s * .62, min(1, v * 1.14)) if v > .62 else (h - 12, s * .85, v * 1.05)
    return h, s, v


@_f
def Ash(h, s, v):                          # Magmaw: grey ash ground, burnt trees, glowing rock
    if 60 <= h <= 184:
        return (15, s * .18, v * .72) if v > .62 else (12, s * .40, v * .75)
    if 5 <= h < 60:
        return 10, min(1, s * .8), v * .72
    if 185 <= h <= 245:                    # water turns to lava
        return 14 + (v * 22), min(1, s * 1.1 + .1), min(1, v * 1.05)
    return h, s, v


@_f
def Highland(h, s, v):                     # Cloud Ridge: cool blue-green mountain air
    if 60 <= h <= 184:
        return h + 14, s * .78, min(1, v * 1.02)
    if 5 <= h < 60:
        return 215 - (60 - h) * .3, s * .28, min(1, v * 1.02)
    return h, s, v


@_f
def Autumn(h, s, v):                       # Drakeshire: red and gold leaves, warm grass
    if 60 <= h <= 184:
        return (74, s * .75, min(1, v * .98)) if v > .72 else (22 + v * 18, min(1, s * 1.1), min(1, v * 1.25))
    return h, s, v


# In Ash the light pond colours stay blue (that is the sea around Magmaw); the deep-sea colours are lava.
BLUE_IN_ASH = {(4, 1), (4, 12), (4, 13), (5, 5)}
_ash = Ash
def Ash(p, i, c):
    return tuple(c) if (p, i) in BLUE_IN_ASH else _ash(p, i, c)


class Lit(tuple):
    """A colour that already is what it should be at night (neon, lit windows): Night leaves it alone."""


def Night(p, i, c):                         # gym 8 city (Nightfall): deep blue dark, lamps and lit windows stay warm
    if isinstance(c, Lit): return tuple(c)
    h, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in c)); h *= 360
    if p == 1:                              # Pokemon Center / Mart / gym fronts: under their own lamps
        s, v = s * .95, v * .86
    elif s > .72 and v > .68 and (h < 32 or h > 345) or p > 6 and 28 < h < 64 and s > .45 and v > .80:
        v *= .95                            # signal colours and warm windows
    elif 185 <= h <= 245 and s > .45:       # sea: almost black, moonlit crests
        h, s, v = 226, min(1, s * .85), .10 + v * .36
    else:                                   # everything else: moonlight
        m = .55 if 60 <= h <= 184 else .62  # how far towards blue
        r, g, b = (x / 255 for x in c)
        y = .30 * r + .55 * g + .15 * b
        k = (y * .30 + .02, y * .40 + .035, y * .66 + .11)
        r, g, b = (a * .52 * (1 - m) + q * m for a, q in zip((r, g, b), k))
        return tuple(int(min(1, x) * 255) // 8 * 8 for x in (r, g, b))
    r = colorsys.hsv_to_rgb(h / 360, min(1, s), min(1, v))
    return tuple(int(x * 255) // 8 * 8 for x in r)


ALL = {f.__name__: f for f in (Snow, Marsh, Canyon, Desert, Ash, Highland, Autumn, Night)}
