# -*- coding: utf-8 -*-
"""200 条真实留出的 A/B 盲测表：把基准版和新版的转写并排，A/B 顺序按 id 哈希定，映射另存。"""
import json, sys, os, hashlib

def load(p):
    d = json.load(open(p, encoding='utf-8'))
    rows = d.get('rows') or []
    out = {}
    for r in rows:
        rid = r.get('id') or r.get('key')
        out[rid] = r
    return out, d.get('summary', {})

def main(base_p, new_p, out_md, map_p):
    b, bs = load(base_p); n, ns = load(new_p)
    ids = [i for i in b if i in n]
    lines = ['# 200 条真实留出 A/B 盲测', '', f'基准 {os.path.basename(base_p)} CER {bs.get("cer")}；新版 {os.path.basename(new_p)} CER {ns.get("cer")}', '', '| # | A | B | 听感 谁更准 |', '|---|---|---|---|']
    mapping = {}
    for k, rid in enumerate(sorted(ids), 1):
        rb, rn = b[rid], n[rid]
        swap = int(hashlib.md5(str(rid).encode()).hexdigest(), 16) % 2 == 0
        A, B = (rn, rb) if swap else (rb, rn)
        mapping[k] = {'id': rid, 'A': 'new' if swap else 'base', 'B': 'base' if swap else 'new'}
        lines.append('| %d | %s | %s |  |' % (k, A.get('hyp', ''), B.get('hyp', '')))
    open(out_md, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    json.dump(mapping, open(map_p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', out_md, 'rows', len(ids))

if __name__ == '__main__':
    main(*sys.argv[1:5])
