# 脚本

- normalize_label.py：标签归一化（中文连写、英文前后空格、小写、去标点、数字中文）
- 其余步骤（建库、合成、训练、评测、导出）按 docs/ 里的命令执行；脚本会在后续提交补上，路径全部走 configs/paths.yaml。

## 依赖

```
funasr>=1.4
torch>=2.6
sherpa-onnx>=1.13
```
