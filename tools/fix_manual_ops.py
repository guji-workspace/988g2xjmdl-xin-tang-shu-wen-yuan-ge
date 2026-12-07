"""换过图（manual）的页去掉旧拆页 crop（不再是源图的平移裁切，pagemeta 会按 crop 映出界），旧框写进 manual 说明。
用法: fix_manual_ops.py <书id> <册> [--apply]"""
import sys, json
from guji_manager._cv import sources as S
from guji_manager.cli_source import _src
book, vol = sys.argv[1], sys.argv[2]; apply = '--apply' in sys.argv
rep = json.load(open('/home/user/work/fixhalf/report.json'))['pages']
src = _src(); t = S.read_table(src, book, S.norm_vol(vol)); n = 0
for p in t['pages']:
    ops = p.get('ops') or []
    if any('manual' in o for o in ops) and any('crop' in o for o in ops):
        crop = next(o['crop'] for o in ops if 'crop' in o); m = next(o for o in ops if 'manual' in o)
        sc = rep.get(str(int(p['seq'][:4])), {}).get('scale')
        p['ops'] = [{'manual': f"{m['manual']}。原拆页框 crop={crop}（源图坐标），放大 {sc} 倍后按版心重拆，不再是源图平移裁切", 'by': m.get('by', 'WYG-B')}]; n += 1
print(book, vol, 'r', t.get('rev'), '改 ops', n)
for k in ("rev", "prev", "prev_sha256", "created", "by", "why", "changed", "n_pages"): t.pop(k, None)
if apply and n:
    why = '换过图的页去掉旧拆页 crop，只留 manual（pagemeta 按整图检测页面范围；12-07 账号B）'
    out = S.publish(src, t, {}, by='WYG-B', why=why)
    if t.get('ws') and t.get('book'): S.write_pointer(src, t['ws'], t['book'], t['book_id'], t['vol'])
    print(f"✓ 发布 {out['book_id']}/{out['vol']} r{out['rev']:03d}：改动 {len(out['changed'])} 页")
