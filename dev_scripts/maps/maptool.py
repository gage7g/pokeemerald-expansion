#!/usr/bin/env python3
"""Shining Helix map tools: render FRLG layouts to PNG and read/write map.bin blocks.
Run from the repo root."""
import json, struct, os
from PIL import Image

TILESET_DIRS = {}
def _scan_tilesets():
    # gTileset_X -> data/tilesets/... dir, from src/data/tilesets/headers.h + graphics.h
    hdr = open('src/data/tilesets/headers.h').read()
    gfx = open('src/data/tilesets/graphics.h').read() + open('src/data/tilesets/metatiles.h').read()
    import re
    for m in re.finditer(r'const struct Tileset (gTileset_\w+) =\s*\{(.*?)\};', hdr, re.S):
        name, body = m.group(1), m.group(2)
        t = re.search(r'\.tiles\s*=\s*(\w+)', body).group(1)
        mt = re.search(r'\.metatiles\s*=\s*(\w+)', body).group(1)
        pm = re.search(r'\.palettes\s*=\s*(\w+)', body).group(1)
        tp = re.search(t + r'\[\]\s*=\s*INC\w*\("([^"]+)"', gfx)
        mp = re.search(mt + r'\[\]\s*=\s*INC\w*\("([^"]+)"', gfx)
        pp = re.search(pm + r'\[\]\[16\]\s*=\s*\{\s*INCGFX_U16\("([^"]+)/palettes/00\.pal"', gfx)
        TILESET_DIRS[name] = (tp.group(1) if tp else None, mp.group(1) if mp else None, pp.group(1) if pp else None)
    return TILESET_DIRS

def layouts():
    return {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}

def read_pal(path):
    w = open(path).read().split()
    return [tuple(map(int, w[3 + i * 3:6 + i * 3])) for i in range(16)]

