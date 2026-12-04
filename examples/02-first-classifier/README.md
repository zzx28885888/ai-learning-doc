# 实验 2：训练你的第一个分类器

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
