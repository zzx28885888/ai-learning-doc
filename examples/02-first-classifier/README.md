# 实验 2：训练你的第一个分类器

## 少学一些，分数反而更高？

运行前先填三组训练和测试数量。用 150 分别乘 0.2、0.5、0.8，测试集应有 30、75、120 条。完整报告重新使用 0.2，把各类别的 support 相加核对。

第一组错一题约掉 3.33 个百分点，第三组只掉约 0.83 个百分点。两次连题目都换了。想单独研究训练量，需固定同一测试集，再从剩余样本里抽取不同数量训练。

目标：用 sklearn 训练鸢尾花分类器，观察训练集比例对结果的影响。

## 1. 准备

```bash
cd examples/02-first-classifier
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## 2. 运行

```bash
python classifier.py
```

## 3. 预期输出

```text
| test_size | 训练样本 | 测试样本 | 准确率 |
| --- | --- | --- | --- |
| 0.2 | 120 | 30 | 0.967 |
| 0.5 | 75 | 75 | 0.947 |
| 0.8 | 30 | 150 | 0.917 |
```

具体数字可能略有差异。观察：**训练样本越少，结果波动越大。**

## 4. 扩展

1. 把 `LogisticRegression` 换成 `KNeighborsClassifier`，比较结果。
2. 故意把标签打乱，看准确率会不会降到随机水平（三分类约 0.33）。
3. 换几个 `random_state`，观察波动。

## 5. 常见问题

| 现象 | 处理 |
| --- | --- |
| `ModuleNotFoundError` | 确认虚拟环境已激活，重新 `pip install` |
| 准确率异常高 | 检查是否把测试集拿去训练了 |
| 准确率约 0.33 | 三分类随机水平，模型可能没学到东西 |