class Tileset:
    def __init__(self, name):
        if not TILESET_DIRS:
            _scan_tilesets()
        tiles_path, mt_path, pal_dir = TILESET_DIRS[name]
        d = os.path.dirname(mt_path)
        pal_dir = pal_dir or d
        self.dir = d
        self.tiles = Image.open(os.path.join(d, 'tiles.png'))
        self.ntiles = self.tiles.width // 8 * (self.tiles.height // 8)
        raw = open(os.path.join(d, 'metatiles.bin'), 'rb').read()
        self.metatiles = [struct.unpack_from('<8H', raw, i * 16) for i in range(len(raw) // 16)]
        araw = open(os.path.join(d, 'metatile_attributes.bin'), 'rb').read()
        self.attrs = [struct.unpack_from('<I', araw, i * 4)[0] for i in range(len(araw) // 4)]
        self.pals = []
        for i in range(16):
            p = os.path.join(pal_dir, 'palettes', '%02d.pal' % i)
            self.pals.append(read_pal(p) if os.path.exists(p) else [(0, 0, 0)] * 16)

class Renderer:
    def __init__(self, layout):
        self.p = Tileset(layout['primary_tileset'])
        self.s = Tileset(layout['secondary_tileset'])
        self.cache = {}
        self.pals = self.p.pals[:7] + self.s.pals[7:13] + [[(0, 0, 0)] * 16] * 3

    def tile_img(self, tnum, pal, hf, vf):
        key = (tnum, pal, hf, vf)
        if key in self.cache:
            return self.cache[key]
        ts, idx = (self.p, tnum) if tnum < 640 else (self.s, tnum - 640)
        img = Image.new('RGBA', (8, 8), (0, 0, 0, 0))
        if idx < ts.ntiles:
            tx, ty = idx % 16 * 8, idx // 16 * 8
            src = ts.tiles.crop((tx, ty, tx + 8, ty + 8)).load()
            out = img.load()
            for y in range(8):
                for x in range(8):
                    c = src[x, y]
                    if c:
                        r, g, b = self.pals[pal][c]
                        out[x, y] = (r, g, b, 255)
            if hf: img = img.transpose(Image.FLIP_LEFT_RIGHT)
            if vf: img = img.transpose(Image.FLIP_TOP_BOTTOM)
        self.cache[key] = img
        return img

    def metatile_img(self, mid):
        key = ('m', mid)
        if key in self.cache:
            return self.cache[key]
        ts, i = (self.p, mid) if mid < 640 else (self.s, mid - 640)
        img = Image.new('RGBA', (16, 16), (0, 0, 0, 255))
        if i < len(ts.metatiles):
            ents = ts.metatiles[i]
            for layer in range(2):
                for k in range(4):
                    e = ents[layer * 4 + k]
                    t = self.tile_img(e & 0x3FF, (e >> 12) & 0xF, e & 0x400, e & 0x800)
                    img.alpha_composite(t, ((k % 2) * 8, (k // 2) * 8))
        self.cache[key] = img
        return img

def read_blocks(layout):
    raw = open(layout['blockdata_filepath'], 'rb').read()
    w, h = layout['width'], layout['height']
    return [[struct.unpack_from('<H', raw, (y * w + x) * 2)[0] for x in range(w)] for y in range(h)]

def write_blocks(path, blocks):
    with open(path, 'wb') as f:
        for row in blocks:
            for b in row:
                f.write(struct.pack('<H', b))

def render(layout, blocks=None, grid=False, objects=()):
    r = Renderer(layout)
    blocks = blocks or read_blocks(layout)
    h, w = len(blocks), len(blocks[0])
    img = Image.new('RGBA', (w * 16, h * 16))
    for y in range(h):
        for x in range(w):
            img.paste(r.metatile_img(blocks[y][x] & 0x3FF), (x * 16, y * 16))
    if grid:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        for y in range(h):
            for x in range(w):
                if blocks[y][x] & 0xC00:
                    d.rectangle((x * 16 + 6, y * 16 + 6, x * 16 + 9, y * 16 + 9), fill=(255, 0, 0, 160))
        for x in range(0, w * 16, 16 * 5):
            d.line((x, 0, x, h * 16), fill=(0, 0, 0, 90))
        for y in range(0, h * 16, 16 * 5):
            d.line((0, y, w * 16, y), fill=(0, 0, 0, 90))
    if objects:
        from PIL import ImageDraw
        d = ImageDraw.Draw(img)
        for (x, y, col) in objects:
            d.rectangle((x * 16 + 2, y * 16 + 2, x * 16 + 13, y * 16 + 13), outline=col, width=2)
    return img

if __name__ == '__main__':
    import sys
    L = layouts()
    lay = L[sys.argv[1]]
    render(lay, grid='-g' in sys.argv).save(sys.argv[2])

def render_coords(layout, x0, y0, x1, y1, scale=2, blocks=None):
    """Crop of a layout with tile coordinates written on it (for picking chunks)."""
    from PIL import ImageDraw
    img = render(layout, blocks)
    img = img.crop((x0 * 16, y0 * 16, (x1 + 1) * 16, (y1 + 1) * 16)).resize(((x1 - x0 + 1) * 16 * scale, (y1 - y0 + 1) * 16 * scale), Image.NEAREST)
    d = ImageDraw.Draw(img)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px, py = (x - x0) * 16 * scale, (y - y0) * 16 * scale
            d.rectangle((px, py, px + 16 * scale - 1, py + 16 * scale - 1), outline=(0, 0, 0, 60))
            if x == x0 or y == y0 or (x % 5 == 0 and y % 5 == 0):
                d.text((px + 2, py + 2), '%d,%d' % (x, y), fill=(255, 255, 0, 255))
    return img

def metatile_sheet(layout, start, count, cols=16, scale=3):
    from PIL import ImageDraw
    r = Renderer(layout)
    rows = (count + cols - 1) // cols
    img = Image.new('RGBA', (cols * 16 * scale, rows * (16 * scale + 10)), (40, 40, 40, 255))
    d = ImageDraw.Draw(img)
    for i in range(count):
        mid = start + i
        x, y = i % cols * 16 * scale, i // cols * (16 * scale + 10)
        img.paste(r.metatile_img(mid).resize((16 * scale, 16 * scale), Image.NEAREST), (x, y + 10))
        d.text((x + 1, y), '%x' % mid, fill=(255, 255, 0, 255))
    return img

_FULL = None
def full_block(mid, default_elev=3, collide=False):
    """Most common full block value (with collision/elevation) used for this metatile in the game's maps."""
    global _FULL
    if _FULL is None:
        from collections import Counter, defaultdict
        c = defaultdict(Counter)
        for lay in layouts().values():
            if lay.get('primary_tileset') != 'gTileset_General_Frlg':
                continue
            try:
                for row in read_blocks(lay):
                    for b in row:
                        c[b & 0x3FF][b] += 1
            except Exception:
                pass
        _FULL = {k: v.most_common(1)[0][0] for k, v in c.items()}
    if mid in _FULL and mid < 640:
        return _FULL[mid]
    return mid | (default_elev << 12) | (0x400 if collide else 0)

def building_bounds(layout, door_x, door_y):
    """Bounding box of the secondary-tileset building that holds this door (flood fill)."""
    b = read_blocks(layout)
    H, W = len(b), len(b[0])
    seen, stack = set(), [(door_x, door_y)]
    while stack:
        x, y = stack.pop()
        if (x, y) in seen or not (0 <= x < W and 0 <= y < H):
            continue
        if (b[y][x] & 0x3FF) < 0x280:
            continue
        seen.add((x, y))
        stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    xs = [p[0] for p in seen]; ys = [p[1] for p in seen]
    return min(xs), min(ys), max(xs), max(ys)

def chunk(layout, x0, y0, x1, y1):
    b = read_blocks(layout)
    return [row[x0:x1 + 1] for row in b[y0:y1 + 1]]
