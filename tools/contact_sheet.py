"""页缩略图拼图（看页型用）：contact_sheet.py <data_full目录> <out.png> <册/页> ...   例：24/3 24/4 12/8"""
import sys
from PIL import Image, ImageDraw
root, out, items = sys.argv[1], sys.argv[2], [x.split('/') for x in sys.argv[3:]]
cols, tw, th = 16, 110, 170
rows = (len(items) + cols - 1) // cols
c = Image.new('L', (cols * (tw + 4), rows * (th + 16)), 255); d = ImageDraw.Draw(c)
for k, (v, p) in enumerate(items):
    i = Image.open(f'{root}/{v}/{p}.png').convert('L'); i.thumbnail((tw, th))
    x = (k % cols) * (tw + 4); y = (k // cols) * (th + 16)
    c.paste(i, (x, y + 14)); d.text((x + 2, y), f'{v}/{p}', fill=0)
c.save(out)
