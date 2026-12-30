"""sheet.py 'glob' out.png cols [step] [scale]: contact sheet with file names."""
import glob, sys
from PIL import Image, ImageDraw
fs = sorted(glob.glob(sys.argv[1]))[::int(sys.argv[4]) if len(sys.argv) > 4 else 1]; n = int(sys.argv[3]); s = float(sys.argv[5]) if len(sys.argv) > 5 else 1
w, h = int(240 * s), int(160 * s); o = Image.new('RGB', (n * (w + 2), (len(fs) + n - 1) // n * (h + 14)), (60, 0, 60)); d = ImageDraw.Draw(o)
for i, f in enumerate(fs):
    x, y = i % n * (w + 2), i // n * (h + 14); o.paste(Image.open(f).convert('RGB').resize((w, h), 0), (x, y + 12)); d.text((x + 2, y), f.split('/')[-1][:-4][:36], fill='white')
o.save(sys.argv[2]); print(len(fs), o.size)
