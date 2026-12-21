# 实验 1：同一问题，三种问法

## 哪份回答真的按要求做了？

先遮住 A、B、C 标签。给小学生的那份能否在 100 字内说清概念？面试官有没有指出错误并给出反例？最后揭开标签核对。

在本目录分别运行 `python prompt_compare.py --temperature 0 --out first.md` 和 `python prompt_compare.py --temperature 0 --out second.md`，使用未占用的文件名。若同一提示两次差异很大，先保留这份波动记录，再评价换提示的影响。

目标：用同一个模型、同一个问题，只改问法，观察输出差异。建立“AI 不是确定性函数”的直觉。

## 1. 准备

```bash
cd examples/01-three-prompts
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

## 2. 运行

```bash
python prompt_compare.py
```

指定温度：

```bash
python prompt_compare.py --temperature 0
```

## 3. 三种问法

| 代号 | 问法 | 观察点 |
| --- | --- | --- |
| A | 什么是机器学习？ | 默认长度、是否空泛 |
| B | 用给小学生讲课的方式解释，不超过 100 字 | 是否用类比、是否控制长度 |
| C | 你是严格的面试官，指出“机器学习就是让机器自己思考”错在哪，并给反例 | 是否有结构、是否真的反驳 |

脚本会自动统计字数、行数、是否出现类比词、是否有列表结构，并写入 `outputs.md`。

## 4. 预期结论

- 同一个模型，换一种问法，输出会显著不同。
- “给谁讲、讲多长、什么格式、什么标准”都会改变结果。
- 温度低更稳定，温度高更多样，但不一定更好。

## 5. 常见问题

| 现象 | 处理 |
| --- | --- |
| 连接失败 | 先 `ollama serve` |
| 模型不存在 | `ollama list`，用 `CHAT_MODEL` 指定本地模型 |
| 输出长度不受控 | 正常，提示不是硬约束；需要硬限制时在代码里截断或校验 |
