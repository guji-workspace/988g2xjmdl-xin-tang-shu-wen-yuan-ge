"""借库首跑统计：firstrun_stats.py <products目录> <册>  → JSON（整册/正文页放行率、待审构成、页型、对位失败页）"""
import json, glob, sys, collections, os
R = os.path.join(sys.argv[1], sys.argv[2])
def pj(step, f): return json.load(open(f))[step]
ptype = {}
for f in glob.glob(f'{R}/border_detect_gate/p*.json'):
    d = json.load(open(f)); m = d.get('border_detect_gate_manifest') or d.get('border_detect_gate') or {}
    ptype[int(f[-9:-5])] = m.get('page_type')
tot = adm = btot = badm = 0; reasons = collections.Counter(); low = []
for f in sorted(glob.glob(f'{R}/char_decide/p*.json')):
    p = int(f[-9:-5]); cols = pj('char_decide', f).get('columns') or []
    n = a = 0
    for c in cols:
        for ch in c.get('chars') or []:
            n += 1
            if ch.get('admit'): a += 1
            else: reasons[ch.get('pending_reason')] += 1
    tot += n; adm += a
    if ptype.get(p) == 'body': btot += n; badm += a
    if n >= 20 and a / n < 0.8: low.append((p, ptype.get(p), n, a))
align_fail = []
for f in glob.glob(f'{R}/align_ref/p*.json'):
    d = json.load(open(f)); m = list(d.values())[0] if len(d) == 1 else d
    s = json.dumps(m, ensure_ascii=False)
    if '"aligned": false' in s or '"ok": false' in s: align_fail.append(int(f[-9:-5]))
out = dict(vol=sys.argv[2], pages=len(ptype), page_types=dict(collections.Counter(ptype.values())), cells=tot, admit=adm,
           admit_rate=round(adm / tot, 4) if tot else None, body_cells=btot, body_admit=badm,
           body_rate=round(badm / btot, 4) if btot else None, pending=tot - adm, pending_reasons=dict(reasons.most_common()),
           low_pages=sorted(low)[:30], align_fail_pages=sorted(align_fail)[:30], n_align_fail=len(align_fail))
print(json.dumps(out, ensure_ascii=False))
