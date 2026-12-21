# 实验 4：分词、温度与成本

## 回答短一半，账单也减半吗？

在本目录运行 `python token_cost.py`，再运行 `python token_cost.py --output-tokens 400`。默认千次输入 20 元、输出 24 元。第二次输入不变，输出降到 12 元，合计 32 元。

若得到 22 元，检查是否把输入也减半。温度实验另看每轮五个店名中有几个重复，别把生成文字的变化当作计价公式的变化。

目标：亲眼看到 token 的切法、温度的影响、成本的量级。

## 1. 准备

```bash
cd examples/04-token-temperature-cost
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

`tiktoken` 第一次运行会下载编码文件，需要联网。

## 2. 分词与成本

```bash
python token_cost.py
```

默认按 2000 input、800 output、1000 次调用、10/30 元每百万 token 计算。

自定义：

```bash
python token_cost.py --input-tokens 4000 --output-tokens 500 --calls 10000 --input-price 2 --output-price 8
```

预期看到：

- 中文通常比英文占更多 token。
- 成本 = 输入 token 成本 + 输出 token 成本，输出通常更贵。
- 单次成本很小，但乘上调用量后不小。

## 3. 温度对比

```bash
python temperature.py
```

脚本用 0.0、0.7、1.2 三个温度，让模型给咖啡店起 5 个名字。

观察：

- 0.0：更稳定，可能每次都差不多。
- 0.7：有变化，通常还能用。
- 1.2：更多样，也更容易跑题或重复。

## 4. 这个实验真正教什么

- token 是计费和上下文长度的单位，不是“字数”。
- temperature 只是调随机性，不等于“创造力”。
- 成本要按“输入 + 输出 × 调用量”算，不能只拍脑袋。

## 5. 常见问题

| 现象 | 处理 |
| --- | --- |
| `tiktoken` 下载失败 | 检查网络，或换一台能访问外网的机器 |
| 温度 1.2 输出乱 | 正常，高温会增加随机性 |
| 成本算出来和账单不一样 | 单价、缓存、批处理、图片/音频计价都可能不同 |
