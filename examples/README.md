# 实验示例

这里放《AI 入门到实战 · 独立开发者版》的可运行示例。

先挑一个你想回答的问题。打开各目录的 README，写下预期，再按说明运行。正文里的代码用于讲原理，实际参数和文件名以配套脚本为准。

| 想验证什么 | 从哪里开始 | 留下什么证据 |
| --- | --- | --- |
| 不启动模型，能查出哪些错误 | [06 上下文](06-local-rag/README.md) → [08 回放](08-tool-agent/README.md) → [10 离线检索](10-rag-eval/README.md) | 一条被拒绝的动作和一条漏检记录 |
| 模型回答有没有依据 | [00 环境](00-hello-llm/README.md) → [05 提取](05-meeting-json/README.md) → [06 检索](06-local-rag/README.md) → [基础项目](../capstone/README.md) | 问题、原句、回答和无法确认的部分 |
| 产品能否节省时间并覆盖开销 | [11 产品拆解](11-product-teardown/README.md) → [12 单位经济](12-prd-unit-economics/README.md) | 用时记录和盈亏平衡人数 |

每次只改一个条件。结果表可以直接复制下面这一行，用虚构材料填写。

| 输入和版本 | 只改哪一项 | 预计变化 | 实际变化 | 下一步查什么 |
| --- | --- | --- | --- | --- |
| q15，离线字符检索 | k 从 2 到 4 | 可能找回客服时间 | 16/17 到 17/17，找回 q15 | 读原文核对时间，回答质量另测 |

## 框架选修

从[附录 C 的差旅单实战](../AI入门到实战-独立开发者版.md#framework-lab)进入。06 下有 context_lab.py 和 prepare_docs.py，08 下有 typed_budget.py 和 budget_graph.py。依赖独立安装，原实验命令不变。

## 实验索引

| 编号 | 实验 | 状态 |
| --- | --- | --- |
| 00 | 把本地模型跑通 | 已整理，Python 已实测 |
| 01 | 同一问题，三种问法 | 已整理，已实测 |
| 02 | 训练你的第一个分类器 | 已整理，已实测 |
| 03 | 20 行训练一个神经网络 | 已整理，已实测（sklearn 版） |
| 04 | 分词、温度与成本 | 已整理，已实测 |
| 05 | 会议纪要转 JSON | 已整理，已实测 |
| 06 | 搭建一个本地知识库 | 已整理，已实测 |
| 07 | 用 YOLO 识别一张图 | 已整理（依赖 PyTorch / ultralytics，较重） |
| 08 | 查天气、算数、写文件的 Agent | 已整理，已实测 |
| 09 | 给笔记 Server 加一个“危险工具” | 已整理，已实测 |
| 10 | 给 RAG 建 20 条评测 | 已整理，已实测 |
| 11 | 拆一个你常用的 AI 产品 | 已整理（模板 + 示例） |
| 12 | 一页 PRD + 单位经济 | 已整理，已实测 |

## 约定

- Python 示例默认使用标准库 + `requests`，尽量少依赖。
- 所有模型名都通过环境变量覆盖：`CHAT_MODEL`、`EMBED_MODEL`、`OLLAMA_BASE_URL`。
- 默认值跟书里一致，但你可以用 `ollama list` 里的实际 tag 覆盖。
- 每个实验目录都有自己的 `README.md`，先看 README 再运行。

## 快速检查

先运行零依赖自检脚本确认 Python 与本地 Ollama 状态：

```bash
python examples/check_env.py
```

默认检查 `qwen3:8b` 和 `nomic-embed-text`，与实验 00 的对话模型和实验 06 的两个模型一致。自检只读，不下载模型。Python 低于 3.10、Ollama 不可用或缺少任一模型时退出码为 1，全部通过为 0。只缺嵌入模型仍可做实验 00。下方大模型是作者实测示例，可用本机已有的完整标签替换，设置后在同一终端重新自检并运行实验。

也可以直接查看本机模型：

```bash
ollama list
```

如果默认模型不存在，可以直接用你已有的模型：

```powershell
$env:CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

```bash
export CHAT_MODEL="qwen3.6:35b-a3b-q4_K_M-8k"
```

然后进入对应实验目录运行。

## 已实测环境

最后一次实测：2026-12-03，Windows 11。

| 项目 | 版本 |
| --- | --- |
| Python | 3.13.15 |
| requests | 2.34.2 |
| numpy | 2.5.5 |
| jsonschema | 4.26.0 |
| scikit-learn | 1.9.1 |
| matplotlib | 3.11.2 |
| tiktoken | 0.14.0 |
| mcp | 2.3.0 |
| Ollama | 本地已启动 |
| 对话模型 | `qwen3.6:35b-a3b-q4_K_M-8k` |
| embedding 模型 | `nomic-embed-text` |

实测通过：

- `00-hello-llm`：Python 版
- `01-three-prompts`：三种问法 + 自动观察表
- `02-first-classifier`：三种训练集比例
- `03-tiny-network`：MLP 决策边界图
- `04-token-temperature-cost`：token 切法、成本、三档温度
- `05-meeting-json`：结构化输出 + Schema 校验
- `06-local-rag`：检索 + 回答（3 个块）
- `08-tool-agent`：天气 → 计算 → 最终答案
- `09-mcp-notes`：搜索、读取、危险工具开关、移入 `.trash/`
- `10-rag-eval`：20 条评测，Hit@4 = 0.88，拒答正确率 = 1.00
- `12-prd-unit-economics`：默认假设下贡献率 82.8%，获客回本约 2.4 个月

未实测：

- `07-yolo-detect`：已整理，依赖较重，尚未本机实测
- Java 版（这台机器没有 `java` / `javac`）
- macOS / Linux
- `bge-m3` 等其他 embedding 模型
- mcp 1.x（代码已做兼容，但只在 2.3.0 上跑过）

如果你在别的环境跑通或跑挂，欢迎把系统和版本贴到 issue 里。

## 版本兼容

- `mcp` 2.x 把 `FastMCP` 改名成了 `MCPServer`。`09-mcp-notes` 用 `try/except` 同时兼容 1.x 和 2.x。
- Ollama 的 embedding 接口：代码优先 `/api/embed`，失败时回退 `/api/embeddings`。
- 所有模型名都可以用 `CHAT_MODEL` / `EMBED_MODEL` 覆盖，不要求和你本地完全一致。

