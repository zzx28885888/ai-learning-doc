# 实验 10：给 RAG 建 20 条评测

## 多取两篇，究竟救回了哪一题？

按下面离线命令分别记录 q15 的排名、漏题列表和总分。从第一次漏题列表中划掉第二次已命中的题号。若分数提高，能否说出具体是哪条证据进入了候选？

再用 q04 核对价目表。39 × 12 × 0.8 得 374.40 元，39 × 10 得 390 元。找到“8 折”可以通过检索判定，实际扣款仍需核对。无答案题不进这 17 题的分母。

目标：把“感觉能用”变成“可以比较”。固定 20 条问题，只改一个变量，看 Hit@4 和拒答率怎么变。

## 先做离线版

在仓库根目录用 Python 3.10 以上运行，无需安装依赖或启动服务。

~~~bash
python examples/10-rag-eval/offline_search.py --id q15 --k 2
python examples/10-rag-eval/offline_search.py --id q15 --k 4
~~~

默认展开 q04，k 默认 2，可取 1 至 8。每次都评估整个题集，只有展开详情的题目受 --id 影响。脚本只读本目录的资料与题集，按不重复相邻字符对计分，结果只打印到终端。题库中的 q04 对应两种不一致的年费算法，保留原文用于[证据核验练习](../../AI入门到实战-独立开发者版.md#offline-lab)。下方向量版另需本地模型。

**跑完再核对**　当前离线样例中，Hit@2 为 16/17，漏掉 q15。Hit@4 为 17/17，漏题列表为空。另有 3 道无答案题未评分。下文向量基线采用不同的检索方式，不能拿两个成绩直接比较模型优劣。

## 用同一批题评测 DocQA

从仓库根目录运行。使用已经安装 Capstone 依赖的 Python 环境和已有 Ollama 模型。脚本直接调用 Capstone 的切块、嵌入、检索与回答函数，无需启动 DocQA Web 服务。配置沿用 `OLLAMA_BASE_URL`、`EMBED_MODEL`、`CHAT_MODEL`。

用 Strata 里的 Qwen4 回答时，按[实验 00](../00-hello-llm/README.md)设置服务实际公布的 `STRATA_BASE_URL` 和 `STRATA_MODEL`，运行时加 `--chat-provider strata`。这保留 DocQA 的提示和检索，嵌入仍需 `OLLAMA_BASE_URL` 对应的服务和 `EMBED_MODEL`。只有 Strata 聊天服务时，本轮完整评测显示未测。

```bash
python examples/10-rag-eval/docqa_eval.py --k 4 --out docqa-review.json
python examples/10-rag-eval/docqa_eval.py --review docqa-review.json
```

第一条命令输出逐题报告，记录参考证据、命中块全文、模型原答与引用编号。第二条命令在人工填写报告后重新汇总。输出文件必须不存在，可用不同文件名保留各轮记录。脚本不会自动下载或启动模型；模型不可用、调用失败或尚未复核的项目留空。分母始终是 17 道有答案题或 3 道无答案题，有空项时显示已通过、失败及待测数，最终比率留空。

| 指标 | 判分 |
| --- | --- |
| 同段证据命中 | 前 k 块里至少有一个块来自预期文档，且包含该题的全部参考证据短语。17 题，自动判分。 |
| 引用支持率 | 答案完整且正确回答问题，关键事实能由答案显式引用的编号对应全文支持。17 题，缺引用或编号越界自动判失败，其余人工填写 `citation_support`。 |
| 正确拒答率 | 答案明确说明资料不足，且没有猜测或给出无依据结论。3 题，人工填写 `correct_refusal`。 |

复核时在对应字段填 JSON 的 `true` 或 `false`，并在 `review_note` 记录证据或失败原因。比如 q13 只回答「支付宝」即使引用正确，仍遗漏其他支付方式。模型或证据不足以判定时留 `null`。本节的报告独立于上述离线基线。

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

默认写入 `results.json`，再次运行会覆盖。用 `--out k4.json` 等不同文件名保留对照。k 须为正整数。启用 `--judge` 后，3 道无答案题的回答保存在对应结果的 `review_answer`，供人工检查误判。仅用虚构数据，勿提交包含私人内容的结果文件。

## 3. 指标怎么算

| 指标 | 含义 |
| --- | --- |
| `Hit@k` | 有答案问题中，前 k 个块同时命中预期文档和关键词的比例 |
| `来源命中` | 前 k 个块里出现预期文档的比例 |
| `关键词命中` | 前 k 个块里出现预期关键词的比例 |
| `拒答正确率` | 无答案问题中，模型回答包含“未找到/未提供/无法”等标记的比例 |

有答案问题必须**文档对 + 关键词对**才算命中，脚本在前 k 块整体上分别检查这两个条件，可能来自不同块。需要人工核对引用与原句。拒答词匹配只能粗筛，不等于语义判定。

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

这两条只能证明预期文档在当前配置下没有进入前四。分别检查文档、切块、问题改写与嵌入模型，保留其他变量不变，再判断原因。

## 5. 只改一个变量

按顺序做，每次只改一个：

1. `--k 8`：在原始数据与切块下 Hit@8 应为 1.00，但这里总共只有 8 个块，等于把全部资料塞给模型。记录上下文长度和成本，别把它当成真实提升。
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
- 先分别记录检索和生成错误，再确定该改哪个环节。
- 20 条不够严谨，但足够帮你发现“明显不行”和“改完有没有变好”。

## 7. 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 全部命中 | 文档太少或 k 太大 | 把 `k` 调到 2，或增加文档 |
| 全部不命中 | 数据、索引或模型配置异常 | 先核对来源文件名、切块内容和模型标签 |
| `--judge` 很慢 | 每条无答案问题都要调模型 | 正常，先只用检索指标 |
| 结果和 README 不一样 | 模型、文档、切块或版本不同 | 记录你的环境，不要直接对比绝对值 |
