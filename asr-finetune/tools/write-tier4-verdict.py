# -*- coding: utf-8 -*-
"""读 tmp/tier4-results.json，按 8.1/8.3 门槛判定，写计划附录与交接单结论。"""
import json, os, sys, datetime
R = r'D:\Study\asr-finetune'
S = os.path.join(R, 'tmp', 'tier4-results.json')
PLAN = r'D:\Study\ASR微调数据集计划.md'
HAND = r'D:\Study\ASR微调项目交接.md'
TH = {'aishell': 3.25, 'cs': 8.5, 'scene': 3.35}
if not os.path.exists(S):
    print('no results file'); sys.exit(1)
summ = json.load(open(S, encoding='utf-8'))
cands = summ.get('candidates', {})
rows = []
for tag, c in cands.items():
    cer = c.get('cer', {})
    if not all(k in cer for k in TH):
        continue
    over = {k: round(cer[k] - TH[k], 3) for k in TH}
    passes = all(cer[k] <= TH[k] for k in TH)
    worst = max(over.values())
    rows.append({'tag': tag, 'epochs': c.get('epochs'), 'cer': {k: round(cer[k], 3) for k in TH},
                 'over': over, 'pass': passes, 'worst': worst, 'extra': {k: round(cer[k], 3) for k in cer if k not in TH}})
if not rows:
    print('no candidate with all three sets'); sys.exit(1)
rows_p = [r for r in rows if r['pass']]
if rows_p:
    pick = min(rows_p, key=lambda r: sum(r['cer'].values()))
    verdict = '采用'
else:
    pick = min(rows, key=lambda r: r['worst'])
    verdict = '失败'
d = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
def line(r):
    return '| %s | %s | %.2f | %.2f | %.2f | %s |' % (r['tag'], r['epochs'], r['cer']['aishell'], r['cer']['cs'], r['cer']['scene'], '过' if r['pass'] else '未过')
plan_add = ['', '### 第 4 档结果（%s）' % d,
            '候选与门槛（AISHELL 3.25、CS 8.5、场景 3.35）：', '',
            '| 候选 | 轮次 | AISHELL | CS | 场景 | 判定 |', '|---|---|---|---|---|---|']
plan_add += [line(r) for r in rows]
plan_add += ['', '采纳：%s（%s）。' % (pick['tag'], verdict),
             '补充指标：' + '，'.join('%s %.2f' % (k, v) for k, v in pick['extra'].items()) if pick['extra'] else '',
             '依据：8.1/8.3 门槛；全过取综合最高，无人全过取最差项离门槛最近（计划 7.2）。']
with open(PLAN, 'a', encoding='utf-8') as f:
    f.write('\n'.join(plan_add) + '\n')
hand_add = ['', '### 20 第 4 档结论（%s）' % d,
            '- 当前工作单元：第 4 档训练与评测完成。',
            '- 已完成：训练 06-runs\\sensevoice-tier4，15 轮；评测结果 tmp\\tier4-results.json；采纳候选 %s。' % pick['tag'],
            '- 数值：AISHELL %.2f、CS %.2f、场景 %.2f（门槛 3.25 / 8.5 / 3.35）→ %s。' % (pick['cer']['aishell'], pick['cer']['cs'], pick['cer']['scene'], verdict),
            '- 未完成：结论复核与交接单折叠。',
            '- 下一步：人工复核计划第 4 档结果小节，确认后进入发布/收尾。',
            '- 阻塞：无。']
with open(HAND, 'a', encoding='utf-8') as f:
    f.write('\n'.join(hand_add) + '\n')
print('verdict', verdict, 'pick', pick['tag'], json.dumps(pick, ensure_ascii=False))
