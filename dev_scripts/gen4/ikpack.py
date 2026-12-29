"""Read AdvanceMap exports (.bvd blocks, .dib tiles, PalN.pal palettes) from the Ikarus pack."""
import struct, os
from PIL import Image

ROOT = os.environ.get('IKARUS_DIR', '/tmp/ikarus')


def pal(path):
    d = open(path, 'rb').read()
    return [tuple(d[i * 4:i * 4 + 3]) for i in range(16)]


class TS:
    def __init__(self, n):
        d = os.path.join(ROOT, 'Tileset%d' % n)
        b = open(os.path.join(d, 'Tileset%d.bvd' % n), 'rb').read()
        self.count = struct.unpack_from('<I', b, 0)[0]
        self.meta = [struct.unpack_from('<8H', b, 4 + i * 16) for i in range(self.count)]
        off = 4 + self.count * 16
        self.attr = [struct.unpack_from('<I', b, off + i * 4)[0] for i in range(self.count)]
        self.tail = b[off + self.count * 4:]
        self.pals = [pal(os.path.join(d, 'Pal%d.pal' % i)) for i in range(13)]
        self.img = Image.open(os.path.join(d, 'Tileset%d.dib' % n)).convert('RGB')
        self.basepal = pal(os.path.join(d, 'Tileset%d.pal' % n))
        # tiles as colour indexes, by matching each pixel to the export palette
        lut = {c: i for i, c in reversed(list(enumerate(self.basepal)))}
        w, h = self.img.size
        px = self.img.load()
        self.tiles = []
        for ty in range(h // 8):
            for tx in range(w // 8):
                self.tiles.append([[lut.get(px[tx * 8 + x, ty * 8 + y], 0) for x in range(8)] for y in range(8)])
        self.miss = sum(1 for y in range(h) for x in range(w) if px[x, y] not in lut)


def draw_tile(img, ox, oy, tile, palette, hf, vf, transparent):
    px = img.load()
    for y in range(8):
        for x in range(8):
            c = tile[7 - y if vf else y][7 - x if hf else x]
            if transparent and c == 0:
                continue
            px[ox + x, oy + y] = palette[c]


def metatile_img(prim, sec, mid, pals):
    """Draw one metatile (id) using primary TS prim and secondary TS sec (or None)."""
    img = Image.new('RGB', (16, 16), pals[0][0])
    m = (prim.meta[mid] if mid < 640 else sec.meta[mid - 640])
    for layer in (0, 1):
        for i in range(4):
            v = m[layer * 4 + i]
            t, hf, vf, p = v & 0x3ff, (v >> 10) & 1, (v >> 11) & 1, v >> 12
            tile = prim.tiles[t] if t < 640 else (sec.tiles[t - 640] if sec and t - 640 < len(sec.tiles) else [[0] * 8] * 8)
            draw_tile(img, (i & 1) * 8, (i >> 1) * 8, tile, pals[p], hf, vf, layer == 1)
    return img


def sheet(prim, sec, start, count, pals, cols=16, scale=2):
    from PIL import ImageDraw
    rows = (count + cols - 1) // cols
    out = Image.new('RGB', (cols * 18 * scale, rows * 18 * scale), (0, 0, 0))
    d = ImageDraw.Draw(out)
    for k in range(count):
        mid = start + k
        im = metatile_img(prim, sec, mid, pals).resize((16 * scale, 16 * scale), Image.NEAREST)
        x, y = (k % cols) * 18 * scale, (k // cols) * 18 * scale
        out.paste(im, (x, y + 2 * scale))
        d.text((x, y), '%x' % mid, fill=(255, 255, 0))
    return out
