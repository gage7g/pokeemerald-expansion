"""One big labelled picture of the whole region, stitched from the real map files. python3 dev_scripts/gen4/region_picture.py out.png"""
import os, sys, random
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'maps')]
import numpy as np, g4data
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = 5                                   # pixels per tile
X0, Y0, X1, Y1 = -206, -146, 372, 160   # tiles
# map: world position. Connected maps use their real offsets, islands are laid out around the mainland.
tx, ty = -136, 92; gx, gy = -196, -56; fx, fy = 262, -58; dx, dy = 236, 34
POS = dict(TidemarkTown=(tx, ty), TidemarkRoute1=(tx, ty - 56), TidemarkWoods=(tx - 54, ty - 56), TidemarkPoint=(tx - 54, ty),
           DuskmurkTown=(gx, gy), DuskmurkMarsh=(gx, gy - 64), HollowedCanyon=(gx + 66, gy - 58),
           GlaciaCity=(fx, fy), FrostbiteRoute=(fx, fy - 66), DuneScar=(dx, dy), DuneScarDesert=(dx + 56, dy),
           LumaraCity=(0, 0), LumaraNorthRoad=(23, -64), CloudRidge=(23, -120), LumaraEastRoad=(70, 0), Drakeshire=(142, -13), DuskRoad=(152, 45), NightfallCity=(80, 72),
           Magmaw=(138, -122), MareaLeague_Plaza=(204, -122))
