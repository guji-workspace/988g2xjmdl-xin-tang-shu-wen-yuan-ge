"""半分辨率灰度 djvu 页（0272 冊 43、50、55、64、69、73 等）：去底色二值化，按版框高度放大到正常页尺度（版框高约 2600px），
按框线拆四个半叶（a 上开右、b 上开左、c 下开右、d 下开左，边距 48px，同 mk_splits）。
用法: fix_halfres.py <djvu> <页,页..> <outdir> [正常版框高=2600]"""
import sys, io, json, subprocess, numpy as np
from PIL import Image, ImageFilter
M = 48
djvu, pages, out = sys.argv[1], [int(x) for x in sys.argv[2].split(',')], sys.argv[3]
REF = float(sys.argv[4]) if len(sys.argv) > 4 else 2600.0
def dec(p):
    b = subprocess.run(['ddjvu', '-format=pgm', f'-page={p}', djvu, '-'], capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(b)).convert('L')
def binar(im):
    bg = np.asarray(im.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(25)), dtype=float) + 1
    r = np.asarray(im, dtype=float) / bg
    return r < 0.72                                    # True = 墨
def runs(mask):
    idx = np.where(mask)[0]; cl = []
    for i in idx:
        if cl and i - cl[-1][-1] <= 4: cl[-1].append(i)
        else: cl.append([i])
    return [(c[0], c[-1]) for c in cl]
OVR = {(43, 0): 958}   # 人看图定的版心 x（源图像素）：djvu 43 上开目录页鱼尾小、页外阴影宽，自动找偏
rep = {'ref_block_h': REF, 'pages': {}}
for p in pages:
    g = binar(dec(p)); h, w = g.shape
    k = np.convolve(g.mean(1), np.ones(9) / 9, 'same'); ys = int(h * .4) + int(np.argmin(k[int(h * .4):int(h * .6)]))
    blocks = []
    for y0, y1 in ((0, ys), (ys, h)):
        seg = g[y0:y1]
        ry = np.where(seg.mean(1) > 0.05)[0]; cx = np.where(seg.mean(0) > 0.05)[0]
        if len(ry) < 100 or len(cx) < 100: blocks.append(None); continue
        blocks.append((int(cx.min()), int(cx.max()), y0 + int(ry.min()), y0 + int(ry.max())))
    hs = [b[3] - b[2] for b in blocks if b]
    s = min(2.2, max(1.6, REF / float(np.median(hs)))) if hs else 1.9
    img = Image.fromarray(np.where(g, 0, 255).astype('uint8')).resize((round(w * s), round(h * s)), Image.LANCZOS)
    img = img.point(lambda v: 0 if v < 128 else 255).convert('RGB'); W, H = img.size
    halves = {}
    for bi, (blk, pp) in enumerate(zip(blocks, ('ab', 'cd'))):
        if not blk: continue
        x0, x1, t, b = [round(v * s) for v in blk]
        G = np.asarray(img.convert('L'))[t:t + (b - t) // 3, x0:x1] < 128   # 上三分之一找鱼尾（实心黑块）
        K = 21; c = np.pad(G.astype(np.int32), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        box = c[K:, K:] - c[:-K, K:] - c[K:, :-K] + c[:-K, :-K]
        n = G.shape[1]; lo, hi = int(n * .35), int(n * .65)
        ys_, xs_ = np.where(box[:, lo:hi] >= K * K * 0.97)
        if len(xs_):                                      # 鱼尾可能被粗笔字误中：按列聚簇，取像素最多的一簇
            u, cnt = np.unique(xs_ // 30, return_counts=True); k = u[np.argmax(cnt)]
            sel = xs_[(xs_ // 30 >= k - 1) & (xs_ // 30 <= k + 1)]
            xm = x0 + lo + int(np.median(sel)) + K // 2
        else: xm = (x0 + x1) // 2
        fish = bool(len(xs_))
        if (p, bi) in OVR: xm = round(OVR[(p, bi)] * s); fish = 'manual'
        for part, box in ((pp[0], (xm, t - M, x1 + M, b + M)), (pp[1], (x0 - M, t - M, xm, b + M))):
            box = (max(0, box[0]), max(0, box[1]), min(W, box[2]), min(H, box[3]))
            img.crop(box).save(f'{out}/{p:04d}{part}.png'); halves[part] = [box[2] - box[0], box[3] - box[1], fish]
    rep['pages'][p] = {'scale': round(s, 3), 'src': [w, h], 'blocks_src': [list(map(int, b)) if b else None for b in blocks], 'halves': halves}
json.dump(rep, open(f'{out}/report.json', 'w'), indent=1); print(json.dumps(rep))
