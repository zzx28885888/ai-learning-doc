# 实验 3：20 行训练一个神经网络

目标：训练一个二层网络，把“月亮形”的两类点分开，亲眼看到非线性决策边界。

书里用的是 PyTorch。这个示例改用 sklearn 的 `MLPClassifier`，原因很简单：**不用装 2 GB 的 PyTorch，也能看到同样的效果。**

## 1. 准备

```bash
cd examples/03-tiny-network
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## 2. 运行

```bash
python train_tiny_net.py
```

输出：

```text
训练集准确率：0.983
测试集准确率：0.980
已保存 decision_boundary.png
```

打开 `decision_boundary.png`，你会看到一条弯曲的边界把两个月牙分开。

## 3. 对应书里的 PyTorch 版本

| sklearn | PyTorch |
| --- | --- |
| `MLPClassifier(hidden_layer_sizes=(16,16))` | 两个 `Linear(16)` + `ReLU` |
| `solver="adam"` | `torch.optim.Adam` |
| `max_iter=2000` | `for epoch in range(300)` |
| `predict_proba` | `model(x)` + `Sigmoid` |

想跑原版，按书里安装：

```bash
pip install torch matplotlib scikit-learn
```

## 4. 扩展

1. 把隐藏层从 `(16, 16)` 改成 `(2,)`，观察欠拟合。
2. 把 `learning_rate_init` 从 0.01 改成 1.0，观察震荡/不收敛。
3. 把数据噪声从 0.2 改成 0.5，观察边界变得多复杂。
4. 把 `activation="relu"` 改成 `"tanh"`，比较结果。

## 5. 常见问题

| 现象 | 处理 |
| --- | --- |
| 图是空白 | 确认 `decision_boundary.png` 生成在当前目录 |
| 准确率上不去 | 调大 `max_iter`，或检查数据噪声 |
| 训练集高、测试集低 | 过拟合，减少隐藏层或加正则 |