W, H = (X1 - X0) * S, (Y1 - Y0) * S
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
at = lambda m, x, y: P(POS[m][0] + x, POS[m][1] + y)
OWN = dict(NightfallCity='/tmp/gym8/clean_NightfallCity.png', MareaLeague_Plaza='/tmp/oldvr/main/final_MareaLeague_Plaza.png')   # drawn by maps_gym8.py and victory.py
SIZE = dict(MareaLeague_Plaza=(37, 40))
land = Image.new('L', (W, H), 0); ims = {}
for m, (x, y) in POS.items():
    p = OWN.get(m) or f'/tmp/region/{m}.png'; m in OWN or g4data.picture(m, p, 1, people=False); i = Image.open(p).convert('RGB'); w, h = SIZE.get(m, (i.width // 16, i.height // 16)); ims[m] = i.resize((w * S, h * S), Image.LANCZOS)
    a, b = P(x, y); land.paste(255, (a, b, a + ims[m].width, b + ims[m].height))
def grow(r, wob, seed):
    """the land mask, r pixels bigger with a natural edge"""
    n = Image.fromarray((np.random.default_rng(seed).random((H // 22 + 2, W // 22 + 2)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC)
    m = np.asarray(land.filter(ImageFilter.BoxBlur(r)), float) + (np.asarray(n, float) - 128) * wob
    return Image.fromarray(((m > 40) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
yy = np.linspace(0, 1, H)[:, None]; n = np.asarray(Image.fromarray((np.random.default_rng(5).random((H // 60 + 2, W // 60 + 2)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC), float) / 255 - .5
sea = np.stack([np.broadcast_to(a + (b - a) * yy, (H, W)) + n * 14 for a, b in ((38, 28), (104, 84), (178, 158))], -1)
o = Image.fromarray(sea.clip(0, 255).astype('uint8'))
for r, w, c, s in ((60, .34, (58, 134, 200), 1), (40, .3, (92, 172, 218), 2), (22, .26, (236, 214, 158), 3)): o.paste(c, (0, 0), grow(r, w, s))
d = ImageDraw.Draw(o, 'RGBA')
F = lambda s: ImageFont.load_default(s)
def curve(a, b, bend, col, w=5, dash=(16, 12)):
    c = ((a[0] + b[0]) / 2 - (b[1] - a[1]) * bend, (a[1] + b[1]) / 2 + (b[0] - a[0]) * bend); pts = [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]) for t in np.linspace(0, 1, 500)]
    run = 0
    for p, q in zip(pts, pts[1:]):
        L = np.hypot(q[0] - p[0], q[1] - p[1])
        if run % sum(dash) < dash[0]: d.line([p, q], fill=(20, 40, 70, 160), width=w + 4); d.line([p, q], fill=col, width=w)
        run += L
    return pts[250]
hb = [at('TidemarkTown', 34, 47), at('DuskmurkTown', 32, 56), at('GlaciaCity', 32, 58), at('DuneScar', 36, 50), at('LumaraCity', 48, 62)]
curve(P(-86, 116), P(-6, 58), .22, (255, 255, 255)); curve(P(-187, 34), P(-184, 2), .0, (255, 255, 255)); curve(P(-132, -14), P(-6, 34), -.18, (255, 255, 255))      # ferries, harbour side to harbour side
curve(P(212, 8), P(258, -4), .2, (255, 255, 255)); curve(P(212, 60), P(232, 62), .1, (255, 255, 255)); curve(P(292, 14), P(296, 30), .0, (255, 255, 255))
for m, (x, y) in POS.items(): o.paste(ims[m], P(x, y))
curve(at('DuskmurkMarsh', 44, 7), at('HollowedCanyon', 9, 46), -.3, (255, 214, 90))
curve(at('LumaraEastRoad', 55, 22), at('Drakeshire', 9, 35), .3, (255, 214, 90)); curve(at('DuskRoad', 12, 46), at('NightfallCity', 54, 30), .15, (255, 214, 90)); curve(at('Magmaw', 22, 11), at('MareaLeague_Plaza', 18, 38), -.35, (255, 214, 90))
def tag(p, t, sub=None, gym=None, big=False, col=(24, 34, 58)):
    f, g = F(34 if big else 23), F(21); w = max(d.textlength(t, font=f), d.textlength(sub, font=g) if sub else 0) + 26; h = (46 if big else 34) + (26 if sub else 0); r = 25 if gym else 0
    x, y = p[0] - (w + r * 1.4) / 2 + r * 1.4, p[1] - h / 2; x = min(max(x, 8 + r * 2), W - w - 8); y = min(max(y, 8), H - h - 8)
    d.rounded_rectangle((x + 3, y + 4, x + w + 3, y + h + 4), 11, fill=(0, 0, 0, 90)); d.rounded_rectangle((x, y, x + w, y + h), 11, fill=col + (238,), outline=(255, 255, 255, 235), width=3)
    d.text((x + 13, y + (4 if big else 4)), t, font=f, fill='white')
    if sub: d.text((x + 13, y + (43 if big else 31)), sub, font=g, fill=(255, 226, 140))
    if gym: cx, cy = x - r * .55, y + h / 2; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(226, 62, 62), outline='white', width=4); d.text((cx, cy), str(gym), font=F(32), fill='white', anchor='mm')
isl = lambda x, y, t, s: (d.text(P(x, y), t, font=F(46), fill='white', anchor='mm', stroke_width=5, stroke_fill=(16, 46, 86)), d.text((P(x, y)[0], P(x, y)[1] + 40), s, font=F(25), fill=(214, 236, 255), anchor='mm', stroke_width=4, stroke_fill=(16, 46, 86)))
isl(-136, 26, 'TIDEMARK ISLE', 'island 1 - you start here'); isl(-136, -133, 'GLOAMREACH', 'island 2'); isl(291, -137, 'FRISKHOLD', 'island 3'); isl(297, 104, 'DUNE SCAR', 'island 4'); isl(190, -46, 'MAGMAW', 'island 5 - Helix base, then the League'); isl(50, -133, 'MAINLAND', 'gyms 5 to 8')
tag(at('TidemarkTown', 25, 31), 'Tidemark', 'Brooks - Water', 1); tag(at('DuskmurkTown', 30, 30), 'Duskmurk', 'Marley - Poison', 2); tag(at('GlaciaCity', 29, 32), 'Glacia', 'Gideon - Ice', 3); tag(at('DuneScar', 26, 29), 'Dune Scar', 'Apollo - Ground', 4)
tag(at('LumaraCity', 34, 40), 'Lumara', 'Royce - Electric', 5); tag(at('CloudRidge', 27, 29), 'Cloud Ridge', 'Tobias - Fighting/Psychic', 6); tag(at('Drakeshire', 30, 26), 'Drakeshire', 'Venessa - Dragon', 7); tag(at('NightfallCity', 31, 28), 'Noxlight', '??? - Dark', 8)
for m, x, y, t in (('TidemarkRoute1', 25, 30, 'Route 1'), ('TidemarkWoods', 27, 24, 'Tidemark Woods'), ('TidemarkPoint', 27, 22, 'Tidemark Point'), ('DuskmurkMarsh', 30, 32, 'Duskmurk Marsh'), ('HollowedCanyon', 32, 36, 'Hollowed Canyon'), ('FrostbiteRoute', 29, 34, 'Frostbite Route'), ('DuneScarDesert', 34, 34, 'Dune Scar Desert'),
                   ('LumaraNorthRoad', 27, 34, 'North Road'), ('LumaraEastRoad', 30, 30, 'East Road'), ('DuskRoad', 28, 26, 'Dusk Road'), ('Magmaw', 30, 46, 'Magmaw'), ('MareaLeague_Plaza', 18, 22, 'Marea League')): tag(at(m, x, y), t, col=(70, 82, 104))
for m, x, y, t in (('HollowedCanyon', 27, 5, 'Helix Dig Site'), ('FrostbiteRoute', 22, 5, 'Frostbite Cavern'), ('DuneScarDesert', 47, 8, 'Aegis Ruins'), ('LumaraCity', 36, 20, 'Helix Tower'), ('LumaraCity', 14, 9, 'Old Victory Road'), ('Magmaw', 45, 20, 'Helix Hideout'), ('Magmaw', 14, 33, 'Pyro Cave'), ('Magmaw', 22, 9, 'New Victory Road')): tag(at(m, x, y), t, col=(116, 44, 128))
d.text((W // 2 - 450, H - 100), 'THE MAREA REGION', font=F(58), fill='white', anchor='mm', stroke_width=6, stroke_fill=(16, 46, 86))
x, y = W - 520, H - 200                       # legend
d.rounded_rectangle((x, y, x + 400, y + 172), 14, fill=(16, 34, 64, 225), outline='white', width=3); d.ellipse((x + 18, y + 14, x + 48, y + 44), fill=(226, 62, 62), outline='white', width=3); d.text((x + 66, y + 16), 'town with a gym', font=F(24), fill='white')
d.rounded_rectangle((x + 16, y + 58, x + 52, y + 82), 6, fill=(116, 44, 128), outline='white', width=2); d.text((x + 66, y + 56), 'dungeon / story place', font=F(24), fill='white')
d.line((x + 14, y + 110, x + 54, y + 110), fill='white', width=6); d.text((x + 66, y + 96), 'ferry', font=F(24), fill='white'); d.line((x + 14, y + 148, x + 54, y + 148), fill=(255, 214, 90), width=6); d.text((x + 66, y + 134), 'cave or tunnel', font=F(24), fill='white')
o.save(sys.argv[1]); print(o.size)
