"""把 fix_halfres.py 拆出的半叶换进 R2 页表（同一册一次出一版）。用法: publish_halfres.py <书id> <册> <目录> <djvu页,..> [--apply]"""
import sys, json
from pathlib import Path
from guji_manager._cv import sources as S
from guji_manager.cli_source import _src
book, vol, d, pages = sys.argv[1], sys.argv[2], Path(sys.argv[3]), [int(x) for x in sys.argv[4].split(',')]
apply = '--apply' in sys.argv
WHY = 'Commons 0272冊此页是半分辨率灰度扫描（约 2000×3000，96dpi），原拆页为 ~900×1450 窄条且有切错；按版框高放大到正常页尺度（约 1.8–1.9 倍）、去底色二值化、按版心重拆（tools/fix_halfres.py，12-07 账号B）'
src = _src(); t = S.read_table(src, book, S.norm_vol(vol)); blobs = {}
seqs = {p['seq'] for p in t['pages']}; n = 0
for p in pages:
    for part in 'abcd':
        seq = f'{p:04d}{part}'; f = d / f'{seq}.png'
        if seq not in seqs or not f.exists(): print('  跳过', seq, seq in seqs, f.exists()); continue
        t, b = S.with_page(t, seq, f.read_bytes(), WHY, 'WYG-B'); blobs.update(b); n += 1
print(f'{book}/{vol} r{t.get("rev")}: 换 {n} 页')
for k in ("rev", "prev", "prev_sha256", "created", "by", "why", "changed", "n_pages"): t.pop(k, None)
if apply:
    out = S.publish(src, t, blobs, by='WYG-B', why=WHY)
    if t.get('ws') and t.get('book'): S.write_pointer(src, t['ws'], t['book'], t['book_id'], t['vol'])
    print(f"✓ 发布 {out['book_id']}/{out['vol']} r{out['rev']:03d}：{out['n_pages']} 页，改动 {len(out['changed'])} 页")
