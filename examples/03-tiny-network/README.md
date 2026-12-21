# 实验 3：20 行训练一个神经网络

## 边界为什么在这里拐弯？

打开生成的图，先遮住准确率。找一个被另一种颜色包围的点，再找一片密集区域。若为孤立点单独绕一道弯，你预计周围新点会受什么影响？

把训练与测试准确率并排记下。两者都高也不能证明换一种噪声仍有效。想比较网络大小时，固定数据、划分和随机种子，在验证集上选设置，最后才看测试成绩。

目标：训练一个有两个隐藏层的网络，把“月亮形”的两类点分开，亲眼看到非线性决策边界。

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
| `max_iter=2000` | 示例循环 300 轮，两者只对照训练轮数的概念，停止条件不同 |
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
