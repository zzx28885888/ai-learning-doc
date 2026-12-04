# 实验 10：给 RAG 建 20 条评测

目标：把“感觉能用”变成“可以比较”。固定 20 条问题，只改一个变量，看 Hit@4 和拒答率怎么变。

## 1. 准备

```bash
cd examples/10-rag-eval
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
ollama pull nomic-embed-text
```

`docs/` 里是 8 篇虚构产品 NoteFlow 的文档，共 8 个块。`eval_set.jsonl` 是 20 条评测问题：17 条有答案，3 条无答案。

## 2. 运行

只测检索：

```bash
python run_eval.py
```

同时检查无答案问题会不会拒答（会多调用 3 次模型）：

```bash
python run_eval.py --judge
```

换检索条数：

```bash
python run_eval.py --k 8
```

结果会打印成表格，并写入 `results.json`。

## 3. 指标怎么算

| 指标 | 含义 |
| --- | --- |
| `Hit@k` | 有答案问题中，前 k 个块同时命中预期文档和关键词的比例 |
| `来源命中` | 前 k 个块里出现预期文档的比例 |
| `关键词命中` | 前 k 个块里出现预期关键词的比例 |
| `拒答正确率` | 无答案问题中，模型回答包含“未找到/未提供/无法”等标记的比例 |

有答案问题必须**文档对 + 关键词对**才算命中，避免“召回了同一个文件但没召回正确段落”。

## 4. 基线结果

环境：Windows 11，`nomic-embed-text`，`qwen3.6:35b-a3b-q4_K_M-8k`，`k=4`，2026-12-03。

```text
文档块：8
Hit@4 = 0.88 (15/17)
来源命中 = 0.88
关键词命中 = 0.88
拒答正确率 = 1.00
```

未命中：

- `q04 年付有什么优惠？`：Top1 是 `refund.md`，`pricing.md` 没进前 4。
- `q08 可以把数据放在欧盟区域吗？`：Top1 是 `refund.md`，`security.md` 没进前 4。

这不是代码 bug，是 `nomic-embed-text` 对中文语义不够敏感。它主要面向英文。

## 5. 只改一个变量

按顺序做，每次只改一个：

1. `--k 8`：Hit@4 会变成 1.00，但这里总共只有 8 个块，等于把全部资料塞给模型。记录上下文长度和成本，别把它当成真实提升。
2. 换 `bge-m3`：

   ```bash
   ollama pull bge-m3
   ```

   ```powershell
   $env:EMBED_MODEL="bge-m3"
   python run_eval.py
   ```

   ```bash
   export EMBED_MODEL=bge-m3
   python run_eval.py
   ```

3. 改 `CHUNK_SIZE`（默认 500）：

   ```powershell
   $env:CHUNK_SIZE="300"
   python run_eval.py
   ```

4. 把 `--k` 和 embedding 模型同时改回去，确认差异确实来自你改的那一个变量。

把每次结果记到一张表里：

| 版本 | embedding | chunk | k | Hit@4 | 拒答率 | 延迟 | 结论 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v1 | nomic-embed-text | 500 | 4 | 0.88 | 1.00 | 待测 | 基线 |
| v2 | bge-m3 | 500 | 4 |  |  |  |  |
| v3 | bge-m3 | 300 | 4 |  |  |  |  |

## 6. 这个实验真正教什么

- 没有评测集，调 RAG 就是盲调。
- Hit@k 高不代表回答好；还要看拒答、引用、延迟和成本。
- 中文 RAG 首先该换 embedding 模型，而不是先换更大的生成模型。
- 20 条不够严谨，但足够帮你发现“明显不行”和“改完有没有变好”。

## 7. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 全部命中 | 文档太少或 k 太大 | 把 `k` 调到 2，或增加文档 |
| 全部不命中 | embedding 模型不对 | `ollama list` 确认模型，换 `bge-m3` |
| `--judge` 很慢 | 每条无答案问题都要调模型 | 正常，先只用检索指标 |
| 结果和 README 不一样 | 模型、文档、切块或版本不同 | 记录你的环境，不要直接对比绝对值 |
