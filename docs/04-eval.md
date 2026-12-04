# 评测

## 测试集

| 集 | 条数 | 用途 |
|---|---|---|
| AISHELL-1 test | 7,176 | 通用中文，门槛 ≤3.25% |
| CS 500 | 500 | 中英混说，门槛 ≤8.5% |
| 场景 1,482 | 1,482 | 场景句，基线 4.79%，门槛 ≤3.35% |
| 技术词 200 | 200 | 技术术语，第 2 档起加入 |
| 新技术词 200 | 200 | 独立新测试集，第 3 档加入 |

## CER

字符错误率 = (替换+删除+插入) / 参考字符数。比对前两边都做归一化：转小写、去标点与空格、数字统一写中文；推理用 ITN 关闭（woitn），与标签规则一致。

## 跑法

```bash
# 单模型
python tools/cer_parallel.py --pairs pairs.jsonl --model runs/xxx-sherpa/model.int8.onnx --workers 4 --out out.json
```

结果 JSON 里存 summary（n、cer、totErr、totLen、elapsedSec）与逐条结果；多个候选用同一份 pairs 跑，保证可比。
